#!/usr/bin/env bash
# ablations on seed 0, first 100 questions per dataset
set -e
PY=${PY:-python}
WF="--workflows single always triggered --n 100 --seeds 0 --workers 1"
for ds in gsm8k tabmwp; do
  $PY -m dtv.run --dataset $ds $WF --tag abl_temp0.3 --temperature 0.3
  $PY -m dtv.run --dataset $ds $WF --tag abl_temp1.0 --temperature 1.0
  $PY -m dtv.run --dataset $ds $WF --tag abl_diverse --diverse
  $PY -m dtv.run --dataset $ds $WF --tag abl_verifier7b --verifier-model qwen2.5:7b
  $PY -m dtv.run --dataset $ds $WF --tag abl_model1.5b --model qwen2.5:1.5b
  $PY -m dtv.run --dataset $ds $WF --tag abl_verifier_llama --verifier-model llama3.2:3b
  $PY -m dtv.run --dataset $ds --n 100 --seeds 0 --workers 1 --tag abl_votes --workflows single sc3 sc5 triggered_vote mixed3
done
$PY scripts/vote_ablation.py
$PY -m dtv.analysis --tags main abl_temp0.3 abl_temp1.0 abl_diverse abl_verifier7b abl_verifier_llama abl_model1.5b \
    --first-seed-only --common-items
$PY -m dtv.plots --tag main --ablations
