"""Inspect the G3 batons of the current run (2026-12-25 14:1x).

Confirms that the new request really carries the per-baton scoping:
  * each work baton prompt states its own scope limit
  * the PM correction block is only in the step-4 baton
  * each baton prompt names its worklog
  * every baton records which produces files it owns
"""
import json
import re
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
QL = ROOT / "logs" / "queue" / "gate-barcode-scanner-ms7a37-g3"
STATE = ROOT / "logs" / "queue" / "gate-barcode-scanner-ms7a37-g3.state.json"
REQ = ROOT / "logs" / "queue" / "requests" / "gate-barcode-scanner-ms7a37-g3.json"

MARK_PM = "PM 對 2026-12-25 13:29 QA 退回 3 條之獨立複驗與修法"

st = json.loads(STATE.read_text())
print(f"state status = {st.get('status')}")
stage = st.get("stage") or {}
print(f"phase = {stage.get('phase')}  step = {stage.get('step')}  attempt = {stage.get('attempt')}")
print()

print("=== batons (this run)")
for b in st.get("batons", []):
    print(f"  {b.get('id'):16s} {b.get('status'):18s} rc={b.get('rc')}")

print("\n=== prompt scoping check per baton prompt file")
for p in sorted(QL.glob("*_G3-work-*.prompt.txt")):
    txt = p.read_text(encoding="utf-8", errors="replace")
    head = txt.strip().splitlines()[0] if txt.strip() else ""
    n_pm = txt.count(MARK_PM)
    n_wl = len(re.findall(r"logs/worklog/g3_work\d", txt))
    n_scope = 1 if ("本棒範圍限制" in txt or "本棒就是負責修正" in txt) else 0
    print(f"  {p.name:34s} scope={n_scope} pmfix={n_pm} worklog_refs={n_wl}")
    print(f"      {head[:100]}")

print("\n=== request work_steps summary")
req = json.loads(REQ.read_text())
steps = (req["stages"][0].get("work_steps") or [])
print(f"  steps={len(steps)}")
for i, sp in enumerate(steps, 1):
    pr = sp.get("prompt", "")
    print(f"  step{i} timeout={sp.get('timeout')} "
          f"pmfix={pr.count(MARK_PM)} "
          f"scope={'Y' if ('本棒範圍限制' in pr or '本棒就是負責修正' in pr) else 'N'} "
          f"produces={len(sp.get('produces', []))}")
    for f in sp.get("produces", []):
        print(f"      {f}")
