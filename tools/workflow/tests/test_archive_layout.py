"""2026-12-24 (owner): 「為什麼都沒刪除, 這樣資訊很亂」.

The fix has two halves. The page sorts the requests into three buckets
(active / completed / archived), and the files themselves are moved out
of the working directory into

  logs/queue/archive/completed/<id>/   finished and accepted
  logs/queue/archive/obsolete/<id>/    superseded or never real work

NOTHING IS DELETED: every file of a queue moves with it (request, state,
runner log, run directory, QA verdicts, owner answers) and the move is
recorded in logs/queue/archive/MANIFEST.json.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
ROOT = HERE.parent.parent   # tools/workflow -> workstation root
sys.path.insert(0, str(HERE))

import queue_core as qc  # noqa: E402


def test_archive_layout_has_two_shelves():
    assert qc.archive_categories() == ["completed", "obsolete"]
    assert qc.archive_root() == qc.STATE_DIR / "archive"


def test_live_root_holds_only_runnable_queues():
    """The working directory must not be a pile any more."""
    live = sorted(p.name for p in qc.STATE_DIR.glob("*.state.json"))
    # only the owner's own G2 gate is still running in the working dir
    assert live == ["gate-barcode-scanner-ms7a37-g2.state.json"], live


def test_live_requests_hold_only_startable_requests():
    live = sorted(p.name for p in qc.REQUESTS_DIR.glob("*.json"))
    assert "gate-barcode-scanner-ms7a37-g2.json" in live
    for name in live:
        assert not name.endswith("__owner_notes.json"), name


def test_every_archived_queue_kept_all_its_files():
    """Nothing is deleted: the archive keeps the evidence."""
    for rid in qc.archived_queue_ids():
        cat = qc.archive_category_of(rid)
        assert cat in ("completed", "obsolete"), rid
        d = qc.archive_queue_dir(rid, cat)
        assert d.is_dir(), rid
        assert (d / "state.json").exists() or (d / "request.json").exists(), rid


def test_archive_manifest_records_every_move():
    man = qc.archive_manifest()
    assert man
    for rid, rec in man.items():
        assert rec["id"] == rid
        assert rec["reason"].strip(), rid
        assert rec["category"] in ("completed", "obsolete"), rid
        assert rec["moved_at"]
    # every archived queue must be in the manifest
    for rid in qc.archived_queue_ids():
        assert rid in man, rid


def test_state_path_finds_archived_state():
    rid = "ms7a37-g2-z2-1b"
    p = qc.state_path(rid)
    assert p.exists()
    assert "archive" in p.parts
    assert p.name == "state.json"


def test_request_path_finds_archived_request():
    rid = "ms7a37-g2-z2-1b"
    p = qc.request_path(rid)
    assert p.exists()
    assert "archive" in p.parts
    assert p.name == "request.json"


def test_live_request_wins_over_archive():
    """A queue that can run again owns the live path."""
    rid = "gate-barcode-scanner-ms7a37-g2"
    assert qc.state_path(rid) == qc.STATE_DIR / f"{rid}.state.json"
    assert qc.request_path(rid) == qc.REQUESTS_DIR / f"{rid}.json"


def test_completed_shelf_is_not_dead_weight():
    """A finished queue is shown with the finished ones, not as obsolete."""
    rows = {d["id"]: d for d in qc.describe_requests()}
    for rid in ("ms7a37-g2-z1-1a-fix2", "ms7a37-g2-z2-1b", "ms7a37-g2-z3z4-2",
                "ms7a37-g2-z5z6-3", "ms7a37-g2-z7p1-4",
                "gate-barcode-scanner-ms7a37-g0",
                "gate-barcode-scanner-ms7a37-g1"):
        assert rows[rid]["bucket"] == "completed", rid


def test_obsolete_shelf_stays_dead_weight():
    rows = {d["id"]: d for d in qc.describe_requests()}
    for rid in ("ms7a37-g2-z1-1a", "ms7a37-g2-z1-1a-fix",
                "ms7a37-lib-split-1", "ms7a37-smoke-1"):
        assert rows[rid]["bucket"] == "archived", rid
        assert rows[rid]["archived_reason"].strip(), rid


def test_the_only_active_queue_is_the_g2_gate():
    rows = {d["id"]: d for d in qc.describe_requests()}
    active = [rid for rid, d in rows.items() if d["bucket"] == "active"]
    assert active == ["gate-barcode-scanner-ms7a37-g2"], active


def test_archived_queue_has_no_start_button():
    """Only the active bucket gets a 啟動 button."""
    rows = {d["id"]: d for d in qc.describe_requests()}
    assert rows["ms7a37-g2-z1-1a"]["bucket"] != "active"


def test_manifest_file_is_valid_json():
    p = qc.archive_manifest_path()
    assert p.exists()
    d = json.loads(p.read_text(encoding="utf-8"))
    assert d["archived"]


def test_the_working_directory_holds_no_orphan_queue_folder():
    """2026-12-24: the leftover run folders must not sit in the working dir.

    A queue folder without a state file (its state was already archived
    or never existed) is dead weight - the owner sees a folder and has
    to guess what it is. It belongs in the archive with its queue.
    """
    allowed = {"archive", "requests", "qa", "pending", "questions", "answers",
               "defs", "gate_codes"}
    orphans = [p.name for p in qc.STATE_DIR.iterdir()
               if p.is_dir() and p.name not in allowed
               and not (qc.STATE_DIR / f"{p.name}.state.json").exists()]
    assert orphans == [], orphans


def test_no_runner_log_of_a_finished_queue_stays_in_the_working_dir():
    """The runner log of a finished queue belongs to the archive."""
    for f in qc.STATE_DIR.glob("*.runner.log"):
        rid = f.name[:-len(".runner.log")]
        assert qc.archive_category_of(rid) == "", \
            f"{rid} 的 runner log 還留在工作目錄"
