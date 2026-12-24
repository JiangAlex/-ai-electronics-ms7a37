"""The state of the failed G0 run, and what a re-run needs.

Usage: python3 g0_status.py
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
STATE = ROOT / "logs/queue/gate-barcode-scanner-ms7a37-g0.state.json"
REQ = ROOT / "logs/queue/requests/gate-barcode-scanner-ms7a37-g0.json"

st = json.loads(STATE.read_text(encoding="utf-8"))
req = json.loads(REQ.read_text(encoding="utf-8"))

print(f"queue      : {st['name']}")
print(f"status     : {st['status']}")
print(f"stage      : G{st.get('stage', {}).get('gate', '?')} "
      f"phase={st.get('stage', {}).get('phase')}")
print()

for b in st.get("batons", []):
    print(f"baton {b['id']}: {b['status']} rc={b.get('rc')}")
    print(f"  profile : {b.get('profile')}")
    print(f"  run_id  : {b.get('run_id')}")
    print(f"  produced: {b.get('produced')}")
    if b.get("note"):
        print(f"  note    : {b['note'][:160]}")
print()

stage = req["stages"][0]
print("the request still on disk:")
print(f"  gate          : {stage['gate']}")
print(f"  owner_profile : {stage['owner_profile']}")
print(f"  produces      :")
for p in stage.get("produces", []):
    print(f"    {p}")
print()

# Is the deliverable there?
for p in stage.get("produces", []):
    pth = ROOT / p
    print(f"  {'present' if pth.exists() else 'MISSING'}  {pth.name}")

# Is the project directory there?
proj = ROOT / "projects/barcode-scanner-ms7a37"
print()
print(f"the project directory: {'present' if proj.exists() else 'MISSING'}")
if proj.exists():
    for sub in sorted(p.name for p in proj.iterdir()):
        print(f"  {sub}")
