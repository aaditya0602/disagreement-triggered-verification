from __future__ import annotations

import argparse
import json
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

COLORS = {"single": "#257de0", "sc3": "#f47230", "always": "#00b894", "triggered": "#f2a600",
          "triggered_vote": "#ee7fac"}
SETTING_NAMES = {"main": "main (T=0.7)", "abl_temp0.3": "T=0.3", "abl_temp1.0": "T=1.0", "abl_diverse": "two prompt styles",
                 "abl_verifier7b": "7B verifier", "abl_verifier_llama": "Llama verifier",
                 "abl_model1.5b": "1.5B model"}
LABELS = {"single": "Single agent", "sc3": "Self-consistency (3 votes)", "always": "Always verify",
          "triggered": "Triggered (verifier)", "triggered_vote": "Triggered (vote)"}
DS_NAMES = {"gsm8k": "GSM8K (arithmetic)", "tabmwp": "TabMWP (table QA)"}
INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
WF = ["single", "sc3", "always", "triggered", "triggered_vote"]


def _style(ax, ylabel=None, xlabel=None):
    ax.set_facecolor("white")
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(AXIS)
    ax.tick_params(colors=INK2, labelsize=9)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    if ylabel:
        ax.set_ylabel(ylabel, color=INK2, fontsize=10)
    if xlabel:
        ax.set_xlabel(xlabel, color=INK2, fontsize=10)


