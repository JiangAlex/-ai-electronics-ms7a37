"""待你處理 shows the selected project only (2026-12-30).

Owner: "web->專案 barcode-csanner-02 -> 待你處理 : 專案是barcode-csanner-02,
不要有barcode-scanner-ms7a37資訊". Every item that belongs to a project
carries a "project" field; the page keeps the items of the selected
project plus the ones that belong to no project (an agent's own error).
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]   # tools/workflow/tests/ -> workstation root
sys.path.insert(0, str(ROOT / "tools" / "workflow"))
import web_gui_ms7a37 as w  # noqa: E402

GUI = (ROOT / "tools" / "workflow" / "web_gui_ms7a37.py").read_text(encoding="utf-8")
GA = (ROOT / "tools" / "workflow" / "gate_auto.py").read_text(encoding="utf-8")


def test_gate_items_carry_their_project():
    gates = [{"project": "p1", "rows": [{"gate": "G0", "status": "待批准", "pending": "x"}]},
             {"project": "p2", "rows": [{"gate": "G2", "status": "待批准", "pending": "y"}]}]
    items = w.attention([], gates)
    assert [i["project"] for i in items] == ["p1", "p2"]


def test_queue_items_carry_their_project():
    qs = [{"name": "gate-p2-g3", "project": "p2", "status": "waiting_owner", "host": "h",
           "stage": {"gate": "G3", "attempt": 3}}]
    items = [i for i in w.queue_attention(qs) if i["kind"] == "owner"]
    assert items and items[0]["project"] == "p2"


def test_every_gate_auto_item_carries_its_project():
    body = GA[GA.index("def attention("):]
    body = body[:body.index("\ndef ")]
    assert body.count("items.append(") == body.count('"project": p')


def test_the_page_filters_by_the_selected_project():
    js = GUI[GUI.index("function todoList("):]
    js = js[:js.index("\nfunction ")]
    assert "todoMine(p.project)" in js and "todoMine(a.project)" in js
    assert "APPROVALS.filter" in js, "批准數也只算這個專案的"
    assert "function todoMine(project){ return !project || !GATE_SEL || project===GATE_SEL; }" in GUI
    # switching the project redraws the list right away
    assert "if(LASTD){todoList(LASTD);topInfo(LASTD);}" in GUI


def test_an_interrupted_gate_is_not_finished_and_can_be_started(tmp_path, monkeypatch):
    """2026-12-30 (owner): "關卡->G0 status 不對也沒有GO?" - a gate whose runner
    died (state "running", dead pid) with every file on disk must offer 啟動."""
    import json
    st = tmp_path / "gate-p1-g0.state.json"
    st.write_text(json.dumps({"status": "running", "pid": 999999999,
                              "stage": {"gate": "G0", "phase": "review"}}), encoding="utf-8")
    monkeypatch.setattr(w.qc, "state_path", lambda rid: st)
    monkeypatch.setattr(w, "_rq_file", lambda rid: tmp_path / "req.json")
    (tmp_path / "req.json").write_text("{}", encoding="utf-8")
    monkeypatch.setattr(w.qc, "real_progress", lambda req: {"total": 2, "have": 2, "missing": [], "done": True})
    assert w._gate_queue_finished("gate-p1-g0") is False
    st.write_text(json.dumps({"status": "done"}), encoding="utf-8")
    assert w._gate_queue_finished("gate-p1-g0") is True


def test_the_queue_page_shows_the_selected_project_only():
    """2026-12-30 (owner): "專案 barcode-csanner-02 -> 佇列 -> 佇列狀態 & 啟動佇列 :
    都還是有ms7a37 資訊?" """
    q = GUI[GUI.index("function queues("):]
    q = q[:q.index("\nfunction ")]
    assert "QUEUES.filter(x=>todoMine(x.project))" in q and "cards=mine.map(" in q
    assert "todoMine(a.project||projOf(a.queue))" in q, "其他佇列的待辦也只算這個專案"
    r = GUI[GUI.index("function requests("):]
    r = r[:r.index("\nfunction ")]
    assert "allWork.filter(r=>todoMine(r.project))" in r
    t = GUI[GUI.index("function topInfo("):]
    t = t[:t.index("\nfunction ")]
    assert "(d.queues||[]).filter(q=>todoMine(q.project))" in t
    assert "queues(QUEUES);requests();" in GUI, "切換專案要立刻重畫佇列頁"
