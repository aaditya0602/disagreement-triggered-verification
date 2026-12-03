from __future__ import annotations

import json
import random
import re
import unicodedata
from collections import defaultdict
from dataclasses import asdict, dataclass, field

from .scoring import parse_number


@dataclass
class Example:
    id: str
    dataset: str
    question: str
    answer: str
    answer_kind: str
    context: str = ""
    choices: list | None = None
    difficulty: int = 0
    difficulty_bin: str = "medium"
    meta: dict = field(default_factory=dict)


def _clean(s: str) -> str:
    s = unicodedata.normalize("NFKC", s or "")
    s = s.replace("\r\n", "\n")
    s = re.sub(r"[ \t]+", " ", s)
    return s.strip()


def gsm8k_bin(steps: int) -> str:
    return "easy" if steps <= 3 else ("medium" if steps <= 5 else "hard")


def tabmwp_bin(grade: int) -> str:
    return "easy" if grade <= 4 else ("medium" if grade <= 6 else "hard")


def load_gsm8k(path: str) -> list[Example]:
    out, seen = [], set()
    with open(path, encoding="utf-8") as f:
        for i, line in enumerate(f):
            row = json.loads(line)
            q = _clean(row["question"])
            sol, _, gold = row["answer"].rpartition("####")
            gold = gold.strip().replace(",", "")
            if parse_number(gold) is None or q in seen:
                continue
            seen.add(q)
            steps = sum(1 for ln in sol.strip().split("\n") if ln.strip())  # one reasoning step per solution line
            out.append(Example(id=f"gsm8k-{i}", dataset="gsm8k", question=q, answer=gold,
                               answer_kind="number", difficulty=steps, difficulty_bin=gsm8k_bin(steps),
                               meta={"n_steps": steps}))
    return out


def linearize_table(title: str | None, table: str) -> str:
    rows = [" | ".join(c.strip() for c in r.split("|")) for r in _clean(table).split("\n") if r.strip()]
    head = f"Table: {_clean(title)}\n" if title else "Table:\n"
    return head + "\n".join(rows)


def load_tabmwp(path: str) -> list[Example]:
    with open(path, encoding="utf-8") as f:
        raw = json.load(f)
    out, seen = [], set()
    for pid, row in raw.items():
        q = _clean(row["question"])
        table = linearize_table(row.get("table_title"), row["table"])
        gold = _clean(str(row["answer"]))
        kind = "number" if row["ans_type"] in ("integer_number", "decimal_number") else "text"
        if not gold or (kind == "number" and parse_number(gold) is None):
            continue
        sig = (q, table)
        if sig in seen:
            continue
        seen.add(sig)
        grade = int(row["grade"])
        out.append(Example(id=f"tabmwp-{pid}", dataset="tabmwp", question=q, answer=gold, answer_kind=kind,
                           context=table, choices=[_clean(c) for c in row["choices"]] if row.get("choices") else None,
                           difficulty=grade, difficulty_bin=tabmwp_bin(grade),
                           meta={"grade": grade, "ques_type": row["ques_type"], "ans_type": row["ans_type"],
                                 "unit": row.get("unit"), "rows": row.get("row_num"), "cols": row.get("column_num")}))
    return out


def stratified_sample(examples: list[Example], n: int, seed: int, key=lambda e: e.difficulty_bin) -> list[Example]:
    groups = defaultdict(list)
    for e in examples:
        groups[key(e)].append(e)
    total = len(examples)
    quotas = {k: n * len(v) / total for k, v in groups.items()}
    alloc = {k: int(q) for k, q in quotas.items()}
    for k in sorted(quotas, key=lambda k: quotas[k] - alloc[k], reverse=True)[: n - sum(alloc.values())]:
        alloc[k] += 1
    rng = random.Random(seed)
    sample = []
    for k in sorted(groups):
        sample.extend(rng.sample(groups[k], alloc[k]))
    rng.shuffle(sample)
    return sample


def save_jsonl(examples: list[Example], path: str) -> None:
    with open(path, "w", encoding="utf-8") as f:
        for e in examples:
            f.write(json.dumps(asdict(e), ensure_ascii=False) + "\n")


def load_jsonl(path: str) -> list[Example]:
    with open(path, encoding="utf-8") as f:
        return [Example(**json.loads(line)) for line in f if line.strip()]
