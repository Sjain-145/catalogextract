import argparse
import json
import os
from pathlib import Path

from huggingface_hub import HfApi, upload_folder


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser()
    p.add_argument("--repo", default="saj145/catalogextract-1.5b")
    p.add_argument("--merged", default="results/train/merged")
    p.add_argument("--adapter", default="results/train/adapter")
    p.add_argument("--metrics", default="results/metrics_finetuned.json")
    p.add_argument("--base-metrics", default="results/metrics_base.json")
    p.add_argument("--train-meta", default="results/train/train_meta.json")
    p.add_argument("--token-audit", default="results/train/token_audit.json")
    return p.parse_args()


def pct(x: float) -> str:
    return f"{100.0 * x:.2f}"


def fmt(x: float) -> str:
    return f"{x:.4f}"


def require_dir(path: Path, label: str) -> None:
    if not path.is_dir():
        raise FileNotFoundError(f"missing {label}: {path}")
    needed = ["config.json"]
    for name in needed:
        if not (path / name).is_file():
            raise FileNotFoundError(f"{label} is missing {name}")


def build_card(metrics: dict, base: dict, meta: dict, audit: dict) -> str:
    overall = metrics["overall"]
    base_overall = base["overall"]
    rows = [
        "| Metric | Base | Fine-tuned |",
        "| --- | ---: | ---: |",
    ]
    for key in [
        "valid_json_rate",
        "schema_valid_rate",
        "sku_precision",
        "sku_recall",
        "sku_f1",
        "parent_f1",
        "attribute_accuracy",
        "unmatched_f1",
        "page_exact_match",
    ]:
        rows.append(f"| {key} | {fmt(base_overall[key])} | {fmt(overall[key])} |")
    hours = meta["train_seconds"] / 3600.0
    card = f"""---
license: apache-2.0
base_model: Qwen/Qwen2.5-1.5B-Instruct
datasets:
- sarthak145/catalog-extraction-parent-sku
language:
- en
pipeline_tag: text-generation
tags:
- catalog-extraction
- lora
- qwen2.5
- json
- information-extraction
---

# CatalogExtract-1.5B

LoRA fine-tune of `Qwen/Qwen2.5-1.5B-Instruct` that turns raw OCR-style catalog page text into structured JSON, grouping variant SKUs under parent products.

## Intended use

Extract vendor, parent products, variant SKUs with attributes, and standalone unmatched items from one catalog page of text. Built for small businesses that need cheap, private catalog extraction on a single consumer GPU.

## Input and output schema

Input: raw text of one catalog page.

Output: minified JSON with this schema:

```json
{{"vendor": str, "parents": [{{"parent_name": str, "category": str, "skus": [{{"sku": str, "attributes": {{}}}}]}}], "unmatched": [{{"sku": str, "name": str, "category": str}}]}}
```

Rules: variants of one product go under one parent; standalone products with no variants go in `unmatched`; vendor is page-level and never a grouping signal; prices, page numbers and footers never appear in the output.

## Training data

Synthetic OCR-style pages from [catalog-extraction-parent-sku](https://www.kaggle.com/datasets/sarthak145/catalog-extraction-parent-sku): {meta["train_rows"]} train, {meta["val_rows"]} val, 200 test. Train and val use layouts `table`, `columns`, `bullets`, `inline` and 11 product families. Test adds unseen layouts `markdown` and `matrix` plus 3 unseen families.

## Training setup

- Base: `{meta["base_model"]}`
- Method: LoRA r={meta["lora_r"]}, alpha={meta["lora_alpha"]}, dropout {meta["lora_dropout"]}, all linear projections
- lr {meta["lr"]}, cosine schedule, warmup 3%, {meta["epochs"]} epochs, effective batch {meta["effective_batch"]}, seed {meta["seed"]}
- max_seq_length {meta["max_seq_length"]} (train 99.9th percentile {audit["p999"]}, max {audit["max"]}, truncated {audit["truncated"]})
- Precision: {meta["dtype"]}, 4-bit load: {meta["load_in_4bit"]}
- Hardware: {meta["gpu"]}
- Train time: {meta["train_seconds"]} seconds ({hours:.2f} hours)
- Loss on assistant tokens only

## Results

Held-out test set ({metrics["n"]} pages), greedy decoding.

{chr(10).join(rows)}

Fine-tuned valid JSON rate: {pct(overall["valid_json_rate"])}%. Fine-tuned SKU F1: {fmt(overall["sku_f1"])}.

## Limitations

Training data is synthetic. The model is not validated on real scanned catalogs. A 1.5B model has limited capacity for noisy, multi-column, or image-heavy pages.

## Usage

```python
import json
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

model_id = "saj145/catalogextract-1.5b"
tokenizer = AutoTokenizer.from_pretrained(model_id)
model = AutoModelForCausalLM.from_pretrained(model_id, torch_dtype=torch.float16, device_map="auto")

instruction = (
    "Extract this catalog page into JSON with keys vendor, parents and unmatched. "
    "parents: list of {{parent_name, category, skus: [{{sku, attributes}}]}}. "
    "Group size/color/pack variants of one product under one parent. "
    "unmatched: standalone products with no variants, as {{sku, name, category}}. "
    "Return JSON only."
)
page = \"\"\"Tidewater Trading  |  2026 Product Catalog

TABLEWARE
Coupe Salad Plate
ITEM # | DESCRIPTION | SIZE | COLOR | PACK | PRICE
DP-12IN-IVOR | Coupe Salad Plate | 12 in | Ivory | 12/cs | $18.40

SPECIALTY ITEMS
ITEM # | DESCRIPTION | PRICE
FG95773 | Industrial Fan Guard | $9.10
\"\"\"

messages = [
    {{"role": "system", "content": instruction}},
    {{"role": "user", "content": page}},
]
prompt = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
inputs = tokenizer(prompt, return_tensors="pt").to(model.device)
out = model.generate(**inputs, max_new_tokens=512, do_sample=False)
text = tokenizer.decode(out[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True)
print(text)
print(json.loads(text[text.find("{{"): text.rfind("}}") + 1]))
```

## Citation

```
@misc{{catalogextract15b,
  title={{CatalogExtract-1.5B}},
  author={{Sarthak Jain}},
  year={{2026}},
  url={{https://huggingface.co/saj145/catalogextract-1.5b}}
}}
```

## License

Apache-2.0
"""
    return card


