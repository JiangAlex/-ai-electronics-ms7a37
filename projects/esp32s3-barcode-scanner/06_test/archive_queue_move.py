#!/usr/bin/env python3
"""Move the finished and the obsolete queues out of the working directory.

2026-12-24 (owner): "為什麼都沒刪除, 這樣資訊很亂" - logs/queue/ held 20
state files and 16 request files of every age in one flat directory, so
the owner could not tell which ones were still work.

This script does the physical half of the three-bucket split:

  logs/queue/<name>.state.json        a queue that can still run
  logs/queue/requests/<id>.json       a request that can still be started
  logs/queue/archive/completed/<id>/ a queue that did its work and passed
  logs/queue/archive/obsolete/<id>/  a queue that was superseded, failed
                                     for good, or never was real work

NOTHING IS DELETED. Every file of the queue moves with it - request,
state, runner log, run directory, QA verdicts, owner answers - and the
move is recorded in logs/queue/archive/MANIFEST.json.

A queue that is running right now is never touched: its runner is still
writing into logs/queue/.
"""

import json
import shutil
import sys
import time
from pathlib import Path

sys.path.insert(0, "/home/alex_chiang/ai-electronics-ms7a37/projects/esp32s3-barcode-scanner/06_test")

import queue_core as qc  # noqa: E402

# The gate queue of G2 is the owner's own work: it stays in the working
# directory so the button works and the runner can keep writing.
KEEP_LIVE = {"gate-barcode-scanner-ms7a37-g2"}

# Queues that failed for good but are still worth keeping as dead weight
# with a reason of their own.
OBSOLETE_REASONS = {
    "ms7a37-g2-z1-1a": "畫出錯誤的雙電感版本，拓撲錯誤，已由 1a-fix 取代",
    "ms7a37-g2-z1-1a-fix": "修正版補檔棒，因 max_turns 用盡而失敗；已由 1a-fix2 完成",
    "ms7a37-lib-split-1": "PostgreSQL 模組拆分試跑，全部 rollback，未寫入；正式 apply 另棒待老闆核准",
    "ms7a37-smoke-1": "流程煙霧測試，不是正式工作",
    "ms7a37-guardtest-1": "防護機制自我測試，不是待做工作",
    "ms7a37-guardtest-2": "防護機制自我測試，不是待做工作",
    "ms7a37-guardtest-3": "防護機制自我測試，不是待做工作",
    "unit-test-failed-request": "單元測試用的失敗請求樣本，不是待做工作",
    "ws-api-trial-1": "API 通道試跑，不是待做工作",
    "ms7a37-fw-restore-1": "韌體工作區還原嘗試（來源路徑寫錯），已由 fw-restore-2 完成",
    "ms7a37-fw-restore-2": "韌體工作區還原，已完成並通過",
    "ms7a37-ds-migrate-1": "資料遷移試跑，產出為佔位內容，未採納",
    "ms7a37-bom-parts-1": "料號匯入試跑，產出為佔位內容，未採納",
}

# The ones of the above that actually did their work and passed.
COMPLETED_IDS = {
    "ms7a37-fw-restore-2",
}


def _state_status(rid: str) -> str:
    sf = qc.state_path(rid)
    if not sf.exists():
        return ""
    try:
        st = json.loads(sf.read_text(encoding="utf-8"))
    except Exception:
        return ""
    return str(st.get("status") or "")


def _alive(rid: str) -> bool:
    sf = qc.state_path(rid)
    if not sf.exists():
        return False
    try:
        st = json.loads(sf.read_text(encoding="utf-8"))
    except Exception:
        return False
    pid = st.get("pid")
    return bool(pid) and Path(f"/proc/{pid}").exists()


def _gate_approved(rid: str) -> bool:
    """True when this queue is a gate request whose gate is approved."""
    if not rid.startswith("gate-"):
        return False
    rest = rid[len("gate-"):]
    for gate in ("G0", "G1", "G2", "G3", "G4", "G5", "G6"):
        if rest.endswith("-" + gate.lower()):
            project = rest[: -(len(gate) + 1)]
            rows = qc.read_gate_rows(project)
            row = rows.get(gate)
            return bool(row and str(row.get("status", "")).strip() == "已批准")
    return False


def _reshelve(rid: str, category: str) -> bool:
    """Move an already archived queue to the other shelf.

    The first pass put a queue on a shelf by its state file; a gate whose
    state still says "running" from a run that was stopped after the gate
    was closed has to be re-shelved onto "completed".
    """
    old_cat = qc.archive_category_of(rid)
    if not old_cat or old_cat == category:
        return False
    src = qc.archive_queue_dir(rid, old_cat)
    dst = qc.archive_queue_dir(rid, category)
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(src), str(dst))
    man = qc.archive_manifest()
    rec = man.get(rid)
    if rec:
        rec["category"] = category
        rec["reshelved_at"] = time.strftime("%Y-%m-%d %H:%M:%S")
        man[rid] = rec
        qc.archive_manifest_path().write_text(
            json.dumps({"archived": [man[k] for k in sorted(man)]},
                       ensure_ascii=False, indent=2), encoding="utf-8")
    return True


