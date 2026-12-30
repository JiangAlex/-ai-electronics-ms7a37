"""The web page must be able to do the whole G0-G6 job.

2026-12-21 (owner): "可在 WEB GUI 做完全部 G0~G6" and "為何不跟你一樣
有一輸入窗？" - the page could ask the owner questions but had no way
to approve G6 and no way to talk to the PM.

These tests check the page's own source: the HTML, the CSS and the
JavaScript that ships in the page. They do not need a running server.
"""
import re
from pathlib import Path

import pytest

GUI = Path(__file__).resolve().parents[1] / "web_gui_ms7a37.py"
SRC = GUI.read_text(encoding="utf-8")


def _page() -> str:
    """The HTML the page serves."""
    return SRC


def test_the_page_has_a_place_to_talk_to_the_pm():
    """The owner asked for a chat box like the one he has with the PM."""
    html = _page()
    assert 'id="pmsec"' in html, "頁面沒有跟 PM 說話的區塊"
    assert 'id="pmtext"' in html, "頁面沒有輸入框"
    assert "data-pm-send" in html, "沒有送出按鈕"
    # the box is always there - it is a chat box, not a form that
    # appears only when there are questions
    assert '<section id="pmsec" hidden' not in html, "說話區不該預設隱藏"


def test_the_pm_box_posts_to_the_pm_endpoint():
    html = _page()
    assert '"/api/pm/message"' in html, "沒有呼叫 /api/pm/message"
    assert "pmSend" in html, "沒有送出函式"
    # the draft survives the 10 second refresh
    assert "PMDRAFT" in html, "輸入內容不會被自動刷新清掉"


def test_the_g6_box_exists():
    html = _page()
    assert 'id="g6sec"' in html, "頁面沒有 G6 專屬區塊"
    assert 'id="g6"' in html, "沒有 G6 內容容器"
    assert "g6Box" in html, "沒有 G6 繪製函式"


def test_the_g6_box_can_approve_with_a_code():
    html = _page()
    assert '"/api/g6/approve"' in html, "沒有批准端點"
    assert '"/api/g6/revoke"' in html, "沒有撤銷端點"
    # 2026-12-28 (owner, option a): the page only TAKES the code; it is made
    # in the owner's CLI or by the PM on Telegram, never on the page.
    assert '"/api/g6/code"' not in html, "網頁不該再產生確認碼"
    # 2026-12-28 (owner): "「交辦工作」模式開放這兩條指令，目標是可以使用 WEB 完成所有功能"
    # 2026-12-29 (owner): no mode buttons any more - the page says to ask the PM
    # directly ("給我…確認碼"), not in /plan.
    assert "給我" in html and "確認碼" in html and "不要用 /plan" in html, "網頁要告訴老闆去哪裡拿確認碼"
    assert '"/api/g6/status"' in html, "沒有狀態端點"
    # the code goes into the page, so the owner has to type it
    assert 'id="g6-code"' in html, "沒有確認碼輸入框"


def test_the_g6_box_shows_the_review_pack():
    html = _page()
    assert "review_pack" in html, "沒有顯示審核包"
    assert "gate_review_G6" in html or "審核包" in html, "沒有審核包說明"


def test_the_g6_box_hides_itself_when_there_is_nothing_to_do():
    """An empty box on the page is noise."""
    html = _page()
    assert "sec.hidden=true" in html, "沒有隱藏邏輯"
    assert "g6sec" in html, "沒有 g6sec"


def test_the_web_channel_may_only_approve_g6():
    """The page may not offer a way to approve G0-G5.

    The rule is enforced in queue_core.py: the helper builds the gate
    argument itself, so the page cannot choose another gate.
    """
    core = (GUI.parent / "queue_core.py").read_text(encoding="utf-8")
    for fn in ("g6_web_approve", "g6_web_revoke"):
        at = core.index(f"def {fn}(")
        block = core[at:at + 2000]
        # the helper hard-codes G6
        assert '"G6"' in block, f"{fn} 沒有把 G6 寫死"
        # and it never takes a gate argument
        assert "gate: str" not in block.split("\n\n")[0], f"{fn} 不該接受 gate 參數"
    # the page never calls the PM approval path
    assert "pm-approve" not in SRC, "頁面不該能走 PM 批准管道"
    # and it never asks for a gate on the G6 endpoints
    assert 'g6_web_approve(str(body.get("project"' in SRC
    assert 'g6_web_revoke(str(body.get("project"' in SRC


def test_the_page_has_no_inline_handlers():
    """2026-12-21: the CSP has no 'unsafe-inline', so inline handlers
    would fail silently. Everything goes through data-* attributes."""
    html = _page()
    offenders = re.findall(r"\son[a-z]+\s*=\s*[\"']", html)
    assert not offenders, f"有 inline handler：{offenders}"


def test_the_g6_endpoints_live_in_do_post_only():
    """The page was read-only by design. These four endpoints change
    something, so they must sit in do_POST - a GET on them must not
    work."""
    post_at = SRC.index("def do_POST(self):")
    get_at = SRC.index("def do_GET(self):")
    get_end = SRC.index("def do_POST(self):")
    get_block = SRC[get_at:get_end]
    post_block = SRC[post_at:SRC.index("do_PUT = do_DELETE", post_at)]
    assert "/api/g6/code" not in SRC, "確認碼端點應已移除（老闆 2026-12-28）"
    for path in ("/api/g6/approve", "/api/g6/revoke", "/api/pm/message"):
        assert path in post_block, f"{path} 不在 do_POST 裡"
        assert path not in get_block, f"{path} 不該在 do_GET 裡"
    # the read-only endpoint may be a GET
    assert "/api/g6/status" in get_block or "/api/g6/status" in post_block


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-v"]))
