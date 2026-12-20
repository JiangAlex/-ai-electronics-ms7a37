#!/usr/bin/env python3
"""Replay a real Hermes request (system prompt + tools) and measure time to first token.

  ttft.py --tag qwen4-mtp [--reps 3] [--dump data/hermes_request.json]

Prompt cache is disabled (cache_prompt=false) so every repetition processes the
full prompt. Appends one JSON line per repetition to results/ttft.jsonl.
"""
import argparse
import json
import os
import time
from pathlib import Path

import requests

from run_eval import HERE, RESULTS, load_env


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", required=True)
    ap.add_argument("--reps", type=int, default=3)
    ap.add_argument("--dump", default=str(HERE / "data" / "hermes_request.json"))
    ap.add_argument("--extra", default="{}", help="JSON merged into the request body")
    a = ap.parse_args()
    load_env()
    base, key = os.environ["LOCAL_LLM_BASE"], os.environ["LOCAL_LLM_API_KEY"]
    body = json.loads(Path(a.dump).read_text())
    body.update(model="local", max_tokens=32, stream=True, cache_prompt=False,
                stream_options={"include_usage": True})
    body.update(json.loads(a.extra))
    RESULTS.mkdir(exist_ok=True)
    for i in range(a.reps):
        t0 = time.time()
        ttft, timings, usage = None, None, None
        with requests.post(f"{base}/chat/completions", json=body, stream=True, timeout=1800,
                           headers={"Authorization": f"Bearer {key}"}) as r:
            r.raise_for_status()
            for raw in r.iter_lines(delimiter=b"\n"):
                raw = raw.decode("utf-8").strip()
                if not raw.startswith("data:") or raw[5:].strip() == "[DONE]":
                    continue
                c = json.loads(raw[5:])
                timings = c.get("timings") or timings
                usage = c.get("usage") or usage
                for ch in c.get("choices") or []:
                    d = ch.get("delta") or {}
                    if ttft is None and (d.get("content") or d.get("reasoning_content")
                                         or d.get("tool_calls")):
                        ttft = time.time() - t0
        rec = {"tag": a.tag, "rep": i, "ttft_s": round(ttft or -1, 2),
               "total_s": round(time.time() - t0, 2),
               "prompt_tokens": (usage or {}).get("prompt_tokens"),
               "prompt_tps": round((timings or {}).get("prompt_per_second") or 0, 1),
               "gen_tps": round((timings or {}).get("predicted_per_second") or 0, 1)}
        print(json.dumps(rec), flush=True)
        with (RESULTS / "ttft.jsonl").open("a") as f:
            f.write(json.dumps(rec) + "\n")


if __name__ == "__main__":
    main()
