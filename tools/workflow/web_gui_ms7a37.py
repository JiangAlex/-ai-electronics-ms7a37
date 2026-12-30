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
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools" / "scripts"))
import profile_names as pn  # noqa: E402  per-host profile names (host_overrides.json)
import queue_core as qc  # noqa: E402  shared queue core (CLI /queue-run + Telegram /q + this page)
import gate_auto  # noqa: E402  G2-G4 auto start + PM fix round + pre-decision checklist (2026-12-30)

ROOT = Path(__file__).resolve().parents[2]   # tools/workflow/ -> workstation root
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
            rq_file = _rq_file(rq_name)
            r["queue"] = rq_name if rq_file.exists() else ""
            r["running"] = bool(rq_file.exists() and _gate_queue_running(rq_name))
            # 2026-12-21 (owner): "關卡:G0 已批准 已有佇列? 不是已完成" -
            # an approved gate must read as approved. The request file
            # staying on disk after the gate was closed is normal, so it
            # must not be shown as the gate's state.
            r["approved"] = r["status"].strip() == "已批准"
            # 2026-12-21 (owner): "G1 沒有button可以按了?" - a gate whose
            # request file exists but never finished still needs a button.
            # The old rule ("no button when a request file exists") hid
            # the only way to run it.
            r["finished"] = _gate_queue_finished(rq_name) if rq_file.exists() else False
            # 2026-12-21 (owner): "gate-barcode-scanner-ms7a37-g1 失敗 ->
            # web沒有show出失敗的原因?" - the gate cell must say why the
            # run failed, not only that it is red.
            # 2026-12-21 (owner): G0 is approved but still showed a
            # failure, because the QA had sent it back twice on the way.
            # An approved gate has no open failure left to explain.
            r["failure"] = ([] if r["approved"]
                             else (qc.failure_reason(rq_name) if rq_file.exists() else []))
            # where the full QA report is, so the owner can read it
            r["failure_report"] = ("" if r["approved"]
                                    else qc.failure_report_path(rq_name))
            # 2026-12-21 (owner): a gate request is started from the gate
            # panel only, so the instruction box has to be there too.
            r["instr"] = _gate_instruction(rq_name)
            # 2026-12-21 (owner): "為什麼 PM 不會自動派工?" - the PM
            # prepares the re-do request by itself, the owner starts it.
            # So when a gate has a failure and no re-do request yet, one
            # is written here. Only the file is written - nothing runs.
            r["redo_ready"] = ("" if r["approved"]
                               else _redo_request_ready(pr["project"], g, rq_name))
            if g in qc.GATE_TABLE and g != "G0":
                idx = qc.GATE_TABLE_ORDER.index(g)
                prev = qc.GATE_TABLE_ORDER[idx - 1]
                r["needs"] = prev
                r["blocked_by"] = "" if prev in approved else prev
            else:
                r["needs"] = ""
                r["blocked_by"] = ""
            r["startable"] = bool(g in qc.GATE_TABLE
                                  and not r["approved"]
                                  and not r["running"]
                                  and not r["finished"]
                                  and not r["blocked_by"])
    return res


def _existing_redo_request(project: str, gate: str) -> str:
    """The re-do request that already exists for this gate, if any.

    2026-12-23 (owner): "ms7a37-ds-migrate-2, redo-...-g1, redo-...-g2
    是要做什麼，如果沒用請刪除" - the owner deleted the request files and
    they came straight back, because this function used to CREATE the
    re-do request every time the page was drawn. Creating a re-do is the
    owner's explicit action (the "備好重做派工" button, POST
    /api/gate/redo); drawing the page must only look for one that is
    already there.
    """
    if gate not in qc.GATE_TABLE:
        return ""
    prefix = f"redo-{project}-{gate.lower()}-"
    for f in qc.REQUESTS_DIR.glob(f"{prefix}*.json"):
        return f.stem
    return ""


def _redo_request_ready(project: str, gate: str, rq_name: str) -> str:
    """Make sure a re-do request exists for a failed gate.

    2026-12-21 (owner): "為什麼 PM 不會自動派工?" - the PM has to be able
    to move the work on without waiting for the owner to notice. So a
    gate that has a failure gets its re-do request written here.

    Writing the request is the PM's job. Starting it is the owner's -
    that has not changed (2026-12-20). Nothing is run here.

    2026-12-23: the writing part moved to the owner's "備好重做派工"
    button (POST /api/gate/redo). This function now only reports the
    re-do that is already there, so that deleting a stale request file
    really deletes it instead of it reappearing on the next page draw.
    """
    if not rq_name or gate not in qc.GATE_TABLE:
        return ""
    # a gate with no failure needs no re-do
    if not qc.failure_reason(rq_name):
        return ""
    return _existing_redo_request(project, gate)


def _gate_instruction(rq_name: str) -> dict:
    """The baton of a gate queue that is waiting for the owner's word.

    2026-12-21 (owner): the gate request is started from the gate panel
    only, so the instruction box has to live there too - otherwise a
    stuck gate has no way forward.
    """
    if not rq_name:
        return {}
    for a in qc.pending_approvals():
        if a.get("queue") != rq_name:
            continue
        if not a.get("needs_instruction"):
            continue
        return {"baton": a.get("baton", ""),
                "description": a.get("description", ""),
                "expired": bool(a.get("expired"))}
    return {}


def _rq_file(rq_name: str) -> Path:
    """The request file of a queue - live one first, archived one second."""
    return qc.request_path(rq_name)


def _gate_queue_finished(rq_name: str) -> bool:
    """True when the gate's queue already produced everything it promised.

    2026-12-21 (owner): "G1 沒有button可以按了?" - the gate row must
    still offer a button while the work is not finished. "Finished" means
    the real outputs are on disk and the queue was not stopped or failed.

    2026-12-24: the state file of an archived queue is read from
    logs/queue/archive/<name>/state.json, so an archived queue still
    reports its real outcome.
    """
    if not rq_name:
        return False
    spath = qc.state_path(rq_name)
    if not spath.exists():
        return False
    try:
        st = json.loads(spath.read_text(encoding="utf-8"))
    except Exception:
        return False
    status = str(st.get("status") or "")
    # 2026-12-22 23:55: waiting_owner means the gate did NOT pass - the
    # runner stopped it after MAX_RETURNS with a QA fail. Treating it as
    # "finished" hid the 啟動 button, because the deliverables were on
    # disk (2/2). The owner then had no way to give the owner role
    # another fix round. A gate is only finished when it passed.
    if status in ("stopped", "failed", "waiting_owner", "waiting_answer"):
        return False
    # 2026-12-30 (owner): "關卡->G0 status 不對也沒有GO?" - the G0 runner was
    # killed (web restart) in the middle of the PM review: the state still
    # says "running" with a dead pid, every file was on disk, so the gate
    # read as finished and lost its 啟動 button. A gate is finished only
    # when its runner said "done".
    if status != "done":
        return False
    req_file = _rq_file(rq_name)
    if not req_file.exists():
        return False
    try:
        req = json.loads(req_file.read_text(encoding="utf-8"))
    except Exception:
        return False
    prog = qc.real_progress(req)
    return bool(prog["total"]) and prog["total"] == prog["have"]


def _gate_queue_running(rq_name: str) -> bool:
    """True when the queue of a gate is still running."""
    if not rq_name:
        return False
    spath = qc.state_path(rq_name)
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
                items.append({"kind": "pending", "project": g["project"], "text": f"{g['project']} {r['gate']} 待確認事項",
                              "detail": r["pending"]})
    return items


_cache = {"t": 0.0, "data": None}
_lock = threading.Lock()


def _req_of(state: dict) -> dict:
    """The request json a state file belongs to.

    2026-12-24: after a queue was archived, the absolute path in
    "queue_file" no longer exists - the request moved into
    logs/queue/archive/<name>/request.json. The state keeps the queue
    name, so the archived request is found by that name.
    """
    try:
        rf = state.get("queue_file") or ""
        if rf and Path(rf).exists():
            return json.loads(Path(rf).read_text(encoding="utf-8"))
    except Exception:
        pass
    name = str(state.get("name") or "")
    if name:
        cat = qc.archive_category_of(name)
        if cat:
            p = qc.archive_queue_dir(name, cat) / "request.json"
            if p.exists():
                try:
                    return json.loads(p.read_text(encoding="utf-8"))
                except Exception:
                    pass
    return {}


def queue_status() -> list[dict]:
    """State files written by relay_queue.py (logs/queue/*.state.json), newest first.

    2026-12-24 (owner): the finished and superseded queues were MOVED out
    of logs/queue/ into logs/queue/archive/<name>/, so they are read from
    there as well - the owner still has to see them, marked as archived.
    """
    out = []
    d = ROOT / "logs" / "queue"
    live = sorted(d.glob("*.state.json"), key=lambda x: -x.stat().st_mtime)[:10] if d.exists() else []
    files = list(live)
    for rid in qc.archived_queue_ids():
        f = qc.archive_queue_dir(rid, qc.archive_category_of(rid)) / "state.json"
        if f.exists():
            files.append(f)
    for f in files:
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
        # A queue that is still running is running, even if the files it
        # declares already exist on disk: the runner may still be doing
        # the QA pass that decides whether those files are accepted.
        # 2026-12-21: the web page showed "完成" while the queue was
        # still in its QA round, because prog["done"] overrode the
        # running state.
        still_running = status == "running" and alive
        if q.get("status") == "failed":
            # A run that failed stays failed even when its output files are on
            # disk: the queue never accepted the result (e.g. the QA check
            # failed). Reporting "done" here would hide a real failure.
            status = "failed"
        elif still_running:
            status = "running"
        elif status == "waiting_answer":
            # 2026-12-21: the queue was waiting for the owner's answers to
            # 13 G0 questions, but the web page showed "完成" because the
            # output files existed and prog["done"] overrode the state.
            # The owner's answer is what unblocks the queue - showing
            # "完成" here would hide the only thing they have to do.
            pass
        elif status == "waiting_owner":
            # 2026-12-22 23:58: G1's state is "waiting_owner" - the
            # runner stopped it after MAX_RETURNS with a QA fail - yet
            # the page showed "完成" because prog["done"] (both
            # deliverables on disk) overrode the state. The deliverables
            # exist but were NOT accepted: the QA verdict is a fail.
            # Showing "完成" there hid the only thing the owner has to
            # do. A gate is done only when the QA (or the PM review)
            # accepted it.
            pass
        elif q.get("stage") and q.get("status") == "running" and not alive:
            # 2026-12-30: a gate runner that died mid-way is interrupted, not
            # done - its files on disk were never accepted by QA / the PM.
            status = "failed"
            note = (f"程序中斷（停在 {sg.get('gate', '')} 的 {sg.get('phase', '')} 階段），"
                    "請在「關卡」頁按「啟動」接著跑")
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
                    # 2026-12-23 (owner): the queue panel must say which
                    # entries are dead weight, so the owner does not read a
                    # month-old failure as something still to do.
                    "archived": bool(qc.archive_entries().get(q.get("name", ""), "")),
                    "archive_reason": redact(qc.archive_entries().get(q.get("name", ""), "")),
                    "have": prog["have"], "total": prog["total"],
                    "missing": prog["missing"], "note": note,
                    "owner_needed": ({"baton": redact(on.get("baton", "")),
                                      "command": redact((on.get("commands") or [on.get("command", "")])[0])[:200]}
                                     if on and status == "waiting_owner" else None),
                    "host": q.get("host", ""), "mode": q.get("mode", "batons"), "project": q.get("project", ""),
                    "stage": ({"gate": sg.get("gate", ""), "phase": sg.get("phase", ""), "attempt": sg.get("attempt", 0),
                               "gates": q.get("gates", []), "returns": rets, "last_by": last_by,
                               # 2026-12-21: the owner could see "退回 1 次" but not
                               # WHAT was returned. A QA fail that is not shown is
                               # indistinguishable from a silent failure.
                               # 2026-12-21 (owner): "只看到 7 項?" - this list was
                               # cut to 6 entries, so the page and the QA report
                               # disagreed. Use the same complete list as the gate
                               # panel: failure_reason() has all of them.
                               # 2026-12-21: a queue that ended up done (or is
                               # waiting) has no open failure to explain -
                               # only a failed or stuck one does.
                               "last_fail": ({"by": last_by,
                                             "n": (next((r.get("n") for r in reversed(revs)
                                                         if r.get("result") == "fail"), None)),
                                             "reasons": ([redact(str(x))[:2000]
                                                          for x in qc.failure_reason_from_state(q)]
                                                         if status in ("failed", "stuck") else []),
                                             # 2026-12-22 23:25: the newest report
                                             # on disk, not the newest review in the
                                             # state. A report that was sent back
                                             # for a format problem never becomes
                                             # a review, so the state's "last
                                             # fail" is the OLD report.
                                             "report": redact(Path(newest_qa_report(
                                                 q.get("name", "")) or
                                                 str(next((r.get("report") or ""
                                                           for r in reversed(revs)
                                                           if r.get("result") == "fail"), ""))).name),
                                             "evidence_problems": qa_evidence_problems(
                                                 newest_qa_report(q.get("name", "")))}
                                             if last_by else None)}
                              if q.get("mode") == "stages" else None),
                    "batons": [{"id": redact(b.get("id", "")), "profile": b.get("profile", ""),
                                # The baton's own status is the truth about that
                                # baton. prog["done"] says the request's files
                                # exist on disk, which is not the same thing -
                                # a file can exist while its QA check failed.
                                "status": (b.get("status", "") if still_running
                                           else ("done" if prog["done"] else b.get("status", ""))),
                                "note": ("" if (prog["done"] and not still_running)
                                         else redact(b.get("note", ""))),
                                "started": b.get("started"), "ended": b.get("ended"),
                                "easyeda": b.get("easyeda", False),
                                "qa": b.get("qa") or "", "qa_of": redact(b.get("qa_of") or ""),
                                "qa_report": redact(Path(b["qa_report"]).name) if b.get("qa_report") else "",
                                "approval": ({"command": redact(b["approval"].get("command", ""))}
                                             if b.get("approval") else None)} for b in q.get("batons", [])]})
    return out


def newest_qa_report(queue_name: str) -> str:
    """The newest QA report on disk for one queue, by name.

    2026-12-22 23:25. The state file's reviews list only holds the
    verdicts the runner ACCEPTED as reviews. A QA report that was sent
    back for a format problem never becomes a review
    (relay_queue.py:1040-1044 returns before the review is appended),
    so "the last fail in the state" is the OLD report, not the newest
    one. The newest report is the one the owner needs to see.
    """
    if not queue_name:
        return ""
    cands: list[Path] = []
    for proj in (ROOT / "projects").glob("*/logs/verify/qa"):
        for p in proj.glob(f"{queue_name}*.json"):
            cands.append(p)
    if not cands:
        return ""
    cands.sort(key=lambda p: p.stat().st_mtime)
    return str(cands[-1])


def qa_evidence_problems(report_name: str) -> list[str]:
    """Format problems in the newest QA report, as the runner would see them.

    2026-12-22 23:20. Three G1 QA reports in a row were sent back by
    relay_queue because a "pass" check cited "交付物 1 第 14–22 行" -
    a line reference but no absolute path. The owner only found out
    from a runner notification. The page now says it right away, and
    says which check is missing what.
    """
    if not report_name:
        return []
    p = Path(report_name)
    if not p.is_absolute():
        cands = sorted((ROOT / "projects").glob("*/logs/verify/qa"),
                       key=lambda d: d.stat().st_mtime)
        p = (cands[-1] / p.name) if cands else p
    if not p.exists():
        return []
    try:
        rv = json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return []
    try:
        return qc.qa_report_evidence_problems(rv)
    except Exception:
        return []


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
        items.append({"kind": "answer", "project": x.get("project", ""),
                      "text": f"佇列 {redact(x.get('queue', ''))}：{x.get('gate', '')} 有 "
                      f"{len(x.get('questions', []))} 題等你回答，請在 {x.get('host', '')} 執行 relay_queue.py answer，或私訊 PM /q answer",
                      "detail": "\n".join(redact(f"{y.get('id', '')}：{y.get('text', '')}") for y in x.get("questions", []))})
    for q in qs:
        # queues with a problem are listed in the "等待批准" section (with the
        # buttons or the instruction box), so they are not repeated here.
        if q["status"] == "waiting_owner" and q.get("stage"):
            sg = q["stage"]
            if sg["gate"] == "G6":
                why = "已到 G6，只有老闆能批准"
                how = f"請在 {q['host']} 執行 relay_queue.py gate"
            else:
                why = (f"{sg['gate']} 退回 {sg['attempt'] - 1} 次仍未通過"
                       + (f"（最後由 {sg['last_by']} 退回）" if sg.get("last_by") else ""))
                # 2026-12-22 23:52: the runner stops here with the phase
                # still at "qa", so the queue cannot fix itself. The page
                # now reopens the work phase when the owner presses the
                # button again, so that IS the action - not a terminal
                # command that would only run the QA baton once more.
                how = "請在關卡面板再按一次「啟動」：會退回給負責角色再修一輪"
            items.append({"kind": "owner", "project": q.get("project", ""), "text": f"佇列 {q['name']}：{why}，{how}"})
    return items



# ---------------------------------------------------------------- approvals (2026-12-20)
# The web GUI can answer one kind of pending request: a /v1/runs command approval
# raised by relay_queue.py. Only "once" and "deny" are offered on purpose:
#   * "session" / "always" would keep a rule alive for the rest of the run,
#     so a single careless click could approve many later commands;
#   * firmware flash (kind="flash") is NOT answerable here - the flash itself
#     has to run in the agent process, so the web GUI only reports it.
API_FILE = Path.home() / ".config" / "ms7a37-queue" / "api.json"  # hardcode-ok: host service name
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


