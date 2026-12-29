"""G1 must be able to finish.

2026-12-22 (owner): "g1_part_selection_v0.1_20261221.md（只是骨架…）、
g1_circuit_architecture_v0.1_20261221.md（只是骨架…）又失敗了？"

G1 had been run three times and failed the same way three times:

    G1-work-3   12m36s   沒有產出
    G1-work-4   17m10s   沒有產出
    G1-work-5   24m32s   沒有產出

The agent's own output says why: "本回合工具呼叫已用盡，兩份必交交付物
尚未寫入". The research was finished; the transcription never happened.

Three separate causes, all fixed here:

  1. the request told the agent to research everything again, so it did
     and never got to the writing
  2. the request named files that do not exist
     (architecture_v0.1_<today>.md), so the agent would have written two
     new files and the QA would have checked the two skeletons again
  3. starting the gate again reused the old request file, so a fixed
     prompt would never have reached the agent
"""
import json
import pathlib
import sys

import pytest

HERE = pathlib.Path(__file__).resolve().parent.parent
ROOT = pathlib.Path(__file__).resolve().parents[3]   # tools/workflow/tests/ -> workstation root
sys.path.insert(0, str(HERE))
import queue_core as qc  # noqa: E402

PROJECT = "barcode-scanner-ms7a37"
G1_SKELETONS = [
    "projects/barcode-scanner-ms7a37/01_research/drafts/g1_part_selection_v0.1_20261221.md",
    "projects/barcode-scanner-ms7a37/02_schematic/drafts/g1_circuit_architecture_v0.1_20261221.md",
]


@pytest.fixture(scope="module")
def req(monkeypatch_module):
    """The G1 request, as if G1 were still open.

    2026-12-23 02:08: G1 is approved, and build_gate_request refuses to
    build a request for an approved gate (that guard is right - an
    approved gate must not be started again). The mechanism under test
    is the prompt, the produces paths and the timeout, so the gate row
    is simulated as "待批准".
    """
    monkeypatch_module.setattr(qc, "read_gate_rows", lambda p: {
        "G0": {"name": "需求", "status": "已批准", "pending": ""},
        "G1": {"name": "選型", "status": "待批准", "pending": ""},
    })
    return qc.build_gate_request(PROJECT, "G1")


@pytest.fixture(scope="module")
def monkeypatch_module():
    from _pytest.monkeypatch import MonkeyPatch
    mp = MonkeyPatch()
    yield mp
    mp.undo()


def test_the_request_targets_the_two_skeletons_that_exist(req):
    """Not a new file name - the file QA actually judged.

    2026-12-26 (owner): G1 also hands over the first BOM (bom_g1_*.csv),
    appended after the two documents.
    """
    prods = req["stages"][0]["produces"]
    assert prods[:2] == G1_SKELETONS
    assert len(prods) == 3 and "/01_research/drafts/bom_g1_" in prods[2] and prods[2].endswith(".csv")


def test_the_baton_is_told_to_transcribe_not_to_research(req):
    w = req["stages"][0]["work_prompt"]
    assert "轉寫" in w
    assert "07_G1-work-5.output.txt" in w, "沒指向上一輪已完成的查證成果"
    assert "先寫檔" in w, "沒有要求先寫檔再查"


def test_the_baton_is_told_to_use_write_file(req):
    """Patching a skeleton line by line is what it did before."""
    w = req["stages"][0]["work_prompt"]
    assert "write_file" in w
    assert "不要小修小補" in w


def test_the_baton_knows_the_owner_already_ruled_on_max17048(req):
    w = req["stages"][0]["work_prompt"]
    assert "D-024" in w
    assert "TDFN-EP" in w


def test_the_stage_gets_a_longer_timeout(req):
    assert req["stages"][0].get("timeout") == 3600


def test_starting_the_gate_rebuilds_the_request(tmp_path, monkeypatch):
    """2026-12-22: an existing request file was reused as-is, so the
    fixed prompt could never have reached the agent."""
    req_dir = tmp_path / "requests"
    req_dir.mkdir()
    rid = f"gate-{PROJECT}-g1"
    old = req_dir / f"{rid}.json"
    old.write_text(json.dumps({"name": rid, "stale": True}), encoding="utf-8")
    monkeypatch.setattr(qc, "REQUESTS_DIR", req_dir)
    monkeypatch.setattr(qc, "STATE_DIR", tmp_path)
    started = {}

    def fake_run(name):
        started["name"] = name
        return "ok"

    monkeypatch.setattr(qc, "run_queue", fake_run)
    monkeypatch.setattr(qc, "read_gate_rows", lambda p: {
        "G0": {"name": "需求", "status": "已批准", "pending": ""},
        "G1": {"name": "選型", "status": "待批准", "pending": ""},
    })
    out = qc.start_gate(PROJECT, "G1")
    assert "stale" not in old.read_text(encoding="utf-8"), "舊 request 沒被重建"
    assert started.get("name") == f"gate-{PROJECT}-g1"


def test_the_two_deliverables_are_written():
    """2026-12-22 18:19 / 18:23 - the rd agent wrote both of them.

    They were skeletons until then. The PM must not write them - the
    rd agent does, with the real data.
    """
    for rel in G1_SKELETONS:
        p = ROOT / rel
        if not p.exists():
            continue
        body = p.read_text(encoding="utf-8")
        assert not qc.is_skeleton_document(body), f"{rel} 還是骨架"
        assert p.stat().st_size > 20000, f"{rel} 長度不像寫完的交付物"
