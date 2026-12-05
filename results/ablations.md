# Ablations

| setting | dataset | single acc % | triggered acc % | always acc % | disagreement % | triggered tokens | always tokens |
|---|---|---|---|---|---|---|---|
| main | gsm8k | 79.0 | 82.0 | 82.0 | 25.0 | 1100 | 1730 |
| main | tabmwp | 87.0 | 88.0 | 87.0 | 22.0 | 954 | 1472 |
| abl_temp0.3 | gsm8k | 87.0 | 88.0 | 88.0 | 16.0 | 974 | 1622 |
| abl_temp0.3 | tabmwp | 88.0 | 89.0 | 89.0 | 18.0 | 895 | 1424 |
| abl_temp1.0 | gsm8k | 82.0 | 83.0 | 82.0 | 25.0 | 1101 | 1754 |
| abl_temp1.0 | tabmwp | 83.0 | 87.0 | 87.0 | 19.0 | 915 | 1452 |
| abl_diverse | gsm8k | 79.0 | 84.0 | 84.0 | 23.0 | 1071 | 1692 |
| abl_diverse | tabmwp | 87.0 | 87.0 | 86.0 | 16.0 | 877 | 1425 |
| abl_verifier7b | gsm8k | 79.0 | 85.0 | 85.0 | 25.0 | 1074 | 1679 |
| abl_verifier7b | tabmwp | 87.0 | 93.0 | 92.0 | 22.0 | 937 | 1434 |
| abl_verifier_llama | gsm8k | 79.0 | 82.0 | 67.0 | 25.0 | 1124 | 2005 |
| abl_verifier_llama | tabmwp | 87.0 | 83.0 | 67.0 | 22.0 | 985 | 1734 |
| abl_model1.5b | gsm8k | 59.0 | 59.0 | 59.0 | 46.0 | 923 | 1223 |
| abl_model1.5b | tabmwp | 65.0 | 64.0 | 64.0 | 40.0 | 738 | 1006 |
