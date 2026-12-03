# Results: main

### gsm8k

| workflow | acc % (±std) | 95% CI | tokens/item | calls/item | latency s | verifier % | acc per 1k tok |
|---|---|---|---|---|---|---|---|
| single | 82.7 (±0.0) | 76.7–88.7 | 394 | 1.00 | 8.5 | 0.0 | 2.099 |
| sc3 | 88.0 (±0.0) | 82.7–93.3 | 1159 | 3.00 | 9.4 | 0.0 | 0.759 |
| always | 85.3 (±0.0) | 79.3–90.7 | 1673 | 3.00 | 15.9 | 100.0 | 0.510 |
| triggered | 85.3 (±0.0) | 79.3–90.7 | 1046 | 2.21 | 12.3 | 21.3 | 0.816 |
| triggered_vote | 88.0 (±0.0) | 82.7–93.3 | 870 | 2.21 | 9.1 | 0.0 | 1.012 |

Triggered keeps 100.0% of the always-verify gain over single while using 37.5% fewer tokens than always-verify.

Disagreement rate 21.3%. P(single wrong | disagree) = 71.9%, P(single wrong | agree) = 2.5%. Agreement-but-wrong rate 2.0%. Disagreement catches 88.5% of single-agent errors. AUROC (pair disagreement) 0.906, AUROC (3-sample vote spread) 0.916.

| comparison | A right, B wrong | A wrong, B right | McNemar p |
|---|---|---|---|
| triggered_vs_single | 5 | 1 | 0.219 |
| triggered_vs_always | 0 | 0 | 1 |
| triggered_vs_sc3 | 3 | 7 | 0.344 |
| always_vs_single | 5 | 1 | 0.219 |
| triggered_vote_vs_sc3 | 0 | 0 | 1 |
| triggered_vote_vs_triggered | 7 | 3 | 0.344 |

| verifier input (workflow) | n | final correct % |
|---|---|---|
| agree_both_right (always) | 115 | 100.0 |
| agree_both_wrong (always) | 3 | 0.0 |
| disagree_both_wrong (always) | 11 | 9.1 |
| disagree_one_right (always) | 21 | 57.1 |
| disagree_both_wrong (triggered) | 11 | 9.1 |
| disagree_one_right (triggered) | 21 | 57.1 |

| workflow | easy | medium | hard |
|---|---|---|---|
| single | 85.7 | 75.5 | 88.2 |
| sc3 | 90.5 | 85.7 | 82.4 |
| always | 88.1 | 79.6 | 88.2 |
| triggered | 88.1 | 79.6 | 88.2 |
| triggered_vote | 90.5 | 85.7 | 82.4 |
| *disagreement %* | 16.7 | 30.6 | 17.6 |

### tabmwp

| workflow | acc % (±std) | 95% CI | tokens/item | calls/item | latency s | verifier % | acc per 1k tok |
|---|---|---|---|---|---|---|---|
| single | 88.0 (±0.0) | 82.7–92.7 | 350 | 1.00 | 6.7 | 0.0 | 2.511 |
| sc3 | 88.7 (±0.0) | 83.3–93.3 | 1053 | 3.00 | 7.9 | 0.0 | 0.842 |
| always | 88.7 (±0.0) | 83.3–93.3 | 1477 | 3.00 | 13.3 | 100.0 | 0.600 |
| triggered | 89.3 (±0.0) | 84.0–94.0 | 952 | 2.21 | 10.2 | 21.3 | 0.939 |
| triggered_vote | 87.3 (±0.0) | 82.0–92.0 | 800 | 2.22 | 7.6 | 0.0 | 1.091 |

Triggered keeps 200.0% of the always-verify gain over single while using 35.6% fewer tokens than always-verify.

Disagreement rate 21.3%. P(single wrong | disagree) = 53.1%, P(single wrong | agree) = 0.8%. Agreement-but-wrong rate 0.7%. Disagreement catches 94.4% of single-agent errors. AUROC (pair disagreement) 0.915, AUROC (3-sample vote spread) 0.932.

| comparison | A right, B wrong | A wrong, B right | McNemar p |
|---|---|---|---|
| triggered_vs_single | 5 | 3 | 0.727 |
| triggered_vs_always | 1 | 0 | 1 |
| triggered_vs_sc3 | 5 | 4 | 1 |
| always_vs_single | 5 | 4 | 1 |
| triggered_vote_vs_sc3 | 0 | 2 | 0.5 |
| triggered_vote_vs_triggered | 4 | 7 | 0.549 |

| verifier input (workflow) | n | final correct % |
|---|---|---|
| agree_both_right (always) | 117 | 99.1 |
| agree_both_wrong (always) | 1 | 0.0 |
| disagree_both_wrong (always) | 7 | 0.0 |
| disagree_one_right (always) | 25 | 68.0 |
| disagree_both_wrong (triggered) | 7 | 0.0 |
| disagree_one_right (triggered) | 25 | 68.0 |

| workflow | easy | medium | hard |
|---|---|---|---|
| single | 89.6 | 91.4 | 85.1 |
| sc3 | 93.8 | 91.4 | 83.6 |
| always | 89.6 | 100.0 | 82.1 |
| triggered | 91.7 | 100.0 | 82.1 |
| triggered_vote | 91.7 | 91.4 | 82.1 |
| *disagreement %* | 14.6 | 20.0 | 26.9 |

