from __future__ import annotations

import argparse
import glob
import json
import math
import os
from collections import defaultdict

import numpy as np

from .data import load_jsonl
from .scoring import is_correct

WF_ORDER = ["single", "sc3", "sc5", "mixed3", "always", "triggered", "triggered_vote"]


def load_records(tags, results_dir="results"):
    recs = []
    for t in tags:
        for path in sorted(glob.glob(os.path.join(results_dir, t, "records*.jsonl"))):
            with open(path, encoding="utf-8") as f:
                recs.extend(json.loads(line) for line in f if line.strip())
    return recs


def load_examples(data_dir="data/processed"):
    ex = {}
    for name in ("gsm8k", "tabmwp"):
        p = os.path.join(data_dir, f"{name}_eval.jsonl")
        if os.path.exists(p):
            ex.update({e.id: e for e in load_jsonl(p)})
    return ex


def _by(recs, *keys):
    out = defaultdict(list)
    for r in recs:
        out[tuple(r[k] for k in keys)].append(r)
    return out


def bootstrap_ci(recs, n_boot=2000, seed=0):
    items = _by(recs, "id")
    per_item = np.array([[np.mean([r["correct"] for r in v]), len(v)] for v in items.values()])
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(per_item), size=(n_boot, len(per_item)))  # resample questions, seeds stay together
    w = per_item[idx, 1]
    accs = (per_item[idx, 0] * w).sum(1) / w.sum(1)
    return float(np.percentile(accs, 2.5)), float(np.percentile(accs, 97.5))


def mcnemar(recs_a, recs_b):
    a = {(r["id"], r["seed"]): r["correct"] for r in recs_a}
    b_ = {(r["id"], r["seed"]): r["correct"] for r in recs_b}
    keys = a.keys() & b_.keys()
    b = sum(1 for k in keys if a[k] and not b_[k])
    c = sum(1 for k in keys if not a[k] and b_[k])
    n = b + c
    if n == 0:
        return b, c, 1.0
    p = sum(math.comb(n, i) for i in range(min(b, c) + 1)) / 2 ** n
    return b, c, min(1.0, 2 * p)


def auroc(scores, labels):
    pos = [s for s, l in zip(scores, labels) if l]
    neg = [s for s, l in zip(scores, labels) if not l]
    if not pos or not neg:
        return float("nan")
    wins = sum((p > n) + 0.5 * (p == n) for p in pos for n in neg)
    return wins / (len(pos) * len(neg))


def workflow_summary(recs):
    out = {}
    for (ds, wf), rs in sorted(_by(recs, "dataset", "workflow").items()):
        seed_acc = [np.mean([r["correct"] for r in v]) for v in _by(rs, "seed").values()]
        lo, hi = bootstrap_ci(rs)
        acc = float(np.mean([r["correct"] for r in rs]))
        tok = float(np.mean([r["total_tokens"] for r in rs]))
        out.setdefault(ds, {})[wf] = {
            "n_items": len({r["id"] for r in rs}), "n_seeds": len(seed_acc), "accuracy": acc,
            "acc_std_over_seeds": float(np.std(seed_acc)), "ci95": [lo, hi],
            "tokens": tok, "calls": float(np.mean([r["n_calls"] for r in rs])),
            "latency_s": float(np.mean([r["latency_s"] for r in rs])),
            "verifier_rate": float(np.mean([r["verifier_called"] for r in rs])),
            "acc_per_1k_tokens": acc / (tok / 1000) if tok else float("nan"),
        }
    for ds, d in out.items():
        if {"single", "always", "triggered"} <= d.keys():
            s, a, t = (d[k]["accuracy"] for k in ("single", "always", "triggered"))
            d["triggered"]["gain_retained"] = (t - s) / (a - s) if a > s else float("nan")
            d["triggered"]["token_saving_vs_always"] = 1 - d["triggered"]["tokens"] / d["always"]["tokens"]
    return out


