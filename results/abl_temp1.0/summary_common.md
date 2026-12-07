# Results: abl_temp1.0

### gsm8k

| workflow | acc % (±std) | 95% CI | tokens/item | calls/item | latency s | verifier % | acc per 1k tok |
|---|---|---|---|---|---|---|---|
| single | 82.0 (±0.0) | 74.0–89.0 | 395 | 1.00 | 8.5 | 0.0 | 2.076 |
| always | 82.0 (±0.0) | 74.0–89.0 | 1754 | 3.00 | 18.0 | 100.0 | 0.467 |
| triggered | 83.0 (±0.0) | 75.0–90.0 | 1101 | 2.25 | 13.0 | 25.0 | 0.754 |

Triggered keeps n/a% of the always-verify gain over single while using 37.2% fewer tokens than always-verify.

Disagreement rate 25.0%. P(single wrong | disagree) = 64.0%, P(single wrong | agree) = 2.7%. Agreement-but-wrong rate 2.0%. Disagreement catches 88.9% of single-agent errors. AUROC (pair disagreement) 0.890, AUROC (3-sample vote spread) nan.

| comparison | A right, B wrong | A wrong, B right | McNemar p |
|---|---|---|---|
| triggered_vs_single | 4 | 3 | 1 |
| triggered_vs_always | 1 | 0 | 1 |
| always_vs_single | 4 | 4 | 1 |

| verifier input (workflow) | n | final correct % |
|---|---|---|
| agree_both_right (always) | 73 | 98.6 |
| agree_both_wrong (always) | 2 | 0.0 |
| disagree_both_wrong (always) | 6 | 16.7 |
| disagree_one_right (always) | 19 | 47.4 |
| disagree_both_wrong (triggered) | 6 | 16.7 |
| disagree_one_right (triggered) | 19 | 47.4 |

| workflow | easy | medium | hard |
|---|---|---|---|
| single | 81.8 | 82.4 | 81.8 |
| always | 85.5 | 76.5 | 81.8 |
| triggered | 85.5 | 79.4 | 81.8 |
| *disagreement %* | 21.8 | 29.4 | 27.3 |

### tabmwp

| workflow | acc % (±std) | 95% CI | tokens/item | calls/item | latency s | verifier % | acc per 1k tok |
|---|---|---|---|---|---|---|---|
| single | 83.0 (±0.0) | 76.0–90.0 | 354 | 1.00 | 6.4 | 0.0 | 2.343 |
| always | 87.0 (±0.0) | 80.0–93.0 | 1452 | 3.00 | 11.8 | 100.0 | 0.599 |
| triggered | 87.0 (±0.0) | 80.0–93.0 | 915 | 2.19 | 9.1 | 19.0 | 0.951 |

Triggered keeps 100.0% of the always-verify gain over single while using 37.0% fewer tokens than always-verify.

Disagreement rate 19.0%. P(single wrong | disagree) = 78.9%, P(single wrong | agree) = 2.5%. Agreement-but-wrong rate 2.0%. Disagreement catches 88.2% of single-agent errors. AUROC (pair disagreement) 0.917, AUROC (3-sample vote spread) nan.

| comparison | A right, B wrong | A wrong, B right | McNemar p |
|---|---|---|---|
| triggered_vs_single | 7 | 3 | 0.344 |
| triggered_vs_always | 0 | 0 | 1 |
| always_vs_single | 7 | 3 | 0.344 |

| verifier input (workflow) | n | final correct % |
|---|---|---|
| agree_both_right (always) | 79 | 100.0 |
| agree_both_wrong (always) | 2 | 0.0 |
| disagree_both_wrong (always) | 7 | 14.3 |
| disagree_one_right (always) | 12 | 58.3 |
| disagree_both_wrong (triggered) | 7 | 14.3 |
| disagree_one_right (triggered) | 12 | 58.3 |

| workflow | easy | medium | hard |
|---|---|---|---|
| single | 86.7 | 87.5 | 78.3 |
| always | 90.0 | 95.8 | 80.4 |
| triggered | 90.0 | 95.8 | 80.4 |
| *disagreement %* | 16.7 | 8.3 | 26.1 |

| workflow | numeric (n=76) | choice (n=24) |
|---|---|---|
| single | 80.3 | 91.7 |
| always | 82.9 | 100.0 |
| triggered | 82.9 | 100.0 |
| *disagreement %* | 22.4 | 8.3 |
| *agree but wrong %* | 2.6 | 0.0 |

