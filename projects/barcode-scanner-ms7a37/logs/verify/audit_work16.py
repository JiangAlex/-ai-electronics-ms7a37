"""Audit what step 4 (work-16) actually produced (2026-12-25).

The baton failed only on the parity JSON's raw_stdout being a JSON *string*
instead of a nested object. Everything else it was asked to do may already
be in place. Verify:
  * §11 INTERFACES.md handover section in the final report
  * the R16 dissipation formula and conclusion
  * the D-039 four-layer stackup annotation in the place/stackup report
  * the step-4 worklog
  * the PNG evidence files
"""
import json
import re
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
PROJ = ROOT / "projects" / "barcode-scanner-ms7a37"
DRAFTS = PROJ / "03_pcb" / "drafts"
WORKLOG = PROJ / "logs" / "worklog"

rep = DRAFTS / "pcb_v0.1_20261224.md"
txt = rep.read_text()
lines = txt.splitlines()
print(f"=== final report: {rep.name}  {len(txt)} chars, {len(lines)} lines")

print("\n[1] §11 INTERFACES.md handover")
hits = [i for i, l in enumerate(lines, 1) if "INTERFACES" in l]
if hits:
    for i in hits:
        print(f"  line {i}: {lines[i-1][:160]}")
else:
    print("  NOT FOUND")

print("\n[2] R16 dissipation")
for i, l in enumerate(lines, 1):
    if re.search(r"R16", l) and re.search(r"(mW|W|功耗|發熱|P\s*=|功率)", l):
        print(f"  line {i}: {l[:200]}")

print("\n[3] D-039 stackup annotation in place/stackup report")
ps = DRAFTS / "pcb_s2_place_stackup_v0.1_20251225.md"
if ps.exists():
    for i, l in enumerate(ps.read_text().splitlines(), 1):
        if "D-039" in l or ("實體堆疊" in l and "完成" in l):
            print(f"  line {i}: {l[:180]}")
else:
    print("  report missing")

print("\n[4] step-4 worklog")
wl = WORKLOG / "g3_work4_rf_power_report_20251225.md"
if wl.exists():
    print(f"  {wl.name}  {wl.stat().st_size} B")
    print("  head:", wl.read_text().splitlines()[0][:160] if wl.read_text().splitlines() else "")
else:
    print("  MISSING")

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
print("\n[5] PNG evidence")
for p in sorted(DRAFTS.glob("*.png")):
    b = p.read_bytes()[:8]
    print(f"  {p.name:46s} {p.stat().st_size:>8d} B  is_png={b == PNG_MAGIC}")

print("\n[6] parity files: shape of raw_stdout")
for name in ("pcb_parity_v0.1_20261224.json", "pcb_parity_final_v0.1_20261225.json"):
    p = DRAFTS / name
    if not p.exists():
        print(f"  {name}: MISSING")
        continue
    d = json.loads(p.read_text())
    rs = d.get("raw_stdout")
    kind = "OBJECT (ok)" if isinstance(rs, dict) else f"STRING (not ok)"
    print(f"  {name}: raw_stdout is {kind}")