def answered_questions(project: str) -> list[dict]:
    """The questions the owner already answered.

    2026-12-21: the owner asked "回答完會消失嗎？" and confirmed that the
    answer is YES - a answered question must leave the page. The queue
    consumes the question file when the answers are saved
    (relay_queue.py save_answers() unlinks it) and renames the answer
    file to <queue>__<gate>.used<n>.json after the review, so the
    questions are simply not there any more.

    This function therefore returns nothing on purpose: it is kept only
    as the place where the "answered questions stay" behaviour used to
    live, so that the tests can prove it is gone.
    """
    return []


def queue_questions(project: str) -> list[dict]:
    """The questions a queue is waiting for the owner to answer.

    2026-12-21: the "現在要你回答" panel only looked at what the agents
    said in chat, so a queue that had produced a question file (G0 asked
    13 questions) showed "沒有" - the owner would never know there was
    anything to answer.

    The owner then asked "web 要填在那？" - the questions were listed
    but there was no box to answer them in. So the queue, the gate and
    the question type travel with the question: the front end needs
    them to build the answer form.

    A question that has been answered is gone from here: the queue
    deletes the question file when the answers are saved
    (relay_queue.py save_answers() unlinks it), so an answered question
    disappears from the page - which is what the owner wants.
    """
    qd = qc.QUESTIONS_DIR
    out = []
    for f in sorted(qd.glob("*.json")) if qd.exists() else []:
        try:
            x = json.loads(f.read_text(encoding="utf-8"))
        except Exception:
            continue
        if x.get("dry_run") or x.get("project") != project:
            continue
        for q in x.get("questions", []):
            out.append({"id": q.get("id", ""), "text": q.get("text", ""),
                        "domain": "req", "from": "佇列",
                        "queue": x.get("queue", ""), "gate": x.get("gate", ""),
                        "type": q.get("type", "text"),
                        "options": q.get("options", []) or [],
                        "suggest": q.get("suggest", "")})
    return out


def progress(agents, gates) -> list[dict]:
    res = []
    handoffs = recent_handoffs()
    reports = last_reports(agents)
    try:
        approvals = pending_approvals()
    except Exception:
        approvals = []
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
            steps.append({"kind": "info", "text": f"目前關卡：{cur['gate']} {cur['name']}（{cur['status']}）"})
        # 2026-12-26 (owner): the next step must be what the owner has to do,
        # built from the queues, approvals, questions and gates - not from
        # whether some agent chat session happens to be open.
        try:
            steps += qc.owner_next_actions(g["project"], approvals,
                                           questions=len(queue_questions(g["project"])))
        except Exception as e:
            steps.append({"kind": "info", "text": f"無法算出下一步：{redact(str(e))}"})
        g2_open = any(r["gate"] == "G2" and r["status"] != "已批准" for r in g["rows"])
        todo = [z["z"] for z in zones if z["state"] != "drawn" and not z.get("voided")]
        voided = [f"Z{z['z']}（{z['voided']}）" for z in zones if z.get("voided")]
        if g2_open and zones and todo:
            steps.append({"kind": "info", "text": "G2 還沒畫：" + "、".join(f"Z{z}" for z in todo)})
        if g2_open and voided:
            steps.append({"kind": "info", "text": "已作廢、要重畫：" + "、".join(voided)})
        if not g2_open:
            zones = []  # the G2 drawing table is history once G2 is approved
        asks = {"now": [], "sw": [], "later": []}
        gate_dom = GATE_DOMAIN.get(cur["gate"], {"hw"}) if cur else {"hw"}
        # questions the queue itself is waiting for (G0 asked 13) come first:
        # they are what actually unblocks the queue.
        # 2026-12-21: the owner asked "回答完會消失嗎？" and confirmed that
        # disappearing is what they want - a answered question leaves the
        # page, so only the questions still waiting for an answer are shown.
        for q in queue_questions(g["project"]):
            asks["now"].append(q)
        # 2026-12-22 (owner): "好" to putting the queue's own questions
        # next to the agent's chat questions. A QA reason that says the
        # owner has to decide something is such a question: the owner
        # would otherwise have to open the failure drop-down and read
        # every reason to find the ones addressed to them.
        cur_gate = cur["gate"] if cur else ""
        if cur_gate:
            rq_name = qc.gate_request_name(g["project"], cur_gate)
            for d in qc.owner_decisions(rq_name):
                d["gate"] = cur_gate
                asks["now"].append(d)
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
        # 2026-12-23 (owner): "等補檔棒通過、1b 也通過後，就接棒 2".
        # The chain advance runs here so the owner does not have to press
        # anything: the page refreshes every 10 seconds, and a chain
        # whose previous step is really done gets its next request
        # started. Nothing without an owner authorisation record is
        # ever started.
        try:
            qc.auto_advance_chains()
        except Exception:
            pass
        # 2026-12-30 (owner): "G2~G4要可以自動完成" - start the next gate after
        # an approval, and give a gate that ran out of returns its PM fix
        # round. The watchdog does the same every minute (chain_advance.py).
        try:
            gate_auto.tick()
        except Exception:
            pass
        try:
            auto_items = gate_auto.attention()
        except Exception:
            auto_items = []
        data = {"generated_at": time.time(), "agents": agents, "gates": gates,
                "attention": attention(agents, gates) + auto_items + queue_attention(qs := queue_status()), "queues": qs,
                "progress": progress(agents, gates), "host": host_status(procs)}
        _cache.update(t=time.time(), data=data)
        return data


# ---------------------------------------------------------------- web
PAGE = """<!doctype html>
<html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>研發工作站</title>
<link rel="stylesheet" href="/style.css"></head>
<body>
<!-- 2026-12-26 (owner): "左邊功能項目，上方現時資訊，右邊項目內容".
     Left: the function list. Top: what is happening now. Right: one page
     at a time. Every section keeps its id, so the 10 s refresh still
     draws into it while it is not the page on screen. -->
<header class="bar"><span class="brand">研發工作站</span>
<div class="topinfo" id="topinfo"><span class="muted">讀取中</span></div>
<span id="meta" class="muted">讀取中</span></header>
<div class="layout">
<nav class="side" id="sidenav" aria-label="功能">
 <div class="nav-group">工作</div>
 <a href="#/todo" data-nav="todo">待你處理<span class="nav-badge" id="nb-todo" hidden></span></a>
 <a href="#/progress" data-nav="progress">進度與下一步</a>
 <a href="#/gates" data-nav="gates">關卡<span class="nav-badge" id="nb-g6" hidden>G6</span></a>
 <a href="#/changes" data-nav="changes">變更單</a>
 <a href="#/bom" data-nav="bom">BOM</a>
 <div class="nav-group">執行</div>
 <a href="#/queues" data-nav="queues">佇列<span class="nav-badge" id="nb-queues" hidden></span></a>
 <a href="#/pm" data-nav="pm">跟 PM 說話</a>
 <div class="nav-group">系統</div>
 <a href="#/agents" data-nav="agents">Agent</a>
 <a href="#/host" data-nav="host">主機</a>
</nav>
<main>
<div class="page" data-page="todo">
<section id="answersec" hidden><h2>回答問題</h2><div id="answerbox"></div></section>
<section id="todosec"><h2>待你處理</h2><div id="todo"><div class="small">讀取中</div></div></section>
</div>
<div class="page" data-page="pm">
<section id="pmsec"><h2>跟 PM 說話</h2>
<div class="panel">
 <div class="panel-bd">
  <div id="pmchat"></div>
  <div class="item">
   <!-- 2026-12-29 (owner): no mode buttons. /plan enters plan mode (stays until
        /go or /cancel); plain text is 交辦模式. The server keeps the mode per project. -->
   <div class="pmleds" id="pmleds">
    <span class="pmled plan" data-led="plan"><i></i>/plan 計畫模式</span>
    <span class="pmled go" data-led="go"><i></i>交辦模式</span>
    <span class="small" id="pmledhint"></span>
   </div>
   <div id="pmmodebar" class="pmmode pmmode-dispatch">交辦模式：PM 會做事。先打 /plan 可以只規劃不動手。</div>
   <textarea class="inp" id="pmtext" rows="2" style="width:100%"
    placeholder="要 PM 做什麼（例：把 G1 的兩份交付物改到能過 QA）；開頭打 /plan 先規劃"></textarea>
   <div style="margin-top:8px"><button class="btn btn-ok" data-pm-send="1">送出給 PM</button>
    <button class="btn" data-pm-clear="1">清除對話</button></div>
   <div class="small" id="pmnote"></div>
  </div>
 </div></div></section>
</div>
<div class="page" data-page="agents">
<section><h2>Agent</h2>
<div class="panel">
 <div class="panel-bd" id="agents"></div>
 <!-- 2026-12-22: the channel check lives OUTSIDE #agents on purpose.
      #agents is re-drawn every 10 s, which replaces the button. A click
      that lands on the detached old element does nothing, so the owner
      saw "no response" and pressed again. This container is static HTML:
      the button is bound once and the result span is only updated. -->
 <div class="small" style="margin-top:8px">
  <button class="btn" data-channel-check="1">檢查各 Agent 通道是否可收活</button>
  <span class="small" id="chcheck"></span>
 </div></div></section>
</div>
<div class="page" data-page="gates">
<section><h2>關卡</h2>
<div class="panel">
 <div class="panel-bd" id="gates"></div></div></section>
<section id="g6sec" hidden><h2>G6 最終下單批准</h2>
<div class="panel">
 <div class="panel-bd" id="g6"></div></div></section>
<!-- 2026-12-30 (owner): "G0~G1收集足夠資料，G2~G4要可以自動完成". The
     decisions that used to stop G2-G4 are answered here, before G1 is
     approved. Static on purpose: the 10 s refresh never wipes what is typed. -->
<section id="pdecsec"><h2>後段預先決定清單</h2>
<div class="panel"><div class="panel-bd">
 <div class="small" id="pdechead">讀取中</div>
 <div id="pdecbox"></div>
 <div style="margin-top:8px" id="pdecsaverow"><button class="btn btn-ok" id="pdec-save">儲存答案</button>
  <span class="small" id="pdecmsg" style="white-space:pre-wrap"></span></div>
</div></div></section>
<!-- 2026-12-28 (owner): delete a project. Static on purpose: the 10 s refresh
     never touches it, so the typed name and code are kept. -->
<section id="pdelsec" hidden><h2>刪除專案</h2>
<div class="panel"><div class="panel-bd">
 <div id="pdelbox"><div class="small">讀取中</div></div>
 <div class="item" id="pdelform">
  <div id="pdelez"></div>
  <div style="margin-top:8px">
   <input class="inp" id="pdel-name" placeholder="輸入專案名稱確認" style="max-width:260px" autocomplete="off">
   <input class="inp" id="pdel-code" placeholder="一次性確認碼" style="max-width:160px" autocomplete="off">
   <button class="btn btn-no" id="pdel-go">刪除（先備份）</button>
   <button class="btn" id="pdel-cancel">取消</button>
  </div>
  <div class="small" style="margin-top:6px">確認碼：到「跟 PM 說話」直接說「給我刪除這個專案的確認碼」（不要用 /plan）；或在 CLI 跟 Kiro 要。
   1 小時內有效、用一次就失效。刪除前會先備份並逐檔核對；備份保留一年，之後才能永久清除。</div>
 </div>
 <div class="small" id="pdelmsg" style="white-space:pre-wrap"></div>
</div></div></section>
<section id="pdeldone" hidden><h2>已刪除的專案（可還原）</h2><div id="pdellist"></div></section>
</div>
<div class="page" data-page="progress">
<section><h2>進度與下一步</h2><div id="progress"></div></section>
</div>
<!-- 2026-12-26 (owner): "web 也要可編輯 BOM csv". Static on purpose: the
     10 s refresh never touches this section, so an edit in progress is kept. -->
<div class="page" data-page="bom">
<section id="bomsec"><h2>BOM（累加式 G1→G4）</h2>
<div class="panel">
 <div class="panel-bd">
  <div class="bom-bar">
   <select class="inp bom-proj" id="bomproj"></select>
   <span id="bomgates"></span>
   <button class="btn" data-bom-reload="1">重新載入</button>
   <button class="btn" data-bom-add="1">新增一列</button>
   <button class="btn btn-ok" data-bom-save="1">存檔</button>
   <a class="btn" id="bomdl" href="#" download>匯出 CSV</a>
  </div>
  <div class="small" id="bominfo"></div>
  <div class="small" id="bommsg"></div>
  <div class="bom-wrap" id="bomwrap"></div>
  <div id="bomcheck"></div>
 </div></div></section>
</div>
<!-- 2026-12-26 (owner): change requests. Static section, bound once. -->
<div class="page" data-page="changes">
<section id="crsec"><h2>變更單（已批准關卡的修改）</h2>
<div class="panel">
 <div class="panel-bd">
  <div class="bom-bar"><select class="inp bom-proj" id="crproj"></select>
   <button class="btn" data-cr-reload="1">重新載入</button>
   <span class="small">PM 用 change_tool.py new 起草；你在這裡核准（會寫一列 DECISIONS、備份、撤銷起點關卡）或退回。</span></div>
  <div class="small" id="crmsg"></div>
  <div id="crlist"></div>
 </div></div></section>
</div>
<div class="page" data-page="queues">
<section><h2>佇列狀態</h2><div id="queues"></div></section>
<section><h2>啟動佇列</h2><div id="requests"></div></section>
</div>
<div class="page" data-page="host">
<section><h2>主機</h2><div id="host"></div>
<div class="small" style="margin-top:8px">資料根：__DATA_ROOT__（與權威站 ai-electronics:8765 分開）</div></section>
</div>
</main>
</div>
<script src="/app.js"></script></body></html>
"""

