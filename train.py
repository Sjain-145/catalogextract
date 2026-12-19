import os

os.environ.setdefault("CUDA_VISIBLE_DEVICES", "0")

from unsloth import FastLanguageModel

import argparse
import json
import logging
import math
import random
import time
from pathlib import Path

import numpy as np
import torch
from datasets import Dataset
from transformers import AutoTokenizer, TrainerCallback, set_seed
from trl import SFTConfig, SFTTrainer


TARGET_MODULES = [
    "q_proj",
    "k_proj",
    "v_proj",
    "o_proj",
    "gate_proj",
    "up_proj",
    "down_proj",
]


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser()
    p.add_argument("--model", default="Qwen/Qwen2.5-1.5B-Instruct")
    p.add_argument("--data", default="data")
    p.add_argument("--out", default="results/train")
    p.add_argument("--epochs", type=float, default=2.0)
    p.add_argument("--lr", type=float, default=2e-4)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--lora-r", type=int, default=16)
    p.add_argument("--lora-alpha", type=int, default=32)
    p.add_argument("--effective-batch", type=int, default=16)
    p.add_argument("--per-device-batch", type=int, default=2)
    p.add_argument("--eval-steps", type=int, default=100)
    p.add_argument("--max-steps", type=int, default=-1)
    p.add_argument("--max-seq-length", type=int, default=0)
    p.add_argument("--load-in-4bit", action="store_true")
    return p.parse_args()


def read_jsonl(path: Path) -> list[dict]:
    if not path.is_file():
        raise FileNotFoundError(f"missing {path}")
    rows = []
    with path.open(encoding="utf-8") as f:
        for i, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError as e:
                raise ValueError(f"{path}:{i}: {e}") from e
    if not rows:
        raise ValueError(f"{path} is empty")
    return rows


def to_messages(row: dict) -> list[dict]:
    return [
        {"role": "system", "content": row["instruction"]},
        {"role": "user", "content": row["input"]},
        {"role": "assistant", "content": row["output"]},
    ]


def token_lengths(tokenizer, rows: list[dict]) -> list[int]:
    lengths = []
    for row in rows:
        ids = tokenizer.apply_chat_template(
            to_messages(row),
            tokenize=True,
            add_generation_prompt=False,
        )
        lengths.append(len(ids))
    return lengths


def choose_max_seq_length(lengths: list[int], override: int) -> tuple[int, dict]:
    arr = np.asarray(lengths, dtype=np.int32)
    p999 = int(math.ceil(float(np.percentile(arr, 99.9))))
    max_len = int(arr.max())
    chosen = override if override > 0 else max(2048, 1 << (max(p999, max_len) - 1).bit_length())
    if chosen < max_len:
        chosen = 1 << (max_len - 1).bit_length()
    truncated = int((arr > chosen).sum())
    stats = {
        "n": int(arr.size),
        "min": int(arr.min()),
        "p50": int(np.percentile(arr, 50)),
        "p99": int(math.ceil(float(np.percentile(arr, 99)))),
        "p999": p999,
        "max": max_len,
        "max_seq_length": chosen,
        "truncated": truncated,
    }
    if truncated:
        raise RuntimeError(f"truncation must be 0, got {truncated} rows above {chosen}")
    return chosen, stats


def setup_logging(log_path: Path) -> None:
    log_path.parent.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
        handlers=[
            logging.FileHandler(log_path, encoding="utf-8"),
            logging.StreamHandler(),
        ],
        force=True,
    )


class JsonlLogger(TrainerCallback):
    def __init__(self, path: Path) -> None:
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def on_log(self, args, state, control, logs=None, **kwargs):
        if not logs:
            return
        rec = {"step": state.global_step, **{k: v for k, v in logs.items() if isinstance(v, (int, float, str))}}
        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(rec) + "\n")


def load_model(model_name: str, max_seq_length: int, load_in_4bit: bool):
    dtype = torch.float16
    model, tokenizer = FastLanguageModel.from_pretrained(
        model_name=model_name,
        max_seq_length=max_seq_length,
        dtype=dtype,
        load_in_4bit=load_in_4bit,
    )
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    return model, tokenizer, dtype


