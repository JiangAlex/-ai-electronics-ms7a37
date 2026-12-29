"""G2-G4 run by themselves (2026-12-30, Redmine #164).

Owner: "G0~G1收集足夠資料，G2~G4要可以自動完成各自的關卡，不需要 下一步 or
繼續 回應PM". Decisions: 1.a mid-gate question stops and asks; 2.b after
MAX_RETURNS the PM writes a fix and the gate gets ONE more try; 3 the
pre-decision checklist is answered before G1; 4 always on.

Every test runs in a sandbox workstation (tmp_path). start_gate / run_queue
are replaced by recorders, so no agent is ever launched, and the last test
checks that the real logs/queue and the real projects were not touched.
"""
from __future__ import annotations

import fcntl
import json
import os
import shutil
import sys
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]   # tools/workflow/tests/ -> workstation root
sys.path.insert(0, str(ROOT / "tools" / "workflow"))
import gate_auto  # noqa: E402
import predecisions as pdec  # noqa: E402
import queue_core as qc  # noqa: E402

GUI_SRC = (ROOT / "tools" / "workflow" / "web_gui_ms7a37.py").read_text(encoding="utf-8")
DELEGATE = "交給團隊決定（之後不再問我）"


def _real_fingerprint() -> dict:
    out = {}
    for base in (ROOT / "logs" / "queue", ROOT / "projects"):
        for p in base.rglob("*"):
            if p.is_file() and "/archive/" not in str(p) and "__pycache__" not in str(p):
                try:
                    out[str(p)] = p.stat().st_mtime_ns
                except OSError:
                    pass
    return out


_REAL_BEFORE = _real_fingerprint()


# ------------------------------------------------------------------ sandbox

class Calls:
    def __init__(self):
        self.start, self.run = [], []


@pytest.fixture
def ws(tmp_path, monkeypatch):
    root = tmp_path / "ws"
    proj = root / "projects" / "p1"
    shutil.copytree(ROOT / "projects" / "PROJECT_TEMPLATE", proj)
    cfg = json.loads((proj / "workflow.json").read_text(encoding="utf-8"))
    cfg["project"] = "p1"
    (proj / "workflow.json").write_text(json.dumps(cfg), encoding="utf-8")
    state = root / "logs" / "queue"
    for d in ("requests", "questions", "answers"):
        (state / d).mkdir(parents=True)
    monkeypatch.setattr(qc, "ROOT", root)
    monkeypatch.setattr(qc, "STATE_DIR", state)
    monkeypatch.setattr(qc, "REQUESTS_DIR", state / "requests")
    monkeypatch.setattr(qc, "QUESTIONS_DIR", state / "questions")
    monkeypatch.setattr(qc, "ANSWERS_DIR", state / "answers")
    calls = Calls()

    def fake_start(project, gate):
        calls.start.append((project, gate))
        return f"佇列 gate-{project}-{gate}：（測試，未啟動）".lower()

    def fake_run(rid):
        calls.run.append(rid)
        return f"佇列 {rid}：（測試，未啟動）"

    monkeypatch.setattr(qc, "start_gate", fake_start)
    monkeypatch.setattr(qc, "run_queue", fake_run)
    return root, proj, calls


def set_gate(proj: Path, gate: str, status: str, date: str = "2026-12-30"):
    f = proj / "GATES.md"
    lines = f.read_text(encoding="utf-8").splitlines()
    for i, ln in enumerate(lines):
        if ln.startswith(f"| {gate} |"):
            cells = [c.strip() for c in ln.strip().strip("|").split("|")]
            cells[3] = status
            cells[4] = "PM（test）" if status == "已批准" else ""
            cells[5] = date if status == "已批准" else ""
            lines[i] = "| " + " | ".join(cells) + " |"
    f.write_text("\n".join(lines) + "\n", encoding="utf-8")


