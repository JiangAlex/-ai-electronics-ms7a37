"""Shared queue-control core (MS-7A37).

One implementation, three front ends:
  * the queue-control plugin's Telegram /q hook
  * the plugin's CLI slash command (registered under a name that does not
    collide with a built-in: Hermes CLI maps /q to the built-in /queue)
  * the status web GUI on port 8766 (/api/run, /api/approval, /api/instruction)

Everything here works on the files relay_queue.py owns:
  logs/queue/requests/<id>.json   requests written by the PM
  logs/queue/pending/*.json       live approval waits (API backend)
  logs/queue/<name>.state.json    per-queue state (also holds dead-run waits)

The owner may only start queues, answer approvals and give instructions.
The PM writes request files but cannot start them.
"""
from __future__ import annotations

import importlib.util
import json
import os
import re
import shutil
import subprocess
import time
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
STATE_DIR = ROOT / "logs" / "queue"
PENDING_DIR = STATE_DIR / "pending"
REQUESTS_DIR = STATE_DIR / "requests"
QUEUE_SCRIPT = ROOT / "tools" / "scripts" / "relay_queue.py"
API_FILE = Path.home() / ".config" / "ms7a37-queue" / "api.json"
AUDIT_FILE = STATE_DIR / "approvals_audit.jsonl"
RESUME_LOG = STATE_DIR / "resume_audit.jsonl"

# Choices for answering a command approval, in display order.
#
# "once" stays first and stays the default: it only releases this single
# command. "session" releases the same rule for the rest of the current
# task, "always" adds it to the profile's allow list for good. The owner
# picked A + B on 2026-12-20: without "session" every new command shape
# raised another approval and the queue could never finish unattended.
#
# The deny list in each profile's config.yaml is what actually keeps the
# dangerous shapes blocked - these choices never widen it.
APPROVAL_CHOICES = ("once", "session", "always", "deny")
CHOICE_ZH = {"once": "允許這一次", "session": "這個任務都允許",
             "always": "永遠允許", "deny": "拒絕"}
# The warning shown next to each choice. Short enough to read, explicit
# about what is being granted.
CHOICE_WARN = {
    "once": "只放行這一條指令，下一條不同型態的指令還是會再問。",
    "session": "這個任務剩下的指令都會自動放行，包括現在還沒出現的。",
    "always": "永久寫進這個 profile 的允許清單，以後每個任務都自動放行這型指令。",
    "deny": "不執行這條指令，棒次會停下等你處理。",
}
QUEUE_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$")
MAX_INSTRUCTION = 4000
CLEAN_PATH = f"{Path.home()}/.local/bin:/usr/local/bin:/usr/bin:/bin"

_REDACT = [
    (re.compile(r"\b\d{6,12}:[A-Za-z0-9_-]{30,}\b"), "[telegram-token]"),
    (re.compile(r"\b\d{8,12}:[A-Za-z0-9_-]{30,}\b"), "[telegram-token]"),
    (re.compile(r"(?i)(api[_-]?key|token|secret|password|passwd|bearer)\s*[=:]\s*\S+"),
     r"\1=[REDACTED]"),
    (re.compile(r"(?i)\b(bot\d{6,}:[A-Za-z0-9_-]{30,})\b"), "[telegram-token]"),
]


def redact(s) -> str:
    """Remove credentials from anything shown to a human."""
    t = str(s)
    for rx, rep in _REDACT:
        t = rx.sub(rep, t)
    return t


class _Out:
    """Buffer for relay_queue's print() so it never hits the caller's stdout."""

    def __init__(self):
        self.lines: list[str] = []

    def __call__(self, *a, sep=" ", end="\n", **_k):
        self.lines.append(sep.join(str(x) for x in a))

    def text(self) -> str:
        return "\n".join(self.lines).strip()


