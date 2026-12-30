"""G2-G4 run by themselves (Redmine #164, 2026-12-30).

Owner: "G0~G1收集足夠資料，G2~G4要可以自動完成各自的關卡，不需要 下一步 or
繼續 回應PM". Decisions (Redmine #164 journal 1052):
  1.a  a new question mid-gate stops and asks the owner (the runner already
       does this: review "ask" -> waiting_answer; a web answer resumes it).
  2.b  after MAX_RETURNS returns the PM writes a fix and the gate gets one
       more attempt by itself; only when that fails does it stop.
  3    the decisions that used to stop G2-G4 are asked in G0-G1
       (predecisions.py; G1 cannot be approved before they are answered).
  4    always on, no switch.

tick() is called every minute by the watchdog (chain_advance.py) and on
the web page's status refresh. It does two things, for every project:

  auto_start  G1/G2/G3 approved -> start G2/G3/G4 (once per approval of the
              previous gate). G5 and G6 are never started here.
  pm_fix      a G2-G4 queue that stopped with waiting_owner gets a PM fix
              round: a PM baton writes logs/pm_fixes/<gate>_<n>.md, then the
              gate is reopened with attempt = MAX_RETURNS (one more try)
              and started again with the fix in every prompt.

Nothing here touches GATES.md, DECISIONS.md or the runner. Everything
goes through queue_core (start_gate, run_queue, reopen) and every action
is written to the approvals audit log.
"""
from __future__ import annotations

import fcntl
import hashlib
import json
import re
import time
from pathlib import Path

import queue_core as qc

AUTO_GATES = ("G2", "G3", "G4")
PM_FIX_ROUNDS = 1           # one automatic PM fix round per gate (owner, 2.b)
FIX_MIN_BYTES = 200         # a fix file shorter than this is not a fix
FIX_START_GRACE = 900       # seconds a started PM fix queue may take to write its state
STOP_STATES = ("exhausted", "fix_failed", "needs_owner", "cannot_reopen", "start_failed")
STOP_TEXT = {
    "exhausted": "PM 修正後的第 3 次仍未通過，停下等老闆",
    "fix_failed": "PM 修正指示那一棒沒有完成，停下等老闆",
    "needs_owner": "PM 判斷這次退回需要老闆裁示，停下等老闆",
    "cannot_reopen": "退回紀錄不是可修正的 QA／PM 退回（例如 QA 報告無效），停下等老闆",
    "start_failed": "PM 修正後重新啟動失敗，停下等老闆",
}


# ------------------------------------------------------------------ helpers

def _projects() -> list[str]:
    base = qc.ROOT / "projects"
    if not base.is_dir():
        return []
    return sorted(p.name for p in base.iterdir()
                  if p.is_dir() and not p.name.startswith(("_", ".")) and p.name != "PROJECT_TEMPLATE"
                  and (p / "GATES.md").is_file() and qc.QUEUE_RE.match(p.name))


def _gate_cells(project: str) -> dict[str, list[str]]:
    """GATES.md rows with all cells (read_gate_rows drops the approval date)."""
    out = {}
    try:
        text = (qc.ROOT / "projects" / project / "GATES.md").read_text(encoding="utf-8")
    except Exception:
        return out
    for line in text.splitlines():
        if re.match(r"^\|\s*G[0-6]\s*\|", line):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) >= 8:
                out[cells[0]] = cells
    return out


def _approved(cells: dict, gate: str) -> bool:
    return gate in cells and cells[gate][3] == "已批准"


def _state(name: str) -> dict | None:
    sf = qc.state_path(name)
    if not sf.exists():
        return None
    try:
        return json.loads(sf.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _running(st: dict | None) -> bool:
    return bool(st) and st.get("status") == "running" and qc._alive(st.get("pid"))


def _marker_dir() -> Path:
    return qc.STATE_DIR / "auto"


def _audit(row: dict) -> None:
    qc._audit(dict({"at": time.time(), "source": "gate_auto"}, **row))


# --------------------------------------------------------------- auto start

def _start_key(cells: dict, prev: str) -> str:
    """One key per approval of the previous gate (status, approver, date)."""
    raw = "|".join(cells[prev][3:6])
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:12]


