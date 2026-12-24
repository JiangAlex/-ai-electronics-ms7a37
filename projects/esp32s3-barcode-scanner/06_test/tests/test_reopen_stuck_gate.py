"""A gate that the runner gave up on must be reopenable.

2026-12-22 23:52. The G1 queue was stuck. The runner stops a gate
after MAX_RETURNS (relay_queue.py:738, 1069-1073): the QA verdict was
a fail, the attempt counter went over the limit, and it returned
"waiting_owner" - WITH THE PHASE STILL AT "qa".

The owner was told to press the button again. That could not work:
the runner would run the QA baton once more, get the same verdict, and
stop again. The owner role (ms7a37-rd) would never receive the QA
reasons and could never fix the deliverables. Four presses did exactly
that.

queue_core.reopen_gate_for_another_fix_round() resets the stage to the
work phase so a press really means "let the owner role fix it again".
relay_queue.py is not modified.
"""
import json
import pathlib
import re
import shutil
import sys

ROOT = pathlib.Path("/home/alex_chiang/ai-electronics-ms7a37")
sys.path.insert(0, str(ROOT / "projects" / "esp32s3-barcode-scanner" / "06_test"))
import queue_core as qc  # noqa: E402

REAL = ROOT / "logs/queue/gate-barcode-scanner-ms7a37-g1.state.json"


def _write_state(tmp: pathlib.Path, **over):
    st = {"name": "x", "mode": "stages", "status": "waiting_owner",
          "stage": {"idx": 0, "phase": "qa", "attempt": 3,
                    "reviews": [{"n": 1, "by": "QA", "result": "fail",
                                 "reasons": ["x"], "report": "/tmp/r.json"}]},
          "batons": []}
    st.update(over)
    p = tmp / "x.state.json"
    p.write_text(json.dumps(st, ensure_ascii=False), encoding="utf-8")
    return p


def test_it_reopens_a_queue_waiting_on_a_qa_fail(tmp_path, monkeypatch):
    monkeypatch.setattr(qc, "STATE_DIR", tmp_path)
    _write_state(tmp_path)
    out = qc.reopen_gate_for_another_fix_round("x")
    assert out, "應該回報已重設"
    st = json.loads((tmp_path / "x.state.json").read_text(encoding="utf-8"))
    assert st["stage"]["phase"] == "work", "phase 必須回到 work，RD 才會收到修改指示"
    assert st["stage"]["attempt"] == 0, "attempt 必須歸零，否則 runner 會立刻 again 卡住"


def test_it_leaves_a_running_queue_alone(tmp_path, monkeypatch):
    monkeypatch.setattr(qc, "STATE_DIR", tmp_path)
    _write_state(tmp_path, status="running")
    assert qc.reopen_gate_for_another_fix_round("x") == ""
    st = json.loads((tmp_path / "x.state.json").read_text(encoding="utf-8"))
    assert st["stage"]["phase"] == "qa"


def test_it_leaves_a_waiting_for_answer_queue_alone(tmp_path, monkeypatch):
    monkeypatch.setattr(qc, "STATE_DIR", tmp_path)
    _write_state(tmp_path, status="waiting_answer")
    assert qc.reopen_gate_for_another_fix_round("x") == ""
    st = json.loads((tmp_path / "x.state.json").read_text(encoding="utf-8"))
    assert st["stage"]["phase"] == "qa"


def test_it_leaves_a_passed_queue_alone(tmp_path, monkeypatch):
    monkeypatch.setattr(qc, "STATE_DIR", tmp_path)
    _write_state(tmp_path, status="waiting_owner",
                 stage={"idx": 0, "phase": "qa", "attempt": 1,
                        "reviews": [{"n": 1, "by": "QA", "result": "pass"}]})
    assert qc.reopen_gate_for_another_fix_round("x") == ""
    st = json.loads((tmp_path / "x.state.json").read_text(encoding="utf-8"))
    assert st["stage"]["phase"] == "qa"


def test_the_real_g1_state_matches_what_the_fix_handles():
    """The real G1 state must be one the fix understands.

    2026-12-23 02:00: G1 went through and was approved, so the state is
    no longer the stuck one. It still has to be a state the code knows
    how to read: either the stuck shape (phase qa, attempt over
    MAX_RETURNS, last review a QA fail) or the finished shape.
    """
    if not REAL.exists():
        return
    st = json.loads(REAL.read_text(encoding="utf-8"))
    stage = st.get("stage") or {}
    status = st.get("status")
    if status == "waiting_owner":
        assert stage.get("phase") == "qa"
        assert stage.get("attempt", 0) > 2, "attempt 必須已超過 MAX_RETURNS=2"
        last = next((r for r in reversed(stage.get("reviews") or [])
                     if r.get("result") == "fail"), None)
        assert last and last.get("by") == "QA"
    else:
        # 2026-12-23: G1 passed and was approved. The runner clears the
        # review list when it finishes, so the state alone cannot show
        # that it passed - GATES.md can.
        assert status == "done", f"G1 的狀態是 {status}，不是 done 也不是卡住"
        gates = (ROOT / "projects/barcode-scanner-ms7a37/GATES.md")
        if gates.exists():
            line = next((ln for ln in gates.read_text(encoding="utf-8").splitlines()
                         if re.match(r"^\|\s*G1\s*\|", ln)), "")
            assert "已批准" in line, \
                "G1 必須在 GATES.md 是已批准，且末欄（待確認事項）是空的"
            assert line.rstrip().endswith("|  |"), \
                f"G1 列的末欄必須是空字串：{line!r}"


def test_the_runner_is_not_modified():
    """relay_queue.py must stay untouched."""
    src = (ROOT / "tools/scripts/relay_queue.py").read_text(encoding="utf-8")
    assert "MAX_RETURNS" in src
    assert "reopen_gate_for_another_fix_round" not in src, \
        "runner 不可被改；重設動作要在 PM 層"
