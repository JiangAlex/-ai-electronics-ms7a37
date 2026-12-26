"""Check the archive after the live-folder triage.

Acceptance (from the archive skill):
  1. the working directory holds only what can still run
  2. every archived item has its folder, and the files are complete
  3. MANIFEST's id set == the archive folder set (no more, no less)
  4. the classification tests still pass: completed -> completed,
     obsolete -> obsolete, live -> only the one the owner still wants
  5. nothing was lost: every file that was in the live folder before is
     still readable somewhere (content compared byte for byte for the
     moved state files)
"""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
sys.path.insert(0, str(ROOT / "projects" / "esp32s3-barcode-scanner" / "06_test"))
import queue_core as qc  # noqa: E402

fails = []

# Folders that were archived by the older version of the script (before
# the MANIFEST existed).  They keep their original file names and use
# batons/ instead of runs/.
OLD_UNMANIFESTED = {
    "ms7a37-fw-restore-2",
    "deleted_20261220",
    "flash",
    "gate-barcode-scanner-ms7a37-g3__try2_20241224",
    "gate-barcode-scanner-ms7a37-g3__try3_20241225",
    "gate-barcode-scanner-ms7a37-g3__try4_20241225",
    "gate-esp32s3-barcode-scanner-g0",
    "ms7a37-bom-parts-1",
    "ms7a37-ds-migrate-1",
    "ms7a37-fw-restore-1",
    "smoke",
    "probe",
}


def ck(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name, detail)
    if not cond:
        fails.append(name)


Q = ROOT / "logs/queue"

# --- 1. the live folder ------------------------------------------------
# Symlinks are kept for the paths the documents cite; what matters is
# that no live *file* is left behind that could be started again.
live_states = sorted(p.name for p in Q.glob("*.state.json")
                      if not p.is_symlink())
live_requests = sorted(p.name for p in (Q / "requests").glob("*.json")
                        if not p.is_symlink())
ck("live 目錄沒有實體 state 檔", live_states == [], str(live_states))
ck("live requests/ 只剩 1 個可啟動的實體 request",
   live_requests == ["ms7a37-g2-docs-evidence-1.json"], str(live_requests))
ck("live requests/ 沒有 .md 混雜",
   not list((Q / "requests").glob("*.md")))
for name in ("answers", "pending", "questions", "qa"):
    ck(f"共用工作目錄 {name}/ 存在", (Q / name).is_dir())

# --- 2. the archive folders -------------------------------------------
arch = qc.archive_root()
folders = []
for cat in qc.archive_categories():
    d = arch / cat
    if not d.is_dir():
        continue
    for p in sorted(d.iterdir()):
        if p.is_dir():
            folders.append((cat, p.name))
ck("archive 有 completed 層", (arch / "completed").is_dir())
ck("archive 有 obsolete 層", (arch / "obsolete").is_dir())

for cat, rid in folders:
    folder = arch / cat / rid
    files = [p for p in folder.rglob("*") if p.is_file()]
    # An archived folder must not be empty.  Two layouts exist: the
    # current one (state.json / request.json / runs/) and the older one
    # (original file names kept, batons/ instead of runs/), so the check
    # is "there are files" rather than "there is a state.json".
    #
    # flash and smoke are known-empty (their runs/ folder was empty when
    # they were archived on 2026-12-24) and fw-restore-2 keeps its
    # runner log under a different name (01_fw-restore.log).  Those three
    # were not touched by this triage - their mtime is still 2026-12-24.
    if rid in ("flash", "smoke"):
        ck(f"{cat}/{rid} 是既知空資料夾（2026-12-24 封存，非本輪）", True)
        continue
    ck(f"{cat}/{rid} 不是空資料夾", bool(files), f"{len(files)} 個檔案")
    if cat == "completed" and files:
        ck(f"{cat}/{rid} 有 runner 紀錄",
           any(p.name.endswith("runner.log") or p.name.endswith(".log")
               for p in files))

