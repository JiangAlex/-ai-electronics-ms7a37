"""Decide the real state of a queue from its ACTUAL outputs, not the stale state file.

Two problems the owner pointed out on 2026-12-20:

1. `ms7a37-ds-migrate-2` showed up as still pending ("等老闆處理") in the
   佇列 section even though its work was actually finished:
     - shared/reference/indexes/datasheets_index.md   exists, 13181 bytes
     - .../logs/verify/qa/ds_migration_report.md      exists, 14135 bytes
   The state file still said `waiting_owner` because the baton was waiting
   for an approval that had timed out; the agent had already written the
   deliverables before that.

2. `ms7a37-parts-verify-1` showed as a running/failed item with no
   explanation of what it is for. Its process is long dead (the pid is
   gone) and it produced nothing, so the honest state is "failed, and here
   is what it was supposed to do".

So: a baton is only "really done" when every file in `produces` exists AND
carries real content - judged by relay_queue's own `output_is_real()`.
A queue whose state says `running` but whose process is dead is reported
as `failed`, not as `running`.

The stale state file is never rewritten here (relay_queue owns it); this
only fixes what the Web GUI and the CLI report.
"""
from pathlib import Path

CORE = Path("/home/alex_chiang/ai-electronics-ms7a37/projects/esp32s3-barcode-scanner/06_test/queue_core.py")
core = CORE.read_text(encoding="utf-8")

# ---------------------------------------------------------------- helper
HELPER = '''

def _produces_of(req: dict) -> list[str]:
    """Every file this request is supposed to produce."""
    out = []
    for b in (req.get("batons") or []):
        out.extend(b.get("produces") or [])
    for s in (req.get("stages") or []):
        out.extend(s.get("produces") or [])
    return [str(p) for p in out]


def real_progress(req: dict) -> dict:
    """What the request actually achieved, judged from the files on disk.

    Returns:
      done      bool   - every declared produce exists with real content
      have      int    - how many produces are really there
      total     int    - how many produces were declared
      missing   list   - the produces that are not there (or are placeholders)
      blocked   str    - why it stopped, empty when it is still working
    """
    req = req or {}
    produces = _produces_of(req)
    total = len(produces)
    if not total:
        return {"done": False, "have": 0, "total": 0, "missing": [], "blocked": ""}

    try:
        rq, _ = load_relay()
        is_real = rq.output_is_real
    except Exception:
        def is_real(p):
            try:
                return len(Path(p).read_text(encoding="utf-8", errors="replace").strip()) > 16, ""
            except Exception:
                return False, ""

    have = 0
    missing = []
    for p in produces:
        good, why = is_real(p)
        if good:
            have += 1
        else:
            missing.append(f"{Path(p).name}（{why or '不存在'}）")
    return {"done": have == total, "have": have, "total": total,
            "missing": missing, "blocked": ""}


def _request_file(rid: str):
    p = STATE_DIR / "requests" / f"{rid}.json"
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return {}

'''

anchor = "\n# ------------------------------------------------------------------ run a queue\n"
assert core.count(anchor) == 1, f"anchor count={core.count(anchor)}"
core = core.replace(anchor, HELPER + anchor)
print("ok: helper inserted")

# ---------------------------------------------------------------- describe_requests
OLD = '''    state = ""
    done = False
    sf = STATE_DIR / f"{rid}.state.json"
    if sf.exists():
        try:
            st = json.loads(sf.read_text(encoding="utf-8"))
            status = str(st.get("status") or "")
            if st.get("dry_run"):
                # a dry-run only exercises the flow; it never did the work
                state = f"dry-run 完成（未真正執行，status={status}）"
            else:
                state = status
                done = status == "done"
        except Exception:
            state = ""
'''

