"""Check that the page shows the PM's reasons, not just the QA's.

Background
----------
The 8766 page has a "failure" column.  It comes from
queue_core.failure_reason_from_state().  For a gate the runner stopped
because the return budget ran out (status "waiting_owner"), the old
rule only looked at phase "qa" with a QA verdict, so the PM's own
verdict (phase "review", a fail record with no "by" key) produced an
empty column: the owner saw "startable: True" and no reason at all.

The rule must match reopen_gate_for_another_fix_round() exactly: what
the page shows as an open failure is what the next press of 啟動 hands
to the owner role.

Checks a good case and six bad ones.
"""
import json
import sys
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
sys.path.insert(0, str(ROOT / "projects" / "esp32s3-barcode-scanner" / "06_test"))
import queue_core as qc  # noqa: E402

fails = []


def ck(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name, detail)
    if not cond:
        fails.append(name)


def st(status="waiting_owner", phase="review", reviews=None, **extra):
    d = {"name": "x", "mode": "stages", "status": status,
         "stage": {"idx": 0, "phase": phase, "attempt": 9,
                   "reviews": reviews if reviews is not None else []},
         "batons": []}
    d.update(extra)
    return d


PM_FAIL = [{"n": 4, "result": "fail",
            "reasons": ["交付物未反映 D-048", "§6.1 開孔表仍寫位置待老闆指定"]}]
QA_FAIL = [{"n": 3, "by": "QA", "result": "fail", "reasons": ["QA 說的問題"]}]

# --- the good cases -------------------------------------------------

r = qc.failure_reason_from_state(st(reviews=PM_FAIL))
ck("PM 的 fail 在 review 階段會顯示", len(r) == 2, str(r))
ck("顯示的是 PM 的兩條理由",
   "D-048" in r[0] and "6.1" in r[1], str(r))

r = qc.failure_reason_from_state(st(phase="qa", reviews=QA_FAIL))
ck("QA 的 fail 在 qa 階段會顯示（既有行為未壞）", len(r) == 1, str(r))

# --- the bad cases --------------------------------------------------

r = qc.failure_reason_from_state(st(status="done", reviews=PM_FAIL))
ck("已完成的關卡不顯示失敗理由", r == [], str(r))

r = qc.failure_reason_from_state(st(status="waiting_answer", reviews=PM_FAIL))
ck("等待答題的關卡不顯示失敗理由", r == [], str(r))

r = qc.failure_reason_from_state(st(phase="qa", reviews=PM_FAIL))
ck("PM 的 fail 不該出現在 qa 階段", r == [], str(r))

r = qc.failure_reason_from_state(st(phase="review", reviews=QA_FAIL))
ck("QA 的 fail 不該出現在 review 階段", r == [], str(r))

r = qc.failure_reason_from_state(st(phase="work", reviews=PM_FAIL))
ck("work 階段（正在做）不顯示失敗理由", r == [], str(r))

r = qc.failure_reason_from_state(st(reviews=[{"n": 4, "result": "pass"}]))
ck("最後一筆是 pass 就沒有失敗理由", r == [], str(r))

r = qc.failure_reason_from_state(st(reviews=[]))
ck("沒有 review 記錄就沒有失敗理由", r == [], str(r))

# --- the real G4 state ----------------------------------------------

real = ROOT / "logs/queue/gate-barcode-scanner-ms7a37-g4.state.json"
if real.exists():
    stt = json.loads(real.read_text(encoding="utf-8"))
    r = qc.failure_reason_from_state(stt)
    ck("真實 G4 state 會顯示 PM 的 10 條理由", len(r) == 10, f"{len(r)} 條")
    ck("真實 G4 的理由含 D-048", any("D-048" in x for x in r))
else:
    print("SKIP 真實 G4 state 不存在")

print()
if fails:
    print(f"{len(fails)} FAIL:", fails)
    sys.exit(1)
print("ALL PASS")
