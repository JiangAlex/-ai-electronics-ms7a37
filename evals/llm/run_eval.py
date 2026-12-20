#!/usr/bin/env python3
"""Run the reasoning eval against an OpenAI-compatible llama-server.

  run_eval.py run --config Q4-off [--limit 3] [--sets project,gsm8k,math]
  run_eval.py summarize

Results: results/<config>.jsonl (one line per item, resumable).
API key: LOCAL_LLM_API_KEY from env or evals/llm/.env (never printed).
"""
import argparse
import json
import os
import sys
import time
from pathlib import Path

import requests
import yaml

from grading import grade

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
DEFAULT_BASE = "http://100.70.162.36:8080/v1"

THINK = {"temperature": 1.0, "top_p": 0.95, "top_k": 20, "min_p": 0.0, "presence_penalty": 0.0}
NOTHINK = {"temperature": 0.7, "top_p": 0.8, "top_k": 20, "min_p": 0.0, "presence_penalty": 1.5}
# Qwen3-2507 official: Instruct 0.7/0.8/20, Thinking 0.6/0.95/20
Q3_THINK = {"temperature": 0.6, "top_p": 0.95, "top_k": 20, "min_p": 0.0, "presence_penalty": 0.0}

CONFIGS = {
    "Q4-off":   {"serve": "qwen4", "sampling": NOTHINK, "effort": "off"},
    "Q4-low":   {"serve": "qwen4", "sampling": THINK, "effort": "low"},
    "Q4-high":  {"serve": "qwen4", "sampling": THINK, "effort": "high"},
    "Q3-Inst":  {"serve": "qwen3-inst", "sampling": NOTHINK, "effort": None},
    "Q3-Think": {"serve": "qwen3-think", "sampling": Q3_THINK, "effort": None},
    # Qwen3.5-9B (fits fully in 8 GB). Official: thinking general 1.0/0.95/20/pp1.5;
    # non-thinking reasoning tasks 1.0/0.95/20/pp1.5. Thinking is toggled by enable_thinking.
    "Q35-think": {"serve": "qwen35-9b", "effort": None, "kwargs": {"enable_thinking": True},
                  "sampling": {"temperature": 1.0, "top_p": 0.95, "top_k": 20, "min_p": 0.0,
                               "presence_penalty": 1.5}},
    "Q35-off":   {"serve": "qwen35-9b", "effort": None, "kwargs": {"enable_thinking": False},
                  "sampling": {"temperature": 1.0, "top_p": 0.95, "top_k": 20, "min_p": 0.0,
                               "presence_penalty": 1.5}},
}

SUFFIX = {
    "numeric": "\n\n請逐步計算。最後一行只寫 `ANSWER: <數字>`（不要寫單位）。",
    "choice": "\n\n請說明理由。最後一行只寫 `ANSWER: <選項字母>`。",
    "gsm8k": "\n\nSolve step by step. On the last line write only `ANSWER: <number>`.",
    "math": "\n\nSolve step by step. Put the final answer in \\boxed{}.",
}


def load_env():
    if os.environ.get("LOCAL_LLM_API_KEY"):
        return
    f = HERE / ".env"
    if f.exists():
        for line in f.read_text().splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def load_items(sets):
    items = []
    if "project" in sets:
        doc = yaml.safe_load((HERE / "questions_project.yaml").read_text())
        items += doc["questions"]
    for name, fn in (("gsm8k", "gsm8k_30.jsonl"), ("math", "math500_30.jsonl")):
        if name in sets:
            items += [json.loads(l) for l in (HERE / "data" / fn).read_text().splitlines() if l.strip()]
    return items


def build_body(cfg, prompt, max_tokens):
    body = {"model": "local", "messages": [{"role": "user", "content": prompt}],
            "max_tokens": max_tokens, "stream": True,
            "stream_options": {"include_usage": True}, **cfg["sampling"]}
    if cfg["effort"] is not None:
        body["reasoning_effort"] = cfg["effort"]
        kw = {"reasoning_effort": cfg["effort"]}
        if cfg["effort"] == "off":
            kw["enable_thinking"] = False
        body["chat_template_kwargs"] = kw
    if cfg.get("kwargs"):
        body["chat_template_kwargs"] = {**body.get("chat_template_kwargs", {}), **cfg["kwargs"]}
    return body


def call(base, key, body, timeout):
    """Stream one chat completion. Returns dict with content, reasoning, timings."""
    t0 = time.time()
    ttft = None
    content, reasoning = [], []
    usage, finish, timings = None, None, None
    with requests.post(f"{base}/chat/completions", json=body, stream=True, timeout=timeout,
                       headers={"Authorization": f"Bearer {key}"}) as r:
        r.raise_for_status()
        # Split on b"\n" only: str.splitlines() also breaks on U+2028/U+0085 etc.,
        # which can appear inside streamed JSON strings.
        for raw in r.iter_lines(delimiter=b"\n"):
            raw = raw.decode("utf-8").strip()
            if not raw.startswith("data:"):
                continue
            data = raw[5:].strip()
            if data == "[DONE]":
                break
            chunk = json.loads(data)
            usage = chunk.get("usage") or usage
            timings = chunk.get("timings") or timings
            for ch in chunk.get("choices") or []:
                d = ch.get("delta") or {}
                piece_r = d.get("reasoning_content") or d.get("reasoning")
                piece_c = d.get("content")
                if (piece_r or piece_c) and ttft is None:
                    ttft = time.time() - t0
                if piece_r:
                    reasoning.append(piece_r)
                if piece_c:
                    content.append(piece_c)
                finish = ch.get("finish_reason") or finish
    return {"content": "".join(content), "reasoning": "".join(reasoning), "usage": usage,
            "finish": finish, "timings": timings, "ttft": ttft, "elapsed": time.time() - t0}


