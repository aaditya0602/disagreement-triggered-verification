# Analysis notes

Notes on how the final numbers were produced and what to keep in mind when reading them.

## What the numbers are computed over

* Main run: the first 150 questions of each 300-question sample, 3 seeds (0, 1, 2), so 450 question-seed
  pairs per dataset. `python -m dtv.analysis --tags main` writes `results/main/summary.{md,json}`.
* Ablations: seed 0 and the first 100 questions only. The ablation comparison is run with
  `--first-seed-only --common-items`, so the "main" row in `results/ablations.md` is the main run cut down to
  the same questions and seed. That is why it differs from the main table (79% vs 84% for the single agent on
  GSM8K). Restricted runs write `summary_common.*` so they never replace the full `summary.*`.

## Main takeaways

* Disagreement between two solvers is a strong error signal: AUROC 0.85 (GSM8K) and 0.91 (TabMWP). Counting
  distinct answers among three samples is slightly better (0.89 and 0.93) but costs a third call.
* Agreement-but-wrong cases set the ceiling for any agreement rule: 15 question-seed pairs on GSM8K
  (10 distinct questions) and 5 on TabMWP. Seed 0 has four, read by hand. One of them (gsm8k-1309) looks like
  a label error: both solvers answer 2180, our own arithmetic gives 2180, the label says 2280.
* Triggered vs always-verify can only differ on questions where the solvers agree, since both call the same
  greedy verifier on disagreements. On GSM8K the verifier breaks 1 of 343 agreed-correct answers, on TabMWP
  6 of 357. That is the whole accuracy gap between the two workflows.
* The verifier is the bottleneck. On disagreements with one correct solver it picks the right one 66% / 61% of
  the time. Swapping in a 7B verifier gave the largest gain of any ablation (+6 points over single on both).
* Lower solver temperature (0.3) cuts disagreement (16% / 18%) and makes the single agent much better on GSM8K
  (87% vs 79% on the ablation questions), leaving less for verification to fix.

## Statistics

* McNemar tests are over the 450 paired question-seed outcomes. Seeds of the same question are correlated, so
  the p-values are somewhat optimistic. Significant at 0.05: triggered vs single on GSM8K (p = 0.015),
  always vs single on GSM8K (p = 0.029), triggered vs always on TabMWP (p = 0.031). Nothing else is.
* Bootstrap CIs resample questions and keep all seeds of a question together.
* "Share of the always-verify gain kept" is only defined when always-verify beats the single agent, so it is
  n/a for TabMWP.

## Small things that look odd

* The triggered vote always returns the same answer as self-consistency when it sees the same samples: if the
  first two agree, a third sample cannot change the majority. So its accuracy equals self-consistency exactly,
  at about 25% fewer tokens.
* On Dec 3 we found 9 seed-0 triggered-vote records (of 900) whose solver samples differed from the other
  workflows. The response cache had 22 keys stored twice with different text, and the vote pass had loaded the later copy. We kept the first copy of each key, regenerated those
  records from the cache with no new model calls, and checked that every workflow now sees the same samples.
  6 records still show different answer strings (`} 448 \` vs `448`) because the main records were extracted
  before the LaTeX cleanup was added; the parsed numbers and grades are the same.
* GSM8K hard bin has only 17 of the first 150 questions, so per-bin accuracy there moves a lot per question.

## Feedback runs (after the presentation)

* Llama verifier (`abl_verifier_llama`): Qwen 3B solvers, Llama-3.2-3B verifier, same 640-token verifier limit.
  26 of 100 GSM8K verifier replies and 12 of 100 TabMWP replies have no `Answer:` line, mostly because they run
  out of tokens; the parser then takes the last number in the text. Of the agreed correct answers Llama breaks,
  11/15 on GSM8K are these cut-off replies, while 11/16 on TabMWP are explicit wrong answers. A longer limit would
  help GSM8K but would also change the cost comparison, so we kept the limit the same as for Qwen.
* Voting (`abl_votes`): the Llama and Gemma rows are read from their samples inside `mixed3` (first sample, seed 0,
  same prompt and temperature as Qwen), so they cost no extra calls. In `mixed3` a three-way split goes to the
  Qwen sample because ties go to the earliest sample.
* Multiple-choice split: TabMWP only, decided by whether the item has a `choices` list. In the main run that is
  38 of 150 questions (114 question-seed pairs); in the first 100 used by the ablations it is 24.
