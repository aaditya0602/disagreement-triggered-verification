from __future__ import annotations

import re
import string

_ANSWER_RE = re.compile(r"answer\s*(?:is)?\s*[:：]\s*(.+)", re.IGNORECASE)
_BOXED_RE = re.compile(r"\\boxed\{([^{}]*)\}")
_NUM_RE = re.compile(r"-?\d[\d,]*(?:\.\d+)?(?:\s*/\s*\d+(?:\.\d+)?)?|-?\.\d+")
_PREFIX_RE = re.compile(r"^(?:final\s+)?answer\s*(?:is)?\s*[:：]\s*", re.IGNORECASE)
_ARTICLES = {"a", "an", "the"}


def extract_answer(text: str | None) -> str | None:
    if not text:
        return None
    matches = _ANSWER_RE.findall(text)
    if matches:
        ans = matches[-1].strip()
    else:
        boxed = _BOXED_RE.findall(text)
        if boxed:
            ans = boxed[-1]
        else:
            nums = _NUM_RE.findall(text)  # fall back to the last number
            if not nums:
                return None
            ans = nums[-1]
    boxed = _BOXED_RE.findall(ans)
    if boxed:
        ans = boxed[-1]
    ans = ans.replace("**", "").replace("`", "").strip()
    ans = ans.split("\n")[0].strip()
    ans = re.sub(r"\\[\[\]()]|\\text\{|\$", " ", ans)
    if ans.count("}") > ans.count("{"):
        ans = ans.replace("}", "")
    prev = None
    while prev != ans:
        prev = ans
        ans = _PREFIX_RE.sub("", ans).strip().strip("<>[]\\").strip().rstrip(".").strip()
    return ans or None


def parse_number(s: str | None) -> float | None:
    if s is None:
        return None
    s = str(s).replace("$", "").replace("\\", "").replace("%", "")
    m = _NUM_RE.search(s)
    if not m:
        return None
    tok = m.group(0).replace(",", "").replace(" ", "")
    try:
        if "/" in tok:
            num, den = tok.split("/")
            return float(num) / float(den)
        return float(tok)
    except (ValueError, ZeroDivisionError):
        return None


def normalize_text(s: str | None) -> str | None:
    if s is None:
        return None
    s = str(s).lower().strip()
    s = s.translate(str.maketrans("", "", string.punctuation))
    toks = [t for t in s.split() if t not in _ARTICLES]
    return " ".join(toks) or None


def map_choice(pred: str | None, choices: list[str] | None) -> str | None:
    if pred is None or not choices:
        return pred
    p = pred.strip()
    m = re.fullmatch(r"\(?([A-Ea-e])\)?[.)]?", p)
    if m:
        idx = ord(m.group(1).upper()) - ord("A")
        if idx < len(choices):
            return choices[idx]
    np_ = normalize_text(p)
    for c in choices:
        if normalize_text(c) == np_:
            return c
    hits = [c for c in choices if np_ and normalize_text(c) and f" {normalize_text(c)} " in f" {np_} "]
    if len(hits) == 1:
        return hits[0]
    return pred


def canonical(pred: str | None, kind: str, choices: list[str] | None = None):
    if pred is None:
        return None
    if kind == "number":
        return parse_number(pred)
    return normalize_text(map_choice(pred, choices))


def same_answer(a, b, kind: str, tol: float = 1e-4) -> bool:  # relative tolerance for numbers
    if a is None or b is None:
        return False
    if kind == "number":
        return abs(a - b) <= tol * max(1.0, abs(b))
    return a == b


def is_correct(pred: str | None, gold: str, kind: str, choices: list[str] | None = None) -> bool:
    return same_answer(canonical(pred, kind, choices), canonical(gold, kind, choices), kind)
