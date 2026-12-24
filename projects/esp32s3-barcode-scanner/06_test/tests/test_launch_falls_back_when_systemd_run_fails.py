"""The queue launch must not die when systemd-run cannot reach the user bus.

2026-12-23: the 8766 watchdog restarts the GUI without
XDG_RUNTIME_DIR / DBUS_SESSION_BUS_ADDRESS, so "systemd-run --user" failed
with "Failed to connect to user scope bus". Every owner press of the
gate button then did nothing at all - the runner was never started and
the page showed the previous failure. launch() must fall back to a
detached Popen instead of refusing to start.
"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import queue_core as qc  # noqa: E402


def _fake_run(rc, err="boom"):
    class R:
        returncode = rc
        stdout = ""
        stderr = err
    return R


def test_launch_falls_back_to_popen_when_systemd_run_fails(monkeypatch, tmp_path):
    monkeypatch.setattr(qc, "STATE_DIR", tmp_path)
    monkeypatch.setattr(qc.shutil, "which", lambda *a, **k: "/usr/bin/systemd-run")
    monkeypatch.setattr(qc.subprocess, "run",
                        lambda *a, **k: _fake_run(1, "Failed to connect to user scope bus"))

    popped = {}

    def fake_popen(argv, **kwargs):
        popped["argv"] = argv
        popped["kwargs"] = kwargs
        return object()

    monkeypatch.setattr(qc.subprocess, "Popen", fake_popen)

    out = qc.launch(qc, str(tmp_path / "q.json"), "q1")

    assert "已啟動" in out
    assert "systemd-run" in out
    # the runner really was started
    assert popped["argv"], "runner was not started"
    assert "q.json" in popped["argv"][-1]
    # and it is detached from the GUI process
    assert popped["kwargs"].get("start_new_session") is True


def test_launch_uses_systemd_run_when_it_works(monkeypatch, tmp_path):
    monkeypatch.setattr(qc, "STATE_DIR", tmp_path)
    monkeypatch.setattr(qc.shutil, "which", lambda *a, **k: "/usr/bin/systemd-run")
    monkeypatch.setattr(qc.subprocess, "run", lambda *a, **k: _fake_run(0))
    monkeypatch.setattr(qc.subprocess, "Popen",
                        lambda *a, **k: pytest.fail("must not fall back to Popen"))

    out = qc.launch(qc, str(tmp_path / "q.json"), "q2")
    assert "unit：" in out