def reasoning_tokens(res):
    """Estimate reasoning tokens by character share of completion tokens."""
    comp = (res.get("usage") or {}).get("completion_tokens") or 0
    r, c = len(res["reasoning"]), len(res["content"])
    if r + c == 0:
        return 0
    return round(comp * r / (r + c))


def cmd_run(a):
    load_env()
    key = os.environ.get("LOCAL_LLM_API_KEY")
    if not key:
        sys.exit("LOCAL_LLM_API_KEY not set (evals/llm/.env)")
    cfg = CONFIGS[a.config]
    RESULTS.mkdir(exist_ok=True)
    out = RESULTS / f"{a.config}.jsonl"
    done = set()
    if out.exists():
        done = {json.loads(l)["id"] for l in out.read_text().splitlines() if l.strip()}
    items = [x for x in load_items(a.sets.split(",")) if x["id"] not in done]
    if a.limit:
        items = items[:a.limit]
    print(f"{a.config}: {len(items)} to run, {len(done)} already done", flush=True)
    for it in items:
        body = build_body(cfg, it["question"].strip() + SUFFIX[it["type"]], a.max_tokens)
        rec = {"id": it["id"], "type": it["type"], "config": a.config, "ref": it["answer"]}
        try:
            res = call(a.base, key, body, a.timeout)
            ok, got = grade(it, res["content"] or res["reasoning"])
            usage = res["usage"] or {}
            rec.update(correct=bool(ok), extracted=got, finish=res["finish"],
                       truncated=res["finish"] == "length",
                       prompt_tokens=usage.get("prompt_tokens"),
                       completion_tokens=usage.get("completion_tokens"),
                       reasoning_tokens_est=reasoning_tokens(res),
                       ttft_s=res["ttft"], elapsed_s=round(res["elapsed"], 2),
                       gen_tps=(res["timings"] or {}).get("predicted_per_second"),
                       content=res["content"][-4000:], reasoning_len=len(res["reasoning"]))
        except Exception as e:  # record and continue; rerun picks it up after deleting the line
            rec.update(correct=False, error=repr(e)[:500])
        with out.open("a") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        print(f"  {it['id']}: {'OK ' if rec.get('correct') else 'NG '} "
              f"{rec.get('elapsed_s', '-')}s tok={rec.get('completion_tokens')} "
              f"{'TRUNC' if rec.get('truncated') else ''}{rec.get('error', '')}", flush=True)


def cmd_summarize(a):
    rows = []
    for name in CONFIGS:
        f = RESULTS / f"{name}.jsonl"
        if not f.exists():
            continue
        recs = [json.loads(l) for l in f.read_text().splitlines() if l.strip()]
        groups = {"project": ("numeric", "choice"), "gsm8k": ("gsm8k",), "math": ("math",)}
        acc = {}
        for g, types in groups.items():
            sub = [r for r in recs if r["type"] in types]
            acc[g] = f"{sum(r['correct'] for r in sub)}/{len(sub)}" if sub else "-"
        ok = [r for r in recs if "error" not in r]
        n = max(len(ok), 1)
        rows.append([name, acc["project"], acc["gsm8k"], acc["math"],
                     f"{sum(r['correct'] for r in recs)}/{len(recs)}",
                     f"{sum(r['elapsed_s'] for r in ok) / n:.0f}",
                     f"{sum(r.get('reasoning_tokens_est') or 0 for r in ok) / n:.0f}",
                     f"{sum(r.get('completion_tokens') or 0 for r in ok) / n:.0f}",
                     str(sum(1 for r in recs if r.get("truncated"))),
                     str(sum(1 for r in recs if "error" in r))])
    head = ["設定", "專案題", "GSM8K", "MATH-500", "合計", "平均秒/題", "平均思考 token(估)",
            "平均輸出 token", "截斷", "錯誤"]
    lines = ["# 推理能力彙總", "", "| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    lines += ["| " + " | ".join(r) + " |" for r in rows]
    text = "\n".join(lines) + "\n"
    (RESULTS / "accuracy_summary.md").write_text(text)
    print(text)


def cmd_regrade(a):
    """Re-score stored records with the current grader and answer key (no model calls)."""
    items = {x["id"]: x for x in load_items(["project", "gsm8k", "math"])}
    for name in CONFIGS:
        f = RESULTS / f"{name}.jsonl"
        if not f.exists():
            continue
        recs = [json.loads(l) for l in f.read_text().splitlines() if l.strip()]
        changed = 0
        for r in recs:
            if "error" in r or r.get("content") is None:
                continue
            it = items[r["id"]]
            ok, got = grade(it, r["content"])
            if bool(ok) != r["correct"] or str(it["answer"]) != str(r["ref"]):
                changed += 1
                print(f"  {name} {r['id']}: {r['correct']} -> {bool(ok)}")
            r.update(correct=bool(ok), extracted=got, ref=it["answer"])
        tmp = f.with_suffix(".tmp")
        tmp.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in recs))
        tmp.replace(f)
        print(f"{name}: {changed} changed")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--config", required=True, choices=CONFIGS)
    r.add_argument("--base", default=os.environ.get("LOCAL_LLM_BASE", DEFAULT_BASE))
    r.add_argument("--sets", default="project,gsm8k,math")
    r.add_argument("--limit", type=int, default=0)
    r.add_argument("--max-tokens", type=int, default=16384)
    r.add_argument("--timeout", type=int, default=3600)
    r.set_defaults(fn=cmd_run)
    s = sub.add_parser("summarize")
    s.set_defaults(fn=cmd_summarize)
    g = sub.add_parser("regrade")
    g.set_defaults(fn=cmd_regrade)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
