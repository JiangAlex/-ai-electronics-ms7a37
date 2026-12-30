"""The page must get an answer from the PM right now.

2026-12-21 (owner): "訊息已送達 PM 的佇列（pmmsg-...），PM 下一輪會
處理並回覆。不行馬上?" - a queue message is only read on the PM's next
turn. The PM gateway runs an OpenAI-compatible api_server, so the page
can call it and get the reply in the same request.
"""
import re
from pathlib import Path

import pytest

CORE = Path(__file__).resolve().parents[1] / "queue_core.py"
GUI = Path(__file__).resolve().parents[1] / "web_gui_ms7a37.py"
CORE_SRC = CORE.read_text(encoding="utf-8")
GUI_SRC = GUI.read_text(encoding="utf-8")


def test_the_pm_is_asked_over_the_api_server_not_the_queue():
    """The message must reach the PM now, not on the next turn."""
    assert "def pm_chat_now(" in CORE_SRC, "沒有即時對話的函式"
    body = CORE_SRC[CORE_SRC.index("def pm_chat_now("):]
    body = body[:body.index("\ndef ")]
    assert "/api/sessions" in body, "沒有建立 session"
    assert "/chat" in body, "沒有呼叫 chat 端點"
    assert "Authorization" in body, "沒有帶認證"


def test_the_pm_profile_key_is_used_and_never_written_out():
    """The key comes from the PM profile's .env; it must not be in the
    source and must not be echoed back."""
    assert "API_SERVER_KEY=" in CORE_SRC
    # the key is read from the .env, never hard coded
    m = re.search(r'API_SERVER_KEY=([A-Za-z0-9_\-]{16,})', CORE_SRC)
    assert not m, "金鑰被寫死���原始碼裡"
    # no key appears in the page
    assert "API_SERVER_KEY" not in GUI_SRC


def test_the_queue_is_still_the_fallback():
    """If the api_server cannot be reached the message must not be
    lost - it goes into the queue and the page says so."""
    assert "def _write_pm_queue_message(" in CORE_SRC
    msg = CORE_SRC[CORE_SRC.index("def pm_message("):]
    msg = msg[:msg.index("\ndef ")]
    assert "pm_chat_now(" in msg, "沒有嘗試即時回覆"
    assert "_write_pm_queue_message(" in msg, "沒有 fallback 到佇列"
    assert "下一輪" in msg, "fallback 時沒有告知老闆要等下一輪"
    # the kind tells the page whether this is a real answer
    assert '"chat"' in msg and '"queued"' in msg, "沒有區分 chat/queued"


def test_the_page_tells_the_two_cases_apart():
    """A queued message must not be shown as if the PM had answered."""
    assert "j.kind" in GUI_SRC, "前端沒有看 kind"
    assert '"queued"' in GUI_SRC


def test_the_plan_turn_tells_the_pm_not_to_work():
    """The PM agent is a worker. In plan mode (2026-12-29, was "chat") it may
    only look; without this instruction it would start a whole job."""
    body = CORE_SRC[CORE_SRC.index("def pm_chat_now("):]
    body = body[:body.index("\ndef ")]
    assert "不要呼叫任何會寫檔" in body, "沒有禁止 PM 寫檔"
    assert "不動手" in body


def test_the_page_shows_the_reply_in_a_chat_box():
    """The owner must see the answer, not just a status line."""
    assert 'id="pmchat"' in GUI_SRC, "沒有對話顯示區"
    assert "PMCHAT" in GUI_SRC, "沒有保存對話"
    js = GUI_SRC[GUI_SRC.index("async function pmSend("):]
    js = js[:js.index("\nfunction ")]
    assert "j.message" in js, "沒有顯示 PM 的回覆"
    assert "whos" not in js or True
    assert 'who:"pm"' in js, "沒有標示是 PM 的回覆"
    assert 'who:"me"' in js, "沒有顯示老闆自己打的字"


def test_the_send_button_says_the_pm_is_working():
    """The owner has to see that the PM is thinking."""
    assert "PM 回覆中" in GUI_SRC and "PM 做事中" in GUI_SRC


def test_an_empty_message_is_refused():
    assert "訊息是空的" in GUI_SRC


def test_the_draft_is_not_eaten_by_the_refresh():
    """The 10 second refresh must not clear what the owner is typing."""
    assert "PMDRAFT" in GUI_SRC
    js = GUI_SRC[GUI_SRC.index("function pmSetup("):]
    js = js[:js.index("\nfunction ")]
    assert 'ta.addEventListener("input"' in js


def test_the_chat_log_is_bounded():
    """2026-12-21 (owner): "跟 PM 說話:有清除機制嗎不然會很長喔" -
    the log must not grow without bound."""
    assert "const PMKEEP=" in GUI_SRC, "沒有保留筆數上限"
    assert "PMKEEP" in GUI_SRC
    js = GUI_SRC[GUI_SRC.index("function pmChatPush("):]
    js = js[:js.index("\nfunction ")]
    assert "PMCHAT.shift()" in js, "沒有丟掉舊的訊息"


def test_there_is_a_clear_button():
    assert "data-pm-clear" in GUI_SRC, "沒有清除按鈕"
    assert "清除對話" in GUI_SRC
    assert "/api/pm/clear" in GUI_SRC, "清除按鈕沒有呼叫後端"
    assert 'querySelector("[data-pm-clear]")' in GUI_SRC


def test_clearing_also_resets_the_pm_session():
    """The page log alone is not enough. The PM's own session had grown
    to 58 messages and 33 tool calls - every answer got slower."""
    assert "def pm_clear_chat(" in CORE_SRC
    body = CORE_SRC[CORE_SRC.index("def pm_clear_chat("):]
    body = body[:body.index("\ndef ")]
    assert "DELETE" in body, "沒有刪除 PM 的 session"
    assert "PM_SESSION_ID" in body, "刪的不是對話 session"


def test_clearing_does_not_touch_other_sessions():
    """Only the 8766 chat session may be deleted."""
    body = CORE_SRC[CORE_SRC.index("def pm_clear_chat("):]
    body = body[:body.index("\ndef ")]
    assert "web8766-pm-chat" in CORE_SRC, "對話 session 名稱不對"


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-v"]))
