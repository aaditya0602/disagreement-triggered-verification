# Results: main

### gsm8k

| workflow | acc % (±std) | 95% CI | tokens/item | calls/item | latency s | verifier % | acc per 1k tok |
|---|---|---|---|---|---|---|---|
| single | 84.0 (±1.1) | 79.1–88.7 | 387 | 1.00 | 8.6 | 0.0 | 2.171 |
| sc3 | 88.0 (±1.6) | 83.3–92.7 | 1156 | 3.00 | 9.7 | 0.0 | 0.761 |
| always | 86.7 (±0.9) | 81.8–91.1 | 1664 | 3.00 | 16.5 | 100.0 | 0.521 |
| triggered | 86.9 (±1.1) | 82.0–91.3 | 1026 | 2.20 | 12.5 | 20.4 | 0.847 |
| triggered_vote | 88.0 (±1.6) | 83.1–92.4 | 862 | 2.20 | 9.4 | 0.0 | 1.021 |

Triggered keeps 108.3% of the always-verify gain over single while using 38.4% fewer tokens than always-verify.

Disagreement rate 20.4%. P(single wrong | disagree) = 62.0%, P(single wrong | agree) = 4.2%. Agreement-but-wrong rate 3.3%. Disagreement catches 79.2% of single-agent errors. AUROC (pair disagreement) 0.850, AUROC (3-sample vote spread) 0.894.

| comparison | A right, B wrong | A wrong, B right | McNemar p |
|---|---|---|---|
| triggered_vs_single | 19 | 6 | 0.0146 |
| triggered_vs_always | 1 | 0 | 1 |
| triggered_vs_sc3 | 13 | 18 | 0.473 |
| always_vs_single | 19 | 7 | 0.029 |
| triggered_vote_vs_sc3 | 0 | 0 | 1 |
| triggered_vote_vs_triggered | 18 | 13 | 0.473 |

| verifier input (workflow) | n | final correct % |
|---|---|---|
| agree_both_right (always) | 343 | 99.7 |
| agree_both_wrong (always) | 15 | 0.0 |
| disagree_both_wrong (always) | 21 | 4.8 |
| disagree_one_right (always) | 71 | 66.2 |
| disagree_both_wrong (triggered) | 21 | 4.8 |
| disagree_one_right (triggered) | 71 | 66.2 |

| workflow | easy | medium | hard |
|---|---|---|---|
| single | 86.9 | 78.9 | 84.3 |
| sc3 | 90.5 | 84.4 | 86.3 |
| always | 88.9 | 83.0 | 86.3 |
| triggered | 89.3 | 83.0 | 86.3 |
| triggered_vote | 90.5 | 84.4 | 86.3 |
| *disagreement %* | 17.1 | 25.9 | 21.6 |

### tabmwp

| workflow | acc % (±std) | 95% CI | tokens/item | calls/item | latency s | verifier % | acc per 1k tok |
|---|---|---|---|---|---|---|---|
| single | 87.3 (±0.5) | 82.9–91.3 | 350 | 1.00 | 6.7 | 0.0 | 2.492 |
| sc3 | 89.1 (±0.6) | 84.7–92.9 | 1050 | 3.00 | 7.7 | 0.0 | 0.849 |
| always | 86.9 (±1.3) | 82.4–91.1 | 1464 | 3.00 | 13.1 | 100.0 | 0.593 |
| triggered | 88.2 (±0.8) | 83.8–92.2 | 929 | 2.20 | 10.0 | 19.6 | 0.950 |
| triggered_vote | 89.1 (±0.6) | 84.7–92.9 | 788 | 2.20 | 7.5 | 0.0 | 1.131 |

Triggered keeps n/a% of the always-verify gain over single while using 36.6% fewer tokens than always-verify.

Disagreement rate 19.6%. P(single wrong | disagree) = 59.1%, P(single wrong | agree) = 1.4%. Agreement-but-wrong rate 1.1%. Disagreement catches 91.2% of single-agent errors. AUROC (pair disagreement) 0.910, AUROC (3-sample vote spread) 0.927.

| comparison | A right, B wrong | A wrong, B right | McNemar p |
|---|---|---|---|
| triggered_vs_single | 14 | 10 | 0.541 |
| triggered_vs_always | 6 | 0 | 0.0312 |
| triggered_vs_sc3 | 9 | 13 | 0.523 |
| always_vs_single | 14 | 16 | 0.856 |
| triggered_vote_vs_sc3 | 0 | 0 | 1 |
| triggered_vote_vs_triggered | 13 | 9 | 0.523 |

| verifier input (workflow) | n | final correct % |
|---|---|---|
| agree_both_right (always) | 357 | 98.3 |
| agree_both_wrong (always) | 5 | 0.0 |
| disagree_both_wrong (always) | 24 | 4.2 |
| disagree_one_right (always) | 64 | 60.9 |
| disagree_both_wrong (triggered) | 24 | 4.2 |
| disagree_one_right (triggered) | 64 | 60.9 |

| workflow | easy | medium | hard |
|---|---|---|---|
| single | 88.9 | 89.5 | 85.1 |
| sc3 | 92.4 | 92.4 | 85.1 |
| always | 88.2 | 93.3 | 82.6 |
| triggered | 90.3 | 95.2 | 83.1 |
| triggered_vote | 92.4 | 92.4 | 85.1 |
| *disagreement %* | 13.9 | 18.1 | 24.4 |

| workflow | numeric (n=336) | choice (n=114) |
|---|---|---|
| single | 84.5 | 95.6 |
| sc3 | 86.0 | 98.2 |
| always | 84.5 | 93.9 |
| triggered | 84.8 | 98.2 |
| triggered_vote | 86.0 | 98.2 |
| *disagreement %* | 24.1 | 6.1 |
| *agree but wrong %* | 1.5 | 0.0 |