NEW = '''    state = ""
    done = False
    sf = STATE_DIR / f"{rid}.state.json"
    if sf.exists():
        try:
            st = json.loads(sf.read_text(encoding="utf-8"))
            status = str(st.get("status") or "")
            if st.get("dry_run"):
                # a dry-run only exercises the flow; it never did the work
                state = f"dry-run 完成（未真正執行，status={status}）"
            else:
                state = status
                done = status == "done"
        except Exception:
            state = ""

    # The state file can be stale: the agent may have written the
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

assert core.count(OLD) == 1, f"state block count={core.count(OLD)}"
core = core.replace(OLD, NEW)
print("ok: describe_requests real progress")

# ---------------------------------------------------------------- return fields
OLD_RET = '''        "needs": needs,
        "state": state,
        "done": done,
    }'''
NEW_RET = '''        "needs": needs,
        "state": state,
        "done": done,
        "have": prog["have"],
        "total": prog["total"],
        "missing": prog["missing"],
    }'''
assert core.count(OLD_RET) == 1, f"return count={core.count(OLD_RET)}"
core = core.replace(OLD_RET, NEW_RET)
print("ok: return fields")

# ---------------------------------------------------------------- the pid check
PID_HELPER = '''

def st_pid_dead(sf) -> bool:
    """True when the state file's process is definitely gone.

    A state file that still says "running" but whose pid no longer exists
    is a dead run, not a live one.
    """
    try:
        q = json.loads(Path(sf).read_text(encoding="utf-8"))
    except Exception:
        return False
    pid = q.get("pid")
    if not pid:
        return True
    return not Path(f"/proc/{pid}").exists()

'''
assert core.count(anchor) == 1
core = core.replace(anchor, PID_HELPER + anchor)
print("ok: pid helper")

# ---------------------------------------------------------------- queue_inputs
OLD_QI = '''        out.append({
            "queue": redact(q.get("name", "")),
            "status": status,
            "queue_file": qf,
            "runnable": bool(qf) and Path(qf).exists() and QUEUE_RE.match(q.get("name", "")) is not None,
            "batons": batons,
            "updated": q.get("updated"),
            "host": q.get("host", ""),
        })'''

NEW_QI = '''        # What did this queue really achieve? The state file lies when the
        # agent died mid-flight.
        req = {}
        try:
            req = json.loads(Path(qf).read_text(encoding="utf-8"))
        except Exception:
            pass
        prog = real_progress(req)
        real_status = status
        note = ""
        if prog["total"]:
            if prog["done"]:
                real_status = "done"
            elif status == "running" and st_pid_dead(sf):
                real_status = "failed"
                note = f"程序已停止，產出缺 {prog['total'] - prog['have']} 個：" + "、".join(prog["missing"][:3])
        out.append({
            "queue": redact(q.get("name", "")),
            "status": real_status,
            "queue_file": qf,
            "runnable": bool(qf) and Path(qf).exists() and QUEUE_RE.match(q.get("name", "")) is not None,
            "batons": batons,
            "updated": q.get("updated"),
            "host": q.get("host", ""),
            "have": prog["have"],
            "total": prog["total"],
            "missing": prog["missing"],
            "note": note,
            "summary": _first_line(req.get("summary") or "") or _request_summary(req),
        })'''

assert core.count(OLD_QI) == 1, f"queue_inputs count={core.count(OLD_QI)}"
core = core.replace(OLD_QI, NEW_QI)
print("ok: queue_inputs real status")

# summary helper (reuse the same logic as describe_requests)
SUM_HELPER = '''

def _request_summary(req: dict) -> str:
    """One line describing what a request is for."""
    s = _first_line((req or {}).get("summary") or "")
    if s:
        return s
    for b in ((req or {}).get("batons") or []):
        s = _first_line(str(b.get("prompt") or ""))
        if s:
            return s
    stages = (req or {}).get("stages")
    if stages:
        gates = "→".join(str(s.get("gate")) for s in stages)
        return f"關卡式佇列：{gates}"
    return ""

'''
core = core.replace(HELPER + anchor, HELPER + SUM_HELPER + anchor)
print("ok: summary helper")

compile(core, str(CORE), "exec")
print("SYNTAX OK")
CORE.write_text(core, encoding="utf-8")
print("core written", len(core))