def approve_upto(proj: Path, last: str):
    for g in qc.GATE_TABLE_ORDER[:qc.GATE_TABLE_ORDER.index(last) + 1]:
        set_gate(proj, g, "已批准")


def write_state(root: Path, name: str, **st):
    base = {"name": name, "mode": "stages", "status": "running", "pid": None,
            "stage": {"idx": 0, "phase": "work", "attempt": 0, "reviews": []}, "batons": []}
    base.update(st)
    (root / "logs" / "queue" / f"{name}.state.json").write_text(json.dumps(base, ensure_ascii=False),
                                                                  encoding="utf-8")


def read_state(root: Path, name: str) -> dict:
    return json.loads((root / "logs" / "queue" / f"{name}.state.json").read_text(encoding="utf-8"))


def answer_all(root: Path, project="p1"):
    ids = [it["id"] for it in pdec.checklist(root, project)["items"]]
    assert pdec.save(root, project, {i: DELEGATE for i in ids})[0] == 200


def stuck_qa(root, name, n=3):
    write_state(root, name, status="waiting_owner",
                stage={"idx": 0, "gate": "G3", "phase": "qa", "attempt": qc.MAX_RETURNS + 1,
                       "reviews": [{"n": i, "by": "QA", "result": "fail", "reasons": [f"第 {i} 次：§4 數值錯"],
                                    "report": f"/tmp/qa{i}.json"} for i in range(1, n + 1)]})


# ---------------------------------------------------------------- checklist

def test_the_shared_checklist_is_generic_and_seeded_from_the_real_questions():
    text = pdec.CHECKLIST.read_text(encoding="utf-8")
    cl = pdec.checklist(ROOT, "no-such-project")
    ids = [it["id"] for it in cl["items"]]
    assert len(ids) == len(set(ids))
    for it in cl["items"]:
        assert set(it["gates"]) <= set(qc.GATE_TABLE_ORDER), it
        assert it["group"] in cl["groups"], it
    # every owner question that stopped G3 (2) and G4 (6) is covered
    assert text.count("source: 實戰 G3 中途提問") >= 2, "G3 的 2 題沒有整理進清單"
    assert text.count("source: 實戰 G4 中途提問") >= 6, "G4 的 6 題沒有整理進清單"
    # no project name in the shared checklist (multi-project rule)
    for p in (ROOT / "projects").iterdir():
        if p.is_dir() and not p.name.startswith(("_", ".")) and p.name != "PROJECT_TEMPLATE":
            assert p.name not in text, p.name
    # the board / mechanical / manufacturing topics the plan named
    for key in ("board.layers", "board.copper", "board.size_limit", "board.mounting_holes",
                "mech.battery_position", "mech.buttons", "mech.ip_rating", "mech.enclosure_material",
                "mech.connector_openings", "mfg.fab", "mfg.assembly", "mfg.surface_finish"):
        assert key in ids, key
    # one project's own numbers must not become a shared rule
    for value in ("49.9", "69.0", "85–90.5", "16.100", "171"):
        assert value not in "".join(str(it["options"]) + it["text"] for it in cl["items"]), value


def test_save_merges_validates_and_clears_the_g1_blocker(ws):
    root, proj, _ = ws
    assert pdec.blocker(root, "p1", "G1").startswith("後段預先決定清單還有")
    assert pdec.blocker(root, "p1", "G2") is None
    code, msg = pdec.save(root, "p1", {"no.such": "x"})
    assert code == 400 and "no.such" in msg
    code, _ = pdec.save(root, "p1", {"board.layers": "4 層", "mfg.fab": ""})
    assert code == 200
    a = pdec.answers(root, "p1")
    assert a["board.layers"]["value"] == "4 層" and "mfg.fab" not in a
    assert pdec.save(root, "p1", {"board.layers": "x" * (pdec.MAX_VALUE_LEN + 1)})[0] == 400
    answer_all(root)
    assert pdec.blocker(root, "p1", "G1") is None
    assert pdec.answers(root, "p1")["board.layers"]["value"] == DELEGATE  # a later save changes it


