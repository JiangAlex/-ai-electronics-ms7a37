#!/usr/bin/env python3
"""Fire N Hermes-sized requests at the local LLM at the same time (5 agents at once).

  concurrent.py --tag strata-p1 [--n 5] [--max-tokens 256]

Each request gets a different first line in the system prompt so no request can
reuse another one's prompt cache. Appends one JSON line per request to
results/concurrent.jsonl and prints a summary.
"""
import argparse
import json
import os
import threading
import time
from pathlib import Path

import requests

from run_eval import HERE, RESULTS, load_env


def one(i, base, key, body, out):
    t0 = time.time()
    ttft, usage, err = None, None, None
    try:
        with requests.post(f"{base}/chat/completions", json=body, stream=True, timeout=1800,
                           headers={"Authorization": f"Bearer {key}"}) as r:
            if r.status_code != 200:
                err = f"HTTP {r.status_code}: {r.text[:200]}"
            else:
                for raw in r.iter_lines(delimiter=b"\n"):
                    raw = raw.decode("utf-8").strip()
                    if not raw.startswith("data:") or raw[5:].strip() == "[DONE]":
                        continue
                    c = json.loads(raw[5:])
                    usage = c.get("usage") or usage
                    for ch in c.get("choices") or []:
                        d = ch.get("delta") or {}
                        if ttft is None and (d.get("content") or d.get("reasoning_content")
                                             or d.get("tool_calls")):
                            ttft = time.time() - t0
    except Exception as e:  # noqa: BLE001 - record any failure
        err = repr(e)[:200]
    out[i] = {"req": i, "ttft_s": round(ttft, 1) if ttft else None,
              "total_s": round(time.time() - t0, 1),
              "prompt_tokens": (usage or {}).get("prompt_tokens"),
              "gen_tokens": (usage or {}).get("completion_tokens"), "error": err}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", required=True)
    ap.add_argument("--n", type=int, default=5)
    ap.add_argument("--max-tokens", type=int, default=256)
    ap.add_argument("--no-cache", action="store_true", help="cache_prompt=false (worst case)")
    ap.add_argument("--ask", help="replace the last user message (e.g. force a long answer)")
    ap.add_argument("--dump", default=str(HERE / "data" / "hermes_request.json"))
    a = ap.parse_args()
    load_env()
    base, key = os.environ["LOCAL_LLM_BASE"], os.environ["LOCAL_LLM_API_KEY"]
    template = json.loads(Path(a.dump).read_text())
    stamp = time.strftime("%H%M%S")
    bodies = []
    for i in range(a.n):
        b = json.loads(json.dumps(template))
        msgs = b["messages"]
        if msgs and msgs[0]["role"] == "system" and isinstance(msgs[0]["content"], str):
            msgs[0]["content"] = f"[agent-{i} run-{stamp}]\n" + msgs[0]["content"]
        else:
            msgs.insert(0, {"role": "system", "content": f"[agent-{i} run-{stamp}]"})
        b.update(model="local", max_tokens=a.max_tokens, stream=True,
                 stream_options={"include_usage": True})
        if a.ask:
            for m in reversed(msgs):
                if m["role"] == "user":
                    m["content"] = a.ask
                    break
        if a.no_cache:
            b["cache_prompt"] = False
        bodies.append(b)
    out = {}
    t0 = time.time()
    ths = [threading.Thread(target=one, args=(i, base, key, bodies[i], out)) for i in range(a.n)]
    for t in ths:
        t.start()
    for t in ths:
        t.join()
    wall = round(time.time() - t0, 1)
    RESULTS.mkdir(exist_ok=True)
    with (RESULTS / "concurrent.jsonl").open("a") as f:
        for i in range(a.n):
            rec = {"tag": a.tag, "n": a.n, "wall_s": wall, **out[i]}
            print(json.dumps(rec), flush=True)
            f.write(json.dumps(rec) + "\n")
    ok = [r for r in out.values() if not r["error"]]
    print(f"SUMMARY tag={a.tag} n={a.n} ok={len(ok)}/{a.n} wall={wall}s "
          f"ttft_max={max((r['ttft_s'] or 0) for r in ok) if ok else '-'}s")


if __name__ == "__main__":
    main()
