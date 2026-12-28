"""The engine's two log files follow STATE_DIR (2026-12-28, #164).

Before the fix, AUDIT_FILE and RESUME_LOG were fixed at import, so a test
that moved STATE_DIR still wrote the REAL logs/queue/*.jsonl - about 1800
fake rows. A fresh module copy is used on purpose: that is the case the
tests' conftest cannot catch.
"""
import importlib.util
import json
from pathlib import Path

CORE = Path(__file__).resolve().parents[1] / "queue_core.py"


def _fresh(name):
    spec = importlib.util.spec_from_file_location(name, CORE)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_moving_state_dir_moves_both_logs(tmp_path, monkeypatch):
    qc = _fresh("qc_logs_follow")
    real_audit, real_resume = qc.AUDIT_FILE, qc.RESUME_LOG
    before = [p.stat().st_size if p.exists() else -1 for p in (real_audit, real_resume)]
    monkeypatch.setattr(qc, "STATE_DIR", tmp_path / "state")
    qc._audit({"at": 1, "source": "log-follow-test"})
    qc._resume_audit({"at": 1, "queue": "log-follow-test"})
    assert json.loads((tmp_path / "state/approvals_audit.jsonl").read_text("utf-8"))["source"] == "log-follow-test"
    assert json.loads((tmp_path / "state/resume_audit.jsonl").read_text("utf-8"))["queue"] == "log-follow-test"
    after = [p.stat().st_size if p.exists() else -1 for p in (real_audit, real_resume)]
    assert before == after, "the real logs were written"


def test_an_explicit_log_path_still_wins(tmp_path, monkeypatch):
    qc = _fresh("qc_logs_explicit")
    monkeypatch.setattr(qc, "STATE_DIR", tmp_path / "state")
    monkeypatch.setattr(qc, "AUDIT_FILE", tmp_path / "mine.jsonl")
    qc._audit({"at": 1, "source": "explicit"})
    assert (tmp_path / "mine.jsonl").exists()
    assert not (tmp_path / "state/approvals_audit.jsonl").exists()


def test_production_path_is_unchanged():
    qc = _fresh("qc_logs_prod")
    assert qc._log_path(qc.AUDIT_FILE, qc._AUDIT_DEFAULT, "approvals_audit.jsonl") == qc.ROOT / "logs/queue/approvals_audit.jsonl"
    assert qc._log_path(qc.RESUME_LOG, qc._RESUME_DEFAULT, "resume_audit.jsonl") == qc.ROOT / "logs/queue/resume_audit.jsonl"
