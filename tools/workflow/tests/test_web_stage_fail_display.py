"""Tests for the web page's stage-fail reporting.

Two defects the owner pointed out on 2026-12-21:

1. "QA 判定 fail" was not shown. The queue state carries the QA verdict
   in stage.reviews[] - result, reasons, report path - but the API
   dropped it and the page rendered only a count ("退回 1 次"). A fail
   that is not shown is indistinguishable from a silent failure.

2. The page said "完成" while the queue was still running its QA
   round. The request's declared outputs already existed on disk, and
   prog["done"] was allowed to override the live "running" status.

queue_status() reads ROOT/logs/queue/*.state.json, so the tests point
ROOT at a temp directory and write a real state file there.
"""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest

GUI = Path(__file__).resolve().parent.parent / "web_gui_ms7a37.py"

spec = importlib.util.spec_from_file_location("web_gui_ms7a37", GUI)
gui = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gui)

REASONS = [
    "規格書 §7.3 引用了已作廢的 D-028，應改採 D-150 的分壓＋ADC",
    "審核包 §3 的「每個數值都有來源」宣稱不成立",
]


@pytest.fixture()
def root(tmp_path, monkeypatch):
    """A temp ROOT with a queue state and a request on disk."""
    qdir = tmp_path / "logs" / "queue"
    (qdir / "requests").mkdir(parents=True)
    monkeypatch.setattr(gui, "ROOT", tmp_path)
    return tmp_path


def _write_state(root: Path, *, status: str, reviews: list, batons: list,
                 produces: list[str] | None = None, pid: int = 999999) -> None:
    qdir = root / "logs" / "queue"
    req = {
        "name": "gate-test-g0",
        "project": "proj",
        "stages": [{"gate": "G0", "owner_profile": "ms7a37-pm",
                    "produces": produces or []}],
    }
    (qdir / "requests" / "gate-test-g0.json").write_text(
        json.dumps(req), encoding="utf-8")
    state = {
        "name": "gate-test-g0",
        "mode": "stages",
        "project": "proj",
        "host": "testhost",
        "pid": pid,
        "status": status,
        "updated": 9999999999.0,
        "queue_file": str(qdir / "requests" / "gate-test-g0.json"),
        "batons": batons,
        "stage": {"gate": "G0", "phase": "qa", "attempt": len(reviews),
                  "reviews": reviews},
        "gates": ["G0"],
    }
    (qdir / "gate-test-g0.state.json").write_text(
        json.dumps(state), encoding="utf-8")


def test_api_carries_the_qa_fail_reasons(root):
    """The API payload must carry the QA verdict and its reasons."""
    _write_state(
        root, status="running",
        reviews=[{"n": 1, "by": "QA", "result": "fail",
                  "reasons": REASONS, "report": "/tmp/qa1.json"}],
        batons=[{"id": "G0-work-1", "profile": "ms7a37-pm", "status": "done"}],
    )
    rows = gui.queue_status()
    assert rows, "the queue builder returned no rows"
    row = rows[0]
    stage = row.get("stage")
    assert stage, "the row has no stage block"
    last_fail = stage.get("last_fail")
    assert last_fail, "the stage block has no last_fail - the QA verdict is invisible"
    assert last_fail["by"] == "QA"
    assert last_fail["reasons"] == REASONS, "the fail reasons did not survive"
    assert last_fail["report"] == "qa1.json"


def test_no_last_fail_when_nothing_failed(root):
    """A clean run must not show a fail block."""
    _write_state(
        root, status="running",
        reviews=[{"n": 1, "by": "QA", "result": "pass", "reasons": []}],
        batons=[{"id": "G0-work-1", "profile": "ms7a37-pm", "status": "done"}],
    )
    rows = gui.queue_status()
    assert rows[0]["stage"].get("last_fail") in (None, {})


def test_a_running_queue_is_not_reported_as_done(root):
    """The outputs existing on disk must not turn a live run into "done".

    This is the second defect: the page said "完成" while the QA round
    was still going.
    """
    # every declared produce exists with real content
    out = root / "projects" / "proj" / "out.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("x" * 200, encoding="utf-8")

    _write_state(
        root, status="running",
        reviews=[],
        batons=[{"id": "G0-work-1", "profile": "ms7a37-pm", "status": "running"}],
        produces=[str(out)],
        pid=__import__("os").getpid(),  # a live pid -> the queue is alive
    )
    rows = gui.queue_status()
    assert rows, "the queue builder returned no rows"
    row = rows[0]
    assert row["status"] == "running", (
        f"a live queue was reported as {row['status']!r}")
    # and the baton keeps its own status
    assert row["batons"][0]["status"] == "running", (
        "the baton status was overwritten by the file-existence check")


def test_page_source_renders_the_fail_reasons():
    """The page must render the fail block.

    Checked on the source because the page is one big template string.
    """
    src = GUI.read_text(encoding="utf-8")
    assert "last_fail" in src, "the API payload has no last_fail field"
    assert "判定 fail" in src, "the page never renders the fail verdict"
    assert "last_fail.reasons" in src, "the page never renders the fail reasons"
