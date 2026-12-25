"""List everything in the drafts dir and find the real report filenames (2026-12-25).

The request's produces list `pcb_v0.1_20251224.md` but that path does not
exist on disk, while `pcb_parity_v0.1_20261224.json` does. Find out which
directory each file actually lives in and what the real names are.
"""
import os
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
PROJ = ROOT / "projects" / "barcode-scanner-ms7a37"

for rel in ("03_pcb/drafts", "logs/worklog"):
    d = PROJ / rel
    print(f"=== {rel}  exists={d.exists()}")
    if not d.exists():
        continue
    for e in sorted(os.scandir(d), key=lambda x: x.name):
        st = e.stat()
        kind = "DIR " if e.is_dir() else "FILE"
        print(f"  {kind} {e.name:56s} {st.st_size:>9d} B")

print("\n=== search the whole project for pcb_v0.1* and parity_final*")
for p in PROJ.rglob("pcb_v0.1*"):
    print(f"  {p}  {p.stat().st_size} B")
for p in PROJ.rglob("*parity_final*"):
    print(f"  {p}  {p.stat().st_size} B")
