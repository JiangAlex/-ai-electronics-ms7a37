"""Tests for the queue status badge colours.

The owner asked (2026-12-21): "web: 執行中都用紅色表示" - everything that
says 執行中 must be red.

Before the change .st-running was green (--ok). It was also used for
two states that are NOT "running":

  * QK.done mapped to "running"  -> a finished queue showed a running
    badge
  * QAL.pass mapped to "running" -> a passed QA showed a running badge

So the fix had to move .st-running to red AND give 完成 / QA 通過 their
own class, otherwise finishing a queue would light up red too.
"""
from __future__ import annotations

import re
from pathlib import Path

import pytest

GUI = Path(__file__).resolve().parent.parent / "web_gui_ms7a37.py"
SRC = GUI.read_text(encoding="utf-8")


def _css_rule(name: str) -> str:
    """The declaration block for one .st-* class.

    The stylesheet writes grouped selectors such as
    ".st-done,.st-pass{...}", so the class may sit in front of the
    brace rather than right before it.
    """
    m = re.search(rf"\.{re.escape(name)}\b[^{{]*\{{([^}}]*)\}}", SRC)
    assert m, f"no .{name} rule in the stylesheet"
    return m.group(1)


def test_running_badge_is_red():
    """執行中 must be red, not green."""
    rule = _css_rule("st-running")
    assert "--bad" in rule, (
        f".st-running must use the red colour, got: {rule!r}")
    assert "--ok" not in rule, (
        f".st-running must not use the green colour, got: {rule!r}")


def test_done_and_pass_have_their_own_green_class():
    """完成 / QA 通過 must not inherit the running badge."""
    rule = _css_rule("st-done")
    assert "--ok" in rule, ".st-done should stay green"
    assert _css_rule("st-pass") == rule


def test_done_status_maps_to_the_done_class_not_running():
    """QK.done must not map to 'running' any more."""
    m = re.search(r"const QK=\{([^}]*)\}", SRC)
    assert m, "QK is missing"
    body = m.group(1)
    dm = re.search(r"done:\s*\"([^\"]+)\"", body)
    assert dm, "QK has no done entry"
    assert dm.group(1) == "done", (
        f"QK.done is {dm.group(1)!r}; a finished queue must not look running")
    rm = re.search(r"running:\s*\"([^\"]+)\"", body)
    assert rm and rm.group(1) == "running"


def test_qa_pass_maps_to_the_pass_class_not_running():
    """QAL.pass must not map to 'running' any more."""
    m = re.search(r"const QAL=\{([^}]*)\}", SRC)
    assert m, "QAL is missing"
    pm = re.search(r"pass:\[\"([^\"]+)\"", m.group(1))
    assert pm, "QAL has no pass entry"
    assert pm.group(1) == "pass", (
        f"QAL.pass is {pm.group(1)!r}; a passed QA must not look running")


def test_every_class_used_by_the_maps_has_a_rule():
    """A badge without a CSS rule would render unstyled.

    Only the classes the status maps can produce are checked - the
    string "st-" also appears in unrelated words.
    """
    used = set()
    for table in ("QK", "QAL"):
        m = re.search(rf"const {table}=\{{([^}}]*)\}}", SRC)
        assert m, f"{table} is missing"
        used |= set(re.findall(r'"([a-z_]+)"', m.group(1)))
    for name in sorted(used):
        assert re.search(rf"\.st-{re.escape(name)}\b[^{{]*\{{", SRC), (
            f".st-{name} is used but has no CSS rule")
