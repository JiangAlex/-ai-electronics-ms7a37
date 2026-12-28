#!/usr/bin/env python3
"""relay_queue: run orgarch agents one baton after another without Telegram.

Kiro 2026-12-13, Redmine #156. A queue file lists batons (one agent task each). The
script runs them in order with `hermes --profile <p> chat -Q -q <prompt>`, hands the
previous baton's output files to the next one, and records state for the Web GUI.

Rules built in (Redmine #156 journal #877):
  * before a baton: every `needs` file must exist, otherwise the queue stops;
  * a baton with "easyeda": true takes a machine-wide EasyEDA lock (one user at a time);
  * at most ORGARCH_QUEUE_SLOTS (default 2) batons run at once across all queues;
  * states: queued / waiting / running / waiting_approval / stuck / done / failed;
  * stuck = no new output and no Hermes activity for ORGARCH_QUEUE_STUCK_SEC (default 300);
  * sub-agents (2026-12-17, Redmine #158): Hermes always runs a top-level delegate_task in the
    background, so the lead's /v1/runs run can end before its sub-agent finishes; the result comes
    back in a later "wake" turn of the same session. After the run ends the queue keeps the baton
    (and its locks) open while any child session (state.db parent_session_id = run_id) is still
    open, then waits up to ORGARCH_QUEUE_WAKE_SEC (default 300) of no progress for the `produces`
    files. Approvals asked during that wait are not relayed (no /v1/runs stream) and time out;
  * done only if the process exits 0 AND every `produces` file exists and is newer than
    the baton's start; otherwise failed and the queue stops;
  * QA check (2026-12-17, MS-7A37 only: host_overrides.json "qa_check": true): every baton and
    every stage's work is checked by the QA profile (orgarch-qa) before it counts as done / goes to
    the PM review. QA writes a JSON report (pass / fail) to logs/queue/qa/; fail sends the task back
    to its owner with the QA reasons (stages: shares the ORGARCH_QUEUE_MAX_RETURNS budget with the
    PM review; batons: at most ORGARCH_QUEUE_MAX_RETURNS re-runs, then the queue stops). QA's own
    batons are not checked again;
  * stop instead of auto-deny (2026-12-17, owner): (A) a command approval nobody answers within
    ORGARCH_QUEUE_APPROVAL_STOP_SEC (default 270, before Hermes' 300 s auto-deny) stops the baton;
    (B) while waiting for background sub-agents, a child (or the lead's wake turn) that hits a
    command needing approval (Hermes answers "approval_required", nobody can approve it then) stops
    the baton once the children are done. Both mark the baton and the queue "waiting_owner" and
    notify the owner with the command; after dealing with it the owner re-runs the queue;
  * events (start / done / failed / stuck / queue finished) are pushed with
    `hermes --profile orgarch send` when the queue sets "notify" (Redmine #156 Q5).

Command approvals: in -Q mode nobody can press "allow", so a flagged command waits
approvals.timeout and is then denied. The baton is marked with that note.

Queue file (paths relative to ~/ai-electronics unless absolute):
{
  "name": "ws-practice-e5",
  "notify": "telegram:-1004313899844",          # optional; omit or "none" for no push
  "batons": [
    {"id": "rd-draw", "profile": "orgarch-rd", "prompt_file": "logs/queue/e5_rd.txt",
     "needs": ["projects/.../design_netlist_v0.1_20261212.json"],
     "produces": ["projects/.../e5_layout_v0.1_20261213.result.json"],
     "easyeda": true, "timeout": 1800, "max_turns": 60},
    {"id": "pm-check", "profile": "orgarch", "prompt": "...", "produces": ["..."]}
  ]
}

Backends: if ~/.config/ms7a37-queue/api.json has the profile, the baton runs through
the Hermes API server (/v1/runs, loopback): live events, and command approvals can be
answered with `relay_queue.py approve` (arrow-key menu like the Hermes CLI: once /
session / always / deny). Otherwise it falls back to `hermes chat -Q -q`.

Stages mode (2026-12-14, Redmine #156): {"name", "project", "notify", "stages": [{"gate": "G2",
"owner_profile": "orgarch-rd", "produces": [...], "assign_prompt": ..., "work_prompt": ...,
"easyeda": true}, ..., {"gate": "G6"}]}. Per gate: PM assign -> owner work -> PM review (JSON:
pass / fail / ask) -> fail returns to the owner (max ORGARCH_QUEUE_MAX_RETURNS=2, then stop) /
ask stops for `answer` / pass -> PM runs gate_approve.py pm-approve -> the queue checks GATES.md
says 已批准 -> next gate. G6 stops for the owner.

Usage:
  relay_queue.py run <queue.json> [--restart] [--dry-run]
  relay_queue.py status
  relay_queue.py approve [--choice once|session|always|deny] [--all]
  relay_queue.py answer [--no-resume]      # PM questions: menu for choices, typing for text
  relay_queue.py gate [--project P --gate Gx --action approve|force|revoke]   # owner only, terminal
"""
from __future__ import annotations

import argparse
import fcntl
import importlib.util
import json
import os
import re
import signal
import sqlite3
import subprocess
import sys
import time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import profile_names as pn  # noqa: E402  per-host profile names (host_overrides.json)
import eda_awake  # noqa: E402  2026-12-24: keep the screen unlocked for the whole EasyEDA baton

ROOT = Path(__file__).resolve().parents[2]   # tools/scripts/ -> workstation root
STATE_DIR = ROOT / "logs" / "queue"
try:
    HOST = json.loads((ROOT / "host_overrides.json").read_text(encoding="utf-8"))
except Exception:
    HOST = {}
QA_ON = bool(HOST.get("qa_check"))
QA_DIR = STATE_DIR / "qa"
LOCK_DIR = Path.home() / ".cache" / "ms7a37-queue"  # hardcode-ok: host service name
PROFILES_DIR = Path.home() / ".hermes" / "profiles"
def _find_hermes() -> str:
    """ssh / systemd shells often lack ~/.local/bin in PATH."""
    import shutil
    for c in (os.environ.get("ORGARCH_HERMES"), shutil.which("hermes"),
              str(Path.home() / ".local" / "bin" / "hermes"),
              str(Path.home() / ".hermes" / "hermes-agent" / "venv" / "bin" / "hermes")):
        if c and os.access(c, os.X_OK):
            return c
    return "hermes"


HERMES = _find_hermes()
SLOTS = int(os.environ.get("ORGARCH_QUEUE_SLOTS", "2"))
STUCK_SEC = int(os.environ.get("ORGARCH_QUEUE_STUCK_SEC", "300"))
POLL = float(os.environ.get("ORGARCH_QUEUE_POLL", "5"))
WAKE_SEC = int(os.environ.get("ORGARCH_QUEUE_WAKE_SEC", "300"))
APPROVAL_STOP_SEC = int(os.environ.get("ORGARCH_QUEUE_APPROVAL_STOP_SEC", "270"))


PLACEHOLDER_BODIES = (
    "fake output",
    "FAKE_QA_PASS",
)

# filler that carries no work: a couple of words and nothing else
TRIVIAL_BODIES = {
    "ok", "okay", "done", "pass", "passed", "ok.", "done.", "pass.",
    "test", "hello", "n/a", "na", "none", "tbd", "todo", "x", "-",
}

MIN_REAL_BYTES = 16


def _looks_like_fake_qa_json(body: str) -> bool:
    """True for the FAKE_QA_PASS structure written as JSON."""
    try:
        rv = json.loads(body)
    except Exception:
        return False
    if not isinstance(rv, dict):
        return False
    checks = rv.get("checks")
    if not isinstance(checks, list) or not checks:
        return False
    items = [str(c.get("item", "")).strip().lower() for c in checks if isinstance(c, dict)]
    return bool(items) and all(i == "fake" for i in items)


def output_is_real(path):
    """True when the file exists and carries real content.

    The fake agent wrote the literal text "fake output" into every file it
    touched, and the fake QA wrote "FAKE_QA_PASS" into its review file.
    Existence alone was not enough to call a baton finished.

    Returns (ok, reason). ok is False for: unreadable, empty, a known
    placeholder, the FAKE_QA_PASS structure in JSON form, and a body that is
    only a trivial filler word.
    """
    try:
        raw = Path(path).read_text(encoding="utf-8", errors="replace")
    except Exception:
        return False, "讀不到"
    body = raw.strip()
    if not body:
        return False, "內容是空的"
    if body in PLACEHOLDER_BODIES or body.lower() in ("fake output", "fake_qa_pass"):
        return False, f"只有佔位文字（{body[:40]}）"
    if _looks_like_fake_qa_json(body):
        return False, "內容是假 QA 報告的結構（checks 全是 fake）"
    if body.lower() in TRIVIAL_BODIES:
        return False, f"只有無實質內容的佔位字（{body[:40]}）"
    if len(body) < MIN_REAL_BYTES:
        return False, f"內容太短（{len(body)} 字元），不像是真的產出"
    return True, ""




def qa_report_is_fake(report_path, report_body=None):
    """True when the QA review came from the fake agent.

    The fake agent's review file is the constant FAKE_QA_PASS, whose checks
    all carry the item name "fake". A genuine QA review names the real
    checks it ran.
    """
    body = report_body
    if body is None:
        try:
            body = Path(report_path).read_text(encoding="utf-8", errors="replace")
        except Exception:
            return False
    body = body.strip()
    if not body:
        return False
    if body in ("FAKE_QA_PASS",):
        return True
    try:
        rv = json.loads(body)
    except Exception:
        return False
    if not isinstance(rv, dict):
        return False
    checks = rv.get("checks") or []
    if not checks:
        return False
    items = [str(c.get("item", "")).strip().lower() for c in checks if isinstance(c, dict)]
    return bool(items) and all(i == "fake" for i in items)



class OwnerNeeded(Exception):
    """A baton stopped and waits for the owner (unanswerable / unanswered command approval)."""
PROFILES = set(pn.NAMES.values())  # actual names on this host; queue files may also use the original ids
PM = pn.name("orgarch")
QA = pn.name("orgarch-qa")
NAME_RX = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$")


# ---------------------------------------------------------------- helpers
def p_abs(p: str) -> Path:
    q = Path(p)
    return q if q.is_absolute() else ROOT / q


def now() -> float:
    return time.time()


def dur(sec: float) -> str:
    sec = int(max(0, sec))
    return f"{sec // 60} 分 {sec % 60} 秒" if sec >= 60 else f"{sec} 秒"


class State:
    def __init__(self, path: Path, data: dict):
        self.path, self.data = path, data

    def save(self):
        self.data["updated"] = now()
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.data, ensure_ascii=False, indent=1), encoding="utf-8")
        tmp.replace(self.path)

    def baton(self, bid: str) -> dict:
        return next(b for b in self.data["batons"] if b["id"] == bid)


def notify(target: str | None, msg: str, dry: bool) -> None:
    print("通知：" + msg, flush=True)
    if not target or target == "none" or dry:
        return
    try:
        subprocess.run([HERMES, "--profile", PM, "send", "-q", "-t", target, msg],
                       capture_output=True, text=True, timeout=60)
    except Exception as e:  # never stop the queue because of a notification
        print(f"通知失敗：{type(e).__name__}", flush=True)


def hermes_activity(profile: str) -> float | None:
    """Last activity time of the newest session of the profile (read-only)."""
    db = PROFILES_DIR / profile / "state.db"
    if not db.exists():
        return None
    try:
        c = sqlite3.connect(f"file:{db}?mode=ro", uri=True, timeout=2)
        row = c.execute("select max(coalesce(last_activity_at, started_at)) from sessions").fetchone()
        c.close()
        return row[0] if row else None
    except Exception:
        return None



