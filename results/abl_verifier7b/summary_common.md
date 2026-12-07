# Results: abl_verifier7b

### gsm8k

| workflow | acc % (±std) | 95% CI | tokens/item | calls/item | latency s | verifier % | acc per 1k tok |
|---|---|---|---|---|---|---|---|
| single | 79.0 (±0.0) | 71.0–87.0 | 401 | 1.00 | 8.6 | 0.0 | 1.972 |
| always | 85.0 (±0.0) | 78.0–92.0 | 1679 | 3.00 | 22.4 | 100.0 | 0.506 |
| triggered | 85.0 (±0.0) | 78.0–92.0 | 1074 | 2.25 | 15.6 | 25.0 | 0.792 |

Triggered keeps 100.0% of the always-verify gain over single while using 36.1% fewer tokens than always-verify.

Disagreement rate 25.0%. P(single wrong | disagree) = 72.0%, P(single wrong | agree) = 4.0%. Agreement-but-wrong rate 3.0%. Disagreement catches 85.7% of single-agent errors. AUROC (pair disagreement) 0.884, AUROC (3-sample vote spread) nan.

| comparison | A right, B wrong | A wrong, B right | McNemar p |
|---|---|---|---|
| triggered_vs_single | 8 | 2 | 0.109 |
| triggered_vs_always | 0 | 0 | 1 |
| always_vs_single | 8 | 2 | 0.109 |

| verifier input (workflow) | n | final correct % |
|---|---|---|
| agree_both_right (always) | 72 | 100.0 |
| agree_both_wrong (always) | 3 | 0.0 |
| disagree_both_wrong (always) | 7 | 14.3 |
| disagree_one_right (always) | 18 | 66.7 |
| disagree_both_wrong (triggered) | 7 | 14.3 |
| disagree_one_right (triggered) | 18 | 66.7 |

| workflow | easy | medium | hard |
|---|---|---|---|
| single | 80.0 | 73.5 | 90.9 |
| always | 87.3 | 82.4 | 81.8 |
| triggered | 87.3 | 82.4 | 81.8 |
| *disagreement %* | 23.6 | 29.4 | 18.2 |

### tabmwp

| workflow | acc % (±std) | 95% CI | tokens/item | calls/item | latency s | verifier % | acc per 1k tok |
|---|---|---|---|---|---|---|---|
| single | 87.0 (±0.0) | 80.0–93.0 | 349 | 1.00 | 6.1 | 0.0 | 2.490 |
| always | 92.0 (±0.0) | 86.0–97.0 | 1434 | 3.00 | 15.7 | 100.0 | 0.642 |
| triggered | 93.0 (±0.0) | 87.0–98.0 | 937 | 2.22 | 11.0 | 22.0 | 0.993 |

Triggered keeps 120.0% of the always-verify gain over single while using 34.7% fewer tokens than always-verify.

Disagreement rate 22.0%. P(single wrong | disagree) = 54.5%, P(single wrong | agree) = 1.3%. Agreement-but-wrong rate 1.0%. Disagreement catches 92.3% of single-agent errors. AUROC (pair disagreement) 0.904, AUROC (3-sample vote spread) nan.

| comparison | A right, B wrong | A wrong, B right | McNemar p |
|---|---|---|---|
| triggered_vs_single | 6 | 0 | 0.0312 |
| triggered_vs_always | 1 | 0 | 1 |
| always_vs_single | 6 | 1 | 0.125 |

| verifier input (workflow) | n | final correct % |
|---|---|---|
| agree_both_right (always) | 77 | 98.7 |
| agree_both_wrong (always) | 1 | 0.0 |
| disagree_both_wrong (always) | 4 | 50.0 |
| disagree_one_right (always) | 18 | 77.8 |
| disagree_both_wrong (triggered) | 4 | 50.0 |
| disagree_one_right (triggered) | 18 | 77.8 |

| workflow | easy | medium | hard |
|---|---|---|---|
| single | 93.3 | 87.5 | 82.6 |
| always | 93.3 | 100.0 | 87.0 |
| triggered | 96.7 | 100.0 | 87.0 |
| *disagreement %* | 10.0 | 16.7 | 32.6 |

| workflow | numeric (n=76) | choice (n=24) |
|---|---|---|
| single | 82.9 | 100.0 |
| always | 90.8 | 95.8 |
| triggered | 90.8 | 100.0 |
| *disagreement %* | 28.9 | 0.0 |
| *agree but wrong %* | 1.3 | 0.0 |