def test_a_project_overrides_only_the_difference(ws):
    root, proj, _ = ws
    cfg = json.loads((proj / "workflow.json").read_text(encoding="utf-8"))
    cfg["predecisions"] = {"skip": ["mech.ip_rating"],
                           "extra": [{"id": "p1.antenna", "group": "board", "text": "天線型式", "gates": ["G3"]}]}
    (proj / "workflow.json").write_text(json.dumps(cfg, ensure_ascii=False), encoding="utf-8")
    ids = [it["id"] for it in pdec.checklist(root, "p1")["items"]]
    assert "mech.ip_rating" not in ids and "p1.antenna" in ids
    # another project is not affected
    other = root / "projects" / "p2"
    shutil.copytree(proj, other)
    (other / "workflow.json").write_text(json.dumps({"schema": 1, "project": "p2"}), encoding="utf-8")
    assert "mech.ip_rating" in [it["id"] for it in pdec.checklist(root, "p2")["items"]]


def test_the_prompts_carry_the_checklist(ws):
    root, proj, _ = ws
    pdec.save(root, "p1", {"board.layers": "4 層", "mech.button_positions": DELEGATE})
    g1 = pdec.prompt_text(root, "p1", "G1")
    assert "後段預先決定建議" in g1 and "老闆已答「4 層」" in g1 and "[mfg.fab]" in g1
    g3 = pdec.prompt_text(root, "p1", "G3")
    assert "board.layers" in g3 and "4 層" in g3
    assert "button_positions" not in g3          # that answer belongs to G4
    g4 = pdec.prompt_text(root, "p1", "G4")
    assert "老闆授權團隊決定" in g4
    assert "不要再為這些事停下來問老闆" in g4


def test_the_gate_request_carries_the_checklist_and_the_pm_fix(ws):
    root, proj, _ = ws
    approve_upto(proj, "G2")
    pdec.save(root, "p1", {"board.layers": "4 層"})
    rq = qc.build_gate_request("p1", "G3")
    work = rq["stages"][0]["work_prompt"]
    assert "board.layers" in work and "4 層" in work
    assert "PM 修正指示" not in work
    fix = proj / "logs" / "pm_fixes" / "G3_1.md"
    fix.parent.mkdir(parents=True)
    fix.write_text("結論：可以自行修正\n\n1. §4 改成 3.3 V\n" + "x" * 300, encoding="utf-8")
    qc.save_pm_fix_record("p1", "G3", {"rounds": [{"n": 1, "status": "applied",
                                                   "file": "projects/p1/logs/pm_fixes/G3_1.md"}]})
    work = qc.build_gate_request("p1", "G3")["stages"][0]["work_prompt"]
    assert "PM 修正指示" in work and "§4 改成 3.3 V" in work


def test_g1_cannot_be_approved_before_the_checklist_is_answered(ws, monkeypatch):
    root, proj, _ = ws
    import importlib.util
    spec = importlib.util.spec_from_file_location("gate_approve_t", ROOT / "tools" / "scripts" / "gate_approve.py")
    ga = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ga)
    monkeypatch.setattr(ga, "ROOT", root)
    monkeypatch.setattr(ga, "PROJECTS", root / "projects")
    set_gate(proj, "G0", "已批准")
    assert any("後段預先決定清單" in b for b in ga.gate_info("p1", "G1")["blockers"])
    assert not any("後段預先決定清單" in b for b in ga.gate_info("p1", "G2")["blockers"])
    answer_all(root)
    assert not any("後段預先決定清單" in b for b in ga.gate_info("p1", "G1")["blockers"])


# --------------------------------------------------------------- auto start

