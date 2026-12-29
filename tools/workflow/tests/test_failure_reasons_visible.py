"""A failed queue must say why, and a gate must have one start button.

2026-12-21 (owner):
  "1. gate-barcode-scanner-ms7a37-g1 失敗 -> web沒有show出失敗的原因?"
  "2. 關卡-> 啟動G1 , 啟動佇列->啟動 : 又是2個位置都有啟動?"
"""
import json
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]   # tools/workflow/tests/ -> workstation root
GUI = HERE.parent / "web_gui_ms7a37.py"
CORE = HERE.parent / "queue_core.py"

GUI_SRC = GUI.read_text(encoding="utf-8")
CORE_SRC = CORE.read_text(encoding="utf-8")

sys.path.insert(0, str(HERE.parent))
import queue_core as qc  # noqa: E402


def _state(tmp_path, monkeypatch, **over):
    """A queue state file with a failed QA review in it."""
    monkeypatch.setattr(qc, "STATE_DIR", tmp_path / "queue")
    (tmp_path / "queue").mkdir(parents=True, exist_ok=True)
    data = {
        "name": "q1", "mode": "stages", "project": "p",
        "status": "failed",
        "stage": {"idx": 0, "phase": "work", "attempt": 1, "gate": "G1",
                  "reviews": [{"n": 1, "by": "QA", "result": "fail",
                               "reasons": ["骨架沒填", "位址衝突沒結論"],
                               "report": "/tmp/qa1.json"}]},
        "batons": [{"id": "G1-work-1", "profile": "ms7a37-rd", "status": "failed",
                    "note": "沒有產出：a.md"}],
    }
    data.update(over)
    (tmp_path / "queue" / "q1.state.json").write_text(json.dumps(data), encoding="utf-8")
    return tmp_path / "queue" / "q1.state.json"


def test_the_failure_reasons_are_read_out_of_the_state_file(tmp_path, monkeypatch):
    _state(tmp_path, monkeypatch)
    reasons = qc.failure_reason("q1")
    assert len(reasons) == 3, reasons
    assert reasons[0] == "骨架沒填"
    assert reasons[1] == "位址衝突沒結論"
    # the failed baton's note is the last word on what was missing
    assert "沒有產出" in reasons[2]
    assert "G1-work-1" in reasons[2]


def test_a_queue_that_did_not_fail_has_no_reasons(tmp_path, monkeypatch):
    _state(tmp_path, monkeypatch, status="done",
           stage={"idx": 0, "phase": "work", "attempt": 0, "reviews": []},
           batons=[{"id": "G1-work-1", "status": "done"}])
    assert qc.failure_reason("q1") == []


def test_a_dry_run_state_is_not_a_failure(tmp_path, monkeypatch):
    _state(tmp_path, monkeypatch, dry_run=True)
    assert qc.failure_reason("q1") == []


def test_a_gate_that_was_sent_back_and_then_passed_has_no_failure():
    """2026-12-21 (owner): G0 showed a failure even though it is
    approved - the QA had sent it back twice on the way. Only the
    newest verdict counts."""
    st = {"stage": {"reviews": [
        {"n": 1, "by": "QA", "result": "fail", "reasons": ["第一輪退回"]},
        {"n": 2, "by": "QA", "result": "fail", "reasons": ["第二輪退回"]},
        {"n": 3, "by": "QA", "result": "pass", "reasons": []},
    ]}, "batons": []}
    assert qc.failure_reason_from_state(st) == []


def test_only_the_newest_failing_verdict_is_shown():
    st = {"stage": {"reviews": [
        {"n": 1, "by": "QA", "result": "fail", "reasons": ["舊的退回"]},
        {"n": 2, "by": "QA", "result": "fail", "reasons": ["新的退回"]},
    ]}, "batons": []}
    assert qc.failure_reason_from_state(st) == ["新的退回"]


def test_an_approved_gate_has_no_failure_to_explain():
    """2026-12-21 (owner): G0 is approved but still showed a failure.

    The gate cell must not offer reasons for a gate that is closed.
    """
    body = GUI_SRC[GUI_SRC.index('r["failure"] = '):]
    body = body[:body.index("\n            # where the full QA report")]
    assert 'r["approved"]' in body, "已批准的關卡仍會顯示失敗原因"
    assert 'qc.failure_reason(rq_name)' in body


def test_only_a_broken_queue_carries_failure_reasons():
    """A queue that finished has nothing to explain."""
    body = CORE_SRC[CORE_SRC.index('"failure": (failure_reason('):]
    body = body[:body.index("})\n")]
    assert "real_status in" in body, "只有失敗的佇列才帶失敗原因"


