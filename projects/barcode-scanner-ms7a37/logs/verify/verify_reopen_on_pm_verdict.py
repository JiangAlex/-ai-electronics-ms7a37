"""Check the reopen path for a gate that stopped on a PM verdict.

Background
----------
relay_queue.py stops a gate whose PM review failed MAX_RETURNS times:
status becomes "waiting_owner" and the phase stays at "review"
(relay_queue.py:1320-1325).  Pressing the owner's start button again
used to re-run the PM review baton on the very same deliverable, get
the same verdict, and stop again -- the owner role never saw the
reasons and could never fix anything.  The 2026-12-22 fix only covered
the QA case (phase == "qa").

G4 is stuck in exactly that state right now: PM review 4 failed with 15
reasons (D-048 not reflected in the deliverable).

This checks the fix, both ways:
  1. the good case -- a state waiting on a PM verdict is reset to "work"
     and the reasons are what the owner role gets;
  2. the bad cases -- states that must NOT be touched are left alone:
     a QA verdict waiting at "review", a queue waiting for an answer,
     a running queue, a finished queue, a PM fail at the wrong phase.

The bad cases are the point: a fix that resets any waiting_owner state
would silently re-run gates the owner never asked for.
"""
import json
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
sys.path.insert(0, str(ROOT / "projects/esp32s3-barcode-scanner/06_test"))
import queue_core as qc  # noqa: E402

fails = []


def ck(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + (("  " + extra) if extra else ""))
    if not cond:
        fails.append(name)


def make_state(status, phase, reviews, attempt=9):
    """Build a state dict like the one relay_queue.py writes."""
    return {"name": "gate-x", "mode": "stages", "project": "x", "status": status,
            "stage": {"idx": 0, "phase": phase, "attempt": attempt, "reviews": reviews},
            "batons": []}


def run_reopen(state):
    """Write the state to a temp file, run the reopen helper, read it back."""
    tmp = Path(tempfile.mkdtemp())
    try:
        sf = tmp / "gate-x.state.json"
        sf.write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")
        orig = qc.state_path
        qc.state_path = lambda name, _p=sf: _p
        try:
            msg = qc.reopen_gate_for_another_fix_round("gate-x")
        finally:
            qc.state_path = orig
        after = json.loads(sf.read_text(encoding="utf-8"))
        return msg, after
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


PM_FAIL = {"n": 4, "result": "fail", "reasons": ["交付物未反映 D-048", "§6.1 開孔表仍寫位置待老闆指定"]}
QA_FAIL = {"n": 3, "by": "QA", "result": "fail", "reasons": ["DRC 有 2 個錯誤"],
           "report": "logs/verify/qa/queue_x_qa3.json"}
PM_ASK = {"n": 2, "result": "ask", "reasons": []}

print("=== good case: PM verdict stopped at review")
msg, after = run_reopen(make_state("waiting_owner", "review", [PM_FAIL]))
ck("PM 退回被重設為 work 階段", after["stage"]["phase"] == "work", after["stage"]["phase"])
ck("退回計數歸零", after["stage"]["attempt"] == 0, str(after["stage"]["attempt"]))
ck("status 改為 failed（可被 runner 接手）", after["status"] == "failed", after["status"])
ck("訊息說明是 PM 退回", "PM" in msg, msg[:70])
ck("理由沒被丟掉（work 棒靠它拿到要修什麼）",
   len(after["stage"]["reviews"][0]["reasons"]) == 2)

print()
print("=== bad case 1: QA verdict stopped at review (not PM's business)")
msg, after = run_reopen(make_state("waiting_owner", "review", [QA_FAIL]))
ck("phase 維持 review", after["stage"]["phase"] == "review", after["stage"]["phase"])
ck("attempt 未被歸零", after["stage"]["attempt"] == 9, str(after["stage"]["attempt"]))

print()
print("=== bad case 2: QA verdict stopped at qa (the old case, must still work)")
msg, after = run_reopen(make_state("waiting_owner", "qa", [QA_FAIL]))
ck("QA 在 qa 階段仍被重設為 work", after["stage"]["phase"] == "work", after["stage"]["phase"])
ck("訊息說明是 QA 退回", "QA" in msg, msg[:70])

print()
print("=== bad case 3: PM verdict at the qa phase (wrong phase, leave alone)")
msg, after = run_reopen(make_state("waiting_owner", "qa", [PM_FAIL]))
ck("phase 維持 qa", after["stage"]["phase"] == "qa", after["stage"]["phase"])

print()
print("=== bad case 4: waiting for an answer, not for a verdict")
msg, after = run_reopen(make_state("waiting_answer", "review", [PM_ASK]))
ck("phase 維持 review", after["stage"]["phase"] == "review", after["stage"]["phase"])
ck("status 未被改動", after["status"] == "waiting_answer", after["status"])

print()
print("=== bad case 5: queue still running")
msg, after = run_reopen(make_state("running", "review", [PM_FAIL]))
ck("status 維持 running", after["status"] == "running", after["status"])
ck("phase 維持 review", after["stage"]["phase"] == "review", after["stage"]["phase"])

print()
print("=== bad case 6: queue already done")
msg, after = run_reopen(make_state("done", "approve", [PM_FAIL]))
ck("status 維持 done", after["status"] == "done", after["status"])
ck("phase 維持 approve", after["stage"]["phase"] == "approve", after["stage"]["phase"])

print()
print("=== bad case 7: no failing review at all")
msg, after = run_reopen(make_state("waiting_owner", "review", [PM_ASK]))
ck("phase 維持 review（沒有 fail 可退）", after["stage"]["phase"] == "review", after["stage"]["phase"])

print()
if fails:
    print("FAILED:", len(fails))
    for f in fails:
        print("  -", f)
    sys.exit(1)
print("ALL PASS")
