"""The gate panel must tell the truth about each gate.

2026-12-21 (owner):
  "關卡:G0 已批准 已有佇列? 不是已完成" - an approved gate must not be
  labelled "已有佇列" just because its request file is still on disk.
  "G1 沒有button可以按了?" - a gate whose request exists but never
  finished must still offer a button.
  "啟動佇列: pmmsg-... 是什麼?" - a PM chat message is not a runnable
  queue and must not sit in the list of things to start.
"""
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
GUI = HERE.parent / "web_gui_ms7a37.py"
CORE = HERE.parent / "queue_core.py"

GUI_SRC = GUI.read_text(encoding="utf-8")
CORE_SRC = CORE.read_text(encoding="utf-8")


def test_an_approved_gate_is_not_labelled_has_a_queue():
    """The request file stays on disk after a gate closes - that is
    normal and must not become the gate's state."""
    js = GUI_SRC[GUI_SRC.index("const btn=r.startable?"):]
    js = js[:js.index("\n  return `<details")]
    # approved comes before the queue label
    assert js.index("r.approved?") < js.index("r.queue?"), "已批准的優先序還在「已有佇列」之後"
    # and an approved gate gets no second label: the status column
    # already says 已批准, so "G0 已批准 已批准" would look like a bug
    assert '(r.approved?"":' in js, "已批准的關卡還會再標一次「已批准」"


def test_a_finished_gate_is_labelled_finished():
    js = GUI_SRC[GUI_SRC.index("const btn=r.startable?"):]
    js = js[:js.index("\n  return `<details")]
    assert "已完成（產出已到位）" in js


def test_a_gate_that_never_finished_still_has_a_button():
    """The old rule hid the button when a request file existed. That is
    exactly the gate the owner still has to run."""
    body = GUI_SRC[GUI_SRC.index("def gates_snapshot("):] \
        if "def gates_snapshot(" in GUI_SRC else ""
    if not body:
        # the rules live in a function; find it by its content
        idx = GUI_SRC.index('r["startable"] = bool(')
        body = GUI_SRC[max(0, idx - 2000):idx + 500]
    assert "not r[\"finished\"]" in body, "沒有排除已完成，但可能仍排除了未完成"
    assert "not r[\"running\"]" in body
    assert "not r[\"approved\"]" in body
    # the old wrong rule must be gone
    assert "not rq_file.exists()" not in body, "仍在用「request 檔存在就沒有按鈕」"


def test_the_finished_check_looks_at_the_real_outputs():
    assert "def _gate_queue_finished(" in GUI_SRC
    body = GUI_SRC[GUI_SRC.index("def _gate_queue_finished("):]
    body = body[:body.index("\ndef ")]
    assert "real_progress" in body, "沒有看真實產出"
    assert '"stopped"' in body, "已中止的關卡不算完成"


def test_pressing_start_on_an_unfinished_gate_actually_runs_it():
    """start_gate() used to answer "已經有 request" and do nothing."""
    body = CORE_SRC[CORE_SRC.index("def start_gate("):]
    body = body[:body.index("\ndef ")]
    assert body.count("run_queue(") >= 2, "已存在 request 時沒有真的啟動"


def test_a_pm_chat_message_is_not_a_runnable_queue():
    """2026-12-21 (owner): "pmmsg-... 是什麼?" - it was the leftover of
    the first chat design. It must not appear in the queue list."""
    body = CORE_SRC[CORE_SRC.index("def describe_requests("):]
    body = body[:body.index("\ndef ")]
    assert 'startswith("pmmsg-")' in body, "PM 訊息仍然出現在佇列清單"


def test_the_pm_message_path_writes_the_audit_copy_out_of_the_queue_list():
    """The fallback still writes a pmmsg file (the audit trail), but it
    is filtered out of the list the owner sees."""
    assert "def _write_pm_queue_message(" in CORE_SRC
    body = CORE_SRC[CORE_SRC.index("def _write_pm_queue_message("):]
    body = body[:body.index("\ndef ")]
    assert 'pmmsg-' in body, "fallback 沒寫稽核檔"


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-v"]))
