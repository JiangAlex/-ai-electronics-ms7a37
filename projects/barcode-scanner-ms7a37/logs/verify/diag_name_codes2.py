"""Char-by-char diff of the parity filenames + dump their real content (2026-12-25)."""
import json
import os
from pathlib import Path

D = Path("/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/03_pcb/drafts")

MY = {
    "pcb_parity_final_v0.1_20251225.json",
    "pcb_parity_v0.1_20251224.json",
}

actual = {}
for e in os.scandir(D):
    if "parity" in e.name:
        actual[e.name] = e

print("=== filename char diff (mine vs on-disk)")
for mine in sorted(MY):
    # find the on-disk name that differs only in non-alnum chars
    best = None
    for act in actual:
        if len(act) == len(mine):
            diffs = [(i, mine[i], act[i]) for i in range(len(mine)) if mine[i] != act[i]]
            if diffs and best is None:
                best = (act, diffs)
    if best:
        act, diffs = best
        print(f"  mine={mine!r}")
        print(f"  disk={act!r}")
        for i, a, b in diffs:
            print(f"    pos {i}: mine {a!r} (U+{ord(a):04X})  disk {b!r} (U+{ord(b):04X})")
    else:
        print(f"  mine={mine!r}  -> no same-length candidate")

print("\n=== content dump")
for act, e in sorted(actual.items()):
    print(f"\n--- {act!r}  {e.stat().st_size} B")
    txt = Path(e.path).read_text()
    try:
        d = json.loads(txt)
    except Exception as ex:
        print(f"  JSON parse error: {ex}")
        print(f"  raw: {txt[:500]}")
        continue
    print(f"  top keys: {sorted(d.keys())}")
    rs = d.get("raw_stdout")
    if isinstance(rs, dict):
        print(f"  raw_stdout keys: {sorted(rs.keys())}")
        for k, v in rs.items():
            print(f"    {k} = {str(v)[:200]}")
    else:
        print(f"  raw_stdout is {type(rs).__name__}: {str(rs)[:400]}")
    for k in ("op", "tool", "timestamp", "notes"):
        if k in d:
            print(f"  {k} = {str(d[k])[:200]}")
