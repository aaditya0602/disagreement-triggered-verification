# Results: abl_model1.5b

### gsm8k

| workflow | acc % (±std) | 95% CI | tokens/item | calls/item | latency s | verifier % | acc per 1k tok |
|---|---|---|---|---|---|---|---|
| single | 59.0 (±0.0) | 49.0–69.0 | 322 | 1.00 | 3.5 | 0.0 | 1.832 |
| always | 59.0 (±0.0) | 49.0–69.0 | 1223 | 3.00 | 4.8 | 100.0 | 0.483 |
| triggered | 59.0 (±0.0) | 49.0–69.0 | 923 | 2.46 | 4.4 | 46.0 | 0.639 |

Triggered keeps n/a% of the always-verify gain over single while using 24.5% fewer tokens than always-verify.

Disagreement rate 46.0%. P(single wrong | disagree) = 76.1%, P(single wrong | agree) = 11.1%. Agreement-but-wrong rate 6.0%. Disagreement catches 85.4% of single-agent errors. AUROC (pair disagreement) 0.834, AUROC (3-sample vote spread) nan.

| comparison | A right, B wrong | A wrong, B right | McNemar p |
|---|---|---|---|
| triggered_vs_single | 0 | 0 | 1 |
| triggered_vs_always | 0 | 0 | 1 |
| always_vs_single | 0 | 0 | 1 |

| verifier input (workflow) | n | final correct % |
|---|---|---|
| agree_both_right (always) | 48 | 100.0 |
| agree_both_wrong (always) | 6 | 0.0 |
| disagree_both_wrong (always) | 21 | 0.0 |
| disagree_one_right (always) | 25 | 44.0 |
| disagree_both_wrong (triggered) | 21 | 0.0 |
| disagree_one_right (triggered) | 25 | 44.0 |

| workflow | easy | medium | hard |
|---|---|---|---|
| single | 63.6 | 50.0 | 63.6 |
| always | 63.6 | 50.0 | 63.6 |
| triggered | 63.6 | 50.0 | 63.6 |
| *disagreement %* | 41.8 | 52.9 | 45.5 |

### tabmwp

| workflow | acc % (±std) | 95% CI | tokens/item | calls/item | latency s | verifier % | acc per 1k tok |
|---|---|---|---|---|---|---|---|
| single | 65.0 (±0.0) | 55.0–74.0 | 280 | 1.00 | 2.4 | 0.0 | 2.324 |
| always | 64.0 (±0.0) | 55.0–73.0 | 1006 | 3.00 | 3.2 | 100.0 | 0.636 |
| triggered | 64.0 (±0.0) | 55.0–73.0 | 738 | 2.40 | 2.8 | 40.0 | 0.867 |

Triggered keeps n/a% of the always-verify gain over single while using 26.7% fewer tokens than always-verify.

Disagreement rate 40.0%. P(single wrong | disagree) = 65.0%, P(single wrong | agree) = 15.0%. Agreement-but-wrong rate 9.0%. Disagreement catches 74.3% of single-agent errors. AUROC (pair disagreement) 0.764, AUROC (3-sample vote spread) nan.

| comparison | A right, B wrong | A wrong, B right | McNemar p |
|---|---|---|---|
| triggered_vs_single | 1 | 2 | 1 |
| triggered_vs_always | 0 | 0 | 1 |
| always_vs_single | 1 | 2 | 1 |

| verifier input (workflow) | n | final correct % |
|---|---|---|
| agree_both_right (always) | 51 | 100.0 |
| agree_both_wrong (always) | 9 | 0.0 |
| disagree_both_wrong (always) | 16 | 0.0 |
| disagree_one_right (always) | 24 | 54.2 |
| disagree_both_wrong (triggered) | 16 | 0.0 |
| disagree_one_right (triggered) | 24 | 54.2 |

| workflow | easy | medium | hard |
|---|---|---|---|
| single | 73.3 | 79.2 | 52.2 |
| always | 66.7 | 79.2 | 54.3 |
| triggered | 66.7 | 79.2 | 54.3 |
| *disagreement %* | 43.3 | 33.3 | 41.3 |

| workflow | numeric (n=76) | choice (n=24) |
|---|---|---|
| single | 61.8 | 75.0 |
| always | 61.8 | 70.8 |
| triggered | 61.8 | 70.8 |
| *disagreement %* | 39.5 | 41.7 |
| *agree but wrong %* | 9.2 | 8.3 |

