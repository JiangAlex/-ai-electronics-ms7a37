"""A queue resumed from the page must not die with the page (2026-12-30).

The 8766 page runs as a systemd user unit with KillMode=control-group.
resume_after_answers() used to start the runner with a plain Popen, so it
lived in the page's cgroup: restarting the page at 09:48:31 killed the
barcode-csanner-02 G0 runner while the PM was still writing its review.
The resume now goes through launch() (its own systemd-run unit), and the
instruction re-run goes through _spawn_detached(). Sandbox only.
"""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]   # tools/workflow/tests/ -> workstation root
sys.path.insert(0, str(ROOT / "tools" / "workflow"))
import queue_core as qc  # noqa: E402

SRC = (ROOT / "tools" / "workflow" / "queue_core.py").read_text(encoding="utf-8")


def test_resume_uses_launch_not_popen(tmp_path, monkeypatch):
    monkeypatch.setattr(qc, "STATE_DIR", tmp_path)
    req = tmp_path / "r.json"
    req.write_text("{}", encoding="utf-8")
    (tmp_path / "q1.state.json").write_text(json.dumps({"status": "waiting_answer", "queue_file": str(req)}),
                                             encoding="utf-8")
    seen = []
    monkeypatch.setattr(qc, "load_relay", lambda: ("RQ", ""))
    monkeypatch.setattr(qc, "launch", lambda rq, qf, name: seen.append((rq, qf, name)) or "▶ 佇列 q1 已啟動")
    monkeypatch.setattr(qc.subprocess, "Popen", lambda *a, **k: pytest.fail("不能再用 Popen 直接啟動"))
    code, msg = qc.resume_after_answers("q1")
    assert code == 200 and seen == [("RQ", str(req), "q1")]


def test_no_runner_is_started_with_a_bare_popen():
    """Only the two fallbacks (launch() and _spawn_detached()) may Popen."""
    for fn in ("def resume_after_answers(", "def send_baton_instruction(", "def pm_message("):
        if fn not in SRC:
            continue
        body = SRC[SRC.index(fn):]
        body = body[:body.index("\ndef ")]
        assert "subprocess.Popen(" not in body, fn
    assert "_spawn_detached(cmd, log, queue)" in SRC