def auto_start(project: str) -> list[str]:
    cells = _gate_cells(project)
    out = []
    for gate in AUTO_GATES:
        prev = qc.GATE_TABLE_ORDER[qc.GATE_TABLE_ORDER.index(gate) - 1]
        if not _approved(cells, prev) or _approved(cells, gate) or gate not in cells:
            continue
        name = qc.gate_request_name(project, gate)
        st = _state(name)
        # A run that is going, stopped for an answer, or waiting for the
        # owner is not started again here. Only "never ran" and "done" are.
        if st is not None and st.get("status") not in ("done",):
            continue
        key = _start_key(cells, prev)
        marker = _marker_dir() / f"{name}.started.json"
        try:
            old = json.loads(marker.read_text(encoding="utf-8"))
        except Exception:
            old = {}
        if old.get("key") == key:
            continue  # already started once for this approval of the previous gate
        msg = qc.start_gate(project, gate)
        marker.parent.mkdir(parents=True, exist_ok=True)
        marker.write_text(json.dumps({"project": project, "gate": gate, "key": key, "at": time.time(),
                                      "prev": prev, "message": msg[:500], "ok": not msg.startswith("❌")},
                                     ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        _audit({"project": project, "gate": gate, "action": "auto_start", "queue": name,
                "result": "failed" if msg.startswith("❌") else "started", "message": msg[:300]})
        out.append(f"🤖 {project} {prev} 已批准 → 自動啟動 {gate}：{msg}")
    return out


# ------------------------------------------------------------------ PM fix

def _fix_request_name(project: str, gate: str, n: int) -> str:
    return f"pmfix-{project}-{gate}-{n}".lower()


def _fix_file_rel(project: str, gate: str, n: int) -> str:
    return f"projects/{project}/logs/pm_fixes/{gate}_{n}.md"


def _last_fail(st: dict) -> dict | None:
    revs = (st.get("stage") or {}).get("reviews") or []
    return next((r for r in reversed(revs) if r.get("result") == "fail"), None)


def _reopenable(st: dict) -> bool:
    """Same rule as queue_core.reopen_gate_for_another_fix_round()."""
    if st.get("status") != "waiting_owner":
        return False
    last = _last_fail(st)
    if not last:
        return False
    phase = (st.get("stage") or {}).get("phase")
    by_qa = last.get("by") == "QA"
    return (phase == "qa" and by_qa) or (phase == "review" and not by_qa)


def _fix_prompt(project: str, gate: str, name: str, st: dict, fix_rel: str) -> str:
    req = {}
    try:
        req = json.loads((qc.REQUESTS_DIR / f"{name}.json").read_text(encoding="utf-8"))
    except Exception:
        pass
    stage = next((s for s in (req.get("stages") or []) if s.get("gate") == gate), {})
    produces = stage.get("produces") or []
    revs = [r for r in ((st.get("stage") or {}).get("reviews") or []) if r.get("result") == "fail"]
    meaning, owner = qc.GATE_TABLE[gate]
    lines = [
        f"你是 PM。專案 {project} 的 {gate}（{meaning}）已經被退回 {qc.MAX_RETURNS} 次仍未通過，"
        f"負責角色是 {owner}。老闆的規則（2026-12-30）：退回次數用盡時，由 PM 寫一份修正指示，"
        "關卡會自動再跑最後一次；那一次還不過才停下來等老闆。",
        "",
        "【你要產出（完整絕對路徑，缺一就算失敗；直接用 write_file 寫）】",
        f"- {qc.ROOT / fix_rel}",
        "",
        "【這份修正指示的格式】",
        "第 1 行必須是下面兩句之一（照抄）：",
        "  結論：可以自行修正",
        "  結論：需要老闆裁示",
        "- 「需要老闆裁示」只用在：退回的原因是一個只有老闆能決定的事（規格、取捨、花錢），"
        "而且後段預先決定清單與 DECISIONS.md 都沒有答案。這時寫出題目、選項與你的建議，"
        "關卡會停下來等老闆，不會自動重跑。",
        "- 「可以自行修正」時，對每一條退回理由寫一節：",
        "  1. 退回理由（原文）",
        "  2. 根本原因（為什麼前兩次都沒改好；引用檔案完整路徑與行號）",
        "  3. 要改哪個檔、哪一節、改成什麼（具體到負責角色照做就能改完）",
        "  4. 怎麼驗收（QA 會照這條檢查）",
        "- 某條理由的前提若是錯的（你查證過），寫明證據（檔案路徑＋行號），並寫「此條不需修改」。",
        "",
        "【退回紀錄（由舊到新）】",
    ]
    for r in revs[-4:]:
        who = "QA" if r.get("by") == "QA" else "PM"
        lines.append(f"- {who} 第 {r.get('n')} 次：" + ("；".join(str(x) for x in r.get("reasons") or []) or "（沒有理由）"))
        if r.get("report"):
            lines.append(f"  報告：{r['report']}")
    lines += ["", "【本關交付物】"] + [f"- {qc.ROOT / p}" for p in produces] + [
        "",
        f"【必讀】專案決策紀錄 {qc.ROOT / 'projects' / project / 'DECISIONS.md'}；"
        f"本關計畫 {qc.ROOT / 'projects' / project / 'logs' / 'dispatch' / f'queue_{name}_{gate}_plan.md'}",
        "",
        "【限制】",
        "- 這一棒只寫上面那一份修正指示，不要改交付物（那是負責角色的工作）。",
        "- 不要改 DECISIONS.md、GATES.md；不要執行 gate_approve.py；不要啟動任何佇列。",
        "- 不要把 PM 的建議寫成老闆的答案。",
    ]
    return "\n".join(lines) + "\n" + qc.pdec.prompt_text(qc.ROOT, project, gate)


def _fix_verdict(fix_rel: str) -> str | None:
    """'fix', 'owner', or None when the file is missing or too short."""
    p = qc.ROOT / fix_rel
    try:
        text = p.read_text(encoding="utf-8")
    except Exception:
        return None
    if len(text.encode("utf-8")) < FIX_MIN_BYTES:
        return None
    first = next((ln.strip() for ln in text.splitlines() if ln.strip()), "")
    if "需要老闆裁示" in first:
        return "owner"
    return "fix"


def pm_fix(project: str) -> list[str]:
    cells = _gate_cells(project)
    out = []
    for gate in AUTO_GATES:
        if gate not in cells or _approved(cells, gate):
            continue
        name = qc.gate_request_name(project, gate)
        st = _state(name)
        if not st:
            continue
        rec = qc.pm_fix_record(project, gate)
        rounds = rec["rounds"]
        cur = rounds[-1] if rounds else None
        status = (cur or {}).get("status")

        def stop(new_status: str, why: str = ""):
            cur["status"] = new_status
            cur["stopped_at"] = time.time()
            if why:
                cur["why"] = why[:500]
            qc.save_pm_fix_record(project, gate, rec)
            _audit({"project": project, "gate": gate, "action": "pm_fix_stop", "queue": name,
                    "round": cur.get("n"), "result": new_status, "why": why[:300]})
            out.append(f"⛔ {project} {gate}：{STOP_TEXT.get(new_status, new_status)}" + (f"（{why}）" if why else ""))

        if status == "writing":
            fst = _state(cur["request"])
            if fst is None:
                if time.time() - float(cur.get("at") or 0) > FIX_START_GRACE:
                    stop("fix_failed", "PM 修正棒一直沒有開始")
                continue
            fstat = fst.get("status")
            if fstat == "running":
                if not _running(fst):
                    stop("fix_failed", "PM 修正棒的程序已經不在了")
                continue
            if fstat not in ("done", "failed", "stopped", "waiting_owner"):
                continue  # e.g. waiting for a command approval: the owner sees it on the page
            verdict = _fix_verdict(cur["file"])
            if fstat != "done" or verdict is None:
                stop("fix_failed", f"PM 修正棒狀態 {fstat}，修正檔"
                                   + ("沒寫出來" if verdict is None else "已寫出"))
                continue
            if verdict == "owner":
                stop("needs_owner", f"見 {cur['file']}")
                continue
            # the 3rd attempt: one more try, with the fix in every prompt
            cur["status"] = "applied"
            cur["applied_at"] = time.time()
            qc.save_pm_fix_record(project, gate, rec)
            reopened = qc.reopen_gate_for_another_fix_round(name, attempt=qc.MAX_RETURNS)
            msg = qc.start_gate(project, gate)
            if not reopened or msg.startswith("❌"):
                stop("start_failed", (msg if msg.startswith("❌") else "退回階段重設失敗")[:300])
                continue
            _audit({"project": project, "gate": gate, "action": "pm_fix_apply", "queue": name,
                    "round": cur["n"], "file": cur["file"], "result": "started", "message": msg[:300]})
            out.append(f"🔧 {project} {gate}：PM 修正指示已寫好（{cur['file']}），自動跑第 3 次\n{msg}")
            continue

        if st.get("status") != "waiting_owner":
            continue
        if status == "applied":
            # the 3rd attempt ran and stopped again
            stop("exhausted")
            continue
        if status in STOP_STATES:
            continue  # already reported; the owner takes it from here
        if len(rounds) >= PM_FIX_ROUNDS:
            continue
        n = len(rounds) + 1
        rid = _fix_request_name(project, gate, n)
        fix_rel = _fix_file_rel(project, gate, n)
        cur = {"n": n, "status": "writing", "request": rid, "file": fix_rel, "at": time.time()}
        rounds.append(cur)
        if not _reopenable(st):
            stop("cannot_reopen")
            continue
        req = {"name": rid, "project": project,
               "summary": f"{gate} 退回 {qc.MAX_RETURNS} 次仍未通過：PM 寫修正指示（第 {n} 輪），之後自動跑最後一次",
               "batons": [{"id": "pm-fix-1", "profile": qc.pn.name("orgarch"),
                           "prompt": _fix_prompt(project, gate, name, st, fix_rel),
                           "needs": [], "produces": [fix_rel]}]}
        qc.REQUESTS_DIR.mkdir(parents=True, exist_ok=True)
        (qc.REQUESTS_DIR / f"{rid}.json").write_text(json.dumps(req, ensure_ascii=False, indent=1) + "\n",
                                                     encoding="utf-8")
        qc.save_pm_fix_record(project, gate, rec)
        msg = qc.run_queue(rid)
        if msg.startswith("❌"):
            stop("fix_failed", msg[:300])
            continue
        _audit({"project": project, "gate": gate, "action": "pm_fix_request", "queue": rid,
                "round": n, "result": "started"})
        out.append(f"📝 {project} {gate}：退回 {qc.MAX_RETURNS} 次仍未通過，PM 正在寫修正指示（{rid}）\n{msg}")
    return out


# -------------------------------------------------------------------- tick

def tick() -> list[str]:
    """One pass over every project. Never raises; a second caller at the
    same time (watchdog + web page) does nothing."""
    out: list[str] = []
    lock = qc.STATE_DIR / ".gate_auto.lock"
    try:
        lock.parent.mkdir(parents=True, exist_ok=True)
        fh = open(lock, "w")
    except Exception as e:
        return [f"gate_auto: 無法建立鎖檔：{type(e).__name__}"]
    try:
        try:
            fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            return []
        for p in _projects():
            for fn in (pm_fix, auto_start):
                try:
                    out += fn(p)
                except Exception as e:
                    out.append(f"gate_auto {fn.__name__} {p} 失敗：{type(e).__name__}: {e}")
    finally:
        fh.close()
    return out


# --------------------------------------------------------------- attention

def attention() -> list[dict]:
    """What the owner has to act on, for the web page's 待辦 list."""
    items = []
    for p in _projects():
        cells = _gate_cells(p)
        if not _approved(cells, "G1"):
            try:
                v = qc.pdec.view(qc.ROOT, p)
            except Exception:
                v = {"ok": False, "message": "讀取失敗"}
            if not v.get("ok"):
                items.append({"kind": "problem", "project": p, "text": f"{p} 後段預先決定清單讀取失敗",
                              "detail": v.get("message", "")})
            elif v.get("missing_g0") and not _approved(cells, "G0"):
                # 2026-12-30 (owner): G0 asks what the product is BEFORE it starts
                items.append({"kind": "pending", "project": p,
                              "text": f"{p} 產品需求還有 {v['missing_g0']}／{v['total_g0']} 題沒答（啟動 G0 前要答完：用途、功能、CPU…）",
                              "detail": "請到「關卡」頁的「後段預先決定清單」先填「產品需求」那一組"})
            elif v["missing"]:
                items.append({"kind": "pending", "project": p,
                              "text": f"{p} 後段預先決定清單還有 {v['missing']}／{v['total']} 題沒答（G1 批准前要答完，G2–G4 才能自動跑完）",
                              "detail": "請到「關卡」頁的「後段預先決定清單」填寫"})
        for gate in AUTO_GATES:
            if _approved(cells, gate):
                continue
            rounds = qc.pm_fix_record(p, gate).get("rounds") or []
            cur = rounds[-1] if rounds else {}
            if cur.get("status") in STOP_STATES:
                items.append({"kind": "problem", "project": p, "text": f"{p} {gate}：{STOP_TEXT[cur['status']]}",
                              "detail": (cur.get("why") or "") + (f"\nPM 修正指示：{cur['file']}" if cur.get("file") else "")})
            m = _marker_dir() / f"{qc.gate_request_name(p, gate)}.started.json"
            try:
                mk = json.loads(m.read_text(encoding="utf-8"))
            except Exception:
                mk = {}
            if mk and not mk.get("ok"):
                items.append({"kind": "problem", "project": p, "text": f"{p} {gate} 自動啟動失敗，請在「關卡」頁按啟動",
                              "detail": mk.get("message", "")})
    return items


# ------------------------------------------------------------- web answers

def save_answers_web(project: str, given) -> tuple[int, str]:
    """The owner saved checklist answers on the page.

    When that completes the checklist and G1's queue already stopped at the
    approve step (gate_approve.py refused because of the checklist), the
    queue is started again so the PM can approve G1 - the owner's save is
    the action that asked for it.
    """
    project = (project or "").strip()
    if not qc.QUEUE_RE.match(project) or not (qc.ROOT / "projects" / project / "GATES.md").is_file():
        return 404, "找不到這個專案"
    if not isinstance(given, dict) or len(given) > 200:
        return 400, "答案格式錯誤"
    code, msg = qc.pdec.save(qc.ROOT, project, {str(k): v for k, v in given.items()})
    if code != 200:
        return code, msg
    _audit({"project": project, "action": "predecisions_save", "result": "saved", "message": msg})
    try:
        left = qc.pdec.missing(qc.ROOT, project)
    except Exception:
        left = [None]
    if left or _approved(_gate_cells(project), "G1"):
        return code, msg
    name = qc.gate_request_name(project, "G1")
    st = _state(name) or {}
    if st.get("status") == "failed" and (st.get("stage") or {}).get("phase") == "approve":
        out = qc.run_queue(name)
        _audit({"project": project, "gate": "G1", "action": "resume_g1_approve", "queue": name,
                "result": "failed" if out.startswith("❌") else "started"})
        msg += "；G1 之前卡在批准這一步，已重新交給 PM 批准\n" + out
    return code, msg
