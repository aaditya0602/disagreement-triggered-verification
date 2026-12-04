from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field

from .data import Example
from .llm import OllamaClient
from .prompts import SOLVER_SYSTEM, VERIFIER_SYSTEM, solver_prompt, verifier_prompt
from .scoring import canonical, extract_answer, same_answer


@dataclass
class Call:
    role: str
    model: str
    prompt_tokens: int
    completion_tokens: int
    latency_s: float


@dataclass
class Sample:
    text: str
    pred: str | None
    canon: object
    call: Call


@dataclass
class WorkflowResult:
    workflow: str
    pred: str | None
    calls: list[Call]
    disagreement: bool | None = None
    verifier_called: bool = False
    extra: dict = field(default_factory=dict)

    @property
    def n_calls(self) -> int:
        return len(self.calls)

    @property
    def prompt_tokens(self) -> int:
        return sum(c.prompt_tokens for c in self.calls)

    @property
    def completion_tokens(self) -> int:
        return sum(c.completion_tokens for c in self.calls)

    @property
    def latency_s(self) -> float:
        solver = max((c.latency_s for c in self.calls if c.role == "solver"), default=0.0)  # solvers run in parallel
        verifier = sum(c.latency_s for c in self.calls if c.role == "verifier")
        return solver + verifier


class Agents:
    def __init__(self, client: OllamaClient, solver_model: str, verifier_model: str | None = None,
                 temperature: float = 0.7, solver_max_tokens: int = 512, verifier_max_tokens: int = 640,
                 diverse: bool = False, mixed_models: list[str] | None = None):
        self.client = client
        self.mixed_models = mixed_models or [solver_model]
        self.solver_model = solver_model
        self.verifier_model = verifier_model or solver_model
        self.temperature = temperature
        self.solver_max_tokens = solver_max_tokens
        self.verifier_max_tokens = verifier_max_tokens
        self.diverse = diverse

    def solve(self, ex: Example, seed: int, idx: int, model: str | None = None) -> Sample:
        style = "plan" if (self.diverse and idx % 2 == 1) else "cot"
        model = model or self.solver_model
        r = self.client.generate(model, solver_prompt(ex, style), system=SOLVER_SYSTEM,
                                 temperature=self.temperature, seed=1000 * seed + idx,  # same sample reused by every workflow
                                 max_tokens=self.solver_max_tokens)
        pred = extract_answer(r.text)
        return Sample(r.text, pred, canonical(pred, ex.answer_kind, ex.choices),
                      Call("solver", model, r.prompt_tokens, r.completion_tokens, r.latency_s))

    def verify(self, ex: Example, samples: list[Sample]) -> Sample:
        r = self.client.generate(self.verifier_model, verifier_prompt(ex, [s.text for s in samples]),
                                 system=VERIFIER_SYSTEM, temperature=0.0, seed=0,  # greedy verifier
                                 max_tokens=self.verifier_max_tokens)
        pred = extract_answer(r.text)
        return Sample(r.text, pred, canonical(pred, ex.answer_kind, ex.choices),
                      Call("verifier", self.verifier_model, r.prompt_tokens, r.completion_tokens, r.latency_s))


def single(ag: Agents, ex: Example, seed: int) -> WorkflowResult:
    s = ag.solve(ex, seed, 0)
    return WorkflowResult("single", s.pred, [s.call])


def majority_vote(samples: list[Sample], kind: str) -> tuple[Sample, int]:
    groups: list[list[Sample]] = []
    for s in samples:
        for g in groups:
            if same_answer(s.canon, g[0].canon, kind):
                g.append(s)
                break
        else:
            groups.append([s])
    valid = [g for g in groups if g[0].canon is not None] or groups
    best = max(valid, key=len)  # ties go to the earliest sample
    return best[0], len(best)


def sc3(ag: Agents, ex: Example, seed: int, k: int = 3) -> WorkflowResult:
    samples = [ag.solve(ex, seed, i) for i in range(k)]
    winner, votes = majority_vote(samples, ex.answer_kind)
    n_distinct = len({str(s.canon) for s in samples})
    return WorkflowResult("sc3", winner.pred, [s.call for s in samples], disagreement=n_distinct > 1,
                          extra={"sample_preds": [s.pred for s in samples], "votes": votes,
                                 "n_distinct": n_distinct})


def sc5(ag: Agents, ex: Example, seed: int) -> WorkflowResult:
    return sc3(ag, ex, seed, k=5)


def mixed3(ag: Agents, ex: Example, seed: int) -> WorkflowResult:
    samples = [ag.solve(ex, seed, 0, model=m) for m in ag.mixed_models]  # one sample per model
    winner, votes = majority_vote(samples, ex.answer_kind)
    n_distinct = len({str(s.canon) for s in samples})
    return WorkflowResult("mixed3", winner.pred, [s.call for s in samples], disagreement=n_distinct > 1,
                          extra={"sample_preds": [s.pred for s in samples], "models": ag.mixed_models,
                                 "votes": votes, "n_distinct": n_distinct})


def _two_solvers(ag: Agents, ex: Example, seed: int):
    a, b = ag.solve(ex, seed, 0), ag.solve(ex, seed, 1)
    agree = same_answer(a.canon, b.canon, ex.answer_kind)
    return a, b, agree


def always(ag: Agents, ex: Example, seed: int) -> WorkflowResult:
    a, b, agree = _two_solvers(ag, ex, seed)
    v = ag.verify(ex, [a, b])
    pred = v.pred if v.pred is not None else a.pred
    return WorkflowResult("always", pred, [a.call, b.call, v.call], disagreement=not agree, verifier_called=True,
                          extra={"solver_preds": [a.pred, b.pred], "verifier_pred": v.pred})


def triggered(ag: Agents, ex: Example, seed: int) -> WorkflowResult:
    a, b, agree = _two_solvers(ag, ex, seed)
    if agree:
        return WorkflowResult("triggered", a.pred, [a.call, b.call], disagreement=False,
                              extra={"solver_preds": [a.pred, b.pred]})
    v = ag.verify(ex, [a, b])
    pred = v.pred if v.pred is not None else a.pred
    return WorkflowResult("triggered", pred, [a.call, b.call, v.call], disagreement=True, verifier_called=True,
                          extra={"solver_preds": [a.pred, b.pred], "verifier_pred": v.pred})


def triggered_vote(ag: Agents, ex: Example, seed: int) -> WorkflowResult:
    a, b, agree = _two_solvers(ag, ex, seed)
    if agree:
        return WorkflowResult("triggered_vote", a.pred, [a.call, b.call], disagreement=False,
                              extra={"solver_preds": [a.pred, b.pred]})
    c = ag.solve(ex, seed, 2)
    winner, votes = majority_vote([a, b, c], ex.answer_kind)
    return WorkflowResult("triggered_vote", winner.pred, [a.call, b.call, c.call], disagreement=True,
                          extra={"solver_preds": [a.pred, b.pred], "third_pred": c.pred, "votes": votes})


WORKFLOWS = {"single": single, "sc3": sc3, "always": always, "triggered": triggered, "triggered_vote": triggered_vote,
             "sc5": sc5, "mixed3": mixed3}
