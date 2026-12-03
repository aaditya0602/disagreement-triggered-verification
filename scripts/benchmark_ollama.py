from __future__ import annotations

import argparse
import os
import statistics
import time

import requests

PROMPT = ("Natalia sold clips to 48 of her friends in April, and then she sold half as many clips in May. "
          "How many clips did Natalia sell altogether in April and May?\n\nSolve the problem. Think step by step. "
          "End your response with a line of the form 'Answer: <final answer>'.")


def call(url, model, seed, max_tokens):
    t0 = time.perf_counter()
    r = requests.post(f"{url}/api/generate", json={
        "model": model, "prompt": PROMPT, "stream": False,
        "options": {"temperature": 0.7, "seed": seed, "num_predict": max_tokens}}, timeout=900)
    r.raise_for_status()
    d = r.json()
    wall = time.perf_counter() - t0
    gen = d["eval_count"] / (d["eval_duration"] / 1e9) if d.get("eval_duration") else float("nan")
    pp = d["prompt_eval_count"] / (d["prompt_eval_duration"] / 1e9) if d.get("prompt_eval_duration") else float("nan")
    return wall, gen, pp, d.get("load_duration", 0) / 1e9


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="+", default=["qwen2.5:3b"])
    ap.add_argument("--runs", type=int, default=3)
    ap.add_argument("--max-tokens", type=int, default=256)
    ap.add_argument("--url", default=os.environ.get("OLLAMA_URL", "http://localhost:11434"))
    args = ap.parse_args()

    print(f"server {args.url}")
    print(f"{'model':16s} {'load s':>7s} {'gen tok/s':>10s} {'prompt tok/s':>13s} {'s/call':>7s}")
    for m in args.models:
        _, _, _, load = call(args.url, m, 0, 8)
        res = [call(args.url, m, s + 1, args.max_tokens) for s in range(args.runs)]
        print(f"{m:16s} {load:7.1f} {statistics.mean(r[1] for r in res):10.1f} "
              f"{statistics.mean(r[2] for r in res):13.1f} {statistics.mean(r[0] for r in res):7.1f}")


if __name__ == "__main__":
    main()
