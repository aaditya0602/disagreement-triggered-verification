#!/usr/bin/env bash
# main experiment: 5 workflows x 2 datasets x 150 questions x 3 seeds
set -e
PY=${PY:-python}
for ds in gsm8k tabmwp; do $PY -m dtv.run --dataset $ds --n 150 --seeds 0 1 2 --tag main --workflows single sc3 always triggered --workers 1; done
for ds in gsm8k tabmwp; do $PY -m dtv.run --dataset $ds --n 150 --seeds 0 1 2 --tag main --workflows triggered_vote --records-file records_vote.jsonl --workers 1; done
$PY -m dtv.analysis --tags main
$PY -m dtv.plots --tag main
