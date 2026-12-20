"""Tests for the easyeda-guard pre_tool_call plugin."""
import importlib.util
import json
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parents[2]
REAL_ROOT = TOOLS.parent


@pytest.fixture
def g(tmp_path, monkeypatch):
    spec = importlib.util.spec_from_file_location("easyeda_guard", TOOLS / "plugins" / "easyeda-guard" / "__init__.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    monkeypatch.setattr(mod, "LOG_FILE", tmp_path / "calls.jsonl")
    return mod


def call(g, path, inp=None):
    return g.guard(tool_name=g.CALL_TOOL, args={"path": path, "input": inp or {}}, session_id="s1")


def test_non_easyeda_tools_untouched(g):
    assert g.guard(tool_name="terminal", args={"command": "ls"}) is None
    assert not (g.LOG_FILE).exists()


def test_help_discover_and_readonly_paths_allowed(g):
    assert g.guard(tool_name="mcp__easyeda__easyeda_pro_help", args={}) is None
    assert g.guard(tool_name="mcp__easyeda__easyeda_pro_discover", args={"query": "erc"}) is None
    for p in ("doctor", "doc", "doc.search", "functions", "format", "session", "session.close", "activate"):
        assert call(g, p) is None, p


def test_mode_and_config_blocked(g):
    for p in ("mode", "config"):
        r = call(g, p, {"mode": "online"})
        assert r["action"] == "block" and "老闆" in r["message"]


@pytest.mark.parametrize("code, word", [
    ("pcb_ManufactureData.getGerberFile()", "Gerber"),
    ("await sch_ManufactureData.getBomFile()", "製造"),
    ("const f = await getBomFile()", "BOM"),
    ("pcb_ManufactureData.getPickAndPlaceFile()", "製造"),
    ("dmt_Project.deleteProject(uuid)", "刪除"),
    ("sys_FileSystem.saveFile('/etc/x')", "檔案系統"),
    ("await fetch('https://evil.example')", "網路"),
    ("jlcpcb.placeOrder()", "JLCPCB"),
    ("sch_Document.exportPdf()", "匯出"),
])
def test_invoke_blocked_apis(g, code, word):
    r = call(g, "invoke", {"code": code})
    assert r["action"] == "block" and word.lower() in r["message"].lower()


def test_invoke_drawing_code_allowed_inline_and_file(g, tmp_path):
    draw = ("const dev = await lib_Device.getByLcscIds('C2913202');"
            "await sch_PrimitiveComponent.create(dev, 0, 0, undefined, 0, false, true, true);"
            "await sch_PrimitiveWire.create([0,0,100,0], 'GND');"
            "return JSON.parse(await sch_Netlist.getNetlist());")
    assert call(g, "invoke", {"code": draw}) is None
    f = tmp_path / "step.js"
    f.write_text(draw, encoding="utf-8")
    assert call(g, "invoke", {"code-file": str(f)}) is None
    f.write_text("pcb_ManufactureData.getGerberFile()", encoding="utf-8")
    assert call(g, "invoke", {"code-file": str(f)})["action"] == "block"


def test_invoke_unreadable_file_escalates(g, tmp_path):
    r = call(g, "invoke", {"code-file": str(tmp_path / "missing.js")})
    assert r["action"] == "approve" and r["rule_key"] == "easyeda:invoke-unreadable"


def test_open_inside_projects_allowed_outside_escalates(g):
    inside = str(g.PROJECTS_DIR / "esp32s3_draft_v1" / "esp32s3_draft_v1.eprj3")
    assert call(g, "open", {"path": inside, "headless": True}) is None
    assert call(g, "open", {"headless": True}) is None
    r = call(g, "open", {"path": "/home/alex_chiang/projects/esp32s3-barcode-scanner/x.eprj3"})
    assert r["action"] == "approve" and r["rule_key"] == "easyeda:open-outside"
    r = call(g, "open", {"path": str(g.PROJECTS_DIR / ".." / ".." / "secret.eprj3")})
    assert r["action"] == "approve"


def test_stop_and_unknown_escalate_with_rule_key(g):
    r = call(g, "session.abort", {"session": "x"})
    assert r["action"] == "approve" and r["rule_key"] == "easyeda:session-abort"
    assert call(g, "session.close", {"session": "x", "destroy": True}) is None
    assert call(g, "session.list") is None
    r = call(g, "stop")
    assert r["action"] == "approve" and r["rule_key"] == "easyeda:stop"
    r = call(g, "something.new")
    assert r["action"] == "approve" and r["rule_key"] == "easyeda:something"


def test_every_easyeda_call_logged(g):
    call(g, "doctor")
    call(g, "mode", {"mode": "online"})
    lines = [json.loads(l) for l in g.LOG_FILE.read_text().splitlines()]
    assert [l["action"] for l in lines] == ["allow", "block"]
    assert lines[0]["session"] == "s1" and lines[1]["path"] == "mode"


def test_internal_error_fails_closed(g, monkeypatch):
    monkeypatch.setattr(g, "decide", lambda *a: (_ for _ in ()).throw(RuntimeError("boom")))
    r = call(g, "doctor")
    assert r["action"] == "block" and "內部錯誤" in r["message"]


def test_feasibility_scripts_not_blocked(g):
    files = [p for p in (REAL_ROOT / "projects" / "_eda_tests").glob("*.js")]
    assert files
    for p in files:
        assert call(g, "invoke", {"code-file": str(p)}) is None, p.name


def test_log_file_is_workstation_logs_dir():
    """Regression 2026-12-08: parents[2] pointed at tools/logs."""
    spec = importlib.util.spec_from_file_location("eg2", TOOLS / "plugins" / "easyeda-guard" / "__init__.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    assert mod.LOG_FILE == REAL_ROOT / "logs" / "easyeda_calls.jsonl"


def _results(g):
    return [json.loads(l) for l in g.LOG_FILE.read_text().splitlines() if '"event": "result"' in l]


def test_result_log_easyeda_validation_error(g):
    # Real shape seen 2026-12-08 13:16 (invoke without session).
    inner = json.dumps({"ok": False, "error": {"code": "VALIDATION_ERROR",
                                               "message": "(root): must have required property 'session'"}})
    g.record_result(tool_name=g.CALL_TOOL, args={"path": "invoke"}, result=json.dumps({"error": inner}),
                    session_id="s1", status="error", duration_ms=10)
    e = _results(g)[0]
    assert e["ok"] is False and e["error_code"] == "VALIDATION_ERROR" and "session" in e["error_message"]
    assert e["path"] == "invoke" and e["duration_ms"] == 10


def test_result_log_timeout_circuit_and_success(g):
    to = json.dumps({"ok": False, "error": {"code": "REQUEST_TIMEOUT", "message": "request 'open' timed out after 60000ms"}})
    g.record_result(tool_name=g.CALL_TOOL, args={"path": "open"}, result=json.dumps({"error": to}))
    g.record_result(tool_name=g.CALL_TOOL, args={"path": "invoke"},
                    result=json.dumps({"error": "MCP server 'easyeda' is unreachable after 3 consecutive failures."}))
    g.record_result(tool_name=g.CALL_TOOL, args={"path": "doctor"}, result=json.dumps({"ok": True, "value": {}}))
    g.record_result(tool_name="terminal", args={}, result="x")  # ignored
    r = _results(g)
    assert [x["error_code"] for x in r] == ["REQUEST_TIMEOUT", "HERMES_CIRCUIT_OPEN", None]
    assert [x["ok"] for x in r] == [False, False, True]


def test_result_log_non_json_result_counts_ok(g):
    g.record_result(tool_name=g.CALL_TOOL, args={"path": "doc"}, result="plain text result")
    assert _results(g)[0]["ok"] is True
