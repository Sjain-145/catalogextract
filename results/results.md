# Results

Held-out test set, greedy decoding, identical prompts.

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

## Splits

### seen_family

| Metric | Base | Fine-tuned |
| --- | ---: | ---: |
| valid_json_rate | 0.8734 | 1.0000 |
| schema_valid_rate | 0.0000 | 1.0000 |
| sku_precision | 0.8423 | 1.0000 |
| sku_recall | 0.8219 | 0.9834 |
| sku_f1 | 0.8237 | 0.9896 |
| parent_f1 | 0.6550 | 0.9776 |
| attribute_accuracy | 0.0000 | 0.9915 |
| unmatched_f1 | 0.3320 | 0.9873 |
| page_exact_match | 0.0000 | 0.9494 |

### unseen_family

| Metric | Base | Fine-tuned |
| --- | ---: | ---: |
| valid_json_rate | 0.8760 | 1.0000 |
| schema_valid_rate | 0.0000 | 1.0000 |
| sku_precision | 0.8479 | 1.0000 |
| sku_recall | 0.8074 | 0.9731 |
| sku_f1 | 0.8185 | 0.9840 |
| parent_f1 | 0.6380 | 0.9567 |
| attribute_accuracy | 0.0000 | 0.9515 |
| unmatched_f1 | 0.3108 | 1.0000 |
| page_exact_match | 0.0000 | 0.7851 |

### seen_layout

| Metric | Base | Fine-tuned |
| --- | ---: | ---: |
| valid_json_rate | 0.8473 | 1.0000 |
| schema_valid_rate | 0.0000 | 1.0000 |
| sku_precision | 0.8080 | 1.0000 |
| sku_recall | 0.7956 | 1.0000 |
| sku_f1 | 0.7943 | 1.0000 |
| parent_f1 | 0.6354 | 1.0000 |
| attribute_accuracy | 0.0000 | 0.9931 |
| unmatched_f1 | 0.2912 | 1.0000 |
| page_exact_match | 0.0000 | 0.9466 |

### unseen_layout

| Metric | Base | Fine-tuned |
| --- | ---: | ---: |
| valid_json_rate | 0.9275 | 1.0000 |
| schema_valid_rate | 0.0000 | 1.0000 |
| sku_precision | 0.9171 | 1.0000 |
| sku_recall | 0.8465 | 0.9338 |
| sku_f1 | 0.8704 | 0.9600 |
| parent_f1 | 0.6623 | 0.8986 |
| attribute_accuracy | 0.0000 | 0.9182 |
| unmatched_f1 | 0.3723 | 0.9855 |
| page_exact_match | 0.0000 | 0.6667 |

## Per layout

| Layout | Metric | Base | Fine-tuned |
| --- | --- | ---: | ---: |
| bullets | valid_json_rate | 0.8750 | 1.0000 |
| bullets | schema_valid_rate | 0.0000 | 1.0000 |
| bullets | sku_precision | 0.8614 | 1.0000 |
| bullets | sku_recall | 0.8609 | 1.0000 |
| bullets | sku_f1 | 0.8602 | 1.0000 |
| bullets | parent_f1 | 0.6506 | 1.0000 |
| bullets | attribute_accuracy | 0.0000 | 0.9861 |
| bullets | unmatched_f1 | 0.3723 | 1.0000 |
| bullets | page_exact_match | 0.0000 | 0.9583 |
| columns | valid_json_rate | 0.6757 | 1.0000 |
| columns | schema_valid_rate | 0.0000 | 1.0000 |
| columns | sku_precision | 0.6339 | 1.0000 |
| columns | sku_recall | 0.5621 | 1.0000 |
| columns | sku_f1 | 0.5792 | 1.0000 |
| columns | parent_f1 | 0.4247 | 1.0000 |
| columns | attribute_accuracy | 0.0000 | 1.0000 |
| columns | unmatched_f1 | 0.3571 | 1.0000 |
| columns | page_exact_match | 0.0000 | 0.9459 |
| inline | valid_json_rate | 1.0000 | 1.0000 |
| inline | schema_valid_rate | 0.0000 | 1.0000 |
| inline | sku_precision | 0.9201 | 1.0000 |
| inline | sku_recall | 0.9828 | 1.0000 |
| inline | sku_f1 | 0.9483 | 1.0000 |
| inline | parent_f1 | 0.9063 | 1.0000 |
| inline | attribute_accuracy | 0.0000 | 0.9832 |
| inline | unmatched_f1 | 0.1912 | 1.0000 |
| inline | page_exact_match | 0.0000 | 0.9412 |
| markdown | valid_json_rate | 0.9524 | 1.0000 |
| markdown | schema_valid_rate | 0.0000 | 1.0000 |
| markdown | sku_precision | 0.9456 | 1.0000 |
| markdown | sku_recall | 0.9269 | 1.0000 |
| markdown | sku_f1 | 0.9329 | 1.0000 |
| markdown | parent_f1 | 0.7980 | 1.0000 |
| markdown | attribute_accuracy | 0.0000 | 0.9905 |
| markdown | unmatched_f1 | 0.3964 | 1.0000 |
| markdown | page_exact_match | 0.0000 | 0.9048 |
| matrix | valid_json_rate | 0.8889 | 1.0000 |
| matrix | schema_valid_rate | 0.0000 | 1.0000 |
| matrix | sku_precision | 0.8728 | 1.0000 |
| matrix | sku_recall | 0.7215 | 0.8307 |
| matrix | sku_f1 | 0.7731 | 0.8977 |
| matrix | parent_f1 | 0.4513 | 0.7407 |
| matrix | attribute_accuracy | 0.0000 | 0.8059 |
| matrix | unmatched_f1 | 0.3347 | 0.9630 |
| matrix | page_exact_match | 0.0000 | 0.2963 |
| table | valid_json_rate | 0.8611 | 1.0000 |
| table | schema_valid_rate | 0.0000 | 1.0000 |
| table | sku_precision | 0.8456 | 1.0000 |
| table | sku_recall | 0.8151 | 1.0000 |
| table | sku_f1 | 0.8261 | 1.0000 |
| table | parent_f1 | 0.5861 | 1.0000 |
| table | attribute_accuracy | 0.0000 | 1.0000 |
| table | unmatched_f1 | 0.2638 | 1.0000 |
| table | page_exact_match | 0.0000 | 0.9444 |
