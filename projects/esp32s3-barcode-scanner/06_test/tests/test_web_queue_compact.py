"""The queue list must be short - the owner opens a queue to see more.

2026-12-21 (owner): "web 佇列狀態 太長了,只要顯示:
  ms7a37-ds-migrate-2 完成 ASUS-D500MA 更新於 12/19 23:28
  要做的事：...
  實際產出：2 / 2
有按 ms7a37-ds-migrate-2 區塊才顯示所有內容"
"""
import re
from pathlib import Path

import pytest

GUI = Path(__file__).resolve().parents[1] / "web_gui_ms7a37.py"
SRC = GUI.read_text(encoding="utf-8")


def _js() -> str:
    at = SRC.index('JS = r"""')
    return SRC[at:]


def test_each_queue_is_a_collapsible_card():
    """One card per queue, opened by the owner."""
    js = _js()
    assert "details class=\"qcard\"" in js, "佇列不是用 details 卡片"
    assert "data-q=" in js, "卡片沒有記住是哪一個佇列"
    assert "<summary" in js, "沒有 summary"


def test_the_summary_line_has_what_the_owner_asked_for():
    """name + status + host + time, then the two short lines."""
    js = _js()
    # the queue name is resolved just above the head
    assert "const qn=x.queue||x.name||\"\"" in js, "沒有取出佇列名稱"
    head = js[js.index("const head="):js.index("const detail=")]
    for want in ("x.status", "x.host", "tm(x.updated)", "esc(qn)"):
        assert want in head, f"摘要列少了 {want}"
    assert "要做的事" in head
    assert "實際產出" in head


def test_the_detail_is_not_shown_until_the_card_is_opened():
    """The long part goes inside the details, not next to the summary."""
    js = _js()
    detail = js[js.index("const detail="):js.index('return `<details class="qcard"')]
    for want in ("x.stage?", "x.batons.map", "last_fail"):
        assert want in detail, f"詳細內容少了 {want}"
    # and the detail is inside the details element
    card = js[js.index('return `<details class="qcard"'):]
    card = card[:card.index("}).join(\"\"")]
    assert "${detail}" in card, "詳細內容沒放進 details 裡"


def test_an_opened_card_stays_open_across_the_refresh():
    """The page redraws every 10 seconds. An open card must not snap
    shut while the owner is reading it."""
    js = _js()
    assert "QDOPEN" in js, "沒有記住展開狀態"
    assert "QDOPEN.has(qn)" in js, "沒有依展開狀態重建"
    assert 'd.addEventListener("toggle"' in js, "沒有監聽展開/收合"


def test_the_batons_and_the_approvals_are_inside_the_card():
    """The baton list is part of the detail, so it stays hidden until
    the owner opens the queue."""
    js = _js()
    at = js.index("x.batons.map")
    card_at = js.index('return `<details class="qcard"')
    assert at < card_at, "棒次清單跑出 details 外面了"


def test_the_queue_section_still_shows_nothing_when_empty():
    js = _js()
    assert "沒有進行中的佇列" in js


def test_the_page_has_no_inline_handlers():
    html = SRC
    offenders = re.findall(r"\son[a-z]+\s*=\s*[\"']", html)
    assert not offenders, f"有 inline handler：{offenders}"


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-v"]))
