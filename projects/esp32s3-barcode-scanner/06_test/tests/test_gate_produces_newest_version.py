"""The gate request must judge the NEWEST version of a deliverable.

2026-12-23 (owner): "G2 到底是已批准還是沒有？" - while answering that I
found a real defect. build_gate_request() only looked for "_v0.1_" files,
so the corrected "_v0.2_" draft (the single-inductor read-back that
replaced the double-inductor one, per D-028) was ignored and the G2 gate
request pointed at the SUPERSEDED read-back. Approving G2 on that basis
would approve a circuit that was thrown away.

The rule: the newest version of a stem on disk is the one the gate has
to judge.
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import queue_core as qc  # noqa: E402

PROJECT = "barcode-scanner-ms7a37"


def test_the_newest_readback_is_the_single_inductor_one():
    p = qc._newest_versioned_draft(PROJECT, "02_schematic/drafts",
                                   "g2_readback_all_pins")
    assert p, "找不到讀回檔"
    assert p.endswith("g2_readback_all_pins_v0.2_20261223.md"), \
        f"G2 必須審 v0.2（單電感），不是 {p}"


def test_the_newest_schematic_is_found_in_the_drafts_folder():
    p = qc._newest_versioned_draft(PROJECT, "02_schematic/drafts", "schematic")
    assert p.endswith("02_schematic/drafts/schematic_v0.1_20261223.md"), p


def test_the_gate_request_points_at_the_newest_versions():
    """The whole point: the G2 request must not name a superseded file."""
    req = qc.build_gate_request(PROJECT, "G2")
    prods = req["stages"][0]["produces"]
    assert any(p.endswith("g2_readback_all_pins_v0.2_20261223.md")
               for p in prods), f"G2 產出指向舊版讀回檔：{prods}"
    assert not any(p.endswith("g2_readback_all_pins_v0.1_20261223.md")
                   for p in prods), f"G2 產出仍指向被取代的 v0.1：{prods}"


def test_a_missing_stem_falls_back_to_empty():
    assert qc._newest_versioned_draft(PROJECT, "02_schematic", "no_such_stem") == ""