def delegation_children(profile: str, parent_id: str) -> list[tuple[str, float | None]]:
    """Sub-agent sessions spawned by one run: [(session id, ended_at or None)] (read-only)."""
    db = PROFILES_DIR / profile / "state.db"
    if not parent_id or not db.exists():
        return []
    try:
        c = sqlite3.connect(f"file:{db}?mode=ro", uri=True, timeout=2)
        rows = c.execute("select id, ended_at from sessions where parent_session_id = ?", (parent_id,)).fetchall()
        c.close()
        return [(r[0], r[1]) for r in rows]
    except Exception:
        return []


def _max_message_id(profile: str) -> int:
    db = PROFILES_DIR / profile / "state.db"
    try:
        c = sqlite3.connect(f"file:{db}?mode=ro", uri=True, timeout=2)
        r = c.execute("select coalesce(max(id), 0) from messages").fetchone()[0]
        c.close()
        return int(r or 0)
    except Exception:
        return 0


def approval_required_since(profile: str, parent_id: str, after_id: int) -> list[str]:
    """Tool results after message id `after_id` in the run's session or its sub-agent sessions where
    Hermes answered that the command waits for an approval nobody can give any more. Seen in practice
    (2026-12-17, stop-test-b): {"status": "pending_approval", "approval_pending": true, "command": ...};
    the Hermes source also has "approval_required". Returns short snippets."""
    db = PROFILES_DIR / profile / "state.db"
    if not parent_id or not db.exists():
        return []
    try:
        c = sqlite3.connect(f"file:{db}?mode=ro", uri=True, timeout=2)
        rows = c.execute(
            "select m.content from messages m where m.id > ? and m.role = 'tool' "
            "and (m.session_id = ? or m.session_id in (select id from sessions where parent_session_id = ?)) "
            "and (m.content like '%approval_required%' or m.content like '%pending_approval%' "
            "or m.content like '%\"approval_pending\": true%')", (after_id, parent_id, parent_id)).fetchall()
        c.close()
    except Exception:
        return []
    out = []
    for (content,) in rows:
        cmd = ""
        try:
            cmd = json.loads(content).get("command") or ""
        except Exception:
            m = re.search(r'"command"\s*:\s*"([^"]{1,300})', content or "")
            cmd = m.group(1) if m else ""
        out.append((cmd or (content or "")[:200]).strip())
    return out


def _produce_state(b: dict, start: float) -> tuple[list[str], float]:
    """(lacking produces, newest mtime of the produces that exist)."""
    allow_existing = bool(b.get("produces_allow_existing"))
    lacking, newest = [], 0.0
    for p in b.get("produces", []):
        f = p_abs(p)
        if f.exists() and (allow_existing or f.stat().st_mtime >= start - 1):
            newest = max(newest, f.stat().st_mtime)
        else:
            lacking.append(p)
    return lacking, newest


def wait_delegations(ctx: dict, rid: str | None) -> list[str]:
    """After the lead's run ended: wait for its background sub-agents and the wake turn."""
    b, sb, st, start = ctx["b"], ctx["sb"], ctx["st"], ctx["start"]
    kids = delegation_children(b["profile"], rid or "")
    if not kids:
        return []
    timeout = int(b.get("timeout", 1800))
    t0 = progress = now()
    seen_kids, newest_seen, told = len(kids), 0.0, False
    after = ctx.get("msg_id_at_start", 0)
    while True:
        kids = delegation_children(b["profile"], rid)
        open_kids = [k for k in kids if k[1] is None]
        asked = approval_required_since(b["profile"], rid, after)
        if asked and not open_kids:  # let the children finish, then stop for the owner
            ctx["owner_needed"] = {"kind": "subagent_approval", "commands": asked[:5]}
            return [f"sub-agent 或負責人喚醒回合遇到需要批准的指令，等不到批准：{asked[0][:150]}"]
        lacking, newest = _produce_state(b, start)
        if len(kids) != seen_kids or newest > newest_seen:
            seen_kids, newest_seen, progress = len(kids), newest, now()
        ended = [k[1] for k in kids if k[1]]
        if ended:
            progress = max(progress, max(ended))
        waited = dur(now() - t0)
        if not open_kids and not lacking:
            return [f"等 sub-agent 與喚醒回合 {waited}"] if told else []
        if now() - start > timeout:
            return [f"等 sub-agent 超過棒次時限 {dur(timeout)}（仍有 {len(open_kids)} 個 sub-agent 未結束）"]
        if not open_kids and now() - progress > WAKE_SEC:
            return [f"sub-agent 已結束，{dur(WAKE_SEC)} 內沒有新產出（等了 {waited}）"]
        if not told:
            sb.update(status="running", note=f"負責人回合已結束，等 sub-agent（{len(open_kids)} 個未結束）與喚醒回合")
            st.save()
            told = True
        time.sleep(POLL)

class Locks:
    """Machine-wide slot locks and the EasyEDA lock (flock, released on exit)."""

    def __init__(self):
        LOCK_DIR.mkdir(parents=True, exist_ok=True)
        self.held = []

    def _try(self, name: str):
        fh = open(LOCK_DIR / f"{name}.lock", "a+")
        try:
            fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
            self.held.append(fh)
            return True
        except BlockingIOError:
            fh.close()
            return False

    def take(self, easyeda: bool, on_wait) -> None:
        waited = False
        while True:
            got_slot = any(self._try(f"slot-{i}") for i in range(SLOTS))
            if got_slot and (not easyeda or self._try("easyeda")):
                return
            self.release()
            if not waited:
                on_wait("等 EasyEDA 鎖" if got_slot else f"等空位（同時最多 {SLOTS} 棒）")
                waited = True
            time.sleep(POLL)

    def release(self):
        for fh in self.held:
            try:
                fcntl.flock(fh, fcntl.LOCK_UN)
            finally:
                fh.close()
        self.held = []


# ---------------------------------------------------------------- one baton
# 2026-12-24 (G2 收尾失敗): MiniMax sometimes ends a turn by printing a tool call as plain text
# (']<]minimax[>[<invoke name="tool_call">...'). Nothing is executed and Hermes takes the text as
# the final answer, so the baton ends without writing its files. In G2 every baton with this text
# failed and every baton without it succeeded. Such a baton is run once more (not a QA return).
MALFORMED_MARKERS = [m for m in os.environ.get("ORGARCH_QUEUE_MALFORMED", "]<]minimax[>[<invoke").split("||") if m]
MALFORMED_RETRY_NOTE = ("\n\n【重跑說明（佇列自動加上）】上一次執行時，你把工具呼叫寫成了回覆文字"
                        "（例如 `<invoke name=\"tool_call\">`），工具沒有真的執行，所以這一棒沒有產出。"
                        "這一次請直接呼叫工具，不要把工具呼叫寫進回覆文字；先把要交的檔案寫出來。")


def malformed_output(log: Path) -> bool:
    """True when the baton's final answer or log contains a tool call printed as text."""
    for p in (log.with_suffix(".output.txt"), log):
        try:
            text = p.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        if any(m in text for m in MALFORMED_MARKERS):
            return True
    return False


def lacking_outputs(b: dict, start: float) -> list[str]:
    """`produces` files that do not exist or were not written during this baton."""
    allow_existing = bool(b.get("produces_allow_existing"))
    return [p for p in b.get("produces", [])
            if not (p_abs(p).exists() and (allow_existing or p_abs(p).stat().st_mtime >= start - 1))]


def _archive_try(log: Path, n: int) -> str:
    """Keep the logs of an attempt that is about to be re-run."""
    for suf in (".log", ".output.txt", ".prompt.txt"):
        src = log.with_suffix(suf)
        if src.exists():
            src.rename(log.with_name(f"{log.stem}.try{n}{suf}"))
    return str(log.with_name(f"{log.stem}.try{n}.log"))


def awake_hold(b: dict, args) -> str | None:
    """Hold the screen unlocked for the whole EasyEDA baton; error text when it is already locked."""
    if not b.get("easyeda") or getattr(args, "dry_run", False):
        return None
    return eda_awake.hold(int(b.get("timeout", 1800)) + 300)


def awake_release(b: dict, args) -> None:
    if b.get("easyeda") and not getattr(args, "dry_run", False):
        try:
            eda_awake.release()
        except Exception:
            pass


def build_prompt(q: dict, idx: int, prev: dict | None) -> str:
    b = q["batons"][idx]
    body = b.get("prompt") or p_abs(b["prompt_file"]).read_text(encoding="utf-8")
    lines = [f"【佇列 {q['name']}｜第 {idx + 1}/{len(q['batons'])} 棒｜{b['id']}】",
             "這一棒由佇列腳本執行，不在 Telegram 群組：完成後不要 @ 任何人，也不要用 hermes send。"]
    if prev and prev.get("produced") and not b.get("no_prev"):
        lines.append(f"前一棒（{prev['id']}）的產出，請先讀：")
        lines += [f"- {p}" for p in prev["produced"]]
    if b.get("produces"):
        if b.get("produces_allow_existing"):
            lines.append("這一棒是搬運／還原，產出檔可能已存在且保留來源 mtime；只要檔案在就算完成：")
        else:
            lines.append("這一棒必須產出以下檔案（完整路徑），沒有產出就算失敗：")
        lines += [f"- {p_abs(p)}" for p in b["produces"]]
    return "\n".join(lines) + "\n\n" + body


