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

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
HERE = ROOT / "projects" / "esp32s3-barcode-scanner" / "06_test"
GUI = (HERE / "web_gui_ms7a37.py").read_text(encoding="utf-8")
CORE = (HERE / "queue_core.py").read_text(encoding="utf-8")
sys.path.insert(0, str(HERE))
import queue_core as qc  # noqa: E402


def test_the_page_offers_both_modes():
    assert 'data-pm-mode="chat"' in GUI
    assert 'data-pm-mode="dispatch"' in GUI
    assert "mode:PMMODE" in GUI, "送出時沒有帶模式"


def test_the_backend_takes_the_mode():
    assert 'mode: str = "chat"' in CORE
    assert 'body.get("mode", "chat")' in GUI


def test_the_dispatch_mode_may_use_tools():
    """The dispatch turn is allowed to work."""
    body = CORE[CORE.index('if mode == "dispatch":'):]
    body = body[:body.index('else:\n            prompt =')]
    assert "你可以並且應該使用工具" in body


def test_the_chat_mode_still_may_not_use_tools():
    body = CORE[CORE.index('else:\n            prompt ='):]
    body = body[:body.index('raw = call(')]
    assert "不要呼叫任何工具" in body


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
    assert "timeout=900 if mode == \"dispatch\" else 300" in CORE


def test_no_inline_handler():
    for m in re.finditer(r'["\']\s*(on(?:click|change|input|submit))\s*=', GUI):
        raise AssertionError(f"inline handler at {m.start()}")
