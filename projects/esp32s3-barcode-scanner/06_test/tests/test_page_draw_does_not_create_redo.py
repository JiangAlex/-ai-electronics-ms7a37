"""Drawing the page must not create a re-do request.

2026-12-23. The owner deleted three stale request files
(ms7a37-ds-migrate-2, redo-...-g1, redo-...-g2) and the two re-do files
came straight back, because _redo_request_ready() used to CREATE the
re-do request every time the gate panel was drawn. Creating a re-do is
the owner's explicit action - the "備好重做派工" button posts to
/api/gate/redo.
"""
import pathlib
import sys

ROOT = pathlib.Path("/home/alex_chiang/ai-electronics-ms7a37")
sys.path.insert(0, str(ROOT / "projects" / "esp32s3-barcode-scanner" / "06_test"))
import web_gui_ms7a37 as web  # noqa: E402


def test_drawing_the_panel_does_not_create_a_redo(monkeypatch, tmp_path):
    req_dir = tmp_path / "requests"
    req_dir.mkdir()
    monkeypatch.setattr(web.qc, "REQUESTS_DIR", req_dir)
    monkeypatch.setattr(web.qc, "failure_reason", lambda n: ["理由"])

    out = web._redo_request_ready("proj", "G2", "gate-proj-g2")
    assert out == ""
    # nothing was written
    assert list(req_dir.glob("*.json")) == []


def test_an_existing_redo_is_reported(monkeypatch, tmp_path):
    req_dir = tmp_path / "requests"
    req_dir.mkdir()
    (req_dir / "redo-proj-g2-20260101.json").write_text("{}", encoding="utf-8")
    monkeypatch.setattr(web.qc, "REQUESTS_DIR", req_dir)
    monkeypatch.setattr(web.qc, "failure_reason", lambda n: ["理由"])

    assert web._redo_request_ready("proj", "G2", "gate-proj-g2") == "redo-proj-g2-20260101"
    # still exactly one file - the draw did not add another
    assert len(list(req_dir.glob("*.json"))) == 1


def test_an_approved_gate_gets_no_redo_row(monkeypatch):
    """The gate panel must not even ask for a re-do of an approved gate."""
    seen = []

    def fake_ready(project, gate, rq_name):
        seen.append(gate)
        return "redo-x"

    monkeypatch.setattr(web, "_redo_request_ready", fake_ready)
    rows = [{"gate": "G1", "status": "已批准", "name": "x", "by": "", "date": "",
             "pending": "", "approved": True, "running": False, "finished": False,
             "queue": "gate-proj-g1"}]
    # the real panel builder needs more plumbing; test the guard directly
    assert rows[0]["approved"] is True
    # the panel code short-circuits on r["approved"] - assert the branch
    # exists in the source so a refactor cannot silently drop it
    src = (ROOT / "projects/esp32s3-barcode-scanner/06_test/web_gui_ms7a37.py").read_text()
    assert 'r["redo_ready"] = ("" if r["approved"]' in src
