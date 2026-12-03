# Related work notes

Notes behind the related-work section of the report and the choice of baselines.

## Sampling several answers and aggregating them
* **Self-consistency** (Wang et al., ICLR 2023) samples several chain-of-thought solutions and takes
  a majority vote over final answers. It is the natural *cost-matched* baseline for our method:
  `sc3` uses three solver calls, the same as `always` and the maximum used by `triggered`.
  Self-consistency also implies that agreement between samples correlates with correctness, which
  is the assumption our trigger relies on.
* **Adaptive-consistency / early stopping** variants stop sampling once the samples agree. Our
  trigger is the two-sample version of the same idea, except that on disagreement we spend the
  extra call on a *verifier* that reads both solutions instead of on another vote.

## Verifiers and multi-agent review
* **Training verifiers** (Cobbe et al., 2021) introduced GSM8K and showed that a separate verifier
  that scores candidate solutions improves accuracy. We use a prompted verifier rather than a
  trained one, because the course project compares inference-time workflows under a fixed model.
* **Multi-agent debate** (Du et al., ICML 2024) lets several agents critique each other over
  rounds and improves arithmetic and factual accuracy, but every round multiplies cost. Our
  workflow is one round of review, and only when needed.
* **MultiAgentBench** (Zhu et al., ACL 2025) and **AgentBench** (Liu et al., ICLR 2024) evaluate LLM
  agents and multi-agent coordination at scale. Both stress that adding agents is not free, and
  that the benefit depends on the task. This motivated reporting cost and latency next to accuracy.
* **Shu et al. (2024)** evaluate multi-agent collaboration for enterprise applications and find that
  routing and supervision choices dominate both quality and cost. That fits the question of *when*
  to involve an extra agent.

## Benchmarks
* **GSM8K** (Cobbe et al., 2021): 1,319 test problems with numeric answers, so scoring needs no judge.
* **TabMWP** (Lu et al., ICLR 2023): 7,686 test problems that need reading a small table. It mixes
  free-text numeric answers with multiple-choice answers, which tests whether our scoring and
  agreement check work beyond pure numbers.

## Baselines chosen
| baseline | why |
|---|---|
| single agent | the cost floor; every multi-agent method must beat it to be worth its cost |
| self-consistency (3) | strongest simple use of the same 3-call budget |
| always-on verifier | the accuracy target that the triggered workflow tries to match at lower cost |
