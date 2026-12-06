import argparse
import json
import os

NAMES = {"single": "Single agent", "sc3": "Self-consistency (3 votes)", "always": "Always verify",
         "triggered": "Triggered (verifier)", "triggered_vote": "Triggered (vote)"}
DS = {"gsm8k": "GSM8K", "tabmwp": "TabMWP"}
CMD = {"gsm8k": "Gsm", "tabmwp": "Tab"}
WFC = {"single": "Single", "sc3": "Sc", "always": "Always", "triggered": "Trig", "triggered_vote": "Vote"}


def pct(x, d=1):
    return f"{100 * x:.{d}f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("summary")
    ap.add_argument("--ablations", default=None)
    ap.add_argument("--out-dir", default="report")
    args = ap.parse_args()
    s = json.load(open(args.summary, encoding="utf-8"))
    macros, tables = [], []
    m = lambda name, val: macros.append(f"\\newcommand{{\\{name}}}{{{val}}}")

    any_ds = next(iter(s["workflows"].values()))
    m("NSeeds", any_ds["single"]["n_seeds"])
    m("NItems", any_ds["single"]["n_items"])
    for ds, wfs in s["workflows"].items():
        c = CMD[ds]
        for wf, v in wfs.items():
            w = WFC[wf]
            m(f"{c}{w}Acc", pct(v["accuracy"]))
            m(f"{c}{w}Tok", f"{v['tokens']:.0f}")
            m(f"{c}{w}Calls", f"{v['calls']:.2f}")
        t = wfs["triggered"]
        m(f"{c}TokSave", pct(t["token_saving_vs_always"], 0))
        m(f"{c}VerRate", pct(t["verifier_rate"], 0))
        m(f"{c}VoteTokSaveSc", pct(1 - wfs["triggered_vote"]["tokens"] / wfs["sc3"]["tokens"], 0))
        g = s["signal"][ds]
        m(f"{c}DisRate", pct(g["disagreement_rate"], 0))
        m(f"{c}WrongAgree", pct(g["p_wrong_given_agree"]))
        m(f"{c}WrongDis", pct(g["p_wrong_given_disagree"], 0))
        m(f"{c}Recall", pct(g["recall_of_errors"], 0))
        m(f"{c}AgreeWrong", pct(g["agreement_but_wrong_rate"]))
        m(f"{c}Auroc", f"{g['auroc_pair_disagreement']:.2f}")
        m(f"{c}AurocVote", f"{g.get('auroc_vote_spread_sc3', float('nan')):.2f}")
        m(f"{c}SingleErr", pct(g["single_error_rate"]))
        ver = s["verifier"][ds]["always"]
        for cat, short in [("disagree_one_right", "OneRight"), ("disagree_both_wrong", "BothWrong"),
                           ("agree_both_right", "AgreeRight"), ("agree_both_wrong", "AgreeWrongV")]:
            if cat in ver:
                m(f"{c}Ver{short}", pct(ver[cat]["rate"], 0))
                m(f"{c}Ver{short}N", ver[cat]["n"])
        sig = s["significance"][ds]
        for k, short in [("triggered_vs_always", "TrigAlways"), ("triggered_vs_single", "TrigSingle"),
                         ("triggered_vote_vs_sc3", "VoteSc"), ("always_vs_single", "AlwaysSingle")]:
            if k in sig:
                m(f"{c}P{short}", f"{sig[k]['p']:.2g}")

    rows = []
    for wf in NAMES:
        cells = []
        for ds in DS:
            v = s["workflows"][ds].get(wf)
            cells += [f"{pct(v['accuracy'])} $\\pm$ {pct(v['acc_std_over_seeds'])}", f"{v['tokens']:.0f}", f"{v['calls']:.2f}"] if v else ["--"] * 3
        bold = "\\textbf{" if wf.startswith("triggered") else "{"
        rows.append(f"{bold}{NAMES[wf]}}} & " + " & ".join(cells) + " \\\\")
    tables.append("\\begin{table}[t]\n\\centering\n\\small\n"
                  "\\caption{Accuracy (\\%, mean $\\pm$ std over seeds), tokens per question and model calls per question. "
                  f"{any_ds['single']['n_items']} questions per dataset, {any_ds['single']['n_seeds']} seed{'s' if any_ds['single']['n_seeds'] != 1 else ''}.}}\n"
                  "\\label{tab:main}\n\\begin{tabular}{lcccccc}\n\\toprule\n"
                  " & \\multicolumn{3}{c}{GSM8K} & \\multicolumn{3}{c}{TabMWP} \\\\\n"
                  "\\cmidrule(lr){2-4}\\cmidrule(lr){5-7}\n"
                  "Workflow & Acc. & Tokens & Calls & Acc. & Tokens & Calls \\\\\n\\midrule\n"
                  + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}\n\\end{table}\n")

    rows = []
    for ds in DS:
        d = s["difficulty"][ds]
        for wf in ["single", "always", "triggered", "triggered_vote"]:
            if wf in d:
                cells = [pct(d[wf][b]["accuracy"]) if b in d[wf] else "--" for b in ("easy", "medium", "hard")]
                rows.append(f"{DS[ds]} & {NAMES[wf]} & " + " & ".join(cells) + " \\\\")
        trig = d["triggered"]
        rows.append(f"{DS[ds]} & \\textit{{disagreement rate}} & " +
                    " & ".join(pct(trig[b]["disagreement_rate"]) if b in trig else "--" for b in ("easy", "medium", "hard")) + " \\\\")
        rows.append("\\midrule")
    tables.append("\\begin{table}[t]\n\\centering\n\\small\n"
                  "\\caption{Accuracy (\\%) and disagreement rate (\\%) by difficulty bin.}\n\\label{tab:difficulty}\n"
                  "\\begin{tabular}{llccc}\n\\toprule\nDataset & Workflow & Easy & Medium & Hard \\\\\n\\midrule\n"
                  + "\n".join(rows[:-1]) + "\n\\bottomrule\n\\end{tabular}\n\\end{table}\n")

    if args.ablations and os.path.exists(args.ablations):
        a = json.load(open(args.ablations, encoding="utf-8"))
        label = {"main": "Main setting (T=0.7)", "abl_temp0.3": "Solver temperature 0.3", "abl_temp1.0": "Solver temperature 1.0",
                 "abl_diverse": "Two prompt styles", "abl_verifier7b": "7B verifier (Qwen)", "abl_verifier_llama": "3B verifier (Llama)",
                 "abl_model1.5b": "1.5B model"}
        rows = []
        for tag, per in a.items():
            cells = []
            for ds in DS:
                r = per.get(ds, {})
                cells += [pct(r["single"]) if r.get("single") is not None else "--",
                          pct(r["triggered"]) if r.get("triggered") is not None else "--",
                          pct(r["always"]) if r.get("always") is not None else "--",
                          pct(r["disagreement"], 0) if r.get("disagreement") is not None else "--"]
            rows.append(f"{label.get(tag, tag)} & " + " & ".join(cells) + " \\\\")
        tables.append("\\begin{table}[t]\n\\centering\n\\small\n"
                      "\\caption{Ablations (seed 0, first 100 questions per dataset). Accuracy (\\%) of the single agent, "
                      "the triggered workflow and always-verify, and the disagreement rate (\\%).}\n\\label{tab:ablations}\n"
                      "\\begin{tabular}{lcccccccc}\n\\toprule\n"
                      " & \\multicolumn{4}{c}{GSM8K} & \\multicolumn{4}{c}{TabMWP} \\\\\n"
                      "\\cmidrule(lr){2-5}\\cmidrule(lr){6-9}\n"
                      "Setting & Single & Trig. & Always & Dis. & Single & Trig. & Always & Dis. \\\\\n\\midrule\n"
                      + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}\n\\end{table}\n")

    os.makedirs(args.out_dir, exist_ok=True)
    open(os.path.join(args.out_dir, "numbers.tex"), "w", encoding="utf-8", newline="\n").write("\n".join(macros) + "\n")
    open(os.path.join(args.out_dir, "tables.tex"), "w", encoding="utf-8", newline="\n").write("\n".join(tables))
    print(f"wrote {len(macros)} macros and {len(tables)} tables")


if __name__ == "__main__":
    main()
