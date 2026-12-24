"""The failures that need the owner belong in "現在要你回答".

2026-12-22 (owner): "進度與下一步->現在要你回答（G1，只列這一關的問題）:
這是什麼功能?" and then "好" to having the queue's own questions joined
to it.

The point: the owner should not have to open the failure drop-down and
read all eleven reasons to find the two that are addressed to them.
"""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
sys.path.insert(0, str(ROOT / "projects" / "esp32s3-barcode-scanner" / "06_test"))
import queue_core as qc  # noqa: E402

GUI_SRC = (ROOT / "projects" / "esp32s3-barcode-scanner" / "06_test"
           / "web_gui_ms7a37.py").read_text(encoding="utf-8")


@pytest.fixture()
def state_with_decisions(tmp_path, monkeypatch):
    monkeypatch.setattr(qc, "STATE_DIR", tmp_path / "logs" / "queue")
    (qc.STATE_DIR).mkdir(parents=True, exist_ok=True)
    st = {
        "status": "failed",
        "stage": {"gate": "G1", "reviews": [
            {"n": 1, "by": "QA", "result": "fail", "reasons": [
                "交付物仍是骨架，請逐節填實。",
                "峰值裕度不足，請老闆裁示要降背光還是加電源裕度。",
                "電量計封裝衝突，查不到 SOP/SOT 同類料號時必須列為「需老闆裁示之封裝例外」。",
                "I²C 位址要給明確結論。",
            ]}]},
        "batons": [],
    }
    (qc.STATE_DIR / "q1.state.json").write_text(json.dumps(st, ensure_ascii=False),
                                                encoding="utf-8")
    return st


def test_a_reason_that_asks_the_owner_becomes_a_decision(state_with_decisions):
    ds = qc.owner_decisions_from_state(state_with_decisions)
    assert len(ds) == 1
    d = ds[0]
    assert d["kind"] == "decision"
    assert "峰值裕度" in d["text"]
    assert d["item"] == 2, "要說得出是第幾項"
    assert d["total"] == 4


def test_a_quoted_phrase_is_not_a_question_for_the_owner(tmp_path, monkeypatch):
    """2026-12-22 (owner): 「第 3 項要老闆裁示 -> 不是已給了？」

    The reason says the agent has to WRITE 「需老闆裁示之封裝例外」
    into the document - that is wording, not a question for the owner.
    So a state whose only such phrase is inside 「」 must be empty.
    """
    monkeypatch.setattr(qc, "STATE_DIR", tmp_path / "logs" / "queue")
    qc.STATE_DIR.mkdir(parents=True, exist_ok=True)
    st = {
        "status": "failed",
        "stage": {"gate": "G1", "reviews": [
            {"n": 1, "by": "QA", "result": "fail", "reasons": [
                "交付物仍是骨架，請逐節填實。",
                "電量計封裝衝突，查不到 SOP/SOT 同類料號時必須列為「需老闆裁示之封裝例外」。",
                "I²C 位址要給明確結論。",
            ]}]},
        "batons": [],
    }
    assert qc.owner_decisions_from_state(st) == []


def test_a_plain_gap_is_not_a_decision(state_with_decisions):
    ds = qc.owner_decisions_from_state(state_with_decisions)
    texts = [d["text"] for d in ds]
    assert not any("仍是骨架" in t for t in texts)
    assert not any("I²C 位址" in t for t in texts)


def test_asking_whether_a_decision_is_needed_is_not_a_decision():
    """「是否需老闆裁示」 is a request for a list, not a decision."""
    st = {"status": "failed",
          "stage": {"reviews": [{"n": 1, "by": "QA", "result": "fail", "reasons": [
              "請按「是否需老闆裁示」逐項列出。"]}]},
          "batons": []}
    assert qc.owner_decisions_from_state(st) == []


def test_a_reference_to_an_existing_decision_is_not_a_new_decision():
    """「不得自行改寫裁示」 talks about a decision that is already made."""
    st = {"status": "failed",
          "stage": {"reviews": [{"n": 1, "by": "QA", "result": "fail", "reasons": [
              "不得自行改寫裁示；引用權威站決策須標「權威站 D-0xx」。"]}]},
          "batons": []}
    assert qc.owner_decisions_from_state(st) == []


def test_an_approved_gate_has_no_open_decision(state_with_decisions, monkeypatch):
    """Nothing to decide once the gate closed."""
    st = state_with_decisions
    st["status"] = "done"
    assert qc.owner_decisions_from_state(st) == []


def test_the_reading_from_disk_matches_the_pure_function(state_with_decisions):
    from_disk = qc.owner_decisions("q1")
    pure = qc.owner_decisions_from_state(state_with_decisions)
    assert from_disk == pure


def test_the_page_puts_them_in_now():
    body = GUI_SRC[GUI_SRC.index("def progress("):]
    body = body[:body.index("def snapshot(")]
    assert "qc.owner_decisions(" in body
    assert 'asks["now"].append(d)' in body


def test_a_decision_is_not_offered_as_an_answer_form():
    """It is read-only: the answer form is built from queue questions."""
    body = GUI_SRC[GUI_SRC.index("function answerBox("):]
    body = body[:body.index("\n}\n")]
    assert "if(!a.queue) return;" in body
    assert "a.kind" not in body


def test_a_decision_shows_the_full_text_behind_a_click():
    """A QA reason can be a long paragraph; the headline stays short."""
    assert 'a.kind==="decision"' in GUI_SRC
    assert "ask-decision-body" in GUI_SRC