def significance(recs):
    out = {}
    g = _by(recs, "dataset", "workflow")
    for ds in sorted({r["dataset"] for r in recs}):
        for a, b in [("triggered", "single"), ("triggered", "always"), ("triggered", "sc3"), ("always", "single"),
                     ("triggered_vote", "sc3"), ("triggered_vote", "triggered")]:
            if (ds, a) in g and (ds, b) in g:
                n_ab, n_ba, p = mcnemar(g[(ds, a)], g[(ds, b)])
                out.setdefault(ds, {})[f"{a}_vs_{b}"] = {"a_right_b_wrong": n_ab, "a_wrong_b_right": n_ba, "p": p}
    return out


def signal_analysis(recs, examples):
    out = {}
    g = _by(recs, "dataset", "workflow")
    for ds in sorted({r["dataset"] for r in recs}):
        trig = g.get((ds, "triggered"), [])
        single = {(r["id"], r["seed"]): r["correct"] for r in g.get((ds, "single"), [])}
        rows = [(r["disagreement"], not single[(r["id"], r["seed"])]) for r in trig if (r["id"], r["seed"]) in single]
        if not rows:
            continue
        dis = np.array([d for d, _ in rows])
        wrong = np.array([w for _, w in rows])
        res = {
            "n": len(rows),
            "disagreement_rate": float(dis.mean()),
            "single_error_rate": float(wrong.mean()),
            "p_wrong_given_disagree": float(wrong[dis].mean()) if dis.any() else float("nan"),
            "p_wrong_given_agree": float(wrong[~dis].mean()) if (~dis).any() else float("nan"),
            "agreement_but_wrong_rate": float((~dis & wrong).mean()),
            "recall_of_errors": float(dis[wrong].mean()) if wrong.any() else float("nan"),
        }
        sc = {(r["id"], r["seed"]): r["extra"]["n_distinct"] for r in g.get((ds, "sc3"), [])}
        pairs = [(sc[k], not v) for k, v in single.items() if k in sc]
        if pairs:
            res["auroc_vote_spread_sc3"] = auroc([p[0] for p in pairs], [p[1] for p in pairs])
        res["auroc_pair_disagreement"] = auroc(list(dis.astype(float)), list(wrong))
        out[ds] = res
    return out


def verifier_analysis(recs, examples):
    out = {}
    for (ds, wf), rs in _by(recs, "dataset", "workflow").items():
        if wf not in ("always", "triggered"):
            continue
        cats = defaultdict(lambda: [0, 0])
        for r in rs:
            if not r["verifier_called"]:
                continue
            ex = examples.get(r["id"])
            if ex is None:
                continue
            n_right = sum(is_correct(p, ex.answer, ex.answer_kind, ex.choices) for p in r["extra"]["solver_preds"])
            cat = ("agree_" if not r["disagreement"] else "disagree_") + ["both_wrong", "one_right", "both_right"][n_right]
            cats[cat][0] += 1
            cats[cat][1] += int(r["correct"])
        out.setdefault(ds, {})[wf] = {k: {"n": n, "final_correct": c, "rate": c / n if n else float("nan")}
                                     for k, (n, c) in sorted(cats.items())}
    return out


def difficulty_analysis(recs):
    out = {}
    for (ds, wf, b), rs in _by(recs, "dataset", "workflow", "difficulty_bin").items():
        d = out.setdefault(ds, {}).setdefault(wf, {})
        d[b] = {"n": len(rs), "accuracy": float(np.mean([r["correct"] for r in rs])),
                "tokens": float(np.mean([r["total_tokens"] for r in rs]))}
        if wf == "triggered":
            d[b]["disagreement_rate"] = float(np.mean([r["disagreement"] for r in rs]))
    return out


def answer_type_analysis(recs, examples):
    out = {}
    for (ds, wf), rs in _by(recs, "dataset", "workflow").items():
        if ds != "tabmwp":
            continue
        for (kind,), sub in _by([dict(r, kind="choice" if examples[r["id"]].choices else "numeric") for r in rs],
                             "kind").items():
            row = {"n": len(sub), "accuracy": float(np.mean([r["correct"] for r in sub]))}
            if wf == "triggered":
                row["disagreement_rate"] = float(np.mean([r["disagreement"] for r in sub]))
                row["agreement_but_wrong_rate"] = float(np.mean([not r["disagreement"] and not r["correct"] for r in sub]))
            out.setdefault(ds, {}).setdefault(kind, {})[wf] = row
    return out


