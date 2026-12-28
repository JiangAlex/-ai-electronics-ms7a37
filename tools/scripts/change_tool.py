#!/usr/bin/env python3
"""Change requests (變更單) for gates that are already approved.

2026-12-26 (owner). Design: docs/change_flow_design_v0.1_20261226.md.

When a later gate finds that an earlier, already approved gate has to change,
the rule is: go back to the gate where the problem is, and approve every gate
after it again, in order - but the later gates only verify what the change can
affect. A change request (CR) records why, what, from which gate, the impact
type, and what each later gate has to verify.

    projects/<p>/logs/changes/CR-<nnn>_<YYYYMMDD>.json   (+ same-name .md for the owner)

Life cycle:  draft --(owner, 8766 web)--> in_progress --(PM: close)--> closed
             draft --(owner, 8766 web)--> rejected

Commands:
  new       PM drafts a CR (baseline hashes are filled from logs/gate_approvals.jsonl)
  show      print one CR
  list      list the CRs of a project
  web-approve / web-reject
            owner only, from the 8766 web GUI (shared secret, same as gate_approve.py):
            approve = write a DECISIONS.md row + snapshot backup + revoke the start
            gate with the CR id (gate_approve.revoke) -> in_progress
  close     PM: every gate from the start gate to the gate that found the problem
            is approved again -> closed

The rules the other tools read from here:
  active_change(project)            the CR in progress (at most one per project)
  change_role(cr, gate)             "start" | "verify" | "full" | None
  report_glob(cr, gate)             where that gate's change report must be
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
import sys
import tarfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

ROOT = Path(__file__).resolve().parents[2]
PROJECTS = ROOT / "projects"
BACKUPS = ROOT / "backups"
EASYEDA_PROJECTS = Path("/home/alex_chiang/Documents/EasyEDA-Pro/projects")
GATES = [f"G{i}" for i in range(7)]
CR_RE = re.compile(r"^CR-\d{3}$")
PROJECT_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$")

# each gate's own drafts folder (where its change report goes)
GATE_DRAFTS = {"G1": "01_research/drafts", "G2": "02_schematic/drafts", "G3": "03_pcb/drafts",
               "G4": "04_mechanical/drafts", "G5": "07_manufacturing/drafts"}

# what a later gate can be asked to verify; "full" = the gate's normal request
VERIFY_ITEMS = {
    "G2": ["full"],
    "G3": ["parity", "place_check", "drc", "rf_power", "bom", "full"],
    "G4": ["interference", "bom", "full"],
    "G5": ["full"],
}
# impact type -> default verification of the later gates (design doc §4)
IMPACT = {
    "T1": {"label": "料號替換，封裝與腳位相同", "start": "G2",
           "verify": {"G3": ["parity", "drc", "bom"], "G4": ["bom"], "G5": ["full"]}},
    "T2": {"label": "封裝改變（腳位相同）", "start": "G2",
           "verify": {"G3": ["parity", "place_check", "drc", "rf_power", "bom"],
                      "G4": ["interference", "bom"], "G5": ["full"]}},
    "T3": {"label": "接線改變／加減元件", "start": "G2",
           "verify": {"G3": ["full"], "G4": ["interference", "bom"], "G5": ["full"]}},
    "T4": {"label": "只有 PCB", "start": "G3", "verify": {"G4": ["bom"], "G5": ["full"]}},
    "T5": {"label": "只有機構", "start": "G4", "verify": {"G5": ["full"]}},
    "T6": {"label": "板框或元件位置改變", "start": "G3",
           "verify": {"G4": ["full"], "G5": ["full"]}},
}


class ChangeError(Exception):
    pass


# ---------------------------------------------------------------- storage
def project_dir(project: str) -> Path:
    if not PROJECT_RE.match(project or "") or project == "PROJECT_TEMPLATE":
        raise ChangeError(f"專案名稱不合法：{project!r}")
    p = PROJECTS / project
    if not (p / "GATES.md").is_file():
        raise ChangeError(f"找不到專案或 GATES.md：{p}")
    return p


def changes_dir(project: str) -> Path:
    return project_dir(project) / "logs" / "changes"


def _cr_path(project: str, cid: str) -> Path | None:
    if not CR_RE.match(cid or ""):
        raise ChangeError(f"變更單編號要是 CR-<三位數>：{cid!r}")
    hits = sorted(changes_dir(project).glob(f"{cid}_*.json"))
    return hits[-1] if hits else None


def load(project: str, cid: str) -> dict:
    p = _cr_path(project, cid)
    if p is None:
        raise ChangeError(f"{project} 沒有變更單 {cid}")
    cr = json.loads(p.read_text(encoding="utf-8"))
    cr["_path"] = str(p)
    return cr


def all_changes(project: str) -> list[dict]:
    out = []
    d = changes_dir(project)
    for p in sorted(d.glob("CR-*_*.json")) if d.is_dir() else []:
        try:
            cr = json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            continue
        cr["_path"] = str(p)
        out.append(cr)
    return out


def save(cr: dict) -> Path:
    p = Path(cr["_path"])
    data = {k: v for k, v in cr.items() if not k.startswith("_")}
    tmp = p.with_name(f".{p.name}.tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    tmp.replace(p)
    p.with_suffix(".md").write_text(render_md(data), encoding="utf-8")
    return p


def _event(cr: dict, event: str, by: str, **extra) -> None:
    cr.setdefault("history", []).append({"at": dt.datetime.now().isoformat(timespec="seconds"),
                                         "event": event, "by": by, **extra})


# ---------------------------------------------------------------- rules other tools use
def active_change(project: str) -> dict | None:
    """The change in progress (at most one per project)."""
    try:
        act = [c for c in all_changes(project) if c.get("status") == "in_progress"]
    except ChangeError:
        return None
    return act[-1] if act else None


def chain(cr: dict) -> list[str]:
    """Gates that must be approved again: start gate .. the gate that found the problem."""
    s, f = GATES.index(cr["start_gate"]), GATES.index(cr["found_at"])
    return GATES[s:max(s, f) + 1]


def change_role(cr: dict | None, gate: str) -> str | None:
    if not cr or gate not in chain(cr):
        return None
    if gate == cr["start_gate"]:
        return "start"
    items = (cr.get("verify") or {}).get(gate) or ["full"]
    return "full" if "full" in items else "verify"


def report_glob(cr: dict, gate: str) -> str:
    """Project-relative glob of the change report a gate must hand in."""
    return f"{GATE_DRAFTS.get(gate, '00_requirements')}/change_{cr['id']}_{gate}_v*.md"


def report_blocker(project: str, gate: str) -> str | None:
    """Used by gate_approve.py: a gate of a change in progress needs its change report."""
    cr = active_change(project)
    role = change_role(cr, gate)
    if role not in ("start", "verify"):
        return None
    pat = report_glob(cr, gate)
    if not list(project_dir(project).glob(pat)):
        return f"變更單 {cr['id']}：缺 {gate} 的變更報告（{pat}）"
    return None


# ---------------------------------------------------------------- baseline and snapshot
def _baseline(project: str, gates: list[str]) -> dict:
    """The approval record of each gate as it is now (before the change)."""
    log = project_dir(project) / "logs" / "gate_approvals.jsonl"
    last: dict[str, dict] = {}
    if log.exists():
        for line in log.read_text(encoding="utf-8").splitlines():
            try:
                e = json.loads(line)
            except ValueError:
                continue
            if e.get("project") == project and e.get("action") == "approve" and e.get("gate") in gates:
                last[e["gate"]] = e
    out = {}
    for g in gates:
        e = last.get(g)
        if e:
            out[g] = {"approved_at": e.get("time"), "by": e.get("by"), "review": e.get("review"),
                      "review_sha256": e.get("review_sha256"),
                      "files": e.get("files") or e.get("evidence") or e.get("hashes")}
    return out


def _sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def snapshot(cr: dict) -> dict:
    """One backup per change request: EasyEDA project folder + drafts of the chain gates."""
    project = cr["project"]
    proj = project_dir(project)
    BACKUPS.mkdir(parents=True, exist_ok=True)
    out = BACKUPS / f"change_{project}_{cr['id']}_{dt.datetime.now().strftime('%Y%m%d_%H%M%S')}.tar.gz"
    members = []
    with tarfile.open(out, "w:gz") as tar:
        for g in chain(cr):
            d = proj / GATE_DRAFTS.get(g, "")
            if g in GATE_DRAFTS and d.is_dir():
                tar.add(str(d), arcname=f"project/{GATE_DRAFTS[g]}")
                members.append(GATE_DRAFTS[g])
        for f in ("GATES.md", "DECISIONS.md", "00_requirements/INTERFACES.md"):
            if (proj / f).exists():
                tar.add(str(proj / f), arcname=f"project/{f}")
                members.append(f)
        eda = cr.get("easyeda_project")
        if eda and Path(eda).is_dir():
            tar.add(eda, arcname=f"easyeda/{Path(eda).name}")
            members.append(f"easyeda:{Path(eda).name}")
    sha = _sha256(out)
    out.with_name(out.name + ".sha256").write_text(f"{sha}  {out.name}\n", encoding="utf-8")
    return {"file": str(out.relative_to(ROOT)), "sha256": sha, "members": members,
            "bytes": out.stat().st_size}


def _guess_easyeda(project: str) -> str:
    """The EasyEDA project folder: INTERFACES.md's "EasyEDA 專案" row first, else a unique name match."""
    try:
        txt = (project_dir(project) / "00_requirements" / "INTERFACES.md").read_text(encoding="utf-8")
        m = re.search(r"^\|\s*EasyEDA 專案\s*\|\s*`([^`]+)`", txt, re.M)
        if m and Path(m.group(1)).is_dir():
            return m.group(1)
    except (OSError, ChangeError):
        pass
    try:
        hits = sorted(p for p in EASYEDA_PROJECTS.iterdir()
                      if p.is_dir() and project in p.name and not p.name.endswith("_backup"))
    except OSError:
        return ""
    return str(hits[0]) if len(hits) == 1 else ""


