#!/usr/bin/env python3
"""Gate approval for G0-G6: the PM approves G0-G5 and reports to the owner; G6 and
revocation stay with the owner (Alex Chiang). Changed 2026-12-10 at the owner's request
(before that every gate was owner-only).

  PM (orgarch profile only, from its terminal tool):
       /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/gate_approve.py pm-approve <project> <G0-G5>
     Same checks as the owner path (review package, evidence files, no open items, in
     order) but never --force. Writes reviews/gate_approval_report_<Gx>_<date>.md and
     posts it to the Telegram group. 批准人 = "PM（orgarch）"; the git commit uses the
     gate-bot identity, never the owner's name. Other profiles are blocked by
     approvals.deny ('*pm-approve*') and by the HERMES_HOME check below.

Owner entry points (G0-G6, plus revoke):

Two entry points, both acting for the owner (Alex Chiang):

  1. CLI, typed by the owner in `hermes chat` as a bang command (absolute path:
     inside Hermes `~` is the profile home):
       !/home/alex_chiang/ai-electronics-ms7a37/tools/scripts/gate_approve.py show    <project> <G0-G6>
       !/home/alex_chiang/ai-electronics-ms7a37/tools/scripts/gate_approve.py approve <project> <G0-G6> [--force]
       !/home/alex_chiang/ai-electronics-ms7a37/tools/scripts/gate_approve.py status  <project>
     `approve` requires a controlling terminal (/dev/tty). Bang commands keep the
     owner's terminal; agent terminal-tool calls run in a new session without one,
     and gateway (Telegram) agents have no terminal at all.
       !/home/alex_chiang/ai-electronics-ms7a37/tools/scripts/gate_approve.py revoke  <project> <G0-G6>
     `revoke` puts that gate and every later approved gate back to 待批准.

  2. Telegram group `/gate approve|revoke <project> <Gx>` via the gate-approval plugin,
     which checks the sender's Telegram user id and calls approve() in-process
     with via="telegram".

Every approval:
  - sets 狀態=已批准, 批准人=Alex Chiang or PM（orgarch）, 批准日期=<today> on that gate's row
  - appends one JSON line to projects/<p>/logs/gate_approvals.jsonl (who, how, when,
    review package path + sha256, GATES.md sha256 after the change)
  - git-commits GATES.md and the log
  - CLI and PM approvals are announced in the Telegram group (Telegram approvals already are)

Gates must be approved in order (G1 needs G0, ...). `status` lists the gates and
flags any 已批准 row that has no matching entry in gate_approvals.jsonl.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import hmac
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import profile_names as pn  # noqa: E402  per-host profile names (host_overrides.json)

ROOT = Path(__file__).resolve().parents[2]
PROJECTS = ROOT / "projects"
OWNER = "Alex Chiang"
OWNER_EMAIL = "alex_chiang@probiz.local"
PM_NAME = f"PM（{pn.name('orgarch')}）"
BOT_NAME = "ai-electronics gate-bot"   # commits made on the PM's behalf (not the owner's name)
BOT_EMAIL = "gate-bot@ai-electronics.local"
# Inside Hermes, Path.home() is the profile home, so locate the profiles from ROOT instead.
PM_HERMES_HOME = ROOT.parent / ".hermes" / "profiles" / pn.name("orgarch")
PM_ENV = PM_HERMES_HOME / ".env"
GATES = [f"G{i}" for i in range(7)]
PM_GATES = GATES[:6]  # G0-G5; G6 (spend money) stays with the owner
PROJECT_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$")
# GATES.md columns: 關卡 | 內容 | 未批准時 | 狀態 | 批准人 | 批准日期 | AI 草稿 / 證據 | 待確認事項
COL_STATUS, COL_BY, COL_DATE, COL_EVIDENCE, COL_OPEN = 3, 4, 5, 6, 7
# What the owner is agreeing to, in one line per gate (shown by `show`).
GATE_MEANING = {
    "G0": "產品要做成什麼樣子（功能、規格、尺寸、電源、環境、成本）→ 批准後才能開始正式電路設計",
    "G1": "用哪些主要零件、電路怎麼分塊（MCU、電源、介面）→ 批准後才能畫正式原理圖",
    "G2": "原理圖本身正確（接法與 Datasheet 一致、ERC 已處理）→ 批准後才能畫正式 PCB",
    "G3": "電路板畫好了（尺寸、層數、DRC、天線與電源）→ 批准後才能輸出正式 Gerber",
    "G4": "外殼與電路板裝得起來（干涉、公差、開孔）→ 批准後才能輸出正式外殼檔",
    "G5": "製造檔彼此一致（BOM、CPL、Gerber、STL、DFM）→ 批准後才能整理正式製造包",
    "G6": "真的要花錢做（報價、數量）→ 批准後由老闆自己上傳 JLCPCB、下單、付款",
}
EVIDENCE_RE = re.compile(
    r"[A-Za-z0-9_./*\-]+\.(?:md|scad|stl|step|stp|json|jsonl|csv|txt|pdf|html?|png|jpe?g|svg"
    r"|eprj3?|zip|gbr|drl)\b")


class GateError(Exception):
    pass


def project_dir(name: str) -> Path:
    if not PROJECT_RE.match(name or "") or name == "PROJECT_TEMPLATE" or name.startswith("_"):
        raise GateError(f"專案名稱不合法：{name!r}")
    p = PROJECTS / name
    if not (p / "GATES.md").is_file():
        raise GateError(f"找不到專案或 GATES.md：{p}")
    return p


def parse_rows(text: str) -> dict[str, tuple[int, list[str]]]:
    """Return {gate: (line_index, cells)} for the G0-G6 table rows."""
    rows = {}
    for i, line in enumerate(text.splitlines()):
        m = re.match(r"^\|\s*(G[0-6])\s*\|", line)
        if m:
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) >= 8:
                rows[m.group(1)] = (i, cells)
    return rows


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def latest_review(proj: Path, gate: str) -> Path | None:
    cands = sorted((proj / "reviews").glob(f"gate_review_{gate}_*.md")) if (proj / "reviews").is_dir() else []
    return max(cands, key=lambda p: p.stat().st_mtime) if cands else None


def evidence_files(proj: Path, cell: str) -> list[tuple[str, Path | None]]:
    """Paths named in the 「AI 草稿 / 證據」 cell → [(as written, resolved file or None)].

    Accepts project-relative or absolute paths and glob patterns (e.g. part_lookup_search_*.md).
    """
    out, seen = [], set()
    prefix = str(proj) + "/"
    # Markdown bold/italic markers (`**…**`) are not glob wildcards; Python <3.12 also
    # rejects '**' inside a path component.
    cell = re.sub(r"\*{2,}", " ", cell or "")
    for raw in EVIDENCE_RE.findall(cell):
        raw = raw.strip("*")
        rel = raw[len(prefix):] if raw.startswith(prefix) else raw.lstrip("./")
        if "*" in rel:
            try:
                matches = sorted(p for p in proj.glob(rel) if p.is_file())
            except ValueError:
                matches = []
            found = [(str(m.relative_to(proj)), m) for m in matches] or [(rel, None)]
        else:
            p = proj / rel
            found = [(rel, p if p.is_file() else None)]
        for item in found:  # dedupe after glob expansion (same file named twice)
            if item[0] not in seen:
                seen.add(item[0])
                out.append(item)
    return out


def gate_info(project: str, gate: str) -> dict:
    """Everything the owner is about to approve, plus blockers."""
    gate = (gate or "").upper()
    if gate not in GATES:
        raise GateError(f"關卡要是 G0–G6：{gate!r}")
    proj = project_dir(project)
    rows = parse_rows((proj / "GATES.md").read_text(encoding="utf-8"))
    if gate not in rows:
        raise GateError(f"GATES.md 找不到 {gate} 這一列")
    cells = rows[gate][1]
    files = evidence_files(proj, cells[COL_EVIDENCE])
    rev = latest_review(proj, gate)
    open_items = cells[COL_OPEN].strip()
    blockers = []
    if rev is None:
        blockers.append(f"沒有審核包（reviews/gate_review_{gate}_*.md）")
    if not files:
        blockers.append("GATES.md「AI 草稿 / 證據」欄沒有列出任何檔案")
    missing = [w for w, p in files if p is None]
    if missing:
        blockers.append("證據檔案找不到：" + "、".join(missing))
    if open_items:
        blockers.append("「待確認事項」還沒清空")
    # 2026-12-26 (owner): a gate of a change in progress (logs/changes/CR-*) must hand in
    # its change report before it can be approved again (change_tool.report_blocker).
    try:
        import change_tool
        cb = change_tool.report_blocker(project, gate)
    except ImportError:
        # no change tool installed: only a problem if this project HAS change requests
        cb = ("找不到 change_tool.py，但專案有變更單（logs/changes/），無法檢查變更報告"
              if list((proj / "logs" / "changes").glob("CR-*.json")) else None)
    except Exception as e:  # the change rule must not silently disappear
        cb = f"變更單檢查失敗：{type(e).__name__}: {e}"
    if cb:
        blockers.append(cb)
    # 2026-12-30 (owner): G2-G4 run by themselves, so the decisions that used
    # to stop them are collected up front. G1 is not approved while the
    # shared checklist (tools/workflow/gates/predecisions.yaml) has an
    # unanswered item for this project. A broken checklist blocks too.
    try:
        _wf = str(Path(__file__).resolve().parents[1] / "workflow")   # the code, not the (sandbox) data root
        if _wf not in sys.path:
            sys.path.insert(0, _wf)
        import predecisions
        pb = predecisions.blocker(ROOT, project, gate)
    except Exception as e:
        pb = f"後段預先決定清單檢查失敗：{type(e).__name__}: {e}" if gate in ("G0", "G1") else None
    if pb:
        blockers.append(pb)
    idx = GATES.index(gate)
    if idx > 0:
        prev = GATES[idx - 1]
        if prev not in rows or rows[prev][1][COL_STATUS] != "已批准":
            blockers.append(f"前一關 {prev} 還沒批准")
    return {"proj": proj, "gate": gate, "cells": cells, "files": files, "review": rev,
            "open_items": open_items, "blockers": blockers}


def show(project: str, gate: str) -> str:
    info = gate_info(project, gate)
    g, c = info["gate"], info["cells"]
    lines = [f"{project} {g}：{c[1]}", f"批准的意思：{GATE_MEANING[g]}",
             f"目前狀態：{c[COL_STATUS] or '待批准'}", "", "這次會批准的檔案："]
    for w, p in info["files"]:
        lines.append(f"  - {w}" + (f"（sha256 {sha256(p)[:12]}）" if p else "（找不到）"))
    if not info["files"]:
        lines.append("  （沒有）")
    rev = info["review"]
    lines += ["", f"審核包：{rev.relative_to(info['proj']) if rev else '（沒有）'}",
              f"待確認事項：{info['open_items'] or '（無）'}", ""]
    if info["blockers"]:
        lines.append("⚠ 還不建議批准：")
        lines += [f"  - {b}" for b in info["blockers"]]
        lines.append("老闆確定仍要批准，指令最後加 --force（前一關沒批准不能強制）。PM 不能強制批准，請把上面的問題回報老闆。")
    else:
        lines.append(f"✓ 可以批准：@TwPaPa02_bot /gate approve {project} {g}"
                     + (f"；或由 PM 執行 gate_approve.py pm-approve {project} {g}" if g in PM_GATES else "（G6 只能由老闆批准）"))
    return "\n".join(lines)


def read_log(proj: Path) -> list[dict]:
    f = proj / "logs" / "gate_approvals.jsonl"
    if not f.exists():
        return []
    out = []
    for line in f.read_text(encoding="utf-8").splitlines():
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            pass
    return out


def status(project: str) -> str:
    proj = project_dir(project)
    rows = parse_rows((proj / "GATES.md").read_text(encoding="utf-8"))
    logged = set()
    for e in read_log(proj):
        if e.get("action") == "approve":
            logged.add(e.get("gate"))
        elif e.get("action") == "revoke":
            logged -= set(e.get("gates") or [])
    lines = [f"{project} 關卡狀態："]
    for g in GATES:
        if g not in rows:
            lines.append(f"  {g}: （GATES.md 找不到這一列）")
            continue
        _, c = rows[g]
        st = c[COL_STATUS] or "待批准"
        note = ""
        if st == "已批准" and g not in logged:
            note = "  ⚠ 沒有批准紀錄（不是用 gate_approve 批准的）"
        rev = latest_review(proj, g)
        rv = f"  審核包：{rev.relative_to(proj)}" if rev else ""
        by = f"（{c[COL_BY]} {c[COL_DATE]}）" if st == "已批准" else ""
        lines.append(f"  {g}: {st}{by}{rv}{note}")
    return "\n".join(lines)


def git_commit(paths: list[Path], message: str, as_bot: bool = False) -> str:
    name, email = (BOT_NAME, BOT_EMAIL) if as_bot else (OWNER, OWNER_EMAIL)
    env = dict(os.environ, GIT_AUTHOR_NAME=name, GIT_COMMITTER_NAME=name,
               GIT_AUTHOR_EMAIL=email, GIT_COMMITTER_EMAIL=email)
    rel = [str(p.relative_to(ROOT)) for p in paths]
    subprocess.run(["git", "-C", str(ROOT), "add", "--", *rel], check=True, env=env,
                   capture_output=True, text=True)
    r = subprocess.run(["git", "-C", str(ROOT), "commit", "-m", message, "--", *rel],
                       env=env, capture_output=True, text=True)
    if r.returncode != 0:
        return f"（git commit 失敗：{(r.stderr or r.stdout).strip()[:200]}）"
    h = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"],
                       capture_output=True, text=True).stdout.strip()
    return h


def approve(project: str, gate: str, via: str, evidence: dict | None = None,
            force: bool = False) -> str:
    """Approve one gate. via = "cli-tty" | "telegram" (owner) | "pm" | "web". Returns a human-readable result.

    Refuses while there are blockers (no review package, missing evidence files, open
    items) unless force=True (owner only). The previous gate must always be approved first.
    The PM may approve G0-G5 only, never with force, and gets a report file for the owner.

    "web" is the 8766 web GUI. 2026-12-21 (owner): it exists so that G0-G6 can be
    done from the web alone. It can only approve G6 - the gate that spends money -
    and only with a one-time confirmation code the PM handed to the owner. The same
    blockers apply as for every other channel, and there is no force.
    """
    if via not in ("cli-tty", "telegram", "pm", "web"):
        raise GateError(f"未知的批准管道：{via!r}")
    is_pm = via == "pm"
    if via == "web":
        # G6 is the owner's money. The web channel never touches G0-G5.
        if (gate or "").upper() != "G6":
            raise GateError("網頁只能批准 G6（花錢下單）；G0–G5 走 PM 管道")
        if force:
            raise GateError("網頁不能強制批准；有未解決的問題請交給老闆決定")
    if is_pm:
        if (gate or "").upper() not in PM_GATES:
            raise GateError("PM 只能批准 G0–G5；G6（花錢下單）只能由老闆批准")
        if force:
            raise GateError("PM 不能強制批准（--force）；有未解決的問題請交給老闆決定")
    approver = PM_NAME if is_pm else OWNER
    if via == "web":
        # The owner pressed the button on the page; GATES.md records that
        # it came from the web, not from a terminal.
        approver = f"{OWNER}（經 8766 網頁）"
    info = gate_info(project, gate)
    gate, proj, cells = info["gate"], info["proj"], info["cells"]
    if cells[COL_STATUS] == "已批准":
        return f"{project} {gate} 已經是「已批准」（{cells[COL_BY]} {cells[COL_DATE]}），沒有變更。"
    prev_blocker = [b for b in info["blockers"] if b.startswith("前一關")]
    if prev_blocker:
        raise GateError(f"{prev_blocker[0]}，不能先批准 {gate}（關卡要依序批准）")
    if info["blockers"] and not force:
        raise GateError("還不能批准：\n" + show(project, gate)
                        + ("\nPM 不能強制批准：請先解決上面的問題，或請老闆決定。" if is_pm else ""))

    gates_md = proj / "GATES.md"
    text = gates_md.read_text(encoding="utf-8")
    line_no = parse_rows(text)[gate][0]
    today = dt.date.today().isoformat()
    cells[COL_STATUS], cells[COL_BY], cells[COL_DATE] = "已批准", approver, today
    lines = text.splitlines()
    lines[line_no] = "| " + " | ".join(cells) + " |"
    gates_md.write_text("\n".join(lines) + ("\n" if text.endswith("\n") else ""), encoding="utf-8")

    rev = info["review"]
    entry = {
        "time": dt.datetime.now().isoformat(timespec="seconds"),
        "action": "approve", "project": project, "gate": gate, "by": approver, "via": via,
        "forced": bool(info["blockers"]), "blockers": info["blockers"],
        "review": str(rev.relative_to(proj)) if rev else None,
        "review_sha256": sha256(rev) if rev else None,
        "evidence": [{"path": w, "sha256": sha256(p) if p else None} for w, p in info["files"]],
        "open_items": info["open_items"],
        "gates_sha256_after": sha256(gates_md),
    }
    entry.update({k: v for k, v in (evidence or {}).items()
                  if k.startswith("telegram_") or k.startswith("web_")})
    to_commit = [gates_md]
    report = None
    if is_pm:
        report = write_pm_report(project, proj, gate, cells, entry, today)
        entry["report"] = str(report.relative_to(proj))
        entry["report_sha256"] = sha256(report)
        to_commit.append(report)
    log = proj / "logs" / "gate_approvals.jsonl"
    log.parent.mkdir(exist_ok=True)
    with log.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    to_commit.append(log)

    who = "PM" if is_pm else "owner"
    commit = git_commit(to_commit, f"{project}: {gate} approved by {who} ({via})", as_bot=is_pm)
    files = "、".join(e["path"] for e in entry["evidence"]) or "（無）"
    channel = {"cli-tty": "指令列", "telegram": "Telegram", "pm": "PM", "web": "8766 網頁"}[via]
    msg = (f"✅ {project} {gate} 已批准（{approver}，{today}，管道：{channel}）\n"
           f"批准的檔案：{files}\n審核包：{entry['review'] or '（沒有審核包）'}\n"
           + (f"⚠ 強制批准，當時未解決：{'；'.join(info['blockers'])}\n" if entry["forced"] else "")
           + (f"給老闆的報告：{entry['report']}\n老闆不同意可撤銷：@TwPaPa02_bot /gate revoke {project} {gate}\n"
              if is_pm else "")
           + f"commit：{commit}")
    return msg


def write_pm_report(project: str, proj: Path, gate: str, cells: list[str], entry: dict,
                    today: str) -> Path:
    """One-page report for the owner about a PM approval. Never overwrites."""
    d = proj / "reviews"
    d.mkdir(exist_ok=True)
    base = f"gate_approval_report_{gate}_{today.replace('-', '')}"
    f, n = d / f"{base}.md", 2
    while f.exists():
        f, n = d / f"{base}_{n}.md", n + 1
    ev = "\n".join(f"| {e['path']} | `{(e['sha256'] or '找不到')[:16]}` |" for e in entry["evidence"]) or "| （無） | |"
    f.write_text(
        f"# PM 關卡批准報告：{project} {gate}\n\n"
        f"- 批准人：{PM_NAME}（老闆授權 PM 批准 G0–G5，2026-12-10）\n"
        f"- 時間：{entry['time']}\n"
        f"- 關卡：{gate} {cells[1]}\n"
        f"- 批准的意思：{GATE_MEANING[gate]}\n"
        f"- 審核包：{entry['review']}（sha256 `{(entry['review_sha256'] or '')[:16]}`）\n"
        f"- 檢查結果：審核包存在、證據檔案齊全、待確認事項已清空、前一關已批准（未強制）\n\n"
        f"## 批准的檔案（批准當下的雜湊值）\n\n| 檔案 | sha256 |\n|---|---|\n{ev}\n\n"
        f"## 老闆不同意時\n\n"
        f"- 群組：`@TwPaPa02_bot /gate revoke {project} {gate}`\n"
        f"- hermes chat：`!{ROOT}/tools/scripts/gate_approve.py revoke {project} {gate}`\n"
        f"- 撤銷會把 {gate} 和之後所有已批准的關卡改回「待批准」，並記錄在 logs/gate_approvals.jsonl。\n",
        encoding="utf-8")
    return f


def revoke(project: str, gate: str, via: str, evidence: dict | None = None) -> str:
    """Owner only: put <gate> and every later approved gate back to 待批准."""
    # "web" is the owner's own channel: the 8766 service checks the
    # shared secret before it gets here, and the page is behind the
    # owner's own login. Revoking is the owner's action, so the web
    # channel may do it - the PM may not.
    if via not in ("cli-tty", "telegram", "web"):
        raise GateError("只有老闆能撤銷批准")
    gate = (gate or "").upper()
    if gate not in GATES:
        raise GateError(f"關卡要是 G0–G6：{gate!r}")
    proj = project_dir(project)
    gates_md = proj / "GATES.md"
    text = gates_md.read_text(encoding="utf-8")
    rows = parse_rows(text)
    if gate not in rows or rows[gate][1][COL_STATUS] != "已批准":
        return f"{project} {gate} 不是「已批准」，沒有變更。"
    lines = text.splitlines()
    reverted = []
    for g in GATES[GATES.index(gate):]:
        if g in rows and rows[g][1][COL_STATUS] == "已批准":
            i, cells = rows[g]
            reverted.append({"gate": g, "was_by": cells[COL_BY], "was_date": cells[COL_DATE]})
            cells[COL_STATUS], cells[COL_BY], cells[COL_DATE] = "待批准", "", ""
            lines[i] = "| " + " | ".join(cells) + " |"
    gates_md.write_text("\n".join(lines) + ("\n" if text.endswith("\n") else ""), encoding="utf-8")
    entry = {"time": dt.datetime.now().isoformat(timespec="seconds"), "action": "revoke",
             "project": project, "gate": gate, "gates": [r["gate"] for r in reverted],
             "reverted": reverted, "by": OWNER, "via": via, "gates_sha256_after": sha256(gates_md)}
    entry.update({k: v for k, v in (evidence or {}).items()
                  if k.startswith("telegram_") or k.startswith("web_")})
    log = proj / "logs" / "gate_approvals.jsonl"
    log.parent.mkdir(exist_ok=True)
    # 2026-12-26: which change request (logs/changes/CR-*) this revoke belongs to
    change_id = (evidence or {}).get("web_change") or (evidence or {}).get("change")
    if change_id:
        entry["change"] = change_id
    with log.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    commit = git_commit([gates_md, log], f"{project}: {gate} approval revoked by owner ({via})"
                        + (f" for {change_id}" if change_id else ""))
    return (f"↩️ {project} 已撤銷批准：{'、'.join(entry['gates'])} 改回「待批准」（{OWNER}）"
            + (f"（變更單 {change_id}）" if change_id else "") + f"\ncommit：{commit}")


def notify_group(text: str) -> str:
    """Post to the PM bot's home channel (used for CLI approvals). Never prints the token."""
    env = {}
    if PM_ENV.exists():
        for line in PM_ENV.read_text(encoding="utf-8").splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                k, v = line.split("=", 1)
                env[k.strip()] = v.strip().strip('"').strip("'")
    token, chat = env.get("TELEGRAM_BOT_TOKEN"), env.get("TELEGRAM_HOME_CHANNEL")
    if not token or not chat:
        return "（沒有 Telegram 設定，未通知群組）"
    data = {"chat_id": chat, "text": text}
    # forum "General" topic is thread 1 on incoming messages, but sendMessage rejects it
    # ("message thread not found"); omitting the thread posts to General
    if env.get("TELEGRAM_HOME_CHANNEL_THREAD_ID") not in (None, "", "1"):
        data["message_thread_id"] = env["TELEGRAM_HOME_CHANNEL_THREAD_ID"]
    try:
        req = urllib.request.Request(f"https://api.telegram.org/bot{token}/sendMessage",
                                     data=urllib.parse.urlencode(data).encode())
        with urllib.request.urlopen(req, timeout=15) as r:
            return "（已通知群組）" if r.status == 200 else f"（通知群組失敗：HTTP {r.status}）"
    except urllib.error.HTTPError as e:  # Telegram's own reason; never the URL (contains the token)
        try:
            why = json.loads(e.read().decode("utf-8", "replace")).get("description", "")
        except Exception:
            why = ""
        return f"（通知群組失敗：HTTP {e.code} {why}）".replace(token, "***")
    except Exception as e:  # do not leak the URL (contains the token)
        return f"（通知群組失敗：{type(e).__name__}）"


