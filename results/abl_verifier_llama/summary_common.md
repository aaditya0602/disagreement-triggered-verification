# Results: abl_verifier_llama

### gsm8k

| workflow | acc % (±std) | 95% CI | tokens/item | calls/item | latency s | verifier % | acc per 1k tok |
|---|---|---|---|---|---|---|---|
| single | 79.0 (±0.0) | 71.0–87.0 | 401 | 1.00 | 8.6 | 0.0 | 1.972 |
| always | 67.0 (±0.0) | 58.0–76.0 | 2005 | 3.00 | 28.0 | 100.0 | 0.334 |
| triggered | 82.0 (±0.0) | 74.0–89.0 | 1124 | 2.25 | 14.5 | 25.0 | 0.730 |

Triggered keeps n/a% of the always-verify gain over single while using 44.0% fewer tokens than always-verify.

Disagreement rate 25.0%. P(single wrong | disagree) = 72.0%, P(single wrong | agree) = 4.0%. Agreement-but-wrong rate 3.0%. Disagreement catches 85.7% of single-agent errors. AUROC (pair disagreement) 0.884, AUROC (3-sample vote spread) nan.

| comparison | A right, B wrong | A wrong, B right | McNemar p |
|---|---|---|---|
| triggered_vs_single | 5 | 2 | 0.453 |
| triggered_vs_always | 15 | 0 | 6.1e-05 |
| always_vs_single | 5 | 17 | 0.0169 |

| verifier input (workflow) | n | final correct % |
|---|---|---|
| agree_both_right (always) | 72 | 79.2 |
| agree_both_wrong (always) | 3 | 0.0 |
| disagree_both_wrong (always) | 7 | 0.0 |
| disagree_one_right (always) | 18 | 55.6 |
| disagree_both_wrong (triggered) | 7 | 0.0 |
| disagree_one_right (triggered) | 18 | 55.6 |

| workflow | easy | medium | hard |
|---|---|---|---|
| single | 80.0 | 73.5 | 90.9 |
| always | 80.0 | 50.0 | 54.5 |
| triggered | 83.6 | 76.5 | 90.9 |
| *disagreement %* | 23.6 | 29.4 | 18.2 |

### tabmwp

| workflow | acc % (±std) | 95% CI | tokens/item | calls/item | latency s | verifier % | acc per 1k tok |
|---|---|---|---|---|---|---|---|
| single | 87.0 (±0.0) | 80.0–93.0 | 349 | 1.00 | 6.1 | 0.0 | 2.490 |
| always | 67.0 (±0.0) | 58.0–76.0 | 1734 | 3.00 | 21.8 | 100.0 | 0.386 |
| triggered | 83.0 (±0.0) | 75.0–90.0 | 985 | 2.22 | 10.7 | 22.0 | 0.843 |

Triggered keeps n/a% of the always-verify gain over single while using 43.2% fewer tokens than always-verify.

Disagreement rate 22.0%. P(single wrong | disagree) = 54.5%, P(single wrong | agree) = 1.3%. Agreement-but-wrong rate 1.0%. Disagreement catches 92.3% of single-agent errors. AUROC (pair disagreement) 0.904, AUROC (3-sample vote spread) nan.

| comparison | A right, B wrong | A wrong, B right | McNemar p |
|---|---|---|---|
| triggered_vs_single | 4 | 8 | 0.388 |
| triggered_vs_always | 16 | 0 | 3.05e-05 |
| always_vs_single | 4 | 24 | 0.00018 |

| verifier input (workflow) | n | final correct % |
|---|---|---|
| agree_both_right (always) | 77 | 79.2 |
| agree_both_wrong (always) | 1 | 0.0 |
| disagree_both_wrong (always) | 4 | 0.0 |
| disagree_one_right (always) | 18 | 33.3 |
| disagree_both_wrong (triggered) | 4 | 0.0 |
| disagree_one_right (triggered) | 18 | 33.3 |

| workflow | easy | medium | hard |
|---|---|---|---|
| single | 93.3 | 87.5 | 82.6 |
| always | 76.7 | 70.8 | 58.7 |
| triggered | 90.0 | 87.5 | 76.1 |
| *disagreement %* | 10.0 | 16.7 | 32.6 |

| workflow | numeric (n=76) | choice (n=24) |
|---|---|---|
| single | 82.9 | 100.0 |
| always | 60.5 | 87.5 |
| triggered | 77.6 | 100.0 |
| *disagreement %* | 28.9 | 0.0 |
| *agree but wrong %* | 1.3 | 0.0 |

