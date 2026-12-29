"""One baton was too much.

2026-12-22 (owner): the redo request was started at 13:23 and the agent
ran for 14m56s. It looked up all the parts - and then stopped with
"the tool call limit was reached before I could write the files". The
two deliverables were still skeletons, so the run counted as a failure
and everything it had found was lost to the next attempt.

So the work is split: baton 1 looks up and writes one lookup file,
baton 2 turns that file into the two deliverables.
"""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]   # tools/workflow/tests/ -> workstation root
sys.path.insert(0, str(ROOT / "tools" / "workflow"))
import queue_core as qc  # noqa: E402

PROJECT = "barcode-scanner-ms7a37"
GATE = "G1"


@pytest.fixture()
def gate_request(tmp_path, monkeypatch):
    """A gate request and a failed state, in a temporary tree."""
    monkeypatch.setattr(qc, "ROOT", tmp_path)
    monkeypatch.setattr(qc, "REQUESTS_DIR", tmp_path / "logs" / "queue" / "requests")
    monkeypatch.setattr(qc, "STATE_DIR", tmp_path / "logs" / "queue")
    qc.REQUESTS_DIR.mkdir(parents=True, exist_ok=True)
    qc.STATE_DIR.mkdir(parents=True, exist_ok=True)
    (tmp_path / "projects" / PROJECT).mkdir(parents=True)
    (tmp_path / "projects" / PROJECT / "DECISIONS.md").write_text("| D-001 |\n",
                                                                  encoding="utf-8")
    gates = tmp_path / "projects" / PROJECT / "GATES.md"
    gates.write_text(
        "| 編號 | 關卡 | 說明 | 狀態 | 批准人 | 日期 | AI 草稿 / 證據 | 待確認事項 |\n"
        "|---|---|---|---|---|---|---|---|\n"
        "| G1 | 元件選型與電路架構 | 選零件 | 待批准 |  |  |  |  |\n",
        encoding="utf-8")
    rq = {"name": f"gate-{PROJECT}-g1", "project": PROJECT,
          "stages": [{"gate": "G1", "owner_profile": "ms7a37-rd",
                      "produces": [f"projects/{PROJECT}/01_research/drafts/g1_part_selection_v0.1_20260722.md",
                                   f"projects/{PROJECT}/02_schematic/drafts/g1_circuit_architecture_v0.1_20260722.md"]}]}
    (qc.REQUESTS_DIR / f"{rq['name']}.json").write_text(
        json.dumps(rq, ensure_ascii=False), encoding="utf-8")
    st = {"status": "failed",
          "stage": {"gate": "G1", "reviews": [
              {"n": 1, "by": "QA", "result": "fail", "reasons": ["骨架未填。"]}]},
          "batons": []}
    (qc.STATE_DIR / f"{rq['name']}.state.json").write_text(
        json.dumps(st, ensure_ascii=False), encoding="utf-8")
    return tmp_path


def test_the_redo_is_two_batons(gate_request):
    qc.propose_redo_dispatch(PROJECT, GATE)
    p = next(qc.REQUESTS_DIR.glob("redo-*.json"))
    req = json.loads(p.read_text(encoding="utf-8"))
    assert [b["id"] for b in req["batons"]] == ["redo-1", "redo-2"]


def test_the_first_baton_only_writes_the_lookup_file(gate_request):
    qc.propose_redo_dispatch(PROJECT, GATE)
    p = next(qc.REQUESTS_DIR.glob("redo-*.json"))
    b1 = json.loads(p.read_text(encoding="utf-8"))["batons"][0]
    assert len(b1["produces"]) == 1
    assert "g1_lookup_v0.1_" in b1["produces"][0]
    assert "g1_part_selection" not in " ".join(b1["produces"])


def test_the_second_baton_writes_the_two_deliverables(gate_request):
    qc.propose_redo_dispatch(PROJECT, GATE)
    p = next(qc.REQUESTS_DIR.glob("redo-*.json"))
    req = json.loads(p.read_text(encoding="utf-8"))
    b2 = req["batons"][1]
    assert len(b2["produces"]) == 2
    assert any("g1_part_selection" in x for x in b2["produces"])
    assert any("g1_circuit_architecture" in x for x in b2["produces"])


def test_the_second_baton_needs_the_lookup_file(gate_request):
    qc.propose_redo_dispatch(PROJECT, GATE)
    p = next(qc.REQUESTS_DIR.glob("redo-*.json"))
    req = json.loads(p.read_text(encoding="utf-8"))
    b1, b2 = req["batons"]
    assert b2["needs"] == [b1["produces"][0]]


def test_the_first_baton_does_not_look_up_again_what_was_found(gate_request):
    """The 13:23 run already found the parts. The next run has to read
    that result, not look it up a second time."""
    run_dir = qc.STATE_DIR / f"gate-{PROJECT}-g1"
    run_dir.mkdir(parents=True)
    out = run_dir / "03_G1-work-2.output.txt"
    out.write_text("MAX17048G+T10 C2682616 TDFN-8-EP 0x6C\n", encoding="utf-8")
    qc.propose_redo_dispatch(PROJECT, GATE)
    p = next(qc.REQUESTS_DIR.glob("redo-*.json"))
    b1 = json.loads(p.read_text(encoding="utf-8"))["batons"][0]
    assert str(out) in b1["prompt"]
    assert "不要重查" in b1["prompt"]


def test_both_batons_carry_the_owner_ruling(gate_request):
    qc.append_owner_ruling(PROJECT, "MAX17048 是 TDFN-EP。")
    qc.propose_redo_dispatch(PROJECT, GATE)
    p = next(qc.REQUESTS_DIR.glob("redo-*.json"))
    for b in json.loads(p.read_text(encoding="utf-8"))["batons"]:
        assert "TDFN-EP" in b["prompt"]


def test_both_batons_carry_the_qa_reasons(gate_request):
    qc.propose_redo_dispatch(PROJECT, GATE)
    p = next(qc.REQUESTS_DIR.glob("redo-*.json"))
    for b in json.loads(p.read_text(encoding="utf-8"))["batons"]:
        assert "骨架未填。" in b["prompt"]


def test_the_second_baton_tells_the_agent_to_write_the_skeleton_first(gate_request):
    """The run that failed had nothing on disk at the end. Writing the
    skeleton first means the file is at least not empty."""
    qc.propose_redo_dispatch(PROJECT, GATE)
    p = next(qc.REQUESTS_DIR.glob("redo-*.json"))
    b2 = json.loads(p.read_text(encoding="utf-8"))["batons"][1]
    assert "先寫骨架再逐節填" in b2["prompt"]


def test_the_first_baton_does_not_touch_the_deliverables(gate_request):
    qc.propose_redo_dispatch(PROJECT, GATE)
    p = next(qc.REQUESTS_DIR.glob("redo-*.json"))
    b1 = json.loads(p.read_text(encoding="utf-8"))["batons"][0]
    assert "不要動那兩份交付物" in b1["prompt"]
    assert "不要動那兩份 G1 交付物" in b1["prompt"]