# ---------------------------------------------------------------- commands
def new(project: str, found_at: str, start: str | None, impact: list[str], reason: str,
        change: str, verify: dict | None = None, found_by: str = "", easyeda: str = "") -> dict:
    proj = project_dir(project)
    found_at = found_at.upper()
    if found_at not in GATES:
        raise ChangeError(f"found_at 要是 G0–G6：{found_at!r}")
    impact = [t.upper() for t in impact]
    bad = [t for t in impact if t not in IMPACT]
    if not impact or bad:
        raise ChangeError(f"影響類型要是 {'/'.join(IMPACT)}：{bad or impact}")
    starts = sorted({IMPACT[t]["start"] for t in impact}, key=GATES.index)
    start = (start or starts[0]).upper()
    if start not in GATES:
        raise ChangeError(f"start 要是 G0–G6：{start!r}")
    if GATES.index(start) > GATES.index(found_at):
        raise ChangeError(f"起點 {start} 不能晚於發現問題的關卡 {found_at}")
    if not reason.strip() or not change.strip():
        raise ChangeError("要寫原因（--reason）和要改什麼（--change）")
    # default verification = union of the impact types; "full" wins
    ver: dict[str, list[str]] = {}
    for t in impact:
        for g, items in IMPACT[t]["verify"].items():
            ver.setdefault(g, [])
            ver[g] += [i for i in items if i not in ver[g]]
    for g, items in (verify or {}).items():
        g = g.upper()
        bad = [i for i in items if i not in VERIFY_ITEMS.get(g, [])]
        if bad:
            raise ChangeError(f"{g} 沒有這些驗證項目：{bad}（可用：{VERIFY_ITEMS.get(g, [])}）")
        ver[g] = list(dict.fromkeys(items))
    cr_gates = GATES[GATES.index(start):GATES.index(found_at) + 1]
    ver = {g: (["full"] if "full" in items else items) for g, items in ver.items()
           if g in cr_gates and g != start}
    for g in cr_gates[1:]:
        ver.setdefault(g, ["full"])
    d = changes_dir(project)
    d.mkdir(parents=True, exist_ok=True)
    nums = [int(m.group(1)) for p in d.glob("CR-*_*.json") if (m := re.match(r"CR-(\d{3})_", p.name))]
    cid = f"CR-{(max(nums) + 1) if nums else 1:03d}"
    cr = {"id": cid, "project": project, "status": "draft",
          "created": dt.datetime.now().isoformat(timespec="seconds"),
          "found_at": found_at, "found_by": found_by, "reason": reason.strip(), "change": change.strip(),
          "start_gate": start, "impact": impact, "verify": ver,
          "baseline": _baseline(project, cr_gates),
          "easyeda_project": easyeda or _guess_easyeda(project),
          "decision": "", "snapshot": None, "history": []}
    cr["_path"] = str(d / f"{cid}_{dt.date.today().strftime('%Y%m%d')}.json")
    _event(cr, "draft", "PM")
    save(cr)
    return cr


