# Disagreement-Triggered Verification for Cost-Efficient Multi-Agent LLM Workflows

**CS4824 / ECE4424 Machine Learning, Fall 2026, Group 29**
Aaditya Arora · Laksh Bharani · Advaith Malka · Sahaj Chhetri · Sudarshan Lamichhane

Multi-agent LLM pipelines often add a *verifier* agent to catch mistakes, but calling it on every
question costs tokens and latency even when a single agent was already right. We test a simple
adaptive policy: run **two independent solver agents**, and call the **verifier only when their
answers disagree**. Disagreement is used as a cheap, label-free signal that verification is needed.

We compare four workflows that share the same base model, prompts and token limits:

| workflow | agent calls | description |
|---|---|---|
| `single` | 1 | one solver (chain-of-thought) |
| `sc3` | 3 | self-consistency: three solver samples, majority vote (cost-matched baseline) |
| `always` | 3 | two solvers, verifier always reviews both solutions |
| `triggered` | 2 or 3 | two solvers, verifier only if their final answers differ (**ours**) |

Everything runs locally with free open-weight models (Qwen2.5 3B Instruct through
[Ollama](https://ollama.com)), so no API key or paid service is needed.

## Repository layout

```
dtv/
  llm.py         Ollama client with a persistent JSONL response cache (reproducible, resumable)
  data.py        GSM8K / TabMWP loading, cleaning, table linearisation, difficulty bins, stratified sampling
  scoring.py     answer extraction + normalisation + exact-match scoring (no LLM judge)
  prompts.py     solver and verifier prompt templates
  workflows.py   single, sc3, always, triggered, triggered_vote, plus sc5 and mixed3 for the vote ablation
  run.py         experiment runner -> results/<tag>/records.jsonl
  analysis.py    accuracy, bootstrap CIs, McNemar tests, cost, disagreement-as-signal, verifier behaviour
  plots.py       report / slide figures -> figures/
scripts/
  prepare_data.py   download + preprocess datasets -> data/processed/
  run_main.sh       main experiment (4 workflows x 2 datasets x 150 items x 3 seeds)
  run_ablations.sh  temperature, prompt diversity, verifier strength and family, model size, voting
  vote_ablation.py  voting table -> results/votes.md, report/table_votes.tex
tests/              unit tests for scoring, workflows and statistics (no model needed)
data/processed/     the exact evaluation items used (300 per dataset, fixed seed)
results/            raw per-item records and summaries for every run
figures/            generated figures
```

## Setup

```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
ollama pull qwen2.5:3b          # main model
ollama pull qwen2.5:7b          # verifier-strength ablation (optional)
ollama pull qwen2.5:1.5b        # model-size ablation (optional)
ollama pull llama3.2:3b         # other-family verifier and mixed vote (optional)
ollama pull gemma2:2b           # mixed vote (optional)
python -m unittest discover -s tests -t .
```

On laptops with an integrated GPU, starting Ollama with `OLLAMA_VULKAN=1 OLLAMA_IGPU_ENABLE=1`
made generation about 3x faster for us (Intel Arc 140V: 11 -> 35 tokens/s for the 3B model).
Point the code at a non-default server with `OLLAMA_URL=http://127.0.0.1:11500`.

## Reproducing the results

```bash
python scripts/prepare_data.py              # data/processed/{gsm8k,tabmwp}_eval.jsonl + stats.json
bash scripts/run_main.sh                    # results/main/, figures/
bash scripts/run_ablations.sh               # results/abl_*/, results/ablations.md
```

A single run, e.g. 20 GSM8K items with one seed:

```bash
python -m dtv.run --dataset gsm8k --n 20 --seeds 0 --tag quick
python -m dtv.analysis --tags quick
```

Every LLM call is cached in `cache/llm_cache.jsonl`, keyed by model, prompt, temperature, seed and
token limit, so interrupted runs resume and re-running the analysis is free. Solver sample *i* for
seed *s* uses Ollama seed `1000*s + i`, so all workflows share the same first two solver samples and
their differences are paired, not sampling noise.

## Data and preprocessing

* **GSM8K** (grade-school arithmetic word problems, test split, 1,319 items). The gold answer is
  the number after `####`. Difficulty is the number of reasoning steps in the reference solution:
  easy ≤ 3, medium 4–5, hard ≥ 6.
* **TabMWP** (math word problems over tables, test split, 7,686 items). It covers free-text
  numeric answers and multiple-choice answers. Tables are linearised as `col | col` rows with
  their title. Difficulty is the school grade: easy 1–4, medium 5–6, hard 7–8.
* Cleaning: Unicode NFKC, whitespace normalisation, duplicate removal, and dropping items whose
  gold answer cannot be parsed.
* Each dataset gets a stratified sample of 300 items (seed 4824), stratified by difficulty bin and,
  for TabMWP, also by question type. The first 150 items are used in the main experiment and the
  first 100 in the ablations. `data/processed/stats.json` lists the bin counts.
* Scoring: the final `Answer:` line is extracted. Numbers are compared after removing `$ , %` and
  units, and fractions are parsed, with a relative tolerance of 1e-4. Text answers are compared
  after lower-casing and stripping punctuation and articles. Multiple-choice letters are mapped to
  their options.

## Metrics

Exact-match accuracy (mean ± std over 3 seeds, 95% bootstrap CI over items), tokens per question,
agent calls, critical-path latency, verifier call rate, accuracy per 1k tokens, and the share of the
always-verify accuracy gain that the triggered workflow keeps. Paired McNemar tests compare
workflows. For the disagreement signal we report the disagreement rate, P(wrong | disagree),
P(wrong | agree), the agreement-but-wrong rate, the recall of single-agent errors, and AUROC.

## Results

Qwen2.5-3B-Instruct for every agent, 150 questions per dataset, 3 seeds. Accuracy is mean ± std over seeds;
tokens and calls are per question.

| workflow | GSM8K acc % | tokens | calls | TabMWP acc % | tokens | calls |
|---|---|---|---|---|---|---|
| single agent | 84.0 ± 1.1 | 387 | 1.00 | 87.3 ± 0.5 | 350 | 1.00 |
| self-consistency (3 votes) | 88.0 ± 1.6 | 1156 | 3.00 | 89.1 ± 0.6 | 1050 | 3.00 |
| always verify | 86.7 ± 0.9 | 1664 | 3.00 | 86.9 ± 1.3 | 1464 | 3.00 |
| **triggered (verifier)** | 86.9 ± 1.1 | 1026 | 2.20 | 88.2 ± 0.8 | 929 | 2.20 |
| **triggered (vote)** | 88.0 ± 1.6 | 862 | 2.20 | 89.1 ± 0.6 | 788 | 2.20 |

* The solvers disagree on about 20% of questions. When they agree, the single agent is wrong 4.2% (GSM8K) and
  1.4% (TabMWP) of the time; when they disagree, 62% and 59%. Disagreement flags 79% and 91% of single-agent
  errors (AUROC 0.85 and 0.91).
* The triggered workflow uses 37-38% fewer tokens than always-verify and is at least as accurate. On TabMWP
  always-verify drops below the single agent because the verifier overturns 6 of 357 answers that both solvers
  got right; the triggered workflow never calls it on those (McNemar p = 0.031).
* The 3B verifier picks the right side of a split only 66% (GSM8K) and 61% (TabMWP) of the time. A third vote
  on disagreement gives exactly the answers of three-vote self-consistency with 25% fewer tokens.
* Ablations (seed 0, first 100 questions): a 7B verifier lifts the triggered workflow 6 points over the single
  agent on both datasets; with a 1.5B model the solvers disagree 40-46% of the time and verification adds
  nothing.
* A 3B verifier from another family (Llama-3.2-3B) is worse than the Qwen one: always-verify drops to 67% on both
  datasets because it changes 15/72 and 16/77 agreed correct answers (some replies hit the token limit before an
  `Answer:` line). The triggered workflow avoids most of this but still loses 4 points on TabMWP.
* Voting (same 100 questions): 5 Qwen votes reach 88% / 91% at 1.7x the tokens of 3 votes. A mixed vote with one
  sample each from Qwen, Llama and Gemma gets 84% / 84%, below 3 Qwen votes, because the two weaker models can
  outvote a correct Qwen.
* TabMWP multiple choice vs numeric (main run): multiple-choice questions are near the ceiling (single agent 95.6%,
  solvers disagree 6%, never agree on a wrong answer). Almost all of the room for extra calls is on numeric
  questions.

Full tables: `results/main/summary.md`, `results/ablations.md`, `results/votes.md`, `results/failure_cases.md`.
Figures: `figures/`.
Notes on reading the numbers: `docs/analysis_notes.md`.

## Team

| member | role |
|---|---|
| Laksh Bharani, Aaditya Arora | workflow implementation, experiment design, analysis |
| Advaith Malka, Sahaj Chhetri | benchmark / data preparation and evaluation |
| Sudarshan Lamichhane | literature review, baselines, report writing |

## References

* Wang et al. *Self-Consistency Improves Chain of Thought Reasoning in Language Models.* ICLR 2023.
* Cobbe et al. *Training Verifiers to Solve Math Word Problems.* 2021 (GSM8K).
* Lu et al. *Dynamic Prompt Learning via Policy Gradient for Semi-structured Mathematical Reasoning.* ICLR 2023 (TabMWP).
* Du et al. *Improving Factuality and Reasoning in Language Models through Multiagent Debate.* ICML 2024.
* Zhu et al. *MultiAgentBench: Evaluating the Collaboration and Competition of LLM Agents.* ACL 2025.
* Liu et al. *AgentBench: Evaluating LLMs as Agents.* ICLR 2024.
* Shu et al. *Towards Effective GenAI Multi-Agent Collaboration: Design and Evaluation for Enterprise Applications.* 2024.
* Qwen Team. *Qwen2.5 Technical Report.* 2024.
