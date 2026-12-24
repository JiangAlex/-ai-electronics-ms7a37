"""An answered question must disappear from the page.

2026-12-21, the owner:

    回答問題，回答完會消失嗎?  不是有問題就添加什麼，而是要 web 頁面要固定

Read as one sentence: the "回答問題" panel is a fixed part of the page
(it is not something that gets added when a question appears), and when
a question is answered it disappears from the panel.

The first implementation of this read it the other way round and kept
the answered questions on the page. The owner corrected it: the
original behaviour - the question leaves the page once it is answered -
is what they want.

The queue does the disappearing:
  * relay_queue.py save_answers() unlinks the question file
  * the answer file is renamed to <queue>__<gate>.used<n>.json
so the page only ever sees the questions that are still waiting.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
WEB = ROOT / "projects/esp32s3-barcode-scanner/06_test/web_gui_ms7a37.py"
CORE = ROOT / "projects/esp32s3-barcode-scanner/06_test/queue_core.py"
SRC = WEB.read_text(encoding="utf-8")


# --------------------------------------------------------------- back end

@pytest.fixture()
def qc(tmp_path, monkeypatch):
    import importlib.util
    spec = importlib.util.spec_from_file_location("qc_disappear", CORE)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    monkeypatch.setattr(mod, "STATE_DIR", tmp_path)
    monkeypatch.setattr(mod, "QUESTIONS_DIR", tmp_path / "questions")
    monkeypatch.setattr(mod, "ANSWERS_DIR", tmp_path / "answers")
    monkeypatch.setattr(mod, "REQUESTS_DIR", tmp_path / "requests")
    return mod


def _write_questions(qc, queue="q1", gate="G0"):
    qc.QUESTIONS_DIR.mkdir(parents=True, exist_ok=True)
    (qc.QUESTIONS_DIR / f"{queue}__{gate}.json").write_text(json.dumps({
        "queue": queue, "gate": gate, "project": "p",
        "questions": [{"id": "Qn1", "text": "封裝基準？", "type": "choice",
                       "options": ["(a) 0603", "(b) 0402"], "suggest": "(a)"}],
    }, ensure_ascii=False), encoding="utf-8")


def test_answering_removes_the_question_file(qc):
    """The question must be gone from the queue after the answer."""
    _write_questions(qc)
    code, _ = qc.answer_questions("q1", "G0", {"Qn1": "(a) 0603"})
    assert code == 200
    assert not (qc.QUESTIONS_DIR / "q1__G0.json").exists()


def test_the_answered_questions_are_not_returned(qc):
    """answered_questions() must not resurrect them on the page."""
    _write_questions(qc)
    qc.answer_questions("q1", "G0", {"Qn1": "(a) 0603"})
    (qc.ANSWERS_DIR / "q1__G0.json").rename(qc.ANSWERS_DIR / "q1__G0.used1.json")

    import importlib.util
    spec = importlib.util.spec_from_file_location("web_disappear", WEB)
    web = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(web)
    web.qc.ANSWERS_DIR = qc.ANSWERS_DIR
    web.qc.REQUESTS_DIR = qc.REQUESTS_DIR
    web.qc.QUESTIONS_DIR = qc.QUESTIONS_DIR

    assert web.answered_questions("p") == [], "the answered questions came back"


def test_only_the_waiting_questions_reach_the_front_end(qc):
    """asks.now must not carry an answered question."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("web_disappear2", WEB)
    web = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(web)
    web.qc.ANSWERS_DIR = qc.ANSWERS_DIR
    web.qc.REQUESTS_DIR = qc.REQUESTS_DIR
    web.qc.QUESTIONS_DIR = qc.QUESTIONS_DIR

    _write_questions(qc)
    before = web.queue_questions("p")
    assert len(before) == 1, "the waiting question is not shown"

    qc.answer_questions("q1", "G0", {"Qn1": "(a) 0603"})
    (qc.ANSWERS_DIR / "q1__G0.json").rename(qc.ANSWERS_DIR / "q1__G0.used1.json")
    after = web.queue_questions("p")
    assert after == [], "the answered question is still on the page"


# --------------------------------------------------------------- front end

def test_the_page_has_no_list_of_answered_questions():
    """The front end must not have an "answered" bucket any more."""
    assert "p.asks&&p.asks.answered" not in SRC, "the answered list is back"
    assert "g.done" not in SRC, "the answered list is back"
    assert "已回答的問題" not in SRC, "the answered list is back"


def test_progress_does_not_put_answered_questions_into_asks_now():
    """asks.now may only carry the questions that are still waiting.

    This is the path the page really uses: progress() -> asks.now ->
    answerBox(). If an answered question got into asks.now it would show
    up in the answer form again.
    """
    m = re.search(r"def progress\(.*?\n(?=\ndef )", SRC, re.S)
    assert m, "progress() is not in the file"
    body = m.group(0)
    # no answered bucket
    assert '"answered"' not in body, "progress() builds an answered bucket"
    assert "answered_questions(" not in body, "progress() adds the answered questions"
    # only the waiting questions are added to asks.now
    assert 'for q in queue_questions(g["project"]):' in body


def test_the_panel_only_shows_the_waiting_questions():
    assert "題等你回答" in SRC


def test_the_panel_is_at_the_top_of_the_page():
    """When it is shown, it is the first thing on the page."""
    assert '<section id="answersec" hidden><h2>回答問題</h2><div id="answerbox">' in SRC
    i_box = SRC.index('<section id="answersec" hidden>')
    i_agent = SRC.index('<section><h2>Agent</h2>')
    assert i_box < i_agent


def test_the_empty_state_hides_the_whole_section():
    """No question waiting -> the section is not on the page at all.

    2026-12-21: the owner asked for the original behaviour - the
    "回答問題" section disappears with the last question, instead of
    staying there with an empty state.
    """
    assert "目前沒有等待回答的問題" not in SRC, "the empty state is back"
    assert "sec.hidden=true" in SRC, "the section is not hidden"
    assert 'id="answersec" hidden' in SRC, "the section is not hidden by default"


def test_the_section_is_hidden_by_default():
    assert '<section id="answersec" hidden>' in SRC