def run_baton(q: dict, st: State, idx: int, args, locks: Locks) -> bool:
    b = q["batons"][idx]
    sb = st.baton(b["id"])
    prev = st.data["batons"][idx - 1] if idx else None
    target = q.get("notify")
    missing = [p for p in b.get("needs", []) if not p_abs(p).exists()]
    if missing:
        sb.update(status="failed", note="前置檔案不存在：" + "、".join(missing), ended=now())
        st.save()
        notify(target, f"【佇列 {q['name']}】{b['id']} 沒有開始：前置檔案不存在 {missing}", args.dry_run)
        return False

    def on_wait(why):
        sb.update(status="waiting", note=why)
        st.save()

    locks.take(bool(b.get("easyeda")), on_wait)
    try:
        log = STATE_DIR / q["name"] / f"{idx + 1:02d}_{b['id']}.log"
        log.parent.mkdir(parents=True, exist_ok=True)
        locked_err = awake_hold(b, args)
        if locked_err:
            # do not start an EasyEDA baton that can only wait for its timeout
            sb.update(status="failed", ended=now(), rc=None, note=locked_err)
            st.save()
            notify(target, f"【佇列 {q['name']}】{b['id']} 沒有開始：{locked_err} 解鎖後重跑佇列。", args.dry_run)
            return False
        prompt = build_prompt(q, idx, prev)
        api = api_config(b["profile"]) if not args.dry_run else None
        backend = "api" if api else "cli"
        start = now()
        sb.update(status="running", started=start, ended=None, rc=None, note="", log=str(log),
                  produced=[], denied=0, backend=backend, approval=None)
        st.save()
        notify(target, f"【佇列 {q['name']}】第 {idx + 1}/{len(q['batons'])} 棒開始：{b['id']}（{b['profile']}）",
               args.dry_run)
        run_b, run_prompt, retried = b, prompt, ""
        while True:
            (log.with_suffix(".prompt.txt")).write_text(run_prompt, encoding="utf-8")
            ctx = {"q": q, "b": run_b, "sb": sb, "st": st, "log": log, "start": now(), "target": target,
                   "args": args, "msg_id_at_start": _max_message_id(b["profile"]) if api else 0}
            rc, notes = exec_api(ctx, api, run_prompt) if api else exec_cli(ctx, run_prompt)
            if api and rc == 0:
                notes += wait_delegations(ctx, sb.get("run_id"))
            if ctx.get("owner_needed"):
                break
            if (not retried and rc != 124 and malformed_output(log) and lacking_outputs(b, start)):
                retried = _archive_try(log, 1)
                sb["malformed_retry"] = retried
                st.save()
                notify(target, f"【佇列 {q['name']}】{b['id']}：模型把工具呼叫寫成文字（沒有執行），自動重跑一次"
                       f"（不算 QA 退回；第 1 次 log：{retried}）", args.dry_run)
                again = awake_hold(b, args)
                if again:
                    sb.update(status="failed", ended=now(), rc=rc, note=again)
                    st.save()
                    notify(target, f"【佇列 {q['name']}】{b['id']} 沒有重跑：{again}", args.dry_run)
                    return False
                run_b, run_prompt = {**b, "_retry": 1}, prompt + MALFORMED_RETRY_NOTE
                continue
            break
        if retried:
            notes.insert(0, f"第 1 次模型把工具呼叫寫成文字，已自動重跑一次（第 1 次 log：{retried}）")
            if malformed_output(log) and lacking_outputs(b, start):
                notes.insert(1, "重跑後模型仍把工具呼叫寫成文字（沒有執行）")
        if ctx.get("owner_needed"):
            need = ctx["owner_needed"]
            cmds = need.get("commands") or [need.get("command", "")]
            sb.update(status="waiting_owner", ended=now(), rc=rc, owner_needed=need, approval=None,
                      note="等你處理：" + "；".join(n for n in notes if n))
            st.data["owner_needed"] = {"baton": b["id"], **need}
            st.save()
            clear_pending(q["name"], b["id"])
            notify(target, f"【佇列 {q['name']}】{b['id']}（{b['profile']}）停止，等你處理：需要批准的指令「{cmds[0][:150]}」"
                   f"沒有被批准。請自己執行、改由負責人執行或決定不做，處理後重跑佇列：relay_queue.py run {st.data.get('queue_file', '')}",
                   args.dry_run)
            raise OwnerNeeded(b["id"])
        allow_existing = bool(b.get("produces_allow_existing"))
        produced = [str(p_abs(p)) for p in b.get("produces", [])
                    if p_abs(p).exists()
                    and (allow_existing or p_abs(p).stat().st_mtime >= start - 1)]
        lacking = [p for p in b.get("produces", []) if str(p_abs(p)) not in produced]
        if lacking:
            notes.append("沒有產出：" + "、".join(lacking))
        # existence is not enough: a file whose whole body is a placeholder
        # ("fake output" / "FAKE_QA_PASS") means the baton did not really work
        empty = []
        for p in produced:
            good, why = output_is_real(p)
            if not good:
                empty.append(f"{Path(p).name}（{why}）")
        if empty:
            notes.append("產出是佔位內容：" + "、".join(empty))
        ok = rc == 0 and not lacking and not empty
        sb.update(status="done" if ok else "failed", ended=now(), rc=rc, produced=produced,
                  note="；".join(n for n in notes if n), approval=None)
        st.save()
        clear_pending(q["name"], b["id"])
        spent = dur(sb["ended"] - start)
        if ok:
            notify(target, f"【佇列 {q['name']}】{b['id']} 完成（{spent}）"
                   + (f"，產出 {len(produced)} 個檔" if produced else "")
                   + (f"；注意：{sb['note']}" if sb["note"] else ""), args.dry_run)
        else:
            notify(target, f"【佇列 {q['name']}】{b['id']} 失敗（{spent}）：{sb['note'] or '見 log'}；佇列停止",
                   args.dry_run)
        return ok
    finally:
        awake_release(b, args)
        locks.release()


class Watch:
    """Stuck detection shared by both backends."""

    def __init__(self, ctx):
        self.ctx, self.last, self.told = ctx, ctx["start"], False

    def seen(self, t=None):
        self.last = max(self.last, t or now())

    def tick(self, waiting_approval=False):
        c = self.ctx
        idle = now() - self.last
        if waiting_approval:
            return
        if idle > STUCK_SEC and not self.told:
            c["sb"].update(status="stuck", note=f"{dur(idle)} 沒有輸出也沒有動作")
            c["st"].save()
            notify(c["target"], f"【佇列 {c['q']['name']}】{c['b']['id']} 疑似卡住：{dur(idle)} 沒有動作"
                   f"（log：{c['log']}）", c["args"].dry_run)
            self.told = True
        elif idle <= STUCK_SEC and self.told:
            c["sb"].update(status="running", note="")
            c["st"].save()
            self.told = False


def exec_cli(ctx, prompt) -> tuple[int, list[str]]:
    """Backend 1: `hermes chat -Q -q` (nobody can approve; flagged commands time out)."""
    b, log, args = ctx["b"], ctx["log"], ctx["args"]
    if args.dry_run:
        cmd = [sys.executable, __file__, "_fake", json.dumps(b)]
    else:
        cmd = [HERMES, "--profile", b["profile"], "chat", "-Q"]
        if b.get("max_turns"):
            cmd += ["--max-turns", str(int(b["max_turns"]))]
        cmd += ["-q", prompt]
    with open(log, "w", encoding="utf-8") as fh:
        proc = subprocess.Popen(cmd, stdout=fh, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                                cwd=str(ROOT), start_new_session=True)
    w, size, aborted = Watch(ctx), 0, False
    timeout = int(b.get("timeout", 1800))
    while proc.poll() is None:
        time.sleep(POLL)
        sz = log.stat().st_size
        if sz != size:
            size = sz
            w.seen()
        act = hermes_activity(b["profile"]) if not args.dry_run else None
        if act:
            w.seen(act)
        w.tick()
        if now() - ctx["start"] > timeout:
            os.killpg(proc.pid, signal.SIGTERM)
            try:
                proc.wait(30)
            except subprocess.TimeoutExpired:
                os.killpg(proc.pid, signal.SIGKILL)
            aborted = True
            break
    rc = proc.wait()
    text = log.read_text(encoding="utf-8", errors="replace")
    notes = []
    if aborted:
        notes.append(f"超過 {dur(timeout)}，已中止")
        rc = rc or 124
    denied = max(text.count("Timeout — denying command"), text.count("timed out (no response)"))
    ctx["sb"]["denied"] = denied
    if denied:
        notes.append(f"{denied} 個指令等批准逾時被拒")
    if "Reached maximum iterations" in text:
        notes.append("用滿工具呼叫上限")
    if rc != 0 and not aborted:
        notes.append(f"程式結束碼 {rc}")
    return rc, notes


# ---------------------------------------------------------------- API backend (/v1/runs)
API_FILE = Path.home() / ".config" / "ms7a37-queue" / "api.json"  # hardcode-ok: host service name
PENDING_DIR = STATE_DIR / "pending"


def api_config(profile: str) -> dict | None:
    """Loopback API server of a profile (url + key), from a 0600 file outside the repo."""
    try:
        return json.loads(API_FILE.read_text(encoding="utf-8")).get(profile)
    except Exception:
        return None


def api_call(api: dict, method: str, path: str, body=None, timeout=30):
    import urllib.request
    r = urllib.request.Request(api["url"] + path, method=method,
                               data=json.dumps(body).encode() if body is not None else None,
                               headers={"Authorization": f"Bearer {api['key']}", "Content-Type": "application/json"})
    with urllib.request.urlopen(r, timeout=timeout) as x:
        t = x.read().decode("utf-8", "replace")
        return x.status, (json.loads(t) if t.strip() else {})


def clear_pending(qname: str, bid: str) -> None:
    f = PENDING_DIR / f"{qname}__{bid}.json"
    if f.exists():
        f.unlink()


def exec_api(ctx, api, prompt) -> tuple[int, list[str]]:
    """Backend 2: Hermes API server /v1/runs. Live events; approvals can be answered with
    `relay_queue.py approve` (same choices as the Hermes CLI: once / session / always / deny)."""
    import threading
    import urllib.request
    q, b, sb, st, log = ctx["q"], ctx["b"], ctx["sb"], ctx["st"], ctx["log"]
    s, run = api_call(api, "POST", "/v1/runs", {"input": prompt})
    rid = run.get("run_id") or run.get("id")
    if not rid:
        raise RuntimeError(f"API 沒有回 run_id（HTTP {s}）")
    sb["run_id"] = rid
    st.save()
    w = Watch(ctx)
    state = {"final": None, "waiting": False, "approvals": 0, "error": ""}
    fh = open(log, "w", encoding="utf-8")

    def stream():
        req = urllib.request.Request(api["url"] + f"/v1/runs/{rid}/events",
                                     headers={"Authorization": f"Bearer {api['key']}"})
        with urllib.request.urlopen(req, timeout=int(b.get("timeout", 1800)) + 60) as x:
            for raw in x:
                line = raw.decode("utf-8", "replace").strip()
                if not line.startswith("data:"):
                    continue
                try:
                    ev = json.loads(line[5:].strip())
                except Exception:
                    continue
                w.seen()
                name = ev.get("event") or ev.get("type") or ""
                stamp = time.strftime("%H:%M:%S")
                if name == "message.delta":
                    fh.write(ev.get("delta", ""))
                elif name in ("tool.started", "tool.completed"):
                    fh.write(f"\n[{stamp}] {name} {ev.get('tool', '')}\n")
                elif name == "approval.request":
                    state["waiting"], state["approvals"] = True, state["approvals"] + 1
                    state["approval_at"], state["approval_cmd"] = now(), ev.get("command", "")
                    info = {"queue": q["name"], "baton": b["id"], "profile": b["profile"], "run_id": rid,
                            "command": ev.get("command", ""), "description": ev.get("description", ""),
                            "choices": ev.get("choices") or ["once", "session", "always", "deny"],
                            "requested": now(), "host": os.uname().nodename}
                    PENDING_DIR.mkdir(parents=True, exist_ok=True)
                    (PENDING_DIR / f"{q['name']}__{b['id']}.json").write_text(
                        json.dumps(info, ensure_ascii=False), encoding="utf-8")
                    sb.update(status="waiting_approval", approval={"command": info["command"][:300],
                                                                    "description": info["description"][:200]},
                              note="等你批准：relay_queue.py approve")
                    st.save()
                    fh.write(f"\n[{stamp}] ⚠ 等待批准：{info['command']}\n")
                    notify(ctx["target"], f"【佇列 {q['name']}】{b['id']} 等你批准：{info['command'][:120]}"
                           f"（在 {info['host']} 執行 relay_queue.py approve，{_approval_timeout_hint()}）",
                           ctx["args"].dry_run)
                elif name == "approval.responded":
                    state["waiting"] = False
                    clear_pending(q["name"], b["id"])
                    sb.update(status="running", approval=None, note="")
                    st.save()
                    fh.write(f"\n[{stamp}] 批准已回覆：{ev.get('choice', '')}\n")
                elif name in ("run.completed", "run.failed", "run.cancelled", "error"):
                    state["final"] = name
                    state["error"] = str(ev.get("error") or ev.get("message") or "")[:300]
                    fh.write(f"\n[{stamp}] {name}\n")
                    fh.flush()
                    return
                fh.flush()

    t = threading.Thread(target=stream, daemon=True)
    t.start()
    timeout = int(b.get("timeout", 1800))
    aborted = False
    while t.is_alive():
        t.join(POLL)
        w.tick(waiting_approval=state["waiting"])
        if state["waiting"] and now() - state.get("approval_at", now()) > APPROVAL_STOP_SEC:
            try:
                api_call(api, "POST", f"/v1/runs/{rid}/stop", {})
            except Exception:
                pass
            ctx["owner_needed"] = {"kind": "approval", "command": state.get("approval_cmd", "")}
            t.join(30)
            fh.close()
            return 125, [f"指令等批准超過 {dur(APPROVAL_STOP_SEC)} 沒有回覆，已停止這一棒（沒有自動拒絕後繼續）："
                         f"{str(state.get('approval_cmd', ''))[:150]}"]
        if now() - ctx["start"] > timeout:
            try:
                api_call(api, "POST", f"/v1/runs/{rid}/stop", {})
            except Exception:
                pass
            aborted = True
            t.join(30)
            break
    fh.close()
    try:
        _, info = api_call(api, "GET", f"/v1/runs/{rid}")
    except Exception:
        info = {}
    out = str(info.get("output") or "")
    (log.with_suffix(".output.txt")).write_text(out, encoding="utf-8")
    final = state["final"] or ("run." + str(info.get("status", "")))
    notes = []
    if state["approvals"]:
        notes.append(f"批准請求 {state['approvals']} 次")
    if aborted:
        notes.append(f"超過 {dur(timeout)}，已中止")
        return 124, notes
    if final in ("run.completed",) or info.get("status") == "completed":
        return 0, notes
    notes.append(f"{final} {state['error'] or info.get('error') or ''}".strip())
    return 1, notes