def _save(fig, out_dir, name):
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, name)
    fig.savefig(path, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("wrote", path)


def cost_accuracy(s, out_dir):
    dss = list(s["workflows"])
    fig, axes = plt.subplots(1, len(dss), figsize=(5.2 * len(dss), 3.8), squeeze=False)
    for ax, ds in zip(axes[0], dss):
        d = s["workflows"][ds]
        for wf in [w for w in WF if w in d]:
            m = d[wf]
            ax.errorbar(m["tokens"], 100 * m["accuracy"], yerr=100 * m["acc_std_over_seeds"], fmt="o", ms=9,
                        color=COLORS[wf], ecolor=COLORS[wf], elinewidth=1.5, capsize=3,
                        markeredgecolor="white", markeredgewidth=2, label=LABELS[wf], zorder=3)
        _style(ax, "Accuracy (%)", "Mean tokens per question")
        ax.set_title(DS_NAMES.get(ds, ds), color=INK, fontsize=11, loc="left")
        ax.margins(x=0.15, y=0.25)
    handles, labels = axes[0][0].get_legend_handles_labels()
    fig.legend(handles, labels, frameon=False, fontsize=9, loc="lower center", ncol=len(labels), labelcolor=INK,
               bbox_to_anchor=(0.5, -0.02))  # one shared legend instead of point labels that overlap
    fig.suptitle("Accuracy vs. cost (error bars: std over seeds)", color=INK, fontsize=12, x=0.02, ha="left")
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    _save(fig, out_dir, "fig_cost_accuracy.png")


def difficulty(s, out_dir):
    bins = ["easy", "medium", "hard"]
    dss = list(s["difficulty"])
    fig, axes = plt.subplots(1, len(dss), figsize=(5.2 * len(dss), 3.6), squeeze=False)
    for ax, ds in zip(axes[0], dss):
        d = s["difficulty"][ds]
        wfs = [w for w in WF if w in d]
        width = 0.8 / len(wfs)
        for i, wf in enumerate(wfs):
            xs = [j + (i - (len(wfs) - 1) / 2) * width for j in range(len(bins))]
            ys = [100 * d[wf][b]["accuracy"] if b in d[wf] else 0 for b in bins]
            ax.bar(xs, ys, width=width - 0.03, color=COLORS[wf], label=LABELS[wf], edgecolor="white", linewidth=1)
        ax.set_xticks(range(len(bins)))
        ax.set_xticklabels([f"{b}\n(n={d[wfs[0]][b]['n']})" if b in d[wfs[0]] else b for b in bins])
        ax.set_ylim(0, 105)
        _style(ax, "Accuracy (%)")
        ax.set_title(DS_NAMES.get(ds, ds), color=INK, fontsize=11, loc="left")
    axes[0][-1].legend(frameon=False, fontsize=8, loc="upper right", labelcolor=INK)
    fig.suptitle("Accuracy by difficulty bin", color=INK, fontsize=12, x=0.02, ha="left")
    fig.tight_layout()
    _save(fig, out_dir, "fig_difficulty.png")


def signal(s, out_dir):
    dss = [ds for ds in s["signal"]]
    fig, ax = plt.subplots(figsize=(3.0, 2.7))  # sized for about 40% of the page width
    width = 0.36
    series = [("p_wrong_given_agree", "Solvers agree", "#257de0"), ("p_wrong_given_disagree", "Solvers disagree", "#f47230")]
    for i, (k, lab, col) in enumerate(series):
        xs = [j + (i - 0.5) * width for j in range(len(dss))]
        ys = [100 * s["signal"][ds][k] for ds in dss]
        ax.bar(xs, ys, width=width - 0.03, color=col, label=lab, edgecolor="white", linewidth=1)
        for x, y in zip(xs, ys):
            ax.text(x, y + 1.5, f"{y:.0f}%", ha="center", fontsize=9, color=INK)
    ax.set_xticks(range(len(dss)))
    ax.set_xticklabels([DS_NAMES.get(d, d).split(" (")[0] for d in dss])
    ax.set_ylim(0, 105)
    _style(ax, "Single-agent error rate (%)")
    ax.legend(frameon=False, fontsize=9, labelcolor=INK, loc="upper left")
    fig.tight_layout()
    _save(fig, out_dir, "fig_signal.png")


def verifier(s, out_dir):
    keep = [("triggered", "disagree_one_right", "Disagree,\none right"),
            ("triggered", "disagree_both_wrong", "Disagree,\nboth wrong"),
            ("always", "agree_both_right", "Agree,\nboth right"),
            ("always", "agree_both_wrong", "Agree,\nboth wrong")]
    dss = list(s["verifier"])
    ds_cols = {"gsm8k": "#257de0", "tabmwp": "#f47230"}
    fig, ax = plt.subplots(figsize=(4.0, 2.7))  # one panel, both datasets, sized for about 55% of the page width
    width = 0.8 / len(dss)
    for i, ds in enumerate(dss):
        vals = [s["verifier"][ds].get(wf, {}).get(cat) for wf, cat, _ in keep]
        xs = [j + (i - (len(dss) - 1) / 2) * width for j in range(len(keep))]
        ys = [100 * v["rate"] if v and v["n"] else 0 for v in vals]
        ax.bar(xs, ys, width=width - 0.03, color=ds_cols.get(ds, "#6a4ce2"), label=DS_NAMES.get(ds, ds).split(" (")[0],
               edgecolor="white", linewidth=1)
        for x, y, v in zip(xs, ys, vals):
            if v and v["n"]:
                ax.text(x, y + 2, f"{y:.0f}%", ha="center", fontsize=8, color=INK)
    ax.set_xticks(range(len(keep)))
    ax.set_xticklabels([lab for _, _, lab in keep], fontsize=9)
    ax.set_ylim(0, 125)
    ax.set_yticks([0, 25, 50, 75, 100])
    _style(ax, "Verifier answer correct (%)")
    ax.legend(frameon=False, fontsize=8, labelcolor=INK, loc="upper left", ncol=2)
    fig.tight_layout()
    _save(fig, out_dir, "fig_verifier.png")


def ablations(path, out_dir):
    with open(path, encoding="utf-8") as f:
        rows = json.load(f)
    settings = list(rows)
    dss = sorted({ds for r in rows.values() for ds in r})
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 3.6))
    ds_cols = {"gsm8k": "#257de0", "tabmwp": "#f47230"}
    width = 0.8 / len(dss)
    for k, (ax, key, ylab) in enumerate([(axes[0], "disagreement", "Disagreement rate (%)"),
                                         (axes[1], "gain", "Triggered − single accuracy (pts)")]):
        for i, ds in enumerate(dss):
            xs = [j + (i - (len(dss) - 1) / 2) * width for j in range(len(settings))]
            ys = []
            for st in settings:
                r = rows[st].get(ds, {})
                if key == "gain":
                    ys.append(100 * (r["triggered"] - r["single"]) if r.get("triggered") is not None and r.get("single") is not None else 0)
                else:
                    ys.append(100 * r[key] if r.get(key) is not None else 0)
            ax.bar(xs, ys, width=width - 0.03, color=ds_cols.get(ds, "#6a4ce2"), label=DS_NAMES.get(ds, ds),
                   edgecolor="white", linewidth=1)
        ax.set_xticks(range(len(settings)))
        ax.set_xticklabels([SETTING_NAMES.get(s, s) for s in settings], rotation=20, ha="right", fontsize=8)
        ax.axhline(0, color=AXIS, linewidth=1)
        _style(ax, ylab)
    axes[0].legend(frameon=False, fontsize=8, labelcolor=INK)
    fig.suptitle("Ablations", color=INK, fontsize=12, x=0.02, ha="left")
    fig.tight_layout()
    _save(fig, out_dir, "fig_ablations.png")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="main")
    ap.add_argument("--results-dir", default="results")
    ap.add_argument("--out-dir", default="figures")
    ap.add_argument("--ablations", action="store_true")
    args = ap.parse_args(argv)
    with open(os.path.join(args.results_dir, args.tag, "summary.json"), encoding="utf-8") as f:
        s = json.load(f)
    cost_accuracy(s, args.out_dir)
    difficulty(s, args.out_dir)
    signal(s, args.out_dir)
    verifier(s, args.out_dir)
    if args.ablations:
        ablations(os.path.join(args.results_dir, "ablations.json"), args.out_dir)


if __name__ == "__main__":
    main()