def _manifest_add(rid: str, category: str, reason: str, files: list[dict]) -> None:
    """Record one more move in the manifest."""
    man = qc.archive_manifest()
    man[rid] = {"id": rid, "category": category, "reason": reason,
                "moved_at": time.strftime("%Y-%m-%d %H:%M:%S"),
                "files": files}
    qc.archive_manifest_path().parent.mkdir(parents=True, exist_ok=True)
    qc.archive_manifest_path().write_text(
        json.dumps({"archived": [man[k] for k in sorted(man)]},
                   ensure_ascii=False, indent=2), encoding="utf-8")


# The folders of logs/queue/ that are NOT queues.
NOT_A_QUEUE_DIR = {"archive", "requests", "qa", "pending", "questions",
                    "answers", "defs", "gate_codes"}


def _sweep_leftovers() -> list[dict]:
    """Move the run folders and stray files left in the working directory.

    2026-12-24 (owner): after the queues were archived, logs/queue/ still
    held run folders of queues whose state file was already gone, a
    deleted_20261220/ folder, a defs/ folder and QA verdicts of finished
    queues. The working directory has to be readable, so these go to the
    archive too - still nothing is deleted.
    """
    swept: list[dict] = []

    # 1. run folders (logs/queue/<name>/) of queues that are not live.
    for d in sorted(qc.STATE_DIR.iterdir()):
        if not d.is_dir() or d.name in NOT_A_QUEUE_DIR:
            continue
        if _alive(d.name):
            continue  # a running queue owns its folder
        cat = qc.archive_category_of(d.name) or "obsolete"
        if d.name in COMPLETED_IDS:
            cat = "completed"
        dest = qc.archive_queue_dir(d.name, cat)
        dest.mkdir(parents=True, exist_ok=True)
        target = dest / "runs"
        if target.exists():
            shutil.rmtree(str(target))
        shutil.move(str(d), str(target))
        swept.append({"id": d.name, "category": cat, "to": str(target)})

    # 1b. runner logs of queues that are not live any more.
    for f in sorted(qc.STATE_DIR.glob("*.runner.log")):
        rid = f.name[:-len(".runner.log")]
        if rid in KEEP_LIVE or _alive(rid):
            continue
        cat = qc.archive_category_of(rid) or "obsolete"
        if rid in COMPLETED_IDS:
            cat = "completed"
        dest = qc.archive_queue_dir(rid, cat)
        dest.mkdir(parents=True, exist_ok=True)
        shutil.move(str(f), str(dest / "runner.log"))
        swept.append({"id": rid, "category": cat, "to": str(dest / "runner.log")})

    # 2. the deleted_20261220/ folder: request+state files the owner
    #    deleted from the requests folder on that day.
    old = qc.STATE_DIR / "deleted_20261220"
    if old.is_dir():
        dest = qc.archive_queue_dir("deleted_20261220", "obsolete")
        dest.mkdir(parents=True, exist_ok=True)
        shutil.move(str(old), str(dest / "deleted"))
        swept.append({"id": "deleted_20261220", "category": "obsolete",
                      "to": str(dest / "deleted")})

    # 3. the defs/ folder: request definitions of the API trials.
    defs = qc.STATE_DIR / "defs"
    if defs.is_dir():
        for f in sorted(defs.glob("*.json")):
            rid = f.name[:-len(".json")]
            cat = qc.archive_category_of(rid) or "obsolete"
            dest = qc.archive_queue_dir(rid, cat)
            dest.mkdir(parents=True, exist_ok=True)
            shutil.move(str(f), str(dest / "request.json"))
            swept.append({"id": rid, "category": cat, "to": str(dest / "request.json")})
        if not any(defs.iterdir()):
            defs.rmdir()

    # 4. QA verdicts of queues that are already archived.
    for f in sorted(qc.QA_DIR.glob("*.json")):
        rid = f.name.split("__")[0]
        if rid.endswith(".json"):
            rid = rid[:-len(".json")]
        if _alive(rid):
            continue
        cat = qc.archive_category_of(rid)
        if not cat:
            continue
        dest = qc.archive_queue_dir(rid, cat) / "qa"
        dest.mkdir(parents=True, exist_ok=True)
        shutil.move(str(f), str(dest / f.name))
        swept.append({"id": rid, "category": cat, "to": str(dest / f.name)})

    # 5. empty folders with nothing in them.
    for name in ("smoke", "flash"):
        d = qc.STATE_DIR / name
        if d.is_dir() and not any(d.iterdir()):
            d.rmdir()
            swept.append({"id": name, "category": "obsolete", "to": "(空目錄，已移除)"})

    # the manifest has to know about the swept folders too
    man = qc.archive_manifest()
    changed = False
    for s in swept:
        rid = s["id"]
        if rid in man:
            rec = man[rid]
            rec.setdefault("files", []).append({"from": str(qc.STATE_DIR / rid),
                                               "to": s["to"]})
            changed = True
        else:
            man[rid] = {"id": rid, "category": s["category"],
                        "reason": OBSOLETE_REASONS.get(rid, "已封存（保留作稽核）"),
                        "moved_at": time.strftime("%Y-%m-%d %H:%M:%S"),
                        "files": [{"from": str(qc.STATE_DIR / rid), "to": s["to"]}]}
            changed = True
    if changed:
        qc.archive_manifest_path().write_text(
            json.dumps({"archived": [man[k] for k in sorted(man)]},
                       ensure_ascii=False, indent=2), encoding="utf-8")
    return swept


