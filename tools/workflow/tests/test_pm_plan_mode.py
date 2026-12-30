"""/plan /go /cancel in the PM chat box (2026-12-29, Redmine #164).

Owner: "問 PM -> /plan, 交辦工作 -> 交辦模式"; "打上 /plan 後一直等到有 /go
執行"; 1.a /cancel, 2.a mode kept on the server per project, 3.a /go may
carry a remark. And: "PM 是可判斷確認碼是G6 or 刪除專案用確認碼 不需要再詢問一次".

Sandbox only: STATE_DIR / REQUESTS_DIR point at tmp_path and pm_chat_now is
a recorder, so the real PM session is never called.
"""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]   # tools/workflow/tests/ -> workstation root
sys.path.insert(0, str(ROOT / "tools" / "workflow"))
import queue_core as qc  # noqa: E402


@pytest.fixture
def pm(tmp_path, monkeypatch):
    monkeypatch.setattr(qc, "STATE_DIR", tmp_path / "queue")
    monkeypatch.setattr(qc, "REQUESTS_DIR", tmp_path / "queue" / "requests")
    (tmp_path / "queue" / "requests").mkdir(parents=True)
    calls = []
    box = {"reply": "計畫：1. 讀 GATES.md 第 15 行 2. 派 rd 補規格"}

    def fake(project, text, mode="chat"):
        calls.append((mode, text))
        return (box["reply"], None) if box["reply"] is not None else (None, "連不上")

    monkeypatch.setattr(qc, "pm_chat_now", fake)
    return calls, box, tmp_path


@pytest.mark.parametrize("text,want", [
    ("/plan G0 要準備什麼", ("plan", "G0 要準備什麼")),
    ("  /PLAN  x ", ("plan", "x")),
    ("/plan", ("plan", "")),
    ("/go", ("go", "")),
    ("/go 但先不要動 G2", ("go", "但先不要動 G2")),
    ("/cancel", ("cancel", "")),
    ("/planner 不是指令", ("", "/planner 不是指令")),
    ("請看 /plan 的結果", ("", "請看 /plan 的結果")),
    ("把 G1 做完", ("", "把 G1 做完")),
])
def test_parse(text, want):
    assert qc.parse_pm_command(text) == want


def test_the_mode_is_kept_per_project(pm):
    assert qc.pm_mode_get("p1")["mode"] == "dispatch"
    qc.pm_mode_set("p1", mode="plan", since=1.0)
    assert qc.pm_mode_get("p1")["mode"] == "plan"
    assert qc.pm_mode_get("p2")["mode"] == "dispatch"
    with pytest.raises(ValueError):
        qc.pm_mode_set("../x", mode="plan")
    assert qc.pm_mode_get("../x") == {"mode": "dispatch"}


def test_plan_stays_until_go(pm):
    calls, box, _ = pm
    code, msg, kind, info = qc.pm_message("p1", "/plan G0 要準備什麼？")
    assert code == 200 and calls[-1] == ("chat", "G0 要準備什麼？") and info == {"used": "plan", "state": "plan"}
    assert qc.pm_mode_view("p1")["has_plan"]
    box["reply"] = "修改後的計畫：只派 rd"
    code, msg, kind, info = qc.pm_message("p1", "不要派 mechanical")
    assert calls[-1] == ("chat", "不要派 mechanical") and info["state"] == "plan", "沒打 /go 前都要留在計畫模式"
    box["reply"] = "開始做"
    code, msg, kind, info = qc.pm_message("p1", "/go 但先不要動 G2")
    mode, sent = calls[-1]
    assert mode == "dispatch" and "照那份計畫執行" in sent
    assert "修改後的計畫：只派 rd" in sent and "但先不要動 G2" in sent
    assert info == {"used": "dispatch", "state": "dispatch"}
    assert not qc.pm_mode_view("p1")["has_plan"]
    qc.pm_message("p1", "把 G1 做完")
    assert calls[-1] == ("dispatch", "把 G1 做完")


def test_plan_without_text_only_switches(pm):
    calls, _, _ = pm
    code, msg, kind, info = qc.pm_message("p1", "/plan")
    assert code == 200 and kind == "mode" and calls == [] and info["state"] == "plan"


