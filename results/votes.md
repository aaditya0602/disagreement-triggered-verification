# Vote ablation (seed 0, first 100 questions)

| setting | GSM8K acc % | tokens | TabMWP acc % | tokens |
|---|---|---|---|---|
| Qwen2.5-3B alone | 79.0 | 401 | 87.0 | 349 |
| Llama-3.2-3B alone | 79.0 | -- | 69.0 | -- |
| Gemma-2-2B alone | 57.0 | -- | 58.0 | -- |
| 3 votes, Qwen only | 86.0 | 1180 | 88.0 | 1043 |
| 5 votes, Qwen only | 88.0 | 1970 | 91.0 | 1733 |
| 3 votes, one per model | 84.0 | 1038 | 84.0 | 935 |
| Triggered vote (Qwen) | 86.0 | 900 | 88.0 | 795 |

sc3: all three agree but wrong 2.0% (GSM8K), 0.0% (TabMWP); some disagreement 31.0% / 30.0%.

mixed3: all three agree but wrong 1.0% (GSM8K), 1.0% (TabMWP); some disagreement 52.0% / 48.0%.