def test_the_next_gate_starts_once_after_an_approval(ws):
    root, proj, calls = ws
    approve_upto(proj, "G1")
    gate_auto.tick()
    assert calls.start == [("p1", "G2")]
    gate_auto.tick()
    assert calls.start == [("p1", "G2")], "同一次批准只能自動啟動一次"
    audit = qc._log_path(qc.AUDIT_FILE, qc._AUDIT_DEFAULT, "approvals_audit.jsonl")
    rows = [json.loads(x) for x in audit.read_text(encoding="utf-8").splitlines()]
    assert any(r.get("action") == "auto_start" and r.get("gate") == "G2" for r in rows)


def test_g5_and_g6_are_never_started(ws):
    root, proj, calls = ws
    approve_upto(proj, "G4")
    gate_auto.tick()
    approve_upto(proj, "G5")
    gate_auto.tick()
    assert calls.start == []


def test_nothing_starts_before_g1_is_approved(ws):
    root, proj, calls = ws
    set_gate(proj, "G0", "已批准")
    gate_auto.tick()
    assert calls.start == []


@pytest.mark.parametrize("status", ["running", "waiting_owner", "waiting_answer", "failed", "stopped"])
def test_a_gate_that_already_ran_is_not_started_again(ws, status):
    root, proj, calls = ws
    approve_upto(proj, "G2")
    write_state(root, "gate-p1-g3", status=status, pid=os.getpid())
    gate_auto.auto_start("p1")
    assert calls.start == []


def test_a_new_approval_of_the_previous_gate_starts_it_again(ws):
    root, proj, calls = ws
    approve_upto(proj, "G2")
    gate_auto.tick()
    write_state(root, "gate-p1-g3", status="done")
    set_gate(proj, "G2", "已批准", date="2027-01-05")   # revoked and approved again
    gate_auto.tick()
    assert calls.start == [("p1", "G3"), ("p1", "G3")]


def test_a_second_caller_does_nothing_while_one_runs(ws):
    root, proj, calls = ws
    approve_upto(proj, "G1")
    with open(qc.STATE_DIR / ".gate_auto.lock", "w") as fh:
        fcntl.flock(fh, fcntl.LOCK_EX)
        assert gate_auto.tick() == []
    assert calls.start == []


# ------------------------------------------------------------------ PM fix

def test_the_pm_fix_round_and_exactly_one_more_attempt(ws):
    root, proj, calls = ws
    approve_upto(proj, "G2")
    name = "gate-p1-g3"
    (qc.REQUESTS_DIR / f"{name}.json").write_text(json.dumps(qc.build_gate_request("p1", "G3")), encoding="utf-8")
    stuck_qa(root, name)
    # 1) the PM is asked to write the fix
    gate_auto.tick()
    assert calls.run == ["pmfix-p1-g3-1"] and calls.start == []
    rq = json.loads((qc.REQUESTS_DIR / "pmfix-p1-g3-1.json").read_text(encoding="utf-8"))
    b = rq["batons"][0]
    assert b["profile"] == qc.pn.name("orgarch")
    assert b["produces"] == ["projects/p1/logs/pm_fixes/G3_1.md"]
    assert "第 3 次：§4 數值錯" in b["prompt"] and "結論：可以自行修正" in b["prompt"]
    assert qc.pm_fix_record("p1", "G3")["rounds"][-1]["status"] == "writing"
    gate_auto.tick()
    assert calls.run == ["pmfix-p1-g3-1"], "修正棒還沒有 state 時不可重派"
    # 2) the fix is written -> reopen with attempt = MAX_RETURNS and start once
    fix = proj / "logs" / "pm_fixes" / "G3_1.md"
    fix.parent.mkdir(parents=True, exist_ok=True)
    fix.write_text("結論：可以自行修正\n\n## 1\n" + "改 §4 的數值，引用第 12 行。\n" * 20, encoding="utf-8")
    write_state(root, "pmfix-p1-g3-1", mode="batons", status="done")
    gate_auto.tick()
    assert calls.start == [("p1", "G3")]
    st = read_state(root, name)
    assert st["stage"]["phase"] == "work" and st["stage"]["attempt"] == qc.MAX_RETURNS
    assert qc.pm_fix_record("p1", "G3")["rounds"][-1]["status"] == "applied"
    assert "改 §4 的數值" in qc.pm_fix_prompt("p1", "G3")
    # 3) the 3rd attempt fails too -> stop, tell the owner, nothing more starts
    stuck_qa(root, name, n=4)
    msgs = gate_auto.tick()
    assert any("第 3 次仍未通過" in m for m in msgs)
    assert qc.pm_fix_record("p1", "G3")["rounds"][-1]["status"] == "exhausted"
    gate_auto.tick()
    assert calls.run == ["pmfix-p1-g3-1"] and calls.start == [("p1", "G3")]
    assert any("第 3 次仍未通過" in i["text"] for i in gate_auto.attention())


