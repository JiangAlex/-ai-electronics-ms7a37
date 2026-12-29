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

ROOT = pathlib.Path(__file__).resolve().parents[3]   # tools/workflow/tests/ -> workstation root
sys.path.insert(0, str(ROOT / "tools" / "workflow"))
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


# 2026-12-26 (PM): the same trap exists one phase later.  When the PM's
# own review fails MAX_RETURNS times, relay_queue.py returns
# "waiting_owner" and LEAVES THE PHASE AT "review" (relay_queue.py:
# 1320-1325).  Pressing the button again then re-runs the PM review
# baton on the very same deliverable, gets the same verdict, and stops
# again - the owner role never receives the PM's reasons and can never
# fix anything.  G4 is stuck in exactly that state (PM review 4 failed
# with 15 reasons: D-048 was not reflected in the deliverable).
#
# A PM review record has no "by" key (relay_queue.py:1302 writes
# {"n", "result", "reasons"}); a QA record has "by": "QA".  That is how
# the two are told apart here.


def _write_pm_fail_state(tmp: pathlib.Path, **over):
    st = {"name": "x", "mode": "stages", "status": "waiting_owner",
          "stage": {"idx": 0, "phase": "review", "attempt": 9,
                    "reviews": [{"n": 4, "result": "fail",
                                 "reasons": ["交付物未反映 D-048",
                                             "§6.1 開孔表仍寫位置待老闆指定"]}]},
          "batons": []}
    st.update(over)
    p = tmp / "x.state.json"
    p.write_text(json.dumps(st, ensure_ascii=False), encoding="utf-8")
    return p


def test_it_reopens_a_queue_waiting_on_a_pm_fail(tmp_path, monkeypatch):
    monkeypatch.setattr(qc, "STATE_DIR", tmp_path)
    _write_pm_fail_state(tmp_path)
    out = qc.reopen_gate_for_another_fix_round("x")
    assert out, "應該回報已重設"
    st = json.loads((tmp_path / "x.state.json").read_text(encoding="utf-8"))
    assert st["stage"]["phase"] == "work", \
        "PM 退回也必須回到 work，負責角色才拿得到 PM 的理由"
    assert st["stage"]["attempt"] == 0, "attempt 必須歸零"
    assert st["status"] == "failed", "status 必須讓 runner 接手"
    assert "PM" in out, "訊息要說明是 PM 退回，不是 QA"


def test_the_pm_reasons_survive_the_reopen(tmp_path, monkeypatch):
    """The work baton prompt is built from the last review's reasons."""
    monkeypatch.setattr(qc, "STATE_DIR", tmp_path)
    _write_pm_fail_state(tmp_path)
    qc.reopen_gate_for_another_fix_round("x")
    st = json.loads((tmp_path / "x.state.json").read_text(encoding="utf-8"))
    reasons = st["stage"]["reviews"][-1].get("reasons") or []
    assert len(reasons) == 2, "PM 的理由不能被清掉"
    assert any("D-048" in r for r in reasons)


def test_it_leaves_a_qa_fail_at_the_review_phase_alone(tmp_path, monkeypatch):
    """A QA verdict at "review" is not the PM's business to reset."""
    monkeypatch.setattr(qc, "STATE_DIR", tmp_path)
    _write_pm_fail_state(tmp_path,
                         stage={"idx": 0, "phase": "review", "attempt": 9,
                                "reviews": [{"n": 3, "by": "QA", "result": "fail",
                                             "reasons": ["x"]}]})
    assert qc.reopen_gate_for_another_fix_round("x") == ""
    st = json.loads((tmp_path / "x.state.json").read_text(encoding="utf-8"))
    assert st["stage"]["phase"] == "review"
    assert st["stage"]["attempt"] == 9


def test_it_leaves_a_pm_fail_at_the_qa_phase_alone(tmp_path, monkeypatch):
    """A PM verdict at "qa" is the wrong phase - leave it alone."""
    monkeypatch.setattr(qc, "STATE_DIR", tmp_path)
    _write_pm_fail_state(tmp_path,
                         stage={"idx": 0, "phase": "qa", "attempt": 9,
                                "reviews": [{"n": 4, "result": "fail",
                                             "reasons": ["x"]}]})
    assert qc.reopen_gate_for_another_fix_round("x") == ""
    st = json.loads((tmp_path / "x.state.json").read_text(encoding="utf-8"))
    assert st["stage"]["phase"] == "qa"