def load_relay():
    """Fresh copy of relay_queue each call (script fixes apply without restart)."""
    spec = importlib.util.spec_from_file_location("relay_queue_core", QUEUE_SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    out = _Out()
    mod.print = out
    return mod, out



def classify_request(rid: str, req: dict) -> str:
    """never | failed | stale | done - the honest state of a request.

    never   it has never been run
    failed  it ran to the end and ended in failure
    stale   it was interrupted (the process is gone, the work is not done)
    done    every declared output is really on disk
    """
    sf = STATE_DIR / f"{rid}.state.json"
    prog = real_progress(req)
    if not sf.exists():
        return "never"
    try:
        st = json.loads(sf.read_text(encoding="utf-8"))
    except Exception:
        return "never"
    status = str(st.get("status") or "")
    if status == "done" or (prog["total"] and prog["done"]):
        return "done"
    if status == "failed":
        return "failed"
    if status in ("running", "waiting_approval", "waiting_owner", "waiting_answer"):
        return "stale" if st_pid_dead(sf) else "running"
    return "never"

def _request_summary(req: dict) -> str:
    """One line describing what a request is for.

    The `summary` field is already a single sentence written for humans, so
    it is used as-is. _first_line() must NOT be applied to it: that helper
    strips trailing parentheticals such as "（不是待做的工作）", which would
    cut a summary like "防護自我測試（不是待做的工作）：驗證..." down to just
    "防護自我測試".
    """
    s = (req or {}).get("summary") or ""
    s = " ".join(str(s).split())
    if s:
        return s[:160]
    for b in ((req or {}).get("batons") or []):
        s = _first_line(str(b.get("prompt") or ""))
        if s:
            return s
    stages = (req or {}).get("stages")
    if stages:
        gates = "→".join(str(x.get("gate")) for x in stages)
        return f"關卡式佇列：{gates}"
    return ""


def _produces_of(req: dict) -> list[str]:
    """Every file this request is supposed to produce."""
    out = []
    for b in (req.get("batons") or []):
        out.extend(b.get("produces") or [])
    for s in (req.get("stages") or []):
        out.extend(s.get("produces") or [])
    return [str(p) for p in out]


def real_progress(req: dict) -> dict:
    """What the request actually achieved, judged from the files on disk.

    Returns:
      done      bool   - every declared produce exists with real content
      have      int    - how many produces are really there
      total     int    - how many produces were declared
      missing   list   - the produces that are not there (or are placeholders)
      blocked   str    - why it stopped, empty when it is still working
    """
    req = req or {}
    produces = _produces_of(req)
    total = len(produces)
    if not total:
        return {"done": False, "have": 0, "total": 0, "missing": [], "blocked": ""}

    try:
        rq, _ = load_relay()
        is_real = rq.output_is_real
    except Exception:
        def is_real(p):
            try:
                return len(Path(p).read_text(encoding="utf-8", errors="replace").strip()) > 16, ""
            except Exception:
                return False, ""

    have = 0
    missing = []
    for p in produces:
        good, why = is_real(p)
        if good:
            have += 1
            continue
        # relay_queue.output_is_real() also rejects very short bodies
        # (a smoke test may legitimately ask for the single word "OK").
        # Such a file is still real work when it holds exactly the text the
        # request asked for - only the known placeholders stay rejected.
        if _is_expected_short_output(p, req):
            have += 1
            continue
        missing.append(f"{Path(p).name}（{why or '不存在'}）")
    return {"done": have == total, "have": have, "total": total,
            "missing": missing, "blocked": ""}


def _is_expected_short_output(path, req: dict) -> bool:
    """True for a short but genuine output the request explicitly asked for.

    relay_queue.output_is_real() rejects bodies under 16 bytes so that a
    placeholder cannot pass. A smoke test may legitimately ask for one
    short word, so when the request's own prompt names that exact word we
    accept the file - but the known fake placeholders never pass.
    """
    try:
        body = Path(path).read_text(encoding="utf-8", errors="replace").strip()
    except Exception:
        return False
    if not body or len(body) > 32:
        return False
    low = body.lower()
    if low in ("fake output", "fake_qa_pass", "ok", "done", "pass", "none",
               "test", "n/a", "na", "todo", "tbd", "-"):
        # "ok"/"done"/"pass" are also legitimate smoke-test answers, so only
        # the known fake markers are rejected outright here.
        if low in ("fake output", "fake_qa_pass"):
            return False
    prompt = ""
    for b in ((req or {}).get("batons") or []):
        prompt += " " + str(b.get("prompt") or "")
    for s in ((req or {}).get("stages") or []):
        prompt += " " + str(s.get("work_prompt") or "")
    if body and body in prompt:
        return True
    return False


def _request_file(rid: str):
    p = STATE_DIR / "requests" / f"{rid}.json"
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return {}



def st_pid_dead(sf) -> bool:
    """True when the state file's process is definitely gone.

    A state file that still says "running" but whose pid no longer exists
    is a dead run, not a live one.
    """
    try:
        q = json.loads(Path(sf).read_text(encoding="utf-8"))
    except Exception:
        return False
    pid = q.get("pid")
    if not pid:
        return True
    return not Path(f"/proc/{pid}").exists()


# ------------------------------------------------------------------ run a queue

def _alive(pid) -> bool:
    return bool(pid) and Path(f"/proc/{pid}").exists()



_WORK_HEADER = ("【工作】", "【目的】", "【任務】", "【這棒的工作】")
_QUALIFIER = "（"


def _first_line(text: str, limit: int = 120) -> str:
    """The work statement of a baton prompt.

    Prefers a 【工作】 style header; otherwise takes the sentence before the
    "規則：" clause. Execution boilerplate and the trailing
    "（…不是設計工作）" qualifier are removed.
    """
    lines = [ln.strip() for ln in (text or "").splitlines()]

    # 1. an explicit work header
    for ln in lines:
        for h in _WORK_HEADER:
            if ln.startswith(h):
                body = ln[len(h):].strip()
                # drop a trailing "。這是環境驗證，不是設計工作。"
                for sep in ("。這是", "。規則"):
                    if sep in body:
                        body = body.split(sep)[0].strip()
                body = body.rstrip("。")
                if body:
                    return body[:limit] + ("…" if len(body) > limit else "")

    # 2. otherwise the first sentence, minus the rules clause
    for ln in lines:
        if not ln or ln.startswith("/"):
            continue
        if ln.startswith("【") and not any(h in ln for h in _WORK_HEADER):
            continue
        if ln.startswith("這一棒由佇列腳本執行"):
            continue
        body = ln.split("規則：")[0].strip()
        body = body.rstrip("。")
        # drop a trailing parenthetical qualifier such as
        # "（環境維護，不是設計工作）" / "（sandbox probe），不是真實工作"
        if _QUALIFIER in body:
            head, _, tail = body.partition(_QUALIFIER)
            if ("不是" in tail) and ("工作" in tail):
                body = head.strip()
        if body.endswith("，不是真實工作"):
            body = body[: -len("，不是真實工作")].strip()
        if body.startswith("這是") and "作業" not in body and "測試" not in body:
            continue
        if body:
            return body[:limit] + ("…" if len(body) > limit else "")
    return ""


def _short(path: str, limit: int = 46) -> str:
    p = str(path or "")
    return p if len(p) <= limit else "…" + p[-(limit - 1):]


def describe_request(req: dict) -> dict:
    """Human-readable summary of one request file.

    Fields:
      id         request name (file stem)
      summary    one line: what the request is for
      kind       "stages" | "batons"
      project    project name if any
      batons     [(baton_id, profile)]
      produces   [paths]
      needs      [paths]
      state      last known queue state (status) if a state file exists
    """
    rid = str(req.get("name") or "")
    stages = req.get("stages")
    batons = req.get("batons") or []
    # the summary field is a human sentence - do not run it through
    # _first_line(), which would cut it at the first parenthetical
    summary = " ".join(str(req.get("summary") or "").split())
    if not summary:
        for b in batons:
            summary = _first_line(str(b.get("prompt") or ""))
            if summary:
                break
    if not summary:
        if stages is not None:
            gates = "→".join(str(s.get("gate")) for s in stages)
            owners = "、".join(dict.fromkeys(str(s.get("owner_profile")) for s in stages))
            summary = f"關卡式佇列：{gates}（負責 {owners}）"
        elif batons:
            names = "、".join(f"{b.get('id')}({b.get('profile')})" for b in batons)
            summary = f"棒次式佇列：{names}"
        else:
            summary = "（未定義棒次或關卡）"

    produces = []
    needs = []
    for b in batons:
        for x in (b.get("produces") or []):
            produces.append(x)
        for x in (b.get("needs") or []):
            needs.append(x)
    for s in (stages or []):
        for x in (s.get("produces") or []):
            produces.append(x)

    state = ""
    done = False
    sf = STATE_DIR / f"{rid}.state.json"
    if sf.exists():
        try:
            st = json.loads(sf.read_text(encoding="utf-8"))
            status = str(st.get("status") or "")
            if st.get("dry_run"):
                # a dry-run only exercises the flow; it never did the work
                state = f"dry-run 完成（未真正執行，status={status}）"
            else:
                state = status
                done = status == "done"
        except Exception:
            state = ""

    # The state file can be stale: the agent may have written the
    # deliverables and then died waiting for an approval that never came.
    # Ask the files on disk what really happened.
    prog = real_progress(req)
    kind = classify_request(rid, req)
    if kind == "done" and not done:
        done = True
        state = "實際產出已到位（state 檔過期）"
    elif kind == "failed" and not state:
        state = "上次執行失敗"
    elif kind == "stale":
        miss = prog["total"] - prog["have"]
        state = f"上次中斷（程序已停止），產出缺 {miss} 個" if prog["total"] else "上次中斷（程序已停止）"

    return {
        "id": rid,
        "summary": summary,
        "kind": "stages" if stages is not None else "batons",
        "project": str(req.get("project") or "") or "（無專案）",
        "batons": [(str(b.get("id")), str(b.get("profile"))) for b in batons],
        "produces": produces,
        "needs": needs,
        "state": state,
        "done": done,
        "kind": kind,
        "selftest": bool(req.get("selftest")),
        "have": prog["have"],
        "total": prog["total"],
        "missing": prog["missing"],
    }


def describe_requests_text() -> str:
    """Human-readable list of requests with what each one is for."""
    items = describe_requests()
    if not items:
        return "（logs/queue/requests/ 沒有請求）"
    lines = []
    for d in items:
        head = f"・{d['id']}"
        if d["summary"]:
            head += f"：{d['summary']}"
        lines.append(head)
        detail = []
        if d["batons"]:
            detail.append("棒次：" + "、".join(f"{b}({p})" for b, p in d["batons"]))
        if d["project"] and d["project"] != "（無專案）":
            detail.append(f"專案：{d['project']}")
        if d["produces"]:
            detail.append("產出：" + "、".join(_short(x) for x in d["produces"][:3]))
        if d["state"]:
            detail.append(f"目前狀態：{d['state']}")
        if d.get("done"):
            detail.append("已完成，不必再啟動")
        elif d.get("selftest"):
            detail.append("自我測試（防護證據，不是待做的工作）")
        elif d.get("kind") == "failed":
            detail.append("上次已執行完但失敗，可重跑")
        elif d.get("kind") == "stale":
            detail.append("上次中斷，可重跑")
        elif d.get("kind") == "never":
            detail.append("尚未執行過")
        if detail:
            lines.append("　" + "　｜　".join(detail))
    return "PM 寫好的 request（啟動前先看用途）：\n" + "\n".join(lines)


def list_requests() -> list[str]:
    """Old behaviour: just the ids."""
    return [d["id"] for d in describe_requests()]


def describe_requests() -> list[dict]:
    """All request files, with what each one is for."""
    out = []
    req_dir = STATE_DIR / "requests"
    if not req_dir.is_dir():
        return out
    for f in sorted(req_dir.glob("*.json")):
        # scratch files (a leading underscore) are not requests
        if f.name.startswith("_"):
            continue
        try:
            req = json.loads(f.read_text(encoding="utf-8"))
        except Exception:
            continue
        if not isinstance(req, dict):
            continue
        # a request must name itself; without a name it is not a request
        if not (req.get("name") or req.get("id")):
            continue
        try:
            out.append(describe_request(req))
        except Exception:
            continue
    return out

def list_requests() -> list[str]:
    return sorted(f.stem for f in REQUESTS_DIR.glob("*.json")
                  if not f.name.startswith("_")) if REQUESTS_DIR.exists() else []


def launch(rq, queue_file: str, name: str) -> str:
    """Start a queue in its own unit so a gateway restart does not kill it."""
    rq.STATE_DIR.mkdir(parents=True, exist_ok=True)
    log = rq.STATE_DIR / f"{name}.runner.log"
    py = shutil.which("python3", path=CLEAN_PATH) or "/usr/bin/python3"
    argv = [py, str(QUEUE_SCRIPT), "run", queue_file]
    if shutil.which("systemd-run"):
        unit = f"ms7a37-queue-{name}-{time.strftime('%m%d%H%M%S')}"
        cmd = ["systemd-run", "--user", "--collect", "--quiet", f"--unit={unit}",
               f"--working-directory={ROOT}", "-p", f"StandardOutput=append:{log}",
               "-p", f"StandardError=append:{log}", f"--setenv=PATH={CLEAN_PATH}",
               f"--setenv=LANG={os.environ.get('LANG', 'C.UTF-8')}"] + argv
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if r.returncode != 0:
            return f"❌ systemd-run 失敗（rc={r.returncode}）：{(r.stderr or r.stdout).strip()[:300]}"
        return f"▶ 佇列 {name} 已啟動\nunit：{unit}\nlog：{log}"
    env = {k: os.environ[k] for k in ("HOME", "USER", "LOGNAME", "LANG", "XDG_RUNTIME_DIR",
                                      "DBUS_SESSION_BUS_ADDRESS") if k in os.environ}
    env["PATH"] = CLEAN_PATH
    with open(log, "a", encoding="utf-8") as fh:
        subprocess.Popen(argv, stdout=fh, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                         cwd=str(ROOT), env=env, start_new_session=True)
    return f"▶ 佇列 {name} 已啟動\nlog：{log}"


def run_queue(rid: str) -> str:
    """Validate a PM-written request and start it. Returns a human message."""
    rq, _out = load_relay()
    if not QUEUE_RE.match(rid or ""):
        return "❌ id 只能用英數、-、_"
    path = REQUESTS_DIR / f"{rid}.json"
    if not path.exists():
        reqs = list_requests()
        return (f"❌ 找不到 logs/queue/requests/{rid}.json\n"
                + ("可用：" + "、".join(reqs) if reqs else "（logs/queue/requests/ 沒有請求）"))
    try:
        q = rq.load_queue(path)
    except SystemExit as e:
        return f"❌ 佇列檔不合格：{e}"
    except Exception as e:
        return f"❌ 佇列檔讀不到：{type(e).__name__}: {e}"
    raw_q = json.loads(path.read_text(encoding="utf-8"))
    parts = (raw_q.get("stages") or []) + (raw_q.get("batons") or [])
    if any("fake" in x for x in parts):
        return "❌ 請求裡有 fake 欄位（測試用），不啟動"
    if raw_q.get("notify") not in (None, "none", rq.default_notify()):
        return f"❌ 請求指定了別的通知對象（{raw_q.get('notify')}），不啟動；請 PM 拿掉 notify 欄位"
    spath = rq.STATE_DIR / f"{q['name']}.state.json"
    if spath.exists():
        try:
            old = json.loads(spath.read_text(encoding="utf-8"))
        except Exception:
            old = {}
        if old.get("status") == "running" and _alive(old.get("pid")):
            return f"❌ 佇列 {q['name']} 已經在跑（pid {old['pid']}）"
    kind = (f"關卡 {'→'.join(s['gate'] for s in q['stages'])}（專案 {q['project']}）"
            if q.get("stages") is not None
            else f"{len(q['batons'])} 棒：" + "、".join(f"{b['id']}({b['profile']})" for b in q["batons"]))
    return f"佇列 {q['name']}：{kind}\n" + launch(rq, str(path), q["name"])


# ------------------------------------------------------------------ approvals

def _api_config(profile: str) -> dict | None:
    try:
        return json.loads(API_FILE.read_text(encoding="utf-8")).get(profile)
    except Exception:
        return None


def _dur(sec: float) -> str:
    sec = int(max(sec, 0))
    return f"{sec // 60} 分 {sec % 60} 秒" if sec >= 60 else f"{sec} 秒"


def pending_approvals() -> list[dict]:
    """Pending approvals and instruction-needed queues, from two sources.

      * logs/queue/pending/<queue>__<baton>.json - written while the run is
        alive (API backend). This is the authoritative live queue.
      * logs/queue/<queue>.state.json - the baton keeps status waiting_approval /
        waiting_owner plus its run_id even after the queue process died.
    """
    out: list[dict] = []
    seen: set[tuple[str, str]] = set()
    if PENDING_DIR.exists():
        for f in sorted(PENDING_DIR.glob("*.json")):
            try:
                x = json.loads(f.read_text(encoding="utf-8"))
            except Exception:
                continue
            if x.get("dry_run"):
                continue
            if x.get("kind") == "flash":
                # A firmware flash has to run inside the agent process, so no
                # button can be offered here. It is still listed so the owner
                # knows it is waiting.
                out.append({
                    "source": "pending", "file": f.name,
                    "queue": redact(x.get("queue", "")), "baton": redact(x.get("baton", "")),
                    "profile": redact(x.get("profile", "")), "run_id": "",
                    "command": redact(x.get("command", "")),
                    "description": f"韌體燒錄申請（{redact(x.get('env', ''))}）— 燒錄必須在 Agent 端執行，"
                                   f"請到終端機執行 relay_queue.py approve",
                    "choices": [], "requested": x.get("requested"), "host": x.get("host", ""),
                    "age": _dur(time.time() - x.get("requested", time.time())),
                    "baton_status": "flash", "needs_instruction": False,
                })
                continue
            if not x.get("run_id"):
                continue
            key = (x.get("queue", ""), x.get("baton", ""))
            seen.add(key)
            choices = [c for c in (x.get("choices") or APPROVAL_CHOICES) if c in APPROVAL_CHOICES]
            # Is the run that asked for this approval still alive? If not,
            # the approval cannot be acted on and must not look live.
            sf = STATE_DIR / f"{x.get('queue', '')}.state.json"
            expired = st_pid_dead(sf) if sf.exists() else False
            out.append({
                "source": "pending", "file": f.name,
                "queue": redact(x.get("queue", "")), "baton": redact(x.get("baton", "")),
                "profile": redact(x.get("profile", "")), "run_id": x.get("run_id", ""),
                "command": redact(x.get("command", "")),
                "description": redact(x.get("description", "")),
                "choices": [] if expired else (choices or list(APPROVAL_CHOICES)),
                "requested": x.get("requested"), "host": x.get("host", ""),
                "age": _dur(time.time() - x.get("requested", time.time())),
                "baton_status": "expired" if expired else "waiting_approval",
                "needs_instruction": False, "expired": expired,
            })
    for sf in sorted(STATE_DIR.glob("*.state.json")) if STATE_DIR.exists() else []:
        try:
            q = json.loads(sf.read_text(encoding="utf-8"))
        except Exception:
            continue
        if q.get("dry_run"):
            continue
        qname = q.get("name", "")
        # A queue whose declared outputs are all really on disk is finished.
        # Its stale "waiting_approval" baton must not keep nagging the owner
        # to approve something that is already done.
        req = {}
        try:
            rf = q.get("queue_file") or ""
            if rf and Path(rf).exists():
                req = json.loads(Path(rf).read_text(encoding="utf-8"))
        except Exception:
            pass
        prog = real_progress(req)
        if prog["total"] and prog["done"]:
            continue
        for b in q.get("batons", []):
            st = b.get("status", "")
            if st not in ("waiting_approval", "waiting_owner", "failed", "stuck"):
                continue
            if not b.get("run_id") and st in ("waiting_approval", "waiting_owner"):
                continue
            key = (qname, b.get("id", ""))
            if key in seen:
                continue
            ap = b.get("approval") or {}
            cmd = ap.get("command") or ""
            if not cmd:
                on = q.get("owner_needed") or {}
                cmd = on.get("command") or ""
            if not cmd and st not in ("failed", "stuck"):
                continue
            if not cmd:
                cmd = b.get("note", "") or ""
            # The state file survives the process. If the process is gone and
            # the work is not done, this approval is dead - do not offer it.
            dead = st_pid_dead(sf)
            out.append({
                "source": "state", "file": sf.name,
                "queue": redact(qname), "baton": redact(b.get("id", "")),
                "profile": redact(b.get("profile", "")), "run_id": b.get("run_id", ""),
                "command": redact(cmd),
                "description": redact(ap.get("description", "") or b.get("note", "")),
                "choices": [] if dead else (list(APPROVAL_CHOICES) if cmd and st in ("waiting_approval", "waiting_owner") else []),
                "requested": b.get("started"), "host": q.get("host", ""),
                "age": _dur(time.time() - b.get("started", time.time())),
                "baton_status": "expired" if dead else st,
                "needs_instruction": st in ("failed", "stuck"), "expired": dead,
            })
    out.sort(key=lambda a: a.get("requested") or 0)
    return out


def _audit(row: dict) -> None:
    try:
        AUDIT_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(AUDIT_FILE, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    except Exception:
        pass


def answer_approval(filename: str, choice: str, run_id: str = "", profile: str = "",
                    queue_name: str = "", baton_name: str = "") -> tuple[int, str]:
    """Answer one pending approval. Returns (http_code, message)."""
    if choice not in APPROVAL_CHOICES:
        return 400, f"不接受的選項：{choice}"
    if "/" in filename or "\\" in filename or filename.startswith("."):
        return 400, "檔名不合法"
    f = PENDING_DIR / filename
    p = None
    if f.exists():
        try:
            p = json.loads(f.read_text(encoding="utf-8"))
        except Exception as e:
            return 400, f"讀取失敗：{redact(str(e))}"
        if p.get("kind") == "flash":
            return 400, "韌體燒錄不能在此頁處理，請到終端機執行 relay_queue.py approve"
    elif run_id:
        p = {"queue": queue_name, "baton": baton_name, "profile": profile, "run_id": run_id}
    else:
        return 404, "這個請求已經沒了（可能已被回覆或逾時）"
    profile = p.get("profile", "") or profile
    api = _api_config(profile)
    if not api:
        return 500, f"找不到 {profile} 的 API 設定"
    body = json.dumps({"choice": choice}).encode()
    import urllib.error
    import urllib.request
    req = urllib.request.Request(
        api["url"] + f"/v1/runs/{p.get('run_id', '')}/approval",
        method="POST", data=body,
        headers={"Authorization": f"Bearer {api['key']}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            status = r.status
    except urllib.error.HTTPError as e:
        code = e.code
        if code in (404, 409):
            f.unlink(missing_ok=True)
            _audit({"at": time.time(), "file": filename, "queue": p.get("queue"),
                    "baton": p.get("baton"), "profile": profile, "choice": choice,
                    "result": "already_finished"})
            return 200, "這個請求已經結束（已回覆或逾時），已清除"
        _audit({"at": time.time(), "file": filename, "queue": p.get("queue"),
                "baton": p.get("baton"), "profile": profile, "choice": choice,
                "result": f"http_{code}"})
        return 502, f"回覆失敗（HTTP {code}）"
    except Exception as e:
        _audit({"at": time.time(), "file": filename, "queue": p.get("queue"),
                "baton": p.get("baton"), "profile": profile, "choice": choice,
                "result": f"error_{type(e).__name__}"})
        return 502, f"回覆失敗：{redact(type(e).__name__)}"
    f.unlink(missing_ok=True)
    _audit({"at": time.time(), "file": filename, "queue": p.get("queue"), "baton": p.get("baton"),
            "profile": profile, "choice": choice, "http": status, "result": "ok"})
    return 200, ("已允許這一次" if choice == "once" else "已拒絕")


# ------------------------------------------------------------------ queue input / resume

def _resume_audit(row: dict) -> None:
    try:
        RESUME_LOG.parent.mkdir(parents=True, exist_ok=True)
        with open(RESUME_LOG, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    except Exception:
        pass


def queue_inputs() -> list[dict]:
    """Queues the owner can give an instruction to (anything not fully done)."""
    out = []
    if not STATE_DIR.exists():
        return out
    for sf in sorted(STATE_DIR.glob("*.state.json")):
        try:
            q = json.loads(sf.read_text(encoding="utf-8"))
        except Exception:
            continue
        if q.get("dry_run"):
            continue
        status = q.get("status", "")
        if status == "done":
            continue
        qf = q.get("queue_file") or ""
        batons = []
        for b in q.get("batons", []):
            batons.append({
                "id": redact(b.get("id", "")),
                "profile": b.get("profile", ""),
                "status": b.get("status", ""),
                "note": redact(b.get("note", "") or ""),
                "produced": len(b.get("produced") or []),
            })
        # What did this queue really achieve? The state file lies when the
        # agent died mid-flight.
        req = {}
        try:
            req = json.loads(Path(qf).read_text(encoding="utf-8"))
        except Exception:
            pass
        prog = real_progress(req)
        real_status = status
        note = ""
        if prog["total"]:
            if prog["done"]:
                real_status = "done"
            elif status == "running" and st_pid_dead(sf):
                real_status = "failed"
                note = f"程序已停止，產出缺 {prog['total'] - prog['have']} 個：" + "、".join(prog["missing"][:3])
        out.append({
            "queue": redact(q.get("name", "")),
            "status": real_status,
            "queue_file": qf,
            "runnable": bool(qf) and Path(qf).exists() and QUEUE_RE.match(q.get("name", "")) is not None,
            "batons": batons,
            "updated": q.get("updated"),
            "host": q.get("host", ""),
            "have": prog["have"],
            "total": prog["total"],
            "missing": prog["missing"],
            "note": note,
            "summary": _request_summary(req),
        })
    return out


def send_instruction(queue: str, baton: str, text: str) -> tuple[int, str]:
    """Append the owner's instruction to a baton prompt and re-run the queue."""
    import sys
    text = (text or "").strip()
    if not text:
        return 400, "請先輸入指示"
    if len(text) > MAX_INSTRUCTION:
        return 400, f"指示太長（上限 {MAX_INSTRUCTION} 字）"
    if not QUEUE_RE.match(queue or ""):
        return 400, "佇列名稱不合法"
    sf = STATE_DIR / f"{queue}.state.json"
    if not sf.exists():
        return 404, "找不到這個佇列"
    try:
        q = json.loads(sf.read_text(encoding="utf-8"))
    except Exception as e:
        return 400, f"讀取失敗：{redact(str(e))}"
    qf = q.get("queue_file") or ""
    qpath = Path(qf)
    if not qf or not qpath.exists():
        return 400, "這個佇列沒有可重跑的 request 檔"
    if q.get("status") == "running" and q.get("pid") and Path(f"/proc/{q['pid']}").exists():
        return 400, "這個佇列還在跑，先處理它的等待事項"
    stamp = time.strftime("%Y%m%d_%H%M%S")
    work = REQUESTS_DIR / f"{queue}__resume_{stamp}.json"
    try:
        rq = json.loads(qpath.read_text(encoding="utf-8"))
    except Exception as e:
        return 400, f"讀取 request 失敗：{redact(str(e))}"
    hit = False
    for b in rq.get("batons", []):
        if b.get("id") == baton:
            b["prompt"] = (b.get("prompt") or "") + "\n\n【老闆指示（來自 queue-control）】\n" + text
            hit = True
    if not hit:
        return 404, f"這個佇列裡沒有棒次 {baton}"
    work.parent.mkdir(parents=True, exist_ok=True)
    work.write_text(json.dumps(rq, ensure_ascii=False, indent=1), encoding="utf-8")
    log = STATE_DIR / f"{queue}.resume.log"
    cmd = [sys.executable, str(QUEUE_SCRIPT), "run", str(work)]
    try:
        with open(log, "a", encoding="utf-8") as fh:
            subprocess.Popen(cmd, stdout=fh, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                             cwd=str(ROOT), start_new_session=True)
    except Exception as e:
        _resume_audit({"at": time.time(), "queue": queue, "baton": baton,
                       "result": f"spawn_failed_{type(e).__name__}"})
        return 500, f"啟動失敗：{redact(type(e).__name__)}"
    _resume_audit({"at": time.time(), "queue": queue, "baton": baton, "request": str(work),
                   "log": str(log), "instruction_len": len(text), "result": "started"})
    return 200, f"已送出指示，佇列 {queue} 重新開始（log：{log.name}）"
