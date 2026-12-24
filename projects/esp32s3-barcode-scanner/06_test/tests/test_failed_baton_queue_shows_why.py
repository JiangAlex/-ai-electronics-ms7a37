"""A failed queue must say WHY, including a baton queue.

2026-12-23 (owner): the queue ms7a37-lib-split-1 stopped with a red
light and no reason. The state file had the reason - the note of the
failed baton - but the rule that picks "the failures of the last run"
only looked at the failed batons AFTER the last successful one. In a
baton queue the work baton comes first and the QA batons after it, so
when the QA sends the work back and the return budget runs out the
WORK baton is the one marked failed, at the front of the list. The
rule then found nothing and the owner saw no reason at all.

The note of the LAST failed baton is the reason.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import queue_core as qc  # noqa: E402


def test_a_baton_queue_that_failed_shows_the_reason():
    st = {
        "status": "failed",
        "batons": [
            {"id": "lib-split", "profile": "rd", "status": "failed",
             "note": "QA 報告兩次都不符合證據規定"},
            {"id": "lib-split-qa-1", "profile": "qa", "status": "done", "note": ""},
            {"id": "lib-split-qa-2", "profile": "qa", "status": "done", "note": ""},
        ],
    }
    out = qc.failure_reason_from_state(st)
    assert out, "失敗的佇列必須說出原因"
    assert "QA 報告兩次都不符合證據規定" in out[0]
    assert "lib-split" in out[0]


def test_a_queue_that_ended_well_has_no_failure_reason():
    st = {
        "status": "done",
        "batons": [
            {"id": "a", "profile": "rd", "status": "done", "note": ""},
            {"id": "a-qa-1", "profile": "qa", "status": "done", "note": ""},
        ],
    }
    assert qc.failure_reason_from_state(st) == []


def test_only_the_last_failed_baton_is_listed():
    st = {
        "status": "failed",
        "batons": [
            {"id": "old-work", "profile": "rd", "status": "failed",
             "note": "很早以前的失敗"},
            {"id": "old-qa", "profile": "qa", "status": "done", "note": ""},
            {"id": "new-work", "profile": "rd", "status": "failed",
             "note": "這一輪的失敗原因"},
        ],
    }
    out = qc.failure_reason_from_state(st)
    assert len(out) == 1
    assert "這一輪的失敗原因" in out[0]
    assert "很早以前的失敗" not in out[0]