def _approval_timeout_hint() -> str:
    return f"約 {dur(APPROVAL_STOP_SEC)} 內沒回覆，這一棒會停止並等你處理"


# ---------------------------------------------------------------- stages (one gate at a time)
GATE_SCRIPT = ROOT / "tools" / "scripts" / "gate_approve.py"
QUESTIONS_DIR = STATE_DIR / "questions"
ANSWERS_DIR = STATE_DIR / "answers"
MAX_RETURNS = int(os.environ.get("ORGARCH_QUEUE_MAX_RETURNS", "2"))
STAGE_LABEL = {"assign": "PM 分派", "work": "產出", "review": "PM 驗收", "approve": "PM 批准"}

REVIEW_RULES = """驗收結果一定要寫成 JSON 檔（路徑見上方「必須產出」），格式：
{"result": "pass" | "fail" | "ask",
 "reasons": ["…"],
 "questions": [{"id": "Q71", "text": "題目", "type": "choice", "options": ["a …", "b …"], "suggest": "a"},
               {"id": "Q72", "text": "題目", "type": "text"}]}
- pass：本關產出符合要求，而且審核包（reviews/gate_review_<Gx>_*.md）已齊、待確認事項已清空，可以批准。
- fail：要退回負責角色修改；reasons 寫清楚要改什麼。
- ask：有需要老闆裁示的事；questions 列出題目（選項題給 options 與 PM 建議 suggest）。
- 沒有老闆答覆的題目一律維持「待確認」，不得把 PM 建議當成老闆答案。
- 這一棒只驗收，不要執行 gate_approve.py。"""


def _pdir(q) -> Path:
    """Stages mode: the project dir (dry-run: a stand-in under the queue state dir)."""
    return Path(q["_proj_dir"])


# 2026-12-17 (owner, option A): everything a gate may cite as evidence lives inside the project, so
# gate_approve.py can resolve it with project-relative paths (logs/dispatch, logs/verify, logs/verify/qa).
def _review_path(q, gate, n) -> Path:
    return _pdir(q) / "logs" / "verify" / f"queue_{q['name']}_{gate}_review_{n}.json"


def _plan_path(q, gate) -> Path:
    return _pdir(q) / "logs" / "dispatch" / f"queue_{q['name']}_{gate}_plan.md"


def _stage_qa_path(q, gate, n) -> str:
    return str(_pdir(q) / "logs" / "verify" / "qa" / f"queue_{q['name']}_{gate}_qa{n}")


def _rel(q, path) -> str:
    try:
        return str(Path(path).relative_to(_pdir(q)))
    except ValueError:
        return str(path)


def _qfile(q, gate) -> Path:
    return QUESTIONS_DIR / f"{q['name']}__{gate}.json"


def _afile(q, gate) -> Path:
    return ANSWERS_DIR / f"{q['name']}__{gate}.json"


def gate_status(q, gate, args) -> str:
    """Status text of one gate (e.g. 已批准 / 待批准) as gate_approve.py reports it."""
    if args.dry_run:  # self-test: the fake approve baton writes this file
        f = STATE_DIR / q["name"] / "fake_gates.json"
        return json.loads(f.read_text()).get(gate, "待批准") if f.exists() else "待批准"
    r = subprocess.run([sys.executable, str(GATE_SCRIPT), "status", q["project"]],
                       capture_output=True, text=True, timeout=60)
    m = re.search(rf"^\s*{re.escape(gate)}:\s*(\S+?)(?:（|\s|$)", r.stdout, re.M)
    return m.group(1) if m else "?"


def _json_get(d, dotted: str):
    cur = d
    for key in dotted.split("."):
        if isinstance(cur, dict) and key in cur:
            cur = cur[key]
        else:
            raise KeyError(dotted)
    return cur


def step_check_problems(step: dict, started: float) -> list[str]:
    """Content checks of one work step's files (2026-12-24, G3 split).

    Each check: {"file": rel, "fresh": bool, "absent": [text], "json_eq": {path: value},
    "json_num": [path], "json_empty": [path], "json_nonempty": [path]}.
    fresh = the file was written after the baton STARTED (strict, no 1 s slack).
    """
    probs: list[str] = []
    for c in step.get("checks", []):
        f = p_abs(c["file"])
        name = f.name
        if not f.exists():
            probs.append(f"{name} 不存在")
            continue
        if c.get("fresh", True) and f.stat().st_mtime <= started:
            probs.append(f"{name} 的修改時間不晚於本棒開始時間（沒有重寫）")
        text = f.read_text(encoding="utf-8", errors="replace")
        if c.get("bom_gate"):
            # 2026-12-26: cumulative BOM rule, same checker the agents run (tools/scripts/bom_check.py)
            try:
                spec = importlib.util.spec_from_file_location("bom_check", ROOT / "tools" / "scripts" / "bom_check.py")
                bc = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(bc)
                bp, _ = bc.check(c["bom_gate"], str(f),
                                 str(p_abs(c["bom_prev"])) if c.get("bom_prev") else None,
                                 str(p_abs(c["bom_netlist"])) if c.get("bom_netlist") else None)
            except Exception as e:
                bp = [f"BOM 檢查失敗：{type(e).__name__}: {e}"]
            if c["bom_gate"] != "G1" and not c.get("bom_prev"):
                bp.insert(0, "上一關 BOM 不存在")
            probs += [f"{name}：{x}" for x in bp]
        for t in c.get("absent", []):
            if t in text:
                probs.append(f"{name} 仍含「{t}」")
        if any(k in c for k in ("json_eq", "json_num", "json_empty", "json_nonempty")):
            try:
                d = json.loads(text)
            except ValueError as e:
                probs.append(f"{name} 不是合法 JSON：{e}")
                continue
            for path, want in (c.get("json_eq") or {}).items():
                try:
                    got = _json_get(d, path)
                except KeyError:
                    probs.append(f"{name} 缺 {path}")
                    continue
                if got != want:
                    probs.append(f"{name} 的 {path}＝{got!r}，應為 {want!r}")
            for path in c.get("json_num", []):
                try:
                    v = _json_get(d, path)
                except KeyError:
                    probs.append(f"{name} 缺實測數值 {path}")
                    continue
                if isinstance(v, bool) or not isinstance(v, (int, float)):
                    probs.append(f"{name} 的 {path} 不是數值（{v!r}）")
            for path in c.get("json_empty", []):
                try:
                    v = _json_get(d, path)
                except KeyError:
                    probs.append(f"{name} 缺 {path}")
                    continue
                if v:
                    probs.append(f"{name} 的 {path} 不是空的（{len(v)} 筆）")
            for path in c.get("json_nonempty", []):
                try:
                    v = _json_get(d, path)
                except KeyError:
                    probs.append(f"{name} 缺 {path}")
                    continue
                if not v:
                    probs.append(f"{name} 的 {path} 是空的")
    return probs


def _stage_baton(q, st, gate, phase, profile, prompt, produces, extra=None) -> int:
    n = sum(1 for b in st.data["batons"] if b["id"].startswith(f"{gate}-{phase}")) + 1
    bid = f"{gate}-{phase}-{n}"
    b = {"id": bid, "profile": profile, "prompt": prompt, "produces": [str(p) for p in produces],
         "timeout": int((extra or {}).get("timeout", 1800))}
    b.update({k: v for k, v in (extra or {}).items() if k in ("easyeda", "fake", "fake_review", "fake_gate",
                                                               "fake_gate_file", "timeout")})
    q["batons"].append(b)
    st.data["batons"].append({"id": bid, "profile": profile, "status": "queued", "easyeda": bool(b.get("easyeda")),
                              "gate": gate, "phase": phase})
    st.save()
    return len(q["batons"]) - 1


def _read_review(path: Path) -> dict | None:
    try:
        r = json.loads(path.read_text(encoding="utf-8"))
        return r if r.get("result") in ("pass", "fail", "ask") else None
    except Exception:
        return None


QA_RULES = """你是 QA（品質檢驗）。只做客觀檢驗，不修改被檢驗的檔案，也不替負責角色重做。
檢驗項目（逐項寫進 checks；不適用寫 n/a）：
1. 任務要求的每個產出檔都存在、不是空檔，內容符合任務要求（逐條對照任務說明）。
2. 任務要求的檢查有實際執行的證據（ERC / DRC 結果、sch_draw 的 result.json、mfg_check、freecad_check 的輸出等）；只有「檢查清單」或口頭宣稱、沒有工具輸出的，不能算通過。
3. 有專案時：沒有推翻 DECISIONS.md「老闆確認」為「已確認」的決策；交付新版交接物時有寫「INTERFACES.md 需更新：…」。
4. 抽查 1–3 個關鍵數值或料號，對照來源（Datasheet、網表、工具輸出）。
5. 列出產出中標示「未驗證」的項目（列出即可，不一定要 fail）。
結果一定要用 write_file 寫成 JSON（路徑見上方「必須產出」），格式：
{"result": "pass" | "fail",
 "checks": [{"item": "檢驗項目", "result": "pass" | "fail" | "n/a", "evidence": "看了哪個檔案、哪一行或哪個數值"}],
 "reasons": ["fail 時：負責角色要改的具體事項，一條一件事"],
 "unverified": ["產出中標示未驗證的項目"]}
- **證據規定（2026-12-17 老闆指示）**：判 pass 的每一項，evidence 一定要寫你這次用 read_file（或工具）實際讀過的檔案**絕對路徑與行號**（檢查的是目錄是否存在時，寫目錄的絕對路徑即可），例如「__ROOT__/projects/p/logs/verify/x.md 第 2 行」或「…/result.json:15」。沒有讀過的來源（例如憑記憶寫「依 Datasheet」）不能判 pass：改判 n/a 並寫進 unverified；任務明確要求這項必須有來源時判 fail。佇列會檢查這條規定，不符合的報告會被退回重寫。**一項 evidence 引用多個檔案時，每一個檔案都要寫完整絕對路徑（以 /home/alex_chiang/ 開頭）；只寫檔名（例如「design_netlist_g2_v0.1.json 第22行」）會被判不合格。交報告前逐項自查：每個 pass 的 evidence 至少有一個 /home/alex_chiang/… 路徑，並且有行號（例如「…/a.json 第22-25行」或「…/b.md:44」）。**（2026-12-23：g2-z1-1a 因 4b 項只寫檔名，被退回兩次後佇列停止。）
- **不要用 shell 的 for／while 迴圈或複合指令（例如 `for f in ...; do grep ...; done`）檢查檔案**：這類指令會被安全檢查判為需要人工批准，佇列會停下來等人（2026-12-23 g2-z1-1a 的 QA 因此等了批准）。改成逐檔各用一次 read_file 或單一 `grep -n 關鍵字 /絕對路徑/檔案`（一次一個檔案、不串接）。
- fail 只用在有具體、可修正的問題；reasons 要寫負責角色看得懂、能照著改的要求。
- 不得修改任何被檢驗的檔案，也不要用 terminal 寫檔；只寫上面這一個 JSON。""".replace("__ROOT__", str(ROOT))