def _next_decision_id(text: str) -> str:
    nums = [int(n) for n in re.findall(r"^\|\s*D-(\d{3})\s*\|", text, re.M)]
    return f"D-{(max(nums) + 1) if nums else 1:03d}"


def _append_decision(project: str, cr: dict) -> tuple[str, Path]:
    p = project_dir(project) / "DECISIONS.md"
    text = p.read_text(encoding="utf-8")
    did = _next_decision_id(text)
    today = dt.date.today().isoformat()
    ver = "；".join(f"{g}：{'／'.join(v)}" for g, v in cr["verify"].items())
    labels = "、".join(f"{t}（{IMPACT[t]['label']}）" for t in cr["impact"])
    row = (f"| {did} | {today} | **核准變更單 {cr['id']}：{cr['change']}**（起點 {cr['start_gate']}；"
           f"影響 {labels}；原因：{cr['reason']}）。{cr['start_gate']} 起各關依序重新批准，下游驗證：{ver} "
           f"| 變更單 `logs/changes/{Path(cr['_path']).name}`；發現於 {cr['found_at']}"
           f"{('（' + cr['found_by'] + '）') if cr.get('found_by') else ''} "
           f"| 老闆 {today} 於 8766 網頁核准（變更單）／已確認 |")
    lines = text.splitlines()
    last = max((i for i, ln in enumerate(lines) if re.match(r"^\|\s*D-\d{3}\s*\|", ln)), default=None)
    if last is None:
        raise ChangeError("DECISIONS.md 找不到決策表")
    lines.insert(last + 1, row)
    p.write_text("\n".join(lines) + ("\n" if text.endswith("\n") else ""), encoding="utf-8")
    return did, p