def require_pm() -> None:
    """pm-approve must run inside the PM (orgarch) Hermes profile."""
    home = os.environ.get("HERMES_HOME", "")
    try:
        ok = bool(home) and Path(home).resolve() == PM_HERMES_HOME.resolve()
    except OSError:
        ok = False
    if not ok:
        raise GateError(f"pm-approve 只能由 {PM_NAME} 執行，已拒絕。")


# ------------------------------------------------------------------ web channel
#
# 2026-12-21 (owner): G0-G6 must be doable from the web GUI alone. G0-G5
# already are (the queue's own PM baton approves them). G6 is the gate
# that spends the owner's money, so the owner decided that the web
# approval of G6 needs a one-time confirmation code the PM hands over.
#
# The code lives next to the queue state, stores only its hash, expires
# after an hour and is burned once it is used.
#
# The 8766 service proves it is the caller with a shared secret, so
# simply finding this script is not enough to approve anything.

WEB_SECRET_ENV = "ORGARCH_WEB_GATE_SECRET"
WEB_STATE_DIR = ROOT / "logs" / "queue"


def _web_secret() -> str:
    return (os.environ.get(WEB_SECRET_ENV) or "").strip()


def web_secret_ok(secret: str) -> bool:
    want = _web_secret()
    if not want or not secret:
        return False
    return hmac.compare_digest(str(secret).strip(), want)


