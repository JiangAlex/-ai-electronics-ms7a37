"""A redo request whose gate is already approved must not be listed.

2026-12-23. The owner pressed the wrong button in "啟動佇列" because the
list showed a redo request for G1, which had been approved two hours
earlier. The redo request is a dead button: propose_redo_dispatch()
already refuses to create one for an approved gate, but the file it
wrote earlier stayed in the list forever.
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]   # tools/workflow/tests/ -> workstation root
sys.path.insert(0, str(ROOT / "tools" / "workflow"))
import queue_core as qc  # noqa: E402


def _req(name, project):
    return {"name": name, "project": project, "batons": [
        {"id": "b1", "profile": "ms7a37-rd", "prompt": "p", "produces": ["x.md"]}]}


def test_redo_for_an_approved_gate_is_recognised(monkeypatch):
    monkeypatch.setattr(qc, "read_gate_rows", lambda p: {
        "G1": {"status": "已批准", "gate": "G1"},
        "G2": {"status": "待批准", "gate": "G2"},
    })
    assert qc._redo_for_approved_gate(
        _req("redo-barcode-scanner-ms7a37-g1-20261223", "barcode-scanner-ms7a37")) is True
    assert qc._redo_for_approved_gate(
        _req("redo-barcode-scanner-ms7a37-g2-20261223", "barcode-scanner-ms7a37")) is False


def test_a_gate_request_is_never_treated_as_a_redo(monkeypatch):
    monkeypatch.setattr(qc, "read_gate_rows", lambda p: {
        "G1": {"status": "已批准", "gate": "G1"}})
    assert qc._redo_for_approved_gate(
        _req("gate-barcode-scanner-ms7a37-g1", "barcode-scanner-ms7a37")) is False


def test_an_approved_gate_keeps_its_redo_out_of_the_list(monkeypatch, tmp_path):
    req_dir = tmp_path / "requests"
    req_dir.mkdir()
    (req_dir / "redo-proj-g1-20260101.json").write_text(
        json.dumps(_req("redo-proj-g1-20260101", "proj")), encoding="utf-8")
    (req_dir / "redo-proj-g2-20260101.json").write_text(
        json.dumps(_req("redo-proj-g2-20260101", "proj")), encoding="utf-8")
    (req_dir / "gate-proj-g1.json").write_text(
        json.dumps(_req("gate-proj-g1", "proj")), encoding="utf-8")
    monkeypatch.setattr(qc, "STATE_DIR", tmp_path)
    monkeypatch.setattr(qc, "read_gate_rows", lambda p: {
        "G1": {"status": "已批准", "gate": "G1"},
        "G2": {"status": "待批准", "gate": "G2"},
    })
    ids = [d["id"] for d in qc.describe_requests()]
    assert "redo-proj-g1-20260101" not in ids
    assert "redo-proj-g2-20260101" in ids
    assert "gate-proj-g1" in ids
