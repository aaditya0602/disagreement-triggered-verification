from __future__ import annotations

from .data import Example

SOLVER_SYSTEM = "You are a careful assistant that solves math word problems accurately."
VERIFIER_SYSTEM = ("You are a meticulous verifier. You check other people's solutions step by step "
                   "and determine the correct final answer.")


def _task_block(ex: Example) -> str:
    parts = []
    if ex.context:
        parts.append(ex.context)
    parts.append(f"Question: {ex.question}")
    if ex.choices:
        parts.append("Options: " + "; ".join(ex.choices))
    return "\n\n".join(parts)


def _format_rule(ex: Example) -> str:
    if ex.choices:
        return "The final answer must be exactly one of the options, copied verbatim."
    if ex.answer_kind == "number":
        return "The final answer must be a single number with no units."
    return "The final answer must be a short phrase."


def solver_prompt(ex: Example, style: str = "cot") -> str:
    if style == "cot":
        instr = "Solve the problem. Think step by step."
    elif style == "plan":
        instr = ("Solve the problem. First list the relevant facts and numbers from the problem"
                 + (" and the table" if ex.context else "") + ", then compute the answer step by step.")
    else:
        raise ValueError(f"unknown solver style {style!r}")
    return (f"{_task_block(ex)}\n\n{instr} {_format_rule(ex)}\n"
            "End your response with a line of the form 'Answer: <final answer>'.")


def verifier_prompt(ex: Example, solutions: list[str], max_chars: int = 1800) -> str:
    sol_txt = "\n\n".join(f"--- Solution {chr(65 + i)} ---\n{s.strip()[-max_chars:]}"
                          for i, s in enumerate(solutions))
    return (f"{_task_block(ex)}\n\n"
            f"Below are {len(solutions)} independent solutions to this problem. They may contain mistakes "
            "and they may disagree.\n\n"
            f"{sol_txt}\n\n"
            "Check each solution carefully against the problem"
            + (" and the table" if ex.context else "")
            + ". Re-derive the key computations yourself. Decide which final answer is correct; "
            "if all of them are wrong, give the correct answer. "
            f"{_format_rule(ex)}\n"
            "End your response with a line of the form 'Answer: <final answer>'.")
