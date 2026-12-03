from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.request
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dtv.data import load_gsm8k, load_tabmwp, save_jsonl, stratified_sample  # noqa: E402

SOURCES = {
    "gsm8k_test.jsonl": "https://raw.githubusercontent.com/openai/grade-school-math/master/grade_school_math/data/test.jsonl",
    "tabmwp_test.json": "https://raw.githubusercontent.com/lupantech/PromptPG/main/data/tabmwp/problems_test.json",
}


def download(raw_dir: str) -> None:
    os.makedirs(raw_dir, exist_ok=True)
    for name, url in SOURCES.items():
        path = os.path.join(raw_dir, name)
        if not os.path.exists(path):
            print(f"downloading {url}")
            urllib.request.urlretrieve(url, path)


def describe(name, full, sample) -> dict:
    def stats(xs):
        return {"n": len(xs), "bins": dict(Counter(e.difficulty_bin for e in xs)),
                "answer_kind": dict(Counter(e.answer_kind for e in xs)),
                "mean_difficulty": round(sum(e.difficulty for e in xs) / max(1, len(xs)), 2)}
    d = {"full_after_cleaning": stats(full), "eval_sample": stats(sample)}
    if name == "tabmwp":
        d["eval_sample"]["ques_type"] = dict(Counter(e.meta["ques_type"] for e in sample))
    return d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw-dir", default="data/raw")
    ap.add_argument("--out-dir", default="data/processed")
    ap.add_argument("--n", type=int, default=300)
    ap.add_argument("--seed", type=int, default=4824)
    args = ap.parse_args()

    download(args.raw_dir)
    os.makedirs(args.out_dir, exist_ok=True)
    gsm = load_gsm8k(os.path.join(args.raw_dir, "gsm8k_test.jsonl"))
    tab = load_tabmwp(os.path.join(args.raw_dir, "tabmwp_test.json"))
    gsm_s = stratified_sample(gsm, args.n, args.seed)
    tab_s = stratified_sample(tab, args.n, args.seed, key=lambda e: (e.difficulty_bin, e.meta["ques_type"]))
    save_jsonl(gsm_s, os.path.join(args.out_dir, "gsm8k_eval.jsonl"))
    save_jsonl(tab_s, os.path.join(args.out_dir, "tabmwp_eval.jsonl"))

    stats = {"seed": args.seed, "gsm8k": describe("gsm8k", gsm, gsm_s), "tabmwp": describe("tabmwp", tab, tab_s)}
    with open(os.path.join(args.out_dir, "stats.json"), "w", encoding="utf-8") as f:
        json.dump(stats, f, indent=2)
    print(json.dumps(stats, indent=2))


if __name__ == "__main__":
    main()
