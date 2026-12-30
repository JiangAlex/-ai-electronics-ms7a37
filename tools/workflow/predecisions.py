"""後段預先決定清單 (pre-decisions), shared by every project.

2026-12-30 (owner): "G0~G1收集足夠資料，G2~G4要可以自動完成各自的關卡，
不需要 下一步 or 繼續 回應PM".

The checklist (tools/workflow/gates/predecisions.yaml) lists the decisions
that, in practice, stopped G2-G4 to ask the owner. The owner answers them
during G0-G1; G1 cannot be approved while any is unanswered
(tools/scripts/gate_approve.py), and every G2-G6 request carries the answers.

Storage, per project:
  projects/<p>/00_requirements/predecisions.json
    {"schema": 1, "answers": {"<id>": {"value": "...", "at": <epoch>,
                                       "date": "YYYY-MM-DD", "via": "..."}}}
Project overrides (only the difference), in projects/<p>/workflow.json:
  "predecisions": {"skip": ["<id>", ...], "extra": [<item>, ...]}

Every function takes the workstation root, so tests run against a sandbox
and never touch the real projects. This module imports nothing from the
engine (queue_core imports it).
"""
from __future__ import annotations

import json
import re
import time
from pathlib import Path

CHECKLIST = Path(__file__).resolve().parent / "gates" / "predecisions.yaml"
ANSWERS_REL = Path("00_requirements") / "predecisions.json"
CANDIDATES_REL = Path("logs") / "workflow" / "predecision_candidates.jsonl"
ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")
MAX_VALUE_LEN = 500
# Gates whose work is done before the answers are final: their prompt asks
# the agent for suggestions; later gates get the answers as rulings.
COLLECT_GATES = ("G0", "G1")
BLOCK_GATE = "G1"
# 2026-12-30 (owner): "為什麼G0都沒詢問我此專案要做什麼功能，要使用什麼CPU就到G1？"
# Items with ask_by: G0 (product requirements) must be answered before G0
# starts and before G0 is approved. Every other item is due before G1.
ASK_BY = ("G0", "G1")


class ChecklistError(ValueError):
    pass