EVIDENCE_PATH_RX = re.compile(re.escape(str(Path.home())) + r"/\S+")
EVIDENCE_LINE_RX = re.compile(r"第\s*\d+\s*(?:[-–~～至到、,，]\s*\d+\s*)*行|:\d+|\bL\d+\b|\bline\s*\d+", re.I)
FAKE_QA_PASS = {"result": "pass", "checks": [{"item": "fake", "result": "pass",
                                              "evidence": f"{ROOT}/fake.md 第 1 行"}]}


def qa_report_problems(rv: dict) -> list[str]:
    """Evidence rule (owner 2026-12-17): every 'pass' check must cite an absolute path and a line."""
    probs = []
    checks = rv.get("checks")
    if not isinstance(checks, list) or not checks:
        probs.append("沒有 checks")
    for c in checks if isinstance(checks, list) else []:
        if isinstance(c, dict) and c.get("result") == "pass":
            ev = str(c.get("evidence", ""))
            paths = EVIDENCE_PATH_RX.findall(ev)
            is_dir = any(Path(x.rstrip("，。；、,.;:)）」")).is_dir() for x in paths)  # a directory has no lines
            if not paths or not (EVIDENCE_LINE_RX.search(ev) or is_dir):
                probs.append(f"「{str(c.get('item', '?'))[:40]}」判 pass，但 evidence 沒有寫讀過的檔案絕對路徑與行號")
    if rv.get("result") == "fail" and not rv.get("reasons"):
        probs.append("result 是 fail 但沒有 reasons")
    return probs[:8]


def run_qa(q: dict, st: "State", args, locks: "Locks", add, prompt: str, report_base: str, fake: list) -> tuple:
    """Run one QA check. A report that breaks the evidence rule is sent back to QA once.
    add(prompt, report_path, fake_review) -> baton index. Returns (report dict | None, note, report path)."""
    probs: list[str] = []
    report = Path(report_base)
    for k in (1, 2):
        report = Path(f"{report_base}_{int(now())}{'' if k == 1 else '_r2'}.json")
        p = prompt if k == 1 else (prompt + "\n\n上一份 QA 報告不符合規定，請重新檢驗並重寫（寫到新的路徑）：\n"
                                   + "\n".join(f"- {x}" for x in probs))
        if not run_baton(q, st, add(p, report, fake[min(k - 1, len(fake) - 1)]), args, locks):
            return None, "QA 檢驗棒次失敗（見 QA 棒次的 log）", report
        rv = _read_qa(report)
        if rv is None:
            return None, f"QA 報告格式錯誤：{report}", report
        probs = qa_report_problems(rv)
        if not probs:
            return rv, "", report
        notify(q.get("notify"), f"【佇列 {q['name']}】QA 報告不符合證據規定，退回 QA 重寫：" + "；".join(probs[:2]),
               args.dry_run)
    return None, "QA 報告兩次都不符合證據規定：" + "；".join(probs[:2]), report


def _read_qa(path: Path) -> dict | None:
    try:
        r = json.loads(path.read_text(encoding="utf-8"))
        return r if r.get("result") in ("pass", "fail") else None
    except Exception:
        return None


def qa_prompt(task: str, files: list[str], output_file: str | None, project: str | None = None) -> str:
    lines = ["請檢驗以下任務的產出。", "", "【任務說明（負責角色收到的要求）】", task.strip()[:4000], "", "【要檢驗的產出檔】"]
    lines += [f"- {f}" for f in files] or ["- （任務沒有指定產出檔）"]
    if output_file:
        lines += ["", f"負責角色的最後回覆：{output_file}"]
    if project:
        root = ROOT / "projects" / project
        lines += ["", f"專案：{project}（決策 {root / 'DECISIONS.md'}、交接物索引 {root / '00_requirements' / 'INTERFACES.md'}）"]
    return "\n".join(lines) + "\n\n" + QA_RULES


def needs_qa(b: dict) -> bool:
    return QA_ON and b.get("profile") != QA


def _append_baton(q: dict, st: "State", b: dict) -> int:
    q["batons"].append(b)
    st.data["batons"].append({"id": b["id"], "profile": b["profile"], "status": "queued", "easyeda": False,
                              "qa_of": b.get("qa_of")})
    st.save()
    return len(q["batons"]) - 1


def qa_loop(q: dict, st: "State", i: int, args, locks: "Locks") -> bool:
    """Baton mode: QA checks baton i; fail re-runs it with the QA reasons (max MAX_RETURNS)."""
    b, target = q["batons"][i], q.get("notify")
    sb = st.baton(b["id"])
    base = b.get("_base_prompt") or b.get("prompt") or p_abs(b["prompt_file"]).read_text(encoding="utf-8")
    b["_base_prompt"] = base
    QA_DIR.mkdir(parents=True, exist_ok=True)
    attempt = 0
    while True:
        n = attempt + 1
        files = sb.get("produced") or [str(p_abs(p)) for p in b.get("produces", [])]
        out = str(Path(sb["log"]).with_suffix(".output.txt")) if sb.get("log") else None
        fq = b.get("fake_qa") or [FAKE_QA_PASS]
        tries = []

        def add(prompt, report, fr):
            tries.append(1)
            return _append_baton(q, st, {"id": f"{b['id']}-qa-{n}" + ("" if len(tries) == 1 else "r"), "profile": QA,
                                         "prompt": prompt, "produces": [str(report)], "timeout": 900, "max_turns": 30,
                                         "no_prev": True, "qa_of": b["id"], "fake": "review", "fake_review": fr})
        sb.update(qa="checking")
        st.save()
        rv, err, report = run_qa(q, st, args, locks, add, qa_prompt(base, files, out),
                                 str(QA_DIR / f"{q['name']}__{b['id']}_qa{n}"), [fq[min(attempt, len(fq) - 1)], b.get("fake_qa_r2") or fq[min(attempt, len(fq) - 1)]])
        sb["qa_report"] = str(report)
        if rv is None:
            sb.update(status="failed", qa="error", note=err)
            st.save()
            notify(target, f"【佇列 {q['name']}】{b['id']} {err}，佇列停止", args.dry_run)
            return False
        reasons = [str(r) for r in rv.get("reasons", [])][:10]
        # a review produced by the fake agent is not a review: it must not
        # pass the baton, otherwise a placeholder output looks approved
        if qa_report_is_fake(report):
            sb.update(status="failed", qa="invalid",
                      note="QA 報告由假代理產生（FAKE_QA_PASS），不算檢驗通過")
            st.save()
            notify(target, f"【佇列 {q['name']}】{b['id']} QA 報告是假代理產生的，不算通過，佇列停止", args.dry_run)
            return False
        if rv["result"] == "pass":
            sb.update(qa="pass")
            st.save()
            notify(target, f"【佇列 {q['name']}】{b['id']} QA 檢驗通過（{report.name}）", args.dry_run)
            return True
        attempt += 1
        if attempt > MAX_RETURNS:
            sb.update(status="failed", qa="fail",
                      note=f"QA 退回 {MAX_RETURNS} 次仍未通過：" + "；".join(reasons[:3]))
            st.save()
            notify(target, f"【佇列 {q['name']}】{b['id']} QA 退回 {MAX_RETURNS} 次仍未通過，佇列停止：" + "；".join(reasons[:3]),
                   args.dry_run)
            return False
        notify(target, f"【佇列 {q['name']}】{b['id']} QA 檢驗未通過，第 {attempt} 次退回：" + "；".join(reasons[:3]),
               args.dry_run)
        b["prompt"] = (base + f"\n\n這是 QA 第 {attempt} 次退回修改（QA 報告：{report}），QA 要求：\n"
                       + "\n".join(f"- {r}" for r in reasons))
        if not run_baton(q, st, i, args, locks):
            return False


