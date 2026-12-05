"""Vote ablation: more samples of one model vs one sample from each of three models."""
from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dtv.analysis import load_examples, load_records  # noqa: E402
from dtv.scoring import canonical, is_correct, same_answer  # noqa: E402

ROWS = [("single", "Qwen2.5-3B alone"), ("m:llama3.2:3b", "Llama-3.2-3B alone"), ("m:gemma2:2b", "Gemma-2-2B alone"),
        ("sc3", "3 votes, Qwen only"), ("sc5", "5 votes, Qwen only"), ("mixed3", "3 votes, one per model"),
        ("triggered_vote", "Triggered vote (Qwen)")]


def all_agree_wrong(preds, ex):
    c = [canonical(p, ex.answer_kind, ex.choices) for p in preds]
    same = all(same_answer(x, c[0], ex.answer_kind) for x in c[1:])
    return same and not is_correct(preds[0], ex.answer, ex.answer_kind, ex.choices)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="abl_votes")
    ap.add_argument("--out-tex", default="report/table_votes.tex")
    args = ap.parse_args()
    examples = load_examples()
    recs = load_records([args.tag], "results")
    res = {}
    for ds in ("gsm8k", "tabmwp"):
        rs = [r for r in recs if r["dataset"] == ds]
        d = {}
        for wf in ("single", "sc3", "sc5", "mixed3", "triggered_vote"):
            w = [r for r in rs if r["workflow"] == wf]
            if w:
                d[wf] = {"n": len(w), "accuracy": sum(r["correct"] for r in w) / len(w),
                         "tokens": sum(r["total_tokens"] for r in w) / len(w)}
        mixed = [r for r in rs if r["workflow"] == "mixed3"]
        for i, m in enumerate(mixed[0]["extra"]["models"] if mixed else []):
            if i == 0:
                continue
            ok = [is_correct(r["extra"]["sample_preds"][i], r["gold"], examples[r["id"]].answer_kind,
                             examples[r["id"]].choices) for r in mixed]
            d[f"m:{m}"] = {"n": len(ok), "accuracy": sum(ok) / len(ok), "tokens": None}
        for wf in ("sc3", "mixed3"):
            w = [r for r in rs if r["workflow"] == wf]
            if w:
                n = sum(all_agree_wrong(r["extra"]["sample_preds"], examples[r["id"]]) for r in w)
                d[wf]["all_agree_wrong"] = n / len(w)
                d[wf]["disagreement_rate"] = sum(r["disagreement"] for r in w) / len(w)
        res[ds] = d
    with open(os.path.join("results", "votes.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, indent=2)

    pct = lambda x: f"{100 * x:.1f}"  # noqa: E731
    tok = lambda v: "--" if v.get("tokens") is None else f"{v['tokens']:.0f}"  # noqa: E731
    md = ["# Vote ablation (seed 0, first 100 questions)", "",
          "| setting | GSM8K acc % | tokens | TabMWP acc % | tokens |", "|---|---|---|---|---|"]
    tex = [r"\begin{table}[t]", r"\centering", r"\small",
           r"\caption{Voting ablation (seed 0, first 100 questions per dataset). Accuracy (\%) and tokens per "
           r"question. Single-model rows for Llama and Gemma are read from their votes in the mixed workflow.}",
           r"\label{tab:votes}", r"\begin{tabular}{lcccc}", r"\toprule",
           r" & \multicolumn{2}{c}{GSM8K} & \multicolumn{2}{c}{TabMWP} \\",
           r"\cmidrule(lr){2-3}\cmidrule(lr){4-5}", r"Setting & Acc. & Tokens & Acc. & Tokens \\", r"\midrule"]
    for key, label in ROWS:
        g, t = res["gsm8k"].get(key), res["tabmwp"].get(key)
        if not g or not t:
            continue
        md.append(f"| {label} | {pct(g['accuracy'])} | {tok(g)} | {pct(t['accuracy'])} | {tok(t)} |")
        tex.append(f"{label} & {pct(g['accuracy'])} & {tok(g)} & {pct(t['accuracy'])} & {tok(t)} \\\\")
    tex += [r"\bottomrule", r"\end{tabular}", r"\end{table}"]
    for wf in ("sc3", "mixed3"):
        if wf in res["gsm8k"] and wf in res["tabmwp"]:
            md.append(f"\n{wf}: all three agree but wrong {pct(res['gsm8k'][wf]['all_agree_wrong'])}% (GSM8K), "
                      f"{pct(res['tabmwp'][wf]['all_agree_wrong'])}% (TabMWP); some disagreement "
                      f"{pct(res['gsm8k'][wf]['disagreement_rate'])}% / {pct(res['tabmwp'][wf]['disagreement_rate'])}%.")
    with open(os.path.join("results", "votes.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")
    os.makedirs(os.path.dirname(args.out_tex) or ".", exist_ok=True)
    with open(args.out_tex, "w", encoding="utf-8") as f:
        f.write("\n".join(tex) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
