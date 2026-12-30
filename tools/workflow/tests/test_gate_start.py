"""Tests for starting a gate from the web GUI.

The owner starts a gate from the gate panel. The queue request for it is
built at that moment from the project's GATES.md - it is not a request
the PM wrote on the side, because such a request would carry a scope
the owner never agreed to.

These tests check:
  * the request is built from GATES.md, not from PM prose
  * relay_queue accepts what we build
  * a gate that is already approved cannot be started
  * a second press is refused and does not overwrite the request file
  * a bad project or gate is refused without writing anything
"""
import importlib.util
import json
import os
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]   # tools/workflow/tests/ -> workstation root
PROJ = "esp32s3-barcode-scanner"
sys.path.insert(0, str(ROOT / "tools" / "workflow"))

import queue_core as qc  # noqa: E402

RELAY = ROOT / "tools" / "scripts" / "relay_queue.py"
spec = importlib.util.spec_from_file_location("relay_queue_gate", RELAY)
assert spec is not None and spec.loader is not None
relay = importlib.util.module_from_spec(spec)
sys.modules["relay_queue_gate"] = relay
spec.loader.exec_module(relay)


FIXTURE_GATES = Path(__file__).resolve().parent / "fixtures" / "esp32s3-barcode-scanner.GATES.md"


@pytest.fixture(autouse=True)
def _sandbox_workstation(tmp_path, monkeypatch):
    """Every test in this file runs against a sandbox copy of the project.

    2026-12-28 (#164): these tests used the REAL esp32s3-barcode-scanner
    project (its GATES.md, its draft folders) and wrote a state file into the
    REAL logs/queue/ (then deleted it - a real state file of the same name
    would have been overwritten and lost). The old project is going to be
    deleted, so its GATES.md is frozen in tests/fixtures/ and every test gets
    its own projects/ and logs/queue/ under tmp_path. Tests that build their
    own tree still override ROOT themselves.
    """
    root = tmp_path / "ws"
    proj = root / "projects" / PROJ
    for d in ("00_requirements/drafts", "01_research/drafts", "02_schematic/drafts", "reviews", "logs"):
        (proj / d).mkdir(parents=True)
    (proj / "GATES.md").write_text(FIXTURE_GATES.read_text(encoding="utf-8"), encoding="utf-8")
    # 2026-12-30: G0 does not start before the owner answered the product
    # requirements (tests/test_gate_auto.py checks that rule). These tests are
    # about the start mechanics, so the sandbox project has them answered.
    import predecisions as pdec
    g0 = [it["id"] for it in pdec.checklist(root, PROJ)["items"] if it["ask_by"] == "G0"]
    assert pdec.save(root, PROJ, {i: "交給團隊決定（之後不再問我）" for i in g0}, via="test")[0] == 200
    state = root / "logs" / "queue"
    (state / "requests").mkdir(parents=True)
    monkeypatch.setattr(qc, "ROOT", root)
    monkeypatch.setattr(qc, "STATE_DIR", state)
    monkeypatch.setattr(qc, "REQUESTS_DIR", state / "requests")
    yield


@pytest.fixture
def gate_request_file(tmp_path, monkeypatch):
    """A gate request in a temporary requests folder.

    2026-12-28 (#164): this used to delete the REAL request file
    (logs/queue/requests/gate-esp32s3-barcode-scanner-g0.json), let the
    test write it, and put the old content back afterwards - so a test
    that stopped half way could lose the real file. The test now gets its
    own folder and never touches the real one.
    """
    reqs = tmp_path / "requests"
    reqs.mkdir()
    monkeypatch.setattr(qc, "REQUESTS_DIR", reqs)
    name = qc.gate_request_name(PROJ, "G0")
    yield reqs / f"{name}.json"


def test_gate_rows_come_from_gates_md():
    rows = qc.read_gate_rows(PROJ)
    assert "G0" in rows and "G6" in rows
    assert rows["G0"]["name"] == "產品需求與規格"


def test_request_text_comes_from_gates_md():
    q = qc.build_gate_request(PROJ, "G0")
    assign = q["stages"][0]["assign_prompt"]
    assert qc.read_gate_rows(PROJ)["G0"]["name"] in assign


