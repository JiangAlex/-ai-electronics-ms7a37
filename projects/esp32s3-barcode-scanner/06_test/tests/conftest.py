"""Keep the tests away from the real audit logs (2026-12-28, Redmine #164).

queue_core computes AUDIT_FILE and RESUME_LOG once, when it is imported
(STATE_DIR / "approvals_audit.jsonl", STATE_DIR / "resume_audit.jsonl").
Several tests point STATE_DIR at a temporary directory, but the two log
paths were already fixed, so every run appended fake rows to the real
logs/queue/approvals_audit.jsonl and resume_audit.jsonl (about 1800 rows
from 12-22 to 12-28, moved out on 2026-12-28).

This fixture runs before every test: any loaded module whose AUDIT_FILE or
RESUME_LOG points into the real logs/queue/ gets a file in the test's own
temporary directory instead. Tests that read these files back still work,
because they read the same module attribute.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

REAL_STATE = (Path(__file__).resolve().parents[4] / "logs" / "queue").resolve()
LOG_ATTRS = ("AUDIT_FILE", "RESUME_LOG")


def _points_at_real(value) -> bool:
    try:
        return REAL_STATE in Path(value).resolve().parents
    except (TypeError, OSError):
        return False


@pytest.fixture(autouse=True)
def _private_audit_logs(tmp_path, monkeypatch):
    target = tmp_path / "_audit"
    target.mkdir(exist_ok=True)
    for mod in list(sys.modules.values()):
        for attr in LOG_ATTRS:
            value = getattr(mod, attr, None) if mod is not None else None
            if value is not None and _points_at_real(value):
                monkeypatch.setattr(mod, attr, target / Path(value).name)
    yield