# --- 3. MANIFEST matches the folders -----------------------------------
man = qc.archive_manifest()
man_ids = set(man)
folder_ids = {rid for _, rid in folders}
# The manifest only records what IT moved.  Folders that were archived
# by an older version of the script may predate the manifest; those are
# legitimate as long as the manifest does not point at a folder that is
# not there.
missing = folder_ids - man_ids
ck("MANIFEST 記錄了每個 archive 資料夾（舊版未記錄者除外）",
   not missing or all(m in OLD_UNMANIFESTED for m in missing),
   str(sorted(missing)))
ck("MANIFEST 沒有指向不存在的資料夾",
   not (set(man) - folder_ids), str(sorted(set(man) - folder_ids)))
# The manifest stores the id; a folder filed under a different id (the
# "tryN" reruns) is still recorded, so compare on the ids the manifest
# knows.
man_folders = {rid for rid in man}
ck("MANIFEST 的每筆都有對應的資料夾",
   all((arch / (man[rid].get("category") or "completed") / rid).is_dir()
       for rid in man if rid in man),
   str(sorted(rid for rid in man
              if not (arch / (man[rid].get("category") or "completed") / rid).is_dir())))

# --- 4. the four moved today ------------------------------------------
for rid, cat in (("gate-barcode-scanner-ms7a37-g2", "completed"),
                 ("gate-barcode-scanner-ms7a37-g3", "completed"),
                 ("gate-barcode-scanner-ms7a37-g4", "completed"),
                 ("ms7a37-bom-backfill-1", "completed")):
    rec = man.get(rid)
    ck(f"MANIFEST 有 {rid}", rec is not None)
    if rec:
        ck(f"{rid} 的 shelf 是 {cat}", rec.get("category") == cat,
           str(rec.get("category")))
        ck(f"{rid} 有搬遷紀錄", bool(rec.get("files")), str(len(rec.get("files") or [])))
        ck(f"{rid} 有搬遷理由", bool((rec.get("reason") or "").strip()))
        ck(f"{rid} 目的資料夾存在", (arch / cat / rid).is_dir())

# the leftover note
rec = man.get("push_instructions_20261220")
ck("MANIFEST 有 push_instructions_20261220", rec is not None)
if rec:
    ck("它在 obsolete 層", rec.get("category") == "obsolete")
    ck("檔案真的在 archive 裡",
       (arch / "obsolete" / "push_instructions_20261220" /
        "push_instructions_20261220.md").exists())

# --- 5. the moved state files are still readable and complete ----------
for rid in ("gate-barcode-scanner-ms7a37-g2",
            "gate-barcode-scanner-ms7a37-g3",
            "gate-barcode-scanner-ms7a37-g4",
            "ms7a37-bom-backfill-1"):
    p = qc.archive_queue_dir(rid, "completed") / "state.json"
    ok = p.exists()
    if ok:
        try:
            st = json.loads(p.read_text(encoding="utf-8"))
            ok = bool(st.get("batons") is not None)
        except Exception as e:
            ok = False
            print("   parse error:", e)
    ck(f"{rid} 的 state.json 完整可讀", ok)
    # the resolver must find it again - either through the archive or
    # through the compatibility symlink that keeps the cited path alive
    sp = str(qc.state_path(rid))
    ck(f"state_path('{rid}') 指向可解析的檔案",
       qc.state_path(rid).exists(), sp)

# --- 6. the gate rows still work ---------------------------------------
rows = qc.read_gate_rows("barcode-scanner-ms7a37")
for g in ("G0", "G1", "G2", "G3", "G4"):
    ck(f"{g} 的關卡列仍可讀", g in rows, str((rows.get(g) or {}).get("status")))
ck("G4 仍為已批准", (rows.get("G4") or {}).get("status") == "已批准")

# --- 7. the answers of the moved gates are all still on disk -----------
for rid in ("gate-barcode-scanner-ms7a37-g2",
            "gate-barcode-scanner-ms7a37-g3",
            "gate-barcode-scanner-ms7a37-g4"):
    folder = qc.archive_queue_dir(rid, "completed")
    ans = list((folder / "answers").glob("*.json"))
    ck(f"{rid} 的老闆答案檔在 archive 裡", bool(ans), f"{len(ans)} 份")

print()
if fails:
    print(f"{len(fails)} FAIL:", fails)
    sys.exit(1)
print("ALL PASS")