def test_relay_accepts_the_built_request(gate_request_file):
    q = qc.build_gate_request(PROJ, "G0")
    gate_request_file.write_text(json.dumps(q, ensure_ascii=False), encoding="utf-8")
    loaded = relay.load_queue(gate_request_file)
    assert loaded["name"] == q["name"]
    assert loaded["project"] == PROJ
    assert loaded["stages"][0]["gate"] == "G0"


def test_review_pack_is_named_the_way_gate_approve_looks_for(gate_request_file):
    q = qc.build_gate_request(PROJ, "G0")
    reviews = [p for p in q["stages"][0]["produces"] if "/reviews/" in p]
    assert reviews, "每一關都要有審核包"
    for r in reviews:
        assert "/gate_review_G0_" in r, f"審核包檔名要符合 gate_review_<Gx>_*.md：{r}"


def test_second_press_on_a_finished_gate_does_not_overwrite_the_file(gate_request_file, monkeypatch):
    """A gate whose outputs are all there must not be started again.

    2026-12-21 (owner): "G1 沒有button可以按了?" - the button is hidden
    when the gate is finished, so this path is only reachable if the
    owner presses twice in a moment.
    """
    q = qc.build_gate_request(PROJ, "G0")
    gate_request_file.write_text(json.dumps(q, ensure_ascii=False, indent=1), encoding="utf-8")
    before = gate_request_file.read_text(encoding="utf-8")
    state = qc.STATE_DIR / f"{q['name']}.state.json"
    state.write_text(json.dumps({"name": q["name"], "status": "done", "pid": 1}), encoding="utf-8")

    # the real outputs are on disk, so the gate counts as finished
    made = []
    for rel in q["stages"][0]["produces"]:
        p = qc.ROOT / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("x", encoding="utf-8")
        made.append(p)

    # the spawn is faked: the test must not start a real queue
    def fail_if_started(rid):
        raise AssertionError("the gate must not be started again")

    monkeypatch.setattr(qc, "run_queue", fail_if_started)
    try:
        msg = qc.start_gate(PROJ, "G0")
        assert not msg.startswith("❌"), msg
        assert "產出已經齊了" in msg, msg
        assert gate_request_file.read_text(encoding="utf-8") == before
    finally:
        state.unlink(missing_ok=True)
        for p in made:
            p.unlink(missing_ok=True)


def test_pressing_start_again_on_an_unfinished_gate_runs_it(gate_request_file, monkeypatch):
    """2026-12-21 (owner): "G1 沒有button可以按了?" - the request file was
    there but the work never finished. Pressing the button means "run it
    again", so the queue must really start.

    The spawn is faked: the test must not start a real queue.
    """
    q = qc.build_gate_request(PROJ, "G0")
    gate_request_file.write_text(json.dumps(q, ensure_ascii=False, indent=1), encoding="utf-8")
    state = qc.STATE_DIR / f"{q['name']}.state.json"
    state.write_text(json.dumps({"name": q["name"], "status": "stopped"}), encoding="utf-8")
    started = {}

    def fake_run(rid):
        started["rid"] = rid
        return "▶ 佇列已啟動"

    monkeypatch.setattr(qc, "run_queue", fake_run)
    try:
        msg = qc.start_gate(PROJ, "G0")
        assert started.get("rid") == q["name"], msg
        assert "已啟動" in msg
    finally:
        state.unlink(missing_ok=True)


def test_running_gate_says_it_is_running(gate_request_file, monkeypatch):
    """A press while the gate is running must say so, not "has a request"."""
    q = qc.build_gate_request(PROJ, "G0")
    gate_request_file.write_text(json.dumps(q, ensure_ascii=False, indent=1), encoding="utf-8")
    state = qc.STATE_DIR / f"{q['name']}.state.json"
    state.write_text(json.dumps({"name": q["name"], "status": "running", "pid": os.getpid()}),
                     encoding="utf-8")
    try:
        msg = qc.start_gate(PROJ, "G0")
        assert "執行中" in msg, msg
        assert not msg.startswith("❌"), msg
    finally:
        state.unlink(missing_ok=True)


