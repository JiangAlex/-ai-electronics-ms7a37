"""Make the Web GUI's own queue_status() judge the real state, like queue_core does.

The 佇列 section renders `snapshot()["queues"]`, which comes from
web_gui_ms7a37.queue_status() - NOT from queue_core.queue_inputs(). The two
implementations disagreed, so the fixes made in queue_core never showed up
on the page.

Two things are wrong here:
  * A queue whose deliverables are all really on disk still showed the stale
    state ("等老闆處理"), because the state file was never updated after the
    agent wrote the files and then died waiting for an approval.
  * The card never said WHAT the queue was for, and never showed how much of
    the expected output actually exists.

queue_status() now:
  * asks queue_core.real_progress() (which uses relay_queue's own
    output_is_real()) about the declared `produces`
  * reports "done" when every output is really there
  * reports "failed" when the process is dead and the work is not finished
  * carries the one-line purpose (summary) and the output tally
"""
from pathlib import Path

WEB = Path("/home/alex_chiang/ai-electronics-ms7a37/projects/esp32s3-barcode-scanner/06_test/web_gui_ms7a37.py")
web = WEB.read_text(encoding="utf-8")

OLD = '''        on = q.get("owner_needed") or {}
        out.append({"name": redact(q.get("name", "")), "status": status, "updated": q.get("updated"),'''

NEW = '''        on = q.get("owner_needed") or {}
        # What did this queue really achieve? The state file lies when the
        # agent wrote the deliverables and then died waiting for approval.
        prog = qc.real_progress(_req_of(q))
        note = ""
        if prog["total"]:
            if prog["done"]:
                status = "done"
            elif status in ("running", "waiting_approval", "waiting_owner",
                            "waiting_answer") and not alive:
                status = "failed"
                note = (f"程序已停止，產出缺 {prog['total'] - prog['have']} 個："
                        + "、".join(prog["missing"][:3]))
        out.append({"name": redact(q.get("name", "")), "status": status, "updated": q.get("updated"),
                    "summary": qc._request_summary(_req_of(q)),
                    "have": prog["have"], "total": prog["total"],
                    "missing": prog["missing"], "note": note,'''

assert web.count(OLD) == 1, f"queue_status anchor count={web.count(OLD)}"
web = web.replace(OLD, NEW)
print("ok: queue_status real progress")

# helper that loads the request file a state file points at
HELPER = '''

def _req_of(state: dict) -> dict:
    """The request json a state file belongs to."""
    try:
        rf = state.get("queue_file") or ""
        if rf and Path(rf).exists():
            return json.loads(Path(rf).read_text(encoding="utf-8"))
    except Exception:
        pass
    return {}


'''
anchor = "def queue_status() -> list[dict]:"
assert web.count(anchor) == 1
web = web.replace(anchor, HELPER.lstrip("\n") + anchor)
print("ok: _req_of helper")

compile(web, str(WEB), "exec")
print("SYNTAX OK")
WEB.write_text(web, encoding="utf-8")
print("web written", len(web))
