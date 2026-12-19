import argparse
import json
import os
import random
from collections import defaultdict
from pathlib import Path

os.environ.setdefault("CUDA_VISIBLE_DEVICES", "0")

import numpy as np
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, set_seed


METRIC_KEYS = [
    "valid_json_rate",
    "schema_valid_rate",
    "sku_precision",
    "sku_recall",
    "sku_f1",
    "parent_f1",
    "attribute_accuracy",
    "unmatched_f1",
    "page_exact_match",
]


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser()
    p.add_argument("--model", default="")
    p.add_argument("--adapter", default="")
    p.add_argument("--data", default="data/test.jsonl")
    p.add_argument("--out", required=True)
    p.add_argument("--preds", default="")
    p.add_argument("--batch-size", type=int, default=4)
    p.add_argument("--max-new-tokens", type=int, default=0)
    p.add_argument("--margin", type=int, default=128)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--limit", type=int, default=0)
    p.add_argument("--summarize", action="store_true")
    p.add_argument("--base-metrics", default="results/metrics_base.json")
    p.add_argument("--ft-metrics", default="results/metrics_finetuned.json")
    p.add_argument("--ft-preds", default="results/preds_finetuned.jsonl")
    p.add_argument("--results-md", default="results/results.md")
    p.add_argument("--samples-md", default="results/samples.md")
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


def extract_json(text: str):
    s = text.strip()
    if s.startswith("```"):
        lines = s.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        s = "\n".join(lines).strip()
    try:
        return json.loads(s)
    except json.JSONDecodeError:
        i, j = s.find("{"), s.rfind("}")
        if i >= 0 and j > i:
            try:
                return json.loads(s[i : j + 1])
            except json.JSONDecodeError:
                return None
        return None


def is_schema_valid(obj) -> bool:
    if not isinstance(obj, dict):
        return False
    if set(obj) != {"vendor", "parents", "unmatched"}:
        return False
    if not isinstance(obj["vendor"], str):
        return False
    if not isinstance(obj["parents"], list) or not isinstance(obj["unmatched"], list):
        return False
    for parent in obj["parents"]:
        if not isinstance(parent, dict) or set(parent) != {"parent_name", "category", "skus"}:
            return False
        if not isinstance(parent["parent_name"], str) or not isinstance(parent["category"], str):
            return False
        if not isinstance(parent["skus"], list):
            return False
        for sku in parent["skus"]:
            if not isinstance(sku, dict) or set(sku) != {"sku", "attributes"}:
                return False
            if not isinstance(sku["sku"], str) or not isinstance(sku["attributes"], dict):
                return False
    for item in obj["unmatched"]:
        if not isinstance(item, dict) or set(item) != {"sku", "name", "category"}:
            return False
        if not all(isinstance(item[k], str) for k in ("sku", "name", "category")):
            return False
    return True


def collect_skus(obj: dict) -> set[str]:
    skus = set()
    for parent in obj.get("parents", []) if isinstance(obj, dict) else []:
        if not isinstance(parent, dict):
            continue
        for sku in parent.get("skus", []) if isinstance(parent.get("skus"), list) else []:
            if isinstance(sku, dict) and isinstance(sku.get("sku"), str):
                skus.add(sku["sku"])
    for item in obj.get("unmatched", []) if isinstance(obj, dict) else []:
        if isinstance(item, dict) and isinstance(item.get("sku"), str):
            skus.add(item["sku"])
    return skus


def parent_sku_sets(obj: dict) -> list[frozenset[str]]:
    sets = []
    if not isinstance(obj, dict) or not isinstance(obj.get("parents"), list):
        return sets
    for parent in obj["parents"]:
        if not isinstance(parent, dict) or not isinstance(parent.get("skus"), list):
            continue
        sku_set = frozenset(
            sku["sku"] for sku in parent["skus"] if isinstance(sku, dict) and isinstance(sku.get("sku"), str)
        )
        sets.append(sku_set)
    return sets


def unmatched_skus(obj: dict) -> set[str]:
    out = set()
    if not isinstance(obj, dict) or not isinstance(obj.get("unmatched"), list):
        return out
    for item in obj["unmatched"]:
        if isinstance(item, dict) and isinstance(item.get("sku"), str):
            out.add(item["sku"])
    return out


def parent_attr_map(obj: dict) -> dict[str, dict]:
    out = {}
    if not isinstance(obj, dict) or not isinstance(obj.get("parents"), list):
        return out
    for parent in obj["parents"]:
        if not isinstance(parent, dict) or not isinstance(parent.get("skus"), list):
            continue
        for sku in parent["skus"]:
            if isinstance(sku, dict) and isinstance(sku.get("sku"), str) and isinstance(sku.get("attributes"), dict):
                out[sku["sku"]] = sku["attributes"]
    return out


