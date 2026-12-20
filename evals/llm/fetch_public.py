#!/usr/bin/env python3
"""Download official GSM8K test and MATH-500, sample N each with a fixed seed.

Sources (official only):
  GSM8K   : github.com/openai/grade-school-math  (test.jsonl)
  MATH-500: huggingface.co/datasets/HuggingFaceH4/MATH-500 (test.jsonl)
"""
import argparse
import hashlib
import json
import random
from pathlib import Path

import requests

HERE = Path(__file__).resolve().parent
SOURCES = {
    "gsm8k": "https://raw.githubusercontent.com/openai/grade-school-math/master/grade_school_math/data/test.jsonl",
    "math500": "https://huggingface.co/datasets/HuggingFaceH4/MATH-500/resolve/main/test.jsonl",
}


def load(url):
    r = requests.get(url, timeout=60)
    r.raise_for_status()
    rows = [json.loads(line) for line in r.text.splitlines() if line.strip()]
    return rows, hashlib.sha256(r.content).hexdigest()


def gsm8k_item(i, row):
    return {"id": f"G{i:02d}", "type": "gsm8k", "question": row["question"],
            "answer": row["answer"].split("####")[-1].strip().replace(",", "")}


def math_item(i, row):
    return {"id": f"M{i:02d}", "type": "math", "question": row["problem"],
            "answer": row["answer"], "level": row.get("level"), "subject": row.get("subject")}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=30)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--out", default=str(HERE / "data"))
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    meta = {"seed": a.seed, "n": a.n, "sources": {}}
    for name, url in SOURCES.items():
        rows, digest = load(url)
        idx = sorted(random.Random(a.seed).sample(range(len(rows)), a.n))
        make = gsm8k_item if name == "gsm8k" else math_item
        items = [dict(make(k + 1, rows[j]), src_index=j) for k, j in enumerate(idx)]
        (out / f"{name}_{a.n}.jsonl").write_text(
            "".join(json.dumps(x, ensure_ascii=False) + "\n" for x in items))
        meta["sources"][name] = {"url": url, "sha256": digest, "total": len(rows), "indices": idx}
        print(f"{name}: {len(rows)} rows, sampled {a.n}")
    (out / "sources.json").write_text(json.dumps(meta, indent=2))


if __name__ == "__main__":
    main()
