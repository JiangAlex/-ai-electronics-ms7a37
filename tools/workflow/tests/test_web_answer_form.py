"""The answer form: a dropdown, and it comes and goes with the questions.

2026-12-21, the owner went through several rounds on this:

    為何不跟你一樣有一輸入窗,你把問題跟方案列印出來,我再輸入至輸入窗
    恢復原來的方法,修改的部份是沒有需要回答，回答完題目從頁面消失連
    「回答問題」區塊也消失
    恢復原來的方法->下拉選單

The final behaviour:
  * every question is answered with a dropdown (the original method);
    the plans are the options of the dropdown
  * a question with no plans gets a text box
  * the "回答問題" section is not on the page at all when there is
    nothing to answer - it disappears with the last question
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]   # tools/workflow/tests/ -> workstation root
WEB = ROOT / "tools/workflow/web_gui_ms7a37.py"
SRC = WEB.read_text(encoding="utf-8")


def _answer_box_js() -> str:
    m = re.search(r"function answerBox\(.*?(?=\nasync function submitAnswers)", SRC, re.S)
    assert m, "answerBox() is not in the file"
    return m.group(0)


def test_the_answer_is_a_dropdown():
    """The original method: a <select> with the plans as options."""
    js = _answer_box_js()
    assert "<select" in js, "the answer form is not a dropdown"
    assert "<option value=" in js, "the dropdown has no options"


def test_the_dropdown_carries_the_question_key():
    js = _answer_box_js()
    assert "data-answer=" in js, "the dropdown does not carry the question key"


def test_the_dropdown_has_the_not_answering_option():
    """Leaving it alone means the question stays 待確認."""
    js = _answer_box_js()
    assert "（不回答，維持待確認）" in js


def test_the_plans_are_the_dropdown_options():
    """The plans are printed - as the options of the dropdown."""
    js = _answer_box_js()
    assert "a.options.map(o=>" in js, "the plans are not the options"


def test_a_question_without_plans_gets_a_text_box():
    """A free-form question still needs somewhere to type."""
    js = _answer_box_js()
    assert "<textarea" in js, "a question without plans has no input"


def test_the_pm_suggestion_is_shown():
    js = _answer_box_js()
    assert "PM 建議" in js


def test_the_draft_is_kept_across_the_refresh():
    """The page refreshes every 10s - a picked answer must survive it."""
    assert 'ANSWERDRAFT[f.dataset.answer]=f.value' in SRC


def test_the_submit_sends_the_picked_option():
    m = re.search(r"async function submitAnswers\(.*?(?=\nfunction progress)", SRC, re.S)
    assert m, "submitAnswers() is not in the file"
    body = m.group(0)
    assert "payload.answers[dk.split(\"||\").pop()]=f.value" in body


def test_the_section_is_hidden_when_nothing_is_waiting():
    """No question waiting -> the section is not on the page at all."""
    assert '<section id="answersec" hidden>' in SRC
    assert "sec.hidden=true" in SRC, "the section is not hidden"
    assert "sec.hidden=false" in SRC, "the section never comes back"


def test_the_section_is_at_the_top_of_the_page():
    """When it is shown, it is the first thing on the page."""
    i_box = SRC.index('<section id="answersec" hidden>')
    i_agent = SRC.index('<section><h2>Agent</h2>')
    assert i_box < i_agent


def test_the_plain_input_window_was_removed():
    """The plan buttons were part of the input window version."""
    assert "data-fill=" not in SRC, "the plan buttons are back"
    assert "aq-plan" not in SRC, "the plan list is back"
    assert "aq-o" not in SRC, "the plan buttons are back"
