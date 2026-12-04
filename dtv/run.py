from __future__ import annotations

import argparse
import json
import os
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

from .data import load_jsonl
from .llm import OllamaClient
from .scoring import is_correct
from .workflows import WORKFLOWS, Agents


def parse_args(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--dataset", required=True, choices=["gsm8k", "tabmwp"])
    p.add_argument("--n", type=int, default=150, help="number of evaluation items (prefix of the processed file)")
    p.add_argument("--seeds", type=int, nargs="+", default=[0])
    p.add_argument("--model", default="qwen2.5:3b")
    p.add_argument("--verifier-model", default=None, help="defaults to --model")
    p.add_argument("--temperature", type=float, default=0.7)
    p.add_argument("--solver-max-tokens", type=int, default=512)
    p.add_argument("--verifier-max-tokens", type=int, default=640)
    p.add_argument("--diverse", action="store_true", help="second solver uses the alternative 'plan' prompt")
    p.add_argument("--mixed-models", nargs="+", default=["qwen2.5:3b", "llama3.2:3b", "gemma2:2b"],
                   help="one solver per model for the mixed3 vote")
    p.add_argument("--workflows", nargs="+", default=list(WORKFLOWS), choices=list(WORKFLOWS))
    p.add_argument("--workers", type=int, default=2)
    p.add_argument("--tag", default="main", help="results go to results/<tag>/")
    p.add_argument("--data-dir", default="data/processed")
    p.add_argument("--cache", default="cache/llm_cache.jsonl")
    p.add_argument("--records-file", default="records.jsonl",
                   help="output file inside results/<tag>/ (use a separate file for an extra pass run in parallel)")
    return p.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    examples = load_jsonl(os.path.join(args.data_dir, f"{args.dataset}_eval.jsonl"))[: args.n]
    out_dir = os.path.join("results", args.tag)
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, args.records_file)
    with open(os.path.join(out_dir, f"config_{args.dataset}.json"), "w", encoding="utf-8") as f:
        json.dump(vars(args), f, indent=2)

    done = set()
    if os.path.exists(out_path):
        with open(out_path, encoding="utf-8") as f:
            for line in f:
                r = json.loads(line)
                done.add((r["dataset"], r["id"], r["seed"], r["workflow"]))

    agents = Agents(OllamaClient(args.cache), args.model, args.verifier_model, args.temperature,
                    args.solver_max_tokens, args.verifier_max_tokens, args.diverse, args.mixed_models)
    lock = threading.Lock()

    def run_item(ex, seed):
        rows = []
        for name in args.workflows:
            if (ex.dataset, ex.id, seed, name) in done:  # resume: already written
                continue
            res = WORKFLOWS[name](agents, ex, seed)
            rows.append({
                "tag": args.tag, "dataset": ex.dataset, "id": ex.id, "seed": seed, "workflow": name,
                "difficulty": ex.difficulty, "difficulty_bin": ex.difficulty_bin,
                "pred": res.pred, "gold": ex.answer,
                "correct": is_correct(res.pred, ex.answer, ex.answer_kind, ex.choices),
                "n_calls": res.n_calls, "prompt_tokens": res.prompt_tokens,
                "completion_tokens": res.completion_tokens,
                "total_tokens": res.prompt_tokens + res.completion_tokens,
                "latency_s": round(res.latency_s, 3), "disagreement": res.disagreement,
                "verifier_called": res.verifier_called, "extra": res.extra,
                "model": args.model, "verifier_model": args.verifier_model or args.model,
                "temperature": args.temperature, "diverse": args.diverse,
            })
        if rows:
            with lock, open(out_path, "a", encoding="utf-8") as f:
                for r in rows:
                    f.write(json.dumps(r, ensure_ascii=False) + "\n")
        return rows

    jobs = [(ex, s) for s in args.seeds for ex in examples]
    t0, n_done = time.time(), 0
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = [pool.submit(run_item, ex, s) for ex, s in jobs]
        for fut in as_completed(futures):
            fut.result()
            n_done += 1
            if n_done % 10 == 0 or n_done == len(jobs):
                el = time.time() - t0
                print(f"[{args.tag}/{args.dataset}] {n_done}/{len(jobs)} items  "
                      f"{el / 60:.1f} min elapsed, ~{el / n_done * (len(jobs) - n_done) / 60:.1f} min left",
                      flush=True)


if __name__ == "__main__":
    main()
