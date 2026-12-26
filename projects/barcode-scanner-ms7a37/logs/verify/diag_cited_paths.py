import re
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
Q = ROOT / "logs/queue"
PROJ = ROOT / "projects/barcode-scanner-ms7a37"

cited = {}
for f in list(PROJ.rglob("*.md")) + list(PROJ.rglob("*.json")):
    if "/logs/verify/" in str(f) or "/logs/worklog/" in str(f):
        continue
    try:
        txt = f.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        continue
    for m in re.finditer(r"logs/queue/[A-Za-z0-9_\-./{}]*", txt):
        cited.setdefault(m.group(0).rstrip('."\''), []).append(f)

for path, sources in sorted(cited.items()):
    if "{" in path:
        continue
    rel = path.split("logs/queue/", 1)[1]
    p = Q / rel
    ok = p.exists()
    print(f"{'OK ' if ok else 'BAD'} {path}")
    if not ok:
        print(f"     exists={p.exists()} is_symlink={p.is_symlink()}")
        parent = p.parent
        print(f"     parent exists={parent.exists()} dir={parent.is_dir()}")
        for sib in sorted(parent.glob("*"))[:6]:
            print(f"       sibling: {sib.name} exists={sib.exists()}")
        break