def test_a_pm_verdict_fail_also_gets_the_fix_round(ws):
    root, proj, calls = ws
    approve_upto(proj, "G3")
    write_state(root, "gate-p1-g4", status="waiting_owner",
                stage={"idx": 0, "gate": "G4", "phase": "review", "attempt": 3,
                       "reviews": [{"n": 3, "result": "fail", "reasons": ["D-048 沒反映"]}]})
    gate_auto.tick()
    assert calls.run == ["pmfix-p1-g4-1"]


def test_a_fix_that_needs_the_owner_stops_and_asks(ws):
    root, proj, calls = ws
    approve_upto(proj, "G2")
    stuck_qa(root, "gate-p1-g3")
    gate_auto.tick()
    fix = proj / "logs" / "pm_fixes" / "G3_1.md"
    fix.parent.mkdir(parents=True, exist_ok=True)
    fix.write_text("結論：需要老闆裁示\n\n題目：外殼可否加長 10 mm？\n" + "說明。" * 100, encoding="utf-8")
    write_state(root, "pmfix-p1-g3-1", mode="batons", status="done")
    gate_auto.tick()
    assert calls.start == []
    assert qc.pm_fix_record("p1", "G3")["rounds"][-1]["status"] == "needs_owner"
    assert read_state(root, "gate-p1-g3")["status"] == "waiting_owner", "不得自動重跑"


@pytest.mark.parametrize("fix_status", ["failed", "stopped"])
def test_a_failed_fix_baton_stops(ws, fix_status):
    root, proj, calls = ws
    approve_upto(proj, "G2")
    stuck_qa(root, "gate-p1-g3")
    gate_auto.tick()
    write_state(root, "pmfix-p1-g3-1", mode="batons", status=fix_status)
    gate_auto.tick()
    assert calls.start == []
    assert qc.pm_fix_record("p1", "G3")["rounds"][-1]["status"] == "fix_failed"


def test_an_invalid_qa_report_is_not_auto_fixed(ws):
    root, proj, calls = ws
    approve_upto(proj, "G2")
    write_state(root, "gate-p1-g3", status="waiting_owner",
                stage={"idx": 0, "phase": "qa", "attempt": 3,
                       "reviews": [{"n": 3, "by": "QA", "result": "invalid", "reasons": ["假代理"]}]})
    gate_auto.tick()
    assert calls.run == [] and calls.start == []
    assert qc.pm_fix_record("p1", "G3")["rounds"][-1]["status"] == "cannot_reopen"


def test_a_mid_gate_question_still_stops_and_waits(ws):
    """1.a: waiting_answer is the owner's; the auto layer leaves it alone."""
    root, proj, calls = ws
    approve_upto(proj, "G2")
    write_state(root, "gate-p1-g3", status="waiting_answer",
                stage={"idx": 0, "phase": "review", "attempt": 1, "reviews": [{"n": 1, "result": "ask"}]})
    gate_auto.tick()
    assert calls.run == [] and calls.start == []
    assert read_state(root, "gate-p1-g3")["status"] == "waiting_answer"