PAGE = PAGE.replace("__DATA_ROOT__", str(ROOT))   # the data root of this workstation, not a fixed path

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
.st-running{color:var(--bad);background:var(--bad-bg)}
.st-done,.st-pass{color:var(--ok);background:var(--ok-bg)}
.st-waiting,.st-answer,.st-owner{color:var(--warn);background:var(--warn-bg)}
.st-stuck,.st-offline,.st-problem{color:var(--bad);background:var(--bad-bg)}
.st-idle,.st-pending{color:var(--muted);background:var(--idle-bg)}
.list{background:var(--surface);border:1px solid var(--line);border-radius:6px}
.item{padding:8px 12px;border-bottom:1px solid var(--line)}
.item:last-child{border-bottom:none}
details summary{cursor:pointer;color:var(--accent)}
/* the queue card: one short line, the rest only when it is opened */
.qcard{background:var(--surface);border:1px solid var(--line);border-radius:6px;margin-bottom:12px;overflow:hidden}
.qcard>summary{border-bottom:none}
.qcard[open]>summary{border-bottom:1px solid var(--line)}
.qcard>summary:hover{background:#f2f6f9}
.qcard>summary .st{vertical-align:middle}
.qcard .item:last-child{border-bottom:none}
details pre,pre.view{white-space:pre-wrap;word-break:break-word;font-size:var(--t-xs);margin:6px 0 0}
a{color:var(--accent)}
a:focus-visible,summary:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
button{font:inherit;font-size:var(--t-sm);padding:6px 14px;border-radius:6px;border:1px solid var(--line);
background:var(--surface);color:var(--text);cursor:pointer;margin-right:8px}
button:hover:not(:disabled){border-color:var(--accent)}
button:disabled{opacity:.5;cursor:default}
.btn-ok{color:var(--ok);background:var(--ok-bg);border-color:var(--ok)}
.pmmode{margin-bottom:8px;padding:6px 10px;border-radius:6px;font-size:13px}
.pmmode-dispatch{color:var(--muted,inherit);background:var(--idle-bg)}
.pmmode-plan{color:var(--warn);background:var(--warn-bg);border-left:4px solid var(--warn);font-weight:600}
/* 2026-12-30 (owner): "模式有plan ,go , cancel 加上LED表示目前的status" */
.pmleds{display:flex;gap:16px;align-items:center;flex-wrap:wrap;margin-bottom:6px}
.pmled{display:inline-flex;align-items:center;gap:6px;font-size:13px;color:var(--muted,#667)}
.pmled i{width:14px;height:14px;border-radius:50%;display:inline-block;border:1px solid rgba(0,0,0,.25);
 background:radial-gradient(circle at 34% 28%,#fff 0%,#c9cfd6 40%,#8a939c 100%)}
.pmled.lit{color:inherit;font-weight:600}
.pmled.lit.plan i{background:radial-gradient(circle at 34% 28%,#fff 0%,#f5b301 38%,#a8791a 100%);box-shadow:0 0 6px #f5b301}
.pmled.lit.go i{background:radial-gradient(circle at 34% 28%,#fff 0%,#22c55e 38%,#0f7a3d 100%);box-shadow:0 0 6px #22c55e}
.pmled.lit.busy i{animation:pmblink 1s steps(2,start) infinite}
@keyframes pmblink{to{opacity:.25}}
.btn-no{color:var(--bad);background:var(--bad-bg);border-color:var(--bad)}
.gate{display:grid;grid-template-columns:48px 1fr auto;gap:8px;align-items:start}
.small{font-size:var(--t-xs);color:var(--muted)}
.bom-bar{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-bottom:8px}
.bom-bar select.inp.bom-proj{width:auto;margin-top:0}
.bom-gate[aria-pressed="true"]{border-color:var(--accent);font-weight:600}
.bom-wrap{overflow:auto;max-height:60vh;border:1px solid var(--line);border-radius:6px;margin-top:8px}
.bom-tbl{border-collapse:collapse;font-size:var(--t-xs)}
.bom-tbl th{position:sticky;top:0;background:var(--surface);z-index:1;text-align:left;padding:4px 6px;
border-bottom:1px solid var(--line);white-space:nowrap}
.bom-tbl td{padding:2px 4px;border-bottom:1px solid var(--line);vertical-align:top}
.bom-tbl input{font:inherit;width:9em;padding:2px 4px;border:1px solid var(--line);border-radius:4px;
background:var(--bg);color:var(--text)}
.bom-tbl input.w-s{width:4.5em}.bom-tbl input.w-l{width:16em}
.bom-tbl tr.bom-dead td{opacity:.55}
.bom-tbl input.bom-dirty{border-color:var(--warn);background:var(--warn-bg)}
.bom-ok{color:var(--ok)}.bom-bad{color:var(--bad)}
.next-step{margin-top:4px}.next-do{font-weight:600}
a.btn{display:inline-block;font-size:var(--t-sm);padding:6px 14px;border-radius:6px;border:1px solid var(--line);
color:var(--text);text-decoration:none}
a.btn[aria-disabled="true"]{opacity:.5;cursor:not-allowed}
textarea.inp,select.inp{font:inherit;font-size:var(--t-sm);width:100%;margin-top:6px;padding:6px 8px;
border:1px solid var(--line);border-radius:6px;background:var(--surface);color:var(--text)}
.empty{padding:10px 12px;color:var(--muted)}
/* 2026-12-21 (owner): "web沒有show出失敗的原因?" - the reasons are shown
   as a list, one line each, so they stay readable on a narrow screen. */
.fail-list{margin:6px 0 0;padding-left:20px;font-size:var(--t-xs)}
.fail-list li{margin-bottom:6px;line-height:1.45;word-break:break-word}
/* 2026-12-22: a QA reason that needs the owner's decision is a long
   paragraph; the headline stays short and the full text is behind a click */
.ask-decision{margin:6px 0;font-size:var(--t-sm)}
.ask-decision summary{cursor:pointer;line-height:1.45}
.ask-badge{display:inline-block;margin-right:6px;padding:1px 7px;border-radius:3px;
  background:#c98a00;color:#1a1a1a;font-size:var(--t-xs);font-weight:700;white-space:nowrap}
.ask-decision-body{margin:6px 0 0 14px;padding:8px 10px;border-left:3px solid var(--warn,#c98a00);
  background:rgba(201,138,0,.07);font-size:var(--t-xs);line-height:1.55;white-space:pre-wrap;word-break:break-word}
/* the drop down of failure reasons: one reason at a time, so the panel
   does not turn into a wall of text on a small screen */
.failbox{margin:8px 0 0;padding:8px 10px;border-left:3px solid var(--bad);
 border-radius:0 6px 6px 0;background:var(--bad-bg)}
.failbox select{margin-top:6px}
.fail-full{margin-top:6px;line-height:1.5;white-space:pre-wrap;word-break:break-word}
.fail-all summary{cursor:pointer;font-size:var(--t-xs);color:var(--muted);margin-top:6px}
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
/* a gate whose queue is running: red, like every other "執行中"
   (2026-12-21). The gate cell does not use .st, so the rule has to
   be written for .mstate/.mlamp as well. */
.matrix .mstate.running{color:var(--bad);font-weight:650}
.matrix .mlamp.running{background:radial-gradient(circle at 34% 28%,#fff 0%,var(--led-bad) 36%,#a32424 100%);
box-shadow:0 0 0 2px rgba(0,0,0,.4) inset,0 0 14px 4px color-mix(in srgb,var(--led-bad) 60%,transparent)}
/* the "執行中…" line under the gate name sits outside .matrix */
.st-running-txt{color:var(--bad);font-weight:650}
/* the answer form at the top of the page */
.aq{border:1px solid var(--line);border-left:3px solid var(--warn);border-radius:6px;
padding:8px 10px;margin-bottom:8px;background:var(--panel)}
.aq-t{font-size:var(--t-sm);line-height:1.5;margin-bottom:6px}
.aq .inp{margin-top:0}
.aq-inp{width:100%;min-height:56px;resize:vertical;line-height:1.5}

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
#agents .agent .arole{min-width:0}}

@media (prefers-reduced-motion:no-preference){
.st{transition:background-color 160ms cubic-bezier(.22,1,.36,1)}
.agent>summary::before{transition:transform 160ms cubic-bezier(.22,1,.36,1)}
.lce .lamp{transition:background 200ms cubic-bezier(.22,1,.36,1),box-shadow 200ms cubic-bezier(.22,1,.36,1)}
button{transition:border-color 150ms cubic-bezier(.22,1,.36,1)}}
/* 2026-12-26 (owner): left = functions, top = what is happening now, right = one page */
.bar{align-items:center;z-index:5}
.topinfo{display:flex;flex-wrap:wrap;gap:8px 18px;flex:1;justify-content:center;font-size:var(--t-xs)}
.topinfo .ti{white-space:nowrap}
.topinfo .ti b{font-weight:650}
.topinfo a.ti{text-decoration:none;padding:1px 10px;border-radius:4px}
.topinfo a.ti-alert{color:var(--bad);background:var(--bad-bg);font-weight:650}
.topinfo a.ti-ok{color:var(--ok);background:var(--ok-bg)}
.gchips{display:inline-flex;gap:4px}
.topinfo a.gchip{padding:1px 7px;border-radius:4px;font-weight:650;text-decoration:none;border:1px solid transparent}
.gchip-on{color:var(--ok);background:var(--ok-bg)}
.gchip-warn{color:var(--warn);background:var(--warn-bg);border-color:var(--led-warn)!important}
.gchip-bad{color:var(--bad);background:var(--bad-bg)}
.gchip-running{color:#fff;background:var(--led-on)}
.gchip-idle{color:var(--muted);background:var(--idle-bg)}
.layout{display:grid;grid-template-columns:200px minmax(0,1fr);min-height:calc(100vh - 60px)}
.side{position:sticky;top:60px;align-self:start;height:calc(100vh - 60px);overflow-y:auto;
padding:12px 0;background:var(--surface);border-right:1px solid var(--line)}
.side .nav-group{padding:14px 20px 4px;font-size:var(--t-xs);color:var(--muted);font-weight:600}
.side a{display:flex;justify-content:space-between;align-items:center;padding:8px 20px;color:var(--text);
text-decoration:none;border-left:3px solid transparent}
.side a:hover{background:var(--idle-bg)}
.side a.active{border-left-color:var(--accent);background:var(--idle-bg);color:var(--accent);font-weight:650}
.nav-badge{min-width:22px;padding:0 7px;border-radius:10px;background:var(--bad);color:#fff;
font-size:12px;font-weight:700;text-align:center;line-height:20px}
.layout>main{max-width:1200px;width:100%;margin:0;padding:8px 32px 48px}
.page{display:none}
.page.active{display:block}
.page>section:first-child{margin-top:20px}
.todo-item{display:flex;gap:10px;align-items:baseline}
.todo-item .st{flex:none}
.todo-item a{margin-left:auto;white-space:nowrap;font-size:var(--t-xs)}
@media (max-width:820px){.layout{grid-template-columns:1fr}
.side{position:static;height:auto;display:flex;flex-wrap:wrap;gap:2px;padding:6px;border-right:none;border-bottom:1px solid var(--line)}
.side .nav-group{display:none}
.side a{padding:6px 12px;border-left:none;border-radius:6px}
.layout>main{padding:4px 12px 32px}
.topinfo{justify-content:flex-start}}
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
// 2026-12-22 (owner): "按下去會問六個 profile 各一句話... 結果直接顯示在按鈕右邊
//   -> 沒有回應"
// The panel is re-drawn every 10 s, which replaces the button AND the
// note span. A result written into the old span went into a detached
// element - the owner saw nothing. So the state lives in these two
// globals and the re-draw puts it back.
let CHKBUSY=false;
let CHKNOTE="";
let AGENTSTATE=[];
function agents(a){
 AGENTSTATE=a||[];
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
 // 2026-12-22: the channel check button and its result now live in
 // static HTML outside #agents (see the HTML above), so a poll no
 // longer replaces the button the owner is about to click. Only the
 // result span is updated here.
 const chkn=document.getElementById("chcheck");
 if(chkn) chkn.innerHTML=CHKNOTE;
 const chkb=document.querySelector("[data-channel-check]");
 if(chkb&&chkb.dataset.bound!=="1"){
 chkb.dataset.bound="1";
 chkb.addEventListener("click",()=>channelCheck(chkb));
 }
 }
const QL={queued:"排隊中",waiting:"等待中",running:"執行中",waiting_approval:"等待批准",waiting_answer:"等你回答",waiting_owner:"等老闆處理",stuck:"疑似卡住",done:"完成",failed:"失敗",stopped:"已中止"};
const QLED={running:"on",waiting_approval:"warn",waiting_answer:"warn",waiting_owner:"warn",stuck:"bad",failed:"bad",stopped:"bad",queued:"idle",waiting:"idle",done:"on"};
// keep whatever the owner has typed so the 10s refresh does not wipe it
const DRAFT={};
function draftKey(q,b){return q+"||"+b}
// 2026-12-21 (owner): "可以也使用下拉選單?" - the failure reasons are
// long paragraphs (a QA verdict can be nine of them). A drop down lets
// the owner pick the one he cares about and read it in full, instead of
// a wall of text. The choice is kept per queue, because the page
// redraws every 10 seconds.
const FAILEDGE={};
const FAILTEXT={};
function failureList(qn,reasons){
 if(!reasons||!reasons.length) return "";
 const key=qn||"";
 FAILTEXT[key]=reasons.map(r=>String(r));
 const cur=FAILEDGE[key]||0;
 const opts=reasons.map((r,i)=>`<option value="${i}"${i===cur?" selected":""}>第 ${i+1} 項：${esc(String(r).slice(0,70))}${String(r).length>70?"…":""}</option>`).join("");
 return `<div class="failbox" data-fail="${esc(key)}">
  <div class="small" style="color:var(--bad);font-weight:600">失敗原因（${reasons.length} 項）</div>
  <select class="inp" data-fail-sel="${esc(key)}">${opts}</select>
  <div class="small fail-full" data-fail-body="${esc(key)}">${esc(reasons[cur]||"")}</div>
  <details class="fail-all" data-fail-all="${esc(key)}"><summary>看全部 ${reasons.length} 項</summary>
   <ol class="fail-list">${reasons.map(r=>`<li>${esc(r)}</li>`).join("")}</ol></details>
 </div>`;
}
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
// 2026-12-30 (owner): "專案 barcode-csanner-02 -> 佇列 -> 佇列狀態 & 啟動佇列 : 都還是有
// ms7a37 資訊" - the queue page shows the selected project only. A queue
// or request with no project (none today) is still shown.
function projOf(queue){
 const q=(QUEUES||[]).find(x=>(x.queue||x.name)===queue); if(q&&q.project) return q.project;
 const r=(REQS||[]).find(x=>x.id===queue); return r&&r.project?r.project:"";
}
function otherNote(n,what){
 return n?`<div class="small" style="margin-bottom:8px">只顯示專案 <b>${esc(GATE_SEL||"")}</b> 的${what}；其他專案還有 ${n} 筆，切換上方「關卡」頁的專案就會看到。</div>`:"";
}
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
const QAL={pass:["pass","QA 通過"],fail:["stuck","QA 未通過"],checking:["waiting","QA 檢驗中"],error:["stuck","QA 錯誤"]};
const QK={queued:"idle",waiting:"idle",running:"running",waiting_approval:"waiting",waiting_answer:"waiting",waiting_owner:"waiting",stuck:"stuck",done:"done",failed:"stuck",stopped:"stuck"};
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
// 2026-12-23 (owner): "你的進度與下一步 都沒說明下一步... WEB 沒有明確
// 表示，USER 會不知道要做什麼" - every card has to say what the work is
// and what the owner has to do about it now.
function purposeBlock(r){
 const steps=r.purpose||[];
 if(!steps.length) return "";
 // open by default: the owner has to see what the work is without
 // having to click anything
 return `<details open><summary>要做什麼（${steps.length} 步）</summary><ol style="margin:6px 0 0 18px;padding:0">${steps.map(s=>`<li class="small">${esc(s.replace(/^\d+\.\s*/,""))}</li>`).join("")}</ol></details>`;
}
function nextBlock(r){
 const t=r.next_step||"";
 if(!t) return "";
 return `<div class="small" style="margin-top:6px"><b>下一步：</b>${esc(t)}</div>`;
}
// One request card, shared by the 啟動佇列 panel and the self-test area.
// The self-tests live in the 佇列狀態 panel (they are regression evidence,
// not pending work) but the card looks the same in both places.
function reqRow(r,can,instr){
 const key=draftKey(r.id,r.id);
 if(instr){
  const ikey=draftKey(instr.queue,instr.baton);
  return `<div class="item"><b>${esc(r.id)}</b>
  <div class="small">${esc(r.summary||"")}</div>
  ${purposeBlock(r)}
  ${nextBlock(r)}
  <div class="small">棒次：${esc((r.batons||[]).map(b=>b[0]+"("+b[1]+")").join("、"))}${r.state?"　｜　"+esc(r.state):""}</div>
  ${r.total?`<div class="small">實際產出：${r.have} / ${r.total}${r.missing&&r.missing.length?"　缺："+esc(r.missing.join("、")):""}</div>`:""}
  <div class="small">${esc(instr.description||"這一根棒子失敗了，請給它指示後重跑")}</div>
  <div style="margin-top:6px"><textarea class="inp" rows="3" data-draft="${esc(ikey)}" placeholder="要給這一根棒子的指示（例：改用 X 路徑、不要動 Y、補做 Z）">${esc(DRAFT[ikey]||"")}</textarea></div>
  <div style="margin-top:6px"><button class="btn-ok" data-inst="${esc(instr.queue)}" data-baton="${esc(instr.baton)}">送出指示並重跑</button>
  <span class="small" data-msg="${esc(ikey)}"></span></div></div>`;
 }
 return `<div class="item"><b>${esc(r.id)}</b>
 <div class="small">${esc(r.summary||"")}</div>
 ${purposeBlock(r)}
 ${nextBlock(r)}
 <div class="small">棒次：${esc((r.batons||[]).map(b=>b[0]+"("+b[1]+")").join("、"))}${r.state?"　｜　"+esc(r.state):""}</div>
 ${r.total?`<div class="small">實際產出：${r.have} / ${r.total}${r.missing&&r.missing.length?"　缺："+esc(r.missing.join("、")):""}</div>`:""}
 ${(r.skeleton&&r.skeleton.length)?`<div class="small" style="color:var(--warn,#c98a00)"><b>骨架（不算完成）：</b>${esc(r.skeleton.join("、"))}</div>`:""}
 ${(r.archived_reason)?`<div class="small" style="color:var(--warn,#c98a00)"><b>為什麼封存：</b>${esc(r.archived_reason)}</div>`:""}
 ${(r.failure&&r.failure.length)?failureList(r.id,r.failure):""}
 ${can?`<button class="btn-ok ${RUNNING.has(r.id)?"btn-running":""}" data-run-queue="${esc(r.id)}"${(RUNBUSY||RUNNING.has(r.id))?" disabled":""}>${RUNNING.has(r.id)?"執行中…":(RUNBUSY?"啟動中…":"啟動")}</button>`:`<span class="small">${esc(KIND[r.kind]?KIND[r.kind].d:"")}</span>`}</div>`;
}
function requests(){
 const el=document.getElementById("requests");
 if(!REQS.length){el.innerHTML='<div class="list"><div class="empty">沒有 request</div></div>';return}
 // 2026-12-23 (owner): 「什麼是用不到的過時的佇列，什麼是需要正確的佇列，
 // 為什麼都沒刪除，這樣資訊很亂」. The request list is now split into
 // three clear groups: what still has to run, what is finished, and what
 // was put away. The archived ones keep their files (audit trail) but
 // have no start button.
 const BUCKET={
  active:{t:"需要啟動的佇列",d:"還沒做、或值得重跑；只有這裡有啟動按鈕"},
  completed:{t:"已完成（保留紀錄）",d:"已完成並通過檢驗，不需要再啟動；檔案保留作稽核"},
  archived:{t:"過時／封存（不再啟動）",d:"已被取代或不是待做工作；檔案保留作稽核，但不再出現在可啟動清單"}};
 // self-tests are regression evidence, not pending work - they are
 // rendered in the 佇列狀態 panel instead of here
 const allWork=REQS.filter(r=>!r.selftest);
 const work=allWork.filter(r=>todoMine(r.project));
 // 2026-12-21 (owner): "關卡-> 啟動G1 , 啟動佇列->啟動 : 又是2個位置都有
 // 啟動?" - a gate request must have exactly one start button. The gate
 // panel owns the gates, so the gate requests are not listed here.
 const isGate=r=>/^gate-/.test(r.id||"");
 const workOnly=work.filter(r=>!isGate(r));
 const hiddenReqs=allWork.filter(r=>!isGate(r)&&!todoMine(r.project)).length;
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
 let html=otherNote(hiddenReqs,"佇列");
 if(!workOnly.length) html+='<div class="list"><div class="empty">這個專案沒有要從這裡啟動的佇列（關卡佇列在「關卡」頁啟動）</div></div>';
 if(RUNMSG){
  const hd=RUNOK?"已送出":"啟動失敗";
  const lines=RUNMSG.split("\n");
  const body=lines.length>1?lines.slice(1).join("\n"):lines[0];
  html+=`<div class="run-banner ${RUNOK?"ok":"err"}" id="run-msg">
   <span class="run-hd">${esc(hd)}：${esc(lines[0])}</span>
   ${body?`<span class="run-body">${esc(body)}</span>`:""}</div>`;
 }
 // inside the active bucket the old five kinds still tell the owner what
 // state a request is in (never run / interrupted / failed / running)
 const groups=[["active","需要啟動的佇列",[["never","尚未執行過"],["stale","上次中斷，可以重跑"],["failed","已執行過（失敗）"],["running","執行中"]]],
               ["completed","已完成（保留紀錄）",[]],
               ["archived","過時／封存（不再啟動）",[]]];
 for(const [bk,title,kinds] of groups){
  const g=workOnly.filter(r=>(r.bucket||"active")===bk);
  if(!g.length) continue;
  html+=`<div class="list" style="margin-top:12px"><div class="item"><b>${esc(title)}</b>　<span class="small">${esc(BUCKET[bk].d)}</span></div>`;
  if(bk==="active"){
   for(const [k,kt] of kinds){
    const gg=g.filter(r=>(r.kind||"never")===k);
    if(!gg.length) continue;
    html+=`<div class="small" style="margin:8px 0 4px">${esc(kt)}</div>`;
    html+=gg.map(r=>row(r,KIND[k].can)).join("");
   }
  }else if(bk==="completed"){
   html+=g.map(r=>row(r,false)).join("");
  }else{
   html+=g.map(r=>row(r,false)).join("");
  }
  html+='</div>';
 }
 el.innerHTML=html;
 // CSP is script-src 'self' - inline event handlers are blocked, so the
 // 啟動 button is wired here instead of with onclick=
 el.querySelectorAll("button[data-run-queue]").forEach(b=>b.addEventListener("click",()=>{
  startQueue(b.dataset.runQueue,b);
 }));
 // 2026-12-21: the failure reasons here are a drop down too, so the
 // owner can read one of them without a wall of text.
 bindDrafts(el);
}
async function loadRequests(){
 try{const r=await fetch("/api/requests.json",{cache:"no-store"});REQS=await r.json();}catch(e){REQS=[]}
 RUNNING.clear();
 for(const r of REQS) if((r.kind||"never")==="running") RUNNING.add(r.id);
 requests();
}
let QUEUES=[];
// 2026-12-21 (owner): the queue list was too long - every queue showed
// its full detail. He wants one short line per queue and the rest only
// when he opens it. The open state is kept here, because the page
// redraws every 10 seconds and would otherwise fold it shut again.
const QDOPEN=new Set();
function queues(q){
 QUEUES=q||[];
 const el=document.getElementById("queues");
 if(!el) return;
 // group the approvals by queue+baton so each one lands under its baton
 const byBat=new Map();
 for(const a of APPROVALS){const k=(a.queue||"")+"||"+(a.baton||"");if(!byBat.has(k))byBat.set(k,[]);byBat.get(k).push(a);}
 const shown=new Set();
 const mine=QUEUES.filter(x=>todoMine(x.project));
 const hiddenQ=QUEUES.length-mine.length;
 const cards=mine.map(x=>{const qn=x.queue||x.name||"";
 const head=`<b>${esc(qn)}</b> <span class="st st-${QK[x.status]||"idle"}">${QL[x.status]||esc(x.status)}</span> <span class="small">${esc(x.host)} 更新於 ${tm(x.updated)}</span>
 ${x.archived?`<span class="small" style="color:var(--warn,#c98a00)">　【封存：不再是待做工作】</span>`:""}
 ${x.summary?`<div class="small">要做的事：${esc(x.summary)}</div>`:""}
 ${x.total?`<div class="small">實際產出：${x.have} / ${x.total}${x.missing&&x.missing.length?"　缺："+esc(x.missing.join("、")):""}</div>`:""}
 ${(x.skeleton&&x.skeleton.length)?`<div class="small" style="color:var(--warn,#c98a00)"><b>骨架（不算完成）：</b>${esc(x.skeleton.join("、"))}</div>`:""}
 ${(x.failure&&x.failure.length)?`<div class="small" style="color:var(--bad)">失敗原因（${x.failure.length} 項，點開看全文）：${esc(String(x.failure[0]).slice(0,120))}${x.failure.length>1?" …":""}</div>`:""}`;
 const detail=`<div class="item">
 ${x.note?`<div class="small">${esc(x.note)}</div>`:""}
 ${x.stage?`<div class="small">專案 ${esc(x.project)}｜關卡 ${(x.stage.gates||[]).map(g=>g===x.stage.gate?`<b>${esc(g)}</b>`:esc(g)).join(" → ")}｜目前：${esc(x.stage.gate)} ${PL[x.stage.phase]||esc(x.stage.phase)}${x.stage.attempt?`｜已退回 ${x.stage.attempt} 次（QA ${x.stage.returns?x.stage.returns.QA:0}、PM ${x.stage.returns?x.stage.returns.PM:0}）`:""}</div>`:""}
 ${(x.stage&&x.stage.last_fail)?`<div class="small" style="color:#c2410c"><b>${esc(x.stage.last_fail.by)} 判定 fail${x.stage.last_fail.n?("（第 "+x.stage.last_fail.n+" 次）"):""}</b>${x.stage.last_fail.report?`　報告：${esc(x.stage.last_fail.report)}`:""}</div>${(x.stage.last_fail.evidence_problems&&x.stage.last_fail.evidence_problems.length)?`<div class="small" style="color:var(--warn,#c98a00)"><b>QA 報告格式不合規定（會被退回重寫）：</b>${esc(x.stage.last_fail.evidence_problems.slice(0,3).join("；"))}</div>`:""}${failureList(qn,x.stage.last_fail.reasons||[])}`:""}</div>`+
 x.batons.map((b,i)=>{const k=qn+"||"+(b.id||"");const ap=byBat.get(k)||[];ap.forEach(a=>shown.add((a.queue||"")+"||"+(a.baton||"")));
 return `<div class="item gate"><b>${i+1}</b><div>${b.qa_of?`<span class="small">QA 檢驗 ${esc(b.qa_of)}：</span>`:""}${esc(b.id)} <span class="small">${esc(b.profile)}${b.easyeda?"・EasyEDA":""}</span>
 ${b.qa&&QAL[b.qa]?` <span class="st st-${QAL[b.qa][0]}">${QAL[b.qa][1]}</span>`:""}${b.qa_report?` <span class="small">${esc(b.qa_report)}</span>`:""}
 ${b.note?`<div class="small">${esc(b.note)}</div>`:""}</div><span class="st st-${QK[b.status]||"idle"}">${QL[b.status]||esc(b.status)}</span>
 ${ap.length?`<div class="approval-inline">${ap.map(approvalItem).join("")}</div>`:""}</div>`}).join("");
 return `<details class="qcard" data-q="${esc(qn)}"${QDOPEN.has(qn)?" open":""}><summary class="item">${head}</summary>${detail}</details>`}).join("");
 // approvals whose queue has no card still have to be visible
 const orphan=APPROVALS.filter(a=>!shown.has((a.queue||"")+"||"+(a.baton||""))&&todoMine(a.project||projOf(a.queue)));
 const orphanHtml=orphan.length?`<div class="list" style="margin-bottom:12px"><div class="item"><b>其他佇列的待辦</b>
 ${orphan.map(a=>`<div class="item gate"><div><b>${esc(a.queue)}</b>　棒次 <b>${esc(a.baton)}</b> <span class="small">${esc(a.profile)}｜${esc(a.age)}｜${esc(a.baton_status||a.source)}</span></div>${approvalItem(a)}</div>`).join("")}</div></div>`:"";
 if(!mine.length&&!orphan.length){el.innerHTML=otherNote(hiddenQ,"佇列")+'<div class="list"><div class="empty">這個專案沒有進行中的佇列（近 24 小時內），也沒有待批准的事項。</div></div>';return}
 el.innerHTML=otherNote(hiddenQ,"佇列")+cards+orphanHtml;
 // remember which cards the owner opened, so the 10 second redraw does
 // not fold them shut again
 el.querySelectorAll("details.qcard").forEach(d=>{
  d.addEventListener("toggle",()=>{
   const k=d.dataset.q;
   if(d.open) QDOPEN.add(k); else QDOPEN.delete(k);
  });
 });
 bindApprovals(el);
 // 2026-12-21: the failure reasons of a queue card are a drop down too.
 bindDrafts(el);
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
 // A gate whose queue is still running is red, not the yellow of
 // "待批准". The owner asked for every "執行中" to be red
 // (2026-12-21), and the gate cell has its own classes, so the
 // .st-running rule does not reach it.
 if(r.running) return "running";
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
 try{if(PDEC.project!==GATE_SEL) pdecLoad();}catch(e){}
 try{if(PMSTATE.project!==GATE_SEL) pmModeLoad();}catch(e){}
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
   (r.running?`<span class="small st-running-txt">執行中…</span>`:
    // 2026-12-21 (owner): "關卡:G0 已批准 已有佇列? 不是已完成" - an
    // approved gate reads as approved. The request file staying on disk
    // after the gate closed is normal and must not be shown as its state.
    // The status column already says 已批准, so no second label here.
    (r.approved?"":
     (r.finished?`<span class="small">已完成（產出已到位）</span>`:
      (r.queue?`<span class="small">已有佇列</span>`:
       (r.blocked_by?`<span class="small">需先批准 ${esc(r.blocked_by)}</span>`:"")))));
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
   ${(r.failure&&r.failure.length)?failureList(r.queue||r.gate,r.failure):""}
   ${(r.failure_report)?`<div class="small">完整 QA 報告：${esc(r.failure_report)}</div>`:""}
   ${(r.failure&&r.failure.length)?`<div style="margin-top:8px">
    ${r.redo_ready?`<div class="small">已備好重做派工：<b>${esc(r.redo_ready)}</b>（負責角色由前一輪的 gate request 指定）。請在「啟動佇列」按「啟動」。</div>
     <button class="btn-gate" data-redo-gate="${esc(r.gate)}" data-gate-project="${esc(cur.project)}">重新備一份派工</button>`:
     `<button class="btn-gate" data-redo-gate="${esc(r.gate)}" data-gate-project="${esc(cur.project)}">備好重做派工</button>
     <div class="small">PM 會照 QA 的理由寫好一份派工（由專業角色執行）；這份派工不會自己跑，備好後在「啟動佇列」按啟動。</div>`}
   </div>`:""}
   ${(r.instr&&r.instr.baton)?`<div style="margin-top:8px">
    <div class="small">${esc(r.instr.description||"這一根棒子需要你的指示，給了指示就會重跑")}</div>
    <div style="margin-top:6px"><textarea class="inp" rows="3" data-draft="${esc(draftKey(r.queue||r.gate,r.instr.baton))}" placeholder="要給這一根棒子的指示（例：改用 X 路徑、不要動 Y、補做 Z）"></textarea></div>
    <div style="margin-top:6px"><button class="btn-ok" data-inst="${esc(r.queue||"")}" data-baton="${esc(r.instr.baton)}">送出指示並重跑</button>
    <span class="small" data-msg="${esc(draftKey(r.queue||r.gate,r.instr.baton))}"></span></div></div>`:""}
  </div></details>`}).join("");
 // Rebuilding the panel with innerHTML every 10 seconds replaces the
 // buttons, so a click that was aimed at "start G0" can land on whatever
 // took its place. Rebuild only when the panel really changed.
 const sig=opts+"|"+cells+"|"+JSON.stringify(cur.rows.map(r=>[r.gate,r.failure,r.instr,r.redo_ready]))+"|"+(GATEMSG?(GATEMSG.text+"|"+GATEMSG.ok):"");
 if(sig===GATESIG) return;
 GATESIG=sig;
 el.innerHTML=`<div class="list" style="margin-bottom:12px">
 <div class="item"><select class="inp" id="gate-project">${opts}</select>
  <input class="inp" id="new-project-name" placeholder="新專案名稱" style="max-width:220px" value="${esc(NEWPROJ||"")}">
  <button class="btn" id="new-project-go">建立專案</button>
  <button class="btn btn-no" id="pdel-open" title="先預覽、備份，再刪除">刪除專案</button>
 </div>
 ${GATEMSG?`<div class="item">${GATEMSG.ok?"<b>已完成</b>":(GATEMSG.text.startsWith("ℹ️")?"<b>已經在跑</b>":(GATEMSG.text.startsWith("正在")?"<b>處理中</b>":"<b>失敗</b>"))}<div class="small" style="white-space:pre-wrap">${esc(GATEMSG.text)}</div></div>`:""}
 <div class="matrix">${cells}</div></div>`;
 const s=el.querySelector("#gate-project");
 if(s) s.addEventListener("change",()=>{GATE_SEL=s.value;gates(g);loadG6();if(LASTD){todoList(LASTD);topInfo(LASTD);}queues(QUEUES);requests();});
 const po=el.querySelector("#pdel-open");
 if(po) po.addEventListener("click",()=>pdelOpen(GATE_SEL));
 const np=el.querySelector("#new-project-go");
 if(np) np.addEventListener("click",()=>{
  const inp=el.querySelector("#new-project-name");
  createProject(inp?inp.value:"",np);
 });
 el.querySelectorAll("button[data-start-gate]").forEach(b=>b.addEventListener("click",(ev)=>{
  ev.preventDefault();ev.stopPropagation();
  startGate(b.dataset.startGate,b.dataset.gateProject,b);
 }));
 // 2026-12-21 (owner): "為什麼 PM 不會自動派工?" - preparing the re-do
 // request is a PM job; starting it is the owner's.
 el.querySelectorAll("button[data-redo-gate]").forEach(b=>b.addEventListener("click",(ev)=>{
  ev.preventDefault();ev.stopPropagation();
  proposeRedo(b.dataset.redoGate,b.dataset.gateProject,b);
 }));
 // 2026-12-21 (owner): the gate request is started here, so the
 // instruction box for a stuck baton lives here too.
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
   if(j.ok){setTimeout(load,800)}else{b.disabled=false}
  }catch(e){if(msg) msg.textContent="失敗："+e;b.disabled=false}
 }));
 bindDrafts(el);
}
// The page redraws every 10 seconds, so whatever the owner typed must
// be remembered and put back. 2026-12-21: the gate panel has an
// instruction box too, so it needs the same treatment.
function bindDrafts(root){
 root.querySelectorAll("textarea[data-draft]").forEach(t=>{
  t.addEventListener("input",()=>{DRAFT[t.dataset.draft]=t.value});
  if(DRAFT[t.dataset.draft]) t.value=DRAFT[t.dataset.draft];
 });
 // 2026-12-21 (owner): "可以也使用下拉選單?" - picking a reason shows
 // that one in full, so the panel does not grow into a wall of text.
 // The same queue can appear in more than one panel (the gate panel and
 // the queue card), so every one of them has to follow the choice.
 root.querySelectorAll("select[data-fail-sel]").forEach(s=>{
  const key=s.dataset.failSel;
  const show=()=>{
   FAILEDGE[key]=parseInt(s.value,10)||0;
   const full=(FAILTEXT[key]||[])[FAILEDGE[key]];
   if(full===undefined) return;
   // the same queue can sit in more than one panel (the gate panel and
   // the queue card), and those panels are separate containers, so the
   // whole document has to be updated - not just this one.
   document.querySelectorAll(`[data-fail-body="${CSS.escape(key)}"]`).forEach(b=>{b.textContent=full});
   document.querySelectorAll(`details.fail-all[data-fail-all="${CSS.escape(key)}"]`).forEach(d=>{d.open=false});
  };
  s.addEventListener("change",show);
  show();
 });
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
// 2026-12-21 (owner): "為什麼 PM 不會自動派工?" - the PM prepares the
// re-do request from the QA's own reasons; the owner starts it.
async function proposeRedo(gate,proj,btn){
 if(RUNBUSY){return}
 RUNBUSY=true;
 btn.disabled=true; btn.textContent="備好中…";
 try{
  const r=await fetch("/api/gate/redo",{method:"POST",headers:{"Content-Type":"application/json"},
   body:JSON.stringify({project:proj,gate:gate})});
  const j=await r.json();
  GATEMSG={text:(j.message||""),ok:!!j.ok,at:Date.now()};
 }catch(e){ GATEMSG={text:"失敗："+e,ok:false,at:Date.now()}; }
 RUNBUSY=false;
 btn.disabled=false; btn.textContent="備好重做派工";
 if(GATEMSG.ok){setTimeout(load,1200);}else{gates(GATES);}
}
// ------------------------------------------------------------ G6 box
// 2026-12-21 (owner): "可在 WEB GUI 做完全部 G0~G6". G0-G5 already run
// from this page. G6 is the gate that spends the owner's money, so the
// owner decided that approving it here needs a one-time confirmation
// code the PM hands over.
//
// The box only shows when there is something to do: G6 is approved, or
// its review pack exists, or a code is waiting. Otherwise the section
// is hidden - an empty box on the page is just noise.
let G6MSG=null, G6SIG=null, G6CODE="";
function g6Box(st){
 const sec=document.getElementById("g6sec");
 const el=document.getElementById("g6");
 if(!sec||!el) return;
 if(!st){sec.hidden=true;el.innerHTML="";G6SIG=null;return}
 const pack=st.review_pack||{};
 // 2026-12-29 (owner): "還沒到 G5 要確認碼 show G6 最終下單批准：這是不對的" -
 // the box appears only when G5 is approved (G6 is next) or G6 is approved.
 // A review pack or a waiting code alone is not a reason to show it.
 const show=st.approved||st.prev_gate_ok;
 if(!show){sec.hidden=true;el.innerHTML="";G6SIG=null;return}
 sec.hidden=false;
 const codeState=st.code_state||"";
 const codeNote=codeState==="ready"?"一次性確認碼已備妥（PM 產生）":
  (codeState==="used"?"確認碼已用過":"尚未產生確認碼");
 const packBox=pack.exists?
  `<details><summary>審核包：${esc(pack.name||"")}</summary><pre>${esc(pack.text||"")}</pre></details>`:
  `<div class="small">⚠ 還沒有審核包（reviews/gate_review_G6_*.md），不能批准。</div>`;
 const blocker=st.prev_gate_ok?"":`<div class="small">⚠ 前一關 G5 還沒批准，不能先批准 G6。</div>`;
 const body=st.approved?
  `<div class="item"><b>G6 已批准</b>　狀態：${esc(st.status||"")}
   <button class="btn btn-warn" data-g6-revoke="1">撤銷 G6 批准</button></div>`:
  `<div class="item">
   <div>狀態：${esc(st.status||"待批准")}　${esc(codeNote)}</div>
   ${blocker}
   ${packBox}
   <div style="margin-top:10px">
    <input class="inp" id="g6-code" placeholder="輸入一次性確認碼" style="max-width:200px" value="${esc(G6CODE)}">
    <button class="btn btn-ok" data-g6-approve="1"${st.prev_gate_ok&&pack.exists?"":" disabled"}>批准 G6（花錢下單）</button>
   </div>
   <div class="small" style="margin-top:6px">確認碼：到「跟 PM 說話」直接說「給我 ${esc(GATE_SEL||"<專案>")} 的 G6 確認碼」（不要用 /plan）；
    或在 CLI 跟 Kiro 要。1 小時內有效、用一次就失效。</div>
  </div>`;
 const sig=JSON.stringify([st.status,st.approved,codeState,pack.name,G6MSG?G6MSG.text:""]);
 if(sig===G6SIG) return;
 G6SIG=sig;
 el.innerHTML=`<div class="list">${body}
  ${G6MSG?`<div class="item"><div class="small" style="white-space:pre-wrap">${esc(G6MSG.text)}</div></div>`:""}
 </div>`;
 const codeInp=el.querySelector("#g6-code");
 if(codeInp){
  codeInp.addEventListener("input",()=>{G6CODE=codeInp.value});
 }
 const ap=el.querySelector("[data-g6-approve]");
 if(ap) ap.addEventListener("click",()=>g6Approve(ap));
 const rv=el.querySelector("[data-g6-revoke]");
 if(rv) rv.addEventListener("click",()=>g6Revoke(rv));
}
async function g6Approve(btn){
 if(RUNBUSY) return;
 const code=(document.getElementById("g6-code")||{}).value||"";
 if(!code.trim()){G6MSG={text:"請先輸入一次性確認碼"};g6Box(G6STATE);return}
 RUNBUSY=true; btn.disabled=true; btn.textContent="批准中…";
 try{
  const r=await fetch("/api/g6/approve",{method:"POST",headers:{"Content-Type":"application/json"},
   body:JSON.stringify({project:GATE_SEL,code:code})});
  const j=await r.json();
  G6MSG={text:(j.ok?"✔ ":"✘ ")+(j.message||"")};
  if(j.ok) G6CODE="";
 }catch(e){ G6MSG={text:"失敗："+e}; }
 RUNBUSY=false;
 g6Box(G6STATE);
 setTimeout(load,1200);
}
async function g6Revoke(btn){
 if(RUNBUSY) return;
 RUNBUSY=true; btn.disabled=true; btn.textContent="撤銷中…";
 try{
  const r=await fetch("/api/g6/revoke",{method:"POST",headers:{"Content-Type":"application/json"},
   body:JSON.stringify({project:GATE_SEL})});
  const j=await r.json();
  G6MSG={text:(j.ok?"✔ ":"✘ ")+(j.message||"")};
 }catch(e){ G6MSG={text:"失敗："+e}; }
 RUNBUSY=false;
 g6Box(G6STATE);
 setTimeout(load,1200);
}
// ------------------------------------------------------------ talk to the PM
// 2026-12-21 (owner): "為何不跟你一樣有一輸入窗？" - the page could ask
// the owner questions but the owner had no way to answer in his own
// words. This box is always there: it is a normal chat box, not a
// form that appears only when there are questions.
//
// The text is kept in PMDRAFT so the 10 second refresh never eats what
// the owner is typing.
const PMDRAFT={key:""};
// the chat log for this page view (the PM side keeps the real history
// in its own session)
// 2026-12-21 (owner): "跟 PM 說話:有清除機制嗎不然會很長喔" - the log
// must not grow without bound. Two limits: the page keeps only the
// last PMKEEP messages, and the PM's own session is reset when the
// owner clears the box (that session had grown to 58 messages and 33
// tool calls, which made every answer slower).
const PMKEEP=20;
let PMCHAT=[];
function pmChatBox(){
 const el=document.getElementById("pmchat");
 if(!el) return;
 if(!PMCHAT.length){ el.innerHTML=""; return; }
 el.innerHTML=PMCHAT.map(m=>`<div class="item"><div class="small"><b>${m.who==="me"?"老闆":"PM"}</b>${m.used==="plan"?"【計畫】":(m.used==="dispatch"?"【交辦】":"")}　${esc(m.at||"")}${m.kind==="queued"?"　（已排入佇列）":""}</div>
 <div style="white-space:pre-wrap">${esc(m.text)}</div></div>`).join("");
}
function pmChatPush(m){
 PMCHAT.push(m);
 while(PMCHAT.length>PMKEEP) PMCHAT.shift();
 pmChatBox();
}
// 2026-12-29 (owner): one box. /plan ... = plan mode (the PM only looks and
// proposes; stays until /go or /cancel); plain text = 交辦模式. The mode is
// the server's (per project), so this only shows it.
let PMSTATE={mode:"dispatch",has_plan:false,project:null,last_cmd:""};
// 2026-12-30 (owner): "LED 需要cancel嗎？" -> no. There are two states only:
// plan mode (amber) and 交辦模式 (green); /go and /cancel are actions, shown
// as a hint. The lit LED blinks while the PM is working on a message.
function pmLed(){
 return PMSTATE.mode==="plan"?"plan":"go";
}
function pmModeShow(){
 const lit=pmLed();
 document.querySelectorAll("#pmleds [data-led]").forEach(e=>{
  e.classList.toggle("lit",e.dataset.led===lit);
  e.classList.toggle("busy",e.dataset.led===lit&&!!PMSTATE.busy);
 });
 const hint=document.getElementById("pmledhint");
 if(hint) hint.textContent=PMSTATE.mode==="plan"?"計畫模式中：/go 執行、/cancel 放棄":"開頭打 /plan 可以先規劃、不動手";
 const bar=document.getElementById("pmmodebar");
 if(!bar) return;
 const plan=PMSTATE.mode==="plan";
 bar.className="pmmode "+(plan?"pmmode-plan":"pmmode-dispatch");
 bar.textContent=plan
  ?"計畫模式中：PM 只查證、提計畫，不動手。可以繼續問或修改計畫；/go 執行（可補一句），/cancel 放棄。"
  :"交辦模式：PM 會做事（不會自己啟動關卡或佇列）。先打 /plan 可以只規劃不動手。";
 const ta=document.getElementById("pmtext");
 if(ta) ta.placeholder=plan
  ?"繼續問或修改計畫；打 /go 執行、/cancel 放棄"
  :"要 PM 做什麼（例：把 G1 的兩份交付物改到能過 QA）；開頭打 /plan 先規劃";
}
async function pmModeLoad(){
 if(!GATE_SEL) return;
 try{
  const r=await fetch("/api/pm/mode?project="+encodeURIComponent(GATE_SEL),{cache:"no-store"});
  const j=await r.json();
  if(j.ok){PMSTATE={mode:j.mode,has_plan:!!j.has_plan,project:GATE_SEL,last_cmd:j.last_cmd||"",busy:PMSTATE.busy};}
 }catch(e){}
 pmModeShow();
}
function pmSetup(){
 const ta=document.getElementById("pmtext");
 const btn=document.querySelector("[data-pm-send]");
 const clr=document.querySelector("[data-pm-clear]");
 const chk=document.querySelector("[data-channel-check]");
 if(!ta||!btn) return;
 if(ta.value!==PMDRAFT.key && PMDRAFT.key!=="") ta.value=PMDRAFT.key;
 // 2026-12-22: the channel check button is static HTML now, so it is
 // bound once by agents(). It used to be bound here as well, which
 // meant two listeners on the same button -> one click ran the check
 // twice.
 if(chk&&chk.dataset.bound!=="1"){
  chk.dataset.bound="1";
 }
 if(PMSTATE.project!==GATE_SEL) pmModeLoad(); else pmModeShow();
 if(btn.dataset.bound==="1") return;
 btn.dataset.bound="1";
 ta.addEventListener("input",()=>{PMDRAFT.key=ta.value;});
 btn.addEventListener("click",()=>pmSend(btn));
 if(clr&&clr.dataset.bound!=="1"){
  clr.dataset.bound="1";
  clr.addEventListener("click",()=>pmClear(clr));
 }
}
async function channelCheck(btn){
 // 2026-12-22 (owner): "按下去... -> 沒有回應"
 // The old code shared RUNBUSY with every other action. A PM reply
 // takes ~45 s, so pressing this while one was in flight hit
 // "if(RUNBUSY) return;" and the button did nothing at all, with no
 // message. The channel check has its own flag now, and it says so.
 // 2026-12-22 (later): the button itself used to live inside #agents,
 // which is re-drawn every 10 s. A click on the detached old element
 // did nothing. The button now lives in static HTML; here we only
 // update its label and the result span.
 if(CHKBUSY){ chkShow("檢查進行中，請稍候…"); return; }
 CHKBUSY=true;
 chkShow("正在問每個 Agent 一句話，六個約 10～20 秒…");
 try{
  const r=await fetch("/api/channels/check",{method:"POST",
   headers:{"Content-Type":"application/json"},body:JSON.stringify({})});
  const j=await r.json();
  const list=(j.channels||[]).map(c=>
   `${c.ok?"✔":"✘"} ${c.profile}：${c.ok?(c.reply||"有回應").slice(0,40):c.why}`);
  chkShow(`可收活 ${j.alive||0} / ${j.total||0}<br>`+list.map(t=>esc(t)).join("<br>"));
 }catch(e){ chkShow("失敗："+esc(String(e))); }
 CHKBUSY=false;
 // the label is written by chkShow() while CHKBUSY is still true, so
 // the button would keep saying "檢查中…". Fix it now that we are done.
 const b=document.querySelector("[data-channel-check]");
 if(b) b.textContent="檢查各 Agent 通道是否可收活";
}
function chkShow(html){
 CHKNOTE=html;
 const n=document.getElementById("chcheck");
 if(n) n.innerHTML=html;
 const b=document.querySelector("[data-channel-check]");
 if(b) b.textContent=CHKBUSY?"檢查中…":"檢查各 Agent 通道是否可收活";
}
async function pmClear(btn){
 if(RUNBUSY) return;
 RUNBUSY=true; btn.disabled=true; btn.textContent="清除中…";
 try{
  const r=await fetch("/api/pm/clear",{method:"POST",headers:{"Content-Type":"application/json"},
   body:JSON.stringify({project:GATE_SEL})});
  const j=await r.json();
  PMCHAT=[];
  pmChatBox();
  const note=document.getElementById("pmnote");
  if(note) note.textContent=(j.ok?"✔ 對話已清除。":"✘ "+(j.message||"清除失敗"));
 }catch(e){ const note=document.getElementById("pmnote"); if(note) note.textContent="失敗："+e; }
 RUNBUSY=false; btn.disabled=false; btn.textContent="清除對話";
}
async function pmSend(btn){
 if(RUNBUSY) return;
 const ta=document.getElementById("pmtext");
 const note=document.getElementById("pmnote");
 const text=(ta||{}).value||"";
 if(!text.trim()){ if(note) note.textContent="訊息是空的。"; return; }
 RUNBUSY=true; btn.disabled=true;
 const t0=text.trim().toLowerCase();
 const willPlan=t0.startsWith("/plan")||(PMSTATE.mode==="plan"&&!t0.startsWith("/go")&&!t0.startsWith("/cancel"));
 btn.textContent=willPlan?"PM 回覆中（計畫）…":"PM 做事中…";
 PMSTATE.busy=true; pmModeShow();
 if(note) note.textContent=willPlan?"PM 正在查證、整理計畫，請稍候…":"PM 正在做事，可能要幾分鐘…";
 // show the owner's own words straight away
 pmChatPush({who:"me",text:text,at:new Date().toLocaleTimeString("zh-TW",{hour12:false})});
 try{
  const r=await fetch("/api/pm/message",{method:"POST",headers:{"Content-Type":"application/json"},
    body:JSON.stringify({project:GATE_SEL,text:text})});
  const j=await r.json();
  if(j.ok){
   pmChatPush({who:"pm",text:j.message||"",kind:j.kind||"chat",used:(j.info||{}).used,
    at:new Date().toLocaleTimeString("zh-TW",{hour12:false})});
   PMDRAFT.key=""; if(ta) ta.value="";
   if(note) note.textContent=(j.kind==="queued"?"⚠ 已排入佇列，PM 下一輪會回覆。":(j.kind==="mode"?"✔ "+(j.message||""):"✔ PM 已回覆。"));
  }else{
   pmChatPush({who:"pm",text:"✘ "+(j.message||"送出失敗"),at:new Date().toLocaleTimeString("zh-TW",{hour12:false})});
   if(note) note.textContent="✘ "+(j.message||"");
  }
 }catch(e){ if(note) note.textContent="失敗："+e; }
 RUNBUSY=false; btn.disabled=false; btn.textContent="送出給 PM";
 PMSTATE.busy=false;
 await pmModeLoad();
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
// ------------------------------------------------------------ answer form
// 2026-12-21: the owner asked "web 要填在那？" - the questions were
// listed on the page but there was nowhere to type the answers. The
// form lives in its own section at the top of the page, because the
// owner has to scroll a long way to reach the progress panel.
const ANSWERDRAFT={};
function answerBox(P){
 const el=document.getElementById("answerbox");
 const sec=document.getElementById("answersec");
 if(!el||!sec) return;
 // collect the questions of every queue that is waiting for answers
 const groups={};
 (P||[]).forEach(p=>{
  (p.asks&&p.asks.now||[]).forEach(a=>{
   if(!a.queue) return;                    // only queue questions
   const k=a.queue+"||"+a.gate;
   (groups[k]=groups[k]||{queue:a.queue,gate:a.gate,items:[]}).items.push(a);
  });
 });
 const keys=Object.keys(groups);
 // 2026-12-21: the owner asked for the original behaviour - when there
 // is nothing to answer, the whole "回答問題" section is not on the
 // page at all. It comes back when a question is waiting, and it goes
 // away again once the last question is answered.
 if(!keys.length){
  el.innerHTML="";
  sec.hidden=true;
  return;
 }
 sec.hidden=false;
 el.innerHTML=keys.map(k=>{
  const g=groups[k];
  const rows=g.items.map(a=>{
   const dk=g.queue+"||"+g.gate+"||"+a.id;
   const cur=ANSWERDRAFT[dk]!==undefined?ANSWERDRAFT[dk]:"";
   // 2026-12-21: the owner asked to go back to the original method -
   // a dropdown. The question and its plans are printed here: the
   // plans are the options of the dropdown.
   const opts=(a.options&&a.options.length)
    ? `<select class="inp" data-answer="${esc(dk)}">`+
      `<option value="">（不回答，維持待確認）</option>`+
      a.options.map(o=>`<option value="${esc(o)}"${cur===o?" selected":""}>${esc(o)}</option>`).join("")+
      `</select>`
    : `<textarea class="inp" rows="2" data-answer="${esc(dk)}" placeholder="輸入答案（留空＝維持待確認）">${esc(cur)}</textarea>`;
   const sug=(a.suggest)?`<div class="small">PM 建議：${esc(a.suggest)}</div>`:"";
   return `<div class="aq"><div class="aq-t"><b>${esc(a.id)}</b> ${esc(a.text)}</div>${opts}${sug}</div>`;
  }).join("");
  // 2026-12-21: the owner confirmed that an answered question must
  // disappear from the page ("回答完會消失嗎？" → yes). So there is no
  // list of answered questions here - only the ones still waiting.
  return `<div class="list" style="margin-bottom:12px"><div class="item">`+
   `<b>${esc(g.queue)} / ${esc(g.gate)}：${g.items.length} 題等你回答</b>`+
   `<div class="small">問題與方案都列在下面，直接在選單中挑選即可。</div>`+
   `<div style="margin-top:6px">${rows}</div>`+
   `<div style="margin-top:10px"><button class="btn-ok" data-submit-answers="${esc(g.queue)}" data-submit-gate="${esc(g.gate)}">送出答案並繼續跑</button>`+
   `<span class="small" id="ansmsg-${esc(g.queue)}-${esc(g.gate)}"></span></div>`+
   `</div></div>`;
 }).join("");
 // keep what the owner typed across the 10s refresh
 el.querySelectorAll("[data-answer]").forEach(f=>{
  f.addEventListener("input",()=>{ANSWERDRAFT[f.dataset.answer]=f.value;});
  f.addEventListener("change",()=>{ANSWERDRAFT[f.dataset.answer]=f.value;});
 });
 el.querySelectorAll("[data-submit-answers]").forEach(b=>{
  b.addEventListener("click",()=>submitAnswers(b.dataset.submitAnswers,b.dataset.submitGate,b));
 });
}
async function submitAnswers(queue,gate,btn){
 const payload={queue:queue,gate:gate,answers:{}};
 document.querySelectorAll("[data-answer]").forEach(f=>{
  const dk=f.dataset.answer||"";
  if(!dk.startsWith(queue+"||"+gate+"||")) return;
  payload.answers[dk.split("||").pop()]=f.value;
 });
 btn.disabled=true;
 const msg=document.getElementById("ansmsg-"+queue+"-"+gate);
 try{
  const r=await fetch("/api/answers",{method:"POST",headers:{"Content-Type":"application/json"},
   body:JSON.stringify(payload)});
  const j=await r.json();
  if(msg) msg.textContent=(j.ok?"✔ ":"✘ ")+(j.message||"");
  if(j.ok){Object.keys(ANSWERDRAFT).forEach(k=>{if(k.startsWith(queue+"||")) delete ANSWERDRAFT[k]});}
  else btn.disabled=false;
 }catch(e){ if(msg) msg.textContent="✘ 送出失敗："+e; btn.disabled=false; }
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
  // 2026-12-22 (owner): a QA reason that needs the owner's decision can
  // be a long paragraph, so it is shown as a short headline with the
  // full text behind a click. The other asks stay one line each.
  const li=a=>a.kind==="decision"
   ? `<details class="ask-decision"><summary><span class="ask-badge">要你裁示</span>第 ${a.item}/${a.total} 項失敗原因 <span class="small">${esc(a.from||"")}</span></summary>
      <div class="ask-decision-body">${esc(a.text)}</div></details>`
   : `<div>・${esc(a.text)} <span class="small">${esc(a.from)}</span></div>`;
  const asks=p.active?`<div class="item"><b>現在要你回答（${esc(p.gate_label)}，只列這一關的問題）</b>${A.now.length?A.now.map(li).join(""):'<div class="small">沒有</div>'}</div>
  ${A.sw.length?`<div class="item"><b>需求與韌體（SW）要提供的資料</b>${A.sw.map(li).join("")}</div>`:""}
  ${A.later.length?`<div class="item"><details><summary>之後的關卡才需要回答（${A.later.length} 項，現在先不用管）</summary>${A.later.map(a=>`<div>・${esc(a.text)} <span class="small">${esc(DL[a.domain]||a.domain)}／${esc(a.from)}</span></div>`).join("")}</details></div>`:""}`:"";
  // 2026-12-26 (owner): next steps are objects {kind,text}; "do" = only the owner can do it
  const SK={do:["要你做","owner"],wait:["等待中","running"],info:["","idle"]};
  const stepRows=(p.steps||[]).map(x=>typeof x==="string"?{kind:"info",text:x}:x)
   .sort((a,b)=>["do","wait","info"].indexOf(a.kind)-["do","wait","info"].indexOf(b.kind))
   .map(x=>`<div class="next-step next-${esc(x.kind)}">${SK[x.kind]&&SK[x.kind][0]?`<span class="st st-${SK[x.kind][1]}">${SK[x.kind][0]}</span> `:"・"}${esc(x.text)}</div>`).join("");
  return `<div class="list" style="margin-bottom:12px"><div class="item"><b>${esc(p.project)}</b></div>
  <div class="item"><b>下一步</b>${stepRows}</div>${asks}${zrows}${hand}${rep}</div>`}).join("");
}
async function load(){
 try{const r=await fetch("/api/status.json",{cache:"no-store"});const d=await r.json();
  document.getElementById("meta").textContent="更新於 "+tm(d.generated_at)+"，每 10 秒自動更新";
  await loadApprovals();progress(d.progress);answerBox(d.progress);agents(d.agents);queues(d.queues||[]);gates(d.gates);host(d.host);
  pmSetup();
  await loadG6();
  LASTD=d;todoList(d);topInfo(d);
 }catch(e){document.getElementById("meta").textContent="讀取失敗："+e}
}
// G6's state comes from its own endpoint, because it needs the review
// pack text and the confirmation code state - neither of which belongs
// in the general status payload.
let G6STATE=null;
async function loadG6(){
 try{
  const proj=GATE_SEL;
  if(!proj){g6Box(null);return}
  const r=await fetch("/api/g6/status?project="+encodeURIComponent(proj),{cache:"no-store"});
  if(!r.ok){g6Box(null);return}
  const j=await r.json();
  G6STATE=j.g6||null;
  g6Box(G6STATE);
 }catch(e){ g6Box(null); }
}
// ---- 2026-12-26 (owner): "web 也要可編輯 BOM csv" ----------------------
// The table is drawn only on load / gate switch / save, never by the 10 s
// refresh. A save sends the sha256 the page loaded; the server refuses it
// (409) if the file changed in the meantime, so an agent's write is never
// overwritten silently. Rows from earlier gates cannot be removed (the BOM
// rule): they can only be marked status=刪除.
const BOM={project:"",gate:"G1",data:null,rows:[],dirty:false,busy:false};
const BOM_WIDE={description:"w-l",notes:"w-l",source:"w-l"};
const BOM_NARROW={item_id:"w-s",category:"w-s",qty:"w-s",pcb_layer:"w-s",x_mm:"w-s",y_mm:"w-s",rot_deg:"w-s",added_in:"w-s",changed_in:"w-s"};
function bomMsg(t,ok){const m=document.getElementById("bommsg");m.className="small "+(ok===true?"bom-ok":ok===false?"bom-bad":"");m.textContent=t||""}
function bomGates(){
 const el=document.getElementById("bomgates");
 el.innerHTML=["G1","G2","G3","G4"].map(g=>`<button class="btn bom-gate" data-bom-gate="${g}" aria-pressed="${g===BOM.gate}">${g}</button>`).join(" ");
 el.querySelectorAll("button[data-bom-gate]").forEach(b=>b.addEventListener("click",()=>{
  if(b.dataset.bomGate===BOM.gate)return;
  if(BOM.dirty&&!confirm("有未存檔的修改，確定要切換？"))return;
  BOM.gate=b.dataset.bomGate;bomGates();bomLoad();
 }));
}
function bomCheckBox(c){
 const el=document.getElementById("bomcheck");
 if(!c){el.innerHTML="";return}
 if(c.ok){el.innerHTML=`<div class="small bom-ok">bom_check 通過（${esc(JSON.stringify(c.counts||{}))}）</div>`;return}
 el.innerHTML=`<div class="small bom-bad">bom_check 有 ${c.problems.length} 個問題：</div><ul class="small">`+
  c.problems.slice(0,50).map(p=>`<li>${esc(p)}</li>`).join("")+(c.problems.length>50?`<li>…另有 ${c.problems.length-50} 項</li>`:"")+"</ul>";
}
function bomTable(){
 const d=BOM.data,wrap=document.getElementById("bomwrap");
 if(!d){wrap.innerHTML="";return}
 const cols=d.columns;
 let h=`<table class="bom-tbl"><thead><tr><th></th>${cols.map(c=>`<th>${esc(c)}</th>`).join("")}</tr></thead><tbody>`;
 BOM.rows.forEach((r,i)=>{
  const dead=(r.status||"").trim()==="刪除";
  const removable=(r.added_in||"")===BOM.gate;
  const act=removable?`<button class="btn btn-no" data-bom-del="${i}" title="刪除這一列（本關新增的列）">刪</button>`
   :`<button class="btn" data-bom-mark="${i}" title="上一關的列不能刪，只能標記 status=刪除">${dead?"復原":"標刪"}</button>`;
  h+=`<tr class="${dead?"bom-dead":""}"><td>${act}</td>`+cols.map(c=>
   `<td><input class="${BOM_WIDE[c]||BOM_NARROW[c]||""}${r.__dirty&&r.__dirty[c]?" bom-dirty":""}" data-r="${i}" data-c="${esc(c)}" value="${esc(r[c]??"")}"></td>`).join("")+"</tr>";
 });
 h+="</tbody></table>";
 wrap.innerHTML=h;
 wrap.querySelectorAll("input[data-r]").forEach(inp=>inp.addEventListener("input",()=>{
  const r=BOM.rows[+inp.dataset.r];r[inp.dataset.c]=inp.value;(r.__dirty=r.__dirty||{})[inp.dataset.c]=1;
  inp.classList.add("bom-dirty");BOM.dirty=true;bomMsg("有未存檔的修改");
 }));
 wrap.querySelectorAll("button[data-bom-del]").forEach(b=>b.addEventListener("click",()=>{
  BOM.rows.splice(+b.dataset.bomDel,1);BOM.dirty=true;bomTable();bomMsg("有未存檔的修改");
 }));
 wrap.querySelectorAll("button[data-bom-mark]").forEach(b=>b.addEventListener("click",()=>{
  const r=BOM.rows[+b.dataset.bomMark];const dead=(r.status||"").trim()==="刪除";
  r.status=dead?"選定":"刪除";if(!dead&&r.added_in!==BOM.gate)r.changed_in=BOM.gate;
  (r.__dirty=r.__dirty||{}).status=1;BOM.dirty=true;bomTable();bomMsg(dead?"已復原（未存檔）":"已標記刪除；請在 notes 寫理由（未存檔）");
 }));
}
function bomInfo(){
 const d=BOM.data,el=document.getElementById("bominfo");
 const dl=document.getElementById("bomdl");
 if(d&&d.exists){dl.href=`/api/bom/download?project=${encodeURIComponent(d.project)}&gate=${d.gate}`;dl.removeAttribute("aria-disabled");}
 else{dl.href="#";dl.setAttribute("aria-disabled","true");}
 if(!d){el.textContent="";return}
 let t=`${d.rel}　`+(d.exists?`最後修改 ${tm(d.mtime)}、${d.rows.length} 列`:"尚未建立（存檔會建立此檔）");
 if(d.prev)t+=`　上一關：${d.prev.split("/").pop()}`;else if(d.gate!=="G1")t+="　⚠ 上一關 BOM 不存在";
 if(d.approved)t+=`　⚠ ${d.gate} 已批准，修改會影響下一關的起點`;
 if(d.writer)t+=`　⛔ 佇列 ${d.writer} 正在寫這個檔，現在不能存`;
 if(d.exists&&d.file_columns.join(",")!==d.columns.join(","))t+="　⚠ 檔案表頭和規定不同，存檔會改成規定的表頭";
 if(d.repaired_rows)t+=`　⚠ 有 ${d.repaired_rows} 列含未加引號的逗號，多出的內容已接回 notes；按「存檔」會用正確格式重寫`;
 el.textContent=t;
}
async function bomLoad(){
 if(!BOM.project){return}
 bomMsg("讀取中…");
 try{
  const r=await fetch(`/api/bom?project=${encodeURIComponent(BOM.project)}&gate=${BOM.gate}`,{cache:"no-store"});
  const j=await r.json();
  if(!j.ok){BOM.data=null;bomTable();bomInfo();bomMsg(j.message||"讀取失敗",false);return}
  BOM.data=j;BOM.rows=j.rows.map(x=>Object.assign({__orig:1},x));BOM.dirty=false;
  bomTable();bomInfo();bomCheckBox(j.check);bomMsg("");
 }catch(e){bomMsg("讀取失敗："+e,false)}
}
function bomAdd(){
 if(!BOM.data)return;
 const row={};BOM.data.columns.forEach(c=>row[c]="");
 row.added_in=BOM.gate;row.status="選定";row.category=BOM.gate==="G4"?"M":"E";
 BOM.rows.push(row);BOM.dirty=true;bomTable();bomMsg("已新增一列（未存檔）");
 const w=document.getElementById("bomwrap");w.scrollTop=w.scrollHeight;
}
async function bomSave(btn){
 if(!BOM.data||BOM.busy)return;
 if(BOM.data.approved&&!confirm(`${BOM.gate} 已批准。修改已批准關卡的 BOM 會改變下一關的起點，確定要存？`))return;
 BOM.busy=true;btn.disabled=true;bomMsg("存檔中…");
 const cols=BOM.data.columns;
 const rows=BOM.rows.map(r=>{const o={};cols.forEach(c=>o[c]=r[c]??"");return o});
 try{
  const r=await fetch("/api/bom/save",{method:"POST",headers:{"Content-Type":"application/json"},
   body:JSON.stringify({project:BOM.project,gate:BOM.gate,file:BOM.data.file,base_sha256:BOM.data.sha256,rows})});
  const j=await r.json();
  bomMsg(j.message||(j.ok?"已存檔":"存檔失敗"),!!j.ok);
  if(j.ok){BOM.dirty=false;await bomLoad();bomMsg(j.message,true);}
 }catch(e){bomMsg("存檔失敗："+e,false)}
 BOM.busy=false;btn.disabled=false;
}
async function bomInit(){
 try{
  const r=await fetch("/api/bom",{cache:"no-store"});const j=await r.json();
  const s=document.getElementById("bomproj");
  s.innerHTML=(j.projects||[]).map(p=>`<option value="${esc(p)}">${esc(p)}</option>`).join("");
  BOM.project=s.value;
  s.addEventListener("change",()=>{
   if(BOM.dirty&&!confirm("有未存檔的修改，確定要切換專案？")){s.value=BOM.project;return}
   BOM.project=s.value;bomLoad();
  });
 }catch(e){bomMsg("讀取專案清單失敗："+e,false);return}
 document.querySelector("button[data-bom-reload]").addEventListener("click",()=>{
  if(BOM.dirty&&!confirm("重新載入會丟掉未存檔的修改，確定？"))return;bomLoad();});
 document.querySelector("button[data-bom-add]").addEventListener("click",bomAdd);
 const sv=document.querySelector("button[data-bom-save]");sv.addEventListener("click",()=>bomSave(sv));
 document.getElementById("bomdl").addEventListener("click",e=>{
  const d=BOM.data;
  if(!d||!d.exists){e.preventDefault();bomMsg("這一關的 BOM 還沒建立，沒有檔案可以匯出",false);return}
  if(BOM.dirty&&!confirm("匯出的是已存檔的版本，不含畫面上未存檔的修改。要繼續匯出嗎？")){e.preventDefault();}
 });
 window.addEventListener("beforeunload",e=>{if(BOM.dirty){e.preventDefault();e.returnValue=""}});
 bomGates();bomLoad();
}
// ---- 2026-12-26 (owner): change requests -----------------------------
const CRST={draft:["草稿：等你核准","owner"],in_progress:["進行中","running"],closed:["已結案","idle"],rejected:["已退回","idle"]};
let CRBUSY=false;
function crMsg(t,ok){const m=document.getElementById("crmsg");m.className="small "+(ok===true?"bom-ok":ok===false?"bom-bad":"");m.textContent=t||""}
async function crLoad(){
 const proj=document.getElementById("crproj").value;const el=document.getElementById("crlist");
 if(!proj){el.innerHTML="";return}
 try{
  const r=await fetch("/api/changes?project="+encodeURIComponent(proj),{cache:"no-store"});const j=await r.json();
  if(!j.ok){el.innerHTML=`<div class="small bom-bad">${esc(j.message||"讀取失敗")}</div>`;return}
  if(!j.changes.length){el.innerHTML='<div class="small">這個專案沒有變更單。</div>';return}
  el.innerHTML=j.changes.slice().reverse().map(c=>{
   const s=CRST[c.status]||[c.status,"idle"];
   const ver=Object.entries(c.verify||{}).map(([g,v])=>`${esc(g)}：${esc(v.join("、"))}`).join("；");
   const prog=(c.chain||[]).map(g=>`${esc(g)} ${j.gates[g]==="已批准"?"✓":"…"}`).join(" → ");
   const act=c.status==="draft"?`<div style="margin-top:6px"><button class="btn btn-ok" data-cr-approve="${esc(c.id)}">核准並開始變更</button>
     <input class="inp" style="width:260px;display:inline-block;margin:0 6px" placeholder="退回理由（選填）" data-cr-reason="${esc(c.id)}">
     <button class="btn btn-no" data-cr-reject="${esc(c.id)}">退回</button></div>`:"";
   return `<div class="item"><b>${esc(c.id)}</b> <span class="st st-${s[1]}">${esc(s[0])}</span> ${c.decision?`<span class="small">${esc(c.decision)}</span>`:""}
    <div>${esc(c.change)}</div>
    <div class="small">原因：${esc(c.reason)}　發現於 ${esc(c.found_at)}　起點 ${esc(c.start_gate)}　影響：${esc((c.impact||[]).map(t=>t+" "+(c.labels[t]||"")).join("、"))}</div>
    <div class="small">下游驗證：${ver||"—"}</div><div class="small">重新批准進度：${prog}</div>
    <div class="small">檔案：${esc(c.file)}${c.snapshot?`　備份：${esc(c.snapshot.file)}`:""}</div>${act}</div>`}).join("");
  el.querySelectorAll("button[data-cr-approve]").forEach(b=>b.addEventListener("click",()=>crDecide(proj,b.dataset.crApprove,"approve",b)));
  el.querySelectorAll("button[data-cr-reject]").forEach(b=>b.addEventListener("click",()=>{
   const inp=el.querySelector(`input[data-cr-reason="${b.dataset.crReject}"]`);crDecide(proj,b.dataset.crReject,"reject",b,inp?inp.value:"")}));
 }catch(e){el.innerHTML=`<div class="small bom-bad">讀取失敗：${esc(e)}</div>`}
}
async function crDecide(proj,id,action,btn,reason=""){
 if(CRBUSY)return;
 const q=action==="approve"
  ?`核准 ${id}？\n會寫一列 DECISIONS.md、備份 EasyEDA 專案與 drafts，並撤銷起點關卡（它和之後已批准的關卡改回待批准）。`
  :`退回 ${id}？不會撤銷任何關卡。`;
 if(!confirm(q))return;
 CRBUSY=true;btn.disabled=true;crMsg(action==="approve"?"核准中…（含備份，可能要一點時間）":"退回中…");
 try{
  const r=await fetch("/api/change/decide",{method:"POST",headers:{"Content-Type":"application/json"},
   body:JSON.stringify({project:proj,id,action,reason})});
  const j=await r.json();crMsg(j.message||(j.ok?"完成":"失敗"),!!j.ok);
 }catch(e){crMsg("失敗："+e,false)}
 CRBUSY=false;btn.disabled=false;crLoad();
}
async function crInit(){
 try{
  const r=await fetch("/api/bom",{cache:"no-store"});const j=await r.json();
  const s=document.getElementById("crproj");
  s.innerHTML=(j.projects||[]).map(p=>`<option value="${esc(p)}">${esc(p)}</option>`).join("");
  s.addEventListener("change",crLoad);
 }catch(e){crMsg("讀取專案清單失敗："+e,false);return}
 document.querySelector("button[data-cr-reload]").addEventListener("click",crLoad);
 crLoad();
}
// 2026-12-26 (owner): left = functions, top = what is happening now,
// right = one page. Pages are switched by the hash (#/gates ...); the
// sections keep drawing in the background, so a page is never stale.
const PAGES=["todo","progress","gates","changes","bom","queues","pm","agents","host"];
function showPage(name){
 if(!PAGES.includes(name)) name="progress";
 document.querySelectorAll(".page").forEach(p=>p.classList.toggle("active",p.dataset.page===name));
 document.querySelectorAll("#sidenav a[data-nav]").forEach(a=>{
  const on=a.dataset.nav===name;a.classList.toggle("active",on);
  if(on)a.setAttribute("aria-current","page");else a.removeAttribute("aria-current");});
 try{localStorage.setItem("orgarch.page",name)}catch(e){}
}
function pageFromHash(){
 const m=(location.hash||"").match(/^#\/([a-z]+)/);
 let saved=null;try{saved=localStorage.getItem("orgarch.page")}catch(e){}
 showPage(m?m[1]:(saved||"progress"));
}
window.addEventListener("hashchange",pageFromHash);
pageFromHash();
function badge(id,n,text){
 const b=document.getElementById(id);if(!b)return;
 if(n){b.hidden=false;b.textContent=text||String(n)}else{b.hidden=true}
}
// Everything only the owner can do, in one list. Each line links to the
// page where the owner actually does it.
const TODO_KIND={problem:["問題","problem","agents"],pending:["待確認","waiting","gates"],
 waiting:["等你批准","waiting","queues"],answer:["等你回答","answer","todo"],
 owner:["要你處理","owner","gates"],do:["要你做","owner","progress"],
 approval:["等你批准","waiting","queues"],g6:["G6 下單","owner","gates"]};
let TODO_N=0;
let LASTD=null;
// 2026-12-30 (owner): "專案是barcode-csanner-02,不要有barcode-scanner-ms7a37資訊" -
// the list shows the selected project only. Items that belong to no project
// (an agent's own error) are still shown.
function todoMine(project){ return !project || !GATE_SEL || project===GATE_SEL; }
function todoList(d){
 const items=[];
 const qproj=Object.fromEntries((d.queues||[]).map(q=>[q.name,q.project||""]));
 for(const p of (d.progress||[]))
  if(todoMine(p.project))
   for(const x of (p.steps||[]))
    if(x&&typeof x==="object"&&x.kind==="do") items.push({kind:"do",text:`${p.project}：${x.text}`});
 for(const a of (d.attention||[])) if(todoMine(a.project)) items.push(a);
 const appr=APPROVALS.filter(a=>todoMine(a.project||qproj[a.queue]||""));
 if(appr.length) items.push({kind:"approval",text:`${appr.length} 條指令等你批准（在佇列頁按允許或拒絕）`});
 const g6=document.getElementById("g6sec");
 if(g6&&!g6.hidden) items.push({kind:"g6",text:"G6 最終下單等你批准"});
 const ans=document.getElementById("answersec");
 const asking=ans&&!ans.hidden;
 TODO_N=items.length+(asking?1:0);
 badge("nb-todo",TODO_N);
 badge("nb-g6",g6&&!g6.hidden?1:0,"G6");
 const el=document.getElementById("todo");
 if(!items.length){el.innerHTML=`<div class="list"><div class="item small">${asking?"其他沒有了，只剩上面的問題要回答。":"目前沒有要你處理的事。"}</div></div>`;return}
 el.innerHTML=`<div class="list">${items.map(a=>{
  const k=TODO_KIND[a.kind]||["",a.kind||"idle","progress"];
  const go=k[2]==="todo"?"":`<a href="#/${k[2]}">前往</a>`;
  const det=a.detail?`<details><summary class="small">細節</summary><pre class="view">${esc(a.detail)}</pre></details>`:"";
  return `<div class="item"><div class="todo-item"><span class="st st-${esc(k[1])}">${esc(k[0]||a.kind)}</span><span>${esc(a.text)}</span>${go}</div>${det}</div>`;
 }).join("")}</div>`;
}
// The top bar: the current gate, the queue, the agents and the owner's count.
function topInfo(d){
 const parts=[];
 const gs=d.gates||[];
 const g=gs.find(x=>x.project===GATE_SEL)||gs[0];
 if(g){
  // 2026-12-26 (owner): "關卡也放至上方" - G0..G6 as small chips, same
  // colour rule as the gate panel (gateLamp), click -> the gate page.
  const chips=(g.rows||[]).map(r=>`<a class="gchip gchip-${esc(gateLamp(r))}" href="#/gates" title="${esc(r.gate)} ${esc(r.name||"")}：${esc(r.status||"")}">${esc(r.gate)}</a>`).join("");
  parts.push(`<span class="ti">專案 <b>${esc(g.project)}</b></span><span class="ti gchips">${chips}</span>`);
 }
 const qs=(d.queues||[]).filter(q=>todoMine(q.project));
 const run=qs.filter(q=>q.status==="running");
 const bad=qs.filter(q=>["failed","stuck","waiting_owner"].includes(q.status));
 parts.push(`<span class="ti">佇列：${run.length?run.map(q=>`<b>${esc(q.name)}</b> 執行中`).join("、"):"沒有執行中"}${bad.length?`，${bad.length} 個要處理`:""}</span>`);
 badge("nb-queues",bad.length+APPROVALS.filter(a=>todoMine(a.project||projOf(a.queue))).length);
 const ag=d.agents||[];
 const n=s=>ag.filter(a=>a.state===s).length;
 const ap=[`執行中 ${n("running")}`];
 if(n("waiting"))ap.push(`等批准 ${n("waiting")}`);
 if(n("stuck"))ap.push(`卡住 ${n("stuck")}`);
 if(n("offline"))ap.push(`離線 ${n("offline")}`);
 parts.push(`<span class="ti">Agent：${ap.join("、")}</span>`);
 parts.push(TODO_N?`<a class="ti ti-alert" href="#/todo">待你處理 ${TODO_N}</a>`:`<a class="ti ti-ok" href="#/todo">沒有待辦</a>`);
 document.getElementById("topinfo").innerHTML=parts.join("");
}
// 2026-12-28 (owner): delete a project, two stages. The page shows the
// preview, takes the typed name, the one-time code and the ticked EasyEDA
// folders; tools/scripts/project_delete.py does everything else.
let PDEL={project:null,ez:[],busy:false,blocked:true};
function pdelMsg(t,ok){const m=document.getElementById("pdelmsg");m.textContent=t||"";m.style.color=ok===false?"var(--bad)":(ok?"var(--ok)":"")}
async function pdelOpen(project){
 if(!project) return;
 PDEL={project,ez:[],busy:false,blocked:true};
 document.getElementById("pdelsec").hidden=false;
 document.getElementById("pdel-name").value="";
 document.getElementById("pdel-code").value="";
 pdelMsg("");
 await pdelLoad();
 document.getElementById("pdelsec").scrollIntoView({behavior:"smooth",block:"start"});
}
async function pdelLoad(){
 const box=document.getElementById("pdelbox"), ezBox=document.getElementById("pdelez");
 box.innerHTML='<div class="small">讀取中</div>';
 try{
  const qs="project="+encodeURIComponent(PDEL.project)+PDEL.ez.map(e=>"&easyeda="+encodeURIComponent(e)).join("");
  const r=await fetch("/api/project/delete/preview?"+qs,{cache:"no-store"});const j=await r.json();
  if(!j.ok){box.innerHTML=`<div class="item" style="color:var(--bad)">${esc(j.message||"預覽失敗")}</div>`;PDEL.blocked=true;pdelButtons();return}
  const p=j.preview, mb=x=>(x/1e6).toFixed(1)+" MB";
  PDEL.blocked=(p.blockers||[]).length>0;
  box.innerHTML=`<div class="item"><b>${esc(p.project)}</b>：${p.files} 個檔、${mb(p.bytes)}（不備份的編譯產物 ${mb(p.excluded_build_bytes)}：${esc(p.excluded_dirs.join("、"))}）</div>
   <div class="item">備份到 <code>${esc(p.backup_to)}</code>，保留到 ${esc(p.purge_after)}。一起移走的佇列檔：${p.queue_items.length} 個。</div>
   <div class="item small">不會動：${esc(p.kept.join("、"))}</div>
   ${PDEL.blocked?`<div class="item" style="color:var(--bad)"><b>還不能刪：</b>${p.blockers.map(b=>`<div>・${esc(b)}</div>`).join("")}</div>`
     :`<div class="item" style="color:var(--ok)">沒有擋住的原因。</div>`}`;
  ezBox.innerHTML=(p.easyeda_candidates||[]).length?`<div><b>EasyEDA 資料夾</b>（預設不勾；勾了才會一起備份並刪除）</div>`+
   p.easyeda_candidates.map(e=>`<label style="display:block"><input type="checkbox" data-pdel-ez="${esc(e)}"${PDEL.ez.includes(e)?" checked":""}> ${esc(e)}</label>`).join(""):
   '<div class="small">沒有對應的 EasyEDA 資料夾。</div>';
  ezBox.querySelectorAll("[data-pdel-ez]").forEach(c=>c.addEventListener("change",()=>{
   PDEL.ez=[...ezBox.querySelectorAll("[data-pdel-ez]:checked")].map(x=>x.dataset.pdelEz);pdelLoad();}));
 }catch(e){box.innerHTML=`<div class="item" style="color:var(--bad)">預覽失敗：${esc(String(e))}</div>`;PDEL.blocked=true}
 pdelButtons();
}
function pdelButtons(){const b=document.getElementById("pdel-go");b.disabled=PDEL.busy||PDEL.blocked}
async function pdelGo(){
 const name=document.getElementById("pdel-name").value.trim(), code=document.getElementById("pdel-code").value.trim();
 if(name!==PDEL.project){pdelMsg("輸入的專案名稱和要刪的專案不一樣",false);return}
 if(!code){pdelMsg("請輸入一次性確認碼（到「跟 PM 說話」直接說「給我確認碼」，或在 CLI 跟 Kiro 要）",false);return}
 PDEL.busy=true;pdelButtons();pdelMsg("備份、核對、刪除中（大專案要幾分鐘）…");
 try{
  const r=await fetch("/api/project/delete",{method:"POST",headers:{"Content-Type":"application/json"},
   body:JSON.stringify({project:PDEL.project,confirm_name:name,code,easyeda:PDEL.ez})});
  const j=await r.json();pdelMsg(j.message||(j.ok?"完成":"失敗"),!!j.ok);
  if(j.ok){document.getElementById("pdelform").hidden=true;document.getElementById("pdelbox").innerHTML="";GATE_SEL=null;GATESIG=null;load();}
 }catch(e){pdelMsg("失敗："+e,false)}
 PDEL.busy=false;pdelButtons();pdelList();
}
async function pdelList(){
 try{
  const r=await fetch("/api/project/deleted",{cache:"no-store"});const j=await r.json();
  const rows=(j.backups||[]);const sec=document.getElementById("pdeldone");
  sec.hidden=!rows.length;
  document.getElementById("pdellist").innerHTML=rows.length?`<div class="list">${rows.map(b=>`<div class="item">
   <b>${esc(b.project)}</b>　刪除於 ${esc(b.deleted_at||"")}　保留到 ${esc(b.purge_after||"")}　<code>${esc(b.backup)}</code>
   ${b.restorable?`<button class="btn" data-pdel-restore="${esc(b.backup)}">還原</button>`:'<span class="small">（同名專案已存在，不能還原）</span>'}</div>`).join("")}</div>`:"";
  document.querySelectorAll("[data-pdel-restore]").forEach(x=>x.addEventListener("click",()=>pdelRestore(x)));
 }catch(e){}
}
async function pdelRestore(btn){
 if(!confirm("要從這份備份還原專案嗎？（不會覆蓋任何現有檔案）")) return;
 btn.disabled=true;btn.textContent="還原中…";
 try{
  const r=await fetch("/api/project/restore",{method:"POST",headers:{"Content-Type":"application/json"},
   body:JSON.stringify({backup:btn.dataset.pdelRestore})});
  const j=await r.json();
  document.getElementById("pdelsec").hidden=false;document.getElementById("pdelform").hidden=true;
  document.getElementById("pdelbox").innerHTML="";pdelMsg(j.message||(j.ok?"已還原":"失敗"),!!j.ok);
  if(j.ok){GATESIG=null;load();}
 }catch(e){pdelMsg("失敗："+e,false)}
 pdelList();
}
document.getElementById("pdel-go").addEventListener("click",pdelGo);
document.getElementById("pdel-cancel").addEventListener("click",()=>{document.getElementById("pdelsec").hidden=true});
pdelList();
// 2026-12-30 (owner): the pre-decision checklist. Answers are typed (or
// picked from the suggestions) and saved together; an empty box keeps
// the item as it was. Loaded when the selected project changes, never
// redrawn by the 10 s refresh.
let PDEC={project:null};
function pdecMsg(t,ok){const m=document.getElementById("pdecmsg");m.textContent=t||"";m.style.color=ok===false?"var(--bad)":(ok?"var(--ok)":"")}
async function pdecLoad(){
 const p=GATE_SEL;if(!p) return;
 const head=document.getElementById("pdechead"),box=document.getElementById("pdecbox");
 if(PDEC.project!==p){box.innerHTML="";pdecMsg("")}
 PDEC.project=p;
 try{
  const r=await fetch("/api/predecisions?project="+encodeURIComponent(p),{cache:"no-store"});const j=await r.json();
  if(!j.ok){head.textContent=j.message||"讀取失敗";head.style.color="var(--bad)";return}
  head.style.color="";
  // 2026-12-29 (owner, a): a project whose G1 is already approved and that
  // never used the checklist decided these things in DECISIONS.md - no form.
  const unused=j.g1_approved&&j.missing===j.total;
  document.getElementById("pdecsaverow").hidden=unused;
  if(unused){box.innerHTML="";pdecMsg("");
   head.innerHTML=`<b>${esc(p)}</b>：本專案 G1 已批准，後段決策在 DECISIONS.md。`;return}
  head.innerHTML=`<b>${esc(p)}</b>：已答 ${j.total-j.missing}／${j.total} 題。`+
   ((j.missing_g0&&!j.g0_approved)?`<span style="color:var(--bad)">啟動 G0 前要先答完「產品需求」${j.missing_g0}／${j.total_g0} 題</span>（用途、功能、CPU…；PM 不會再從專案名稱去猜）。其餘題目 G1 批准前答完即可。`:"")+
   (j.g1_approved?"G1 已批准；答案會帶進之後每一關的派工，改了也會。":
    (j.missing?`<span style="color:var(--bad)">G1 批准前要全部答完</span>（不確定可選「${esc(j.delegate)}」）。答完後 G2–G4 會自己跑完，不用再按「繼續」。`:"已全部答完。"));
  const groups={};j.items.forEach(it=>{(groups[it.group]=groups[it.group]||[]).push(it)});
  box.innerHTML=Object.keys(groups).map(g=>`<div class="item"><b>${esc(j.groups[g]||g)}</b>`+groups[g].map(it=>{
   const dl="pdl-"+it.id.replace(/[^A-Za-z0-9_-]/g,"_");
   return `<div style="margin-top:6px"><div>${it.answer?"✅":"⬜"} ${esc(it.text)} <span class="small">[${esc(it.id)}]　用在 ${esc(it.gates.join("、"))}</span></div>
    ${it.help?`<div class="small">${esc(it.help)}</div>`:""}
    <input class="inp" style="width:100%" data-pdec="${esc(it.id)}" list="${dl}" value="${esc(it.answer||"")}" placeholder="選一個建議或自己寫" autocomplete="off">
    <datalist id="${dl}">${it.options.concat([j.delegate]).map(o=>`<option value="${esc(o)}">`).join("")}</datalist>
    ${it.answered_at?`<div class="small">已答（${esc(it.answered_at)}）</div>`:""}</div>`}).join("")+`</div>`).join("");
 }catch(e){head.textContent="讀取失敗："+e;head.style.color="var(--bad)"}
}
async function pdecSave(){
 const answers={};
 document.querySelectorAll("[data-pdec]").forEach(i=>{const v=i.value.trim();if(v&&v!==i.defaultValue.trim())answers[i.dataset.pdec]=v});
 if(!Object.keys(answers).length){pdecMsg("沒有新的答案");return}
 const b=document.getElementById("pdec-save");b.disabled=true;pdecMsg("儲存中…");
 try{
  const r=await fetch("/api/predecisions",{method:"POST",headers:{"Content-Type":"application/json"},
   body:JSON.stringify({project:PDEC.project,answers})});
  const j=await r.json();pdecMsg(j.message||(j.ok?"已儲存":"失敗"),!!j.ok);
  if(j.ok){document.getElementById("pdecbox").innerHTML="";await pdecLoad();}
 }catch(e){pdecMsg("失敗："+e,false)}
 b.disabled=false;
}
document.getElementById("pdec-save").addEventListener("click",pdecSave);
crInit();
bomInit();
load();loadRequests();setInterval(load,10000);setInterval(loadRequests,30000);
"""


AUTH_FILE = Path.home() / ".config" / "orgarch-status" / "auth.json"  # hardcode-ok: host service name
# The shared secret between this service and gate_approve.py's web
# channel. It proves that a "web-approve" request really came from this
# service and not from somebody who found the script. It lives next to
# the login file: outside the repo, mode 0600.
WEB_SECRET_FILE = Path.home() / ".config" / "orgarch-status" / "web_gate_secret"  # hardcode-ok: host service name


def load_web_secret() -> str:
    """The shared secret, from the file first and the environment second.

    The file is what survives a restart: the watchdog starts this
    service from a crontab, which carries no environment of its own.
    """
    val = (os.environ.get("ORGARCH_WEB_GATE_SECRET") or "").strip()
    if val:
        return val
    try:
        return WEB_SECRET_FILE.read_text(encoding="utf-8").strip()
    except Exception:
        return ""


def ensure_web_secret() -> str:
    """Read the secret, or make one if there is none yet."""
    val = load_web_secret()
    if val:
        return val
    val = secrets.token_hex(24)
    try:
        WEB_SECRET_FILE.parent.mkdir(parents=True, exist_ok=True)
        os.chmod(WEB_SECRET_FILE.parent, 0o700)
        tmp = WEB_SECRET_FILE.with_suffix(".tmp")
        tmp.write_text(val, encoding="utf-8")
        os.chmod(tmp, 0o600)
        tmp.replace(WEB_SECRET_FILE)
    except Exception:
        pass
    return val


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
        if u.path == "/api/changes":
            q = urllib.parse.parse_qs(u.query)
            code, body = qc.change_list((q.get("project", [""])[0] or "").strip())
            return self._send(code, json.dumps(body, ensure_ascii=False).encode(),
                              "application/json; charset=utf-8")
        if u.path == "/api/bom/download":
            # 2026-12-26 (owner): "BOM 編輯:沒有導出". Same path rule as the
            # editor: only the newest bom_g<N> of G1..G4 in its gate folder.
            q = urllib.parse.parse_qs(u.query)
            project = (q.get("project", [""])[0] or "").strip()
            gate = (q.get("gate", [""])[0] or "").strip().upper()
            code, body = qc.bom_download(project, gate)
            if code != 200:
                return self._send(code, json.dumps(body, ensure_ascii=False).encode(),
                                  "application/json; charset=utf-8")
            data, name = body
            self.send_response(200)
            self.send_header("Content-Type", "text/csv; charset=utf-8")
            self.send_header("Content-Disposition",
                             f"attachment; filename=\"{name}\"; filename*=UTF-8''{urllib.parse.quote(name)}")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(data)
            return
        if u.path == "/api/bom":
            # 2026-12-26 (owner): "web 也要可編輯 BOM csv". Read side.
            q = urllib.parse.parse_qs(u.query)
            project = (q.get("project", [""])[0] or "").strip()
            gate = (q.get("gate", [""])[0] or "").strip().upper()
            if not project:
                return self._send(200, json.dumps({"ok": True, "projects": qc.bom_projects(),
                                                   "gates": list(qc.GATE_BOM)}, ensure_ascii=False).encode(),
                                  "application/json; charset=utf-8")
            code, body = qc.bom_read(project, gate)
            return self._send(code, json.dumps(body, ensure_ascii=False).encode(),
                              "application/json; charset=utf-8")
        if u.path == "/api/g6/status":
            # 2026-12-21 (owner): G6 has to be doable from the web too.
            # The page needs the review pack, whether a one-time code is
            # waiting, and whether the gate is already approved - so it
            # never shows a button that cannot work. This one only reads.
            q = urllib.parse.parse_qs(u.query)
            project = (q.get("project", [""])[0] or "").strip()
            if not project or not qc.QUEUE_RE.match(project):
                return self._send(400, json.dumps({"ok": False, "message": "專案名不合法"},
                                                 ensure_ascii=False).encode(),
                                  "application/json; charset=utf-8")
            try:
                st = qc.g6_web_status(project)
            except Exception as e:
                return self._send(500, json.dumps({"ok": False, "message": f"讀取 G6 狀態失敗：{redact(str(e))}"},
                                                 ensure_ascii=False).encode(),
                                  "application/json; charset=utf-8")
            return self._send(200, json.dumps({"ok": True, "g6": st},
                                              ensure_ascii=False).encode(),
                              "application/json; charset=utf-8")
        if u.path == "/api/project/delete/preview":
            # read only: what a deletion would do and what blocks it
            q = urllib.parse.parse_qs(u.query)
            code, body = qc.project_delete_preview((q.get("project", [""])[0] or "").strip(),
                                                   [x.strip() for x in q.get("easyeda", [])][:20])
            return self._send(code, json.dumps(body, ensure_ascii=False).encode(),
                              "application/json; charset=utf-8")
        if u.path == "/api/project/deleted":
            return self._send(200, json.dumps({"ok": True, "backups": qc.project_deleted_list()},
                                              ensure_ascii=False).encode(), "application/json; charset=utf-8")
        if u.path == "/api/pm/mode":
            # 2026-12-29 (owner): plan mode / 交辦模式 of one project (read only)
            q = urllib.parse.parse_qs(u.query)
            project = (q.get("project", [""])[0] or "").strip()
            if not qc.QUEUE_RE.match(project):
                return self._send(400, json.dumps({"ok": False, "message": "專案名不合法"},
                                                  ensure_ascii=False).encode(), "application/json; charset=utf-8")
            return self._send(200, json.dumps(qc.pm_mode_view(project), ensure_ascii=False).encode(),
                              "application/json; charset=utf-8")
        if u.path == "/api/predecisions":
            # 2026-12-30 (owner): the pre-decision checklist of one project (read only)
            q = urllib.parse.parse_qs(u.query)
            project = (q.get("project", [""])[0] or "").strip()
            if not qc.QUEUE_RE.match(project) or not (qc.ROOT / "projects" / project / "GATES.md").is_file():
                return self._send(404, json.dumps({"ok": False, "message": "找不到這個專案"},
                                                  ensure_ascii=False).encode(), "application/json; charset=utf-8")
            body = qc.pdec.view(qc.ROOT, project)
            g1 = (qc.read_gate_rows(project).get("G1") or {}).get("status", "").strip()
            body["g1_approved"] = g1 == "已批准"
            body["g0_approved"] = (qc.read_gate_rows(project).get("G0") or {}).get("status", "").strip() == "已批准"
            return self._send(200 if body.get("ok") else 500, json.dumps(body, ensure_ascii=False).encode(),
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
        if u.path == "/api/gate/redo":
            # 2026-12-21 (owner): "為什麼 PM 不會自動派工?" - the PM
            # prepares the re-do request, the owner starts it.
            try:
                n = int(self.headers.get("Content-Length") or 0)
                body = json.loads(self.rfile.read(n).decode("utf-8")) if n else {}
            except Exception as e:
                return self._send(400, json.dumps({"ok": False, "message": f"內容格式錯誤：{redact(str(e))}"},
                                                 ensure_ascii=False).encode(), "application/json; charset=utf-8")
            code, msg = qc.propose_redo_dispatch(str(body.get("project", "")),
                                                  str(body.get("gate", "")))
            return self._send(code, json.dumps({"ok": code == 200, "message": msg},
                                              ensure_ascii=False).encode(),
                              "application/json; charset=utf-8")
        if u.path == "/api/answers":
            # 2026-12-21: the owner asked "web 要填在那？" - the answer
            # form on the page posts here. The answers are saved in the
            # format relay_queue.py expects and the queue is resumed.
            try:
                n = int(self.headers.get("Content-Length") or 0)
                body = json.loads(self.rfile.read(n).decode("utf-8")) if n else {}
            except Exception as e:
                return self._send(400, json.dumps({"ok": False, "message": f"內容格式錯誤：{redact(str(e))}"},
                                                 ensure_ascii=False).encode(), "application/json; charset=utf-8")
            queue = str(body.get("queue", ""))
            gate = str(body.get("gate", ""))
            answers = body.get("answers")
            if not isinstance(answers, dict):
                answers = {}
            code, msg = qc.answer_questions(queue, gate, answers)
            if code == 200 and body.get("resume", True):
                rcode, rmsg = qc.resume_after_answers(queue)
                if rcode != 200:
                    msg = f"{msg}（但佇列沒有重新啟動：{rmsg}）"
                else:
                    msg = f"{msg}；{rmsg}"
            return self._send(code, json.dumps({"ok": code == 200, "message": msg},
                                              ensure_ascii=False).encode(),
                              "application/json; charset=utf-8")
        if u.path == "/api/pm/message":
            # 2026-12-21 (owner): "為何不跟你一樣有一輸入窗？" - the page
            # had no way to talk to the PM. The PM gateway's api_server
            # answers right now, so the reply comes back in this response.
            # If the api_server is down the message falls back to the
            # queue and the page says so.
            # 2026-12-29: same cross-site guard as the project delete - this
            # message can make the PM do real work.
            ctype = (self.headers.get("Content-Type") or "").split(";")[0].strip().lower()
            origin = self.headers.get("Origin") or ""
            if ctype != "application/json" or (origin and urllib.parse.urlsplit(origin).netloc != (self.headers.get("Host") or "")):
                return self._send(403, json.dumps({"ok": False, "message": "拒絕：只接受本頁送出的 JSON"},
                                                  ensure_ascii=False).encode(), "application/json; charset=utf-8")
            try:
                n = int(self.headers.get("Content-Length") or 0)
                body = json.loads(self.rfile.read(n).decode("utf-8")) if n else {}
            except Exception as e:
                return self._send(400, json.dumps({"ok": False, "message": f"內容格式錯誤：{redact(str(e))}"},
                                                 ensure_ascii=False).encode(), "application/json; charset=utf-8")
            # 2026-12-29 (owner): the mode is the server's (/plan /go /cancel), not the page's
            code, msg, kind, info = qc.pm_message(str(body.get("project", "")),
                                                  str(body.get("text", "")))
            return self._send(code, json.dumps({"ok": code == 200, "message": msg, "kind": kind, "info": info},
                                              ensure_ascii=False).encode(),
                              "application/json; charset=utf-8")
        if u.path == "/api/pm/clear":
            # 2026-12-21 (owner): "跟 PM 說話:有清除機制嗎不然會很長喔"
            # Clears the page log AND the PM's own session, which had
            # grown to 58 messages and 33 tool calls.
            try:
                n = int(self.headers.get("Content-Length") or 0)
                body = json.loads(self.rfile.read(n).decode("utf-8")) if n else {}
            except Exception as e:
                return self._send(400, json.dumps({"ok": False, "message": f"內容格式錯誤：{redact(str(e))}"},
                                                 ensure_ascii=False).encode(), "application/json; charset=utf-8")
            code, msg = qc.pm_clear_chat(str(body.get("project", "")))
            return self._send(code, json.dumps({"ok": code == 200, "message": msg},
                                              ensure_ascii=False).encode(),
                              "application/json; charset=utf-8")
        if u.path == "/api/channels/check":
            # 2026-12-22 (owner): "先完成" - the rd gateway had a failed
            # restart and nobody had checked whether the agents can still
            # take work. Each profile gets one short message and the
            # answer is thrown away; nothing is written into the project.
            try:
                chans = qc.check_all_channels()
            except Exception as e:
                return self._send(500, json.dumps({"ok": False, "message": redact(str(e))},
                                                 ensure_ascii=False).encode(),
                                  "application/json; charset=utf-8")
            return self._send(200, json.dumps(
                {"ok": True, "channels": chans,
                 "alive": sum(1 for c in chans if c.get("ok")),
                 "total": len(chans)}, ensure_ascii=False).encode(),
                "application/json; charset=utf-8")
        if u.path == "/api/g6/approve":
            # Owner side: approve G6 with the one-time confirmation code.
            try:
                n = int(self.headers.get("Content-Length") or 0)
                body = json.loads(self.rfile.read(n).decode("utf-8")) if n else {}
            except Exception as e:
                return self._send(400, json.dumps({"ok": False, "message": f"內容格式錯誤：{redact(str(e))}"},
                                                 ensure_ascii=False).encode(), "application/json; charset=utf-8")
            code, msg = qc.g6_web_approve(str(body.get("project", "")),
                                          str(body.get("code", "")))
            return self._send(code, json.dumps({"ok": code == 200, "message": msg},
                                              ensure_ascii=False).encode(),
                              "application/json; charset=utf-8")
        if u.path == "/api/g6/revoke":
            # Owner side: take the G6 approval back.
            try:
                n = int(self.headers.get("Content-Length") or 0)
                body = json.loads(self.rfile.read(n).decode("utf-8")) if n else {}
            except Exception as e:
                return self._send(400, json.dumps({"ok": False, "message": f"內容格式錯誤：{redact(str(e))}"},
                                                 ensure_ascii=False).encode(), "application/json; charset=utf-8")
            code, msg = qc.g6_web_revoke(str(body.get("project", "")))
            return self._send(code, json.dumps({"ok": code == 200, "message": msg},
                                              ensure_ascii=False).encode(),
                              "application/json; charset=utf-8")
        if u.path in ("/api/project/delete", "/api/project/restore", "/api/predecisions"):
            # 2026-12-28 (owner): delete / restore a project. Same cross-site guard as
            # the change decision: JSON body only, Origin (when sent) must be this page.
            ctype = (self.headers.get("Content-Type") or "").split(";")[0].strip().lower()
            origin = self.headers.get("Origin") or ""
            host = self.headers.get("Host") or ""
            if ctype != "application/json" or (origin and urllib.parse.urlsplit(origin).netloc != host):
                return self._send(403, json.dumps({"ok": False, "message": "拒絕：只接受本頁送出的 JSON"},
                                                  ensure_ascii=False).encode(), "application/json; charset=utf-8")
            try:
                n = int(self.headers.get("Content-Length") or 0)
                body = json.loads(self.rfile.read(n).decode("utf-8")) if 0 < n < 100_000 else {}
            except Exception as e:
                return self._send(400, json.dumps({"ok": False, "message": f"內容格式錯誤：{redact(str(e))}"},
                                                  ensure_ascii=False).encode(), "application/json; charset=utf-8")
            if u.path == "/api/predecisions":
                # 2026-12-30 (owner): the owner's answers to the pre-decision checklist
                code, msg = gate_auto.save_answers_web(str(body.get("project", "")), body.get("answers"))
            elif u.path == "/api/project/delete":
                ez = body.get("easyeda") or []
                code, msg = qc.project_delete_web(str(body.get("project", "")), str(body.get("confirm_name", "")),
                                                  str(body.get("code", "")),
                                                  [str(x) for x in ez][:20] if isinstance(ez, list) else [])
            else:
                code, msg = qc.project_restore_web(str(body.get("backup", "")))
            return self._send(code, json.dumps({"ok": code == 200, "message": msg}, ensure_ascii=False).encode(),
                              "application/json; charset=utf-8")
        if u.path == "/api/change/decide":
            # 2026-12-26 (owner): approve / reject a change request. Same cross-site guard
            # as the BOM save: JSON body only, Origin (when sent) must be this page.
            ctype = (self.headers.get("Content-Type") or "").split(";")[0].strip().lower()
            origin = self.headers.get("Origin") or ""
            host = self.headers.get("Host") or ""
            if ctype != "application/json" or (origin and urllib.parse.urlsplit(origin).netloc != host):
                return self._send(403, json.dumps({"ok": False, "message": "拒絕：只接受本頁送出的 JSON"},
                                                  ensure_ascii=False).encode(), "application/json; charset=utf-8")
            try:
                n = int(self.headers.get("Content-Length") or 0)
                body = json.loads(self.rfile.read(n).decode("utf-8")) if 0 < n < 100_000 else {}
            except Exception as e:
                return self._send(400, json.dumps({"ok": False, "message": f"內容格式錯誤：{redact(str(e))}"},
                                                  ensure_ascii=False).encode(), "application/json; charset=utf-8")
            code, msg = qc.change_web_decide(str(body.get("project", "")), str(body.get("id", "")),
                                             str(body.get("action", "")), str(body.get("reason", "")))
            return self._send(code, json.dumps({"ok": code == 200, "message": msg}, ensure_ascii=False).encode(),
                              "application/json; charset=utf-8")
        if u.path == "/api/bom/save":
            # 2026-12-26 (owner): BOM edit. This endpoint writes a project
            # file, so it refuses anything a cross-site page could send on
            # its own: the body must be JSON (forces a CORS preflight) and
            # an Origin, when sent, must be this page.
            ctype = (self.headers.get("Content-Type") or "").split(";")[0].strip().lower()
            origin = self.headers.get("Origin") or ""
            host = self.headers.get("Host") or ""
            if ctype != "application/json" or (origin and urllib.parse.urlsplit(origin).netloc != host):
                return self._send(403, json.dumps({"ok": False, "message": "拒絕：只接受本頁送出的 JSON"},
                                                  ensure_ascii=False).encode(), "application/json; charset=utf-8")
            try:
                n = int(self.headers.get("Content-Length") or 0)
                if n > 4_000_000:
                    raise ValueError("內容太大")
                body = json.loads(self.rfile.read(n).decode("utf-8")) if n else {}
            except Exception as e:
                return self._send(400, json.dumps({"ok": False, "message": f"內容格式錯誤：{redact(str(e))}"},
                                                  ensure_ascii=False).encode(), "application/json; charset=utf-8")
            code, res = qc.bom_save(str(body.get("project", "")), str(body.get("gate", "")).upper(),
                                    str(body.get("file", "")), str(body.get("base_sha256", "")),
                                    body.get("rows"), src=self.client_address[0] if self.client_address else "")
            return self._send(code, json.dumps(res, ensure_ascii=False).encode(),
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
        if u.path == "/api/chain":
            # Owner side: see where an authorised chain stands.
            try:
                n = int(self.headers.get("Content-Length") or 0)
                body = json.loads(self.rfile.read(n).decode("utf-8")) if n else {}
            except Exception as e:
                return self._send(400, json.dumps({"ok": False, "message": f"內容格式錯誤：{redact(str(e))}"},
                                                  ensure_ascii=False).encode(), "application/json; charset=utf-8")
            cid = str(body.get("chain", ""))
            if not cid:
                return self._send(200, json.dumps({"ok": True, "chains": qc.list_chains()},
                                                  ensure_ascii=False).encode(),
                                  "application/json; charset=utf-8")
            prog = qc.chain_progress(cid)
            return self._send(200, json.dumps(prog, ensure_ascii=False).encode(),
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
    # The G6 approval channel needs the shared secret. Making it here
    # means a fresh install works without anyone setting it by hand, and
    # a restart keeps the same value.
    ensure_web_secret()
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
