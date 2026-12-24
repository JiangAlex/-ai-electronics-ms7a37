"""Tests for the queue's waiting-for-the-owner state on the web page.

Two defects found on 2026-12-21 after G0 reached
"waiting_answer":

1. The queue showed "完成" (done). The output files existed, so
   prog["done"] was true and overrode the waiting_answer state - even
   though the owner still had 13 questions to answer.

2. The "現在要你回答" panel showed "沒有" (none). It only looked at
   what the agents said in chat, never at the question file the queue
   writes to logs/queue/questions/.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

GUI = Path(__file__).resolve().parent.parent / "web_gui_ms7a37.py"
SRC = GUI.read_text(encoding="utf-8")


@pytest.fixture()
def web(tmp_path, monkeypatch):
    """The web module with its paths pointed at a scratch tree."""
    import importlib.util

    spec = importlib.util.spec_from_file_location("web_gui_ms7a37_t", GUI)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    (tmp_path / "logs" / "queue" / "questions").mkdir(parents=True)
    (tmp_path / "projects" / "proj").mkdir(parents=True)
    monkeypatch.setattr(mod, "ROOT", tmp_path)
    monkeypatch.setattr(mod, "PROJECTS", tmp_path / "projects")
    # queue_questions() reads the question directory from queue_core
    monkeypatch.setattr(mod.qc, "QUESTIONS_DIR", tmp_path / "logs" / "queue" / "questions")
    return mod


def _write_question_file(web, project: str, questions: list[dict], **extra):
    qf = web.ROOT / "logs" / "queue" / "questions" / f"{project}__G0.json"
    qf.write_text(json.dumps({"queue": "q", "gate": "G0", "project": project,
                               "questions": questions, **extra}, ensure_ascii=False),
                  encoding="utf-8")


def test_queue_questions_reads_the_question_file(web):
    _write_question_file(web, "proj", [
        {"id": "Qn1", "text": "整機形態？"},
        {"id": "Qn2", "text": "碼制？"},
    ])
    qs = web.queue_questions("proj")
    assert [q["id"] for q in qs] == ["Qn1", "Qn2"]
    assert qs[0]["text"] == "整機形態？"
    assert qs[0]["domain"] == "req"


def test_queue_questions_filters_by_project(web):
    _write_question_file(web, "proj", [{"id": "Qn1", "text": "x"}])
    _write_question_file(web, "other", [{"id": "Qn9", "text": "y"}])
    assert [q["id"] for q in web.queue_questions("proj")] == ["Qn1"]
    assert web.queue_questions("nobody") == []


def test_queue_questions_skips_dry_run(web):
    _write_question_file(web, "proj", [{"id": "Qn1", "text": "x"}], dry_run=True)
    assert web.queue_questions("proj") == []


def test_waiting_answer_is_not_overridden_by_done(web, monkeypatch):
    """A queue waiting for the owner must not read as 完成."""
    # The source must keep waiting_answer out of the branch that turns a
    # queue with all outputs present into "done".
    m = re.search(r"still_running = status == \"running\" and alive", SRC)
    assert m, "the status block was not found"
    block = SRC[m.start():m.start() + 1800]
    assert 'elif status == "waiting_answer":' in block, (
        "waiting_answer has no branch of its own")
    # the waiting_answer branch must come BEFORE the prog["done"] branch
    assert block.index('elif status == "waiting_answer":') < block.index('elif prog["total"]:'), (
        "waiting_answer must be checked before the output-count branch, "
        "otherwise prog['done'] overrides it")


def test_progress_includes_the_queue_questions(web, monkeypatch):
    """The "現在要你回答" panel must show the queue's questions."""
    _write_question_file(web, "proj", [{"id": "Qn7", "text": "續航目標？"}])

    def fake_reports(agents):
        return []

    def fake_handoffs():
        return []

    monkeypatch.setattr(web, "last_reports", fake_reports)
    monkeypatch.setattr(web, "recent_handoffs", fake_handoffs)
    monkeypatch.setattr(web, "zone_progress", lambda p: [])

    gates = [{"project": "proj", "rows": [{"status": "未批准", "gate": "G0",
                                           "name": "產品需求與規格"}]}]
    out = web.progress([], gates)
    assert out, "progress returned nothing"
    ids = [q["id"] for q in out[0]["asks"]["now"]]
    assert "Qn7" in ids, f"the queue question is missing from asks.now: {ids}"
