# Results: abl_diverse

### gsm8k

| workflow | acc % (±std) | 95% CI | tokens/item | calls/item | latency s | verifier % | acc per 1k tok |
|---|---|---|---|---|---|---|---|
| single | 79.0 (±0.0) | 71.0–87.0 | 401 | 1.00 | 8.6 | 0.0 | 1.972 |
| always | 84.0 (±0.0) | 77.0–91.0 | 1692 | 3.00 | 16.4 | 100.0 | 0.496 |
| triggered | 84.0 (±0.0) | 77.0–91.0 | 1071 | 2.23 | 12.5 | 23.0 | 0.784 |

Triggered keeps 100.0% of the always-verify gain over single while using 36.7% fewer tokens than always-verify.

Disagreement rate 23.0%. P(single wrong | disagree) = 73.9%, P(single wrong | agree) = 5.2%. Agreement-but-wrong rate 4.0%. Disagreement catches 81.0% of single-agent errors. AUROC (pair disagreement) 0.867, AUROC (3-sample vote spread) nan.

| comparison | A right, B wrong | A wrong, B right | McNemar p |
|---|---|---|---|
| triggered_vs_single | 6 | 1 | 0.125 |
| triggered_vs_always | 0 | 0 | 1 |
| always_vs_single | 6 | 1 | 0.125 |

| verifier input (workflow) | n | final correct % |
|---|---|---|
| agree_both_right (always) | 73 | 100.0 |
| agree_both_wrong (always) | 4 | 0.0 |
| disagree_both_wrong (always) | 7 | 0.0 |
| disagree_one_right (always) | 16 | 68.8 |
| disagree_both_wrong (triggered) | 7 | 0.0 |
| disagree_one_right (triggered) | 16 | 68.8 |

| workflow | easy | medium | hard |
|---|---|---|---|
| single | 80.0 | 73.5 | 90.9 |
| always | 85.5 | 82.4 | 81.8 |
| triggered | 85.5 | 82.4 | 81.8 |
| *disagreement %* | 20.0 | 26.5 | 27.3 |

### tabmwp

| workflow | acc % (±std) | 95% CI | tokens/item | calls/item | latency s | verifier % | acc per 1k tok |
|---|---|---|---|---|---|---|---|
| single | 87.0 (±0.0) | 80.0–93.0 | 349 | 1.00 | 6.1 | 0.0 | 2.490 |
| always | 86.0 (±0.0) | 79.0–93.0 | 1425 | 3.00 | 11.7 | 100.0 | 0.604 |
| triggered | 87.0 (±0.0) | 80.0–93.0 | 877 | 2.16 | 8.6 | 16.0 | 0.991 |

Triggered keeps n/a% of the always-verify gain over single while using 38.4% fewer tokens than always-verify.

Disagreement rate 16.0%. P(single wrong | disagree) = 68.8%, P(single wrong | agree) = 2.4%. Agreement-but-wrong rate 2.0%. Disagreement catches 84.6% of single-agent errors. AUROC (pair disagreement) 0.894, AUROC (3-sample vote spread) nan.

| comparison | A right, B wrong | A wrong, B right | McNemar p |
|---|---|---|---|
| triggered_vs_single | 2 | 2 | 1 |
| triggered_vs_always | 1 | 0 | 1 |
| always_vs_single | 2 | 3 | 1 |

| verifier input (workflow) | n | final correct % |
|---|---|---|
| agree_both_right (always) | 82 | 98.8 |
| agree_both_wrong (always) | 2 | 0.0 |
| disagree_both_wrong (always) | 7 | 28.6 |
| disagree_one_right (always) | 9 | 33.3 |
| disagree_both_wrong (triggered) | 7 | 28.6 |
| disagree_one_right (triggered) | 9 | 33.3 |

| workflow | easy | medium | hard |
|---|---|---|---|
| single | 93.3 | 87.5 | 82.6 |
| always | 90.0 | 95.8 | 78.3 |
| triggered | 90.0 | 95.8 | 80.4 |
| *disagreement %* | 10.0 | 16.7 | 19.6 |

| workflow | numeric (n=76) | choice (n=24) |
|---|---|---|
| single | 82.9 | 100.0 |
| always | 82.9 | 95.8 |
| triggered | 84.2 | 95.8 |
| *disagreement %* | 19.7 | 4.2 |
| *agree but wrong %* | 2.6 | 0.0 |