def run_stages(q, st, args, locks) -> str:
    """Returns the final queue status: done / failed / waiting_answer / waiting_owner."""
    target = q.get("notify")
    pos = st.data.setdefault("stage", {"idx": 0, "phase": "assign", "attempt": 0, "reviews": []})
    stages = q["stages"]
    while pos["idx"] < len(stages):
        s = stages[pos["idx"]]
        gate, owner = s["gate"], s.get("owner_profile")
        st.data["stage"].update(gate=gate)
        if gate == "G6":
            st.data["stage"]["phase"] = "owner"
            st.save()
            notify(target, f"【佇列 {q['name']}】已到 G6，只有老闆能批准：relay_queue.py gate 或 /gate approve {q['project']} G6",
                   args.dry_run)
            return "waiting_owner"
        fake = s.get("fake", {})
        phase = pos["phase"]

        def ok(idx):
            return run_baton(q, st, idx, args, locks)

        if phase == "assign":
            plan = _plan_path(q, gate)
            plan.parent.mkdir(parents=True, exist_ok=True)
            prompt = (f"你是 PM。專案 {q['project']}，現在開始關卡 {gate}，負責角色 {owner}。\n"
                      f"請把本關計畫寫到 {plan}：本關要做什麼、依據哪些決策、要交哪些檔案"
                      f"（{', '.join(s.get('produces', [])) or '依關卡'}）、驗收標準。不要做其他角色的工作。\n\n"
                      + (s.get("assign_prompt") or ""))
            if not ok(_stage_baton(q, st, gate, "assign", PM, prompt, [plan],
                                   {"fake": fake.get("assign", "ok")})):
                return "failed"
            pos.update(phase="work")
            st.save()
            continue
        if phase == "work":
            if not owner:
                pos.update(phase="review")
                continue
            last = pos["reviews"][-1] if pos["reviews"] else None
            redo = ""
            if last and last.get("result") == "fail":
                who = "QA" if last.get("by") == "QA" else "PM"
                redo = (f"\n\n這是第 {pos['attempt']} 次退回修改，{who} 要求"
                        + (f"（QA 報告：{last['report']}）" if last.get("report") else "") + "：\n"
                        + "\n".join(f"- {r}" for r in last.get("reasons", [])))
            prompt = (f"關卡 {gate}：請先讀 PM 的本關計畫 {_plan_path(q, gate)}，依計畫產出。" + redo
                      + "\n\n" + (s.get("work_prompt") or ""))
            fake_work = (fake.get("work") or ["ok"])[min(pos["attempt"], len(fake.get("work") or ["ok"]) - 1)]
            steps = s.get("work_steps") or []
            if steps:
                # 2026-12-24 (G3): one 30-minute baton spent its whole budget on placement and never
                # wrote the report. The work is cut into steps; each step is its own baton, must write
                # its own files before the next one starts, and is checked on content (not only mtime).
                # A QA/PM return restarts at step 1.
                k = int(pos.get("step", 0))
                while k < len(steps):
                    sp = steps[k]
                    prompt = (f"關卡 {gate} 第 {k + 1}/{len(steps)} 棒（{sp.get('label', '')}）："
                              f"請先讀 PM 的本關計畫 {_plan_path(q, gate)}。" + redo + "\n\n" + (sp.get("prompt") or ""))
                    idx = _stage_baton(q, st, gate, "work", owner, prompt, [p_abs(p) for p in sp.get("produces", [])],
                                       {"easyeda": sp.get("easyeda", s.get("easyeda")),
                                        "timeout": sp.get("timeout", s.get("timeout", 1800)), "fake": fake_work})
                    if not ok(idx):
                        return "failed"
                    probs = [] if args.dry_run else step_check_problems(sp, st.data["batons"][idx].get("started") or 0)
                    if probs:
                        st.data["batons"][idx].update(status="failed", note="內容檢查未通過：" + "；".join(probs[:6]))
                        st.save()
                        notify(target, f"【佇列 {q['name']}】{st.data['batons'][idx]['id']} 內容檢查未通過，佇列停止："
                               + "；".join(probs[:3]), args.dry_run)
                        return "failed"
                    k += 1
                    pos["step"] = k
                    st.save()
                pos["step"] = 0
            elif not ok(_stage_baton(q, st, gate, "work", owner, prompt, [p_abs(p) for p in s.get("produces", [])],
                                     {"easyeda": s.get("easyeda"), "timeout": s.get("timeout", 1800),
                                      "fake": fake_work})):
                return "failed"
            pos.update(phase="qa" if QA_ON else "review")
            st.save()
            continue
        if phase == "qa":
            n = sum(1 for r in pos["reviews"] if r.get("by") == "QA") + 1
            (_pdir(q) / "logs" / "verify" / "qa").mkdir(parents=True, exist_ok=True)
            task = (f"專案 {q['project']} 關卡 {gate}，負責角色 {owner}。本關計畫（PM 寫的）：{_plan_path(q, gate)}\n"
                    + (s.get("work_prompt") or ""))
            fq = fake.get("qa") or [FAKE_QA_PASS]
            rv, err, report = run_qa(
                q, st, args, locks,
                lambda p, rp, fr: _stage_baton(q, st, gate, "qa", QA, p, [rp],
                                               {"fake": "review", "fake_review": fr, "timeout": 900}),
                qa_prompt(task, [str(p_abs(p)) for p in s.get("produces", [])], None, q["project"]),
                _stage_qa_path(q, gate, n),
                [fq[min(n - 1, len(fq) - 1)], fake.get("qa_r2") or fq[min(n - 1, len(fq) - 1)]])
            if rv is None:
                st.data["stage"]["note"] = err
                st.save()
                notify(target, f"【佇列 {q['name']}】{gate} {err}，佇列停止", args.dry_run)
                return "failed"
            # a review produced by the fake agent is not a review: it must not
            # pass the gate, otherwise a fake production looks approved
            if qa_report_is_fake(report):
                st.data["stage"]["note"] = "QA 檢驗是用假代理跑的，報告不算數"
                pos["reviews"].append({"n": n, "by": "QA", "result": "invalid",
                                       "reasons": ["QA 報告由假代理產生（FAKE_QA_PASS），不算檢驗通過"],
                                       "report": str(report)})
                pos["attempt"] += 1
                st.save()
                notify(target, f"【佇列 {q['name']}】{gate} QA 報告是假代理產生的，不算通過，退回重做",
                       args.dry_run)
                if pos["attempt"] > MAX_RETURNS:
                    notify(target, f"【佇列 {q['name']}】{gate} 退回 {MAX_RETURNS} 次仍未通過（QA 報告無效），停下等老闆",
                           args.dry_run)
                    return "waiting_owner"
                continue
            pos["reviews"].append({"n": n, "by": "QA", "result": rv["result"], "reasons": rv.get("reasons", [])[:10],
                                   "report": str(report)})
            if rv["result"] == "pass":
                pos.update(phase="review", qa_report=str(report))
                st.save()
                notify(target, f"【佇列 {q['name']}】{gate} QA 檢驗通過，交 PM 驗收", args.dry_run)
                continue
            pos["attempt"] += 1
            if pos["attempt"] > MAX_RETURNS:
                st.save()
                notify(target, f"【佇列 {q['name']}】{gate} 退回 {MAX_RETURNS} 次仍未通過（最後一次是 QA 退回），停下等老闆："
                       + "；".join(rv.get("reasons", [])[:3]), args.dry_run)
                return "waiting_owner"
            pos.update(phase="work", step=0)
            st.save()
            notify(target, f"【佇列 {q['name']}】{gate} QA 檢驗未通過，第 {pos['attempt']} 次退回：" + "；".join(rv.get("reasons", [])[:3]),
                   args.dry_run)
            continue
        if phase == "review":
            n = sum(1 for r in pos["reviews"] if r.get("by") != "QA") + 1
            rpath = _review_path(q, gate, n)
            rpath.parent.mkdir(parents=True, exist_ok=True)
            ans = ""
            if _afile(q, gate).exists():
                a = json.loads(_afile(q, gate).read_text(encoding="utf-8"))
                lines = []
                for x in a.get("answers", []):
                    if x.get("skipped"):
                        lines.append(f"- {x['id']}：老闆跳過，維持「待確認」")
                    else:
                        lines.append(f"- {x['id']}：{x['answer']}")
                ans = (f"\n\n老闆已答覆（{a.get('via', 'relay_queue answer')}，{time.strftime('%Y-%m-%d', time.localtime(a.get('answered_at', now())))}）：\n"
                       + "\n".join(lines)
                       + f"\n請把答案寫進 DECISIONS.md，註明「老闆 {time.strftime('%Y-%m-%d', time.localtime(a.get('answered_at', now())))} 答覆（經 relay_queue）」；"
                         "跳過的題目維持「待確認」。然後重新驗收。")
            files = "\n".join(f"- {p_abs(p)}" for p in s.get("produces", []))
            prompt = (f"你是 PM。請驗收專案 {q['project']} 關卡 {gate} 的產出（第 {n} 次驗收）：\n{files}\n"
                      f"本關計畫：{_plan_path(q, gate)}"
                      + (f"\nQA 檢驗報告（已通過）：{pos['qa_report']}（GATES.md 證據欄寫專案內相對路徑：{_rel(q, pos['qa_report'])}）"
                         if QA_ON and pos.get("qa_report") else "")
                      + f"\n本關計畫與驗收結果在專案內：{_rel(q, _plan_path(q, gate))}、{_rel(q, rpath)}。"
                        "GATES.md「AI 草稿 / 證據」欄一律寫專案內相對路徑（不要寫絕對路徑或 ../）。"
                      + ans + "\n\n" + REVIEW_RULES)
            fr = (fake.get("reviews") or [{"result": "pass"}])
            # 2026-12-26: G3-review-3 was cut off at the default 1800 s after 170 tool calls and wrote no
            # verdict. A gate whose review pack is large may set its own review timeout.
            if not ok(_stage_baton(q, st, gate, "review", PM, prompt, [rpath],
                                   {"fake": "review", "fake_review": fr[min(n - 1, len(fr) - 1)],
                                    "timeout": s.get("review_timeout", 3600 if s.get("work_steps") else 1800)})):
                return "failed"
            rv = _read_review(rpath)
            if rv is None:
                st.data["stage"]["note"] = f"驗收檔格式錯誤：{rpath}"
                st.save()
                notify(target, f"【佇列 {q['name']}】{gate} 驗收檔格式錯誤，佇列停止（{rpath}）", args.dry_run)
                return "failed"
            pos["reviews"].append({"n": n, "result": rv["result"], "reasons": rv.get("reasons", [])[:10]})
            if _afile(q, gate).exists():  # answers consumed by this review
                _afile(q, gate).rename(_afile(q, gate).with_suffix(f".used{n}.json"))
            if rv["result"] == "pass":
                pos.update(phase="approve")
                st.save()
                continue
            if rv["result"] == "ask":
                QUESTIONS_DIR.mkdir(parents=True, exist_ok=True)
                _qfile(q, gate).write_text(json.dumps({
                    "queue": q["name"], "gate": gate, "project": q["project"], "queue_file": st.data["queue_file"],
                    "host": os.uname().nodename, "requested": now(), "dry_run": args.dry_run,
                    "questions": rv.get("questions", [])}, ensure_ascii=False, indent=1), encoding="utf-8")
                pos.update(phase="review")
                st.save()
                notify(target, f"【佇列 {q['name']}】{gate} 有 {len(rv.get('questions', []))} 題要老闆回答：relay_queue.py answer 或 /q answer",
                       args.dry_run)
                return "waiting_answer"
            pos["attempt"] += 1
            if pos["attempt"] > MAX_RETURNS:
                st.save()
                notify(target, f"【佇列 {q['name']}】{gate} 退回 {MAX_RETURNS} 次仍未通過，停下等老闆：" + "；".join(rv.get("reasons", [])[:3]),
                       args.dry_run)
                return "waiting_owner"
            pos.update(phase="work", step=0)
            st.save()
            notify(target, f"【佇列 {q['name']}】{gate} 驗收未通過，第 {pos['attempt']} 次退回：" + "；".join(rv.get("reasons", [])[:3]),
                   args.dry_run)
            continue
        if phase == "approve":
            cmd = f"python3 {GATE_SCRIPT} pm-approve {q['project']} {gate}"
            prompt = (f"你是 PM。關卡 {gate} 已驗收通過。請先執行 python3 {GATE_SCRIPT} show {q['project']} {gate}，"
                      f"只有顯示「✓ 可以批准」時才執行（一定用 python3 開頭、不要加重導向）：\n{cmd}\n"
                      "被擋下時不得繞過、不得 --force、不得手動改 GATES.md，把擋下原因寫進回覆。")
            idx = _stage_baton(q, st, gate, "approve", PM, prompt, [],
                               {"fake": fake.get("approve", "approve_ok"),
                                "fake_gate": gate, "fake_gate_file": str(STATE_DIR / q["name"] / "fake_gates.json")})
            if not ok(idx):
                return "failed"
            status = gate_status(q, gate, args)
            if status != "已批准":
                st.data["batons"][idx].update(status="failed", note=f"PM 說已批准，但 GATES.md 的 {gate} 是「{status}」")
                st.save()
                notify(target, f"【佇列 {q['name']}】{gate} 批准沒有生效（GATES.md：{status}），佇列停止", args.dry_run)
                return "failed"
            rep = sorted((ROOT / "projects" / q["project"] / "reviews").glob(f"gate_approval_report_{gate}_*.md")) \
                if not args.dry_run else []
            notify(target, f"【佇列 {q['name']}】PM 已批准 {gate}" + (f"，報告：{rep[-1]}" if rep else "")
                   + f"。老闆不同意可撤銷：relay_queue.py gate 或 /gate revoke {q['project']} {gate}", args.dry_run)
            pos.update(idx=pos["idx"] + 1, phase="assign", attempt=0, reviews=[], qa_report=None)
            st.save()
            continue
    return "done"


# ---------------------------------------------------------------- commands
def load_queue(path: Path) -> dict:
    q = json.loads(path.read_text(encoding="utf-8"))
    if "notify" not in q:
        q["notify"] = default_notify()  # MS-7A37: the PM private-chat bot (~/.config/ms7a37-queue/notify.json)
    if not NAME_RX.match(q.get("name", "")):
        raise SystemExit("佇列 name 只能用英數、-、_")
    if q.get("stages") is not None:
        if not q.get("project") or not NAME_RX.match(q["project"]):
            raise SystemExit("stages 佇列要有合法的 project（orgarch 專案名）")
        gates = [s.get("gate") for s in q["stages"]]
        if not gates or any(g not in {f"G{i}" for i in range(7)} for g in gates):
            raise SystemExit(f"stages 的 gate 必須是 G0～G6：{gates}")
        if gates != sorted(gates):
            raise SystemExit(f"stages 必須依關卡順序：{gates}")
        for s_ in q["stages"]:
            if s_["gate"] != "G6" and s_.get("owner_profile"):
                s_["owner_profile"] = pn.resolve(s_["owner_profile"]) or s_["owner_profile"]
            if s_["gate"] != "G6" and s_.get("owner_profile") and s_["owner_profile"] not in PROFILES:
                raise SystemExit(f"{s_['gate']}：owner_profile 必須是 {sorted(PROFILES)}")
        q["batons"] = []
        return q
    ids = set()
    for b in q.get("batons", []):
        b["profile"] = pn.resolve(b.get("profile")) or b.get("profile")
        if b.get("profile") not in PROFILES:
            raise SystemExit(f"棒次 {b.get('id')}：profile 必須是 {sorted(PROFILES)}")
        if not NAME_RX.match(b.get("id", "")) or b["id"] in ids:
            raise SystemExit(f"棒次 id 不合法或重複：{b.get('id')}")
        ids.add(b["id"])
        if not (b.get("prompt") or b.get("prompt_file")):
            raise SystemExit(f"棒次 {b['id']}：要有 prompt 或 prompt_file")
        if b.get("prompt_file") and not p_abs(b["prompt_file"]).exists():
            raise SystemExit(f"棒次 {b['id']}：prompt_file 不存在")
    if not q.get("batons"):
        raise SystemExit("佇列沒有棒次")
    return q


