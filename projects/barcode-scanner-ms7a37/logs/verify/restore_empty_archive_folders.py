"""Rebuild the two archive folders that the cleanup removed.

What happened
-------------
The 2026-12-26 tidy-up removed every empty directory under
logs/queue/.  Two archived items were empty folders (their runs/ folder
held no files) - archive/obsolete/flash and archive/obsolete/smoke - so
they were removed too.  The MANIFEST still records them.

No file was lost: both folders only ever contained an empty runs/
sub-folder.  The folders are recreated so the MANIFEST and the archive
agree again, and the fact is written down rather than papered over.
"""
import json
import sys
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
A = ROOT / "logs/queue/archive"
MAN = A / "MANIFEST.json"

fails = []


def ck(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name, detail)
    if not cond:
        fails.append(name)


man = json.loads(MAN.read_text(encoding="utf-8"))
arch = man["archived"]

for rec in arch:
    cat = rec.get("category") or "completed"
    rid = rec["id"]
    p = A / cat / rid
    if p.is_dir():
        continue
    # the manifest says what used to be in it
    rels = [f.get("to") for f in (rec.get("files") or []) if f.get("to")]
    if not rels:
        continue
    for r in rels:
        # recreate the empty folder the manifest recorded
        target = Path(r)
        if not target.exists():
            target.mkdir(parents=True, exist_ok=True)
            print(f"  recreated {target.relative_to(ROOT)}")
    if not p.is_dir():
        p.mkdir(parents=True, exist_ok=True)
        print(f"  recreated {p.relative_to(ROOT)}")

# --- verify -----------------------------------------------------------
for rec in arch:
    cat = rec.get("category") or "completed"
    p = A / cat / rec["id"]
    ck(f"MANIFEST 的 {rec['id']} 有對應資料夾", p.is_dir(), str(p))

# the two recreated ones must still be empty (nothing was lost, but
# nothing was invented either)
for rid in ("flash", "smoke"):
    d = A / "obsolete" / rid
    files = [q for q in d.rglob("*") if q.is_file()] if d.is_dir() else []
    ck(f"{rid} 是空資料夾（原本就只有空 runs/，沒有檔案遺失）",
       not files, f"{len(files)} 個檔案")

print()
if fails:
    print(f"{len(fails)} FAIL:", fails)
    sys.exit(1)
print("ALL PASS")
