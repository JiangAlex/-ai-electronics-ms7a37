"""Triage the live queue folder: move the finished and dead weight away.

Background
----------
The owner (2026-12-26): 「啟動佇列：把不需要的或過時的刪了」.

The archive mechanism already exists in queue_core.archive_queue():
a MOVE (never a delete) into

    logs/queue/archive/<completed|obsolete>/<id>/
        request.json  state.json  runner.log  runs/  qa/  answers/  pending/

with a MANIFEST.json record of every file's old path and new path.

This script decides the shelf for each item that is still in the live
folder, using facts rather than the mtime:

  completed  - the gate is approved in GATES.md, or the queue finished
               (state status=done) with every baton done
  obsolete   - superseded, or not real work at all (a one-off note
               describing something that already happened)
  live       - still worth running

Nothing is deleted.  Every byte moves to a recorded path.

It is idempotent: an item already in the archive is skipped, and the
classification can be re-checked without moving anything (--dry-run).
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
sys.path.insert(0, str(ROOT / "projects" / "esp32s3-barcode-scanner" / "06_test"))
import queue_core as qc  # noqa: E402

PROJ = ROOT / "projects/barcode-scanner-ms7a37"
GATES = PROJ / "GATES.md"

fails = []


def ck(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name, detail)
    if not cond:
        fails.append(name)


def gate_approved(gate: str) -> bool:
    rows = qc.read_gate_rows("barcode-scanner-ms7a37")
    row = rows.get(gate) or {}
    return str(row.get("status", "")).strip() == "已批准"


def classify() -> list[tuple[str, str, str]]:
    """[(id, shelf, reason)] for everything in the live folder."""
    out = []

    # --- live requests -------------------------------------------------
    for p in sorted(qc.REQUESTS_DIR.glob("*.json")):
        rid = p.stem
        if qc.archive_category_of(rid):
            continue  # already archived
        try:
            req = json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            out.append((rid, "obsolete", "request 檔無法解析，非有效工作"))
            continue
        name = str(req.get("name") or rid)
        gate = None
        if name.startswith("gate-"):
            gate = name.rsplit("-", 1)[-1].upper()
        st = qc.state_path(rid)
        state = json.loads(st.read_text(encoding="utf-8")) if st.exists() else {}
        status = str(state.get("status") or "")

        if gate and gate_approved(gate):
            out.append((rid, "completed",
                        f"關卡 {gate} 已於 GATES.md 正式批准（完成並通過檢驗）"))
        elif status == "done":
            bad = [b for b in (state.get("batons") or [])
                   if b.get("status") != "done"]
            if bad:
                out.append((rid, "obsolete",
                            f"佇列結束但有 {len(bad)} 根棒非 done，"
                            f"不可重跑（保留稽核）"))
            else:
                out.append((rid, "completed",
                            "佇列已完成並通過檢驗"))
        elif not state:
            # never run.  Is it still worth running?
            out.append((rid, "live",
                        "尚未執行；其裁示前提要求取得原廠文件後回本專案重裁"))
        else:
            out.append((rid, "live", f"狀態 {status or '未知'}，仍可啟動"))

    # --- live state files without a request ----------------------------
    for p in sorted(qc.STATE_DIR.glob("*.state.json")):
        rid = p.name[:-len(".state.json")]
        if qc.archive_category_of(rid):
            continue
        if any(r[0] == rid for r in out):
            continue
        st = json.loads(p.read_text(encoding="utf-8"))
        gate = str((st.get("stage") or {}).get("gate") or "")
        if gate and gate_approved(gate):
            out.append((rid, "completed", f"關卡 {gate} 已正式批准"))
        else:
            out.append((rid, "obsolete",
                        f"狀態 {st.get('status')}，無對應 request 可啟動"))

    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()

    items = classify()
    print("=== 分流結果 ===")
    for rid, shelf, reason in items:
        print(f"  [{shelf:9s}] {rid}\n               {reason}")

    live = [i for i in items if i[1] == "live"]
    print(f"\nlive 保留 {len(live)} 項；搬走 {len(items) - len(live)} 項")

    if not args.apply:
        print("\n(--dry-run，未搬任何檔案)")
        return 0

    for rid, shelf, reason in items:
        if shelf == "live":
            continue
        rec = qc.archive_queue(rid, reason, category=shelf)
        n = len(rec.get("files") or [])
        print(f"  moved {rid} -> archive/{shelf}/{rid} ({n} 個檔案)")

    # the leftover note that is not a request
    note = qc.REQUESTS_DIR / "push_instructions_20261220.md"
    if note.exists():
        dest = qc.archive_root() / "obsolete" / "push_instructions_20261220"
        dest.mkdir(parents=True, exist_ok=True)
        import shutil
        shutil.move(str(note), str(dest / note.name))
        man = qc.archive_manifest()
        man["push_instructions_20261220"] = {
            "id": "push_instructions_20261220", "category": "obsolete",
            "reason": "首次 git push 的執行步驟說明；push 早已完成（遠端 main 已同步）",
            "moved_at": qc.time.strftime("%Y-%m-%d %H:%M:%S"),
            "files": [{"from": str(note), "to": str(dest / note.name)}],
        }
        qc.archive_root().mkdir(parents=True, exist_ok=True)
        qc.archive_manifest_path().write_text(
            json.dumps({"archived": [man[k] for k in sorted(man)]},
                       ensure_ascii=False, indent=2), encoding="utf-8")
        print("  moved push_instructions_20261220.md -> archive/obsolete/")

    print("\n搬遷完成")
    return 0


if __name__ == "__main__":
    sys.exit(main())