def analyze(recs, examples):
    return {"workflows": workflow_summary(recs), "significance": significance(recs),
            "signal": signal_analysis(recs, examples), "verifier": verifier_analysis(recs, examples),
            "difficulty": difficulty_analysis(recs), "answer_type": answer_type_analysis(recs, examples)}


def _pct(x):
    return "n/a" if x is None or (isinstance(x, float) and math.isnan(x)) else f"{100 * x:.1f}"


def to_markdown(s) -> str:
    L = []
    for ds, d in s["workflows"].items():
        L += [f"### {ds}", "", "| workflow | acc % (±std) | 95% CI | tokens/item | calls/item | latency s | verifier % | acc per 1k tok |",
              "|---|---|---|---|---|---|---|---|"]
        for wf in [w for w in WF_ORDER if w in d]:
            m = d[wf]
            L.append(f"| {wf} | {_pct(m['accuracy'])} (±{_pct(m['acc_std_over_seeds'])}) | "
                     f"{_pct(m['ci95'][0])}–{_pct(m['ci95'][1])} | {m['tokens']:.0f} | {m['calls']:.2f} | "
                     f"{m['latency_s']:.1f} | {_pct(m['verifier_rate'])} | {m['acc_per_1k_tokens']:.3f} |")
        t = d.get("triggered", {})
        if "gain_retained" in t:
            L.append(f"\nTriggered keeps {_pct(t['gain_retained'])}% of the always-verify gain over single "
                     f"while using {_pct(t['token_saving_vs_always'])}% fewer tokens than always-verify.")
        if ds in s["signal"]:
            g = s["signal"][ds]
            L.append(f"\nDisagreement rate {_pct(g['disagreement_rate'])}%. P(single wrong | disagree) = "
                     f"{_pct(g['p_wrong_given_disagree'])}%, P(single wrong | agree) = {_pct(g['p_wrong_given_agree'])}%. "
                     f"Agreement-but-wrong rate {_pct(g['agreement_but_wrong_rate'])}%. Disagreement catches "
                     f"{_pct(g['recall_of_errors'])}% of single-agent errors. AUROC (pair disagreement) "
                     f"{g['auroc_pair_disagreement']:.3f}, AUROC (3-sample vote spread) {g.get('auroc_vote_spread_sc3', float('nan')):.3f}.")
        if ds in s["significance"]:
            L.append("\n| comparison | A right, B wrong | A wrong, B right | McNemar p |\n|---|---|---|---|")
            for k, v in s["significance"][ds].items():
                L.append(f"| {k} | {v['a_right_b_wrong']} | {v['a_wrong_b_right']} | {v['p']:.3g} |")
        if ds in s["verifier"]:
            L.append("\n| verifier input (workflow) | n | final correct % |\n|---|---|---|")
            for wf, cats in s["verifier"][ds].items():
                for k, v in cats.items():
                    L.append(f"| {k} ({wf}) | {v['n']} | {_pct(v['rate'])} |")
        if ds in s["difficulty"]:
            bins = ["easy", "medium", "hard"]
            L.append("\n| workflow | " + " | ".join(bins) + " |\n|---|" + "---|" * len(bins))
            for wf in [w for w in WF_ORDER if w in s["difficulty"][ds]]:
                row = s["difficulty"][ds][wf]
                L.append(f"| {wf} | " + " | ".join(_pct(row[b]["accuracy"]) if b in row else "-" for b in bins) + " |")
            if "triggered" in s["difficulty"][ds]:
                row = s["difficulty"][ds]["triggered"]
                L.append("| *disagreement %* | " + " | ".join(_pct(row[b]["disagreement_rate"]) if b in row else "-"
                                                            for b in bins) + " |")
        if ds in s.get("answer_type", {}):
            at = s["answer_type"][ds]
            kinds = [k for k in ("numeric", "choice") if k in at]
            L.append("\n| workflow | " + " | ".join(f"{k} (n={next(iter(at[k].values()))['n']})" for k in kinds)
                     + " |\n|---|" + "---|" * len(kinds))
            for wf in [w for w in WF_ORDER if any(w in at[k] for k in kinds)]:
                L.append(f"| {wf} | " + " | ".join(_pct(at[k][wf]["accuracy"]) if wf in at[k] else "-" for k in kinds) + " |")
            if all("triggered" in at[k] for k in kinds):
                L.append("| *disagreement %* | " + " | ".join(_pct(at[k]["triggered"]["disagreement_rate"]) for k in kinds) + " |")
                L.append("| *agree but wrong %* | " + " | ".join(_pct(at[k]["triggered"]["agreement_but_wrong_rate"])
                                                              for k in kinds) + " |")
        L.append("")
    return "\n".join(L)


