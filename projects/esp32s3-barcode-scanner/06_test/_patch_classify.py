"""Classify a request into three honest states, not two.

The owner asked: "啟動佇列: 除了 ms7a37-ds-migrate-2, 還有其他的也是已完成,
但又在 可啟動的 request ?"

They were right. The list only had two buckets, so three different
situations all landed in "可啟動":

  * never run at all            (ms7a37-fw-build-1 - no state file)
  * ran and finished as failed  (the three guardtest requests)
  * interrupted half way        (ms7a37-parts-verify-1 - process is gone)

Only the first one is really "waiting to be started". The second one has
already run to the end - re-running it changes nothing unless the owner
wants to. The third one failed and does need a re-run.

New classification, per request:

  never      no state file at all              -> 可啟動（尚未執行）
  failed     state says failed                 -> 已結束（失敗），可重跑
  stale      state says running/waiting but the
             process is gone and the work is
             not finished                        -> 上次中斷，可重跑
  done       every declared output is really
             on disk                             -> 已完成

The Web GUI shows four groups so the owner can see at a glance which is
which. The guardtest requests are finished self-tests: they now sit under
"已結束" instead of pretending to be work waiting to start.
"""
from pathlib import Path

CORE = Path("/home/alex_chiang/ai-electronics-ms7a37/projects/esp32s3-barcode-scanner/06_test/queue_core.py")
core = CORE.read_text(encoding="utf-8")

# ------------------------------------------------------------------ helper
HELPER = '''

def classify_request(rid: str, req: dict) -> str:
    """never | failed | stale | done - the honest state of a request.

    never   it has never been run
    failed  it ran to the end and ended in failure
    stale   it was interrupted (the process is gone, the work is not done)
    done    every declared output is really on disk
    """
    sf = STATE_DIR / f"{rid}.state.json"
    prog = real_progress(req)
    if not sf.exists():
        return "never"
    try:
        st = json.loads(sf.read_text(encoding="utf-8"))
    except Exception:
        return "never"
    status = str(st.get("status") or "")
    if status == "done" or (prog["total"] and prog["done"]):
        return "done"
    if status == "failed":
        return "failed"
    if status in ("running", "waiting_approval", "waiting_owner", "waiting_answer"):
        return "stale" if st_pid_dead(sf) else "running"
    return "never"

'''
anchor = "def _request_summary(req: dict) -> str:"
assert core.count(anchor) == 1
core = core.replace(anchor, HELPER.lstrip("\n") + anchor)
print("ok: classify_request")

# ------------------------------------------------------------------ describe_requests
OLD = '''    # The state file can be stale: the agent may have written the
    # deliverables and then died waiting for an approval that never came.
    # Ask the files on disk what really happened.
    prog = real_progress(req)
    if prog["total"]:
        if prog["done"] and not done:
            done = True
            state = "實際產出已到位（state 檔過期）"
        elif not prog["done"] and state in ("running", "waiting_approval",
                                            "waiting_owner", "waiting_answer"):
            # the process is gone but the work is not finished -> it failed
            if st_pid_dead(sf):
                state = f"失敗：程序已停止，產出缺 {prog['total'] - prog['have']} 個"
'''

NEW = '''    # The state file can be stale: the agent may have written the
    # deliverables and then died waiting for an approval that never came.
    # Ask the files on disk what really happened.
    prog = real_progress(req)
    kind = classify_request(rid, req)
    if kind == "done" and not done:
        done = True
        state = "實際產出已到位（state 檔過期）"
    elif kind == "failed" and not state:
        state = "上次執行失敗"
    elif kind == "stale":
        miss = prog["total"] - prog["have"]
        state = f"上次中斷（程序已停止），產出缺 {miss} 個" if prog["total"] else "上次中斷（程序已停止）"
'''
assert core.count(OLD) == 1, f"describe block count={core.count(OLD)}"
core = core.replace(OLD, NEW)
print("ok: describe_requests classification")

OLD_RET = '''        "done": done,
        "have": prog["have"],'''
NEW_RET = '''        "done": done,
        "kind": kind,
        "have": prog["have"],'''
assert core.count(OLD_RET) == 1, f"return count={core.count(OLD_RET)}"
core = core.replace(OLD_RET, NEW_RET)
print("ok: kind field")

# ------------------------------------------------------------------ CLI text
OLD_TXT = '''        if d.get("done"):
            detail.append("已完成，不必再啟動")'''
NEW_TXT = '''        if d.get("done"):
            detail.append("已完成，不必再啟動")
        elif d.get("kind") == "failed":
            detail.append("上次已執行完但失敗，可重跑")
        elif d.get("kind") == "stale":
            detail.append("上次中斷，可重跑")
        elif d.get("kind") == "never":
            detail.append("尚未執行過")'''
assert core.count(OLD_TXT) == 1, f"text count={core.count(OLD_TXT)}"
core = core.replace(OLD_TXT, NEW_TXT)
print("ok: cli text")

compile(core, str(CORE), "exec")
print("SYNTAX OK")
CORE.write_text(core, encoding="utf-8")
print("core written", len(core))