def prf(pred: set, gold: set) -> tuple[float, float, float]:
    if not pred and not gold:
        return 1.0, 1.0, 1.0
    tp = len(pred & gold)
    precision = tp / len(pred) if pred else 0.0
    recall = tp / len(gold) if gold else 0.0
    f1 = 0.0 if precision + recall == 0 else 2 * precision * recall / (precision + recall)
    return precision, recall, f1


def f1_sets(pred_sets: list[frozenset[str]], gold_sets: list[frozenset[str]]) -> float:
    if not pred_sets and not gold_sets:
        return 1.0
    gold_left = list(gold_sets)
    matched = 0
    for pred in pred_sets:
        if pred in gold_left:
            gold_left.remove(pred)
            matched += 1
    precision = matched / len(pred_sets) if pred_sets else 0.0
    recall = matched / len(gold_sets) if gold_sets else 0.0
    if precision + recall == 0:
        return 0.0
    return 2 * precision * recall / (precision + recall)


def normalize(obj):
    if isinstance(obj, dict):
        return {k: normalize(obj[k]) for k in sorted(obj)}
    if isinstance(obj, list):
        return [normalize(x) for x in obj]
    return obj


def score_one(pred_text: str, gold_text: str) -> dict:
    gold = json.loads(gold_text)
    parsed = extract_json(pred_text)
    valid = parsed is not None
    schema = bool(valid and is_schema_valid(parsed))
    pred_obj = parsed if isinstance(parsed, dict) else {}
    sku_p, sku_r, sku_f = prf(collect_skus(pred_obj), collect_skus(gold))
    parent = f1_sets(parent_sku_sets(pred_obj), parent_sku_sets(gold))
    unmatched = prf(unmatched_skus(pred_obj), unmatched_skus(gold))[2]
    gold_attrs = parent_attr_map(gold)
    pred_attrs = parent_attr_map(pred_obj)
    matched = [sku for sku in gold_attrs if sku in collect_skus(pred_obj)]
    if matched:
        attr_acc = sum(pred_attrs.get(sku) == gold_attrs[sku] for sku in matched) / len(matched)
    else:
        attr_acc = 1.0 if not gold_attrs else 0.0
    exact = bool(valid and normalize(parsed) == normalize(gold))
    return {
        "valid_json": float(valid),
        "schema_valid": float(schema),
        "sku_precision": sku_p,
        "sku_recall": sku_r,
        "sku_f1": sku_f,
        "parent_f1": parent,
        "attribute_accuracy": attr_acc,
        "unmatched_f1": unmatched,
        "page_exact_match": float(exact),
        "parsed": parsed,
    }


def mean_metrics(rows: list[dict]) -> dict:
    n = len(rows)
    if n == 0:
        return {k: 0.0 for k in METRIC_KEYS} | {"n": 0}
    out = {"n": n}
    mapping = {
        "valid_json_rate": "valid_json",
        "schema_valid_rate": "schema_valid",
        "sku_precision": "sku_precision",
        "sku_recall": "sku_recall",
        "sku_f1": "sku_f1",
        "parent_f1": "parent_f1",
        "attribute_accuracy": "attribute_accuracy",
        "unmatched_f1": "unmatched_f1",
        "page_exact_match": "page_exact_match",
    }
    for dest, src in mapping.items():
        out[dest] = float(sum(r[src] for r in rows) / n)
    return out


def split_metrics(scored: list[dict]) -> dict:
    groups = {
        "overall": scored,
        "seen_family": [r for r in scored if not r["meta"]["unseen_family"]],
        "unseen_family": [r for r in scored if r["meta"]["unseen_family"]],
        "seen_layout": [r for r in scored if not r["meta"]["unseen_layout"]],
        "unseen_layout": [r for r in scored if r["meta"]["unseen_layout"]],
    }
    by_layout = defaultdict(list)
    for row in scored:
        by_layout[row["meta"]["layout"]].append(row)
    result = {name: mean_metrics(items) for name, items in groups.items()}
    result["by_layout"] = {layout: mean_metrics(items) for layout, items in sorted(by_layout.items())}
    return result