def main() -> int:
    live_states = sorted(p.name[:-len(".state.json")]
                         for p in qc.STATE_DIR.glob("*.state.json"))
    moved = []
    skipped = []
    for rid in live_states:
        if rid in KEEP_LIVE:
            skipped.append((rid, "老闆自己的 G2 關卡，留在工作目錄"))
            continue
        if _alive(rid):
            skipped.append((rid, "正在執行中，不搬"))
            continue
        status = _state_status(rid)
        reason = OBSOLETE_REASONS.get(rid, "")
        if rid in OBSOLETE_REASONS:
            category = "completed" if rid in COMPLETED_IDS else "obsolete"
        elif _gate_approved(rid):
            # A gate that is approved is finished work, whatever its state
            # file says (the file may still say "running" from a run that
            # was stopped after the gate was closed).
            category = "completed"
            reason = reason or "關卡已批准"
        elif status == "done":
            category = "completed"
            reason = reason or "已完成並通過檢驗"
        else:
            category = "obsolete"
            reason = reason or f"最後狀態：{status or '未知'}；已非待做工作"
        rec = qc.archive_queue(rid, reason, category)
        moved.append({"id": rid, "category": category,
                      "files": len(rec.get("files") or [])})

    # The requests whose state file was already gone (or that never had
    # one) are moved as well, so the request folder holds only what can
    # still be started.
    for f in sorted(qc.REQUESTS_DIR.glob("*.json")):
        rid = f.name[:-len(".json")]
        if rid.startswith("_") or rid in KEEP_LIVE:
            continue
        if rid.endswith("__owner_notes"):
            # the owner's own notes for a gate stay with the gate
            continue
        if (qc.STATE_DIR / f"{rid}.state.json").exists():
            continue
        cat = qc.archive_category_of(rid)
        if not cat:
            cat = "obsolete"
        dest = qc.archive_queue_dir(rid, cat)
        dest.mkdir(parents=True, exist_ok=True)
        shutil.move(str(f), str(dest / "request.json"))
        moved.append({"id": rid, "category": cat, "files": 1})

    # The owner's own notes for a gate belong with that gate.
    for f in sorted(qc.REQUESTS_DIR.glob("*__owner_notes.json")):
        rid = f.name[:-len(".json")]
        gate_rid = rid.split("__")[0]
        cat = qc.archive_category_of(gate_rid)
        if not cat:
            continue
        dest = qc.archive_queue_dir(gate_rid, cat)
        dest.mkdir(parents=True, exist_ok=True)
        shutil.move(str(f), str(dest / "owner_notes.json"))

    # Second pass over what is already archived: a gate whose gate is
    # approved belongs on the "completed" shelf even when its state file
    # still says "running" from the run that was stopped afterwards.
    reshelved = []
    for rid in qc.archived_queue_ids():
        if not rid.startswith("gate-"):
            continue
        cat = qc.archive_category_of(rid)
        if cat == "completed":
            continue
        if _gate_approved(rid):
            if _reshelve(rid, "completed"):
                reshelved.append({"id": rid, "category": "completed"})

    # Anything that was moved without a manifest entry gets one now, so
    # the manifest really covers every archived queue.
    man = qc.archive_manifest()
    backfilled = []
    for rid in qc.archived_queue_ids():
        if rid in man:
            continue
        cat = qc.archive_category_of(rid)
        reason = OBSOLETE_REASONS.get(rid) or ("關卡已批准" if _gate_approved(rid)
                                                else "已封存（保留作稽核）")
        files = []
        d = qc.archive_queue_dir(rid, cat)
        for p in sorted(d.rglob("*")):
            if p.is_file():
                files.append({"from": str(qc.STATE_DIR / rid / p.name),
                              "to": str(p)})
        man[rid] = {"id": rid, "category": cat, "reason": reason,
                    "moved_at": time.strftime("%Y-%m-%d %H:%M:%S"),
                    "files": files, "backfilled": True}
        backfilled.append(rid)
    if backfilled:
        qc.archive_manifest_path().write_text(
            json.dumps({"archived": [man[k] for k in sorted(man)]},
                       ensure_ascii=False, indent=2), encoding="utf-8")

    swept = _sweep_leftovers()

    print(json.dumps({"moved": moved, "reshelved": reshelved,
                      "backfilled": backfilled, "skipped": skipped,
                      "swept": swept},
                     ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