def test_bad_gate_and_project_are_refused_without_writing(gate_request_file):
    assert qc.start_gate(PROJ, "G9").startswith("❌")
    assert qc.start_gate("no-such-project", "G0").startswith("❌")
    assert qc.start_gate("", "G0").startswith("❌")
    assert not gate_request_file.exists()


def test_approved_gate_cannot_be_started(tmp_path, monkeypatch):
    projdir = tmp_path / "projects" / PROJ
    projdir.mkdir(parents=True)
    (projdir / "GATES.md").write_text(
        "| 關卡 | 內容 | 未批准時 | 狀態 | 批准人 | 批准日期 | AI 草稿 / 證據 | 待確認事項 |\n"
        "|---|---|---|---|---|---|---|---|\n"
        "| G0 | 產品需求與規格 | 不可開始正式電路設計 | 已批准 | PM | 2026-12-20 | x | |\n",
        encoding="utf-8")
    monkeypatch.setattr(qc, "ROOT", tmp_path)
    monkeypatch.setattr(qc, "REQUESTS_DIR", tmp_path / "req")
    with pytest.raises(ValueError, match="已批准"):
        qc.build_gate_request(PROJ, "G0")


def _gates_md(g0_status: str) -> str:
    head = ("| 關卡 | 內容 | 未批准時 | 狀態 | 批准人 | 批准日期 | AI 草稿 / 證據 | 待確認事項 |\n"
            "|---|---|---|---|---|---|---|---|\n")
    rows = "".join(
        f"| G{i} | 名稱{i} | 限制{i} | {g0_status if i == 0 else '待批准'} | PM | | x | |\n"
        for i in range(7))
    return head + rows


def test_gate_needs_the_previous_gate_approved(tmp_path, monkeypatch):
    """G1 is built on the approved G0 spec, so G0 must be approved first."""
    projdir = tmp_path / "projects" / PROJ
    projdir.mkdir(parents=True)
    (projdir / "GATES.md").write_text(_gates_md("待批准"), encoding="utf-8")
    monkeypatch.setattr(qc, "ROOT", tmp_path)
    monkeypatch.setattr(qc, "REQUESTS_DIR", tmp_path / "req")
    with pytest.raises(ValueError, match="G0"):
        qc.build_gate_request(PROJ, "G1")
    # G0 itself has no predecessor and stays startable.
    assert qc.build_gate_request(PROJ, "G0")["name"]


def test_gate_is_startable_once_the_previous_gate_is_approved(tmp_path, monkeypatch):
    projdir = tmp_path / "projects" / PROJ
    projdir.mkdir(parents=True)
    (projdir / "GATES.md").write_text(_gates_md("已批准"), encoding="utf-8")
    monkeypatch.setattr(qc, "ROOT", tmp_path)
    monkeypatch.setattr(qc, "REQUESTS_DIR", tmp_path / "req")
    q = qc.build_gate_request(PROJ, "G1")
    assert q["stages"][0]["gate"] == "G1"
    # G2 still waits for G1.
    with pytest.raises(ValueError, match="G1"):
        qc.build_gate_request(PROJ, "G2")


# ------------------------------------------------------- web panel wiring
def test_gate_start_listener_is_bound_to_the_button_not_to_the_window():
    """The gate button must not listen on the global window.

    The panel is rebuilt every 10 seconds. A listener registered on
    window (instead of on the button) survives every rebuild, so the
    owner clicking anything - the project dropdown, for instance - would
    start a gate. That is exactly the bug this test guards.
    """
    web = (Path(__file__).resolve().parents[1] / "web_gui_ms7a37.py").read_text(encoding="utf-8")
    # find the gate button binding
    m = re.search(r'querySelectorAll\("button\[data-start-gate\]"\)\.forEach\((\w+)=>\s*(\w+)\.addEventListener',
                  web)
    assert m, "gate button listener binding not found"
    button_var, listener_var = m.group(1), m.group(2)
    assert button_var == listener_var, (
        f"gate listener is bound to '{listener_var}' instead of the button "
        f"'{button_var}' - it would fire on every click in the page")
    # and no bare addEventListener inside a forEach over the gate buttons
    for bad in re.findall(r'forEach\((\w+)=>\s*addEventListener\("click"', web):
        raise AssertionError(f"bare addEventListener on '{bad}' in a forEach")


