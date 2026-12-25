"""Dump the structure of pcb_place_check_v0.1_20261225.json (2026-12-25).

The owner's instruction cites a control run WITHOUT --exempt at lines
36-67 of this file. Find where the control run actually is and what the
edge value in it is.
"""
import json
from pathlib import Path

P = Path("/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37"
         "/03_pcb/drafts/pcb_place_check_v0.1_20261225.json")
raw = P.read_text(encoding="utf-8")
lines = raw.splitlines()

print("=== top-level keys")
d = json.loads(raw)
for k, v in d.items():
    print(f"  {k}: {type(v).__name__}"
          + (f" (len {len(v)})" if isinstance(v, (list, dict)) else ""))

print("\n=== raw_stdout keys")
rs = d.get("raw_stdout") or {}
for k, v in rs.items():
    print(f"  {k}: {type(v).__name__}"
          + (f" (len {len(v)})" if isinstance(v, (list, dict)) else ""))

print("\n=== search the raw text for --exempt mentions")
for i, l in enumerate(lines, 1):
    if "--exempt" in l or "edge" in l.lower():
        print(f"{i:5d}| {l.strip()[:150]}")

print("\n=== lines 1-80")
for i in range(min(80, len(lines))):
    print(f"{i+1:5d}| {lines[i][:150]}")
