"""2026-12-23 (owner): 「什麼是用不到的過時的佇列，什麼是需要正確的佇列，
為什麼都沒刪除，這樣資訊很亂」.

The requests are not deleted - they are the audit trail. They are put in
three buckets instead, and the page shows the bucket:

  active     - still to do, or worth running again
  completed  - finished and accepted
  archived   - superseded / not real work: no start button, kept on disk
"""
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
ROOT = HERE.parent.parent   # tools/workflow -> workstation root
sys.path.insert(0, str(HERE))

import queue_core as qc  # noqa: E402


def test_buckets_are_three_and_known():
    for kind in ("never", "done", "failed", "stale", "running"):
        b = qc.request_bucket("x", kind, False, "")
        assert b in ("active", "completed", "archived"), (kind, b)


def test_archived_reason_wins_over_everything():
    assert qc.request_bucket("x", "done", True, "已被取代") == "archived"
    assert qc.request_bucket("x", "never", False, "已被取代") == "archived"


def test_done_is_completed():
    assert qc.request_bucket("x", "done", True, "") == "completed"


def test_failed_and_stale_are_active():
    # a failed run is still worth rerunning, so it stays in the active list
    assert qc.request_bucket("x", "failed", False, "") == "active"
    assert qc.request_bucket("x", "stale", False, "") == "active"
    assert qc.request_bucket("x", "never", False, "") == "active"


def test_running_is_active():
    assert qc.request_bucket("x", "running", False, "") == "active"


def test_archive_entries_reads_project_file():
    ent = qc.archive_entries()
    assert "ms7a37-g2-z1-1a" in ent
    assert ent["ms7a37-g2-z1-1a"].strip()


def test_real_requests_are_bucketed():
    rows = {d["id"]: d for d in qc.describe_requests()}
    # the G2 finish request is the only thing left to start
    assert rows["gate-barcode-scanner-ms7a37-g2"]["bucket"] == "active"
    # the eight-page work is done and QA-passed
    for rid in ("ms7a37-g2-z1-1a-fix2", "ms7a37-g2-z2-1b", "ms7a37-g2-z3z4-2",
                "ms7a37-g2-z5z6-3", "ms7a37-g2-z7p1-4"):
        assert rows[rid]["bucket"] == "completed", rid
    # the superseded ones are archived, not offered for a rerun
    for rid in ("ms7a37-g2-z1-1a", "ms7a37-g2-z1-1a-fix", "ms7a37-lib-split-1"):
        assert rows[rid]["bucket"] == "archived", rid


def test_archived_request_has_no_start_button():
    """The page only renders a 啟動 button for the active bucket."""
    rows = {d["id"]: d for d in qc.describe_requests()}
    assert rows["ms7a37-g2-z1-1a"]["archived_reason"]
    assert rows["ms7a37-g2-z1-1a"]["bucket"] != "active"


def test_gate_request_of_approved_gate_is_completed():
    """G1 is approved, so its gate queue is finished work, not pending."""
    rows = {d["id"]: d for d in qc.describe_requests()}
    assert rows["gate-barcode-scanner-ms7a37-g1"]["bucket"] == "completed"


def test_archive_file_is_valid_json():
    p = ROOT / "projects" / "barcode-scanner-ms7a37" / "logs" / "queue_archive.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    assert d["archived"]
    for a in d["archived"]:
        assert a["id"] and a["reason"]
