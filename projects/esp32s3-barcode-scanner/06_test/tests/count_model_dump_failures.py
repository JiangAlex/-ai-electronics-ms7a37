"""How often has this model_dump failure hit the six profiles?

Usage: python3 count_model_dump_failures.py
"""
from __future__ import annotations

from pathlib import Path

PROFILES = Path("/home/alex_chiang/.hermes/profiles")
NAMES = ("pm", "rd", "product", "ceo", "qa", "fw")

print(f"{'profile':<12} {'model_dump':>11} {'total lines':>11}")
print("-" * 36)
total = 0
for n in NAMES:
    f = PROFILES / f"ms7a37-{n}" / "logs" / "errors.log"
    if not f.exists():
        print(f"{'ms7a37-' + n:<12} {'(no log)':>11}")
        continue
    text = f.read_text(encoding="utf-8", errors="replace")
    hits = text.count("model_dump")
    total += hits
    print(f"{'ms7a37-' + n:<12} {hits:>11} {len(text.splitlines()):>11}")
print("-" * 36)
print(f"{'TOTAL':<12} {total:>11}")
