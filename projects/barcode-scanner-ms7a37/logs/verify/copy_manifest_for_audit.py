"""Copy the queue archive MANIFEST into the project for the audit trail.

Why
---
.gitignore keeps logs/* out of the repository (the queue's working
state is machine-local).  But the MANIFEST is the record of where
every archived file went - it is the evidence that the 2026-12-26
tidy-up moved things instead of deleting them.  That belongs with the
project, so it is copied (not moved) into logs/bak/ where the
project's own exceptions apply.

The queue copy stays in place; the archive itself remains local.
"""
import json
import shutil
import sys
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
SRC = ROOT / "logs/queue/archive/MANIFEST.json"
DST = ROOT / "projects/barcode-scanner-ms7a37/logs/bak/queue_archive_MANIFEST_20251226.json"

fails = []


def ck(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name, detail)
    if not cond:
        fails.append(name)


ck("來源 MANIFEST 存在", SRC.exists(), str(SRC))
man = json.loads(SRC.read_text(encoding="utf-8"))
arch = man.get("archived") or []
ck("MANIFEST 有內容", bool(arch), f"{len(arch)} 筆")

DST.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(SRC, DST)
ck("已複製到專案 logs/bak/", DST.exists(), str(DST))

back = json.loads(DST.read_text(encoding="utf-8"))
ck("複製後內容一致",
   len(back.get("archived") or []) == len(arch))

# every entry must point at a folder that exists
A = ROOT / "logs/queue/archive"
missing = [r["id"] for r in arch
           if not (A / (r.get("category") or "completed") / r["id"]).is_dir()]
ck("每筆都有對應的 archive 資料夾", not missing, str(missing))

# every moved file must still be readable
gone = []
for r in arch:
    for f in (r.get("files") or []):
        to = f.get("to")
        if to and not Path(to).exists():
            gone.append(to)
ck("被搬走的每個檔案都還在", not gone, str(gone[:5]))

print()
if fails:
    print(f"{len(fails)} FAIL:", fails)
    sys.exit(1)
print("ALL PASS")