def test_it_leaves_a_finished_queue_alone(tmp_path, monkeypatch):
    monkeypatch.setattr(qc, "STATE_DIR", tmp_path)
    _write_pm_fail_state(tmp_path, status="done",
                         stage={"idx": 0, "phase": "approve", "attempt": 1,
                                "reviews": [{"n": 4, "result": "fail",
                                             "reasons": ["x"]}]})
    assert qc.reopen_gate_for_another_fix_round("x") == ""
    st = json.loads((tmp_path / "x.state.json").read_text(encoding="utf-8"))
    assert st["stage"]["phase"] == "approve"
    assert st["status"] == "done"


# 2026-12-26 (PM): the page's "failure" column comes from
# failure_reason_from_state().  It had the same blind spot: for a queue
# stopped in "waiting_owner" it only looked at phase "qa" with a QA
# verdict, so the PM's own verdict (phase "review", a fail record with
# no "by" key) showed an empty column - the owner saw "startable: True"
# and no reason at all.  The rule must match
# reopen_gate_for_another_fix_round() exactly: what the page shows is
# what the next press of 啟動 hands to the owner role.


def test_the_page_shows_the_pm_reasons(tmp_path, monkeypatch):
    monkeypatch.setattr(qc, "STATE_DIR", tmp_path)
    _write_pm_fail_state(tmp_path)
    st = json.loads((tmp_path / "x.state.json").read_text(encoding="utf-8"))
    reasons = qc.failure_reason_from_state(st)
    assert len(reasons) == 2, f"PM 的兩條理由都要顯示，得到 {reasons}"
    assert any("D-048" in r for r in reasons)


def test_the_page_shows_the_qa_reasons_as_before(tmp_path, monkeypatch):
    monkeypatch.setattr(qc, "STATE_DIR", tmp_path)
    _write_state(tmp_path)
    st = json.loads((tmp_path / "x.state.json").read_text(encoding="utf-8"))
    assert qc.failure_reason_from_state(st) == ["x"]


def test_the_page_shows_nothing_for_a_finished_gate(tmp_path, monkeypatch):
    monkeypatch.setattr(qc, "STATE_DIR", tmp_path)
    _write_pm_fail_state(tmp_path, status="done")
    st = json.loads((tmp_path / "x.state.json").read_text(encoding="utf-8"))
    assert qc.failure_reason_from_state(st) == []


def test_the_page_shows_nothing_while_waiting_for_an_answer(tmp_path, monkeypatch):
    monkeypatch.setattr(qc, "STATE_DIR", tmp_path)
    _write_pm_fail_state(tmp_path, status="waiting_answer")
    st = json.loads((tmp_path / "x.state.json").read_text(encoding="utf-8"))
    assert qc.failure_reason_from_state(st) == []


def test_the_page_shows_nothing_when_the_newest_verdict_passed(tmp_path, monkeypatch):
    monkeypatch.setattr(qc, "STATE_DIR", tmp_path)
    _write_pm_fail_state(tmp_path,
                         stage={"idx": 0, "phase": "review", "attempt": 9,
                                "reviews": [{"n": 4, "result": "fail",
                                             "reasons": ["x"]},
                                            {"n": 5, "result": "pass"}]})
    st = json.loads((tmp_path / "x.state.json").read_text(encoding="utf-8"))
    assert qc.failure_reason_from_state(st) == []


def test_the_page_shows_nothing_for_a_mismatched_pair(tmp_path, monkeypatch):
    """A PM verdict at "qa" or a QA verdict at "review" is not open."""
    monkeypatch.setattr(qc, "STATE_DIR", tmp_path)
    _write_pm_fail_state(tmp_path,
                         stage={"idx": 0, "phase": "qa", "attempt": 9,
                                "reviews": [{"n": 4, "result": "fail",
                                             "reasons": ["x"]}]})
    st = json.loads((tmp_path / "x.state.json").read_text(encoding="utf-8"))
    assert qc.failure_reason_from_state(st) == []

    _write_pm_fail_state(tmp_path,
                         stage={"idx": 0, "phase": "review", "attempt": 9,
                                "reviews": [{"n": 3, "by": "QA", "result": "fail",
                                             "reasons": ["x"]}]})
    st = json.loads((tmp_path / "x.state.json").read_text(encoding="utf-8"))
    assert qc.failure_reason_from_state(st) == []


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
