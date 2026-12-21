#!/usr/bin/env python3
"""orgarch status web GUI (read-only).

Kiro 2026-12-13, Redmine #156. One page that shows whether each orgarch agent is
running, waiting for an approval, stuck or idle; gate status (G0-G6) and pending
items; and host state.

Read-only by design:
  * no endpoint changes anything (GET only, no forms, no buttons);
  * never reads .env / auth files; every string is passed through redact();
  * Hermes state.db is opened with SQLite mode=ro;
  * no endpoint serves project files (removed 2026-12-13 with the recent-files list).

Binds 127.0.0.1 (no login) and, with --tailscale, also the Tailscale IPv4
(Redmine #156 Q6 = Tailscale). Non-loopback clients must log in with HTTP Basic
auth; the password hash (PBKDF2) lives in ~/.config/orgarch-status/auth.json
(0600). If that file is missing the Tailscale listener refuses to start (fail
closed). Tailscale encrypts the traffic (WireGuard), so Basic auth never crosses
the network in clear text.

Usage: orgarch_status_web.py [--port 8765] [--tailscale] [--once]
       orgarch_status_web.py --set-password <user>   (asks for the password on the terminal)
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import hmac
import secrets
import json
import os
import re
import socket
import sqlite3
import subprocess
import threading
import time
import urllib.parse
import urllib.request
import urllib.error
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, "/home/alex_chiang/ai-electronics-ms7a37/tools/scripts")
import profile_names as pn  # noqa: E402  per-host profile names (host_overrides.json)
import queue_core as qc  # noqa: E402  shared queue core (CLI /queue-run + Telegram /q + this page)

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
PROJECTS = ROOT / "projects"
ACCESS_LOG = ROOT / "logs" / "web_access.jsonl"
PROFILES_DIR = Path.home() / ".hermes" / "profiles"
try:
    HOST = json.loads((ROOT / "host_overrides.json").read_text(encoding="utf-8"))
except Exception:
    HOST = {}
QA_ON = bool(HOST.get("qa_check"))
LEADS = {str(x).lower() for x in HOST.get("lead_profiles", [])}
# 2026-12-17: hosts with profile_names (MS-7A37) use the unified role names PM / HW / PCB / ME / QA / SW
_NEW_ROLES = bool(HOST.get("profile_names"))
PROFILES = [(pn.name(k), new if _NEW_ROLES else old) for k, old, new in [  # (actual profile name, role label)
    ("orgarch", "PM", "PM"),
    ("orgarch-rd", "electronics", "HW（電子／電路圖）"),
    ("orgarch-product", "pcb", "PCB Layout"),
    ("orgarch-ceo", "mechanical", "ME（機構）"),
    ("orgarch-qa", "manufacturing", "QA（檢驗＋製造）" if QA_ON else "QA（製造）"),
    ("orgarch-fw", "firmware", "SW（韌體）"),  # MS-7A37 only; skipped where the profile does not exist
]]
STUCK_SEC = 300          # running but no activity for 5 min -> suspected stuck
GATEWAY_TURN_MAX = 1800  # gateway_timeout in the profiles

# ---------------------------------------------------------------- redaction
_REDACT = [
    (re.compile(r"\b\d{6,12}:[A-Za-z0-9_-]{30,}\b"), "[telegram-token]"),
    (re.compile(r"\bsk-[A-Za-z0-9_-]{16,}\b"), "[api-key]"),
    (re.compile(r"(?i)([A-Za-z0-9_]*(?:api[_-]?key|token|secret|password|passwd|authorization))(\s*[=:]\s*)(\"?)[^\s\"',;]{6,}"),
     r"\1\2\3[redacted]"),
    (re.compile(r"(?i)X-Redmine-API-Key\S*\s*\S+"), "X-Redmine-API-Key [redacted]"),
    (re.compile(r"\b[A-Fa-f0-9]{40,}\b"), "[hex-redacted]"),
]


def redact(s) -> str:
    if s is None:
        return ""
    s = str(s)
    for rx, rep in _REDACT:
        s = rx.sub(rep, s)
    return s


# ---------------------------------------------------------------- helpers
def _ro_db(profile: str):
    p = PROFILES_DIR / profile / "state.db"
    if not p.exists():
        return None
    return sqlite3.connect(f"file:{p}?mode=ro", uri=True, timeout=2)


_UNIT_TEMPLATES = ("ms7a37-gw@{profile}.service", "hermes-gateway-{profile}.service")


def _systemctl_active(unit: str) -> str:
    """Gateway unit state for a profile.

    The ms7a37 gateways are template units (ms7a37-gw@ms7a37-pm.service),
    so the unit name has to be resolved per profile - the old code always
    asked for "hermes-gateway-<profile>.service", which does not exist and
    came back "inactive" for every profile.

    systemctl is not always callable (it can be blocked by the agent's
    deny list), so there is a fallback that looks for the gateway process.
    """
    prof = unit.replace("hermes-gateway-", "").replace(".service", "")
    prof = prof.split("@")[-1]
    out = "unknown"
    for tmpl in _UNIT_TEMPLATES:
        u = tmpl.format(profile=prof)
        try:
            r = subprocess.run(["systemctl", "--user", "is-active", u],
                               capture_output=True, text=True, timeout=5)
            state = r.stdout.strip()
            if state and state not in ("unknown", "inactive"):
                return state
            if state == "inactive":
                out = "inactive"
        except Exception:
            pass
    if _gateway_process_running(prof):
        return "active"
    return out


def _gateway_process_running(profile: str) -> bool:
    """True when a `hermes ... --profile <profile> gateway run` process exists."""
    rx = re.compile(r"(?:--profile|-p)\s+" + re.escape(profile) + r"(?:\s|$)")
    for pid, et, args in _ps():
        if "hermes" not in args:
            continue
        if "gateway" in args and "run" in args and rx.search(args):
            return True
    return False


def _ps() -> list[tuple[int, int, str]]:
    """(pid, elapsed_sec, args) for every process."""
    out = []
    try:
        r = subprocess.run(["ps", "-eo", "pid=,etimes=,args="], capture_output=True, text=True, timeout=5)
        for line in r.stdout.splitlines():
            parts = line.strip().split(None, 2)
            if len(parts) == 3 and parts[0].isdigit() and parts[1].isdigit():
                out.append((int(parts[0]), int(parts[1]), parts[2]))
    except Exception:
        pass
    return out


def _cli_chats(procs, profile: str):
    """Open interactive Hermes sessions for this profile.

    A session can be started in several shapes and all of them count:
        hermes chat --profile <p>
        hermes --resume <session-id> -p <p>
        hermes -p <p> --resume <session-id>
    The old check required the literal " chat" in the command line, so a
    resumed session was not seen at all and the profile stayed "offline"
    while it was working.
    """
    rx = re.compile(r"(?:--profile|-p)\s+" + re.escape(profile) + r"(?:\s|$)")
    res = []
    for pid, et, args in procs:
        if "hermes" not in args:
            continue
        if "gateway" in args:
            continue
        if not rx.search(args):
            continue
        # it has to be an interactive session, not some other hermes command
        if " chat" in args or "chat" in args.split()[0].lower():
            pass
        elif "--resume" in args or "-r" in args.split():
            pass
        else:
            continue
        if "pyright" in args or args.startswith("/bin/sh") or args.startswith("bash"):
            continue
        res.append({"pid": pid, "elapsed": et})
    return res


_TS = re.compile(r"^(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})")


def _tail(path: Path, nbytes: int = 300_000) -> list[str]:
    try:
        with open(path, "rb") as fh:
            fh.seek(0, 2)
            size = fh.tell()
            fh.seek(max(0, size - nbytes))
            return fh.read().decode("utf-8", "replace").splitlines()
    except Exception:
        return []


def _ts(line: str) -> float | None:
    m = _TS.match(line)
    if not m:
        return None
    try:
        return time.mktime(time.strptime(m.group(1), "%Y-%m-%d %H:%M:%S"))
    except Exception:
        return None


def _gateway_turn(profile: str) -> dict:
    """Last inbound vs last response from the gateway log."""
    last_in = last_out = None
    last_in_text = ""
    last_err = None
    for line in _tail(PROFILES_DIR / profile / "logs" / "gateway.log"):
        t = _ts(line)
        if t is None:
            continue
        if "gateway.run: inbound message" in line:
            last_in = t
            last_err = None  # a new turn started; only the latest turn's problem matters
            m = re.search(r"user=(.*?) chat=.*?msg='(.*?)'(?: reply_to_id=|$)", line)
            last_in_text = (f"{m.group(1)}：{m.group(2)}" if m else "")[:160]
        elif "gateway.run: response ready" in line or "pre_gateway_dispatch skip" in line:
            last_out = t
            if "response ready" in line:
                last_err = None
            if "pre_gateway_dispatch skip" in line and "bot-relay-guard" in line:
                last_err = (t, "交棒被 relay guard 擋下：" + line.split("reason=")[-1].split()[0])
        elif " ERROR " in line:
            last_err = (t, line[24:200])
    busy = bool(last_in and (last_out is None or last_in > last_out)
                and time.time() - last_in < GATEWAY_TURN_MAX)
    return {"busy": busy, "last_in": last_in, "last_out": last_out,
            "last_in_text": redact(last_in_text), "last_err": last_err}


def _latest_session(profile: str) -> dict | None:
    try:
        c = _ro_db(profile)
        if c is None:
            return None
        row = c.execute(
            "select id, source, title, started_at, last_activity_at, last_activity_description,"
            " tool_call_count, api_call_count, message_count, ended_at"
            " from sessions where coalesce(archived,0)=0"
            " order by coalesce(last_activity_at, started_at) desc limit 1").fetchone()
        if not row:
            return None
        sid = row[0]
        last_tool = c.execute(
            "select tool_name, timestamp from messages where session_id=? and role='tool'"
            " order by id desc limit 1", (sid,)).fetchone()
        last_msg = c.execute(
            "select role, finish_reason, timestamp from messages where session_id=?"
            " order by id desc limit 1", (sid,)).fetchone()
        last_user = c.execute(
            "select timestamp from messages where session_id=? and role='user'"
            " order by id desc limit 1", (sid,)).fetchone()
        c.close()
        return {
            "id": sid, "source": row[1], "title": redact(_clean_title(row[2])),
            "started_at": row[3], "last_activity_at": row[4] or row[3],
            "activity": redact(row[5] or ""), "tool_calls": row[6] or 0,
            "api_calls": row[7] or 0, "messages": row[8] or 0,
            "last_tool": last_tool[0] if last_tool else "",
            "last_tool_at": last_tool[1] if last_tool else None,
            "last_role": last_msg[0] if last_msg else "",
            "last_finish": (last_msg[1] or "") if last_msg else "",
            "turn_started_at": last_user[0] if last_user else row[3],
        }
    except Exception as e:
        return {"error": redact(str(e))}


def _clean_title(t) -> str:
    t = (t or "").strip()
    if t.startswith("{"):  # some titles were stored as a truncated JSON blob
        m = re.search(r'"title"\s*:\s*"([^"]*)', t)
        t = m.group(1) if m else t.strip('{}"')
        t = re.sub(r'^"?title"?:?"?', "", t)
    return t[:80]


def _max_turns(profile: str) -> int | None:
    try:
        txt = (PROFILES_DIR / profile / "config.yaml").read_text(encoding="utf-8")
        m = re.search(r"^\s+max_turns:\s*(\d+)", txt, re.M)
        return int(m.group(1)) if m else None
    except Exception:
        return None


def agent_status(procs) -> list[dict]:
    now = time.time()
    out = []
    for profile, role in PROFILES:
        if not (PROFILES_DIR / profile).exists():
            continue
        gw_state = _systemctl_active(f"hermes-gateway-{profile}.service")
        gw = _gateway_turn(profile)
        cli = _cli_chats(procs, profile)
        s = _latest_session(profile) or {}
        act_at = s.get("last_activity_at")
        age = now - act_at if act_at else None
        desc = s.get("activity", "")

        running_gw = gw["busy"]
        running_cli = bool(cli) and age is not None and age < 900 and desc != ""
        # /v1/runs (relay_queue API backend) has no gateway.log "inbound" line: use session activity
        running_api = (s.get("source") == "api_server" and age is not None and age < 120 and desc != "")
        running_cli = running_cli or running_api
        if "approval" in desc.lower() and age is not None and age < GATEWAY_TURN_MAX:
            state = "waiting"
        elif running_gw or running_cli:
            state = "stuck" if (age is not None and age > STUCK_SEC) else "running"
        elif gw_state != "active":
            state = "offline"
        else:
            state = "idle"
        cli_open = bool(cli) and state == "idle"

        note = ""
        if state == "running":
            since = gw["last_in"] if running_gw else s.get("turn_started_at")  # this turn, not the whole session
            note = f"已跑 {_dur(now - since)}" if since else ""
        elif state == "stuck":
            note = f"{_dur(age)} 沒有任何動作"
        elif state == "waiting":
            note = "等你按批准（Telegram 按鈕或終端機）"
        elif state == "offline":
            note = f"gateway {gw_state}"
        elif cli_open:
            note = "終端機對話開著，等你輸入"

        flags = []
        if profile in LEADS or pn.key(profile) in LEADS:
            flags.append("負責人模式（sub-agent 一次一個）")
        if QA_ON and pn.key(profile) == "orgarch-qa":
            flags.append("負責所有佇列任務的 QA 檢驗")
        out.append({
            "profile": profile, "role": role, "state": state, "note": note, "flags": flags,
            "gateway": gw_state, "cli": cli, "max_turns": _max_turns(profile),
            "session": s, "activity_age": age,
            "last_inbound": gw["last_in_text"] if running_gw else "",
            "last_inbound_at": gw["last_in"],
            "last_problem": ({"at": gw["last_err"][0], "text": redact(gw["last_err"][1])}
                             if gw["last_err"] and now - gw["last_err"][0] < 6 * 3600 else None),
        })
    return out


def _dur(sec) -> str:
    if sec is None:
        return ""
    sec = int(max(0, sec))
    if sec < 60:
        return f"{sec} 秒"
    if sec < 3600:
        return f"{sec // 60} 分"
    return f"{sec // 3600} 小時 {sec % 3600 // 60} 分"


# ---------------------------------------------------------------- gates
def _projects() -> list[Path]:
    return sorted(p for p in PROJECTS.iterdir()
                  if p.is_dir() and not p.name.startswith(("_", ".")) and p.name != "PROJECT_TEMPLATE"
                  and (p / "GATES.md").exists())


def gate_status() -> list[dict]:
    res = []
    for p in _projects():
        rows = []
        try:
            for line in (p / "GATES.md").read_text(encoding="utf-8").splitlines():
                if not re.match(r"^\|\s*G[0-6]\s*\|", line):
                    continue
                cells = [c.strip() for c in line.strip().strip("|").split("|")]
                if len(cells) < 8:
                    continue
                pending = re.sub(r"\*\*|`", "", cells[7])
                rows.append({"gate": cells[0], "name": cells[1], "status": cells[3],
                             "by": cells[4], "date": cells[5], "pending": redact(pending)})
        except Exception as e:
            rows.append({"gate": "?", "name": "讀取失敗", "status": redact(str(e)), "by": "", "date": "",
                         "pending": ""})
        res.append({"project": p.name, "rows": rows})
    # Which gate can the owner start right now, and which already has a
    # queue. The gate row itself is the entry point: the request is built
    # from GATES.md when the owner presses it.
    #
    # A gate depends on the one before it: G1 works from the approved G0
    # spec, so G1 must not be startable while G0 is still open. G0 has no
    # predecessor and is always startable.
    for pr in res:
        approved = set()
        for r in pr["rows"]:
            if r["status"].strip() == "已批准":
                approved.add(r["gate"])
        for r in pr["rows"]:
            g = r["gate"]
            rq_name = qc.gate_request_name(pr["project"], g) if g in qc.GATE_TABLE else ""
            rq_file = (ROOT / "logs" / "queue" / "requests" / f"{rq_name}.json")
            r["queue"] = rq_name if rq_file.exists() else ""
            r["running"] = bool(rq_file.exists() and _gate_queue_running(rq_name))
            if g in qc.GATE_TABLE and g != "G0":
                idx = qc.GATE_TABLE_ORDER.index(g)
                prev = qc.GATE_TABLE_ORDER[idx - 1]
                r["needs"] = prev
                r["blocked_by"] = "" if prev in approved else prev
            else:
                r["needs"] = ""
                r["blocked_by"] = ""
            r["startable"] = bool(g in qc.GATE_TABLE
                                  and r["status"].strip() != "已批准"
                                  and not rq_file.exists()
                                  and not r["blocked_by"])
    return res


def _gate_queue_running(rq_name: str) -> bool:
    """True when the queue of a gate is still running."""
    if not rq_name:
        return False
    spath = ROOT / "logs" / "queue" / f"{rq_name}.state.json"
    if not spath.exists():
        return False
    try:
        st = json.loads(spath.read_text(encoding="utf-8"))
    except Exception:
        return False
    if st.get("status") != "running":
        return False
    pid = st.get("pid")
    return bool(pid) and Path(f"/proc/{pid}").exists()


# ---------------------------------------------------------------- host
def host_status(procs) -> dict:
    try:
        up = float(Path("/proc/uptime").read_text().split()[0])
    except Exception:
        up = None
    try:
        load = Path("/proc/loadavg").read_text().split()[:3]
    except Exception:
        load = []
    owners = [{"pid": pid, "elapsed": et} for pid, et, a in procs
              if re.search(r"easyeda-pro(\s.*)?\s--owner(\s|$)", a) and not a.startswith(("grep", "bash", "/bin/sh"))]
    try:
        st = os.statvfs(str(ROOT))
        disk_free = st.f_bavail * st.f_frsize / 1e9
    except Exception:
        disk_free = None
    mcp = [{"pid": pid} for pid, et, a in procs if re.search(r"easyeda-pro\s.*--mcp(\s|$)", a)]
    bridge = None
    try:  # easyeda-api bridge (localhost only, read-only health probe)
        import urllib.request
        with urllib.request.urlopen("http://127.0.0.1:49620/health", timeout=2) as r:
            bj = json.loads(r.read().decode())
            bridge = {"status": bj.get("status"), "eda_connected": bj.get("edaConnected"),
                      "windows": bj.get("edaWindowCount")}
    except Exception:
        pass
    hb = ""
    hbf = Path.home() / "heartbeat" / time.strftime("hb-%Y%m%d.log")
    if hbf.exists():
        lines = _tail(hbf, 2000)
        hb = redact(lines[-1][:160]) if lines else ""
    name = socket.gethostname()
    features = {"qa_check": QA_ON, "leads": sorted(LEADS),
                "names": [f"{k}→{v}" for k, v in pn.NAMES.items() if k != v]}
    return {"name": name, "uptime": _dur(up) if up else "", "load": load, "features": features,
            "easyeda_owners": owners, "easyeda_mcp": mcp, "bridge": bridge, "heartbeat": hb,
            "disk_free_gb": round(disk_free, 1) if disk_free else None,
            "other_host": "" if "7a37" in name.lower() else "MS-7A37：見 http://100.70.162.36:8765/"}


# ---------------------------------------------------------------- snapshot
def attention(agents, gates) -> list[dict]:
    """Only what the owner has to act on.

    Agent states (stuck / offline / running) are shown in the Agent table below,
    so they are not repeated here - this list is for decisions and actions only.
    """
    items = []
    for a in agents:
        if a["last_problem"]:   # an error, not a state; not shown anywhere else
            items.append({"kind": "problem", "text": f"{a['role']}：{a['last_problem']['text']}",
                          "at": a["last_problem"]["at"]})
    for g in gates:
        for r in g["rows"]:
            if r["status"] != "已批准" and r["pending"]:
                items.append({"kind": "pending", "text": f"{g['project']} {r['gate']} 待確認事項",
                              "detail": r["pending"]})
    return items


_cache = {"t": 0.0, "data": None}
_lock = threading.Lock()


def _req_of(state: dict) -> dict:
    """The request json a state file belongs to."""
    try:
        rf = state.get("queue_file") or ""
        if rf and Path(rf).exists():
            return json.loads(Path(rf).read_text(encoding="utf-8"))
    except Exception:
        pass
    return {}


def queue_status() -> list[dict]:
    """State files written by relay_queue.py (logs/queue/*.state.json), newest first."""
    out = []
    d = ROOT / "logs" / "queue"
    for f in sorted(d.glob("*.state.json"), key=lambda x: -x.stat().st_mtime)[:10] if d.exists() else []:
        try:
            q = json.loads(f.read_text(encoding="utf-8"))
        except Exception:
            continue
        if q.get("dry_run"):
            continue  # self-tests
        # Self-test requests are regression evidence for the guard rails,
        # not work the owner runs. Their requests live outside
        # logs/queue/requests/ now, and they must not show up in the
        # 佇列狀態 panel either - they are neither pending work nor
        # something to approve.
        req = _req_of(q)
        if req.get("selftest"):
            continue
        if "selftests" in str(q.get("queue_file") or ""):
            continue
        if q.get("status") in ("done", "failed") and time.time() - (q.get("updated") or 0) > 24 * 3600:
            continue  # old finished queues (e.g. 12-13 trials) only hide the real picture
        alive = bool(q.get("pid")) and Path(f"/proc/{q['pid']}").exists()
        status = q.get("status", "")
        if status == "running" and not alive:
            status = "failed"
        sg = q.get("stage") or {}
        revs = sg.get("reviews") or []
        rets = {"QA": sum(1 for r in revs if r.get("by") == "QA" and r.get("result") == "fail"),
                "PM": sum(1 for r in revs if r.get("by") != "QA" and r.get("result") == "fail")}
        last_by = next((("QA" if r.get("by") == "QA" else "PM") for r in reversed(revs) if r.get("result") == "fail"), "")
        on = q.get("owner_needed") or {}
        # What did this queue really achieve? The state file lies when the
        # agent wrote the deliverables and then died waiting for approval.
        prog = qc.real_progress(_req_of(q))
        note = ""
        if q.get("status") == "failed":
            # A run that failed stays failed even when its output files are on
            # disk: the queue never accepted the result (e.g. the QA check
            # failed). Reporting "done" here would hide a real failure.
            status = "failed"
        elif prog["total"]:
            if prog["done"]:
                status = "done"
            elif status in ("running", "waiting_approval", "waiting_owner",
                            "waiting_answer") and not alive:
                status = "failed"
                note = (f"程序已停止，產出缺 {prog['total'] - prog['have']} 個："
                        + "、".join(prog["missing"][:3]))
        out.append({"name": redact(q.get("name", "")), "status": status, "updated": q.get("updated"),
                    "summary": qc._request_summary(_req_of(q)),
                    "have": prog["have"], "total": prog["total"],
                    "missing": prog["missing"], "note": note,
                    "owner_needed": ({"baton": redact(on.get("baton", "")),
                                      "command": redact((on.get("commands") or [on.get("command", "")])[0])[:200]}
                                     if on and status == "waiting_owner" else None),
                    "host": q.get("host", ""), "mode": q.get("mode", "batons"), "project": q.get("project", ""),
                    "stage": ({"gate": sg.get("gate", ""), "phase": sg.get("phase", ""), "attempt": sg.get("attempt", 0),
                               "gates": q.get("gates", []), "returns": rets, "last_by": last_by}
                              if q.get("mode") == "stages" else None),
                    "batons": [{"id": redact(b.get("id", "")), "profile": b.get("profile", ""),
                                "status": ("done" if prog["done"] else b.get("status", "")),
                                "note": ("" if prog["done"] else redact(b.get("note", ""))),
                                "started": b.get("started"), "ended": b.get("ended"),
                                "easyeda": b.get("easyeda", False),
                                "qa": b.get("qa") or "", "qa_of": redact(b.get("qa_of") or ""),
                                "qa_report": redact(Path(b["qa_report"]).name) if b.get("qa_report") else "",
                                "approval": ({"command": redact(b["approval"].get("command", ""))}
                                             if b.get("approval") else None)} for b in q.get("batons", [])]})
    return out


def queue_attention(qs) -> list[dict]:
    """Owner actions only. Baton states (failed / stuck) are in the queue table
    below; command approvals have their own section with buttons."""
    items = []
    pd = ROOT / "logs" / "queue" / "pending"
    for f in sorted(pd.glob("flash__*.json")) if pd.exists() else []:
        try:
            x = json.loads(f.read_text(encoding="utf-8"))
        except Exception:
            continue
        items.append({"kind": "waiting", "text": f"韌體燒錄申請（{redact(x.get('env', ''))}）等你批准，請在 {x.get('host', '')} "
                      "執行 relay_queue.py approve，或私訊 PM /q approve", "detail": redact(x.get("command", ""))})
    qd = ROOT / "logs" / "queue" / "questions"
    for f in sorted(qd.glob("*.json")) if qd.exists() else []:
        try:
            x = json.loads(f.read_text(encoding="utf-8"))
        except Exception:
            continue
        if x.get("dry_run"):
            continue
        items.append({"kind": "answer", "text": f"佇列 {redact(x.get('queue', ''))}：{x.get('gate', '')} 有 "
                      f"{len(x.get('questions', []))} 題等你回答，請在 {x.get('host', '')} 執行 relay_queue.py answer，或私訊 PM /q answer",
                      "detail": "\n".join(redact(f"{y.get('id', '')}：{y.get('text', '')}") for y in x.get("questions", []))})
    for q in qs:
        # queues with a problem are listed in the "等待批准" section (with the
        # buttons or the instruction box), so they are not repeated here.
        if q["status"] == "waiting_owner" and q.get("stage"):
            sg = q["stage"]
            why = ("已到 G6，只有老闆能批准" if sg["gate"] == "G6" else
                   f"{sg['gate']} 退回 {sg['attempt'] - 1} 次仍未通過" + (f"（最後由 {sg['last_by']} 退回）" if sg.get("last_by") else ""))
            items.append({"kind": "owner", "text": f"佇列 {q['name']}：{why}，請在 {q['host']} 執行 relay_queue.py gate"})
    return items



# ---------------------------------------------------------------- approvals (2026-12-20)
# The web GUI can answer one kind of pending request: a /v1/runs command approval
# raised by relay_queue.py. Only "once" and "deny" are offered on purpose:
#   * "session" / "always" would keep a rule alive for the rest of the run,
#     so a single careless click could approve many later commands;
#   * firmware flash (kind="flash") is NOT answerable here - the flash itself
#     has to run in the agent process, so the web GUI only reports it.
API_FILE = Path.home() / ".config" / "ms7a37-queue" / "api.json"
PENDING_DIR = ROOT / "logs" / "queue" / "pending"
AUDIT_FILE = ROOT / "logs" / "queue" / "approvals_audit.jsonl"
# The web page offers the same choices as the CLI. "once" is first and
# is what the owner normally wants; "session" / "always" exist so a
# queue can finish without the owner clicking once per command.
APPROVAL_CHOICES = ("once", "session", "always", "deny")
CHOICE_ZH = {"once": "允許這一次", "session": "這個任務都允許",
             "always": "永遠允許", "deny": "拒絕"}
CHOICE_WARN = {
    "once": "只放行這一條指令，下一條不同型態的指令還是會再問。",
    "session": "這個任務剩下的指令都會自動放行，包括現在還沒出現的。",
    "always": "永久寫進這個 profile 的允許清單，以後每個任務都自動放行這型指令。",
    "deny": "不執行這條指令，棒次會停下等你處理。",
}


def _api_config(profile: str) -> dict | None:
    try:
        return json.loads(API_FILE.read_text(encoding="utf-8")).get(profile)
    except Exception:
        return None


# The approval / instruction logic lives in queue_core.py so that the CLI
# /queue-run command, the Telegram /q hook and this page behave identically.
pending_approvals = qc.pending_approvals
answer_approval = qc.answer_approval
queue_inputs = qc.queue_inputs
send_instruction = qc.send_instruction
list_requests = qc.list_requests


def run_queue(request_id: str) -> tuple[int, str]:
    """Start a PM-written request from this page (same core as /queue-run)."""
    rid = (request_id or "").strip()
    if not qc.QUEUE_RE.match(rid):
        return 400, "request 名稱不合法"
    msg = qc.run_queue(rid)
    code = 200 if not msg.startswith("❌") else 400
    qc._audit({"at": time.time(), "queue": rid, "source": "web_gui",
               "result": "ok" if code == 200 else "rejected",
               "message": redact(msg)[:400]})
    return code, msg


def create_project(name: str) -> tuple[int, str]:
    """Create a new project from this page.

    The name becomes the directory under projects/ and the key every gate
    request is built from, so it is set here rather than guessed later.
    """
    msg = qc.create_project(name)
    code = 200 if not msg.startswith("❌") else 400
    if code == 200:
        qc._audit({"at": time.time(), "queue": "", "source": "web_gui_project",
                   "gate": "", "project": (name or "").strip(), "result": "ok",
                   "message": redact(msg)[:400]})
    return code, msg


def start_gate(project: str, gate: str) -> tuple[int, str]:
    """Start one gate of one project from this page.

    The request is built from the project's GATES.md at the moment the
    owner presses the button, so the scope of the work is the gate's own
    definition and not something the PM wrote on the side.
    """
    proj = (project or "").strip()
    g = (gate or "").strip().upper()
    if not proj or not qc.QUEUE_RE.match(proj):
        return 400, "專案名不合法"
    if g not in qc.GATE_TABLE:
        return 400, "關卡要是 G0～G6"
    msg = qc.start_gate(proj, g)
    code = 200 if not msg.startswith("❌") else 400
    qc._audit({"at": time.time(), "queue": qc.gate_request_name(proj, g), "source": "web_gui_gate",
               "gate": g, "project": proj,
               "result": "ok" if code == 200 else "rejected",
               "message": redact(msg)[:400]})
    return code, msg


# ---------------------------------------------------------------- progress / next steps (2026-12-15, Redmine #157)
ZONE_RX = re.compile(r"_z(\d)_spec_v([\d.]+)_(\d{8})\.result\.json$")
ASK_RX = re.compile(r"(待老闆裁示?|要老闆裁|待老闆答覆|請老闆裁?示?|提請老闆)")


# 2026-12-15 (owner): HW questions belong to HW, SW to SW; only ask what the current gate needs.
DOMAINS = [  # first match wins
    ("mech", re.compile(r"禁布|散熱片|承托|凸台|D-179|M-1|機構|外殼|殼|IP5|天線窗|袋|板緣|走廊|落位")),
    ("pcb", re.compile(r"D-206|L5|疊層|層別|Layout|佈局|走線|via|阻抗|DRC")),
    ("sw", re.compile(r"韌體|軟體|容量|量化|SW|驅動|可插拔儲存需求")),
    ("hw", re.compile(r"器件|腳位|網路|電阻|R\d|電容|電源域|SD_CD|FLASH|U\d|封裝|料號|原理圖|ERC|網表|GPIO")),
]
GATE_DOMAIN = {"G0": {"req"}, "G1": {"hw", "sw"}, "G2": {"hw"}, "G3": {"pcb"}, "G4": {"mech"}, "G5": {"mfg"}}
DOMAIN_LABEL = {"hw": "電路圖（HW）", "sw": "韌體（SW）", "pcb": "PCB（G3）", "mech": "機構（G4）", "other": "其他"}


def classify_asks(text: str) -> list[dict]:
    body = re.sub(r"^(待老闆裁示?|要老闆裁|待老闆答覆|請老闆裁?示?|提請老闆)[：:]?", "", text).split("。")[0]  # the list ends at the first 。; what follows is status text
    items = [x.strip(" ：:　") for x in re.split(r"[；;、]|(?=Q\d+\s)", body) if x.strip(" ：:　")]
    out = []
    for it in items:
        it = re.split(r"@\w+_bot|本棒未|G\d 維持", it)[0].strip()
        if len(it) < 3:
            continue
        dom = next((d for d, rx in DOMAINS if rx.search(it)), "other")
        out.append({"domain": dom, "text": it[:140]})
    return out


def _ago(t) -> str:
    return _dur(time.time() - t) + "前" if t else ""


def zone_progress(p: Path) -> list[dict]:
    d = p / "02_schematic" / "drafts"
    best = {}
    for f in d.glob("*_z[0-9]_spec_v*_*.result.json") if d.exists() else []:
        m = ZONE_RX.search(f.name)
        if m:
            z, mt = int(m.group(1)), f.stat().st_mtime
            if z not in best or mt > best[z][0]:
                best[z] = (mt, f, m.group(2))
    names = {}
    for f in (p / "02_schematic" / "easyeda").glob("*/sch/*/Z[0-9]_*.esch2"):
        m = re.match(r"Z(\d)_(.+)\.esch2$", f.name)
        if m and "bloated" not in f.name:
            names[int(m.group(1))] = m.group(2)
    if not best and not names:
        return []
    voided = {}
    revoked = set()   # 2026-12-16: a later row 「撤銷 D-xxx」 (e.g. D-250 revokes D-248) lifts that void
    try:  # latest DECISIONS row that mentions the zone together with 作廢
        for line in (p / "DECISIONS.md").read_text(encoding="utf-8").splitlines():
            m = re.match(r"^\|\s*(D-\d+)\s*\|", line)
            if m:
                line = line.replace("**", "")
                revoked.update(re.findall(r"撤銷\s*(D-\d+)", line))
                for z in range(1, 8):
                    if re.search(rf"Z{z}(?!\d)[^|]{{0,90}}(?:全部作廢|整區作廢)(?!」)", line):
                        voided[z] = m.group(1)
        voided = {z: d for z, d in voided.items() if d not in revoked}
    except Exception:
        pass
    rows = []
    for z in range(1, 8):
        row = {"z": z, "name": names.get(z, ""), "state": "todo"}
        if z in best:
            mt, f, ver = best[z]
            try:
                r = json.loads(f.read_text(encoding="utf-8"))
            except Exception:
                r = {}
            row.update(state="drawn" if r.get("ok") else "failed", version="v" + ver, at=mt,
                       parts=len(r.get("parts", [])), wires=r.get("wires"), labels=r.get("labels"),
                       fallback=len(r.get("label_fallback", [])), problems=len(r.get("problems", [])))
        if z in voided:
            row["voided"] = voided[z]
        rows.append(row)
    return rows


def recent_handoffs(limit: int = 10) -> list[dict]:
    """Group-flow hand-offs: every inbound message in the agents' gateway logs (last 24 h)."""
    cutoff, rows = time.time() - 24 * 3600, []
    for profile, role in PROFILES:
        if not (PROFILES_DIR / profile).exists():
            continue
        for line in _tail(PROFILES_DIR / profile / "logs" / "gateway.log", 800_000):
            if "gateway.run: inbound message" not in line:
                continue
            t = _ts(line)
            if not t or t < cutoff:
                continue
            m = re.search(r"user=(.*?) chat=.*?msg='(.*?)'(?: reply_to_id=|$)", line)
            if m:
                who = "老闆" if "Chiang" in m.group(1) else m.group(1)
                rows.append({"at": t, "to": role, "from": who, "text": redact(m.group(2))[:110]})
    rows.sort(key=lambda r: -r["at"])
    return rows[:limit]


def last_reports(agents) -> list[dict]:
    out = []
    for a in agents:
        try:
            c = _ro_db(a["profile"])
            row = c.execute("select content, timestamp from messages where role='assistant' and coalesce(content,'')<>''"
                            " order by timestamp desc limit 1").fetchone() if c else None
            if c:
                c.close()
        except Exception:
            row = None
        if not row:
            continue
        text = redact(re.sub(r"\s+", " ", row[0])).replace("**", "")
        ms = list(ASK_RX.finditer(text))
        out.append({"role": a["role"], "profile": a["profile"], "at": row[1], "text": text[:900],
                    "asks": text[ms[-1].start():ms[-1].start() + 600] if ms else ""})
    return out


def progress(agents, gates) -> list[dict]:
    res = []
    handoffs = recent_handoffs()
    reports = last_reports(agents)
    busy = [a["role"] for a in agents if a["state"] in ("running", "stuck", "waiting")]
    last_act = max([h["at"] for h in handoffs] + [r["at"] for r in reports if r["at"]] + [0])
    def _mt(g):
        try:
            return (PROJECTS / g["project"] / "GATES.md").stat().st_mtime
        except Exception:
            return 0
    active = max(gates, key=_mt)["project"] if gates else ""
    for g in gates:
        p = PROJECTS / g["project"]
        is_active = g["project"] == active
        cur = next((r for r in g["rows"] if r["status"] != "已批准"), None)
        zones = zone_progress(p)
        steps = []
        if cur:
            steps.append(f"目前關卡：{cur['gate']} {cur['name']}（{cur['status']}）")
        if is_active and busy:
            steps.append("正在工作：" + "、".join(busy) + "；等它們做完。")
        elif is_active and last_act:
            steps.append(f"目前沒有 Agent 在工作（最後動作 {_ago(last_act)}）。群組流程要老闆或 PM 再發言才會繼續。")
        todo = [z["z"] for z in zones if z["state"] != "drawn" and not z.get("voided")]
        voided = [f"Z{z['z']}（{z['voided']}）" for z in zones if z.get("voided")]
        if zones and todo:
            steps.append("G2 還沒畫：" + "、".join(f"Z{z}" for z in todo) + "；PM 要依序派給 electronics。")
        if voided:
            steps.append("已作廢、要重畫：" + "、".join(voided) + "；等老闆裁示新方案後再派。")
        if zones and not todo and not voided:
            steps.append("Z1～Z7 都已畫完：下一步是 PM 驗收、ERC，再由 PM 批准 G2。")
        asks = {"now": [], "sw": [], "later": []}
        gate_dom = GATE_DOMAIN.get(cur["gate"], {"hw"}) if cur else {"hw"}
        for r in reports if is_active else []:
            for a in classify_asks(r["asks"]) if r["asks"] else []:
                a["from"] = r["role"]
                if a["domain"] in gate_dom:
                    asks["now"].append(a)
                elif a["domain"] == "sw":
                    asks["sw"].append(a)
                else:
                    asks["later"].append(a)
        res.append({"project": g["project"], "steps": steps, "zones": zones, "active": is_active, "asks": asks,
                    "gate_label": (cur["gate"] if cur else ""),
                    "handoffs": handoffs if is_active else [], "reports": reports if is_active else []})
    return res


def snapshot() -> dict:
    with _lock:
        if _cache["data"] and time.time() - _cache["t"] < 5:
            return _cache["data"]
        procs = _ps()
        agents = agent_status(procs)
        gates = gate_status()
        data = {"generated_at": time.time(), "agents": agents, "gates": gates,
                "attention": attention(agents, gates) + queue_attention(qs := queue_status()), "queues": qs,
                "progress": progress(agents, gates), "host": host_status(procs)}
        _cache.update(t=time.time(), data=data)
        return data


# ---------------------------------------------------------------- web
PAGE = """<!doctype html>
<html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>orgarch ms7a37 狀態</title>
<link rel="stylesheet" href="/style.css"></head>
<body>
<header class="bar"><span class="brand">orgarch ms7a37 狀態</span>
<span class="muted" style="font-size:var(--t-xs)">資料根：/home/alex_chiang/ai-electronics-ms7a37（與權威站 ai-electronics:8765 分開）</span>
<span id="meta" class="muted">讀取中</span></header>
<main>
<section><h2>Agent</h2>
<div class="panel"><div class="panel-hd"><span class="screw"></span><span class="screw"></span>
 <span>Agent 狀態面板</span><span class="screw"></span><span class="screw"></span></div>
 <div class="panel-bd" id="agents"></div></div></section>
<section><h2>關卡</h2>
<div class="panel"><div class="panel-hd"><span class="screw"></span><span class="screw"></span>
 <span>關卡狀態面板</span><span class="screw"></span><span class="screw"></span></div>
 <div class="panel-bd" id="gates"></div></div></section>
<section><h2>進度與下一步</h2><div id="progress"></div></section>
<section><h2>佇列狀態</h2><div id="queues"></div></section>
<section><h2>啟動佇列</h2><div id="requests"></div></section>
<section><h2>主機</h2><div id="host"></div></section>
</main>
<script src="/app.js"></script></body></html>
"""

CSS = """
:root{--bg:#eceff3;--surface:#ffffff;--line:#c8d0d8;--text:#16202a;--muted:#4a5763;--accent:#1f4e79;
--ok:#17663a;--ok-bg:#e3f4e9;--warn:#7a4f00;--warn-bg:#fff1cc;--bad:#a11d12;--bad-bg:#fde4e1;--idle-bg:#e4e9ee;
--t-lg:26px;--t-md:17px;--t-sm:15px;--t-xs:13.5px;
--led-on:#e5484d;--led-off:#9aa6b2;--led-warn:#f0b429;--led-bad:#ef4444;--led-idle:#2f7fd8;
--panel:linear-gradient(180deg,#ffffff 0%,#f7f9fb 100%);
--panel-dark:linear-gradient(180deg,#222b34 0%,#1a222a 100%);
font-family:system-ui,-apple-system,"Noto Sans CJK TC","Noto Sans TC","Microsoft JhengHei",sans-serif}
@media (prefers-color-scheme:dark){:root{--bg:#11161b;--surface:#182029;--line:#2b3540;--text:#e6ebef;--muted:#a7b3be;
--accent:#8cb8e6;--ok:#7fd6a0;--ok-bg:#173326;--warn:#f0c46a;--warn-bg:#3a2e10;--bad:#ff9a8f;--bad-bg:#3d1a17;--idle-bg:#232c35;
--led-on:#ff6369;--led-off:#3d4954;--led-warn:#fbbf24;--led-bad:#f87171;--led-idle:#5aa3e8;
--panel:linear-gradient(180deg,#1c242c 0%,#161d24 100%);--panel-dark:linear-gradient(180deg,#141b22 0%,#0f151a 100%)}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--text);font-size:var(--t-sm);line-height:1.5;font-variant-numeric:tabular-nums}
.bar{position:sticky;top:0;display:flex;gap:16px;align-items:baseline;justify-content:space-between;
padding:14px 24px;background:var(--surface);border-bottom:1px solid var(--line)}
.brand{font-size:var(--t-lg);font-weight:750;letter-spacing:-.03em;color:var(--accent);line-height:1.1}
main{max-width:1200px;margin:0 auto;padding:8px 24px 48px}
section{margin-top:32px}
h2{font-size:var(--t-md);font-weight:650;letter-spacing:-.01em;margin:0 0 10px}
.muted{color:var(--muted);font-size:var(--t-xs)}
.scroll{overflow-x:auto;background:var(--surface);border:1px solid var(--line);border-radius:6px}
table{width:100%;border-collapse:collapse}
th,td{text-align:left;padding:8px 10px;border-bottom:1px solid var(--line);vertical-align:top}
th{font-size:var(--t-xs);color:var(--muted);font-weight:600}
tr:last-child td{border-bottom:none}
.num{text-align:right;white-space:nowrap}
.st{display:inline-block;padding:1px 8px;border-radius:4px;font-weight:600;white-space:nowrap}
.st-running{color:var(--ok);background:var(--ok-bg)}
.st-waiting,.st-answer,.st-owner{color:var(--warn);background:var(--warn-bg)}
.st-stuck,.st-offline,.st-problem{color:var(--bad);background:var(--bad-bg)}
.st-idle,.st-pending{color:var(--muted);background:var(--idle-bg)}
.list{background:var(--surface);border:1px solid var(--line);border-radius:6px}
.item{padding:8px 12px;border-bottom:1px solid var(--line)}
.item:last-child{border-bottom:none}
details summary{cursor:pointer;color:var(--accent)}
details pre,pre.view{white-space:pre-wrap;word-break:break-word;font-size:var(--t-xs);margin:6px 0 0}
a{color:var(--accent)}
a:focus-visible,summary:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
button{font:inherit;font-size:var(--t-sm);padding:6px 14px;border-radius:6px;border:1px solid var(--line);
background:var(--surface);color:var(--text);cursor:pointer;margin-right:8px}
button:hover:not(:disabled){border-color:var(--accent)}
button:disabled{opacity:.5;cursor:default}
.btn-ok{color:var(--ok);background:var(--ok-bg);border-color:var(--ok)}
.btn-no{color:var(--bad);background:var(--bad-bg);border-color:var(--bad)}
.gate{display:grid;grid-template-columns:48px 1fr auto;gap:8px;align-items:start}
.small{font-size:var(--t-xs);color:var(--muted)}
textarea.inp,select.inp{font:inherit;font-size:var(--t-sm);width:100%;margin-top:6px;padding:6px 8px;
border:1px solid var(--line);border-radius:6px;background:var(--surface);color:var(--text)}
.empty{padding:10px 12px;color:var(--muted)}
/* ---- pending approvals: a vertical stack, never a wide horizontal band ---- */
.approval-inline{grid-column:1/-1;margin-top:8px;border-left:3px solid var(--warn);
padding:8px 10px;background:var(--warn-bg);border-radius:0 6px 6px 0}
.approval-item+.approval-item{margin-top:10px;padding-top:10px;border-top:1px solid rgba(0,0,0,.1)}
.approval-item details{margin:0}
.approval-item summary{cursor:pointer;font-weight:600;color:var(--warn)}
/* the command is the tall part: wrap it, cap the height, let it scroll */
.approval-item pre{margin:6px 0 0;padding:8px 10px;border-radius:6px;
background:var(--surface);border:1px solid var(--line);
font-family:ui-monospace,"SF Mono",Menlo,Consolas,monospace;
font-size:var(--t-xs);line-height:1.55;white-space:pre-wrap;word-break:break-word;
overflow-wrap:anywhere;max-height:180px;overflow:auto}
.approval-item .small{margin-top:6px}
.approval-item .act{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-top:8px}
.approval-item .act button{margin-right:0}
/* ---- industrial panel + LED indicators ---- */
.panel{background:var(--panel);border:1px solid var(--line);border-radius:8px;
box-shadow:0 1px 0 rgba(255,255,255,.6) inset,0 1px 3px rgba(16,24,32,.08)}
.panel-hd{display:flex;align-items:center;gap:10px;padding:9px 14px;
background:var(--panel-dark);color:#e8eef4;border-radius:8px 8px 0 0;
font-weight:600;letter-spacing:-.01em;font-size:var(--t-sm)}
.panel-hd .screw{width:6px;height:6px;border-radius:50%;background:#5a6672;
box-shadow:0 0 0 1px rgba(255,255,255,.18) inset}
.panel-bd{padding:10px 12px}
/* ---- LCE master lamp: the overall agent status ---- */
/* one big lens with a glow, plus a label plate beside it */
.lce{margin:0 0 10px;padding:12px 14px;border-radius:8px;
background:linear-gradient(180deg,var(--panel-dark) 0%,#1b242d 100%);
border:1px solid #0d141a;display:flex;align-items:center;gap:16px;
box-shadow:0 2px 6px rgba(8,14,20,.35),0 1px 0 rgba(255,255,255,.07) inset}
.lce .lamp{position:relative;width:38px;height:38px;border-radius:50%;flex:0 0 auto;
background:radial-gradient(circle at 34% 28%,#fff 0%,var(--led-off) 45%,#4c5661 100%);
box-shadow:0 0 0 3px rgba(0,0,0,.45) inset,0 0 0 1px rgba(255,255,255,.12) inset,0 2px 4px rgba(0,0,0,.5)}
.lce .lamp.on{background:radial-gradient(circle at 34% 28%,#fff 0%,var(--led-on) 36%,#a32424 100%);
box-shadow:0 0 0 3px rgba(0,0,0,.45) inset,0 0 0 1px rgba(255,255,255,.12) inset,0 0 16px 5px color-mix(in srgb,var(--led-on) 60%,transparent)}
.lce .lamp.warn{background:radial-gradient(circle at 34% 28%,#fff 0%,var(--led-warn) 36%,#a8791a 100%);
box-shadow:0 0 0 3px rgba(0,0,0,.45) inset,0 0 0 1px rgba(255,255,255,.12) inset,0 0 16px 5px color-mix(in srgb,var(--led-warn) 55%,transparent)}
.lce .lamp.bad{background:radial-gradient(circle at 34% 28%,#fff 0%,var(--led-bad) 36%,#a32424 100%);
box-shadow:0 0 0 3px rgba(0,0,0,.45) inset,0 0 0 1px rgba(255,255,255,.12) inset,0 0 18px 6px color-mix(in srgb,var(--led-bad) 65%,transparent)}
.lce .lamp.idle{background:radial-gradient(circle at 34% 28%,#fff 0%,var(--led-idle) 38%,#1d4d85 100%);
box-shadow:0 0 0 3px rgba(0,0,0,.45) inset,0 0 0 1px rgba(255,255,255,.12) inset,0 0 8px 2px color-mix(in srgb,var(--led-idle) 40%,transparent)}
.lce .lce-txt{display:flex;flex-direction:column;gap:3px;min-width:0}
.lce .lce-state{color:#eef4f9;font-weight:650;font-size:var(--t-sm);letter-spacing:-.01em}
.lce .lce-note{color:#a8b8c6;font-size:var(--t-xs)}
/* the counters are plain text, not decorative capsules */
.lce .lce-counts{margin-left:auto;display:flex;gap:14px;flex-wrap:wrap;justify-content:flex-end;
color:#b9c7d4;font-size:var(--t-xs)}
.lce .chip{display:inline-flex;align-items:center;gap:6px;color:#cfdae4}
/* the LED itself: a lens with a lit core and a glow */
.led{display:inline-block;width:11px;height:11px;border-radius:50%;flex:0 0 auto;
background:radial-gradient(circle at 35% 30%,#fff 0%,var(--led-off) 45%,#6b7683 100%);
box-shadow:0 0 0 1px rgba(0,0,0,.25) inset,0 0 2px rgba(0,0,0,.3)}
.led.on{background:radial-gradient(circle at 35% 30%,#fff 0%,var(--led-on) 38%,#a32424 100%);
box-shadow:0 0 0 1px rgba(0,0,0,.25) inset,0 0 7px 2px color-mix(in srgb,var(--led-on) 65%,transparent)}
.led.warn{background:radial-gradient(circle at 35% 30%,#fff 0%,var(--led-warn) 38%,#a8791a 100%);
box-shadow:0 0 0 1px rgba(0,0,0,.25) inset,0 0 7px 2px color-mix(in srgb,var(--led-warn) 60%,transparent)}
.led.bad{background:radial-gradient(circle at 35% 30%,#fff 0%,var(--led-bad) 38%,#a32424 100%);
box-shadow:0 0 0 1px rgba(0,0,0,.25) inset,0 0 7px 2px color-mix(in srgb,var(--led-bad) 60%,transparent)}
.led.idle{background:radial-gradient(circle at 35% 30%,#fff 0%,var(--led-idle) 40%,#23486f 100%);
box-shadow:0 0 0 1px rgba(0,0,0,.25) inset,0 0 4px 1px color-mix(in srgb,var(--led-idle) 45%,transparent)}
.led-row{display:flex;align-items:center;gap:7px}
/* the glanceable strip: one cell per role, colour = state */
.matrix{display:flex;gap:8px;flex-wrap:wrap;margin:0 0 12px}
.matrix .mcell{flex:1 1 104px;min-width:92px;display:flex;flex-direction:column;align-items:center;
gap:5px;padding:10px 6px;border:1px solid var(--line);border-radius:7px;background:var(--panel);
box-shadow:0 1px 0 rgba(255,255,255,.7) inset,0 1px 2px rgba(16,24,32,.06)}
.matrix .mlamp{width:26px;height:26px;border-radius:50%;flex:0 0 auto;
background:radial-gradient(circle at 34% 28%,#fff 0%,var(--led-off) 45%,#4c5661 100%);
box-shadow:0 0 0 2px rgba(0,0,0,.4) inset}
.matrix .mlamp.on{background:radial-gradient(circle at 34% 28%,#fff 0%,var(--led-on) 36%,#a32424 100%);
box-shadow:0 0 0 2px rgba(0,0,0,.4) inset,0 0 12px 3px color-mix(in srgb,var(--led-on) 60%,transparent)}
.matrix .mlamp.warn{background:radial-gradient(circle at 34% 28%,#fff 0%,var(--led-warn) 36%,#a8791a 100%);
box-shadow:0 0 0 2px rgba(0,0,0,.4) inset,0 0 12px 3px color-mix(in srgb,var(--led-warn) 55%,transparent)}
.matrix .mlamp.bad{background:radial-gradient(circle at 34% 28%,#fff 0%,var(--led-bad) 36%,#a32424 100%);
box-shadow:0 0 0 2px rgba(0,0,0,.4) inset,0 0 14px 4px color-mix(in srgb,var(--led-bad) 60%,transparent)}
.matrix .mlamp.idle{background:radial-gradient(circle at 34% 28%,#fff 0%,var(--led-idle) 38%,#1d4d85 100%);
box-shadow:0 0 0 2px rgba(0,0,0,.4) inset,0 0 6px 1px color-mix(in srgb,var(--led-idle) 40%,transparent)}
.matrix .mrole{font-weight:650;font-size:var(--t-sm);letter-spacing:-.01em}
.matrix .mstate{font-size:var(--t-xs);color:var(--muted);white-space:nowrap}
.matrix .mstate.on{color:#ff6369}
.matrix .mstate.warn{color:#fbbf24}
.matrix .mstate.bad{color:#f87171}
.matrix .mstate.idle{color:#5aa3e8}
/* the gate cells reuse the agent matrix cells */
.matrix .gcell{align-items:stretch;flex-direction:column}
.matrix .gcell>summary{display:flex;flex-direction:column;align-items:center;gap:5px;
 list-style:none;cursor:pointer}
.matrix .gcell>summary::-webkit-details-marker{display:none}
.matrix .gcell .gdetail{margin-top:8px;padding-top:8px;border-top:1px solid var(--line);
 font-size:var(--t-xs);color:var(--muted);text-align:left}
.matrix .gcell[open]{background:var(--panel-2)}
/* the start button lives inside the summary so the owner sees it without
   having to open the cell; it must not be swallowed by the summary click */
.matrix .gcell .gstart{margin-top:2px}
.matrix .gcell .gstart .btn-gate{padding:3px 10px;font-size:var(--t-xs);line-height:1.4;
 cursor:pointer;pointer-events:auto}
/* the gate panel keeps its own meaning: approved = green, waiting = amber,
   rejected = red. It does not follow the agent panel's running colour. */
.matrix .gcell .mlamp.on{background:radial-gradient(circle at 34% 28%,#fff 0%,#22c55e 36%,#0f7a3d 100%);
 box-shadow:0 0 0 2px rgba(0,0,0,.4) inset,0 0 12px 3px color-mix(in srgb,#22c55e 60%,transparent)}
.matrix .gcell .mstate.on{color:#4ade80}
/* each cell is also the drill-down for that role */
.matrix details.mcell{cursor:pointer}
.matrix details.mcell>summary{list-style:none;display:flex;flex-direction:column;align-items:center;
gap:5px;width:100%}
.matrix details.mcell>summary::-webkit-details-marker{display:none}
.matrix details.mcell[open]{flex:1 1 260px;align-items:stretch}
.matrix details.mcell[open]>summary{flex-direction:row;justify-content:flex-start;gap:8px}
.matrix details.mcell .adetail{flex:1 1 100%;margin-top:8px;text-align:left;
border-top:1px solid var(--line);padding-top:8px}
.matrix details.mcell[open] .adetail{font-size:var(--t-xs)}
.matrix details.mcell .adetail dl{margin:0}
.matrix details.mcell .adetail dt{font-size:var(--t-xs)}
/* a request that is really running: the button says so and looks different */
.btn-running{background:#e8f6ec;color:#0f6b36;border-color:#7fc79a;
 cursor:progress;opacity:1}
.btn-running:hover{background:#dcefe3}
.btn-running:disabled{opacity:1;cursor:progress}
/* approval choices: each button carries its own warning */
.ch-set{display:flex;flex-wrap:wrap;gap:6px;align-items:center}
.ch-set button{margin:0}
.btn-warn{background:#fff8ec;color:#8a5a00;border:1px solid #e8c888}
.btn-warn:hover{background:#fdf1d8}
.ch-warns{flex-basis:100%;margin-top:2px}
.ch-warn{display:block;font-size:var(--t-xs);color:var(--muted);line-height:1.4}
.ch-warn-session{color:#8a5a00}
.ch-warn-always{color:#a33}
.ch-warn-once{color:var(--muted)}
.ch-warn-deny{color:var(--muted)}
/* the result of pressing 啟動 must be impossible to miss */
.run-banner{display:block;margin:0 0 10px;padding:9px 11px;border-radius:6px;
border:1px solid var(--line);border-left:3px solid var(--muted);background:var(--panel);
white-space:pre-wrap;overflow-wrap:anywhere;font-size:var(--t-sm);color:var(--ink);line-height:1.45}
.run-banner.ok{border-left-color:var(--led-on);background:#f2fbf5}
.run-banner.err{border-left-color:var(--led-bad);background:#fdf4f4}
.run-banner .run-hd{display:block;font-weight:650;margin-bottom:3px}
.run-banner .run-body{display:block;color:var(--muted);font-size:var(--t-xs)}
/* an expired approval is not a live one */
.approval-item.expired{border-left:3px solid var(--led-bad);padding-left:9px}
.approval-item.expired .expired-note{color:#f87171;font-weight:600}
/* agent rows read like instrument cells */
.agent{border:1px solid var(--line);border-radius:6px;margin-bottom:6px;background:var(--panel);
box-shadow:0 1px 0 rgba(255,255,255,.7) inset,0 1px 2px rgba(16,24,32,.06)}
.agent>summary{cursor:pointer;padding:9px 12px;display:flex;gap:12px;align-items:center;list-style:none}
.agent>summary::-webkit-details-marker{display:none}
.agent>summary::before{content:"▸";color:var(--muted);transition:transform .15s}
.agent[open]>summary::before{transform:rotate(90deg)}
.agent[open]{border-color:var(--accent)}
.agent .arole{font-weight:600;min-width:200px;display:flex;align-items:center;gap:8px}
.agent .nameplate{display:inline-block;padding:1px 8px;border-radius:3px;background:var(--idle-bg);
border:1px solid var(--line);font-size:var(--t-xs);color:var(--muted);
font-family:ui-monospace,"SF Mono",Menlo,Consolas,monospace}
.agent .astate{margin-left:auto;display:flex;align-items:center;gap:8px}
/* the first layer has to answer "what is it doing" without a click */
.agent .atask{font-weight:500;color:var(--text);max-width:46ch;overflow:hidden;
text-overflow:ellipsis;white-space:nowrap}
.agent .atask.empty{color:var(--muted);font-weight:400}
.agent .atime{font-variant-numeric:tabular-nums;color:var(--muted);font-size:var(--t-xs);
white-space:nowrap}
.agent .astate .st{font-size:var(--t-sm)}
.agent .alead{display:flex;align-items:center;gap:10px;min-width:0;flex:1}
.agent .alead .arole{flex:0 0 auto}
.agent .adetail{padding:2px 12px 10px 34px;border-top:1px solid var(--line);margin-top:2px;background:var(--idle-bg)}
.agent .adetail dl{display:grid;grid-template-columns:96px 1fr;gap:4px 10px;margin:8px 0 0}
.agent .adetail dt{color:var(--muted);font-size:var(--t-xs)}
.agent .adetail dd{margin:0;font-size:var(--t-sm)}
/* buttons get an LED too, and the queue rows get a status lamp */
.qrow{display:grid;grid-template-columns:18px 1fr auto;gap:10px;align-items:center;
padding:8px 12px;border-bottom:1px solid var(--line)}
.qrow:last-child{border-bottom:none}
.qrow .qmeta{font-size:var(--t-xs);color:var(--muted)}
button.btn-ok{position:relative;padding-left:26px}
button.btn-ok::before{content:"";position:absolute;left:9px;top:50%;transform:translateY(-50%);
width:9px;height:9px;border-radius:50%;background:radial-gradient(circle at 35% 30%,#fff 0%,var(--led-on) 40%,#0f7a3d 100%);
box-shadow:0 0 6px 1px color-mix(in srgb,var(--led-on) 70%,transparent)}
button.btn-no::before{content:"";position:absolute;left:9px;top:50%;transform:translateY(-50%);
width:9px;height:9px;border-radius:50%;background:radial-gradient(circle at 35% 30%,#fff 0%,var(--led-bad) 40%,#a32424 100%)}
button.btn-no{position:relative;padding-left:26px}
@media (prefers-reduced-motion:reduce){.led,button::before{box-shadow:none!important}}
@media (max-width:640px){main{padding:4px 12px 32px}.bar{padding:10px 12px;flex-wrap:wrap}
#agents .agent .arole{min-width:0}

@media (prefers-reduced-motion:no-preference){
.st{transition:background-color 160ms cubic-bezier(.22,1,.36,1)}
.agent>summary::before{transition:transform 160ms cubic-bezier(.22,1,.36,1)}
.lce .lamp{transition:background 200ms cubic-bezier(.22,1,.36,1),box-shadow 200ms cubic-bezier(.22,1,.36,1)}
button{transition:border-color 150ms cubic-bezier(.22,1,.36,1)}}
"""

JS = r"""
const LABEL={running:"執行中",waiting:"等待批准",answer:"等你回答",owner:"等老闆處理",stuck:"疑似卡住",offline:"離線",idle:"閒置",problem:"問題",pending:"待確認"};
const esc=s=>String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const tm=t=>t?new Date(t*1000).toLocaleString("zh-TW",{hour12:false,month:"2-digit",day:"2-digit",hour:"2-digit",minute:"2-digit"}):"";
// short elapsed time, for the at-a-glance column
const durShort=s=>{s=Math.max(0,Math.floor(s));if(s<60)return s+" 秒";
 if(s<3600)return Math.floor(s/60)+" 分";return Math.floor(s/3600)+" 小時 "+Math.floor(s%3600/60)+" 分";};
const st=k=>`<span class="st st-${k}">${LABEL[k]||k}</span>`;
// industrial LED: the lens colour follows the state
const LEDCLASS={running:"on",waiting:"warn",answer:"warn",owner:"warn",stuck:"bad",problem:"bad",
offline:"bad",idle:"idle",pending:"idle"};
const led=k=>`<span class="led ${LEDCLASS[k]||"idle"}" title="${esc(LABEL[k]||k)}"></span>`;
// GATES.md cells are one long line: break before 【…】 headings and ①②… items, and after each sentence
const fmt=t=>esc(t).replace(/<br\s*\/?>/gi,"\n").replace(/【/g,"\n\n【").replace(/([^①-⑳])([①-⑳])/g,"$1\n$2")
 .replace(/。[ \t]*(?=\S)/g,"。\n").replace(/\n{3,}/g,"\n\n").trim();
// overall workstation state, worst case wins
function overallState(a){
 if(!a||!a.length)return{cls:"idle",label:"沒有 Agent",note:"找不到任何 profile"};
 const bad=a.filter(x=>x.state==="stuck"),off=a.filter(x=>x.state==="offline"),
       wait=a.filter(x=>["waiting","answer","owner"].includes(x.state)),
       run=a.filter(x=>x.state==="running"),idle=a.filter(x=>x.state==="idle");
 if(bad.length)return{cls:"bad",label:"有異常",note:`${bad.length} 個角色疑似卡住`};
 if(off.length)return{cls:"bad",label:"離線",note:`${off.length} 個角色 gateway 未回應（inactive）`};
 if(wait.length)return{cls:"warn",label:"等待處理",note:`${wait.length} 個角色等你批准或回覆`};
 if(run.length)return{cls:"on",label:"執行中",note:`${run.length} 個角色正在工作`};
 return{cls:"idle",label:"全部閒置",note:`${idle.length} 個角色待命`};
}
function agents(a){
 const o=overallState(a);
 const counts={};
 for(const x of a){const c=LEDCLASS[x.state]||"idle";counts[c]=(counts[c]||0)+1;}
 const chips=Object.entries(counts).map(([c,n])=>`<span class="chip"><span class="led ${c}"></span>${esc(LABEL[c==="on"?"running":c==="warn"?"waiting":c==="bad"?"stuck":"idle"]||c)} ${n}</span>`).join("");
 const master=`<div class="lce"><span class="lamp ${o.cls}"></span>
  <span class="lce-txt"><span class="lce-state">${esc(o.label)}</span>
  <span class="lce-note">${esc(o.note)}</span></span>
  <span class="lce-counts">${chips}</span></div>`;
 // the glanceable strip: one cell per role, colour carries the state.
 // Each cell is also the drill-down: click it for the task detail.
 const SHORT={running:"執行",waiting:"等批准",answer:"等你答",owner:"等你處理",
              stuck:"卡住",offline:"離線",idle:"閒置",problem:"錯誤",pending:"待確認"};
 const detailOf=x=>{
  const s=x.session||{};
  const full=x.last_inbound||s.title||"";
  const calls=s.tool_calls!=null?`累計 ${s.tool_calls}${x.max_turns?`　每輪上限 ${x.max_turns}`:""}`:"無";
  const last=s.last_tool?`${esc(s.last_tool)} <span class="small">${tm(s.last_tool_at)}</span>`:"無";
  const gw=`${esc(x.gateway)}${x.cli.length?`　CLI ${x.cli.length} 個`:""}`;
  const prob=x.last_problem?`<div class="small">${st("problem")} ${esc(x.last_problem.text)} <span class="small">${tm(x.last_problem.at)}</span></div>`:"";
  const flags=(x.flags||[]).map(f=>`<div class="small">${esc(f)}</div>`).join("");
  return `<dl>
   <dt>目前任務</dt><dd>${esc(full)||"無"}${s.source||s.activity?` <span class="small">${esc(s.source||"")} ${esc(s.activity||"")}</span>`:""}</dd>
   <dt>工具呼叫</dt><dd>${calls}</dd>
   <dt>最後動作</dt><dd>${last}</dd>
   <dt>gateway</dt><dd>${gw}</dd>
  </dl>`;
 };
 const matrix=`<div class="matrix">`+a.map(x=>{
  const c=LEDCLASS[x.state]||"idle";
  const word=SHORT[x.state]||x.state;
  const role=(x.role||"").replace(/（.*?）/g,"").trim()||x.profile;
  return `<details class="mcell" title="${esc(x.role+"（"+x.profile+"）："+word)}">
   <summary><span class="mlamp ${c}"></span><span class="mrole">${esc(role)}</span>
    <span class="mstate ${c}">${esc(word)}</span></summary>
   <div class="adetail">${detailOf(x)}</div></details>`}).join("")+`</div>`;
 document.getElementById("agents").innerHTML=master+matrix;
}
const QL={queued:"排隊中",waiting:"等待中",running:"執行中",waiting_approval:"等待批准",waiting_answer:"等你回答",waiting_owner:"等老闆處理",stuck:"疑似卡住",done:"完成",failed:"失敗"};
const QLED={running:"on",waiting_approval:"warn",waiting_answer:"warn",waiting_owner:"warn",stuck:"bad",failed:"bad",queued:"idle",waiting:"idle",done:"on"};
// keep whatever the owner has typed so the 10s refresh does not wipe it
const DRAFT={};
function draftKey(q,b){return q+"||"+b}
// The approval choices and their warnings. These used to live only in the
// Python part of the file, so the front end threw
// "CHOICE_ZH is not defined" as soon as a real approval appeared and the
// whole page stopped rendering.
const CHOICE_ZH={"once":"允許這一次","session":"這個任務都允許","always":"永遠允許","deny":"拒絕"};
const CHOICE_WARN={
 "once":"只放行這一條指令，下一條不同型態的指令還是會再問。",
 "session":"這個任務剩下的指令都會自動放行，包括現在還沒出現的。",
 "always":"永久寫進這個 profile 的允許清單，以後每個任務都自動放行這型指令。",
 "deny":"不執行這條指令，棒次會停下等你處理。"};
// one approval / instruction item, rendered inline under its baton
function choiceButtons(a){
 // one button per choice, each with its own warning line.
 // "once" is first and is the conservative default; "session" / "always"
 // are there so the owner can let a queue finish unattended.
 const ch=(a.choices&&a.choices.length)?a.choices:["once","deny"];
 const attrs=(c)=>`data-file="${esc(a.file)}" data-choice="${c}" data-run="${esc(a.run_id)}" data-prof="${esc(a.profile)}" data-q="${esc(a.queue)}" data-b="${esc(a.baton)}"`;
 const btn=(c,cls)=>`<button class="${cls}" ${attrs(c)}>${esc(CHOICE_ZH[c]||c)}</button>`;
 const warn=(c)=>`<span class="ch-warn ch-warn-${c}">${esc(CHOICE_WARN[c]||"")}</span>`;
 return `<div class="ch-set">
   ${ch.includes("once")?btn("once","btn-ok"):""}
   ${ch.includes("session")?btn("session","btn-warn"):""}
   ${ch.includes("always")?btn("always","btn-warn"):""}
   ${ch.includes("deny")?btn("deny","btn-no"):""}
   <div class="ch-warns">
     ${ch.includes("once")?warn("once"):""}
     ${ch.includes("session")?warn("session"):""}
     ${ch.includes("always")?warn("always"):""}
     ${ch.includes("deny")?warn("deny"):""}
   </div></div>`;
}
function approvalItem(a){
 const k=draftKey(a.queue,a.baton);
 const inst=a.needs_instruction;
 const nobtn=!a.choices||!a.choices.length;   // e.g. a flash request: no buttons
 // an expired approval cannot be acted on: the run it belonged to is dead.
 // This check comes first: an expired item used to fall into the
 // needs_instruction branch and still offered a working "送出指示並重跑"
 // button, so the same request showed two buttons on one page.
 const dead=a.expired;
 // A dead run cannot be approved, but a baton that is waiting for the
 // owner (or that failed) can still be given an instruction, and the
 // instruction box is the only way out. The approval buttons are hidden
 // for it, so the page does not show two ways to do the same thing.
 const instrBox=inst
  ? `<div class="small">${esc(a.description||"這一根棒子需要你的指示，給了指示就會重跑")}</div>
    ${dead?`<div class="expired-note">這個執行的程序已經結束，批准鈕不再有用；請直接給指示重跑。</div>`:""}
    <div style="margin-top:6px"><textarea class="inp" rows="3" data-draft="${esc(k)}" placeholder="要給這一根棒子的指示（例：改用 X 路徑、不要動 Y、補做 Z）">${esc(DRAFT[k]||"")}</textarea></div>
    <div style="margin-top:6px"><button class="btn-ok" data-inst="${esc(a.queue)}" data-baton="${esc(a.baton)}">送出指示並重跑</button>
    <span class="small" data-msg="${esc(k)}"></span></div>`
  : "";
 const body=dead&&!inst
  ? `<div class="expired-note">已過期：這個執行的程序已經結束，批准不會有作用</div>
    <details><summary>當時的指令（僅供參考）</summary><pre>${esc(a.command)}</pre></details>
    ${a.description?`<div class="small">${esc(a.description)}</div>`:""}
    <div class="small">要重跑請到下面的「啟動佇列」按「啟動」，那裡是唯一的啟動入口。</div>`
  : inst
  ? instrBox
  : `<details open><summary>指令（請看清楚再決定）</summary><pre>${esc(a.command)}</pre></details>
    ${a.description?`<div class="small">${esc(a.description)}</div>`:""}
    ${nobtn?"":`<div class="act">${choiceButtons(a)}
    <span class="small" data-msg="${esc(a.file)}"></span></div>`}`;
 return `<div class="approval-item${dead?" expired":""}">${body}</div>`;
}
let APPROVALS=[];
async function loadApprovals(){
 try{const r=await fetch("/api/approvals.json",{cache:"no-store"});APPROVALS=await r.json();}
 catch(e){APPROVALS=[];}
 // The 啟動佇列 panel hides the 啟動 button for a request that is waiting
 // for an instruction, so it has to be re-rendered once the approvals are
 // known - otherwise the button shows up next to the instruction button.
 if(typeof requests==="function") requests();
 return APPROVALS;
}
async function approvals(){
 const el=document.getElementById("queues");
 if(!el) return;
 await loadApprovals();
 queues(QUEUES);
}
async function approvalsUnused(){
 const el=document.getElementById("approvals");
 let list=[];
 try{const r=await fetch("/api/approvals.json",{cache:"no-store"});list=await r.json();}catch(e){el.innerHTML=`<div class="list"><div class="item">讀取失敗：${esc(e)}</div></div>`;return}
 if(!list.length){el.innerHTML='<div class="list"><div class="empty">目前沒有等待批准或需要指示的事項</div></div>';return}
 el.innerHTML=list.map(a=>{
  const k=draftKey(a.queue,a.baton);
  const inst=a.needs_instruction;
  const nobtn=!a.choices||!a.choices.length;   // e.g. a flash request: no buttons
  const body=(a.expired)
   ? `<div class="expired-note">已過期：這個執行的程序已經結束，批准不會有作用</div>
     <details><summary>當時的指令（僅供參考）</summary><pre>${esc(a.command)}</pre></details>
     ${a.description?`<div class="small">${esc(a.description)}</div>`:""}
     <div class="small">要重跑請到下面的「啟動佇列」按「啟動」，那裡是唯一的啟動入口。</div>`
   : inst
   ? `<div class="small">${esc(a.description||"這一根棒子失敗了，請給它指示後重跑")}</div>
     <div style="margin-top:6px"><textarea class="inp" rows="3" data-draft="${esc(k)}" placeholder="要給這一根棒子的指示（例：改用 X 路徑、不要動 Y、補做 Z）">${esc(DRAFT[k]||"")}</textarea></div>
     <div style="margin-top:6px"><button class="btn-ok" data-inst="${esc(a.queue)}" data-baton="${esc(a.baton)}">送出指示並重跑</button>
     <span class="small" data-msg="${esc(k)}"></span></div>`
   : `<details open><summary>指令（請看清楚再決定）</summary><pre>${esc(a.command)}</pre></details>
     ${a.description?`<div class="small">${esc(a.description)}</div>`:""}
     ${nobtn?"":`<div class="act">${choiceButtons(a)}
     <span class="small" data-msg="${esc(a.file)}"></span></div>`}`;
  return `<div class="list" style="margin-bottom:12px"><div class="item">
  <b>佇列 ${esc(a.queue)}</b>　棒次 <b>${esc(a.baton)}</b>　<span class="small">${esc(a.profile)}｜已等 ${esc(a.age)}｜${esc(a.host)}｜狀態 ${esc(a.baton_status||a.source)}</span>
  ${body}</div></div>`}).join("");
 // remember typed text before re-rendering, and restore it
 el.querySelectorAll("textarea[data-draft]").forEach(t=>{
  t.addEventListener("input",()=>{DRAFT[t.dataset.draft]=t.value});
  if(DRAFT[t.dataset.draft]) t.value=DRAFT[t.dataset.draft];
 });
 el.querySelectorAll("button[data-file]").forEach(b=>b.addEventListener("click",async()=>{
  const f=b.dataset.file,ch=b.dataset.choice,msg=el.querySelector(`[data-msg="${CSS.escape(f)}"]`);
  b.disabled=true;
  try{
   const r=await fetch("/api/approval",{method:"POST",headers:{"Content-Type":"application/json"},
     body:JSON.stringify({file:f,choice:ch,run_id:b.dataset.run||"",profile:b.dataset.prof||"",
       queue:b.dataset.q||"",baton:b.dataset.b||""})});
   const j=await r.json();
   if(msg) msg.textContent=j.message||"";
   if(j.ok){setTimeout(approvals,800)}else{b.disabled=false}
  }catch(e){if(msg) msg.textContent="失敗："+e;b.disabled=false}
 }));
 el.querySelectorAll("button[data-inst]").forEach(b=>b.addEventListener("click",async()=>{
  const qn=b.dataset.inst,bat=b.dataset.baton,key=draftKey(qn,bat);
  const ta=el.querySelector(`textarea[data-draft="${CSS.escape(key)}"]`);
  const msg=el.querySelector(`[data-msg="${CSS.escape(key)}"]`);
  const txt=ta?ta.value.trim():"";
  if(!txt){if(msg) msg.textContent="請先輸入指示";return}
  b.disabled=true;
  try{
   const r=await fetch("/api/instruction",{method:"POST",headers:{"Content-Type":"application/json"},
     body:JSON.stringify({queue:qn,baton:bat,text:txt})});
   const j=await r.json();
   if(msg) msg.textContent=j.message||"";
   if(j.ok){delete DRAFT[key];setTimeout(approvals,800)}else{b.disabled=false}
  }catch(e){if(msg) msg.textContent="失敗："+e;b.disabled=false}
 }));
}
const PL={assign:"PM 分派",work:"產出",qa:"QA 檢驗",review:"PM 驗收",approve:"PM 批准",owner:"等老闆"};
const QAL={pass:["running","QA 通過"],fail:["stuck","QA 未通過"],checking:["waiting","QA 檢驗中"],error:["stuck","QA 錯誤"]};
const QK={queued:"idle",waiting:"idle",running:"running",waiting_approval:"waiting",waiting_answer:"waiting",waiting_owner:"waiting",stuck:"stuck",done:"running",failed:"stuck"};
let REQS=[];
let RUNMSG="";   // kept across the 30s re-render so the result is not lost
let RUNOK=false;
let RUNBUSY=false;   // a press is in flight - do not allow a second one
// The ids of the requests that the backend reports as really running.
// The button keeps saying 執行中 for as long as the work is running -
// the old code only held the label for the few hundred ms of the POST,
// so it went 啟動 -> 啟動中… -> 啟動 straight away.
const RUNNING=new Set();
async function startQueue(rid,btn){
 if(RUNBUSY){ return; }
 RUNBUSY=true;
 if(btn){ btn.disabled=true; btn.textContent="啟動中…"; }
 RUNMSG="正在啟動 "+rid+" …"; RUNOK=false;
 requests();
 try{
  const r=await fetch("/api/run",{method:"POST",headers:{"Content-Type":"application/json"},
    body:JSON.stringify({request_id:rid})});
  const j=await r.json();
  RUNMSG=(j.message||"");
  RUNOK=!!j.ok;
  if(j.ok){RUNNING.add(rid);setTimeout(()=>load(),1200);}
 }catch(e){ RUNMSG="失敗："+e; RUNOK=false; }
 RUNBUSY=false;
 if(btn&&!RUNNING.has(rid)){ btn.disabled=false; btn.textContent="啟動"; }
 requests();
}
// The five honest kinds. "可啟動" alone used to mix never-run requests
// with requests that had already run to the end and failed.
const KIND={
 never:{t:"尚未執行過",d:"從沒啟動過，可以啟動",can:true},
 failed:{t:"已執行過（失敗）",d:"已經跑完並結束在失敗；要重跑才有意義",can:true},
 stale:{t:"上次中斷",d:"程序中途停了，工作沒做完，可以重跑",can:true},
 running:{t:"執行中",d:"正在跑，不要重複啟動",can:false},
 done:{t:"已完成",d:"產出都已到位，不需要再啟動",can:false}};
// One request card, shared by the 啟動佇列 panel and the self-test area.
// The self-tests live in the 佇列狀態 panel (they are regression evidence,
// not pending work) but the card looks the same in both places.
function reqRow(r,can,instr){
 const key=draftKey(r.id,r.id);
 if(instr){
  const ikey=draftKey(instr.queue,instr.baton);
  return `<div class="item"><b>${esc(r.id)}</b>
  <div class="small">${esc(r.summary||"")}</div>
  <div class="small">棒次：${esc((r.batons||[]).map(b=>b[0]+"("+b[1]+")").join("、"))}${r.state?"　｜　"+esc(r.state):""}</div>
  ${r.total?`<div class="small">實際產出：${r.have} / ${r.total}${r.missing&&r.missing.length?"　缺："+esc(r.missing.join("、")):""}</div>`:""}
  <div class="small">${esc(instr.description||"這一根棒子失敗了，請給它指示後重跑")}</div>
  <div style="margin-top:6px"><textarea class="inp" rows="3" data-draft="${esc(ikey)}" placeholder="要給這一根棒子的指示（例：改用 X 路徑、不要動 Y、補做 Z）">${esc(DRAFT[ikey]||"")}</textarea></div>
  <div style="margin-top:6px"><button class="btn-ok" data-inst="${esc(instr.queue)}" data-baton="${esc(instr.baton)}">送出指示並重跑</button>
  <span class="small" data-msg="${esc(ikey)}"></span></div></div>`;
 }
 return `<div class="item"><b>${esc(r.id)}</b>
  <div class="small">${esc(r.summary||"")}</div>
  <div class="small">棒次：${esc((r.batons||[]).map(b=>b[0]+"("+b[1]+")").join("、"))}${r.state?"　｜　"+esc(r.state):""}</div>
  ${r.total?`<div class="small">實際產出：${r.have} / ${r.total}${r.missing&&r.missing.length?"　缺："+esc(r.missing.join("、")):""}</div>`:""}
  ${can?`<button class="btn-ok ${RUNNING.has(r.id)?"btn-running":""}" data-run-queue="${esc(r.id)}"${(RUNBUSY||RUNNING.has(r.id))?" disabled":""}>${RUNNING.has(r.id)?"執行中…":(RUNBUSY?"啟動中…":"啟動")}</button>`:`<span class="small">${esc(KIND[r.kind]?KIND[r.kind].d:"")}</span>`}</div>`;
}
function requests(){
 const el=document.getElementById("requests");
 if(!REQS.length){el.innerHTML='<div class="list"><div class="empty">沒有 request</div></div>';return}
 // The 啟動佇列 panel is the work list: what still has to run.
 // Finished requests are not shown here - they belong in the 佇列狀態
 // panel above. Re-running one is possible from the CLI if it is really
 // needed, but it is not an item that is waiting to be executed.
 const groups=[["never","尚未執行過"],["stale","上次中斷，可以重跑"],["failed","已執行過（失敗）"],
               ["running","執行中"]];
 // self-tests are regression evidence, not pending work - they are
 // rendered in the 佇列狀態 panel instead of here
 const work=REQS.filter(r=>!r.selftest);
 // A request that is waiting for an instruction on one of its batons
 // gets its instruction box here, in the 啟動佇列 panel: that is the one
 // place where work is started, so the instruction and the start button
 // stay together and the request still has exactly one button.
 const instrByQueue=new Map();
 for(const a of APPROVALS){
  if(!a.needs_instruction||a.expired) continue;
  if(!instrByQueue.has(a.queue)) instrByQueue.set(a.queue,a);
 }
 const row=(r,can)=>reqRow(r,can,instrByQueue.get(r.id));
 let html="";
 if(RUNMSG){
  const hd=RUNOK?"已送出":"啟動失敗";
  const lines=RUNMSG.split("\n");
  const body=lines.length>1?lines.slice(1).join("\n"):lines[0];
  html+=`<div class="run-banner ${RUNOK?"ok":"err"}" id="run-msg">
   <span class="run-hd">${esc(hd)}：${esc(lines[0])}</span>
   ${body?`<span class="run-body">${esc(body)}</span>`:""}</div>`;
 }
 for(const [k,title] of groups){
  const g=work.filter(r=>(r.kind||"never")===k);
  if(!g.length) continue;
  html+=`<div class="list" style="margin-top:12px"><div class="item"><b>${esc(title)}</b>　<span class="small">${esc(KIND[k].d)}</span></div>`;
  html+=g.map(r=>row(r,KIND[k].can)).join("");
  html+='</div>';
 }
 el.innerHTML=html;
 // CSP is script-src 'self' - inline event handlers are blocked, so the
 // 啟動 button is wired here instead of with onclick=
 el.querySelectorAll("button[data-run-queue]").forEach(b=>b.addEventListener("click",()=>{
  startQueue(b.dataset.runQueue,b);
 }));
}
async function loadRequests(){
 try{const r=await fetch("/api/requests.json",{cache:"no-store"});REQS=await r.json();}catch(e){REQS=[]}
 RUNNING.clear();
 for(const r of REQS) if((r.kind||"never")==="running") RUNNING.add(r.id);
 requests();
}
let QUEUES=[];
function queues(q){
 QUEUES=q||[];
 const el=document.getElementById("queues");
 if(!el) return;
 // group the approvals by queue+baton so each one lands under its baton
 const byBat=new Map();
 for(const a of APPROVALS){const k=(a.queue||"")+"||"+(a.baton||"");if(!byBat.has(k))byBat.set(k,[]);byBat.get(k).push(a);}
 const shown=new Set();
 const cards=QUEUES.map(x=>`<div class="list" style="margin-bottom:12px"><div class="item"><b>${esc(x.queue||x.name||"")}</b>
 <span class="st st-${QK[x.status]||"idle"}">${QL[x.status]||esc(x.status)}</span> <span class="small">${esc(x.host)} 更新於 ${tm(x.updated)}</span>
 ${x.summary?`<div class="small">要做的事：${esc(x.summary)}</div>`:""}
 ${x.total?`<div class="small">實際產出：${x.have} / ${x.total}${x.missing&&x.missing.length?"　缺："+esc(x.missing.join("、")):""}</div>`:""}
 ${x.note?`<div class="small">${esc(x.note)}</div>`:""}
 ${x.stage?`<div class="small">專案 ${esc(x.project)}｜關卡 ${(x.stage.gates||[]).map(g=>g===x.stage.gate?`<b>${esc(g)}</b>`:esc(g)).join(" → ")}｜目前：${esc(x.stage.gate)} ${PL[x.stage.phase]||esc(x.stage.phase)}${x.stage.attempt?`｜已退回 ${x.stage.attempt} 次（QA ${x.stage.returns?x.stage.returns.QA:0}、PM ${x.stage.returns?x.stage.returns.PM:0}）`:""}</div>`:""}</div>`+
 x.batons.map((b,i)=>{const k=(x.queue||x.name||"")+"||"+(b.id||"");const ap=byBat.get(k)||[];ap.forEach(a=>shown.add((a.queue||"")+"||"+(a.baton||"")));
 return `<div class="item gate"><b>${i+1}</b><div>${b.qa_of?`<span class="small">QA 檢驗 ${esc(b.qa_of)}：</span>`:""}${esc(b.id)} <span class="small">${esc(b.profile)}${b.easyeda?"・EasyEDA":""}</span>
 ${b.qa&&QAL[b.qa]?` <span class="st st-${QAL[b.qa][0]}">${QAL[b.qa][1]}</span>`:""}${b.qa_report?` <span class="small">${esc(b.qa_report)}</span>`:""}
 ${b.note?`<div class="small">${esc(b.note)}</div>`:""}</div><span class="st st-${QK[b.status]||"idle"}">${QL[b.status]||esc(b.status)}</span>
 ${ap.length?`<div class="approval-inline">${ap.map(approvalItem).join("")}</div>`:""}</div>`}).join("")+'</div>').join("");
 // approvals whose queue has no card still have to be visible
 const orphan=APPROVALS.filter(a=>!shown.has((a.queue||"")+"||"+(a.baton||"")));
 const orphanHtml=orphan.length?`<div class="list" style="margin-bottom:12px"><div class="item"><b>其他佇列的待辦</b>
 ${orphan.map(a=>`<div class="item gate"><div><b>${esc(a.queue)}</b>　棒次 <b>${esc(a.baton)}</b> <span class="small">${esc(a.profile)}｜${esc(a.age)}｜${esc(a.baton_status||a.source)}</span></div>${approvalItem(a)}</div>`).join("")}</div></div>`:"";
 if(!QUEUES.length&&!orphan.length){el.innerHTML='<div class="list"><div class="empty">沒有進行中的佇列（近 24 小時內），也沒有待批准的事項。</div></div>';return}
 el.innerHTML=cards+orphanHtml;
 bindApprovals(el);
}
function bindApprovals(el){
 el.querySelectorAll("button[data-file]").forEach(b=>b.addEventListener("click",async()=>{
  const f=b.dataset.file,ch=b.dataset.choice,msg=el.querySelector(`[data-msg="${CSS.escape(f)}"]`);
  b.disabled=true;
  try{
   const r=await fetch("/api/approval",{method:"POST",headers:{"Content-Type":"application/json"},
     body:JSON.stringify({file:f,choice:ch,run_id:b.dataset.run||"",profile:b.dataset.prof||"",
       queue:b.dataset.q||"",baton:b.dataset.b||""})});
   const j=await r.json();
   if(msg) msg.textContent=j.message||"";
   if(j.ok){setTimeout(load,800)}else{b.disabled=false}
  }catch(e){if(msg) msg.textContent="失敗："+e;b.disabled=false}
 }));
 el.querySelectorAll("button[data-inst]").forEach(b=>b.addEventListener("click",async()=>{
  const qn=b.dataset.inst,bat=b.dataset.baton,key=draftKey(qn,bat);
  const ta=el.querySelector(`textarea[data-draft="${CSS.escape(key)}"]`);
  const msg=el.querySelector(`[data-msg="${CSS.escape(key)}"]`);
  const txt=ta?ta.value.trim():"";
  if(!txt){if(msg) msg.textContent="請先輸入指示";return}
  b.disabled=true;
  try{
   const r=await fetch("/api/instruction",{method:"POST",headers:{"Content-Type":"application/json"},
     body:JSON.stringify({queue:qn,baton:bat,text:txt})});
   const j=await r.json();
   if(msg) msg.textContent=j.message||"";
   if(j.ok){delete DRAFT[key];setTimeout(load,800)}else{b.disabled=false}
  }catch(e){if(msg) msg.textContent="失敗："+e;b.disabled=false}
 }));
 el.querySelectorAll("textarea[data-draft]").forEach(t=>{
  t.addEventListener("input",()=>{DRAFT[t.dataset.draft]=t.value});
  if(DRAFT[t.dataset.draft]) t.value=DRAFT[t.dataset.draft];
 });
}
let GATE_SEL=null;
let GATES=[];        // last gate payload, so a failed start can re-render
let NEWPROJ="";      // what the owner typed into the new-project field
let GATESIG=null;    // signature of the panel we last drew, to skip redraws
// The result of the last gate start press. It carries a timestamp so a
// stale message does not stay on screen forever: the owner must not read
// an old "already has a request" as a new answer.
let GATEMSG=null;
const GATEMSG_TTL_MS=20000;
// the gate lamp colour follows the same rule as the agent lamps
function gateLamp(r){
 const s=(r.status||"");
 if(s.includes("已批准")) return "on";
 if(s.includes("退回")||s.includes("不通過")||s.includes("拒")) return "bad";
 if(s.includes("待")||s.includes("等")) return "warn";
 return "idle";
}
function gates(g){
 const el=document.getElementById("gates");
 GATES=g;
 // A gate message that is older than the TTL is dropped, so the owner
 // never reads an old answer as a new one.
 if(GATEMSG && Date.now()-GATEMSG.at>GATEMSG_TTL_MS){GATEMSG=null;}
 // The panel is rebuilt on every poll, so whatever the owner typed into
 // the new-project field has to be carried over, or every 10 seconds it
 // would be wiped and the owner could never press the button.
 const oldInp=el.querySelector("#new-project-name");
 if(oldInp && document.activeElement!==oldInp) NEWPROJ=oldInp.value;
 if(!g||!g.length){el.innerHTML='<div class="list"><div class="empty">沒有專案</div></div>';GATESIG=null;return}
 if(GATE_SEL===null||!g.some(p=>p.project===GATE_SEL)) GATE_SEL=g[0].project;
 const cur=g.find(p=>p.project===GATE_SEL)||g[0];
 const opts=g.map(p=>`<option value="${esc(p.project)}"${p.project===GATE_SEL?" selected":""}>${esc(p.project)}</option>`).join("");
 // the same glanceable strip the agent panel uses: one cell per gate
 const cells=cur.rows.map(r=>{
  const k=gateLamp(r);
  // The gate row is the start button. It is not a request the PM wrote
  // earlier: pressing it builds the request from GATES.md right here.
  // The button sits inside the summary so it is visible without having
  // to open the cell first.
  const btn=r.startable?`<button class="btn-ok btn-gate" data-start-gate="${esc(r.gate)}" data-gate-project="${esc(cur.project)}">啟動 ${esc(r.gate)}</button>`:
   (r.running?`<span class="small">執行中…</span>`:
    (r.queue?`<span class="small">已有佇列</span>`:
     (r.status.indexOf("已批准")>=0?`<span class="small">已批准</span>`:
      (r.blocked_by?`<span class="small">需先批准 ${esc(r.blocked_by)}</span>`:""))));
  return `<details class="mcell gcell"><summary>
   <span class="mlamp ${k}"></span>
   <span class="mrole">${esc(r.gate)}</span>
   <span class="mstate ${k}">${esc(r.status||"")}</span>
   <span class="gstart">${btn}</span>
  </summary>
  <div class="gdetail">
   <div>${esc(r.name||"")}</div>
   ${r.by?`<div class="small">${esc(r.by)} ${esc(r.date||"")}</div>`:""}
   ${r.pending?`<details><summary>待確認事項</summary><pre>${fmt(r.pending)}</pre></details>`:""}
  </div></details>`}).join("");
 // Rebuilding the panel with innerHTML every 10 seconds replaces the
 // buttons, so a click that was aimed at "start G0" can land on whatever
 // took its place. Rebuild only when the panel really changed.
 const sig=opts+"|"+cells+"|"+(GATEMSG?(GATEMSG.text+"|"+GATEMSG.ok):"");
 if(sig===GATESIG) return;
 GATESIG=sig;
 el.innerHTML=`<div class="list" style="margin-bottom:12px">
 <div class="item"><select class="inp" id="gate-project">${opts}</select>
  <input class="inp" id="new-project-name" placeholder="新專案名稱" style="max-width:220px" value="${esc(NEWPROJ||"")}">
  <button class="btn" id="new-project-go">建立專案</button>
 </div>
 ${GATEMSG?`<div class="item">${GATEMSG.ok?"<b>已完成</b>":(GATEMSG.text.startsWith("ℹ️")?"<b>已經在跑</b>":(GATEMSG.text.startsWith("正在")?"<b>處理中</b>":"<b>失敗</b>"))}<div class="small" style="white-space:pre-wrap">${esc(GATEMSG.text)}</div></div>`:""}
 <div class="matrix">${cells}</div></div>`;
 const s=el.querySelector("#gate-project");
 if(s) s.addEventListener("change",()=>{GATE_SEL=s.value;gates(g)});
 const np=el.querySelector("#new-project-go");
 if(np) np.addEventListener("click",()=>{
  const inp=el.querySelector("#new-project-name");
  createProject(inp?inp.value:"",np);
 });
 el.querySelectorAll("button[data-start-gate]").forEach(b=>b.addEventListener("click",(ev)=>{
  ev.preventDefault();ev.stopPropagation();
  startGate(b.dataset.startGate,b.dataset.gateProject,b);
 }));
}
async function createProject(name,btn){
 if(RUNBUSY){return}
 const n=(name||"").trim();
 if(!n){GATEMSG={text:"請先輸入專案名稱",ok:false,at:Date.now()};gates(GATES);return}
 RUNBUSY=true;
 btn.disabled=true; btn.textContent="建立中…";
 GATEMSG={text:"正在建立專案 "+n+" …",ok:false,at:Date.now()};
 try{
  const r=await fetch("/api/project/create",{method:"POST",headers:{"Content-Type":"application/json"},
   body:JSON.stringify({name:n})});
  const j=await r.json();
  GATEMSG={text:(j.message||""),ok:!!j.ok,at:Date.now()};
  if(j.ok){GATE_SEL=n;NEWPROJ="";}
 }catch(e){ GATEMSG={text:"失敗："+e,ok:false,at:Date.now()}; }
 RUNBUSY=false;
 btn.disabled=false; btn.textContent="建立專案";
 load();
}
async function startGate(gate,proj,btn){
 if(RUNBUSY){return}
 RUNBUSY=true;
 btn.disabled=true; btn.textContent="啟動中…";
 GATEMSG={text:"正在啟動 "+gate+" …",ok:false,at:Date.now()};
 try{
  const r=await fetch("/api/gate/start",{method:"POST",headers:{"Content-Type":"application/json"},
   body:JSON.stringify({project:proj,gate:gate})});
  const j=await r.json();
  GATEMSG={text:(j.message||""),ok:!!j.ok,at:Date.now()};
 }catch(e){ GATEMSG={text:"失敗："+e,ok:false,at:Date.now()}; }
 RUNBUSY=false;
 btn.disabled=false; btn.textContent="啟動 "+gate;
 if(GATEMSG.ok){setTimeout(load,1200);}else{gates(GATES);}
}
function host(h){
 const o=h.easyeda_owners.length?h.easyeda_owners.map(x=>`pid ${x.pid}`).join("、"):"沒有";
 const F=h.features||{};
 document.getElementById("host").innerHTML=`<div class="list"><div class="item"><b>${esc(h.name)}</b>　開機 ${esc(h.uptime)}　負載 ${esc(h.load.join(" "))}　可用磁碟 ${h.disk_free_gb??"?"} GB</div>
 <div class="item">佇列 QA 檢驗：${F.qa_check?"開（每件任務完成後由 QA 檢驗，不通過退回，最多 2 次）":"關"}　負責人模式：${(F.leads||[]).length?esc(F.leads.join("、")):"無"}</div>
 ${(F.names||[]).length?`<div class="item">profile 名稱：${esc(F.names.join("、"))}</div>`:""}
 <div class="item">EasyEDA owner：${esc(o)}${h.easyeda_owners.length>1?' '+st("problem")+' 有兩個 owner，會造成 BRIDGE_NOT_READY':""}</div>
 ${h.easyeda_mcp&&h.easyeda_mcp.length?`<div class="item">EasyEDA MCP（headless）：${h.easyeda_mcp.map(x=>"pid "+x.pid).join("、")}</div>`:""}
 ${h.bridge?`<div class="item">easyeda-api bridge：${esc(h.bridge.status)}　EasyEDA 已連線：${h.bridge.eda_connected?"是":"否"}（視窗 ${h.bridge.windows??0}）</div>`:""}
 ${h.heartbeat?`<div class="item">heartbeat：${esc(h.heartbeat)}</div>`:""}
 ${h.other_host?`<div class="item">${esc(h.other_host)}</div>`:""}</div>`;
}
function progress(P){
 const el=document.getElementById("progress");
 if(!P||!P.length){el.innerHTML='<div class="list"><div class="empty">沒有專案</div></div>';return}
 el.innerHTML=P.map(p=>{
  const zrows=p.zones.length?`<div class="item"><b>G2 畫圖進度</b><div class="scroll" style="margin-top:6px"><table><thead><tr><th>區</th><th>狀態</th><th>版本／時間</th><th class="num">元件</th><th class="num">線</th><th class="num">標籤代替</th><th class="num">問題</th></tr></thead><tbody>`+
   p.zones.map(z=>{
    const k=z.voided?"problem":(z.state==="drawn"?"running":(z.state==="failed"?"stuck":"idle"));
    const t=z.voided?`作廢（${esc(z.voided)}）`:(z.state==="drawn"?"已畫":(z.state==="failed"?"失敗":"尚未畫"));
    return `<tr><td><b>Z${z.z}</b> <span class="small">${esc(z.name)}</span></td><td><span class="st st-${k}">${t}</span></td>
    <td>${z.version?esc(z.version)+` <span class="small">${tm(z.at)}</span>`:""}</td><td class="num">${z.parts??""}</td><td class="num">${z.wires??""}</td><td class="num">${z.fallback??""}</td><td class="num">${z.problems??""}</td></tr>`}).join("")+`</tbody></table></div></div>`:"";
  const hand=p.handoffs.length?`<div class="item"><details><summary>最近的交棒與回覆（${p.handoffs.length}）</summary><div class="small" style="margin-top:6px">`+
   p.handoffs.map(h=>`<div>${tm(h.at)}　${esc(h.from)} → <b>${esc(h.to)}</b>：${esc(h.text)}</div>`).join("")+`</div></details></div>`:"";
  const rep=p.reports.length?`<div class="item"><details><summary>各 Agent 最後一則回報</summary>`+
   p.reports.map(r=>`<div style="margin-top:8px"><b>${esc(r.role)}</b> <span class="small">${tm(r.at)}</span>
   ${r.asks?`<div>${st("answer")} ${esc(r.asks)}</div>`:""}<pre class="view">${esc(r.text)}</pre></div>`).join("")+`</details></div>`:"";
  const A=p.asks||{now:[],sw:[],later:[]};
  const DL={hw:"電路圖（HW）",sw:"韌體（SW）",pcb:"PCB（G3）",mech:"機構（G4）",other:"其他"};
  const li=a=>`<div>・${esc(a.text)} <span class="small">${esc(a.from)}</span></div>`;
  const asks=p.active?`<div class="item"><b>現在要你回答（${esc(p.gate_label)}，只列這一關的問題）</b>${A.now.length?A.now.map(li).join(""):'<div class="small">沒有</div>'}</div>
  ${A.sw.length?`<div class="item"><b>需求與韌體（SW）要提供的資料</b>${A.sw.map(li).join("")}</div>`:""}
  ${A.later.length?`<div class="item"><details><summary>之後的關卡才需要回答（${A.later.length} 項，現在先不用管）</summary>${A.later.map(a=>`<div>・${esc(a.text)} <span class="small">${esc(DL[a.domain]||a.domain)}／${esc(a.from)}</span></div>`).join("")}</details></div>`:""}`:"";
  return `<div class="list" style="margin-bottom:12px"><div class="item"><b>${esc(p.project)}</b></div>
  <div class="item"><b>下一步</b>${p.steps.map(x=>`<div>・${esc(x)}</div>`).join("")}</div>${asks}${zrows}${hand}${rep}</div>`}).join("");
}
async function load(){
 try{const r=await fetch("/api/status.json",{cache:"no-store"});const d=await r.json();
  document.getElementById("meta").textContent="更新於 "+tm(d.generated_at)+"，每 10 秒自動更新";
  await loadApprovals();progress(d.progress);agents(d.agents);queues(d.queues||[]);gates(d.gates);host(d.host);
 }catch(e){document.getElementById("meta").textContent="讀取失敗："+e}
}
load();loadRequests();setInterval(load,10000);setInterval(loadRequests,30000);
"""


AUTH_FILE = Path.home() / ".config" / "orgarch-status" / "auth.json"


def _load_auth() -> dict | None:
    try:
        a = json.loads(AUTH_FILE.read_text(encoding="utf-8"))
        return a if {"user", "salt", "hash", "iter"} <= a.keys() else None
    except Exception:
        return None


def _hash(pw: str, salt: bytes, it: int) -> str:
    return hashlib.pbkdf2_hmac("sha256", pw.encode(), salt, it).hex()


def set_password(user: str) -> None:
    import getpass
    pw = getpass.getpass("新密碼（至少 6 字）：")
    if len(pw) < 6 or pw != getpass.getpass("再輸入一次："):
        raise SystemExit("密碼太短或兩次不一致，未變更")
    salt = secrets.token_bytes(16)
    it = 300_000
    AUTH_FILE.parent.mkdir(parents=True, exist_ok=True)
    os.chmod(AUTH_FILE.parent, 0o700)
    tmp = AUTH_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps({"user": user, "salt": salt.hex(), "hash": _hash(pw, salt, it), "iter": it}))
    os.chmod(tmp, 0o600)
    tmp.replace(AUTH_FILE)
    print(f"已設定帳號 {user}（{AUTH_FILE}），重啟服務後生效：systemctl --user restart orgarch-status")


_FAIL: dict[str, list[float]] = {}
_FAIL_LOCK = threading.Lock()
FAIL_MAX, FAIL_WINDOW, LOCKOUT = 5, 600, 900  # 5 wrong passwords in 10 min -> blocked 15 min


def _locked_out(ip: str) -> bool:
    now = time.time()
    with _FAIL_LOCK:
        f = [t for t in _FAIL.get(ip, []) if now - t < max(FAIL_WINDOW, LOCKOUT)]
        _FAIL[ip] = f
        return len(f) >= FAIL_MAX and now - f[-1] < LOCKOUT


def _record_fail(ip: str) -> None:
    with _FAIL_LOCK:
        _FAIL.setdefault(ip, []).append(time.time())


class Handler(BaseHTTPRequestHandler):
    server_version = "orgarch-status"
    sys_version = ""

    def _authorized(self) -> bool:
        a = getattr(self.server, "auth", None)
        if a is None:  # loopback listener
            return self.client_address[0] in ("127.0.0.1", "::1")
        ip = self.client_address[0]
        if _locked_out(ip):
            return False
        h = self.headers.get("Authorization", "")
        if not h.startswith("Basic "):
            return False  # first request from a browser; not counted as a failure
        try:
            user, _, pw = base64.b64decode(h[6:]).decode("utf-8").partition(":")
        except Exception:
            user, pw = "", ""
        ok_user = hmac.compare_digest(user.encode(), a["user"].encode())
        ok_pw = hmac.compare_digest(_hash(pw, bytes.fromhex(a["salt"]), int(a["iter"])), a["hash"])
        if ok_user and ok_pw:
            with _FAIL_LOCK:
                _FAIL.pop(ip, None)
            return True
        _record_fail(ip)
        return False

    def _deny(self):
        time.sleep(1)  # slow down guessing
        if getattr(self.server, "auth", None) is not None and _locked_out(self.client_address[0]):
            self.send_response(429)
            self.send_header("Retry-After", str(LOCKOUT))
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        self.send_response(401)
        self.send_header("WWW-Authenticate", 'Basic realm="orgarch", charset="UTF-8"')
        self.send_header("Content-Length", "0")
        self.end_headers()

    def log_message(self, fmt, *args):  # quiet; no query strings in logs
        pass

    def _access(self, method: str, path: str) -> None:
        """Record who called which endpoint.

        The owner must be able to tell a real press apart from a browser
        that re-sends a POST on its own. Without this record the gate
        start log cannot answer "did I press that?".
        """
        try:
            src = self.client_address[0] if self.client_address else "?"
            port = self.client_address[1] if self.client_address else 0
            with open(ACCESS_LOG, "a", encoding="utf-8") as fh:
                fh.write(json.dumps({"at": time.time(), "src": src, "port": port,
                                     "method": method, "path": path},
                                    ensure_ascii=False) + "\n")
        except Exception:
            pass

    def _send(self, code: int, body: bytes, ctype: str):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy",
                         "default-src 'self'; img-src 'self'; style-src 'self'; script-src 'self'; "
                         "connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if not self._authorized():
            return self._deny()
        u = urllib.parse.urlsplit(self.path)
        self._access("GET", u.path)
        if u.path == "/":
            return self._send(200, PAGE.encode(), "text/html; charset=utf-8")
        if u.path == "/style.css":
            return self._send(200, CSS.encode(), "text/css; charset=utf-8")
        if u.path == "/app.js":
            return self._send(200, JS.encode(), "application/javascript; charset=utf-8")
        if u.path == "/api/status.json":
            return self._send(200, json.dumps(snapshot(), ensure_ascii=False).encode(),
                              "application/json; charset=utf-8")
        if u.path == "/api/approvals.json":
            return self._send(200, json.dumps(pending_approvals(), ensure_ascii=False).encode(),
                              "application/json; charset=utf-8")
        if u.path == "/api/queues.json":
            return self._send(200, json.dumps(queue_inputs(), ensure_ascii=False).encode(),
                              "application/json; charset=utf-8")
        if u.path == "/api/requests.json":
            return self._send(200, json.dumps(qc.describe_requests(), ensure_ascii=False).encode(),
                              "application/json; charset=utf-8")
        return self._send(404, b"not found", "text/plain; charset=utf-8")

    def do_POST(self):
        if not self._authorized():
            return self._deny()
        u = urllib.parse.urlsplit(self.path)
        self._access("POST", u.path)
        if u.path == "/api/approval":
            try:
                n = int(self.headers.get("Content-Length") or 0)
                body = json.loads(self.rfile.read(n).decode("utf-8")) if n else {}
            except Exception as e:
                return self._send(400, json.dumps({"ok": False, "message": f"內容格式錯誤：{redact(str(e))}"},
                                                 ensure_ascii=False).encode(), "application/json; charset=utf-8")
            code, msg = answer_approval(str(body.get("file", "")), str(body.get("choice", "")),
                                        str(body.get("run_id", "")), str(body.get("profile", "")),
                                        str(body.get("queue", "")), str(body.get("baton", "")))
            return self._send(code, json.dumps({"ok": code == 200, "message": msg},
                                              ensure_ascii=False).encode(),
                              "application/json; charset=utf-8")
        if u.path == "/api/run":
            try:
                n = int(self.headers.get("Content-Length") or 0)
                body = json.loads(self.rfile.read(n).decode("utf-8")) if n else {}
            except Exception as e:
                return self._send(400, json.dumps({"ok": False, "message": f"內容格式錯誤：{redact(str(e))}"},
                                                 ensure_ascii=False).encode(), "application/json; charset=utf-8")
            code, msg = run_queue(str(body.get("request_id", "")))
            return self._send(code, json.dumps({"ok": code == 200, "message": msg},
                                              ensure_ascii=False).encode(),
                              "application/json; charset=utf-8")
        if u.path == "/api/project/create":
            try:
                n = int(self.headers.get("Content-Length") or 0)
                body = json.loads(self.rfile.read(n).decode("utf-8")) if n else {}
            except Exception as e:
                return self._send(400, json.dumps({"ok": False, "message": f"❌ 讀不到內容：{e}"},
                                                  ensure_ascii=False).encode(),
                                  "application/json; charset=utf-8")
            code, msg = create_project(str(body.get("name", "")))
            return self._send(code, json.dumps({"ok": code == 200, "message": msg},
                                              ensure_ascii=False).encode(),
                              "application/json; charset=utf-8")
        if u.path == "/api/gate/start":
            try:
                n = int(self.headers.get("Content-Length") or 0)
                body = json.loads(self.rfile.read(n).decode("utf-8")) if n else {}
            except Exception as e:
                return self._send(400, json.dumps({"ok": False, "message": f"內容格式錯誤：{redact(str(e))}"},
                                                 ensure_ascii=False).encode(), "application/json; charset=utf-8")
            code, msg = start_gate(str(body.get("project", "")), str(body.get("gate", "")))
            return self._send(code, json.dumps({"ok": code == 200, "message": msg},
                                              ensure_ascii=False).encode(),
                              "application/json; charset=utf-8")
        if u.path == "/api/instruction":
            try:
                n = int(self.headers.get("Content-Length") or 0)
                body = json.loads(self.rfile.read(n).decode("utf-8")) if n else {}
            except Exception as e:
                return self._send(400, json.dumps({"ok": False, "message": f"內容格式錯誤：{redact(str(e))}"},
                                                 ensure_ascii=False).encode(), "application/json; charset=utf-8")
            code, msg = send_instruction(str(body.get("queue", "")), str(body.get("baton", "")),
                                         str(body.get("text", "")))
            return self._send(code, json.dumps({"ok": code == 200, "message": msg},
                                              ensure_ascii=False).encode(),
                              "application/json; charset=utf-8")
        self._send(405, b"read-only", "text/plain; charset=utf-8")

    do_PUT = do_DELETE = do_PATCH = do_POST


def main():
    ap = argparse.ArgumentParser(description="orgarch read-only status web GUI")
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--tailscale", action="store_true", help="also listen on the Tailscale IPv4 (login required)")
    ap.add_argument("--once", action="store_true", help="print one JSON snapshot and exit")
    ap.add_argument("--set-password", metavar="USER")
    a = ap.parse_args()
    if a.set_password:
        return set_password(a.set_password)
    if a.once:
        print(json.dumps(snapshot(), ensure_ascii=False, indent=1))
        return
    listeners = [("127.0.0.1", None)]
    threads = []

    def serve(host, auth):
        srv = ThreadingHTTPServer((host, a.port), Handler)
        srv.auth = auth
        print(f"orgarch status on http://{host}:{a.port}/" + ("（需登入）" if auth else ""), flush=True)
        srv.serve_forever()

    def tailscale_listener():
        # Fail closed: without a password file the Tailscale side never listens.
        while True:
            auth = _load_auth()
            if not auth:
                print(f"Tailscale 端未啟動：沒有 {AUTH_FILE}，先執行 --set-password <帳號> 再重啟服務", flush=True)
                return
            try:
                ts = subprocess.run(["tailscale", "ip", "-4"], capture_output=True, text=True,
                                    timeout=10).stdout.split()
            except Exception:
                ts = []
            if ts and ts[0].startswith("100."):
                try:
                    return serve(ts[0], auth)
                except OSError as e:
                    print(f"Tailscale 端綁定失敗：{e}，30 秒後重試", flush=True)
            time.sleep(30)

    for host, auth in listeners:
        t = threading.Thread(target=serve, args=(host, auth), daemon=True)
        t.start()
        threads.append(t)
    if a.tailscale:
        threading.Thread(target=tailscale_listener, daemon=True).start()
    for t in threads:
        t.join()


if __name__ == "__main__":
    main()
