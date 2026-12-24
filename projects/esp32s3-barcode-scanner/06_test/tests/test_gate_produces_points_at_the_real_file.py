"""A gate's produces must point at the files the role actually writes.

2026-12-23 01:55. G2's deliverable is defined as
"02_schematic/schematic_v0.1_<date>.md", but the rd role writes its
drafts into "02_schematic/drafts/", so the runner saw "no output".

2026-12-23 09:50. A second thing was wrong, and it was worse. The
review pack (reviews/gate_review_G2_*.md) was in G2's produces, and
relay_queue.py hands the whole produces list to the WORK baton
(line 1020). So the rd role was told to write the PM's review pack,
and the runner failed the work baton when it was missing - which is
exactly what happened: G2-work-2 failed with "no output: .../reviews/
gate_review_G2_v0.1_20261223.md".

The rule the deliverables table has to follow:

  - a gate whose owner is NOT the PM must not have the review pack in
    its produces. The PM writes the review pack in the review baton.
  - the review pack path must still be a project-relative path that
    gate_approve.py can find for the gates the PM owns (G0, G6).
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import queue_core as qc  # noqa: E402

PROJECT = "barcode-scanner-ms7a37"


def test_the_review_pack_is_not_handed_to_the_work_role():
    """Only the gates the PM owns may have the review pack in produces."""
    for gate, defs in qc.GATE_DELIVERABLES.items():
        owner = qc.GATE_TABLE[gate][1]
        has_pack = any(d[0].startswith("reviews") for d in defs)
        if owner == "ms7a37-pm":
            assert has_pack, f"{gate} 的 owner 是 PM，審核包要在 produces 裡"
        else:
            assert not has_pack, (
                f"{gate} 的 owner 是 {owner}，審核包不該在 produces 裡"
                f"（work 棒會被要求寫 PM 的審核包）")


def test_every_produces_path_is_project_relative():
    """gate_approve.py resolves evidence as project-relative paths."""
    for gate, defs in qc.GATE_DELIVERABLES.items():
        for folder, stem, label in defs:
            assert not folder.startswith("/"), f"{gate} 的路徑要是專案內相對路徑"
            assert not ".." in folder, f"{gate} 的路徑不可含 .."


def test_the_readback_file_is_a_deliverable_of_its_own():
    """The netlist read-back is the proof that the drawing was checked."""
    stems = [d[1] for d in qc.GATE_DELIVERABLES["G2"]]
    assert "g2_readback_all_pins" in stems, \
        "G2 的 produces 要有 EasyEDA 讀回網表與 ERC 結果"


def test_the_produces_point_at_the_files_that_exist(tmp_path, monkeypatch):
    """The path has to match where the role writes the file."""
    proj = tmp_path / "projects" / PROJECT
    for folder in ("02_schematic/drafts",):
        (proj / folder).mkdir(parents=True, exist_ok=True)
    (proj / "02_schematic/drafts" / "schematic_v0.1_20261223.md").write_text(
        "x", encoding="utf-8")
    monkeypatch.setattr(qc, "ROOT", tmp_path)
    monkeypatch.setattr(qc, "read_gate_rows", lambda p: {
        "G0": {"name": "需求", "status": "已批准", "pending": ""},
        "G1": {"name": "選型", "status": "已批准", "pending": ""},
        "G2": {"name": "原理圖", "status": "待批准", "pending": ""},
    })
    req = qc.build_gate_request(PROJECT, "G2")
    prods = req["stages"][0]["produces"]
    assert prods[0].endswith("02_schematic/drafts/schematic_v0.1_20261223.md"), \
        f"produces 必須指向 drafts/ 底下實際存在的檔：{prods}"