def web_generate_code(project: str, gate: str, issued_via: str = "") -> dict:
    """Make the one-time code for a G6 web approval (caller already checked).

    2026-12-29 (owner): a project that has not reached G5 must not get a G6
    code - it cannot be used, and an unused code made the page show the G6
    box. G5 has to be approved and G6 not yet approved."""
    import gate_web
    if (gate or "").upper() == "G6":
        rows = parse_rows((project_dir(project) / "GATES.md").read_text(encoding="utf-8"))
        g5 = rows.get("G5", (0, [""] * 8))[1][COL_STATUS]
        g6 = rows.get("G6", (0, [""] * 8))[1][COL_STATUS]
        if g6 == "已批准":
            raise GateError(f"{project} 的 G6 已經批准了，不需要確認碼")
        if g5 != "已批准":
            raise GateError(f"{project} 的 G5 還沒批准（現在是「{g5 or '未知'}」），還不到 G6，不產生 G6 確認碼")
    try:
        return gate_web.generate_code(WEB_STATE_DIR, project, gate, issued_via=issued_via)
    except ValueError as e:
        raise GateError(str(e))


def code_issuer() -> str:
    """Who is asking for a G6 code. 2026-12-28 (owner, option a): the web page
    only TAKES the code; the code is made in the owner's CLI (his own terminal,
    or Kiro's CLI working for him) or by the PM (Telegram /gate code).

    Every Hermes agent runs its commands with HERMES_HOME set to its profile
    (hermes-agent tools/environments/local.py), so "no HERMES_HOME" means the
    owner's own shell. Any other agent is refused."""
    home = (os.environ.get("HERMES_HOME") or "").strip()
    if not home:
        return "owner-cli"
    try:
        if Path(home).resolve() == PM_HERMES_HOME.resolve():
            return "pm"
    except OSError:
        pass
    raise GateError("G6 確認碼只能在老闆的終端機（含 Kiro CLI）或由 PM（Telegram /gate code）產生，"
                    "其他角色不能產生。")


