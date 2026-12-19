# CatalogExtract-1.5B

LoRA fine-tune of `Qwen/Qwen2.5-1.5B-Instruct` that turns raw OCR text of one product catalog page into structured JSON, grouping variant SKUs under parent products.

## Problem

Catalog pages mix tables, columns, bullets and prose. One product family (parent) often has many size/color/pack SKUs, plus standalone items that should stay unmatched. The model reads the page text and returns JSON with `vendor`, `parents` and `unmatched`.

## Results

Held-out `data/test.jsonl` (200 pages), greedy decoding. Trained for 1479.9 s on a Tesla T4 GPU (fp16, 2 epochs, 2000 train / 100 val rows). Full splits are in [`results/results.md`](results/results.md).

| Metric | Base | Fine-tuned |
| --- | ---: | ---: |
| valid_json_rate | 0.8750 | 1.0000 |
| schema_valid_rate | 0.0000 | 1.0000 |
| sku_precision | 0.8457 | 1.0000 |
| sku_recall | 0.8131 | 0.9771 |
| sku_f1 | 0.8206 | 0.9862 |
| parent_f1 | 0.6447 | 0.9650 |
| attribute_accuracy | 0.0000 | 0.9673 |
| unmatched_f1 | 0.3192 | 0.9950 |
| page_exact_match | 0.0000 | 0.8500 |

## Quickstart

```bash
pip install -r requirements.txt
python eval.py --model saj145/catalogextract-1.5b --data data/test.jsonl --out results/metrics_finetuned.json
```

Inference:

```python
import json
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

model_id = "saj145/catalogextract-1.5b"
tokenizer = AutoTokenizer.from_pretrained(model_id)
model = AutoModelForCausalLM.from_pretrained(model_id, torch_dtype=torch.float16, device_map="auto")

with open("data/test.jsonl", encoding="utf-8") as f:
    row = json.loads(f.readline())
messages = [
    {"role": "system", "content": row["instruction"]},
    {"role": "user", "content": row["input"]},
]
prompt = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
inputs = tokenizer(prompt, return_tensors="pt").to(model.device)
out = model.generate(**inputs, max_new_tokens=896, do_sample=False)
print(tokenizer.decode(out[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True))
```

## Reproduce

```bash
python make_data.py --seed 42 --out data
CUDA_VISIBLE_DEVICES=0 python eval.py --model Qwen/Qwen2.5-1.5B-Instruct --data data/test.jsonl --out results/metrics_base.json --preds results/preds_base.jsonl --batch-size 4 --margin 128 --seed 42
CUDA_VISIBLE_DEVICES=0 python train.py --model Qwen/Qwen2.5-1.5B-Instruct --data data --out results/smoke --epochs 2 --lr 2e-4 --seed 42 --lora-r 16 --lora-alpha 32 --effective-batch 16 --per-device-batch 2 --eval-steps 100 --max-steps 20 --max-seq-length 2048
CUDA_VISIBLE_DEVICES=0 python train.py --model Qwen/Qwen2.5-1.5B-Instruct --data data --out results/train --epochs 2 --lr 2e-4 --seed 42 --lora-r 16 --lora-alpha 32 --effective-batch 16 --per-device-batch 2 --eval-steps 100 --max-steps -1 --max-seq-length 2048
CUDA_VISIBLE_DEVICES=0 python eval.py --model results/train/merged --data data/test.jsonl --out results/metrics_finetuned.json --preds results/preds_finetuned.jsonl --batch-size 4 --margin 128 --seed 42 --summarize
python push_hf.py --repo saj145/catalogextract-1.5b --merged results/train/merged --adapter results/train/adapter --metrics results/metrics_finetuned.json --base-metrics results/metrics_base.json --train-meta results/train/train_meta.json --token-audit results/train/token_audit.json
```

Training expects one NVIDIA GPU and uses fp16. 4-bit loading is used only if 16-bit runs out of memory.

## Links

- Dataset: https://www.kaggle.com/datasets/sarthak145/catalog-extraction-parent-sku
- Model: https://huggingface.co/saj145/catalogextract-1.5b
- Code: https://github.com/Sjain-145/catalogextract

## Limitations

All training data is synthetic. The model is not validated on real scanned catalogs. A 1.5B model has limited capacity for noisy, multi-column, or image-heavy pages.

## License

Code and model: Apache-2.0. Dataset: CC BY 4.0.