def test_a_mid_gate_question_becomes_a_checklist_candidate(ws):
    root, proj, calls = ws
    q = {"queue": "gate-p1-g3", "gate": "G3", "project": "p1",
         "questions": [{"id": "Q1", "text": "板厚要 1.0 還是 1.6 mm？", "type": "choice", "options": ["1.0", "1.6"]}]}
    (qc.QUESTIONS_DIR / "gate-p1-g3__G3.json").write_text(json.dumps(q, ensure_ascii=False), encoding="utf-8")
    code, _ = qc.answer_questions("gate-p1-g3", "G3", {"Q1": "1.6"})
    assert code == 200
    rows = (root / pdec.CANDIDATES_REL).read_text(encoding="utf-8").splitlines()
    assert json.loads(rows[-1])["text"].startswith("板厚")
    # G0/G1 questions are what the checklist is for - not candidates
    q.update(queue="gate-p1-g1", gate="G1")
    (qc.QUESTIONS_DIR / "gate-p1-g1__G1.json").write_text(json.dumps(q, ensure_ascii=False), encoding="utf-8")
    qc.answer_questions("gate-p1-g1", "G1", {"Q1": "1.6"})
    assert len((root / pdec.CANDIDATES_REL).read_text(encoding="utf-8").splitlines()) == 1


# --------------------------------------------------------------------- web

def test_saving_the_last_answer_resumes_a_g1_stuck_at_approval(ws):
    root, proj, calls = ws
    set_gate(proj, "G0", "已批准")
    write_state(root, "gate-p1-g1", status="failed",
                stage={"idx": 0, "gate": "G1", "phase": "approve", "attempt": 0, "reviews": []})
    ids = [it["id"] for it in pdec.checklist(root, "p1")["items"]]
    code, msg = gate_auto.save_answers_web("p1", {ids[0]: "4 層"})
    assert code == 200 and calls.run == []
    code, msg = gate_auto.save_answers_web("p1", {i: DELEGATE for i in ids[1:]})
    assert code == 200 and calls.run == ["gate-p1-g1"] and "重新交給 PM 批准" in msg
    assert gate_auto.save_answers_web("../x", {})[0] == 404


def test_the_page_shows_what_is_missing(ws):
    root, proj, calls = ws
    items = gate_auto.attention()
    assert any("後段預先決定清單還有" in i["text"] for i in items)
    answer_all(root)
    assert not any("後段預先決定清單還有" in i["text"] for i in gate_auto.attention())


def test_the_page_has_the_form_and_the_endpoints():
    assert 'id="pdecsec"' in GUI_SRC and "async function pdecLoad" in GUI_SRC
    assert 'u.path == "/api/predecisions"' in GUI_SRC
    # the save goes through the same JSON-only / same-origin guard as delete
    assert '("/api/project/delete", "/api/project/restore", "/api/predecisions")' in GUI_SRC
    assert "gate_auto.tick()" in GUI_SRC
    ca = (ROOT / "tools" / "workflow" / "chain_advance.py").read_text(encoding="utf-8")
    assert "gate_auto.tick()" in ca


def test_the_pm_chat_still_cannot_start_a_gate():
    src = (ROOT / "tools" / "workflow" / "queue_core.py").read_text(encoding="utf-8")
    body = src[src.index("def pm_message("):]
    body = body[:body.index("\ndef ")]
    assert "gate_auto" not in body and "run_queue(" not in body and "start_gate(" not in body


# ------------------------------------------------------------- real state

def test_zz_the_real_workstation_was_not_touched():
    after = _real_fingerprint()
    # the live watchdog and web page keep running while the tests run: their
    # lock file and append-only logs may move; nothing else may.
    live = (".gate_auto.lock", ".log", ".jsonl")
    changed = [p for p, m in after.items() if _REAL_BEFORE.get(p) not in (None, m) and not p.endswith(live)]
    added = [p for p in after if p not in _REAL_BEFORE and not p.endswith(live)]
    assert not changed, changed
    assert not added, added
