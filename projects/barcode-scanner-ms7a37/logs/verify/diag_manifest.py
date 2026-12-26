import collections
import json
from pathlib import Path

A = Path("/home/alex_chiang/ai-electronics-ms7a37/logs/queue/archive")
man = json.loads((A / "MANIFEST.json").read_text(encoding="utf-8"))
arch = man["archived"]
print("MANIFEST 筆數:", len(arch))
print("category 分佈:", collections.Counter(r.get("category") for r in arch))

missing = []
for rec in arch:
    cat = rec.get("category") or "completed"
    p = A / cat / rec["id"]
    if not p.is_dir():
        missing.append((rec["id"], cat))
print("指向不存在資料夾:", missing)

for rec in arch:
    if rec.get("id") in ("flash", "smoke"):
        print(json.dumps(rec, ensure_ascii=False, indent=1)[:900])

# what folders actually exist
for cat in ("completed", "obsolete"):
    d = A / cat
    if d.is_dir():
        for p in sorted(d.iterdir()):
            if p.is_dir() and not any(
                    (A / c / p.name).is_dir() for c in ("completed", "obsolete")):
                print("  未在 MANIFEST 的資料夾:", cat, p.name)
