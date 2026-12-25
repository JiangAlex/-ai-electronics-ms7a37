"""Print the real content of the two parity JSONs (2026-12-25).

My first probe reported MISSING for files that glob() found, so it had a
path bug. Use os.scandir on the real directory and dump the raw text of
the two parity files, plus the shape of their JSON.
"""
import json
import os
from pathlib import Path

D = Path("/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/03_pcb/drafts")
print(f"dir exists = {D.exists()}")
for e in sorted(os.scandir(D), key=lambda x: x.name):
    if e.name.endswith(".json"):
        print(f"  {e.name:48s} {e.stat().st_size:>8d} B")

for name in ("pcb_parity_v0.1_20251224.json", "pcb_parity_final_v0.1_20251225.json"):
    p = D / name
    print(f"\n=== {name}")
    print(f"  exists={p.exists()}")
    if not p.exists():
        continue
    txt = p.read_text()
    print(f"  --- raw text (first 1200 chars) ---")
    print(txt[:1200])
    try:
        d = json.loads(txt)
    except Exception as e:
        print(f"  JSON parse error: {e}")
        continue
    print(f"  --- shape ---")
    print(f"  top keys: {sorted(d.keys())}")
    rs = d.get("raw_stdout")
    print(f"  raw_stdout type: {type(rs).__name__}")
    if isinstance(rs, dict):
        print(f"  raw_stdout keys: {sorted(rs.keys())}")
        for k, v in rs.items():
            if isinstance(v, dict):
                print(f"    {k}: dict keys={sorted(v.keys())}")
            else:
                print(f"    {k}: {v!r}"[:160])
    else:
        print(f"  raw_stdout raw: {str(rs)[:600]}")
