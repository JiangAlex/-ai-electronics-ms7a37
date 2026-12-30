"""The chat box has to be able to hand over work, not only ask.

2026-12-22 (owner): "為什麼這裡問 PM 不行，要用別的方式" - the chat
box could only be used to ask. The answer was in the code: the chat
turn's prompt said 「只用文字回答，不要呼叫任何工具」, so anything that
had to be done had to be done somewhere else.

Two modes now:

  chat      - talk only, as before
  dispatch  - the owner hands over a job; the PM may use tools and may
              prepare a dispatch file

What stays the same: starting a gate or a queue is the owner's button.
The dispatch mode must not give the PM that power.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]   # tools/workflow/tests/ -> workstation root
HERE = ROOT / "tools" / "workflow"
GUI = (HERE / "web_gui_ms7a37.py").read_text(encoding="utf-8")
CORE = (HERE / "queue_core.py").read_text(encoding="utf-8")
sys.path.insert(0, str(HERE))
import queue_core as qc  # noqa: E402


def test_the_page_has_no_mode_buttons_but_shows_the_mode():
    """2026-12-29 (owner): the mode is switched by /plan /go /cancel, and the
    server keeps it - the page only shows it."""
    assert "data-pm-mode" not in GUI
    assert 'id="pmmodebar"' in GUI and "/api/pm/mode" in GUI
    assert "mode:PMMODE" not in GUI, "網頁不再送模式"


def test_the_backend_decides_the_mode():
    assert "def parse_pm_command(" in CORE and "def pm_mode_get(" in CORE
    assert 'body.get("mode"' not in GUI[GUI.index('u.path == "/api/pm/message"'):][:3000]


def test_the_dispatch_mode_may_use_tools():
    """The dispatch turn is allowed to work."""
    body = CORE[CORE.index('if mode == "dispatch":'):]
    body = body[:body.index('else:\n            prompt =')]
    assert "你可以並且應該使用工具" in body


def test_the_plan_mode_may_only_look():
    """2026-12-29 (owner): the plan turn reads (so the answer is grounded) but
    does not write, dispatch or change any state."""
    body = CORE[CORE.index('else:\n            prompt ='):]
    body = body[:body.index('raw = call(')]
    assert "唯讀" in body and "不要呼叫任何會寫檔" in body
    assert "/go" in body and "/cancel" in body


def test_neither_mode_may_start_a_gate_or_a_queue():
    """2026-12-21: the owner pressed G1 himself. The PM must not."""
    for marker in ('if mode == "dispatch":', 'else:\n            prompt ='):
        body = CORE[CORE.index(marker):]
        body = body[:body.index('raw = call(')]
        assert "run_queue(" not in body
        assert "gate/start" not in body
        # the dispatch prompt must say the button belongs to the owner
        if marker.startswith("if mode"):
            assert "不要自己啟動" in body


def test_the_dispatch_mode_gets_a_longer_timeout():
    """A PM that works needs more than 5 minutes."""
    assert "timeout=900 if mode == \"dispatch\" else 600" in CORE


def test_no_inline_handler():
    for m in re.finditer(r'["\']\s*(on(?:click|change|input|submit))\s*=', GUI):
        raise AssertionError(f"inline handler at {m.start()}")


def test_dispatch_mode_may_make_the_two_one_time_codes_only():
    """2026-12-28 (owner): the dispatch turn may run exactly two code commands,
    so the whole G6 / delete flow can be done from the web page."""
    src = (Path(__file__).resolve().parents[3] / "tools/workflow/queue_core.py").read_text(encoding="utf-8")
    body = src[src.index('if mode == "dispatch":'):src.index('raw = call("POST", f"/api/sessions/{PM_SESSION_ID}/chat"')]
    disp, chat = body.split("        else:\n", 1)
    assert "gate_approve.py web-code <專案> G6" in disp
    assert "project_delete.py code <專案>" in disp
    assert "不准自己編" in disp, "the PM must not invent a code"
    # 2026-12-29 (owner): "PM 是可判斷確認碼是G6 or 刪除專案用確認碼 不需要再詢問一次"
    assert "不要反問老闆" in disp and "先問清楚" not in disp
    assert "刪除" in disp and "G6／下單" in disp and "_code_kind_hint(project)" in disp
    assert "這是 G6 批准用" in disp and "這是刪除專案用" in disp
    assert "pm-approve" in disp and "仍然不准執行" in disp, "other gate_approve sub-commands stay forbidden"
    assert "計畫模式不能產生" in chat and "/cancel" in chat, "the plan turn sends the owner back to 交辦模式"