def gold_new_tokens(tokenizer, row: dict) -> int:
    prompt = tokenizer.apply_chat_template(
        [
            {"role": "system", "content": row["instruction"]},
            {"role": "user", "content": row["input"]},
        ],
        tokenize=True,
        add_generation_prompt=True,
    )
    full = tokenizer.apply_chat_template(
        [
            {"role": "system", "content": row["instruction"]},
            {"role": "user", "content": row["input"]},
            {"role": "assistant", "content": row["output"]},
        ],
        tokenize=True,
        add_generation_prompt=False,
    )
    return max(1, len(full) - len(prompt))


def load_eval_model(model_id: str, adapter: str):
    tokenizer = AutoTokenizer.from_pretrained(model_id, trust_remote_code=True)
    tokenizer.padding_side = "left"
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    dtype = torch.float16 if torch.cuda.is_available() else torch.float32
    load_kwargs = {"trust_remote_code": True}
    if torch.cuda.is_available():
        torch.cuda.set_device(0)
        load_kwargs["device_map"] = {"": 0}
        load_kwargs["dtype"] = dtype
    try:
        model = AutoModelForCausalLM.from_pretrained(model_id, **load_kwargs)
    except TypeError:
        load_kwargs.pop("dtype", None)
        load_kwargs["torch_dtype"] = dtype
        model = AutoModelForCausalLM.from_pretrained(model_id, **load_kwargs)
    if adapter:
        from peft import PeftModel

        model = PeftModel.from_pretrained(model, adapter)
        model = model.merge_and_unload()
    model.eval()
    if torch.cuda.is_available():
        model.to("cuda:0")
    else:
        model.to("cpu")
    return model, tokenizer


@torch.inference_mode()
def generate_batch(model, tokenizer, rows: list[dict], max_new_tokens: int) -> list[str]:
    prompts = [
        tokenizer.apply_chat_template(
            [
                {"role": "system", "content": r["instruction"]},
                {"role": "user", "content": r["input"]},
            ],
            tokenize=False,
            add_generation_prompt=True,
        )
        for r in rows
    ]
    inputs = tokenizer(prompts, return_tensors="pt", padding=True)
    device = next(model.parameters()).device
    inputs = {k: v.to(device) for k, v in inputs.items()}
    output_ids = model.generate(
        **inputs,
        max_new_tokens=max_new_tokens,
        do_sample=False,
        pad_token_id=tokenizer.pad_token_id,
        eos_token_id=tokenizer.eos_token_id,
    )
    prompt_len = inputs["input_ids"].shape[1]
    texts = []
    for seq in output_ids:
        texts.append(tokenizer.decode(seq[prompt_len:], skip_special_tokens=True))
    return texts


def fmt(x: float) -> str:
    return f"{x:.4f}"


def write_results_md(base: dict, ft: dict, path: Path) -> None:
    lines = [
        "# Results",
        "",
        "Held-out test set, greedy decoding, identical prompts.",
        "",
        "| Metric | Base | Fine-tuned |",
        "| --- | ---: | ---: |",
    ]
    for key in METRIC_KEYS:
        lines.append(f"| {key} | {fmt(base['overall'][key])} | {fmt(ft['overall'][key])} |")
    lines += ["", "## Splits", ""]
    for split in ["seen_family", "unseen_family", "seen_layout", "unseen_layout"]:
        lines += [
            f"### {split}",
            "",
            "| Metric | Base | Fine-tuned |",
            "| --- | ---: | ---: |",
        ]
        for key in METRIC_KEYS:
            lines.append(f"| {key} | {fmt(base[split][key])} | {fmt(ft[split][key])} |")
        lines.append("")
    lines += ["## Per layout", ""]
    layouts = sorted(set(base["by_layout"]) | set(ft["by_layout"]))
    lines.append("| Layout | Metric | Base | Fine-tuned |")
    lines.append("| --- | --- | ---: | ---: |")
    for layout in layouts:
        for key in METRIC_KEYS:
            lines.append(
                f"| {layout} | {key} | {fmt(base['by_layout'][layout][key])} | {fmt(ft['by_layout'][layout][key])} |"
            )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def failure_cause(row: dict) -> str:
    if not row["valid_json"]:
        return "Output was not valid JSON."
    if not row["schema_valid"]:
        return "JSON parsed but did not match the required schema."
    if row["sku_f1"] < 1:
        return "SKU set did not match gold; variants or standalone items were dropped or invented."
    if row["parent_f1"] < 1:
        return "SKUs were found but parent grouping did not match the gold SKU sets."
    if row["attribute_accuracy"] < 1:
        return "Parent groups were close, but one or more attribute dicts were wrong."
    if row["unmatched_f1"] < 1:
        return "Standalone unmatched SKUs were missed or mixed into parents."
    if not row["page_exact_match"]:
        return "Structure was close, but vendor, names, or field values were not an exact match."
    return "Scored as a remaining mismatch after normalisation."