# ------------------------------------------------- owner can answer a stuck baton
def _stuck_state(tmp_path: Path, baton_id: str = "G0-work-1", status: str = "waiting_owner") -> Path:
    """A queue state whose process is gone and whose baton waits for the owner."""
    sd = tmp_path / "queue"
    sd.mkdir(parents=True, exist_ok=True)
    req = tmp_path / "req.json"
    req.write_text(json.dumps({"name": "q1", "project": PROJ, "stages": [
        {"gate": "G0", "owner_profile": "ms7a37-pm",
         "produces": ["projects/x/00_requirements/a.md"],
         "assign_prompt": "A", "work_prompt": "W"}]}), encoding="utf-8")
    (sd / "q1.state.json").write_text(json.dumps({
        "name": "q1", "mode": "stages", "project": PROJ, "queue_file": str(req),
        "pid": 999999, "status": status,
        "stage": {"idx": 0, "phase": "work", "attempt": 0, "reviews": [], "gate": "G0"},
        "batons": [{"id": "G0-assign-1", "profile": "ms7a37-pm", "status": "done"},
                   {"id": baton_id, "profile": "ms7a37-pm", "status": status,
                    "run_id": "run_x", "started": 1,
                    "note": "等你處理：指令等批准超過 4 分 30 秒"}],
        "owner_needed": {"baton": baton_id, "kind": "approval", "command": "cat > /tmp/x << 'MDEOF'"},
    }), encoding="utf-8")
    return sd / "q1.state.json"


def test_a_waiting_owner_baton_offers_an_instruction_box(tmp_path, monkeypatch):
    """A baton that stopped for the owner must be answerable.

    The queue process is gone, so the approval buttons cannot work. But
    the owner still has to be able to give an instruction, otherwise the
    page shows an empty panel and the queue can never move on.
    """
    sf = _stuck_state(tmp_path)
    monkeypatch.setattr(qc, "STATE_DIR", tmp_path / "queue")
    monkeypatch.setattr(qc, "PENDING_DIR", tmp_path / "pending")
    items = qc.pending_approvals()
    item = next((a for a in items if a["baton"] == "G0-work-1"), None)
    assert item is not None, "the stuck baton is not listed at all"
    assert item["needs_instruction"] is True, (
        "a waiting_owner baton must be answerable by the owner")
    assert item["expired"] is True


def test_the_instruction_box_is_rendered_for_an_expired_baton():
    """The front end must still show the text box for a dead run.

    The approval buttons are useless once the process is gone, but the
    instruction box is the only way forward, so it has to be there.
    """
    web = (Path(__file__).resolve().parents[1] / "web_gui_ms7a37.py").read_text(encoding="utf-8")
    m = re.search(r"function approvalItem\(a\)\{(.*?)\n\}", web, re.S)
    assert m, "approvalItem not found"
    body = m.group(1)
    # the dead branch must not swallow the instruction box
    assert "dead&&!inst" in body, (
        "the expired branch has to yield to the instruction branch when the "
        "baton still needs an answer")
    assert "data-inst=" in body, "no instruction button in approvalItem"


def test_an_instruction_lands_in_the_stage_prompt_of_a_stages_queue(tmp_path, monkeypatch):
    """A stages queue has no "batons" list, so the instruction needs its own path.

    The baton id is "<gate>-<phase>-<n>"; the instruction has to be put
    into that stage's assign_prompt or work_prompt.
    """
    req = {"name": "q1", "project": PROJ, "stages": [
        {"gate": "G0", "owner_profile": "ms7a37-pm",
         "produces": ["projects/x/00_requirements/a.md"],
         "assign_prompt": "ASSIGN", "work_prompt": "WORK"}]}
    assert qc._instruction_into_stages(req, "G0-work-1", "用 write_file 寫") is True
    assert "用 write_file 寫" in req["stages"][0]["work_prompt"]
    assert "用 write_file 寫" not in req["stages"][0]["assign_prompt"]
    assert qc._instruction_into_stages(req, "G0-assign-1", "改計畫") is True
    assert "改計畫" in req["stages"][0]["assign_prompt"]
    # a baton id that does not belong to any stage is refused
    assert qc._instruction_into_stages(req, "G9-work-1", "x") is False
    assert qc._instruction_into_stages(req, "not-a-baton", "x") is False


