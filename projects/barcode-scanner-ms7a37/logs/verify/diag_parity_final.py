"""Compare the two parity JSONs against the checker's expectations (2026-12-25).

work-16 was rejected: pcb_parity_final_v0.1_20251225.json is missing
raw_stdout.ok / raw_stdout.parity (and possibly more). Compare it with
pcb_parity_v0.1_20251224.json (step 1's file, which passed the same check)
to see the exact shape difference, and print the checker's own rules.
"""
import json
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
D = ROOT / "projects" / "barcode-scanner-ms7a37" / "03_pcb" / "drafts"

NAMES = {
    "pcb_parity_v0.1_20251224.json": "step1 parity (PASSED the check)",
    "pcb_parity_final_v0.1_20251225.json": "step4 parity (FAILED the check)",
}

for name, note in NAMES.items():
    p = D / name
    print(f"=== {name}  [{note}]")
    if not p.exists():
        print("  MISSING")
        continue
    print(f"  size = {p.stat().st_size} B")
    try:
        d = json.loads(p.read_text())
    except Exception as e:
        print(f"  JSON parse error: {e}")
        print(f"  raw head: {p.read_text(errors='replace')[:400]}")
        print()
        continue
    print(f"  top-level keys: {sorted(d.keys())}")
    rs = d.get("raw_stdout")
    if isinstance(rs, dict):
        print(f"  raw_stdout keys: {sorted(rs.keys())}")
    else:
        print(f"  raw_stdout type = {type(rs).__name__}  value = {str(rs)[:300]}")
    print()

print("=== checker rules (_PARITY_EQ / _PARITY_EMPTY)")
import importlib.util
import sys
MOD = ROOT / "projects" / "esp32s3-barcode-scanner" / "06_test" / "queue_core.py"
spec = importlib.util.spec_from_file_location("qc", MOD)
qc = importlib.util.module_from_spec(spec)
sys.modules["qc"] = qc
spec.loader.exec_module(qc)
print("  _PARITY_EQ   =", json.dumps(qc._PARITY_EQ, ensure_ascii=False, indent=2))
print("  _PARITY_EMPTY=", qc._PARITY_EMPTY)

print("\n=== which parity files satisfy the rule")
for p in sorted(D.glob("pcb_parity*.json")):
    try:
        d = json.loads(p.read_text())
    except Exception as e:
        print(f"  {p.name}: parse error {e}")
        continue
    miss = [k for k, v in qc._PARITY_EQ.items() if d.get(k) != v]
    nonempty = [k for k in qc._PARITY_EMPTY if d.get(k)]
    print(f"  {p.name}: missing/wrong={miss}  nonempty={nonempty}")