def web_approve(project: str, gate: str, code: str, secret: str) -> str:
    """8766 side: check the one-time code, then approve G6."""
    import gate_web
    # The G6-only rule comes first: a request for G0-G5 must be refused
    # for the reason that matters, not because a code is missing.
    if (gate or "").upper() != "G6":
        raise GateError("網頁只能批准 G6（花錢下單）；G0–G5 走 PM 管道")
    ok, why = gate_web.check_code(WEB_STATE_DIR, project, gate, code)
    if not ok:
        raise GateError(why)
    try:
        msg = approve(project, gate, via="web", evidence={
            "web_channel": "8766", "web_code_used": True,
            "web_secret_ok": True})
    except GateError:
        raise
    # The code is burned only after the approval actually went through,
    # so a failed approval can be retried with the same code.
    gate_web.consume_code(WEB_STATE_DIR, project, gate, "8766 web")
    return msg


def require_tty() -> None:
    try:
        fd = os.open("/dev/tty", os.O_RDWR)
        os.close(fd)
    except OSError:
        raise GateError("批准必須由老闆在終端機親自執行（在 hermes chat 用 ! 開頭輸入，"
                        "或在群組用 @TwPaPa02_bot /gate）。這個執行環境沒有終端機，已拒絕。")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="G0-G6 approval (PM: G0-G5, owner: G0-G6 + revoke)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("approve")
    a.add_argument("project")
    a.add_argument("gate")
    a.add_argument("--force", action="store_true", help="approve despite blockers (not out of order)")
    pa = sub.add_parser("pm-approve")
    pa.add_argument("project")
    pa.add_argument("gate")
    r = sub.add_parser("revoke")
    r.add_argument("project")
    r.add_argument("gate")
    r.add_argument("--change", default="", help="change request id (CR-nnn) this revoke belongs to")
    w = sub.add_parser("show")
    w.add_argument("project")
    w.add_argument("gate")
    s = sub.add_parser("status")
    s.add_argument("project")
    wc = sub.add_parser("web-code", help="make a one-time confirmation code for a G6 web approval")
    wc.add_argument("project")
    wc.add_argument("gate")
    wa = sub.add_parser("web-approve", help="approve G6 from the 8766 web GUI")
    wa.add_argument("project")
    wa.add_argument("gate")
    wa.add_argument("--code", required=True, help="the one-time confirmation code")
    wa.add_argument("--secret", required=True, help="shared secret of the 8766 service")
    wr = sub.add_parser("web-revoke", help="revoke a gate approval from the 8766 web GUI")
    wr.add_argument("project")
    wr.add_argument("gate")
    wr.add_argument("--secret", required=True, help="shared secret of the 8766 service")
    args = ap.parse_args(argv)
    try:
        if args.cmd == "status":
            print(status(args.project))
            return 0
        if args.cmd == "show":
            print(show(args.project, args.gate))
            return 0
        if args.cmd == "pm-approve":
            require_pm()
            msg = approve(args.project, args.gate, via="pm")
            print(msg)
            print(notify_group(msg))
            return 0
        if args.cmd == "web-code":
            via = code_issuer()
            res = web_generate_code(args.project, args.gate, issued_via=via)
            mins = res["expires_in"] // 60
            print(f"{args.project} {args.gate.upper()} 一次性確認碼（{mins} 分鐘內有效、用一次就失效；"
                  f"到 8766 網頁的 G6 區輸入）：")
            print(res["code"])          # last line = the code (callers read it from here)
            return 0
        if args.cmd == "web-approve":
            # The web channel is not a terminal: the 8766 service calls it.
            # The shared secret is what proves the caller is that service
            # and not somebody who found the script.
            if not web_secret_ok(args.secret):
                raise GateError("web 通道的共享密鑰不對，這不是 8766 服務發出的請求")
            res = web_approve(args.project, args.gate, args.code, args.secret)
            print(res)
            return 0
        if args.cmd == "web-revoke":
            # Revoking is the owner's own action and undoes an approval,
            # so it needs no confirmation code - but it does need the
            # 8766 service's secret, the same as the approval does.
            if not web_secret_ok(args.secret):
                raise GateError("web 通道的共享密鑰不對，這不是 8766 服務發出的請求")
            msg = revoke(args.project, args.gate, via="web",
                         evidence={"web_channel": "8766", "web_secret_ok": True})
            print(msg)
            return 0
        require_tty()
        if args.cmd == "revoke":
            msg = revoke(args.project, args.gate, via="cli-tty",
                         evidence={"change": args.change} if args.change else None)
            print(msg)
            if msg.startswith("↩️"):
                print(notify_group(msg))
            return 0
        msg = approve(args.project, args.gate, via="cli-tty", force=args.force)
        print(msg)
        if msg.startswith("✅"):
            print(notify_group(msg))
        return 0
    except GateError as e:
        print(f"❌ {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
