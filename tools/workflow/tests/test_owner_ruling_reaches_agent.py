"""What the owner said must reach the agent that does the work.

2026-12-22 (owner): "MAX17048 的 TDFN-EP 封裝為 8 腳位超薄雙排無引腳
封裝（8-Lead TDFN-EP，尺寸 2.0mm × 2.0mm × 0.75mm，腳距 0.5mm）"

The owner said a fact in conversation. It has to end up in two places:
DECISIONS.md (the decision record stays the authority) and the dispatch
that was written for the agent that has to use it.
"""
import json
import pathlib
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]   # tools/workflow/tests/ -> workstation root
sys.path.insert(0, str(ROOT / "tools" / "workflow"))
import queue_core as qc  # noqa: E402

DECISIONS = ROOT / "projects" / "barcode-scanner-ms7a37" / "DECISIONS.md"


def test_the_ruling_is_in_the_decision_record():
    text = DECISIONS.read_text(encoding="utf-8")
    assert "| D-024 |" in text
    assert "TDFN-EP" in text
    assert "2.0 mm × 2.0 mm × 0.75 mm" in text
    assert "0.5 mm" in text


def test_the_ruling_is_the_package_and_the_exception():
    """2026-12-22 (owner): "第 3 項要老闆裁示 -> 不是已給了？"

    The owner answered on the same day: MAX17048 uses the 8-Lead TDFN-EP
    package. The PM had written D-024 as a bare fact with the D-017
    exception still open - that narrowed the owner's answer down on
    the PM's own initiative. The record has to carry the answer as
    given: the package is chosen, and this part is the D-017
    exception.
    """
    line = [l for l in DECISIONS.read_text(encoding="utf-8").splitlines()
            if l.startswith("| D-024 |")][0]
    assert "8-Lead TDFN-EP" in line
    assert "例外" in line
    # the PM's own narrowing must be gone
    assert "裁示範圍限於事實確認" not in line
    assert "仍待 G1 查證後由老闆裁示" not in line
    assert "老闆未裁示此項" not in line


def test_the_ruling_is_recorded_for_the_next_dispatch():
    """The D-024 ruling must be readable from the hand-over file.

    2026-12-26 (PM): this used to assert on rulings[-1], which was only
    true while the file held a single record. There are now eight (the
    owner has answered more questions since), so the newest one is the
    Q-G3-2 / D-042 ruling, not D-024. The intent of the test is "the
    owner's ruling is recorded and carries usable text", so look the
    record up instead of assuming a position.

    It also covers the 8th record: it was written in the richer
    "question" shape (answer_text / topic / effect) with no "text" key,
    so the dispatch used to hand the agent an EMPTY bullet and the ruling
    was silently dropped. owner_rulings() now derives a text from
    whichever fields the record carries.
    """
    rulings = qc.owner_rulings("barcode-scanner-ms7a37")
    assert rulings

    d024 = [r for r in rulings if "TDFN-EP" in r.get("text", "")]
    assert d024, "D-024 的裁示必須在 hand-over 檔裡，且帶得出文字"
    assert d024[0]["date"] == "2026-12-22"

    # every record must carry usable text -- an empty one means the
    # ruling would reach the agent as a blank bullet
    empty = [i for i, r in enumerate(rulings, 1) if not r.get("text", "").strip()]
    assert not empty, f"第 {empty} 筆裁示沒有文字，會在派工時變成空白"

    # the D-042 ruling (8th record, question shape) must reach the agent
    d042 = [r for r in rulings if r.get("question_id") == "Q-G3-2"]
    assert d042, "Q-G3-2 的裁示必須在 hand-over 檔裡"
    assert "0.5 oz" in d042[0]["text"], "D-042 的裁示文字必須帶得出內容"
    assert "G4" in d042[0]["text"], "D-042 的裁示文字必須帶得出收斂關卡"


def test_a_dispatch_carries_the_ruling(tmp_path, monkeypatch):
    """A request written before the ruling must still carry it."""
    monkeypatch.setattr(qc, "ROOT", tmp_path)
    proj = tmp_path / "projects" / "p1"
    (proj / "logs").mkdir(parents=True)
    (proj / "DECISIONS.md").write_text("| D-001 |\n", encoding="utf-8")
    qc.append_owner_ruling("p1", "MAX17048 是 TDFN-EP。")
    assert qc.owner_rulings("p1")[0]["text"] == "MAX17048 是 TDFN-EP。"


def _live_request() -> pathlib.Path:
    """The request that is actually in use for G1.

    2026-12-23 00:02: the redo request (redo-barcode-scanner-ms7a37-
    g1-20261222.json) was deleted - it was superseded by the regular G1
    gate request and it depended on a lookup file that was never
    created. These checks now look at the request that really runs.
    """
    return (ROOT / "logs" / "queue" / "requests"
            / "gate-barcode-scanner-ms7a37-g1.json")


def test_the_prompt_of_the_live_request_carries_the_ruling_and_the_decisions_file():
    """The live G1 request has to carry both."""
    p = _live_request()
    if not p.exists():
        pytest.skip("no live G1 request on disk")
    req = json.loads(p.read_text(encoding="utf-8"))
    prompt = req["stages"][0]["work_prompt"]
    assert "【老闆最近的裁示" in prompt
    assert "TDFN-EP" in prompt
    # The redo prompt has a 【必讀】 block; the gate prompt points at
    # DECISIONS.md in its 【怎麼寫】 block. Both make the agent read the
    # decision record.
    assert ("【必讀】" in prompt) or ("DECISIONS.md" in prompt), \
        "prompt 必須要求讀 DECISIONS.md"
    assert "DECISIONS.md" in prompt


def test_the_decisions_file_is_never_changed_by_the_agent():
    """The prompt has to tell the agent not to touch it."""
    p = _live_request()
    if not p.exists():
        pytest.skip("no live G1 request on disk")
    req = json.loads(p.read_text(encoding="utf-8"))
    wp = req["stages"][0]["work_prompt"]
    # The redo prompt says "不要改這個檔"; the gate prompt says
    # "不要改 DECISIONS.md". Both forbid the same thing.
    assert ("不要改 DECISIONS.md" in wp) or ("不要改這個檔" in wp), \
        "prompt 必須明令不可改 DECISIONS.md"