def test_cancel_does_not_call_the_pm(pm):
    calls, _, _ = pm
    qc.pm_message("p1", "/plan 規劃 G1")
    n = len(calls)
    code, msg, kind, info = qc.pm_message("p1", "/cancel")
    assert code == 200 and kind == "mode" and len(calls) == n and info["state"] == "dispatch"
    assert "沒有執行" in msg


def test_go_without_a_plan_is_refused(pm):
    calls, _, _ = pm
    code, msg, kind, info = qc.pm_message("p1", "/go")
    assert code == 400 and "請先用 /plan" in msg and calls == []
    qc.pm_message("p1", "/plan")          # in plan mode but no plan yet
    assert qc.pm_message("p1", "/go")[0] == 400 and calls == []


def test_a_plan_turn_is_never_queued(pm):
    calls, box, tmp = pm
    box["reply"] = None
    code, msg, kind, info = qc.pm_message("p1", "/plan 規劃")
    assert code == 503 and not list((tmp / "queue" / "requests").iterdir())
    assert info["state"] == "plan"
    code, msg, kind, info = qc.pm_message("p1", "還是問計畫")
    assert code == 503 and not list((tmp / "queue" / "requests").iterdir())


def test_a_dispatch_turn_still_falls_back_to_the_queue(pm):
    calls, box, tmp = pm
    box["reply"] = None
    code, msg, kind, info = qc.pm_message("p1", "把 G1 做完")
    assert code == 200 and kind == "queued" and len(list((tmp / "queue" / "requests").iterdir())) == 1


def test_the_pm_is_told_which_code_can_be_made(tmp_path, monkeypatch):
    monkeypatch.setattr(qc, "read_gate_rows", lambda p: {"G5": {"status": "待批准"}, "G6": {"status": "待批准"}})
    assert qc._code_kind_hint("p1").endswith("可產生：否")
    monkeypatch.setattr(qc, "read_gate_rows", lambda p: {"G5": {"status": "已批准"}, "G6": {"status": "待批准"}})
    assert qc._code_kind_hint("p1").endswith("可產生：是")
    monkeypatch.setattr(qc, "read_gate_rows", lambda p: {"G5": {"status": "已批准"}, "G6": {"status": "已批准"}})
    assert qc._code_kind_hint("p1").endswith("可產生：否")


def test_the_mode_file_is_out_of_the_pm_s_reach():
    """The PM may write the project's logs/, not logs/queue/ - so it cannot flip the mode."""
    assert "logs" in str(qc._pm_mode_path("p1")) and "/projects/" not in str(qc._pm_mode_path("p1"))


def test_the_led_follows_the_last_command(pm):
    """2026-12-30 (owner): "模式有plan ,go , cancel 加上LED表示目前的status" """
    calls, box, _ = pm
    assert qc.pm_mode_view("p1")["last_cmd"] == ""
    qc.pm_message("p1", "/plan 看一下")
    assert qc.pm_mode_view("p1")["last_cmd"] == "plan"
    qc.pm_message("p1", "/go")
    assert qc.pm_mode_view("p1")["last_cmd"] == "go"
    qc.pm_message("p1", "/plan")
    qc.pm_message("p1", "/cancel")
    v = qc.pm_mode_view("p1")
    assert v["last_cmd"] == "cancel" and v["mode"] == "dispatch"


def test_the_page_has_two_leds_for_the_two_states():
    """2026-12-30 (owner): "LED 需要cancel嗎？" -> two LEDs; /go and /cancel are a hint."""
    gui = (ROOT / "tools" / "workflow" / "web_gui_ms7a37.py").read_text(encoding="utf-8")
    assert 'data-led="plan"' in gui and 'data-led="go"' in gui and 'data-led="cancel"' not in gui
    js = gui[gui.index("function pmLed("):]
    js = js[:js.index("\nfunction ")]
    assert 'return PMSTATE.mode==="plan"?"plan":"go";' in js
    assert "計畫模式中：/go 執行、/cancel 放棄" in gui
    assert "@keyframes pmblink" in gui and "PMSTATE.busy=true" in gui