def test_the_request_list_carries_the_failure_reasons(tmp_path, monkeypatch):
    _state(tmp_path, monkeypatch)
    # describe_requests() reads the requests next to the state files
    req_dir = tmp_path / "queue" / "requests"
    req_dir.mkdir(parents=True, exist_ok=True)
    (req_dir / "q1.json").write_text(json.dumps({
        "name": "q1", "project": "p",
        "batons": [{"id": "b1", "profile": "x", "prompt": "do it"}]}), encoding="utf-8")
    items = qc.describe_requests()
    q1 = next(i for i in items if i["id"] == "q1")
    assert q1["failure"], "失敗的 request 沒有帶失敗原因"


def test_the_gate_panel_shows_the_failure_reasons():
    assert "qc.failure_reason(" in GUI_SRC
    assert 'r["failure"]' in GUI_SRC
    assert "失敗原因" in GUI_SRC
    assert "fail-list" in GUI_SRC


def test_the_failure_reasons_are_a_drop_down_not_a_wall_of_text():
    """2026-12-21 (owner): "預設展開，但視窗太小" + "可以也使用下拉選單?"

    The gate panel used to open the whole verdict by default - nine long
    paragraphs pushed the window below the fold. It has to be a drop
    down: pick one reason, read it in full.
    """
    assert "function failureList(qn,reasons)" in GUI_SRC
    assert "select[data-fail-sel]" in GUI_SRC
    assert 'data-fail-body=' in GUI_SRC
    # the gate panel uses the drop down, not a plain <details open>
    gates_body = GUI_SRC[GUI_SRC.index("function gates(g){"):]
    gates_body = gates_body[:gates_body.index("\nasync function createProject")]
    assert "failureList(" in gates_body
    assert "<details open><summary style=\"color:var(--bad)\">失敗原因" not in GUI_SRC, \
        "失敗原因還在用預設展開的長清單"


def test_the_queue_card_and_the_start_queue_use_the_same_drop_down():
    """One list, one widget - the page and the QA report must not disagree."""
    assert "failureList(qn,x.stage.last_fail.reasons||[])" in GUI_SRC
    assert "failureList(r.id,r.failure)" in GUI_SRC
    # the reasons are no longer cut to six
    assert "for x in (next((r.get(\"reasons\") or []" not in GUI_SRC
    assert "qc.failure_reason_from_state(q)" in GUI_SRC


def test_picking_a_reason_updates_every_panel_that_shows_it():
    """The gate panel and the queue card are separate containers, so the
    choice has to reach the whole document."""
    body = GUI_SRC[GUI_SRC.index("function bindDrafts(root){"):]
    body = body[:body.index("\nasync function createProject")]
    assert 'document.querySelectorAll(`[data-fail-body=' in body, \
        "下拉選擇只更新單一容器，另一個面板不同步"
    assert "FAILEDGE[key]=" in body, "沒有記住選了哪一項"


def test_the_queue_card_shows_the_failure_reasons():
    """The owner should not have to open a card to learn that it failed."""
    assert "(x.failure&&x.failure.length)" in GUI_SRC
    assert "(r.failure&&r.failure.length)" in GUI_SRC


def test_a_gate_request_is_not_listed_in_the_start_queue_panel():
    """2026-12-21 (owner): "又是2個位置都有啟動?" - one gate, one button."""
    body = GUI_SRC[GUI_SRC.index("function requests(){"):]
    body = body[:body.index("\nasync function loadRequests")]
    assert 'const isGate=r=>/^gate-/.test(r.id||"");' in body
    assert "const workOnly=work.filter(r=>!isGate(r));" in body
    # 2026-12-23: the groups are built from workOnly (not from work), and
    # the three buckets (active / completed / archived) are filtered from
    # workOnly as well, so a gate request never shows up here.
    assert "workOnly.filter(r=>(r.bucket||\"active\")===bk)" in body
    assert "work.filter(r=>(r.kind||\"never\")===k)" not in body


def test_the_gate_panel_keeps_the_instruction_box():
    """The gate request is started from the gate panel, so the way to
    answer a stuck baton has to be there too."""
    body = GUI_SRC[GUI_SRC.index("function gates(g){"):]
    body = body[:body.index("\nasync function createProject")]
    assert 'button[data-inst]' in body, "關卡面板沒有指示按鈕"
    assert "bindDrafts(el)" in body, "關卡面板的指示框不會保留草稿"
    assert "function bindDrafts(root)" in GUI_SRC


def test_the_gate_row_carries_the_instruction_of_its_baton():
    assert "def _gate_instruction(" in GUI_SRC
    assert 'r["instr"] = _gate_instruction(rq_name)' in GUI_SRC


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-v"]))