def _require_web(secret: str) -> None:
    import gate_approve as ga
    if not ga.web_secret_ok(secret):
        raise ChangeError("web 通道的共享密鑰不對，這不是 8766 服務發出的請求")


def web_approve(project: str, cid: str, secret: str) -> str:
    """Owner, from the 8766 page: approve the CR and start it."""
    _require_web(secret)
    import gate_approve as ga
    cr = load(project, cid)
    if cr["status"] != "draft":
        raise ChangeError(f"{cid} 是「{cr['status']}」，只有草稿可以核准")
    other = active_change(project)
    if other:
        raise ChangeError(f"{project} 已有進行中的變更單 {other['id']}，同一時間只能一張")
    # the start gate must be approved now, otherwise there is nothing to revoke
    rows = ga.parse_rows((project_dir(project) / "GATES.md").read_text(encoding="utf-8"))
    st = rows.get(cr["start_gate"], (0, []))[1]
    if not st or st[ga.COL_STATUS] != "已批准":
        raise ChangeError(f"起點 {cr['start_gate']} 不是「已批准」，不需要變更單（直接修改即可）")
    # the design lives in EasyEDA for G2 / G3: no backup of it, no change (P5)
    if {"G2", "G3"} & set(chain(cr)):
        eda = cr.get("easyeda_project") or _guess_easyeda(project)
        if not eda or not Path(eda).is_dir():
            raise ChangeError("找不到要備份的 EasyEDA 專案資料夾；請 PM 用 change_tool.py new --easyeda <資料夾> 重建變更單，"
                              "或在 INTERFACES.md 的「EasyEDA 專案」列寫上路徑")
        cr["easyeda_project"] = eda
    cr["snapshot"] = snapshot(cr)
    did, dpath = _append_decision(project, cr)
    cr["decision"] = did
    cr["approved_at"] = dt.datetime.now().isoformat(timespec="seconds")
    _event(cr, "approved", "owner", via="web", decision=did)
    msg = ga.revoke(project, cr["start_gate"], via="web",
                    evidence={"web_channel": "8766", "web_secret_ok": True, "web_change": cid})
    cr["status"] = "in_progress"
    _event(cr, "started", "owner", revoke=msg[:300])
    p = save(cr)
    commit = ga.git_commit([p, p.with_suffix(".md"), dpath],
                           f"{project}: change {cid} approved by owner ({did}, start {cr['start_gate']})")
    return (f"✅ 已核准 {cid}（{did}），{cr['start_gate']} 起各關已改回待批准；"
            f"備份 {cr['snapshot']['file']}；{msg.splitlines()[0] if msg else ''}；commit {commit}")