def write_samples_md(preds: list[dict], path: Path) -> None:
    ranked = sorted(
        preds,
        key=lambda r: (
            r["page_exact_match"],
            r["sku_f1"],
            r["parent_f1"],
            r["attribute_accuracy"],
            r["schema_valid"],
        ),
        reverse=True,
    )
    good = [r for r in ranked if r["page_exact_match"] == 1.0][:3]
    if len(good) < 3:
        good = ranked[:3]
    worst = list(reversed(ranked[-3:]))
    lines = ["# Samples", "", "## Good outputs", ""]
    for i, row in enumerate(good, 1):
        lines += [
            f"### Good {i}: {row['id']} ({row['meta']['layout']})",
            "",
            "Gold:",
            "",
            "```json",
            json.dumps(json.loads(row["gold"]), indent=2, ensure_ascii=False),
            "```",
            "",
            "Prediction:",
            "",
            "```json",
            json.dumps(row["parsed"], indent=2, ensure_ascii=False) if row["parsed"] is not None else row["prediction"],
            "```",
            "",
        ]
    lines += ["## Worst failures", ""]
    for i, row in enumerate(worst, 1):
        lines += [
            f"### Failure {i}: {row['id']} ({row['meta']['layout']})",
            "",
            f"Cause: {failure_cause(row)}",
            "",
            "Gold:",
            "",
            "```json",
            json.dumps(json.loads(row["gold"]), indent=2, ensure_ascii=False),
            "```",
            "",
            "Prediction:",
            "",
            "```",
            row["prediction"][:4000],
            "```",
            "",
        ]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def summarize(args: argparse.Namespace) -> None:
    base = json.loads(Path(args.base_metrics).read_text(encoding="utf-8"))
    ft = json.loads(Path(args.ft_metrics).read_text(encoding="utf-8"))
    write_results_md(base, ft, Path(args.results_md))
    preds = read_jsonl(Path(args.ft_preds))
    write_samples_md(preds, Path(args.samples_md))
    print(f"wrote {args.results_md} and {args.samples_md}")


def evaluate(args: argparse.Namespace) -> None:
    set_seed(args.seed)
    random.seed(args.seed)
    np.random.seed(args.seed)
    torch.manual_seed(args.seed)

    rows = read_jsonl(Path(args.data))
    if args.limit > 0:
        rows = rows[: args.limit]
    model, tokenizer = load_eval_model(args.model, args.adapter)
    max_gold = max(gold_new_tokens(tokenizer, r) for r in rows)
    max_new_tokens = args.max_new_tokens if args.max_new_tokens > 0 else max_gold + args.margin
    print(f"rows={len(rows)} max_gold_new_tokens={max_gold} max_new_tokens={max_new_tokens}")

    scored = []
    preds_out = []
    for start in range(0, len(rows), args.batch_size):
        batch = rows[start : start + args.batch_size]
        texts = generate_batch(model, tokenizer, batch, max_new_tokens)
        for row, text in zip(batch, texts):
            metrics = score_one(text, row["output"])
            rec = {
                "id": row["id"],
                "meta": row["meta"],
                "gold": row["output"],
                "prediction": text,
                **{k: metrics[k] for k in metrics if k != "parsed"},
            }
            scored.append(rec)
            preds_out.append({**rec, "parsed": metrics["parsed"]})
        done = min(start + args.batch_size, len(rows))
        print(f"generated {done}/{len(rows)}", flush=True)

    report = {
        "model": args.model,
        "adapter": args.adapter,
        "data": args.data,
        "n": len(rows),
        "max_new_tokens": max_new_tokens,
        "seed": args.seed,
        "metrics": split_metrics(scored),
    }
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "model": report["model"],
        "adapter": report["adapter"],
        "data": report["data"],
        "n": report["n"],
        "max_new_tokens": report["max_new_tokens"],
        "seed": report["seed"],
        **report["metrics"],
    }
    out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    preds_path = Path(args.preds) if args.preds else out.with_name(out.stem.replace("metrics", "preds") + ".jsonl")
    with preds_path.open("w", encoding="utf-8") as f:
        for rec in preds_out:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    print(json.dumps(payload["overall"], indent=2))
    if args.summarize:
        summarize(args)


def main() -> None:
    args = parse_args()
    if args.summarize and not args.model:
        summarize(args)
        return
    if not args.model:
        raise ValueError("--model is required unless --summarize is used alone")
    evaluate(args)


if __name__ == "__main__":
    os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
    main()
