"""Fix the MANIFEST entries whose recorded path is stale.

What happened
-------------
On 2026-12-24 a queue can be re-shelved: it is moved from one shelf
to the other (archive_queue(as_id=...) then a reshelve).  The
MANIFEST keeps the "files" list from the first move, so its "to"
paths still point at the old shelf while the files now live in the
other one.  gate-barcode-scanner-ms7a37-g0 is such a case: it was
moved to obsolete/, then re-shelved to completed/ on 2026-12-24.

The files are all there - only the record is stale.  This script
repairs the record: for every entry whose recorded target no longer
exists, it looks the file up in the other shelf and records where it
really is, plus a note that says why.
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

fixed = 0
for rec in arch:
    cat = rec.get("category") or "completed"
    other = "obsolete" if cat == "completed" else "completed"
    base = Path(rec["id"])
    for f in (rec.get("files") or []):
        to = f.get("to")
        if not to:
            continue
        p = Path(to)
        if p.exists():
            continue
        # where did it really go?
        # The recorded path may name a different shelf than the record's
        # category (that is exactly what a re-shelve does), so take the
        # part after the queue id and look for it under the other shelf.
        marker = f"/{rec['id']}/"
        if marker not in to:
            continue
        tail = to.split(marker, 1)[1]
        # look in both shelves: the record's own category and the other
        # one (a re-shelve moves the files between them)
        for shelf in (cat, other):
            cand = A / shelf / rec["id"] / tail
            if cand.exists():
                f["to"] = str(cand)
                if shelf != cat:
                    f["note"] = ("2026-12-24 re-shelved; the record still "
                                 "pointed at the old shelf")
                else:
                    f["note"] = ("2026-12-24 re-shelved; the record still "
                                 "pointed at the old shelf")
                fixed += 1
                print(f"  fixed {rec['id']}: {tail} -> {shelf}/")
                break
        else:
            print(f"  NOT FOUND {rec['id']}: {tail} "
                  f"(neither {cat} nor {other})")

print(f"\n修正 {fixed} 筆路徑")

MAN.write_text(json.dumps({"archived": [r for r in arch]},
                           ensure_ascii=False, indent=2), encoding="utf-8")

# --- verify -----------------------------------------------------------
man2 = json.loads(MAN.read_text(encoding="utf-8"))
gone = []
for rec in man2["archived"]:
    for f in (rec.get("files") or []):
        to = f.get("to")
        if to and not Path(to).exists():
            gone.append((rec["id"], to))
ck("MANIFEST 記錄的每個檔案都還在", not gone, str(gone[:5]))

folders = [r["id"] for r in man2["archived"]
           if not (A / (r.get("category") or "completed") / r["id"]).is_dir()]
ck("MANIFEST 的每筆都有對應資料夾", not folders, str(folders))

print()
if fails:
    print(f"{len(fails)} FAIL:", fails)
    sys.exit(1)
print("ALL PASS")
