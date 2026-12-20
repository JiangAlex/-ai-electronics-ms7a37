"""easyeda-guard: policy gate for EasyEDA MCP calls (replaces per-call approval).

Hermes' `trust: untrusted` asks the owner on EVERY write-capable MCP call and cannot
remember "always" (2026-12-08: drawing a schematic needs dozens of calls). The EasyEDA
server is therefore configured `trust: full` and this `pre_tool_call` hook decides:

  allow     help / discover tools; call paths doctor, doc, functions, format, session,
            open inside ~/Documents/EasyEDA-Pro/projects; invoke whose code
            has no blocked API
  block     call paths mode (except mode.query) / config / activate / stop (2026-12-14: activate started a second
            EasyEDA under the agent's gateway; only the owner / Kiro start or stop EasyEDA); invoke code that exports manufacturing files,
            deletes projects/documents, touches the file system or the network, or orders
  approve   (owner decides; [a]lways is remembered per rule key) open outside the
            projects dir, invoke with unreadable --code-file, any unknown path

Fail closed: any internal error blocks the call. Every decision is appended to
~/ai-electronics/logs/easyeda_calls.jsonl.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import logging
import os
import re
from pathlib import Path

logger = logging.getLogger(__name__)

TOOL_PREFIX = "mcp__easyeda__"
CALL_TOOL = "mcp__easyeda__easyeda_pro_call"
PROJECTS_DIR = Path("/home/alex_chiang/Documents/EasyEDA-Pro/projects")
# 2026-12-15 (Redmine #157): EasyEDA projects live inside ai-electronics:
#   projects/<project>/02_schematic/easyeda/, projects/_eda_tests/easyeda/, training/easyeda/
AI_ROOT = Path(__file__).resolve().parents[3]
OPEN_DIRS = [PROJECTS_DIR, AI_ROOT / "projects" / "_eda_tests" / "easyeda", AI_ROOT / "training" / "easyeda"]


def _open_allowed(resolved: Path) -> bool:
    if any(resolved == d or d in resolved.parents for d in OPEN_DIRS):
        return True
    proj = AI_ROOT / "projects"
    for par in resolved.parents:
        if par.name == "easyeda" and par.parent.name == "02_schematic" and par.parent.parent.parent == proj:
            return True
    return False
LOG_FILE = Path(__file__).resolve().parents[3] / "logs" / "easyeda_calls.jsonl"  # ai-electronics/logs

ALLOW_PATHS = {"doctor", "doc", "functions", "format", "session", "help"}
BLOCK_PATHS = {"mode": "切換 EasyEDA 線上 / 離線模式會影響所有視窗（mode.query 查詢可以用）",
               "config": "修改 EasyEDA 專案 / 元件庫目錄與檔案存取白名單",
               "activate": "會另外開一個 EasyEDA（2026-12-14 造成兩個 EasyEDA 搶同一個設定目錄）；EasyEDA 沒開或看不到 session 時停下回報，由老闆或 Kiro 處理",
               "stop": "會關掉 EasyEDA，影響老闆和其他 Agent 正在用的視窗"}
BLOCK_CODE = [
    (re.compile(r"ManufactureData|gerber", re.I), "匯出 Gerber / 製造資料（G3、G5 未批准，Agent 一律不得輸出）"),
    (re.compile(r"\bbom\b|getBom|BomFile|PickAndPlace|\bcpl\b|getCpl", re.I), "匯出 BOM / CPL（G5 未批准，Agent 一律不得輸出）"),
    (re.compile(r"\bexport\w*\s*\(|\.export\w*\b", re.I), "匯出檔案"),
    (re.compile(r"delete(Project|Board|Document|Schematic|Pcb|Panel|Page)\b|\.removeProject", re.I), "刪除專案或文件"),
    (re.compile(r"sys_FileSystem|saveFileToFileSystem|readFileFromFileSystem", re.I), "直接讀寫檔案系統"),
    (re.compile(r"\bfetch\s*\(|XMLHttpRequest|WebSocket|sys_ClientUrl", re.I), "連線到外部網路"),
    (re.compile(r"jlcpcb|placeOrder|\border\w*\s*\(", re.I), "下單 / 連到 JLCPCB"),
]


def _norm_path(p) -> str:
    return str(p or "").strip().lower().replace("/", ".").strip(".")


def _code_text(inp: dict) -> tuple[str, str | None]:
    """All code the invoke would run: inline code plus --code-file content."""
    parts = [json.dumps(inp, ensure_ascii=False)]
    for key in ("code-file", "codeFile", "code_file", "file"):
        f = inp.get(key)
        if f:
            try:
                parts.append(Path(str(f)).expanduser().read_text(encoding="utf-8", errors="replace")[:2_000_000])
            except OSError as e:
                return "\n".join(parts), f"讀不到 code-file：{f}（{type(e).__name__}）"
    return "\n".join(parts), None


def decide(tool_name: str, args: dict) -> tuple[str, str, str | None]:
    """Return (action, reason, rule_key). action: allow | block | approve."""
    if not tool_name.startswith(TOOL_PREFIX):
        return "allow", "not easyeda", None
    if tool_name != CALL_TOOL:
        return "allow", "help / discover（唯讀）", None
    path = _norm_path(args.get("path"))
    top = path.split(".")[0] if path else ""
    inp = args.get("input") if isinstance(args.get("input"), dict) else {}
    if not top:
        return "allow", "缺少 path（Hermes 會直接報錯）", None
    if path == "mode.query":
        return "allow", "mode.query（唯讀：查目前的線上 / 離線模式）", None
    if top in BLOCK_PATHS:
        return "block", f"EasyEDA `{path}` 被擋：{BLOCK_PATHS[top]}。這個操作只能由老闆自己做。", None
    if path == "session.abort":
        return "approve", "強制關閉 EasyEDA session（可能是別的 Agent 或老闆的視窗，未存檔內容會遺失）", "easyeda:session-abort"
    if top in ALLOW_PATHS:
        return "allow", f"{path}（唯讀 / 收尾）", None
    if top == "open":
        target = inp.get("path") or inp.get("project")
        if not target:
            return "allow", "open（不帶專案）", None
        try:
            resolved = Path(str(target)).expanduser().resolve()
        except (OSError, RuntimeError):
            return "approve", f"open 路徑無法解析：{target}", "easyeda:open-outside"
        if _open_allowed(resolved):
            return "allow", f"open {resolved}", None
        return "approve", f"open 專案目錄以外的檔案：{resolved}", "easyeda:open-outside"
    if top == "invoke":
        code, err = _code_text(inp)
        if err:
            return "approve", err, "easyeda:invoke-unreadable"
        for rx, why in BLOCK_CODE:
            m = rx.search(code)
            if m:
                return "block", (f"EasyEDA invoke 被擋：{why}（程式碼含「{m.group(0)}」）。"
                                 "不要改寫或繞過；需要時寫進待確認事項請老闆處理。"), None
        return "allow", "invoke（未含禁止的 API）", None
    return "approve", f"未列入規則的 EasyEDA 指令：{path}", f"easyeda:{top}"


def _log(tool_name, args, action, reason, rule_key, session_id) -> None:
    try:
        inp = args.get("input") if isinstance(args, dict) else None
        raw = json.dumps(inp, ensure_ascii=False, sort_keys=True) if inp is not None else ""
        entry = {
            "time": dt.datetime.now().isoformat(timespec="seconds"),
            "event": "decision",
            "profile": Path(os.environ.get("HERMES_HOME", "?")).name,
            "session": session_id, "tool": tool_name,
            "path": (args or {}).get("path"), "action": action, "reason": reason,
            "rule_key": rule_key, "input_sha256": hashlib.sha256(raw.encode()).hexdigest()[:16],
            "input_head": raw[:300],
        }
        LOG_FILE.parent.mkdir(exist_ok=True)
        with LOG_FILE.open("a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except Exception:
        logger.exception("easyeda-guard: log failed")


def guard(tool_name="", args=None, session_id="", **kwargs):
    if not str(tool_name).startswith(TOOL_PREFIX):
        return None
    try:
        action, reason, rule_key = decide(str(tool_name), args if isinstance(args, dict) else {})
    except Exception as e:  # fail closed
        logger.exception("easyeda-guard: decide failed")
        action, reason, rule_key = "block", f"easyeda-guard 內部錯誤，已擋下（{type(e).__name__}）", None
    _log(tool_name, args or {}, action, reason, rule_key, session_id)
    if action == "allow":
        return None
    if action == "block":
        return {"action": "block", "message": reason}
    return {"action": "approve", "message": reason, "rule_key": rule_key}


def _error_info(result) -> tuple[bool, str | None, str | None]:
    """(ok, error_code, error_message) from an MCP tool result string.

    EasyEDA errors arrive as {"error": "<JSON text {ok:false, error:{code, message}}>"};
    Hermes' own errors (circuit breaker, missing args) are {"error": "<plain text>"}.
    """
    text = result if isinstance(result, str) else json.dumps(result, ensure_ascii=False, default=str)
    try:
        outer = json.loads(text)
    except (TypeError, ValueError):
        return True, None, None
    if not isinstance(outer, dict):
        return True, None, None
    err = outer.get("error")
    if err is None:
        inner_ok = outer.get("ok")
        if inner_ok is False and isinstance(outer.get("error"), dict):
            e = outer["error"]
            return False, e.get("code"), str(e.get("message"))[:500]
        return True, None, None
    if isinstance(err, str):
        try:
            inner = json.loads(err)
        except ValueError:
            inner = None
        if isinstance(inner, dict) and isinstance(inner.get("error"), dict):
            e = inner["error"]
            return False, e.get("code"), str(e.get("message"))[:500]
        code = "HERMES_CIRCUIT_OPEN" if "unreachable after" in err else "HERMES_ERROR"
        return False, code, err[:500]
    if isinstance(err, dict):
        return False, err.get("code"), str(err.get("message"))[:500]
    return False, "ERROR", str(err)[:500]


def record_result(tool_name="", args=None, result=None, session_id="", status=None,
                  duration_ms=None, **kwargs):
    """post_tool_call: log the outcome (ok / error code / message) of every EasyEDA call."""
    if not str(tool_name).startswith(TOOL_PREFIX):
        return None
    try:
        ok, code, msg = _error_info(result)
        entry = {
            "time": dt.datetime.now().isoformat(timespec="seconds"),
            "event": "result",
            "profile": Path(os.environ.get("HERMES_HOME", "?")).name,
            "session": session_id, "tool": tool_name,
            "path": (args or {}).get("path") if isinstance(args, dict) else None,
            "ok": ok, "error_code": code, "error_message": msg,
            "status": status, "duration_ms": duration_ms,
        }
        LOG_FILE.parent.mkdir(exist_ok=True)
        with LOG_FILE.open("a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except Exception:
        logger.exception("easyeda-guard: result log failed")
    return None


def register(ctx):
    ctx.register_hook("pre_tool_call", guard)
    ctx.register_hook("post_tool_call", record_result)