def main() -> None:
    args = parse_args()
    if not torch.cuda.is_available():
        raise RuntimeError("CUDA GPU is required for training")
    torch.cuda.set_device(0)

    out = Path(args.out)
    adapter_dir = out / "adapter"
    merged_dir = out / "merged"
    setup_logging(out / "train.log")
    log = logging.getLogger("train")

    set_seed(args.seed)
    random.seed(args.seed)
    np.random.seed(args.seed)
    torch.manual_seed(args.seed)
    torch.cuda.manual_seed_all(args.seed)

    train_rows = read_jsonl(Path(args.data) / "train.jsonl")
    val_rows = read_jsonl(Path(args.data) / "val.jsonl")
    log.info("train_rows=%d val_rows=%d", len(train_rows), len(val_rows))

    tokenizer = AutoTokenizer.from_pretrained(args.model, trust_remote_code=True)
    lengths = token_lengths(tokenizer, train_rows)
    max_seq_length, stats = choose_max_seq_length(lengths, args.max_seq_length)
    (out / "token_audit.json").write_text(json.dumps(stats, indent=2) + "\n", encoding="utf-8")
    log.info("token_audit %s", stats)

    load_in_4bit = bool(args.load_in_4bit)
    try:
        model, tokenizer, dtype = load_model(args.model, max_seq_length, load_in_4bit=load_in_4bit)
        model = FastLanguageModel.get_peft_model(
            model,
            r=args.lora_r,
            lora_alpha=args.lora_alpha,
            lora_dropout=0.0,
            bias="none",
            target_modules=TARGET_MODULES,
            use_gradient_checkpointing="unsloth",
            random_state=args.seed,
            max_seq_length=max_seq_length,
        )
        dummy = tokenizer("ping", return_tensors="pt").to(model.device)
        with torch.no_grad():
            model(**dummy)
    except torch.cuda.OutOfMemoryError:
        if load_in_4bit:
            raise
        log.info("16-bit load ran out of memory, retrying with 4-bit")
        torch.cuda.empty_cache()
        load_in_4bit = True
        model, tokenizer, dtype = load_model(args.model, max_seq_length, load_in_4bit=True)
        model = FastLanguageModel.get_peft_model(
            model,
            r=args.lora_r,
            lora_alpha=args.lora_alpha,
            lora_dropout=0.0,
            bias="none",
            target_modules=TARGET_MODULES,
            use_gradient_checkpointing="unsloth",
            random_state=args.seed,
            max_seq_length=max_seq_length,
        )

    per_device = max(1, args.per_device_batch)
    if args.effective_batch % per_device != 0:
        raise ValueError("effective batch must be divisible by per-device batch")
    grad_accum = args.effective_batch // per_device
    steps_per_epoch = math.ceil(len(train_rows) / args.effective_batch)
    total_steps = args.max_steps if args.max_steps > 0 else math.ceil(steps_per_epoch * args.epochs)
    warmup_steps = max(1, int(round(0.03 * total_steps)))
    log.info(
        "dtype=fp16 load_in_4bit=%s per_device=%d accum=%d total_steps=%d warmup_steps=%d gpu=%s",
        load_in_4bit,
        per_device,
        grad_accum,
        total_steps,
        warmup_steps,
        torch.cuda.get_device_name(0),
    )

    train_ds = Dataset.from_list([{"messages": to_messages(r)} for r in train_rows])
    val_ds = Dataset.from_list([{"messages": to_messages(r)} for r in val_rows])

    sft_args = SFTConfig(
        output_dir=str(out / "checkpoints"),
        num_train_epochs=args.epochs,
        max_steps=args.max_steps,
        per_device_train_batch_size=per_device,
        per_device_eval_batch_size=per_device,
        gradient_accumulation_steps=grad_accum,
        learning_rate=args.lr,
        lr_scheduler_type="cosine",
        warmup_steps=warmup_steps,
        logging_steps=10,
        eval_strategy="steps",
        eval_steps=args.eval_steps,
        save_strategy="steps",
        save_steps=args.eval_steps,
        save_total_limit=2,
        load_best_model_at_end=args.max_steps < 0 or args.max_steps >= args.eval_steps,
        metric_for_best_model="eval_loss",
        greater_is_better=False,
        bf16=False,
        fp16=True,
        optim="adamw_8bit",
        seed=args.seed,
        data_seed=args.seed,
        report_to="none",
        max_length=max_seq_length,
        packing=False,
        assistant_only_loss=True,
        dataset_num_proc=1,
        remove_unused_columns=False,
    )

    trainer = SFTTrainer(
        model=model,
        processing_class=tokenizer,
        train_dataset=train_ds,
        eval_dataset=val_ds,
        args=sft_args,
        callbacks=[JsonlLogger(out / "train_log.jsonl")],
    )

    t0 = time.time()
    trainer.train()
    elapsed = time.time() - t0
    log.info("train_seconds=%.1f", elapsed)

    adapter_dir.mkdir(parents=True, exist_ok=True)
    trainer.model.save_pretrained(adapter_dir)
    tokenizer.save_pretrained(adapter_dir)

    merged_dir.mkdir(parents=True, exist_ok=True)
    trainer.model.save_pretrained_merged(str(merged_dir), tokenizer, save_method="merged_16bit")
    tokenizer.save_pretrained(merged_dir)

    meta = {
        "base_model": args.model,
        "train_rows": len(train_rows),
        "val_rows": len(val_rows),
        "epochs": args.epochs,
        "lr": args.lr,
        "seed": args.seed,
        "lora_r": args.lora_r,
        "lora_alpha": args.lora_alpha,
        "lora_dropout": 0.0,
        "effective_batch": args.effective_batch,
        "max_seq_length": max_seq_length,
        "truncated": stats["truncated"],
        "load_in_4bit": load_in_4bit,
        "dtype": "fp16",
        "gpu": torch.cuda.get_device_name(0),
        "train_seconds": round(elapsed, 1),
        "max_steps": args.max_steps,
        "best_checkpoint": trainer.state.best_model_checkpoint,
        "best_metric": trainer.state.best_metric,
    }
    (out / "train_meta.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    log.info("saved adapter=%s merged=%s", adapter_dir, merged_dir)


if __name__ == "__main__":
    os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
    main()
