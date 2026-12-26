"""Tests for the queue retry wrapper.

The wrapper decides whether a failed queue is worth retrying. That
decision must be narrow: only an API-layer transient fault is retried.
A missing output, a placeholder output, a missing prerequisite or a
waiting-for-owner state are real results and must be reported as-is.

The classifier is a pure function, so it is tested directly. The
attempt loop is tested with a fake runner that records how many times
it was called and what the state file said.
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import pytest

RETRY = Path(__file__).resolve().parent.parent / "queue_runner_with_retry.py"

spec = importlib.util.spec_from_file_location("queue_runner_with_retry", RETRY)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


# --------------------------------------------------------------- classifier

@pytest.mark.parametrize("note", [
    "run.failed 'dict' object has no attribute 'model_dump'",
    "run.failed something model_dump happened",
    "run.failed 'dict' object has no attribute 'anything'",
    "run.failed expected ident at line 1 column 1",
    "run.failed connection reset by peer",
    "run.failed connection closed",
    "run.failed RemoteProtocolError",
    "run.failed read timeout",
    "run.failed incomplete chunked read",
    "run.failed EmptyStreamError",
    "run.failed empty stream",
])
def test_api_layer_faults_are_transient(note):
    assert mod.is_transient(note) is True


@pytest.mark.parametrize("note", [
    "沒有產出：/x/product_spec.md",
    "產出是佔位內容：a.md（內容是 fake output）",
    "前置檔案不存在：/x/b.md",
    "佇列腳本錯誤：RuntimeError: boom",
    "等你批准：relay_queue.py approve",
    "等你處理：需要批准的指令「rm -rf」",
    "",
])
def test_real_results_are_not_transient(note):
    assert mod.is_transient(note) is False


def test_a_real_result_wins_over_a_transient_looking_note():
    """A note that mentions both must not be retried.

    The gate note can carry several clauses; if any clause says the
    work did not produce output, that is the real result.
    """
    note = "run.failed 'dict' object has no attribute 'model_dump'；沒有產出：/x/a.md"
    assert mod.is_transient(note) is False


# 2026-12-26 (PM): the G4 review-2 baton died on HTTP 429 and the
# runner classified it as a real result because it also said
# "沒有產出" - so the queue stopped with no retry. A rate limit is a
# transport fault: the baton never started working, so the missing
# output is a consequence, not the real result.
@pytest.mark.parametrize("note", [
    "run.failed HTTP 429: Token Plan rate limit reached (2062)；沒有產出：/x/a.md",
    "run.failed 429 Too Many Requests",
    "run.failed rate limit exceeded",
])
def test_a_rate_limit_is_transient_even_with_the_missing_output_clause(note):
    assert mod.is_transient(note) is True


def test_a_real_result_is_still_not_transient():
    """The fix must not turn every failure into a retry."""
    assert mod.is_transient("沒有產出：/x/a.md") is False
    assert mod.is_transient("產出是佔位內容：a.md（fake output）") is False
    assert mod.is_transient("前置檔案不存在：/x/b.md") is False
    assert mod.is_transient("") is False


# --------------------------------------------------------------- state reading

def test_failed_notes_collects_only_failed_batons(tmp_path, monkeypatch):
    state = {
        "batons": [
            {"id": "G0-assign-1", "status": "done", "note": ""},
            {"id": "G0-work-1", "status": "failed", "note": "run.failed model_dump"},
            {"id": "G0-approve-1", "status": "queued", "note": "nothing"},
        ]
    }
    assert mod.failed_notes(state) == ["run.failed model_dump"]


def test_failed_notes_on_empty_state():
    assert mod.failed_notes({}) == []
    assert mod.failed_notes({"batons": None}) == []


# --------------------------------------------------------------- attempt loop

def _write_queue(tmp_path: Path, name: str) -> Path:
    qpath = tmp_path / f"{name}.json"
    qpath.write_text(json.dumps({"name": name}), encoding="utf-8")
    return qpath


def test_transient_failure_is_retried_and_then_succeeds(tmp_path, monkeypatch):
    """The wrapper runs the runner again after a transient fault."""
    name = "q-retry"
    qpath = _write_queue(tmp_path, name)
    state_dir = tmp_path / "state"
    monkeypatch.setattr(mod, "STATE_DIR", state_dir)
    monkeypatch.setattr(mod, "BACKOFF_SEC", [0, 0, 0])

    calls = []

    def fake_call(argv, **kwargs):
        calls.append(argv)
        n = len(calls)
        spath = state_dir / f"{name}.state.json"
        spath.parent.mkdir(parents=True, exist_ok=True)
        if n == 1:
            # first attempt: the provider died
            spath.write_text(json.dumps({
                "name": name,
                "batons": [{"id": "b1", "status": "failed",
                            "note": "run.failed 'dict' object has no attribute 'model_dump'"}],
            }), encoding="utf-8")
            return 1
        # second attempt: it worked
        spath.write_text(json.dumps({
            "name": name,
            "batons": [{"id": "b1", "status": "done", "note": ""}],
        }), encoding="utf-8")
        return 0

    monkeypatch.setattr(mod.subprocess, "call", fake_call)

    assert mod.main([str(qpath)]) == 0
    assert len(calls) == 2, "the wrapper should have retried once"
    # the runner must be invoked the same way each time
    assert calls[0] == calls[1]
    assert calls[0][1].endswith("relay_queue.py")


def test_real_failure_is_not_retried(tmp_path, monkeypatch):
    """A missing output is a real result - the wrapper must not retry."""
    name = "q-real"
    qpath = _write_queue(tmp_path, name)
    state_dir = tmp_path / "state"
    monkeypatch.setattr(mod, "STATE_DIR", state_dir)

    calls = []

    def fake_call(argv, **kwargs):
        calls.append(argv)
        spath = state_dir / f"{name}.state.json"
        spath.parent.mkdir(parents=True, exist_ok=True)
        spath.write_text(json.dumps({
            "name": name,
            "batons": [{"id": "b1", "status": "failed", "note": "沒有產出：/x/a.md"}],
        }), encoding="utf-8")
        return 1

    monkeypatch.setattr(mod.subprocess, "call", fake_call)

    assert mod.main([str(qpath)]) == 1
    assert len(calls) == 1, "a real failure must not be retried"


def test_transient_failure_gives_up_after_max_attempts(tmp_path, monkeypatch):
    """The retry budget is finite."""
    name = "q-budget"
    qpath = _write_queue(tmp_path, name)
    state_dir = tmp_path / "state"
    monkeypatch.setattr(mod, "STATE_DIR", state_dir)
    monkeypatch.setattr(mod, "BACKOFF_SEC", [0, 0, 0])

    calls = []

    def fake_call(argv, **kwargs):
        calls.append(argv)
        spath = state_dir / f"{name}.state.json"
        spath.parent.mkdir(parents=True, exist_ok=True)
        spath.write_text(json.dumps({
            "name": name,
            "batons": [{"id": "b1", "status": "failed",
                        "note": "run.failed 'dict' object has no attribute 'model_dump'"}],
        }), encoding="utf-8")
        return 1

    monkeypatch.setattr(mod.subprocess, "call", fake_call)

    assert mod.main([str(qpath), "--max-attempts", "3"]) == 1
    assert len(calls) == 3, "the wrapper must stop after the attempt budget"


def test_unreadable_queue_file_is_rejected(tmp_path):
    bad = tmp_path / "bad.json"
    bad.write_text("not json", encoding="utf-8")
    assert mod.main([str(bad)]) == 2
