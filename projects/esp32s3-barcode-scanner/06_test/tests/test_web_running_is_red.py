"""Every "執行中" on the page must be red.

The owner asked on 2026-12-21: 關卡->執行中 , 佇列狀態->佇列狀態
是否都有改成紅色？

Answering that question honestly needs more than reading the CSS.
Two different panels show "執行中" and they do NOT share classes:

* the queue panel uses <span class="st st-running"> - the .st family
* the gate panel uses <span class="mstate ..."> plus a .mlamp LED and
  a plain "執行中…" line - the .matrix family

So a rule written for .st alone leaves the gate cell green/yellow.
These tests pin both panels down.

They are static checks on the source, because the running state is a
property of the browser: a unit test cannot hold a queue in "running"
without faking it. The faking would be the bug.
"""
from __future__ import annotations

import re
from pathlib import Path

WEB = Path("/home/alex_chiang/ai-electronics-ms7a37/projects/esp32s3-barcode-scanner/06_test/web_gui_ms7a37.py")
SRC = WEB.read_text(encoding="utf-8")


def _css_block(selector: str) -> str:
    """The declarations of one CSS rule.

    Only the <style> block is looked at. The rest of the file is Python
    and JavaScript, and a Python glob pattern like "*/sch/*/Z[0-9]_*.esch2"
    contains "*/" - which a naive comment stripper reads as the end of a
    CSS comment and swallows a large part of the stylesheet with it.

    A rule may list several selectors (".st-done,.st-pass{...}"), so the
    selector is matched as one of the comma-separated parts.
    """
    m = re.search(r'<style[^>]*>(.*?)</style>', SRC, re.S)
    if not m:
        # The stylesheet is served as /style.css from its own CSS = """..."""
        # template literal - it is not inside the PAGE template.
        m = re.search(r'^CSS\s*=\s*"""(.*?)"""', SRC, re.S | re.M)
    assert m, "the stylesheet is not in the file"
    css = m.group(1)
    lines = css.splitlines()
    for i, line in enumerate(lines):
        if "{" not in line:
            continue
        head = line.split("{", 1)[0]
        sels = [s.strip() for s in head.split(",")]
        if selector not in sels:
            continue
        body = [line.split("{", 1)[1]]
        j = i
        while "}" not in body[-1] and j + 1 < len(lines):
            j += 1
            body.append(lines[j])
        return " ".join(body)
    raise AssertionError(f"the rule {selector} is not in the stylesheet")


def test_queue_running_badge_is_red():
    """"佇列狀態 -> 執行中" is a .st badge and .st-running is red."""
    decls = _css_block(".st-running")
    assert "var(--bad)" in decls, decls
    assert "var(--bad-bg)" in decls, decls
    # the queue status maps running onto that class
    assert re.search(r'QK=\{[^}]*running:"running"', SRC), "QK does not map running to the running class"


def test_gate_running_lamp_is_red():
    """"關卡 -> 執行中" uses the matrix classes, so it needs its own rule."""
    decls = _css_block(".matrix .mstate.running")
    assert "var(--bad)" in decls, decls
    lamp = _css_block(".matrix .mlamp.running")
    assert "var(--led-bad)" in lamp, lamp


def test_gate_running_line_is_red():
    """The "執行中…" line under the gate name is outside .matrix."""
    decls = _css_block(".st-running-txt")
    assert "var(--bad)" in decls, decls


def test_gate_lamp_reports_running():
    """gateLamp() must return "running" for a gate whose queue runs."""
    m = re.search(r"function gateLamp\(r\)\{(.*?)\n\}", SRC, re.S)
    assert m, "gateLamp() is not in the file"
    body = m.group(1)
    assert re.search(r"if\(r\.running\)\s*return\s*\"running\";", body), body


def test_gate_running_line_uses_the_red_class():
    """The markup must actually use the class the CSS paints."""
    assert 'class="small st-running-txt"' in SRC, "the 執行中… line does not use .st-running-txt"
    assert 'class="st st-${QK[x.status]||"idle"}"' in SRC, "the queue badge changed shape"


def test_done_and_pass_stay_green():
    """Red for 執行中 must not bleed into 完成 / QA 通過."""
    for sel in (".st-done", ".st-pass"):
        decls = _css_block(sel)
        assert "var(--ok)" in decls, f"{sel} is not green any more: {decls}"
    assert re.search(r'QAL=\{[^}]*pass:\["pass"', SRC), "QA pass is not on its own class"
    assert re.search(r'QK=\{[^}]*done:"done"', SRC), "done is not on its own class"