def _read_yaml(path: Path) -> dict:
    try:
        import yaml
    except ImportError as e:  # the blocker must not silently disappear
        raise ChecklistError("缺少 PyYAML，讀不到後段預先決定清單") from e
    try:
        d = yaml.safe_load(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise ChecklistError(f"找不到後段預先決定清單：{path}") from None
    except Exception as e:
        raise ChecklistError(f"後段預先決定清單格式錯誤：{type(e).__name__}: {e}") from None
    if not isinstance(d, dict) or not isinstance(d.get("items"), list):
        raise ChecklistError("後段預先決定清單沒有 items")
    return d


def _valid_item(it) -> bool:
    return (isinstance(it, dict) and isinstance(it.get("id"), str) and ID_RE.match(it["id"])
            and isinstance(it.get("text"), str) and it["text"].strip()
            and isinstance(it.get("gates", []), list))


def _project_override(root: Path, project: str) -> dict:
    p = Path(root) / "projects" / project / "workflow.json"
    try:
        cfg = json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return {}
    ov = cfg.get("predecisions") if isinstance(cfg, dict) else None
    return ov if isinstance(ov, dict) else {}


def checklist(root: Path, project: str, path: Path | None = None) -> dict:
    """The checklist for one project: shared items minus skip, plus extra."""
    d = _read_yaml(Path(path) if path else CHECKLIST)
    ov = _project_override(root, project)
    skip = {str(x) for x in (ov.get("skip") or [])}
    items, seen = [], set()
    for it in list(d["items"]) + list(ov.get("extra") or []):
        if not _valid_item(it):
            raise ChecklistError(f"清單題目格式錯誤：{it!r}"[:200])
        if it["id"] in skip:
            continue
        if it["id"] in seen:
            raise ChecklistError(f"清單題目 id 重複：{it['id']}")
        seen.add(it["id"])
        items.append({"id": it["id"], "group": str(it.get("group") or "other"),
                      "text": it["text"].strip(), "options": [str(o) for o in (it.get("options") or [])],
                      "help": str(it.get("help") or ""), "gates": [str(g) for g in it.get("gates") or []],
                      "source": str(it.get("source") or ""),
                      "ask_by": str(it.get("ask_by") or "G1") if str(it.get("ask_by") or "G1") in ASK_BY else "G1",
                      "project_extra": it in (ov.get("extra") or [])})
    return {"groups": dict(d.get("groups") or {}), "delegate": str(d.get("delegate_answer") or ""),
            "items": items}


def answers_path(root: Path, project: str) -> Path:
    return Path(root) / "projects" / project / ANSWERS_REL


def answers(root: Path, project: str) -> dict:
    try:
        d = json.loads(answers_path(root, project).read_text(encoding="utf-8"))
    except Exception:
        return {}
    a = d.get("answers") if isinstance(d, dict) else None
    return {k: v for k, v in (a or {}).items()
            if isinstance(v, dict) and str(v.get("value") or "").strip()}


def missing(root: Path, project: str, due: str | None = None) -> list[dict]:
    """Checklist items that have no answer yet.

    ``due="G0"`` gives only the items that are due before G0 (ask_by: G0);
    ``due="G1"`` or None gives every unanswered item (all are due by G1).
    """
    a = answers(root, project)
    return [it for it in checklist(root, project)["items"]
            if it["id"] not in a and (due != "G0" or it["ask_by"] == "G0")]


def save(root: Path, project: str, given: dict, via: str = "老闆經 8766 網頁") -> tuple[int, str]:
    """Save the owner's answers. An empty value leaves that item as it was.

    Only ids on the project's checklist are accepted. Answers are merged:
    a later save changes only the items it carries.
    """
    if not isinstance(given, dict):
        return 400, "答案格式錯誤"
    try:
        items = {it["id"]: it for it in checklist(root, project)["items"]}
    except ChecklistError as e:
        return 500, str(e)
    unknown = [k for k in given if k not in items]
    if unknown:
        return 400, "清單上沒有這些題目：" + "、".join(sorted(map(str, unknown)))[:300]
    cur = answers(root, project)
    changed = 0
    now = time.time()
    for k, v in given.items():
        v = str(v if v is not None else "").strip()
        if not v:
            continue
        if len(v) > MAX_VALUE_LEN:
            return 400, f"{k} 的答案太長（上限 {MAX_VALUE_LEN} 字）"
        if (cur.get(k) or {}).get("value") == v:
            continue
        cur[k] = {"value": v, "at": now, "date": time.strftime("%Y-%m-%d", time.localtime(now)), "via": via}
        changed += 1
    p = answers_path(root, project)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".json.tmp")
    tmp.write_text(json.dumps({"schema": 1, "project": project, "answers": cur},
                              ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    tmp.replace(p)
    left = len([k for k in items if k not in cur])
    return 200, f"已儲存 {changed} 題；還有 {left} 題沒答" if left else f"已儲存 {changed} 題；清單已全部答完"


def view(root: Path, project: str) -> dict:
    """What the web form shows."""
    try:
        cl = checklist(root, project)
    except ChecklistError as e:
        return {"ok": False, "message": str(e)}
    a = answers(root, project)
    items = [dict(it, answer=(a.get(it["id"]) or {}).get("value", ""),
                  answered_at=(a.get(it["id"]) or {}).get("date", "")) for it in cl["items"]]
    return {"ok": True, "project": project, "groups": cl["groups"], "delegate": cl["delegate"],
            "items": items, "missing": sum(1 for it in items if not it["answer"]), "total": len(items),
            "missing_g0": sum(1 for it in items if not it["answer"] and it["ask_by"] == "G0"),
            "total_g0": sum(1 for it in items if it["ask_by"] == "G0")}


def blocker(root: Path, project: str, gate: str) -> str | None:
    """Why the gate cannot be started / approved yet, or None.

    G0: the product requirements (ask_by: G0) are not all answered.
    G1: some checklist item is not answered.
    """
    if gate not in ASK_BY:
        return None
    try:
        left = missing(root, project, due=gate)
    except ChecklistError as e:
        return f"後段預先決定清單無法檢查：{e}"
    if not left:
        return None
    ids = "、".join(it["id"] for it in left[:6]) + ("…" if len(left) > 6 else "")
    if gate == "G0":
        return (f"產品需求還有 {len(left)} 題老闆沒答（{ids}）；"
                f"請在 8766 網頁「關卡」頁的「後段預先決定清單」先填完「產品需求」那一組，才能啟動或批准 G0")
    return (f"後段預先決定清單還有 {len(left)} 題老闆沒答（{ids}）；"
            f"請在 8766 網頁「關卡」頁的「後段預先決定清單」填完")


def prompt_text(root: Path, project: str, gate: str) -> str:
    """What a gate request carries about the checklist."""
    try:
        cl = checklist(root, project)
    except ChecklistError as e:
        return f"\n【後段預先決定清單】讀取失敗：{e}。遇到要老闆決定的事，寫進回覆。\n"
    a = answers(root, project)
    delegate = cl["delegate"]
    if gate in COLLECT_GATES:
        g0 = [it for it in cl["items"] if it["ask_by"] == "G0"]
        out = ("\n【老闆的產品需求（啟動 G0 前必答；這是本專案唯一的需求來源）】\n"
               "以下是老闆親自回答的產品需求。規格書必須以這些答案為準：\n"
               "- 不得從專案名稱、資料夾名稱或其他專案推斷產品形態、功能、CPU 或平台。\n"
               "- 其他專案的檔案最多只能當「格式參考」，不能當需求來源。\n"
               "- 答案寫「交給團隊建議兩案讓我選」的題目：在交付物提出兩個方案（各自優缺點、成本），"
               "寫進「待確認事項」讓老闆選，不得自行定案。\n"
               "- 這些題目不適用「未解項帶到下一關」（process.open_issues）。\n")
        for it in g0:
            v = (a.get(it["id"]) or {}).get("value")
            out += f"- [{it['id']}] {it['text']}：" + (f"{v}\n" if v else "（老闆還沒答——不可自行假設，寫進待確認事項）\n")
        rest = [it for it in cl["items"] if it["ask_by"] != "G0"]
        left = [it for it in rest if it["id"] not in a]
        out += ("\n【後段預先決定清單（G2–G4 會自動跑完，這些事要在 G1 批准前由老闆決定）】\n"
                f"已答 {len(rest) - len(left)}／{len(rest)} 題。\n")
        for it in rest:
            if it["id"] in a:
                out += f"- [{it['id']}] {it['text']}：老闆已答「{a[it['id']]['value']}」\n"
        if left:
            out += ("還沒答的題目（請在交付物加一節「後段預先決定建議」，每題寫建議答案與理由；"
                    "這只是建議，老闆在網頁填的答案才算數，不要寫成已決定）：\n")
            for it in left:
                opt = f"（選項：{' | '.join(it['options'])}）" if it["options"] else ""
                out += f"- [{it['id']}] {it['text']}{opt}\n"
        return out
    mine = [it for it in cl["items"] if gate in it["gates"] and it["id"] in a]
    if not mine:
        return ""
    out = "\n【老闆在 G0–G1 預先決定的事項（照這裡做，不要再為這些事停下來問老闆）】\n"
    for it in mine:
        out += f"- [{it['id']}] {it['text']}：{a[it['id']]['value']}（{a[it['id']].get('date', '')}）\n"
    if any(a[it["id"]]["value"].startswith(delegate[:6]) for it in mine if delegate):
        out += ("標示「交給團隊決定」的題目：由你依工程判斷決定，寫進交付物的假設欄並註明"
                "「老闆授權團隊決定（後段預先決定清單）」，不要為此停下來問老闆。\n")
    out += "清單沒涵蓋、而且一定要老闆裁示才能往下做的新問題，才寫進回覆。\n"
    return out


def record_candidate(root: Path, project: str, gate: str, questions: list[dict]) -> int:
    """A question asked mid-gate (G2-G6) is a candidate for the checklist.

    The PM turns candidates into generic items later; the raw question is
    project-specific and must not go into the shared checklist as it is.
    """
    if gate in COLLECT_GATES or not questions:
        return 0
    p = Path(root) / CANDIDATES_REL
    p.parent.mkdir(parents=True, exist_ok=True)
    n = 0
    with p.open("a", encoding="utf-8") as f:
        for q in questions:
            text = str((q or {}).get("text") or "").strip()
            if not text:
                continue
            f.write(json.dumps({"at": time.time(), "project": project, "gate": gate,
                                "id": str(q.get("id") or ""), "text": text[:1000],
                                "options": [str(o) for o in (q.get("options") or [])][:10]},
                               ensure_ascii=False) + "\n")
            n += 1
    return n