def cmd_run(args) -> int:
    qpath = Path(args.queue).resolve()
    q = load_queue(qpath)
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    spath = STATE_DIR / f"{q['name']}.state.json"
    old = json.loads(spath.read_text(encoding="utf-8")) if spath.exists() and not args.restart else None
    if old and old.get("status") == "running" and old.get("pid") and Path(f"/proc/{old['pid']}").exists():
        raise SystemExit(f"佇列 {q['name']} 已經在跑（pid {old['pid']}）")
    if q.get("stages") is not None:
        return cmd_run_stages(q, qpath, spath, old, args)
    # A dry-run state must never be carried forward: its "done" batons were
    # produced by the fake agent, and carrying them over would make a later
    # real run skip the work ("略過已完成").
    carry = old if (old and not old.get("dry_run")) else None
    prev_done = {b["id"]: b for b in (carry or {}).get("batons", []) if b.get("status") == "done"
                 and not b.get("qa_of") and (not needs_qa(b) or b.get("qa") == "pass")}
    data = {"name": q["name"], "queue_file": str(qpath), "host": os.uname().nodename, "pid": os.getpid(),
            "started": now(), "status": "running", "dry_run": args.dry_run,
            "batons": [prev_done.get(b["id"]) or {"id": b["id"], "profile": b["profile"], "status": "queued",
                                                   "easyeda": bool(b.get("easyeda"))}
                       for b in q["batons"]]}
    st = State(spath, data)
    st.save()
    locks = Locks()
    ok = True
    main_n = len(q["batons"])  # QA batons are appended after these while the queue runs
    owner_wait = False
    for i in range(main_n):
        b = q["batons"][i]
        if st.baton(b["id"]).get("status") == "done":
            print(f"略過已完成：{b['id']}", flush=True)
            continue
        try:
            good = run_baton(q, st, i, args, locks)
            # 2026-12-26: a baton may carry the same content checks as a work step (e.g. the BOM rule)
            if good and b.get("checks") and not args.dry_run:
                probs = step_check_problems(b, st.baton(b["id"]).get("started") or 0)
                if probs:
                    st.baton(b["id"]).update(status="failed", note="內容檢查未通過：" + "；".join(probs[:6]))
                    st.save()
                    notify(q.get("notify"), f"【佇列 {q['name']}】{b['id']} 內容檢查未通過：" + "；".join(probs[:3]),
                           args.dry_run)
                    good = False
            if good and needs_qa(b):
                good = qa_loop(q, st, i, args, locks)
        except OwnerNeeded:
            owner_wait = True
            break
        except Exception as e:  # never leave a stale "running" state behind
            st.baton(b["id"]).update(status="failed", ended=now(), note=f"佇列腳本錯誤：{type(e).__name__}: {e}")
            st.save()
            notify(q.get("notify"), f"【佇列 {q['name']}】{b['id']} 失敗：佇列腳本錯誤 {type(e).__name__}", args.dry_run)
            good = False
        if not good:
            ok = False
            break
    st.data["status"] = "waiting_owner" if owner_wait else ("done" if ok else "failed")
    st.save()
    if owner_wait:
        notify(q.get("notify"), f"【佇列 {q['name']}】暫停，等你處理（見上一則通知）", args.dry_run)
        return 0
    done = sum(b["status"] == "done" for b in st.data["batons"][:main_n])
    notify(q.get("notify"), f"【佇列 {q['name']}】{'全部完成' if ok else '停止'}：{done}/{main_n} 棒完成"
           + ("（每棒都經 QA 檢驗）" if QA_ON else ""),
           args.dry_run)
    return 0 if ok else 1


def cmd_run_stages(q, qpath, spath, old, args) -> int:
    q["_proj_dir"] = str(STATE_DIR / q["name"] / "dry_project" if args.dry_run else ROOT / "projects" / q["project"])
    if not args.dry_run and not Path(q["_proj_dir"]).is_dir():
        raise SystemExit(f"找不到專案：{q['_proj_dir']}")
    hist = (old or {}).get("batons", [])
    data = {"name": q["name"], "mode": "stages", "project": q["project"], "queue_file": str(qpath),
            "host": os.uname().nodename, "pid": os.getpid(), "started": now(), "status": "running",
            "dry_run": args.dry_run, "batons": hist,
            "stage": (old or {}).get("stage") or {"idx": 0, "phase": "assign", "attempt": 0, "reviews": []},
            "gates": [s["gate"] for s in q["stages"]]}
    q["batons"] = [{"id": b["id"], "profile": b["profile"], "prompt": ""} for b in hist]
    st = State(spath, data)
    st.save()
    if not hist:
        notify(q.get("notify"), f"【佇列 {q['name']}】開始：專案 {q['project']}，關卡 {'→'.join(data['gates'])}", args.dry_run)
    try:
        result = run_stages(q, st, args, Locks())
    except OwnerNeeded:
        result = "waiting_owner"
    except Exception as e:
        st.data["stage"]["note"] = f"佇列腳本錯誤：{type(e).__name__}: {e}"
        result = "failed"
        notify(q.get("notify"), f"【佇列 {q['name']}】失敗：佇列腳本錯誤 {type(e).__name__}", args.dry_run)
    st.data["status"] = result
    st.save()
    label = {"done": "全部關卡完成", "failed": "停止（失敗）", "waiting_answer": "暫停，等老闆回答",
             "waiting_owner": "暫停，等老闆處理"}[result]
    notify(q.get("notify"), f"【佇列 {q['name']}】{label}（{st.data['stage'].get('gate', '')}）", args.dry_run)
    return 0 if result in ("done", "waiting_answer", "waiting_owner") else 1


CHOICE_LABEL = {"once": "允許這一次", "session": "這個任務都允許", "always": "永遠允許（加入允許清單）", "deny": "拒絕"}


def _pick(title_lines: list[str], options: list[tuple[str, str]]) -> str | None:
    """Arrow-key menu like the Hermes CLI approval prompt; number keys also work.
    Falls back to a numbered prompt when stdin is not a terminal."""
    print("\n".join(title_lines))
    if not sys.stdin.isatty():
        for i, (_, label) in enumerate(options, 1):
            print(f"  {i}. {label}")
        ans = sys.stdin.readline().strip()
        return options[int(ans) - 1][0] if ans.isdigit() and 1 <= int(ans) <= len(options) else None
    import termios
    import tty
    sel, fd = 0, sys.stdin.fileno()
    old = termios.tcgetattr(fd)

    def draw(first=False):
        if not first:
            sys.stdout.write(f"\x1b[{len(options)}A")
        for i, (_, label) in enumerate(options):
            mark = "❯" if i == sel else " "
            line = f"  {mark} {i + 1}. {label}"
            sys.stdout.write("\x1b[2K" + (f"\x1b[1m{line}\x1b[0m" if i == sel else line) + "\n")
        sys.stdout.flush()

    print("（↑↓ 選擇，Enter 確定，數字鍵直接選，q 取消）")
    draw(first=True)
    try:
        tty.setcbreak(fd)
        while True:
            ch = sys.stdin.read(1)
            if ch == "\x1b":
                seq = sys.stdin.read(2)
                if seq == "[A":
                    sel = (sel - 1) % len(options)
                elif seq == "[B":
                    sel = (sel + 1) % len(options)
                draw()
            elif ch in ("\r", "\n"):
                return options[sel][0]
            elif ch.isdigit() and 1 <= int(ch) <= len(options):
                return options[int(ch) - 1][0]
            elif ch in ("q", "Q", "\x03"):
                return None
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old)


def cmd_approve(args) -> int:
    files = sorted(PENDING_DIR.glob("*.json")) if PENDING_DIR.exists() else []
    items = []
    for f in files:
        try:
            items.append((f, json.loads(f.read_text(encoding="utf-8"))))
        except Exception:
            continue
    if not items:
        print("目前沒有等待批准的指令")
        return 0
    if len(items) > 1 and not args.choice:
        pick = _pick([f"有 {len(items)} 個等待批准："],
                     [(str(i), f"{p['queue']} / {p['baton']}（{p['profile']}）：{p['command'][:70]}")
                      for i, (_, p) in enumerate(items)])
        if pick is None:
            return 1
        items = [items[int(pick)]]
    rc = 0
    for f, p in items[:1] if not args.all else [x for x in items if x[1].get("kind") != "flash"]:
        waited = dur(now() - p.get("requested", now()))
        allowed = [c for c in p.get("choices") or [] if c in CHOICE_LABEL] or list(CHOICE_LABEL)
        choice = args.choice
        if not choice:
            labels = {"once": "燒錄", "deny": "拒絕"} if p.get("kind") == "flash" else CHOICE_LABEL
            choice = _pick(["", "━" * 60, f"⚠ {'燒錄申請' if p.get('kind') == 'flash' else '指令需要批准'}　佇列 {p['queue']}｜棒次 {p['baton']}｜{p['profile']}｜已等 {waited}",
                            f"說明：{p.get('description') or '—'}", "指令：", p["command"], "━" * 60],
                           [(c, labels.get(c, c)) for c in allowed])
            if choice is None:
                print("取消，沒有回覆（逾時會自動拒絕）")
                return 1
        if choice not in allowed:
            print(f"這個請求不能選 {choice}；可選：{allowed}")
            return 2
        rc = rc or resolve_pending(f, p, choice, "老闆經 relay_queue approve", echo=True)
    return rc


FLASH_DIR = STATE_DIR / "flash"


def _pio() -> str:
    import shutil
    for c in (str(Path.home() / ".platformio" / "penv" / "bin" / "pio"), str(Path.home() / ".local" / "bin" / "pio"),
              shutil.which("pio")):
        if c and os.access(c, os.X_OK):
            return c
    return "pio"


def default_notify() -> str | None:
    f = Path.home() / ".config" / "ms7a37-queue" / "notify.json"  # hardcode-ok: host service name
    try:
        return json.loads(f.read_text()).get("target")
    except Exception:
        return None


