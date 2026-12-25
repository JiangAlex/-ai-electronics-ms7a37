"""Print the full antenna_keepout_pour_check block (2026-12-25).

It lives in pcb_drc_v0.1_20261225.json under
raw_stdout_copper_pour.antenna_keepout_pour_check.
"""
import json
from pathlib import Path

D = Path("/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/03_pcb/drafts")
drc = json.loads((D / "pcb_drc_v0.1_20261225.json").read_text())
cp = drc["raw_stdout_copper_pour"]
print("=== keys of raw_stdout_copper_pour:", list(cp.keys()))
ak = cp.get("antenna_keepout_pour_check")
print(json.dumps(ak, ensure_ascii=False, indent=2))

print("\n=== regions")
print(json.dumps(cp.get("regions"), ensure_ascii=False, indent=2)[:2000])

print("\n=== pours (trimmed)")
for p in cp.get("pours", []):
    q = dict(p)
    for k in list(q):
        v = q[k]
        if isinstance(v, (list, dict)) and len(str(v)) > 300:
            q[k] = f"<{type(v).__name__} len={len(v)}>"
    print(json.dumps(q, ensure_ascii=False, indent=2))
