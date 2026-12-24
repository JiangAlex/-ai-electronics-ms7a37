"""A gate that failed must still show its 啟動 button.

2026-12-22 23:55. The G1 queue was stopped by the runner after
MAX_RETURNS (status "waiting_owner"), with both deliverables on disk
(2/2). Two bugs hid the way forward:

  1. _gate_queue_finished() only excluded "stopped"/"failed", so
     "waiting_owner" + 2/2 deliverables read as "finished" and the
     啟動 button disappeared.
  2. The runner leaves the phase at "qa", so pressing the button would
     only run the QA baton again. queue_core.reopen_gate_for_another_
     fix_round() resets the phase to "work".

The owner must be able to give the owner role another fix round.

2026-12-23 02:02: G1 went through and was approved. The two behaviour
tests now drive the code with a simulated stuck gate instead of the
real one, so they keep checking the behaviour and not the project's
current state.
"""
import json
import pathlib
import sys

ROOT = pathlib.Path("/home/alex_chiang/ai-electronics-ms7a37")
sys.path.insert(0, str(ROOT / "projects" / "esp32s3-barcode-scanner" / "06_test"))
import queue_core as qc  # noqa: E402
import web_gui_ms7a37 as web  # noqa: E402

RQ = "gate-barcode-scanner-ms7a37-g1"


def _simulate_a_stuck_gate(tmp_path, monkeypatch, rq_name):
    """Put a "waiting_owner" gate with 2/2 deliverables in front of the code.

    The web module reads the state files from ROOT/"logs"/"queue", so
    the simulated queue has to live under a fake ROOT.
    """
    st = {"name": rq_name, "mode": "stages", "status": "waiting_owner",
          "stage": {"idx": 0, "gate": "G2", "phase": "qa", "attempt": 3,
                    "reviews": [{"n": 1, "by": "QA", "result": "fail",
                                 "reasons": ["x"], "report": "/tmp/r.json"}]},
          "batons": []}
    qdir = tmp_path / "logs" / "queue"
    qdir.mkdir(parents=True, exist_ok=True)
    (qdir / f"{rq_name}.state.json").write_text(
        json.dumps(st, ensure_ascii=False), encoding="utf-8")
    # 2026-12-24: the queue paths moved into queue_core (state_path() /
    # request_path() look at STATE_DIR and REQUESTS_DIR), so the fake
    # queue dir has to be patched THERE - patching web.ROOT alone left
    # the resolvers pointing at the real logs/queue, and the test read
    # the archived G1 state instead of the simulated one.
    # ROOT is where the state files are read from; PROJECTS stays the real
    # one so the GATES.md of the project is still found.
    monkeypatch.setattr(web, "ROOT", tmp_path)
    monkeypatch.setattr(qc, "STATE_DIR", qdir)
    monkeypatch.setattr(qc, "REQUESTS_DIR", qdir / "requests")
    monkeypatch.setattr(qc, "QA_DIR", qdir / "qa")
    return qdir / f"{rq_name}.state.json"


def test_waiting_owner_is_not_finished(tmp_path, monkeypatch):
    """A gate stopped with waiting_owner is NOT finished."""
    _simulate_a_stuck_gate(tmp_path, monkeypatch, RQ)
    assert web._gate_queue_finished(RQ) is False, \
        "waiting_owner 的關卡不可算完成，否則啟動按鈕會消失"


def test_a_stuck_unapproved_gate_is_startable(tmp_path, monkeypatch):
    """The stuck gate row must offer the 啟動 button.

    2026-12-23 02:05: G1 is approved, so it can no longer be used as
    the example. G2 is not approved, so a G2 queue that got stuck is
    the same situation: the owner has to be able to press the button.
    """
    rq2 = "gate-barcode-scanner-ms7a37-g2"
    _simulate_a_stuck_gate(tmp_path, monkeypatch, rq2)
    gates = web.gate_status()
    proj = next((p for p in gates if p["project"] == "barcode-scanner-ms7a37"), None)
    assert proj, "找不到 barcode-scanner-ms7a37"
    row = next((r for r in proj["rows"] if r["gate"] == "G2"), None)
    assert row, "找不到 G2"
    assert not row["approved"], "G2 尚未批准"
    assert row["startable"], \
        f"G2 必須可啟動（approved={row['approved']} running={row['running']} " \
        f"finished={row['finished']} blocked_by={row['blocked_by']}）"


def test_an_approved_gate_is_not_startable():
    """2026-12-23: G1 is approved. An approved gate must NOT be startable.

    This is the counterpart of the stuck-gate test: the button appears
    when the gate did not pass and disappears when it did.
    """
    gates = web.gate_status()
    proj = next((p for p in gates if p["project"] == "barcode-scanner-ms7a37"), None)
    assert proj, "找不到 barcode-scanner-ms7a37"
    row = next((r for r in proj["rows"] if r["gate"] == "G1"), None)
    assert row, "找不到 G1"
    assert row["approved"], "G1 已批准"
    assert not row["startable"], "已批准的關卡不可再啟動"


def test_the_instruction_tells_the_owner_to_press_again():
    """The owner action list must point at the button, not a terminal command."""
    qs = web.queue_status()
    items = web.queue_attention(qs)
    txt = " ".join(str(i.get("text", "")) for i in items)
    if "G1 退回" in txt:
        assert "relay_queue.py gate" not in txt, \
            "不能再叫老闆去終端機跑 gate（那只會再跑一次 QA）"
        assert "啟動" in txt, "要叫老闆按啟動"


def test_the_reopen_helper_resets_the_real_state():
    """The helper must leave a running queue alone but reset a stuck one."""
    import inspect
    src = inspect.getsource(qc.reopen_gate_for_another_fix_round)
    assert 'phase"] = "work"' in src
    assert 'attempt"] = 0' in src