def resolve_pending(f: Path, p: dict, choice: str, via: str, echo: bool = False) -> int:
    """Answer one pending request: a /v1/runs command approval, or a firmware flash request
    (which this process then runs - the agent itself can never flash)."""
    if p.get("kind") == "flash":
        FLASH_DIR.mkdir(parents=True, exist_ok=True)
        done = FLASH_DIR / f.name
        if choice != "once":
            p.update(result="denied", decided=now(), via=via)
            done.write_text(json.dumps(p, ensure_ascii=False, indent=1), encoding="utf-8")
            f.unlink(missing_ok=True)
            print("已拒絕燒錄")
            notify(default_notify(), f"【韌體】燒錄 {p.get('env')} 已拒絕（{via}）", False)
            return 0
        argv = list(p["argv"])
        if not (argv[:3] == ["pio", "run", "-d"] and argv[3] == p["repo"] and "upload" in argv):
            print("燒錄申請內容不符預期，未執行")
            return 2
        argv[0] = _pio()
        log = done.with_suffix(".log")
        print(f"開始燒錄：{' '.join(argv)}（log：{log}）", flush=True)
        with open(log, "w", encoding="utf-8") as fh:
            r = subprocess.run(argv, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=900)
            fh.write(r.stdout)
        if echo:
            print(r.stdout[-3000:])
        p.update(result="ok" if r.returncode == 0 else f"failed rc={r.returncode}", decided=now(), via=via, log=str(log))
        done.write_text(json.dumps(p, ensure_ascii=False, indent=1), encoding="utf-8")
        f.unlink(missing_ok=True)
        msg = f"【韌體】燒錄 {p.get('env')} {'完成' if r.returncode == 0 else '失敗（rc=' + str(r.returncode) + '）'}（{via}）"
        print(msg)
        notify(default_notify(), msg, False)
        return 0 if r.returncode == 0 else 1
    api = api_config(p["profile"])
    if not api:
        print(f"找不到 {p['profile']} 的 API 設定（{API_FILE}）")
        return 2
    try:
        s, _ = api_call(api, "POST", f"/v1/runs/{p['run_id']}/approval", {"choice": choice})
        print(f"已回覆：{CHOICE_LABEL.get(choice, choice)}（HTTP {s}）")
        f.unlink(missing_ok=True)
        return 0
    except Exception as e:
        code = getattr(e, "code", None)
        if code in (404, 409):
            print("這個請求已經結束（已回覆或逾時），清掉")
            f.unlink(missing_ok=True)
            return 0
        print(f"回覆失敗：{type(e).__name__} {code or ''}")
        return 1


def save_answers(qinfo: dict, answers: list[dict], via: str) -> Path:
    ANSWERS_DIR.mkdir(parents=True, exist_ok=True)
    f = ANSWERS_DIR / f"{qinfo['queue']}__{qinfo['gate']}.json"
    f.write_text(json.dumps({"queue": qinfo["queue"], "gate": qinfo["gate"], "answered_at": now(), "via": via,
                             "answers": answers}, ensure_ascii=False, indent=1), encoding="utf-8")
    qf = QUESTIONS_DIR / f"{qinfo['queue']}__{qinfo['gate']}.json"
    qf.unlink(missing_ok=True)
    return f


def resume_queue(qinfo: dict) -> None:
    """Start `relay_queue.py run <queue_file>` in the background (after answers)."""
    log = STATE_DIR / f"{qinfo['queue']}.runner.log"
    cmd = [sys.executable, str(Path(__file__).resolve()), "run", qinfo["queue_file"]]
    if qinfo.get("dry_run"):
        cmd.append("--dry-run")
    with open(log, "a", encoding="utf-8") as fh:
        subprocess.Popen(cmd, stdout=fh, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                         cwd=str(ROOT), start_new_session=True)
    print(f"佇列已接著跑（log：{log}）")


def _read_text_answer() -> str | None:
    print("輸入答案，可多行，空行結束；第一行直接按 Enter 表示跳過：")
    lines = []
    while True:
        line = sys.stdin.readline()
        if not line:
            break
        line = line.rstrip("\n")
        if not line:
            break
        lines.append(line)
    return "\n".join(lines) if lines else None


def cmd_answer(args) -> int:
    files = sorted(QUESTIONS_DIR.glob("*.json")) if QUESTIONS_DIR.exists() else []
    items = []
    for f in files:
        try:
            items.append(json.loads(f.read_text(encoding="utf-8")))
        except Exception:
            continue
    if not items:
        print("目前沒有等待回答的題目")
        return 0
    if len(items) > 1:
        pick = _pick([f"有 {len(items)} 組題目等你回答："],
                     [(str(i), f"{x['queue']} / {x['gate']}（{len(x.get('questions', []))} 題）") for i, x in enumerate(items)])
        if pick is None:
            return 1
        items = [items[int(pick)]]
    qi = items[0]
    answers = []
    qs = qi.get("questions", [])
    for i, qq in enumerate(qs, 1):
        head = ["", "━" * 60, f"佇列 {qi['queue']}｜專案 {qi.get('project', '')}｜{qi['gate']}｜第 {i}/{len(qs)} 題　{qq.get('id', '')}",
                qq.get("text", ""), "━" * 60]
        if qq.get("type") == "choice" and qq.get("options"):
            sug = (qq.get("suggest") or "").strip().lower()
            opts = []
            for o in qq["options"]:
                tag = "（PM 建議）" if sug and o.strip().lower().startswith(sug) else ""
                opts.append((o, o + tag))
            opts.append(("__skip", "先跳過，維持待確認"))
            c = _pick(head, opts)
            if c is None:
                print("取消，沒有儲存任何答案")
                return 1
            answers.append({"id": qq.get("id"), "skipped": True} if c == "__skip" else {"id": qq.get("id"), "answer": c})
        else:
            print("\n".join(head))
            t = _read_text_answer()
            answers.append({"id": qq.get("id"), "skipped": True} if t is None else {"id": qq.get("id"), "answer": t})
    f = save_answers(qi, answers, "老闆經 relay_queue answer")
    done = sum(not a.get("skipped") for a in answers)
    print(f"已儲存：回答 {done} 題、跳過 {len(answers) - done} 題（{f}）")
    if not args.no_resume and qi.get("queue_file"):
        resume_queue(qi)
    return 0


def _projects() -> list[str]:
    return sorted(p.name for p in (ROOT / "projects").iterdir()
                  if p.is_dir() and (p / "GATES.md").exists() and not p.name.startswith(("_", ".")) and p.name != "PROJECT_TEMPLATE")


def cmd_gate(args) -> int:
    if not sys.stdin.isatty():
        print("relay_queue.py gate 要在終端機上執行（關卡批准需要老闆本人操作）")
        return 2
    projs = _projects()
    proj = args.project or _pick(["選專案："], [(p, p) for p in projs])
    if not proj:
        return 1
    r = subprocess.run([sys.executable, str(GATE_SCRIPT), "status", proj], capture_output=True, text=True, timeout=60)
    status = {m.group(1): m.group(2) for m in re.finditer(r"^\s*(G[0-6]):\s*(.+)$", r.stdout, re.M)}
    gate = args.gate or _pick([f"{proj} 的關卡："], [(g, f"{g}：{status.get(g, '?')}") for g in [f"G{i}" for i in range(7)]])
    if not gate:
        return 1
    acts = ([("approve", f"批准 {gate}"), ("force", f"強制批准 {gate}（--force）"), ("revoke", f"撤銷 {gate}")]
            if gate == "G6" else [("revoke", f"撤銷 {gate}（連同之後已批准的關卡）"), ("force", f"強制批准 {gate}（--force）")])
    act = args.action or _pick([f"{proj} {gate}（{status.get(gate, '?')}）要做什麼？",
                                "G2～G5 的一般批准由 PM 在佇列裡做；這裡是老闆專用的動作。"], acts + [("cancel", "取消")])
    if act in (None, "cancel"):
        return 1
    show = subprocess.run([sys.executable, str(GATE_SCRIPT), "show", proj, gate], capture_output=True, text=True, timeout=60)
    print("\n" + show.stdout.strip() + ("\n" + show.stderr.strip() if show.stderr.strip() else ""))
    label = dict(acts)[act]
    ok = _pick(["", f"確定要「{label}」嗎？"], [("yes", "確定"), ("no", "取消")])
    if ok != "yes":
        print("已取消")
        return 1
    cmd = [sys.executable, str(GATE_SCRIPT), "revoke" if act == "revoke" else "approve", proj, gate]
    if act == "force":
        cmd.append("--force")
    return subprocess.run(cmd).returncode  # inherits this terminal (gate_approve needs a tty)


def cmd_status(_args) -> int:
    for f in sorted(STATE_DIR.glob("*.state.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        print(f"{d['name']}  {d['status']}  {time.strftime('%m-%d %H:%M', time.localtime(d['updated']))}")
        if d.get("mode") == "stages":
            sg = d.get("stage", {})
            print(f"  關卡 {sg.get('gate', '')}  階段 {STAGE_LABEL.get(sg.get('phase'), sg.get('phase'))}  退回 {sg.get('attempt', 0)} 次")
        for i, b in enumerate(d["batons"], 1):
            print(f"  {i}. {b['id']:<20} {b['profile']:<16} {b['status']:<8} {b.get('note', '')}")
    return 0


def cmd_fake(baton_json: str) -> int:
    """Stand-in agent for --dry-run: behaviour chosen by baton["fake"]."""
    b = json.loads(baton_json)
    mode = b.get("fake", "ok")
    print("fake agent start", flush=True)
    if mode == "hang":
        time.sleep(10_000)
    if mode == "silent":
        time.sleep(float(b.get("fake_sec", 8)))
    else:
        for i in range(3):
            print(f"  ┊ step {i}", flush=True)
            time.sleep(0.5)
    if mode == "approval_timeout":
        print("\n  ⏱ Timeout — denying command", flush=True)
    if mode == "malformed" or (mode == "malformed_once" and not b.get("_retry")):
        # 2026-12-24: the way MiniMax prints a tool call as text instead of calling it
        print(']<]minimax[>[<invoke name="tool_call">]<]minimax[>[<arguments>]<]minimax[>[</invoke>', flush=True)
        return 0
    if mode == "fail":
        return 3
    if mode == "review":
        p_abs(b["produces"][0]).parent.mkdir(parents=True, exist_ok=True)
        p_abs(b["produces"][0]).write_text(json.dumps(b.get("fake_review") or {"result": "pass"}), encoding="utf-8")
        return 0
    if mode in ("approve_ok", "approve_noop"):
        f = Path(b["fake_gate_file"])
        f.parent.mkdir(parents=True, exist_ok=True)
        g = json.loads(f.read_text()) if f.exists() else {}
        if mode == "approve_ok":
            g[b["fake_gate"]] = "已批准"
        f.write_text(json.dumps(g, ensure_ascii=False))
        return 0
    if mode != "no_output":
        for p in b.get("produces", []):
            p_abs(p).parent.mkdir(parents=True, exist_ok=True)
            p_abs(p).write_text("fake output\n", encoding="utf-8")
    print("fake agent done", flush=True)
    return 0


def main() -> int:
    if len(sys.argv) >= 3 and sys.argv[1] == "_fake":
        return cmd_fake(sys.argv[2])
    ap = argparse.ArgumentParser(description="run orgarch agents as a queue (no Telegram)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("queue")
    r.add_argument("--restart", action="store_true", help="ignore earlier state, redo every baton")
    r.add_argument("--dry-run", action="store_true", help="use a fake agent; nothing is sent")
    sub.add_parser("status")
    a = sub.add_parser("approve", help="answer a pending command approval (same choices as Hermes)")
    a.add_argument("--choice", choices=["once", "session", "always", "deny"])
    a.add_argument("--all", action="store_true", help="with --choice: answer every pending request")
    an = sub.add_parser("answer", help="answer PM questions (menu for choices, typing for text)")
    an.add_argument("--no-resume", action="store_true", help="save answers but do not restart the queue")
    gt = sub.add_parser("gate", help="owner gate actions: approve G6 / revoke / force (terminal only)")
    gt.add_argument("--project")
    gt.add_argument("--gate", choices=[f"G{i}" for i in range(7)])
    gt.add_argument("--action", choices=["approve", "force", "revoke"])
    args = ap.parse_args()
    if args.cmd == "approve":
        return cmd_approve(args)
    if args.cmd == "answer":
        return cmd_answer(args)
    if args.cmd == "gate":
        return cmd_gate(args)
    return cmd_run(args) if args.cmd == "run" else cmd_status(args)


if __name__ == "__main__":
    sys.exit(main())
