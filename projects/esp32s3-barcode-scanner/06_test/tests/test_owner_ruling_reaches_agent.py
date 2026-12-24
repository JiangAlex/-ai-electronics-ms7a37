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

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
sys.path.insert(0, str(ROOT / "projects" / "esp32s3-barcode-scanner" / "06_test"))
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
    rulings = qc.owner_rulings("barcode-scanner-ms7a37")
    assert rulings
    assert "TDFN-EP" in rulings[-1]["text"]
    assert rulings[-1]["date"] == "2026-12-22"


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
