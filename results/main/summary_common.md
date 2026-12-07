# Results: main

### gsm8k

| workflow | acc % (±std) | 95% CI | tokens/item | calls/item | latency s | verifier % | acc per 1k tok |
|---|---|---|---|---|---|---|---|
| single | 79.0 (±0.0) | 71.0–87.0 | 401 | 1.00 | 8.6 | 0.0 | 1.972 |
| sc3 | 86.0 (±0.0) | 79.0–92.0 | 1180 | 3.00 | 9.7 | 0.0 | 0.729 |
| always | 82.0 (±0.0) | 74.0–89.0 | 1730 | 3.00 | 17.1 | 100.0 | 0.474 |
| triggered | 82.0 (±0.0) | 74.0–89.0 | 1100 | 2.25 | 13.0 | 25.0 | 0.745 |
| triggered_vote | 86.0 (±0.0) | 79.0–92.0 | 900 | 2.25 | 9.4 | 0.0 | 0.956 |

Triggered keeps 100.0% of the always-verify gain over single while using 36.4% fewer tokens than always-verify.

Disagreement rate 25.0%. P(single wrong | disagree) = 72.0%, P(single wrong | agree) = 4.0%. Agreement-but-wrong rate 3.0%. Disagreement catches 85.7% of single-agent errors. AUROC (pair disagreement) 0.884, AUROC (3-sample vote spread) 0.892.

| comparison | A right, B wrong | A wrong, B right | McNemar p |
|---|---|---|---|
| triggered_vs_single | 4 | 1 | 0.375 |
| triggered_vs_always | 0 | 0 | 1 |
| triggered_vs_sc3 | 2 | 6 | 0.289 |
| always_vs_single | 4 | 1 | 0.375 |
| triggered_vote_vs_sc3 | 0 | 0 | 1 |
| triggered_vote_vs_triggered | 6 | 2 | 0.289 |

| verifier input (workflow) | n | final correct % |
|---|---|---|
| agree_both_right (always) | 72 | 100.0 |
| agree_both_wrong (always) | 3 | 0.0 |
| disagree_both_wrong (always) | 7 | 0.0 |
| disagree_one_right (always) | 18 | 55.6 |
| disagree_both_wrong (triggered) | 7 | 0.0 |
| disagree_one_right (triggered) | 18 | 55.6 |

| workflow | easy | medium | hard |
|---|---|---|---|
| single | 80.0 | 73.5 | 90.9 |
| sc3 | 87.3 | 85.3 | 81.8 |
| always | 83.6 | 76.5 | 90.9 |
| triggered | 83.6 | 76.5 | 90.9 |
| triggered_vote | 87.3 | 85.3 | 81.8 |
| *disagreement %* | 23.6 | 29.4 | 18.2 |

### tabmwp

| workflow | acc % (±std) | 95% CI | tokens/item | calls/item | latency s | verifier % | acc per 1k tok |
|---|---|---|---|---|---|---|---|
| single | 87.0 (±0.0) | 80.0–93.0 | 349 | 1.00 | 6.1 | 0.0 | 2.490 |
| sc3 | 88.0 (±0.0) | 81.0–94.0 | 1043 | 3.00 | 6.8 | 0.0 | 0.844 |
| always | 87.0 (±0.0) | 80.0–93.0 | 1472 | 3.00 | 11.9 | 100.0 | 0.591 |
| triggered | 88.0 (±0.0) | 81.0–94.0 | 954 | 2.22 | 9.2 | 22.0 | 0.923 |
| triggered_vote | 88.0 (±0.0) | 81.0–94.0 | 795 | 2.22 | 6.7 | 0.0 | 1.107 |

Triggered keeps n/a% of the always-verify gain over single while using 35.2% fewer tokens than always-verify.

Disagreement rate 22.0%. P(single wrong | disagree) = 54.5%, P(single wrong | agree) = 1.3%. Agreement-but-wrong rate 1.0%. Disagreement catches 92.3% of single-agent errors. AUROC (pair disagreement) 0.904, AUROC (3-sample vote spread) 0.919.

| comparison | A right, B wrong | A wrong, B right | McNemar p |
|---|---|---|---|
| triggered_vs_single | 4 | 3 | 1 |
| triggered_vs_always | 1 | 0 | 1 |
| triggered_vs_sc3 | 4 | 4 | 1 |
| always_vs_single | 4 | 4 | 1 |
| triggered_vote_vs_sc3 | 0 | 0 | 1 |
| triggered_vote_vs_triggered | 4 | 4 | 1 |

| verifier input (workflow) | n | final correct % |
|---|---|---|
| agree_both_right (always) | 77 | 98.7 |
| agree_both_wrong (always) | 1 | 0.0 |
| disagree_both_wrong (always) | 4 | 0.0 |
| disagree_one_right (always) | 18 | 61.1 |
| disagree_both_wrong (triggered) | 4 | 0.0 |
| disagree_one_right (triggered) | 18 | 61.1 |

| workflow | easy | medium | hard |
|---|---|---|---|
| single | 93.3 | 87.5 | 82.6 |
| sc3 | 96.7 | 91.7 | 80.4 |
| always | 90.0 | 100.0 | 78.3 |
| triggered | 93.3 | 100.0 | 78.3 |
| triggered_vote | 96.7 | 91.7 | 80.4 |
| *disagreement %* | 10.0 | 16.7 | 32.6 |

| workflow | numeric (n=76) | choice (n=24) |
|---|---|---|
| single | 82.9 | 100.0 |
| sc3 | 84.2 | 100.0 |
| always | 84.2 | 95.8 |
| triggered | 84.2 | 100.0 |
| triggered_vote | 84.2 | 100.0 |
| *disagreement %* | 28.9 | 0.0 |
| *agree but wrong %* | 1.3 | 0.0 |

