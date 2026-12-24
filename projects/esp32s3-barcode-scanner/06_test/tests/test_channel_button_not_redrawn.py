"""The channel check button must not be re-drawn by the 10 s poll.

2026-12-22 22:45. The owner pressed the button and saw nothing. The
backend was fine (a direct POST /api/channels/check returned
"可收活 6 / 6" for all six profiles), and calling channelCheck() from
the console worked too. The cause: the button lived INSIDE #agents,
and #agents is replaced wholesale every 10 s by the poll. A click
that landed on the detached old element fired no handler, so the owner
had to press again - and by then the browser had a new element.

The fix: the button and its result span are static HTML outside
#agents; agents() only updates the result span's content.
"""

import pathlib
import re

WEB = pathlib.Path("/home/alex_chiang/ai-electronics-ms7a37/projects/"
                   "esp32s3-barcode-scanner/06_test/web_gui_ms7a37.py")

SRC = WEB.read_text(encoding="utf-8")


def _html_shell() -> str:
    """The static HTML part of the page (the Python string literal)."""
    return SRC


def test_the_channel_check_button_is_outside_the_agents_panel():
    """The button must not sit inside the container the poll replaces."""
    shell = _html_shell()
    # the static markup: id="agents" ... </div> ... data-channel-check
    m = re.search(r'id="agents"[^>]*>.*?data-channel-check', shell, re.S)
    assert m, "the channel check button must exist in the page"
    # between the agents container and the button there must be a
    # closing </div> - i.e. the button is a sibling, not a child
    between = shell[m.start():m.end()]
    assert "</div>" in between, (
        "the channel check button is still inside #agents, so the 10 s "
        "poll replaces it and a click on the detached element does "
        "nothing")


def test_agents_does_not_rewrite_the_button_markup():
    """agents() may only update the result span, not re-create the button."""
    m = re.search(r'function agents\(a\)\{(.*?)\nconst QL=', SRC, re.S)
    assert m, "agents() not found"
    body = m.group(1)
    assert 'data-channel-check="1"' not in body, (
        "agents() still writes the channel check button - the poll "
        "would replace the element the owner is clicking")
    assert 'id="chcheck"' not in body, (
        "agents() still writes the result span; it must only update it")
    assert 'document.getElementById("chcheck")' in body, (
        "agents() must still put the stored result back into the span")


def test_the_button_is_bound_exactly_once():
    """Two listeners on one button means the check runs twice."""
    binds = re.findall(r'addEventListener\("click",\(\)=>channelCheck', SRC)
    assert len(binds) == 1, (
        f"channelCheck is bound {len(binds)} times - one click runs the "
        f"check more than once")


def test_chkshow_updates_the_span_and_the_button_label():
    """chkShow() is the single place that writes the note and the label."""
    assert "function chkShow(html){" in SRC
    m = re.search(r'function chkShow\(html\)\{(.*?)\n\}\n', SRC, re.S)
    assert m
    body = m.group(1)
    assert 'getElementById("chcheck")' in body
    assert "textContent" in body
