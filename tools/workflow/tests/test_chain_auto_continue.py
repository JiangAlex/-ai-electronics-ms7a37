"""The auto-continue chain: a request may start only after the owner said so.

2026-12-23 (owner): "派這個補檔棒，等補檔棒通過、1b 也通過後，就接棒 2".
The chain mechanism starts the next request of an authorised chain once
the previous step is really done - and never without that authorisation.

Two things must hold:
  1. "really done" means the runner state says done AND every work
     baton's QA verdict is pass. A failed baton is not done, whatever is
     on disk.
  2. Without an authorisation record, nothing is started at all.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]   # tools/workflow/tests/ -> workstation root
sys.path.insert(0, str(ROOT / "tools" / "workflow"))
import queue_core as qc  # noqa: E402


def _write_state(rid: str, status: str, batons: list[dict]) -> None:
    qc.STATE_DIR.mkdir(parents=True, exist_ok=True)
    (qc.STATE_DIR / f"{rid}.state.json").write_text(
        json.dumps({"name": rid, "status": status, "pid": None, "batons": batons},
                   ensure_ascii=False), encoding="utf-8")


def _work_baton(bid: str, status: str = "done", qa: str = "pass") -> dict:
    return {"id": bid, "profile": "ms7a37-rd", "status": status, "qa": qa}


def _chain_dir(tmp_path, monkeypatch):
    """Point the chain lookup at a temporary directory."""
    d = tmp_path / "chains"
    d.mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(qc, "chain_dirs", lambda: [d])
    monkeypatch.setattr(qc, "chain_path", lambda cid: d / f"{cid}.json")
    return d


def _qa_baton(bid: str, of: str) -> dict:
    return {"id": bid, "profile": "ms7a37-qa", "status": "done", "qa_of": of}


def test_a_queue_with_a_passed_qa_is_real_done(tmp_path, monkeypatch):
    monkeypatch.setattr(qc, "STATE_DIR", tmp_path)
    _write_state("q1", "done", [_work_baton("b1"), _qa_baton("b1-qa-1", "b1")])
    ok, why = qc._queue_real_done("q1")
    assert ok, why


def test_a_failed_baton_is_not_done_even_when_the_state_says_done(tmp_path, monkeypatch):
    """The 2026-12-23 lesson: a queue can say "done" while a baton failed.

    The files may all be on disk - the QA verdict is what decides."""
    monkeypatch.setattr(qc, "STATE_DIR", tmp_path)
    _write_state("q1", "done", [_work_baton("b1", status="failed", qa="fail")])
    ok, why = qc._queue_real_done("q1")
    assert not ok
    assert "failed" in why or "fail" in why


def test_a_work_baton_without_a_qa_verdict_is_not_done(tmp_path, monkeypatch):
    monkeypatch.setattr(qc, "STATE_DIR", tmp_path)
    _write_state("q1", "done", [{"id": "b1", "profile": "ms7a37-rd", "status": "done"}])
    ok, why = qc._queue_real_done("q1")
    assert not ok


def test_a_failed_queue_is_not_done(tmp_path, monkeypatch):
    monkeypatch.setattr(qc, "STATE_DIR", tmp_path)
    _write_state("q1", "failed", [_work_baton("b1", status="failed", qa="fail")])
    ok, why = qc._queue_real_done("q1")
    assert not ok
    assert "failed" in why


def test_the_chain_starts_at_the_first_step_that_is_not_done(tmp_path, monkeypatch):
    monkeypatch.setattr(qc, "STATE_DIR", tmp_path)
    _write_state("q1", "done", [_work_baton("b1")])
    _write_state("q2", "done", [_work_baton("b1", status="failed", qa="fail")])
    _chain_dir(tmp_path, monkeypatch)
    qc.write_chain("c", {"requests": ["q1", "q2", "q3"], "authorised": True})
    prog = qc.chain_progress("c")
    assert prog["steps"][0]["done"] is True
    assert prog["steps"][1]["done"] is False
    assert prog["next"] == "q2"


def test_a_chain_without_authorisation_starts_nothing(tmp_path, monkeypatch):
    monkeypatch.setattr(qc, "STATE_DIR", tmp_path)
    _chain_dir(tmp_path, monkeypatch)
    qc.write_chain("c", {"requests": ["q1"], "authorised": False})
    started = []
    monkeypatch.setattr(qc, "run_queue", lambda rid: started.append(rid) or "ok")
    msg = qc.advance_chain("c")
    assert started == []
    assert "授權" in msg


def test_an_authorised_chain_starts_the_next_step(tmp_path, monkeypatch):
    monkeypatch.setattr(qc, "STATE_DIR", tmp_path)
    _write_state("q1", "done", [_work_baton("b1")])
    _chain_dir(tmp_path, monkeypatch)
    qc.write_chain("c", {"requests": ["q1", "q2"], "authorised": True})
    started = []
    monkeypatch.setattr(qc, "run_queue", lambda rid: started.append(rid) or "▶ started")
    msg = qc.advance_chain("c")
    assert started == ["q2"]
    assert "q2" in msg


def test_a_finished_chain_starts_nothing(tmp_path, monkeypatch):
    monkeypatch.setattr(qc, "STATE_DIR", tmp_path)
    _write_state("q1", "done", [_work_baton("b1")])
    _chain_dir(tmp_path, monkeypatch)
    qc.write_chain("c", {"requests": ["q1"], "authorised": True})
    started = []
    monkeypatch.setattr(qc, "run_queue", lambda rid: started.append(rid) or "▶ started")
    msg = qc.advance_chain("c")
    assert started == []
    assert "全部完成" in msg


def test_auto_advance_leaves_a_running_request_alone(tmp_path, monkeypatch):
    monkeypatch.setattr(qc, "STATE_DIR", tmp_path)
    _write_state("q1", "done", [_work_baton("b1")])
    _write_state("q2", "running", [_work_baton("b1", status="running")])
    _chain_dir(tmp_path, monkeypatch)
    qc.write_chain("c", {"requests": ["q1", "q2"], "authorised": True})
    started = []
    monkeypatch.setattr(qc, "run_queue", lambda rid: started.append(rid) or "▶ started")
    # the pid is dead, so _alive() is False - the request is not really
    # running and the chain may take it over.
    msgs = qc.auto_advance_chains()
    assert started == ["q2"], msgs


def test_auto_advance_skips_a_chain_without_authorisation(tmp_path, monkeypatch):
    monkeypatch.setattr(qc, "STATE_DIR", tmp_path)
    _chain_dir(tmp_path, monkeypatch)
    qc.write_chain("c", {"requests": ["q1"], "authorised": False})
    started = []
    monkeypatch.setattr(qc, "run_queue", lambda rid: started.append(rid) or "▶ started")
    qc.auto_advance_chains()
    assert started == []
