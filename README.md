# Disagreement-Triggered Verification for Cost-Efficient Multi-Agent LLM Workflows

**CS4824 / ECE4424 Machine Learning, Fall 2026, Group 29**
Aaditya Arora · Laksh Bharani · Advaith Malka · Sahaj Chettri · Sudarshan Lamichhane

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

## Status

Work in progress. Planned layout: `dtv/` (package), `scripts/`, `tests/`, `results/`.
