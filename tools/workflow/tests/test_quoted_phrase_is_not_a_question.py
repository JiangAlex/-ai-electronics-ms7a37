"""A wording the agent has to write is not a question for the owner.

2026-12-22 (owner): "第 3 項要老闆裁示 -> 不是已給了？"
The QA reason read:

    必查項 1（電量計 IC）未交：... 查不到 SOP/SOT 同類料號時必須明寫
    並列為「需老闆裁示之封裝例外」。

That is a sentence the agent has to put INTO the document, under a
condition. The owner had already answered the package question the
same day (D-024). The page still asked, because the matcher only
looked at the words and found 需老闆裁示 inside the quoted phrase.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]   # tools/workflow/tests/ -> workstation root
sys.path.insert(0, str(ROOT / "tools" / "workflow"))
import queue_core as qc  # noqa: E402

REAL_REASON = (
    "必查項 1（電量計 IC）未交：需具體料號、封裝、I²C 7-bit 位址、ALRT 門檻與設定方式、"
    "與 MAX17048 差異，並明確解決 D-017（SOP/SOT）與 MAX17048 原廠 TDFN 之衝突；"
    "查不到 SOP/SOT 同類料號時必須明寫並列為「需老闆裁示之封裝例外」。"
)


def test_a_quoted_phrase_is_not_a_question_for_the_owner():
    assert qc._needs_owner_decision(REAL_REASON) is False


def test_a_real_request_is_still_a_question_for_the_owner():
    assert qc._needs_owner_decision("此處需老闆裁示採用哪一颗料號") is True
    assert qc._needs_owner_decision("此處待老闆裁示") is True
    assert qc._needs_owner_decision("需你裁示") is True


def test_asking_whether_a_decision_is_needed_is_not_a_decision():
    assert qc._needs_owner_decision("是否需老闆裁示，請列出") is False


def test_the_real_g1_has_nothing_pending_for_the_owner():
    """The owner's package answer is D-024; nothing is open."""
    import json
    sf = qc.STATE_DIR / "gate-barcode-scanner-ms7a37-g1.state.json"
    if not sf.exists():
        return
    st = json.loads(sf.read_text(encoding="utf-8"))
    assert qc.owner_decisions_from_state(st) == []


def test_d024_records_the_exception():
    """The decision record has to say the package exception is granted."""
    dec = (ROOT / "projects" / "barcode-scanner-ms7a37" / "DECISIONS.md").read_text(
        encoding="utf-8")
    line = [ln for ln in dec.splitlines() if ln.startswith("| D-024")][0]
    assert "8-Lead TDFN-EP" in line
    assert "例外" in line
    # the old wording narrowed the owner's answer down; it must be gone
    assert "裁示範圍限於事實確認" not in line
    assert "仍待 G1 查證後由老闆裁示" not in line


def test_the_ruling_file_carries_the_same_wording():
    p = (ROOT / "projects" / "barcode-scanner-ms7a37" / "logs" /
         "owner_rulings.jsonl").read_text(encoding="utf-8")
    assert "例外" in p
    assert "仍待 G1 查證後由老闆裁示" not in p