def web_reject(project: str, cid: str, secret: str, reason: str = "") -> str:
    _require_web(secret)
    import gate_approve as ga
    cr = load(project, cid)
    if cr["status"] != "draft":
        raise ChangeError(f"{cid} 是「{cr['status']}」，只有草稿可以退回")
    cr["status"] = "rejected"
    _event(cr, "rejected", "owner", via="web", reason=reason[:500])
    p = save(cr)
    commit = ga.git_commit([p, p.with_suffix(".md")], f"{project}: change {cid} rejected by owner")
    return f"↩ 已退回 {cid}，沒有撤銷任何關卡；commit {commit}"


def close(project: str, cid: str) -> str:
    import gate_approve as ga
    cr = load(project, cid)
    if cr["status"] != "in_progress":
        raise ChangeError(f"{cid} 是「{cr['status']}」，只有進行中的變更單可以結案")
    rows = ga.parse_rows((project_dir(project) / "GATES.md").read_text(encoding="utf-8"))
    pending = [g for g in chain(cr) if rows.get(g, (0, [""] * 8))[1][ga.COL_STATUS] != "已批准"]
    if pending:
        raise ChangeError(f"還有關卡沒重新批准：{'、'.join(pending)}")
    cr["after"] = _baseline(project, chain(cr))
    cr["status"] = "closed"
    _event(cr, "closed", "PM")
    p = save(cr)
    commit = ga.git_commit([p, p.with_suffix(".md")], f"{project}: change {cid} closed", as_bot=True)
    return f"✅ {cid} 結案：{'→'.join(chain(cr))} 都已重新批准；commit {commit}"


