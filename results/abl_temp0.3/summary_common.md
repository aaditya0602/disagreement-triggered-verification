# Results: abl_temp0.3

### gsm8k

| workflow | acc % (±std) | 95% CI | tokens/item | calls/item | latency s | verifier % | acc per 1k tok |
|---|---|---|---|---|---|---|---|
| single | 87.0 (±0.0) | 80.0–93.0 | 385 | 1.00 | 8.4 | 0.0 | 2.260 |
| always | 88.0 (±0.0) | 81.0–94.0 | 1622 | 3.00 | 15.1 | 100.0 | 0.542 |
| triggered | 88.0 (±0.0) | 81.0–94.0 | 974 | 2.16 | 11.7 | 16.0 | 0.904 |

Triggered keeps 100.0% of the always-verify gain over single while using 40.0% fewer tokens than always-verify.

Disagreement rate 16.0%. P(single wrong | disagree) = 50.0%, P(single wrong | agree) = 6.0%. Agreement-but-wrong rate 5.0%. Disagreement catches 61.5% of single-agent errors. AUROC (pair disagreement) 0.762, AUROC (3-sample vote spread) nan.

| comparison | A right, B wrong | A wrong, B right | McNemar p |
|---|---|---|---|
| triggered_vs_single | 3 | 2 | 1 |
| triggered_vs_always | 0 | 0 | 1 |
| always_vs_single | 3 | 2 | 1 |

| verifier input (workflow) | n | final correct % |
|---|---|---|
| agree_both_right (always) | 79 | 100.0 |
| agree_both_wrong (always) | 5 | 0.0 |
| disagree_both_wrong (always) | 5 | 20.0 |
| disagree_one_right (always) | 11 | 72.7 |
| disagree_both_wrong (triggered) | 5 | 20.0 |
| disagree_one_right (triggered) | 11 | 72.7 |

| workflow | easy | medium | hard |
|---|---|---|---|
| single | 92.7 | 76.5 | 90.9 |
| always | 90.9 | 82.4 | 90.9 |
| triggered | 90.9 | 82.4 | 90.9 |
| *disagreement %* | 12.7 | 20.6 | 18.2 |

### tabmwp

| workflow | acc % (±std) | 95% CI | tokens/item | calls/item | latency s | verifier % | acc per 1k tok |
|---|---|---|---|---|---|---|---|
| single | 88.0 (±0.0) | 82.0–94.0 | 348 | 1.00 | 6.4 | 0.0 | 2.530 |
| always | 89.0 (±0.0) | 82.0–95.0 | 1424 | 3.00 | 11.5 | 100.0 | 0.625 |
| triggered | 89.0 (±0.0) | 82.0–95.0 | 895 | 2.18 | 8.9 | 18.0 | 0.994 |

Triggered keeps 100.0% of the always-verify gain over single while using 37.1% fewer tokens than always-verify.

Disagreement rate 18.0%. P(single wrong | disagree) = 61.1%, P(single wrong | agree) = 1.2%. Agreement-but-wrong rate 1.0%. Disagreement catches 91.7% of single-agent errors. AUROC (pair disagreement) 0.919, AUROC (3-sample vote spread) nan.

| comparison | A right, B wrong | A wrong, B right | McNemar p |
|---|---|---|---|
| triggered_vs_single | 3 | 2 | 1 |
| triggered_vs_always | 0 | 0 | 1 |
| always_vs_single | 3 | 2 | 1 |

| verifier input (workflow) | n | final correct % |
|---|---|---|
| agree_both_right (always) | 81 | 100.0 |
| agree_both_wrong (always) | 1 | 0.0 |
| disagree_both_wrong (always) | 4 | 0.0 |
| disagree_one_right (always) | 14 | 57.1 |
| disagree_both_wrong (triggered) | 4 | 0.0 |
| disagree_one_right (triggered) | 14 | 57.1 |

| workflow | easy | medium | hard |
|---|---|---|---|
| single | 96.7 | 83.3 | 84.8 |
| always | 96.7 | 91.7 | 82.6 |
| triggered | 96.7 | 91.7 | 82.6 |
| *disagreement %* | 6.7 | 33.3 | 17.4 |

| workflow | numeric (n=76) | choice (n=24) |
|---|---|---|
| single | 85.5 | 95.8 |
| always | 85.5 | 100.0 |
| triggered | 85.5 | 100.0 |
| *disagreement %* | 19.7 | 12.5 |
| *agree but wrong %* | 1.3 | 0.0 |

