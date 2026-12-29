"""Only the last run's failures are shown.

2026-12-22: G1 had failed four times and the page listed all four
("沒有產出" from work-3, work-4, work-5, qa-2). But work-6 had
written both deliverables, so three of those four were already fixed
history and the only open problem was the QA baton writing no report.

The owner reads this list to decide what to do next. A list of
already-fixed problems is noise.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]   # tools/workflow/tests/ -> workstation root
sys.path.insert(0, str(ROOT / "tools" / "workflow"))
import queue_core as qc  # noqa: E402


def _st(batons, reviews, status="failed"):
    return {"status": status, "batons": batons, "stage": {"reviews": reviews}}


def test_only_the_trailing_failed_batons_are_shown():
    st = _st(
        batons=[
            {"id": "G1-work-3", "status": "failed", "note": "沒有產出：A"},
            {"id": "G1-work-4", "status": "failed", "note": "沒有產出：B"},
            {"id": "G1-work-5", "status": "failed", "note": "沒有產出：C"},
            {"id": "G1-work-6", "status": "done", "note": ""},
            {"id": "G1-qa-2", "status": "failed", "note": "沒有產出：報告"},
        ],
        reviews=[])
    out = qc.failure_reason_from_state(st)
    assert len(out) == 1, out
    assert "G1-qa-2" in out[0]
    assert "沒有產出：A" not in " ".join(out)


def test_a_run_that_never_succeeded_shows_all_its_failures():
    st = _st(
        batons=[
            {"id": "G1-work-3", "status": "failed", "note": "沒有產出：A"},
            {"id": "G1-work-4", "status": "failed", "note": "沒有產出：B"},
        ],
        reviews=[])
    out = qc.failure_reason_from_state(st)
    assert len(out) == 2, out


def test_a_clean_run_shows_nothing():
    st = _st(
        batons=[
            {"id": "G1-work-6", "status": "done", "note": ""},
            {"id": "G1-qa-3", "status": "done", "note": ""},
        ],
        reviews=[{"n": 3, "by": "QA", "result": "pass", "reasons": []}])
    assert qc.failure_reason_from_state(st) == []


def test_the_newest_review_verdict_decides():
    """An earlier fail that was fixed later is history."""
    st = _st(
        batons=[{"id": "G1-work-6", "status": "done", "note": ""}],
        reviews=[
            {"n": 1, "by": "QA", "result": "fail", "reasons": ["舊問題"]},
            {"n": 2, "by": "QA", "result": "pass", "reasons": []},
        ])
    assert qc.failure_reason_from_state(st) == []
