"""Dump the place_check additional_runs (2026-12-25).

QA round-2 reason 1 says: without --exempt there is edge=1 (J3 left
margin 0.30 mm < 0.75 mm), J3 reads back at x=8.28, bbox right edge
16.00 mm exceeding by 0.002 mm (real clearance 3 um).
Those numbers come from additional_runs in place_check_v0.1_20251225.json.
Read them so the PM instruction to step 4 is exact.
"""
import json
from pathlib import Path

D = Path("/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/03_pcb/drafts")
d = json.loads((D / "pcb_place_check_v0.1_20261225.json").read_text())

print("=== top-level keys:", list(d.keys()))
for i, r in enumerate(d.get("additional_runs") or [], 1):
    print(f"\n--- additional_run {i}")
    print("  tool:", r.get("tool", "")[-200:])
    rs = r.get("raw_stdout") or {}
    print("  raw_stdout.result:", rs.get("result"))
    print("  raw_stdout.counts:", json.dumps(rs.get("counts"), ensure_ascii=False))
    for k in ("edge", "keepout", "overlap", "hole", "off_board"):
        v = rs.get(k)
        if v:
            print(f"  raw_stdout.{k}:", json.dumps(v, ensure_ascii=False)[:600])
    for k, v in rs.items():
        if k in ("edge", "keepout", "overlap", "hole", "off_board", "result", "counts", "ok"):
            continue
        s = json.dumps(v, ensure_ascii=False)
        if len(s) < 800:
            print(f"  raw_stdout.{k}: {s[:800]}")

print("\n=== notes")
for n in d.get("notes") or []:
    print("  -", str(n)[:600])
