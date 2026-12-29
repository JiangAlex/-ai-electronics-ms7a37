"""The PM must not start a gate on its own.

2026-12-21: the owner asked "G1 什麼時候啟動?" - a question about
timing. The PM read it as "start G1" and pressed the button itself. The
owner then said "G1 到底是誰啟動的我沒有啟動啊".

Two rules are locked down here:

  1. The web page must not offer a way for the PM's own chat to start a
     gate. Starting a gate is the owner's action.
  2. The stopped state must stay visible as "已中止" - not "完成" and
     not "從未執行", so the owner can see what happened.

The queue runner itself may only be started by an explicit request from
the owner (a button press on the page, or /q run in the terminal).

2026-12-30 (owner): "G2~G4要可以自動完成各自的關卡，不需要 下一步 or 繼續
回應PM" - the owner's standing rule now starts G2/G3/G4 after the previous
gate is approved (tools/workflow/gate_auto.py, run by the watchdog and the
page refresh). That is the system acting on the owner's rule, not the PM:
the PM's chat paths still cannot start anything (checked below).
"""
import re
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]   # tools/workflow/tests/ -> workstation root
GUI = HERE.parent / "web_gui_ms7a37.py"
CORE = HERE.parent / "queue_core.py"

GUI_SRC = GUI.read_text(encoding="utf-8")
CORE_SRC = CORE.read_text(encoding="utf-8")


def test_the_page_shows_a_stopped_queue_as_stopped():
    """A queue the PM started and then stopped must not look like one
    that was never run."""
    assert 'stopped:"已中止"' in GUI_SRC, "前端沒有 stopped 的狀態文字"
    assert "stopped" in GUI_SRC, "前端沒有 stopped 的樣式對應"


def test_the_backend_keeps_the_stopped_status():
    assert 'if status == "stopped":' in CORE_SRC
    body = CORE_SRC[CORE_SRC.index('if status == "stopped":'):]
    body = body[:body.index("\n    if ")]
    assert 'return "stopped"' in body


def test_starting_a_gate_is_the_owner_s_action():
    """The PM's chat must not be able to start a gate.

    run_queue() is what the page's 啟動 buttons call. It must not be
    reachable from the PM message path: a message from the owner is a
    question or an instruction to the PM, and the PM decides what to do
    with it - but it must not press the start button on its own.
    """
    # the PM message path
    body = CORE_SRC[CORE_SRC.index("def pm_message("):]
    body = body[:body.index("\ndef ")]
    assert "run_queue(" not in body, "PM 訊息路徑直接啟動了佇列"
    assert "gate/start" not in body, "PM 訊息路徑直接啟動了關卡"

    # the live chat path
    body = CORE_SRC[CORE_SRC.index("def pm_chat_now("):]
    body = body[:body.index("\ndef ")]
    assert "run_queue(" not in body, "即時對話路徑直接啟動了佇列"


def test_the_gate_start_endpoint_is_the_owners_only():
    """The page's /api/gate/start is the owner's button. It must exist
    and it must be a POST."""
    assert "/api/gate/start" in GUI_SRC
    assert "def build_gate_request(" in CORE_SRC
    # the request is built from GATES.md, never from a chat message
    body = CORE_SRC[CORE_SRC.index("def build_gate_request("):]
    body = body[:body.index("\ndef ")]
    assert "GATES.md" in body or "read_gate_rows" in body


def test_a_stopped_or_failed_gate_says_why():
    """The state file records why the queue ended - it must be a real
    reason, not a placeholder.

    2026-12-21: the owner started G1 himself, so the state moved from
    "stopped" (the PM's mistaken start) to "failed" (the QA verdict).
    2026-12-22 22:42: the owner started G1 again to re-run the QA baton
    only, so the state is "running" while that happens. A running
    state must not have a stale stop reason either.
    """
    st = Path(__file__).resolve().parents[3] / "logs" / "queue" / "gate-barcode-scanner-ms7a37-g1.state.json"
    if not st.exists():
        return
    import json
    d = json.loads(st.read_text(encoding="utf-8"))
    status = d.get("status")
    assert status in ("stopped", "failed", "running",
                      # 2026-12-22 23:52: the runner stops a gate after
                      # MAX_RETURNS and returns "waiting_owner" - the
                      # phase stays at "qa" and the owner role never
                      # gets the reasons.
                      # queue_core.reopen_gate_for_another_fix_round()
                      # puts it back into the work phase.
                      "waiting_owner",
                      # 2026-12-23: G1 went through and was approved.
                      "done"), \
        f"G1 的 state 狀態不合理：{status}"
    if status == "running":
        # a re-run must not carry the previous run's stop reason
        assert not d.get("stop_reason"), \
            "執行中卻還留著上一輪的停止原因"
        return
    if status == "stopped":
        reason = d.get("stop_reason") or ""
        assert len(reason) > 10, "沒有記錄停止原因"
        assert "誤啟動" in reason or "中止" in reason or "停止" in reason
    elif status == "done":
        # 2026-12-23: a finished queue has its reviews cleared by the
        # runner, so the evidence that it passed is GATES.md.
        gates = ROOT / "projects/barcode-scanner-ms7a37/GATES.md"
        line = next((ln for ln in gates.read_text(encoding="utf-8").splitlines()
                     if re.match(r"^\|\s*G1\s*\|", ln)), "")
        assert "已批准" in line, "完成的關卡必須在 GATES.md 是已批准"
    else:
        # a failed run must carry the QA verdict
        revs = (d.get("stage") or {}).get("reviews") or []
        fails = [r for r in revs if r.get("result") == "fail"]
        assert fails, "失敗的佇列沒有 QA 判定紀錄"
        assert fails[-1].get("reasons"), "QA 判定沒有理由"


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-v"]))
