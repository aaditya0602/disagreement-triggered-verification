from __future__ import annotations

import argparse
import json
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

COLORS = {"single": "#257de0", "sc3": "#f47230", "always": "#00b894", "triggered": "#f2a600",
          "triggered_vote": "#ee7fac"}
LABELS = {"single": "Single agent", "sc3": "Self-consistency (3)", "always": "Always verify",
          "triggered": "Disagreement-triggered", "triggered_vote": "Triggered vote (3rd sample)"}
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
            ax.annotate(LABELS[wf], (m["tokens"], 100 * m["accuracy"]), xytext=(8, -12 if wf == "sc3" else 6),
                        textcoords="offset points", fontsize=8, color=INK)
        _style(ax, "Accuracy (%)", "Mean tokens per question")
        ax.set_title(DS_NAMES.get(ds, ds), color=INK, fontsize=11, loc="left")
        ax.margins(x=0.25, y=0.25)
    axes[0][0].legend(frameon=False, fontsize=8, loc="lower right", labelcolor=INK)
    fig.suptitle("Accuracy vs. cost (error bars: std over seeds)", color=INK, fontsize=12, x=0.02, ha="left")
    fig.tight_layout()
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
    fig, ax = plt.subplots(figsize=(5.4, 3.6))
    width = 0.36
    series = [("p_wrong_given_agree", "Solvers agree", "#257de0"), ("p_wrong_given_disagree", "Solvers disagree", "#f47230")]
    for i, (k, lab, col) in enumerate(series):
        xs = [j + (i - 0.5) * width for j in range(len(dss))]
        ys = [100 * s["signal"][ds][k] for ds in dss]
        ax.bar(xs, ys, width=width - 0.03, color=col, label=lab, edgecolor="white", linewidth=1)
        for x, y in zip(xs, ys):
            ax.text(x, y + 1.5, f"{y:.0f}%", ha="center", fontsize=9, color=INK)
    ax.set_xticks(range(len(dss)))
    ax.set_xticklabels([DS_NAMES.get(d, d) for d in dss])
    ax.set_ylim(0, 105)
    _style(ax, "Single-agent error rate (%)")
    ax.legend(frameon=False, fontsize=9, labelcolor=INK)
    ax.set_title("Disagreement as an error signal", color=INK, fontsize=12, loc="left")
    fig.tight_layout()
    _save(fig, out_dir, "fig_signal.png")


def verifier(s, out_dir):
    keep = [("triggered", "disagree_one_right", "Disagree, one solver right"),
            ("triggered", "disagree_both_wrong", "Disagree, both wrong"),
            ("always", "agree_both_right", "Agree, both right"),
            ("always", "agree_both_wrong", "Agree, both wrong")]
    dss = list(s["verifier"])
    fig, axes = plt.subplots(1, len(dss), figsize=(5.2 * len(dss), 3.2), squeeze=False, sharey=True)
    for ax, ds in zip(axes[0], dss):
        rows = [(lab, s["verifier"][ds].get(wf, {}).get(cat)) for wf, cat, lab in keep]
        rows = [(lab, v) for lab, v in rows if v and v["n"]]
        ys = list(range(len(rows)))[::-1]
        ax.barh(ys, [100 * v["rate"] for _, v in rows], color="#00b894", height=0.6, edgecolor="white")
        for y, (_, v) in zip(ys, rows):
            ax.text(100 * v["rate"] + 1.5, y, f"{100 * v['rate']:.0f}%  (n={v['n']})", va="center", fontsize=8, color=INK)
        ax.set_yticks(ys)
        ax.set_yticklabels([lab for lab, _ in rows])
        ax.set_xlim(0, 125)
        _style(ax, xlabel="Verifier final answer correct (%)")
        ax.grid(axis="y", visible=False)
        ax.grid(axis="x", color=GRID, linewidth=0.8)
        ax.set_title(DS_NAMES.get(ds, ds), color=INK, fontsize=11, loc="left")
    fig.suptitle("What the verifier does, by solver outcome", color=INK, fontsize=12, x=0.02, ha="left")
    fig.tight_layout()
    _save(fig, out_dir, "fig_verifier.png")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="main")
    ap.add_argument("--results-dir", default="results")
    ap.add_argument("--out-dir", default="figures")
    args = ap.parse_args(argv)
    with open(os.path.join(args.results_dir, args.tag, "summary.json"), encoding="utf-8") as f:
        s = json.load(f)
    cost_accuracy(s, args.out_dir)
    difficulty(s, args.out_dir)
    signal(s, args.out_dir)
    verifier(s, args.out_dir)


if __name__ == "__main__":
    main()
