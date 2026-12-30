"""The PM prepares the work; the owner starts it.

2026-12-21 (owner): "先要 rd 把那兩份文件的 §1～§12 真的填滿->
派工由專業 Agent做 -> 為什麼 PM 不會自動派工?"

The answer: nothing turned a QA verdict into the next piece of work.
Now a failed gate produces its own re-do request, with the agent that
owns the work and the QA's own reasons in it. Starting it stays with
the owner.
"""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]   # tools/workflow/tests/ -> workstation root
sys.path.insert(0, str(ROOT / "tools" / "workflow"))
import queue_core as qc  # noqa: E402

GUI_SRC = (ROOT / "tools" / "workflow"
           / "web_gui_ms7a37.py").read_text(encoding="utf-8")
CORE_SRC = (ROOT / "tools" / "workflow"
            / "queue_core.py").read_text(encoding="utf-8")


@pytest.fixture()
def world(tmp_path, monkeypatch):
    """A project whose G1 failed, with a gate request that says who owns
    the work and which files the work is."""
    projects = tmp_path / "projects" / "proj"
    (projects / "logs" / "dispatch").mkdir(parents=True)
    reqs = tmp_path / "logs" / "queue" / "requests"
    reqs.mkdir(parents=True)
    monkeypatch.setattr(qc, "ROOT", tmp_path)
    monkeypatch.setattr(qc, "REQUESTS_DIR", reqs)
    monkeypatch.setattr(qc, "STATE_DIR", tmp_path / "logs" / "queue")
    (projects / "GATES.md").write_text(
        "| 關卡 | 說明 | 類型 | 狀態 | 批准人 | 批准日期 | AI 草稿 / 證據 | 待確認事項 |\n"
        "|---|---|---|---|---|---|---|---|\n"
        "| G0 | 規格 | gate | 已批准 | pm | 2026-12-21 | x | （無） |\n"
        "| G1 | 選型 | gate | 待批准 |  |  |  | （無） |\n",
        encoding="utf-8")
    (reqs / "gate-proj-g1.json").write_text(json.dumps({
        "name": "gate-proj-g1",
        "project": "proj",
        "stages": [{
            "gate": "G1",
            "owner_profile": "ms7a37-rd",
            "produces": ["projects/proj/01_research/drafts/g1_part.md"],
            "assign_prompt": "a",
            "work_prompt": "w",
        }],
    }, ensure_ascii=False), encoding="utf-8")
    (qc.STATE_DIR).mkdir(parents=True, exist_ok=True)
    (qc.STATE_DIR / "gate-proj-g1.state.json").write_text(json.dumps({
        "status": "failed",
        "stage": {"gate": "G1", "phase": "work", "attempt": 1,
                  "reviews": [{"n": 1, "by": "QA", "result": "fail",
                               "reasons": ["交付物 1 是骨架，§1～§12 都要填實"],
                               "report": "/x/qa1.json"}]},
        "batons": [{"id": "G1-work-1", "status": "failed",
                    "note": "沒有產出：a.md"}],
    }, ensure_ascii=False), encoding="utf-8")
    return tmp_path


def test_a_failed_gate_gets_a_redo_request(world):
    """The failure itself produces the next piece of work."""
    code, msg = qc.propose_redo_dispatch("proj", "G1")
    assert code == 200, msg
    files = list(qc.REQUESTS_DIR.glob("redo-proj-g1-*.json"))
    assert len(files) == 1
    req = json.loads(files[0].read_text(encoding="utf-8"))
    assert req["project"] == "proj"
    # 2026-12-22: the work is split in two batons - looking up and
    # writing two long documents in one baton is what made the agent
    # run out of time with nothing on disk.
    assert [b["id"] for b in req["batons"]] == ["redo-1", "redo-2"]
    baton = req["batons"][0]
    assert baton["profile"] == "ms7a37-rd", "負責角色要沿用前一輪的，不是猜的"
    # 2026-12-23: the lookup file is stamped with today's date, so the
    # test must not hard-code one.
    assert len(baton["produces"]) == 1
    assert baton["produces"][0].startswith(
        "projects/proj/01_research/drafts/g1_lookup_v0.1_")
    assert baton["produces"][0].endswith(".md")
    assert "§1～§12 都要填實" in baton["prompt"], "QA 的理由要貼進去"
    assert "沒有產出：a.md" in baton["prompt"], "失敗棒次的說明也要貼進去"
    # the deliverables are the second baton's job
    assert req["batons"][1]["produces"] == ["projects/proj/01_research/drafts/g1_part.md"]


def test_the_redo_request_never_runs_by_itself(world):
    """2026-12-20: the owner starts a gate, not the PM."""
    before = {p.name for p in qc.REQUESTS_DIR.glob("*.json")}
    qc.propose_redo_dispatch("proj", "G1")
    after = {p.name for p in qc.REQUESTS_DIR.glob("*.json")}
    new = after - before
    assert len(new) == 1
    # a written request has no state file: nothing is running
    assert not (qc.STATE_DIR / f"{sorted(new)[0][:-5]}.state.json").exists()


def test_an_approved_gate_gets_no_redo_request(world):
    code, _ = qc.propose_redo_dispatch("proj", "G0")
    assert code == 409
    assert not list(qc.REQUESTS_DIR.glob("redo-proj-g0-*.json"))


def test_a_second_call_does_not_overwrite_the_first(world):
    qc.propose_redo_dispatch("proj", "G1")
    first = sorted(p.name for p in qc.REQUESTS_DIR.glob("redo-*.json"))
    qc.propose_redo_dispatch("proj", "G1")
    second = sorted(p.name for p in qc.REQUESTS_DIR.glob("redo-*.json"))
    assert len(second) == 2, "第二份派工要另存新檔，不能蓋掉第一份"
    assert first[0] in second


def test_the_page_only_reports_a_redo_that_is_already_there():
    """2026-12-23 (owner): the redo files he deleted came straight back.

    Drawing the page must not write a re-do request any more: the
    re-do is created by the owner's own "備好重做派工" button (POST
    /api/gate/redo), so that deleting a stale request file really
    deletes it.
    """
    assert "def _redo_request_ready(" in GUI_SRC
    assert "def _existing_redo_request(" in GUI_SRC
    assert 'r["redo_ready"] = ("" if r["approved"]' in GUI_SRC
    body = GUI_SRC[GUI_SRC.index("def _redo_request_ready("):]
    body = body[:body.index("def _gate_instruction(")]
    assert "propose_redo_dispatch" not in body


def test_the_owner_can_still_ask_for_a_redo():
    """The explicit button path is the one that writes the request."""
    assert "/api/gate/redo" in GUI_SRC
    assert "qc.propose_redo_dispatch(" in GUI_SRC


def test_the_chat_turn_may_not_start_anything():
    """The plan turn (was the chat turn until 2026-12-29) may look and plan,
    but it may not start anything; running the plan is /go (交辦模式)."""
    body = CORE_SRC[CORE_SRC.index("這一輪是 /plan"):]
    body = body[:body.index("raw = call(")]
    assert "不要自己啟動任何關卡或佇列" in body
    assert "/go" in body


def test_nothing_on_the_page_starts_a_queue_by_itself():
    """Writing the request is a PM job; starting it is the owner's."""
    body = GUI_SRC[GUI_SRC.index("def _redo_request_ready("):]
    body = body[:body.index("def _gate_instruction(")]
    for bad in ("run_queue(", "start_gate(", "launch("):
        assert bad not in body, f"備派工的過程不該啟動任何東西：{bad}"
