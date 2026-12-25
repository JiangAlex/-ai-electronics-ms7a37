"""Wait for the G3 queue to finish and report the outcome (2026-12-25).

Polls the G3 state file until the status leaves "running", then prints a
verdict summary:
  * final status
  * the last batons with their rc
  * whether each `produces` file of the request exists and is non-empty
  * whether the QA report exists and what its `result` is
  * whether the PM review JSON exists
  * whether GATES.md shows G3 as approved
The queue may also stop at `waiting_owner` (G6 only) or `failed`.
"""
import json
import os
import time
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
STATE = ROOT / "logs" / "queue" / "gate-barcode-scanner-ms7a37-g3.state.json"
REQ = ROOT / "logs" / "queue" / "requests" / "gate-barcode-scanner-ms7a37-g3.json"
QA_DIR = ROOT / "projects" / "barcode-scanner-ms7a37" / "logs" / "verify" / "qa"
REV_DIR = ROOT / "projects" / "barcode-scanner-ms7a37" / "logs" / "verify"

TIMEOUT = 3 * 3600
POLL = 30

t0 = time.time()
last = None
while time.time() - t0 < TIMEOUT:
    try:
        st = json.loads(STATE.read_text())
    except Exception as e:
        print(f"state read error: {e}", flush=True)
        time.sleep(POLL)
        continue
    status = st.get("status")
    stage = st.get("stage") or {}
    line = (status, stage.get("phase"), stage.get("step"), stage.get("attempt"))
    if line != last:
        print(f"[{time.strftime('%H:%M:%S')}] status={status} phase={stage.get('phase')} "
              f"step={stage.get('step')} attempt={stage.get('attempt')}", flush=True)
        last = line
    if status != "running":
        break
    time.sleep(POLL)

st = json.loads(STATE.read_text())
print("\n=== FINAL")
print(f"status = {st.get('status')}")
stage = st.get("stage") or {}
print(f"phase  = {stage.get('phase')} step={stage.get('step')} attempt={stage.get('attempt')}")
if stage.get("reviews"):
    for rv in stage["reviews"]:
        print(f"  review n={rv.get('n')} by={rv.get('by')} result={rv.get('result')}")
        for r in (rv.get("reasons") or [])[:6]:
            print(f"     reason: {r[:220]}")
        print(f"     report: {rv.get('report')}")

print("\n=== batons (last 8)")
for b in st.get("batons", [])[-8:]:
    print(f"  {b.get('id'):16s} {b.get('status'):18s} rc={b.get('rc')} "
          f"{(b.get('note') or '')[:120]}")

print("\n=== produces audit")
req = json.loads(REQ.read_text())
steps = req["stages"][0].get("work_steps") or []
missing = []
for sp in steps:
    for rel in sp.get("produces", []):
        p = ROOT / rel
        if not p.exists():
            missing.append((rel, "MISSING"))
            print(f"  MISSING  {rel}")
        else:
            sz = p.stat().st_size
            flag = "  <-- EMPTY" if sz == 0 else ""
            print(f"  ok  {sz:>8d} B  {rel}{flag}")
            if sz == 0:
                missing.append((rel, "EMPTY"))
print(f"\n  produces problems: {len(missing)}")

print("\n=== QA / review / gate")
qas = sorted(QA_DIR.glob("queue_gate-barcode-scanner-ms7a37-g3_G3_qa*.json"),
             key=lambda p: p.stat().st_mtime)
for q in qas:
    try:
        d = json.loads(q.read_text())
        print(f"  {q.name}  result={d.get('result')}  mtime={time.strftime('%H:%M:%S', time.localtime(q.stat().st_mtime))}")
    except Exception as e:
        print(f"  {q.name}  parse error: {e}")
revs = sorted(REV_DIR.glob("queue_gate-barcode-scanner-ms7a37-g3_G3_review_*.json"),
              key=lambda p: p.stat().st_mtime)
for r in revs:
    try:
        d = json.loads(r.read_text())
        print(f"  {r.name}  result={d.get('result')}")
    except Exception as e:
        print(f"  {r.name}  parse error: {e}")
gates = ROOT / "projects" / "barcode-scanner-ms7a37" / "GATES.md"
if gates.exists():
    for ln in gates.read_text().splitlines():
        if ln.strip().startswith("|") and "G3" in ln:
            print(f"  GATES.md G3 row: {ln.strip()[:200]}")
print("\nWAIT_G3: finished")
