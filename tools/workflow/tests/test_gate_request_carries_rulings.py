"""A gate request must carry the owner's rulings and the QA reasons.

2026-12-23 00:10. The G1 gate request - the one that really runs - did
NOT carry the owner's rulings. Only the redo request in baton mode did.
The owner role therefore never saw that D-024 had already decided the
MAX17048 package (8-Lead TDFN-EP, an exception to D-017), so it wrote
LTC2941 as the first choice and listed the decided part as "second
choice". The QA caught it and sent the gate back:

  把已由老闆定案的 D-024 重新列為 G1 未決裁示題，並把老闆已明確
  未選的替代方案升為首選

This must not happen again: every gate request has to carry the
rulings and the QA reasons.
"""
import json
import pathlib
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[3]   # tools/workflow/tests/ -> workstation root
sys.path.insert(0, str(ROOT / "tools" / "workflow"))
import queue_core as qc  # noqa: E402


@pytest.fixture(scope="module", autouse=True)
def _g1_is_open():
    """Build the G1 request as if G1 were still open.

    2026-12-23 02:10: G1 is approved now, and build_gate_request
    refuses to build a request for an approved gate. The guard is right;
    these tests are about the prompt, so the gate row is simulated.
    """
    from _pytest.monkeypatch import MonkeyPatch
    mp = MonkeyPatch()
    mp.setattr(qc, "read_gate_rows", lambda p: {
        "G0": {"name": "需求", "status": "已批准", "pending": ""},
        "G1": {"name": "選型", "status": "待批准", "pending": ""},
    })
    yield
    mp.undo()


def test_a_gate_request_carries_the_owner_rulings():
    q = qc.build_gate_request("barcode-scanner-ms7a37", "G1")
    wp = q["stages"][0]["work_prompt"]
    assert "【老闆最近的裁示" in wp, "關卡 prompt 必須帶老闆的裁示"
    assert "TDFN-EP" in wp, "D-024 的封裝事實必須在 prompt 裡"
    assert "MAX17048" in wp


def test_a_gate_request_carries_the_qa_reasons(tmp_path, monkeypatch):
    """The QA reasons have to reach the agent, with the report path.

    2026-12-23 02:15: G1 went through, so the real state has no failing
    review left. The mechanism is checked with a simulated one.
    """
    state = {"name": "gate-barcode-scanner-ms7a37-g1", "mode": "stages",
             "status": "failed",
             "stage": {"idx": 0, "gate": "G1", "phase": "qa", "attempt": 1,
                       "reviews": [{"n": 1, "by": "QA", "result": "fail",
                                    "reasons": ["模擬的理由：料號要對"],
                                    "report": "/tmp/sim.json"}]},
             "batons": []}
    (tmp_path / "gate-barcode-scanner-ms7a37-g1.state.json").write_text(
        json.dumps(state, ensure_ascii=False), encoding="utf-8")
    monkeypatch.setattr(qc, "STATE_DIR", tmp_path)
    q = qc.build_gate_request("barcode-scanner-ms7a37", "G1")
    wp = q["stages"][0]["work_prompt"]
    assert "【QA 退回的理由" in wp, "關卡 prompt 必須帶 QA 退回理由"
    assert "模擬的理由：料號要對" in wp, "QA 的理由必須逐字帶進 prompt"
    assert "完整 QA 報告" in wp, "關卡 prompt 必須帶 QA 報告路徑"


def test_the_qa_reason_about_d024_reaches_the_agent():
    """What the agent must know about D-024 has to reach it.

    2026-12-23: G1 went through, so the QA reason that mentioned the
    exact part number is gone from the state. What has to stay is the
    owner's ruling itself - the part and its package.
    """
    q = qc.build_gate_request("barcode-scanner-ms7a37", "G1")
    wp = q["stages"][0]["work_prompt"]
    assert "D-024" in wp
    assert "MAX17048" in wp, "老闆裁示的料號必須在 prompt 裡"
    assert "8-Lead TDFN-EP" in wp, "老闆裁示的封裝必須在 prompt 裡"


def test_the_live_request_file_has_the_rulings():
    p = (ROOT / "logs/queue/requests/gate-barcode-scanner-ms7a37-g1.json")
    if not p.exists():
        return
    req = json.loads(p.read_text(encoding="utf-8"))
    wp = req["stages"][0]["work_prompt"]
    assert "【老闆最近的裁示" in wp, \
        "實際在跑的 request 必須已重建，帶上老闆的裁示"


def test_the_request_still_points_at_the_two_real_deliverables():
    q = qc.build_gate_request("barcode-scanner-ms7a37", "G1")
    prods = q["stages"][0]["produces"]
    # 2026-12-26 (owner): plus the first BOM, appended after the two documents
    assert len(prods) == 3
    assert "/01_research/drafts/bom_g1_" in prods[2] and prods[2].endswith(".csv"), prods[2]
    for p in prods[:2]:
        assert p.endswith("g1_part_selection_v0.1_20261221.md") or \
               p.endswith("g1_circuit_architecture_v0.1_20261221.md"), p