def main() -> None:
    args = parse_args()
    token = os.environ.get("HF_TOKEN")
    if not token:
        raise RuntimeError("HF_TOKEN is not set")
    merged = Path(args.merged)
    adapter = Path(args.adapter)
    require_dir(merged, "merged model")
    if not adapter.is_dir():
        raise FileNotFoundError(f"missing adapter: {adapter}")
    metrics = json.loads(Path(args.metrics).read_text(encoding="utf-8"))
    base = json.loads(Path(args.base_metrics).read_text(encoding="utf-8"))
    meta = json.loads(Path(args.train_meta).read_text(encoding="utf-8"))
    audit = json.loads(Path(args.token_audit).read_text(encoding="utf-8"))
    card = build_card(metrics, base, meta, audit)
    readme = merged / "README.md"
    readme.write_text(card, encoding="utf-8")

    api = HfApi(token=token)
    api.create_repo(args.repo, repo_type="model", exist_ok=True, private=False)
    upload_folder(
        repo_id=args.repo,
        folder_path=str(merged),
        token=token,
        commit_message="Upload merged 16-bit CatalogExtract-1.5B",
    )
    upload_folder(
        repo_id=args.repo,
        folder_path=str(adapter),
        path_in_repo="adapter",
        token=token,
        commit_message="Upload LoRA adapter",
    )
    api.upload_file(
        path_or_fileobj=str(readme),
        path_in_repo="README.md",
        repo_id=args.repo,
        token=token,
        commit_message="Update model card",
    )
    print(f"uploaded https://huggingface.co/{args.repo}")


if __name__ == "__main__":
    main()
