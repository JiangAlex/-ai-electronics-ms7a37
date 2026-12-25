"""Read J3's placement readback to check QA's numbers (2026-12-25).

QA round-2 reason 1 asserts: J3 reads back at x=8.28, bbox right edge
16.00 mm exceeds the nominal 16.000 mm keepout left edge by 0.002 mm
(real geometric clearance 3 um). Verify from the raw readback.
"""
import json
from pathlib import Path

D = Path("/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/03_pcb/drafts")
d = json.loads((D / "pcb_place_check_v0.1_20261225.json").read_text())

pp = d.get("raw_stdout_part_placement")
print("=== raw_stdout_part_placement")
s = json.dumps(pp, ensure_ascii=False)
print(s[:3000])

print("\n=== raw_stdout_outline_readback")
print(json.dumps(d.get("raw_stdout_outline_readback"), ensure_ascii=False)[:1500])

# hunt for J3 anywhere
def walk(o, path=""):
    if isinstance(o, dict):
        for k, v in o.items():
            if isinstance(v, (dict, list)):
                walk(v, f"{path}/{k}")
            else:
                if "J3" in str(v) or "J3" in str(k):
                    print(f"  {path}/{k} = {str(v)[:200]}")
    elif isinstance(o, list):
        for i, v in enumerate(o):
            walk(v, f"{path}[{i}]")

print("\n=== J3 mentions")
walk(d)