def ablation_table(tag_summaries) -> tuple[dict, str]:
    rows = {}
    L = ["| setting | dataset | single acc % | triggered acc % | always acc % | disagreement % | triggered tokens | always tokens |",
         "|---|---|---|---|---|---|---|---|"]
    for tag, s in tag_summaries.items():
        for ds, d in s["workflows"].items():
            g = s["signal"].get(ds, {})
            row = {"single": d.get("single", {}).get("accuracy"), "triggered": d.get("triggered", {}).get("accuracy"),
                   "always": d.get("always", {}).get("accuracy"), "disagreement": g.get("disagreement_rate"),
                   "trig_tokens": d.get("triggered", {}).get("tokens"), "always_tokens": d.get("always", {}).get("tokens")}
            rows.setdefault(tag, {})[ds] = row
            fmt_tok = lambda x: "-" if x is None else f"{x:.0f}"
            L.append(f"| {tag} | {ds} | {_pct(row['single'])} | {_pct(row['triggered'])} | {_pct(row['always'])} | "
                     f"{_pct(row['disagreement'])} | {fmt_tok(row['trig_tokens'])} | {fmt_tok(row['always_tokens'])} |")
    return rows, "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--tags", nargs="+", default=["main"])
    ap.add_argument("--results-dir", default="results")
    ap.add_argument("--data-dir", default="data/processed")
    ap.add_argument("--first-seed-only", action="store_true", help="restrict to seed 0 (matches ablation runs)")
    ap.add_argument("--common-items", action="store_true",
                    help="restrict every tag to the (dataset, item) pairs present in all tags, for fair ablations")
    args = ap.parse_args(argv)
    examples = load_examples(args.data_dir)
    all_recs = {t: load_records([t], args.results_dir) for t in args.tags}
    if args.common_items:
        common = set.intersection(*({(r["dataset"], r["id"]) for r in rs} for rs in all_recs.values()))
        all_recs = {t: [r for r in rs if (r["dataset"], r["id"]) in common] for t, rs in all_recs.items()}
    summaries = {}
    name = "summary_common" if args.first_seed_only or args.common_items else "summary"  # keep full summaries intact
    for tag in args.tags:
        recs = all_recs[tag]
        if args.first_seed_only:
            recs = [r for r in recs if r["seed"] == 0]
        s = analyze(recs, examples)
        summaries[tag] = s
        with open(os.path.join(args.results_dir, tag, f"{name}.json"), "w", encoding="utf-8") as f:
            json.dump(s, f, indent=2)
        md = to_markdown(s)
        with open(os.path.join(args.results_dir, tag, f"{name}.md"), "w", encoding="utf-8") as f:
            f.write(f"# Results: {tag}\n\n{md}\n")
        print(f"## {tag}\n{md}")
    if len(args.tags) > 1:
        rows, md = ablation_table(summaries)
        with open(os.path.join(args.results_dir, "ablations.json"), "w", encoding="utf-8") as f:
            json.dump(rows, f, indent=2)
        with open(os.path.join(args.results_dir, "ablations.md"), "w", encoding="utf-8") as f:
            f.write("# Ablations\n\n" + md + "\n")
        print(md)


if __name__ == "__main__":
    main()
