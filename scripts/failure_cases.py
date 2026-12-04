from __future__ import annotations

import argparse
import json
import os
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dtv.analysis import load_examples, load_records  # noqa: E402
from dtv.scoring import is_correct, parse_number  # noqa: E402


def error_type(pred, ex):
    if pred is None:
        return "no_answer"
    if ex.answer_kind != "number":
        return "choice_mismatch"
    p, g = parse_number(pred), parse_number(ex.answer)
    if p is None or g is None:
        return "no_answer"
    if g != 0 and any(abs(p - g * k) <= 1e-6 * max(1, abs(g * k)) for k in (100, 0.01, 1000, 0.001)):
        return "scale"
    if g != 0 and abs(p - g) / abs(g) <= 0.10:
        return "near_miss"
    return "other"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="main")
    ap.add_argument("--per-category", type=int, default=4)
    ap.add_argument("--out", default="results/failure_cases.md")
    args = ap.parse_args()

    examples = load_examples()
    recs = load_records([args.tag])
    by_key = defaultdict(dict)
    for r in recs:
        by_key[(r["dataset"], r["id"], r["seed"])][r["workflow"]] = r

    cases = defaultdict(list)
    err_types = defaultdict(Counter)
    for (ds, iid, seed), wfs in sorted(by_key.items()):
        ex = examples.get(iid)
        t, a = wfs.get("triggered"), wfs.get("always")
        if ex is None or t is None:
            continue
        right = [is_correct(p, ex.answer, ex.answer_kind, ex.choices) for p in t["extra"]["solver_preds"]]
        if not t["correct"]:
            err_types[ds][error_type(t["pred"], ex)] += 1
        row = {"ds": ds, "id": iid, "seed": seed, "q": ex.question, "ctx": ex.context, "gold": ex.answer,
               "solvers": t["extra"]["solver_preds"], "verifier": t["extra"].get("verifier_pred"),
               "difficulty": ex.difficulty_bin}
        if not t["disagreement"] and not any(right):
            cases["agree_wrong"].append(row)
        if t["disagreement"]:
            if t["correct"]:
                cases["verifier_rescue"].append(row)
            elif any(right):
                cases["verifier_miss"].append(row)
        if a and not a["disagreement"] and all(right) and not a["correct"]:
            cases["verifier_harm"].append({**row, "verifier": a["extra"].get("verifier_pred")})

    lines = [f"# Failure cases ({args.tag})", "",
             "Counts are over (item, seed) pairs. Examples are the first few per category in dataset order.", "",
             "| category | " + " | ".join(sorted({k[0] for k in by_key})) + " |",
             "|---|" + "---|" * len({k[0] for k in by_key})]
    dss = sorted({k[0] for k in by_key})
    for cat in ("agree_wrong", "verifier_harm", "verifier_rescue", "verifier_miss"):
        lines.append(f"| {cat} | " + " | ".join(str(sum(c['ds'] == d for c in cases[cat])) for d in dss) + " |")
    lines += ["", "Error types of wrong final answers (triggered workflow):", ""]
    for d in dss:
        lines.append(f"* **{d}**: " + ", ".join(f"{k} {v}" for k, v in err_types[d].most_common()))
    for cat, rows in cases.items():
        lines += ["", f"## {cat}", ""]
        for d in dss:
            for c in [c for c in rows if c["ds"] == d][: args.per_category]:
                ctx = ("\n\n    " + c["ctx"].replace("\n", "\n    ")) if c["ctx"] else ""
                lines += [f"**{c['id']}** (seed {c['seed']}, {c['difficulty']}): {c['q']}{ctx}", "",
                          f"gold `{c['gold']}` · solvers `{c['solvers'][0]}` / `{c['solvers'][1]}` · "
                          f"verifier `{c['verifier']}`", ""]
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"wrote {args.out}")
    print(json.dumps({cat: len(v) for cat, v in cases.items()}))


if __name__ == "__main__":
    main()
