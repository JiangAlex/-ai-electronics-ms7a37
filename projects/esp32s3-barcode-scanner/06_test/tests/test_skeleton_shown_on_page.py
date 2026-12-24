"""The page has to say "this is a skeleton", not "2 / 2".

2026-12-22 (owner): the two G1 deliverables are on disk and every one
of their sections says "（骨架，待補）". The page counted them as two
finished outputs. It has to name them.
"""
import re
import sys
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
WEB = ROOT / "projects" / "esp32s3-barcode-scanner" / "06_test" / "web_gui_ms7a37.py"
sys.path.insert(0, str(ROOT / "projects" / "esp32s3-barcode-scanner" / "06_test"))
import queue_core as qc  # noqa: E402

HTML = WEB.read_text(encoding="utf-8")


def test_the_page_says_a_skeleton_is_not_a_deliverable():
    assert "骨架（不算完成）" in HTML


def test_the_queue_card_shows_it_too():
    # the queue card (佇列狀態) and the request card (啟動佇列) both
    assert HTML.count("骨架（不算完成）") >= 2


def test_the_backend_reports_which_files_are_skeletons():
    """2026-12-22 18:23 - the rd agent wrote both files, so neither is
    a skeleton any more. The mechanism is still checked with a fixture
    below."""
    req = {"name": "gate-barcode-scanner-ms7a37-g1",
           "project": "barcode-scanner-ms7a37",
           "stages": [{"gate": "G1", "owner_profile": "ms7a37-rd",
                       "produces": [
                           "projects/barcode-scanner-ms7a37/01_research/drafts/"
                           "g1_part_selection_v0.1_20261221.md",
                           "projects/barcode-scanner-ms7a37/02_schematic/drafts/"
                           "g1_circuit_architecture_v0.1_20261221.md"]}]}
    d = qc.describe_request(req)
    assert "g1_part_selection_v0.1_20261221.md" not in d["skeleton"]
    assert "g1_circuit_architecture_v0.1_20261221.md" not in d["skeleton"]


G1_REQ = {"name": "gate-barcode-scanner-ms7a37-g1",
           "project": "barcode-scanner-ms7a37",
           "stages": [{"gate": "G1", "owner_profile": "ms7a37-rd",
                       "produces": [
                           "projects/barcode-scanner-ms7a37/01_research/drafts/"
                           "g1_part_selection_v0.1_20261221.md",
                           "projects/barcode-scanner-ms7a37/02_schematic/drafts/"
                           "g1_circuit_architecture_v0.1_20261221.md"]}]}


def test_a_skeleton_is_not_counted_as_done(tmp_path, monkeypatch):
    """The G1 queue may not look finished - checked with a fixture now
    that the real files are written."""
    monkeypatch.setattr(qc, "ROOT", tmp_path)
    skel = tmp_path / "skeleton.md"
    skel.write_text("## 1. A（骨架，待補）\n## 2. B（骨架，待補）\n", encoding="utf-8")
    req = {"stages": [{"gate": "G1", "owner_profile": "ms7a37-rd",
                       "produces": [str(skel)]}]}
    prog = qc.real_progress(req)
    assert prog["have"] == 0
    assert prog["done"] is False


def test_the_written_g1_files_are_counted_as_deliverables():
    """2026-12-22: both files are written and real."""
    prog = qc.real_progress(G1_REQ)
    assert prog["have"] == 2
    assert prog["done"] is True


def test_the_gate_is_not_shown_as_approved_because_of_skeletons():
    """A gate must not read as done while its QA baton is still running.

    2026-12-22 22:42: the owner started G1 again; only the QA baton
    re-runs, because the work baton had already written both files.
    The deliverables are on disk, so the output count says 2/2 - but
    the gate is NOT approved, and the page must not show it as done
    while the QA verdict is still missing.
    """
    state = qc.STATE_DIR / "gate-barcode-scanner-ms7a37-g1.state.json"
    if not state.exists():
        return
    import json
    st = json.loads(state.read_text(encoding="utf-8"))
    if st.get("status") in ("running", "waiting_approval", "waiting_owner",
                             "waiting_answer"):
        assert qc.classify_request("gate-barcode-scanner-ms7a37-g1",
                                    G1_REQ) != "done", \
            "QA 還在跑，交付物齊了也不能顯示 done"
        return
    # the queue finished: then a failed QA must still not read as done
    if st.get("status") == "failed":
        assert qc.classify_request("gate-barcode-scanner-ms7a37-g1",
                                    G1_REQ) == "failed"


def test_the_web_gui_has_no_inline_handler():
    """The CSP forbids inline handlers."""
    # only real attributes count, not the word in a comment
    for m in re.finditer(r'["\']\s*(on(?:click|change|input|submit|load))\s*=', HTML):
        raise AssertionError(f"inline handler: {m.group(1)}")
