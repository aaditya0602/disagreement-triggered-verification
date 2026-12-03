from __future__ import annotations

import hashlib
import json
import os
import threading
import time
from dataclasses import dataclass

import requests

OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434")


@dataclass
class LLMResponse:
    text: str
    prompt_tokens: int
    completion_tokens: int
    latency_s: float
    cached: bool = False

    @property
    def total_tokens(self) -> int:
        return self.prompt_tokens + self.completion_tokens


class OllamaClient:
    def __init__(self, cache_path: str = "cache/llm_cache.jsonl", url: str | None = None,
                 timeout: int = 600, num_ctx: int = 4096, retries: int = 3):
        self.url = (url or OLLAMA_URL).rstrip("/")
        self.timeout = timeout
        self.num_ctx = num_ctx
        self.retries = retries
        self.cache_path = cache_path
        self._lock = threading.Lock()
        self._cache: dict[str, dict] = {}
        if cache_path:
            os.makedirs(os.path.dirname(cache_path) or ".", exist_ok=True)
            if os.path.exists(cache_path):
                with open(cache_path, encoding="utf-8") as f:
                    for line in f:
                        line = line.strip()
                        if line:
                            rec = json.loads(line)
                            self._cache[rec["key"]] = rec

    @staticmethod
    def _key(model, system, prompt, temperature, seed, max_tokens) -> str:
        raw = json.dumps([model, system, prompt, round(float(temperature), 4), int(seed), int(max_tokens)],  # everything that changes the output
                         ensure_ascii=False)
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()

    def generate(self, model: str, prompt: str, system: str | None = None, temperature: float = 0.0,
                 seed: int = 0, max_tokens: int = 512) -> LLMResponse:
        key = self._key(model, system, prompt, temperature, seed, max_tokens)
        with self._lock:
            rec = self._cache.get(key)
        if rec is not None:
            return LLMResponse(rec["text"], rec["prompt_tokens"], rec["completion_tokens"],
                               rec["latency_s"], cached=True)

        payload = {
            "model": model,
            "prompt": prompt,
            "stream": False,
            "options": {"temperature": temperature, "seed": seed, "num_predict": max_tokens,
                        "num_ctx": self.num_ctx},
        }
        if system:
            payload["system"] = system

        last_err = None
        for attempt in range(self.retries):
            try:
                t0 = time.perf_counter()
                r = requests.post(f"{self.url}/api/generate", json=payload, timeout=self.timeout)
                r.raise_for_status()
                data = r.json()
                latency = time.perf_counter() - t0
                break
            except (requests.RequestException, ValueError) as e:
                last_err = e
                time.sleep(2 * (attempt + 1))
        else:
            raise RuntimeError(f"Ollama call failed after {self.retries} attempts: {last_err}")

        rec = {
            "key": key,
            "model": model,
            "text": data.get("response", ""),
            "prompt_tokens": int(data.get("prompt_eval_count", 0)),
            "completion_tokens": int(data.get("eval_count", 0)),
            "latency_s": round(latency, 3),
        }
        with self._lock:
            self._cache[key] = rec
            if self.cache_path:
                with open(self.cache_path, "a", encoding="utf-8") as f:
                    f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        return LLMResponse(rec["text"], rec["prompt_tokens"], rec["completion_tokens"], rec["latency_s"])
