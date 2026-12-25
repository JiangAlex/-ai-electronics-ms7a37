"""Do all the G3 evidence paths in GATES.md actually exist?

gate_approve.py refuses to approve when an evidence file is missing, so
this is a pre-flight check. It also lists the files whose names use the
2025-12-25 vs 2026-12-25 spelling, because the project currently mixes
both (the owner's own instruction file is 20261225, the PCB deliverables
are 20251225).
"""
import re
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
PROJ = ROOT / "projects" / "barcode-scanner-ms7a37"
GATES = PROJ / "GATES.md"

line = next(l for l in GATES.read_text(encoding="utf-8").splitlines()
            if l.startswith("| G3"))
cells = [c.strip() for c in line.strip().strip("|").split("|")]
evidence = cells[6]
paths = re.findall(r"`([^`]+)`", evidence)

print(f"evidence entries: {len(paths)}\n")
missing = []
for p in paths:
    f = PROJ / p
    ok = f.exists()
    size = f.stat().st_size if ok else 0
    print(f"  [{'OK ' if ok else 'MISS'}] {p}" + (f"  ({size} B)" if ok else ""))
    if not ok:
        missing.append(p)

print("\n=== the open-items cell references")
for p in re.findall(r"`([^`]+)`", cells[7]):
    f = PROJ / p
    print(f"  [{'OK ' if f.exists() else 'MISS'}] {p}")
    if not f.exists():
        missing.append(p)

print("\n=== date spelling in the names")
for p in paths:
    m = re.search(r"(20\d{6})", p)
    if m:
        y, mo, d = m.group(1)[:4], m.group(1)[4:6], m.group(1)[6:]
        print(f"  {p}  -> {y}-{mo}-{d}")

print("\nMISSING:", missing if missing else "none")
raise SystemExit(1 if missing else 0)