def test_send_instruction_accepts_a_stages_baton(tmp_path, monkeypatch):
    """The web button must not answer 404 for a stages queue."""
    sf = _stuck_state(tmp_path)
    qpath = Path(json.loads(sf.read_text(encoding="utf-8"))["queue_file"])
    monkeypatch.setattr(qc, "STATE_DIR", tmp_path / "queue")
    monkeypatch.setattr(qc, "REQUESTS_DIR", tmp_path / "requests")
    monkeypatch.setattr(qc, "ROOT", tmp_path)
    spawned = {}

    def fake_popen(cmd, **kw):
        spawned["cmd"] = cmd
        raise OSError("no spawn in the test")

    monkeypatch.setattr(qc.subprocess, "Popen", fake_popen)
    code, msg = qc.send_instruction("q1", "G0-work-1", "改用 write_file")
    assert code == 500, msg   # the spawn was faked to fail; the point is the 404
    assert "沒有棒次" not in msg, msg
    assert "--restart" in spawned["cmd"], "the resume must reset the old state"


# ------------------------------------------------------------ new project
def _isolate_profiles(tmp_path: Path, monkeypatch) -> None:
    """Point the profile directory at a fake one.

    create_project() refreshes the write sandbox, which writes into the
    profile .env files. Without this, a test rewrites the real sandbox
    of the running profiles with its own temporary paths.
    """
    profiles = tmp_path / "profiles"
    for name in qc.ROLE_NAMES.values():
        (profiles / name).mkdir(parents=True)
        (profiles / name / ".env").write_text("HERMES_WRITE_SAFE_ROOT=/old\n", encoding="utf-8")
    monkeypatch.setattr(qc, "PROFILES_DIR", profiles)


def _template(tmp_path: Path) -> Path:
    tmpl = tmp_path / "projects" / "PROJECT_TEMPLATE"
    (tmpl / "00_requirements").mkdir(parents=True)
    (tmpl / "GATES.md").write_text(
        "專案：{{PROJECT_NAME}}\n建立日期：{{CREATED_DATE}}\n"
        "| G0 | 產品需求與規格 | x | 待批准 | | | | |\n", encoding="utf-8")
    (tmpl / "README.md").write_text("# {{PROJECT_NAME}}\n", encoding="utf-8")
    (tmpl / "DECISIONS.md").write_text("專案：{{PROJECT_NAME}}\n", encoding="utf-8")
    (tmpl / "00_requirements" / "INTERFACES.md").write_text(
        "專案：{{PROJECT_NAME}}\n", encoding="utf-8")
    return tmpl


def test_create_project_makes_the_directory_and_fills_in_the_name(tmp_path, monkeypatch):
    _template(tmp_path)
    monkeypatch.setattr(qc, "ROOT", tmp_path)
    monkeypatch.setattr(qc, "AUDIT_FILE", tmp_path / "audit.jsonl")
    _isolate_profiles(tmp_path, monkeypatch)
    msg = qc.create_project("my-new-board")
    assert msg.startswith("✅"), msg
    dest = tmp_path / "projects" / "my-new-board"
    assert dest.is_dir()
    gates = (dest / "GATES.md").read_text(encoding="utf-8")
    assert "{{PROJECT_NAME}}" not in gates
    assert "my-new-board" in gates
    assert "{{CREATED_DATE}}" not in gates
    # The new project is a project the gate panel can work with.
    rows = qc.read_gate_rows("my-new-board")
    assert "G0" in rows


def test_create_project_refuses_a_bad_or_taken_name(tmp_path, monkeypatch):
    _template(tmp_path)
    monkeypatch.setattr(qc, "ROOT", tmp_path)
    monkeypatch.setattr(qc, "AUDIT_FILE", tmp_path / "audit.jsonl")
    _isolate_profiles(tmp_path, monkeypatch)
    assert qc.create_project("").startswith("❌")
    assert qc.create_project("../evil").startswith("❌")
    assert qc.create_project("has space").startswith("❌")
    assert qc.create_project("a" * 65).startswith("❌")
    qc.create_project("taken")
    assert qc.create_project("taken").startswith("❌")
    assert not (tmp_path / "projects" / "evil").exists()