# ---------------------------------------------------------------- owner-readable copy
def render_md(cr: dict) -> str:
    v = "\n".join(f"| {g} | {'、'.join(items)} | `{report_glob(cr, g) if 'full' not in items else '（正常關卡流程）'}` |"
                  for g, items in cr.get("verify", {}).items())
    hist = "\n".join(f"- {h['at']}　{h['event']}（{h.get('by', '')}）" for h in cr.get("history", []))
    snap = cr.get("snapshot") or {}
    labels = "、".join(f"{t} {IMPACT[t]['label']}" for t in cr["impact"])
    return (f"# 變更單 {cr['id']}（{cr['project']}）\n\n"
            f"| 欄位 | 內容 |\n|---|---|\n| 狀態 | {cr['status']} |\n| 發現於 | {cr['found_at']} {cr.get('found_by', '')} |\n"
            f"| 原因 | {cr['reason']} |\n| 要改什麼 | {cr['change']} |\n| 起點關卡 | {cr['start_gate']}（修改模式；"
            f"報告 `{report_glob(cr, cr['start_gate'])}`） |\n"
            f"| 影響類型 | {labels} |\n"
            f"| 決策 | {cr.get('decision') or '（未核准）'} |\n| 備份 | {snap.get('file', '（核准時建立）')} |\n\n"
            f"## 下游關卡要驗證的項目\n\n| 關卡 | 項目 | 變更報告 |\n|---|---|---|\n{v}\n\n"
            f"## 紀錄\n\n{hist}\n")


def _print(cr: dict) -> None:
    print(json.dumps({k: v for k, v in cr.items() if not k.startswith("_")}, ensure_ascii=False, indent=1))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="change requests for approved gates")
    sub = ap.add_subparsers(dest="cmd", required=True)
    n = sub.add_parser("new", help="PM: draft a change request")
    n.add_argument("project")
    n.add_argument("--found-at", required=True)
    n.add_argument("--impact", required=True, help="comma list, e.g. T1 or T2,T4")
    n.add_argument("--start", help="start gate (default: from the impact type)")
    n.add_argument("--reason", required=True)
    n.add_argument("--change", required=True)
    n.add_argument("--found-by", default="")
    n.add_argument("--verify", action="append", default=[], help="override, e.g. G3=parity,drc,bom")
    n.add_argument("--easyeda", default="", help="EasyEDA project folder to back up")
    for c in ("show", "close"):
        s = sub.add_parser(c)
        s.add_argument("project")
        s.add_argument("id")
    ls = sub.add_parser("list")
    ls.add_argument("project")
    for c in ("web-approve", "web-reject"):
        s = sub.add_parser(c)
        s.add_argument("project")
        s.add_argument("id")
        s.add_argument("--secret", required=True)
        if c == "web-reject":
            s.add_argument("--reason", default="")
    a = ap.parse_args(argv)
    try:
        if a.cmd == "new":
            ver = {}
            for v in a.verify:
                g, _, items = v.partition("=")
                ver[g.strip().upper()] = [i.strip() for i in items.split(",") if i.strip()]
            cr = new(a.project, a.found_at, a.start, a.impact.split(","), a.reason, a.change,
                     ver, a.found_by, a.easyeda)
            print(f"✅ 已建立 {cr['id']}（草稿）：{cr['_path']}；請老闆在 8766 網頁「變更單」區核准或退回")
            _print(cr)
        elif a.cmd == "show":
            _print(load(a.project, a.id))
        elif a.cmd == "list":
            for cr in all_changes(a.project):
                print(f"{cr['id']}  {cr['status']:<11}  起點 {cr['start_gate']}  發現於 {cr['found_at']}  {cr['change'][:60]}")
        elif a.cmd == "close":
            print(close(a.project, a.id))
        elif a.cmd == "web-approve":
            print(web_approve(a.project, a.id, a.secret))
        elif a.cmd == "web-reject":
            print(web_reject(a.project, a.id, a.secret, a.reason))
        return 0
    except Exception as e:  # GateError from gate_approve is reported the same way
        print(f"❌ {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
