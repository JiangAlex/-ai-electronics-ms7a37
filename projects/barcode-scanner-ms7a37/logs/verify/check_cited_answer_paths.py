"""Check the answer-file paths that DECISIONS.md and the review packs cite.

The runner renames an answer file once it has been used:
    <queue>__<gate>.json  ->  <queue>__<gate>.used<n>.json
(relay_queue.py:1319).  So the original name - the one that the
decision records cite as the source of a ruling - no longer exists.

This script finds every cited path under logs/queue/ that does not
resolve, and shows what the real file is called now.
"""
import json
import re
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
PROJ = ROOT / "projects/barcode-scanner-ms7a37"

# where an answer file may live now
PLACES = [ROOT / "logs/queue/answers"] + [
    p / "answers" for p in
    (ROOT / "logs/queue/archive/completed").glob("*")] + [
    p / "answers" for p in
    (ROOT / "logs/queue/archive/obsolete").glob("*")]

# every .md and .json in the project that cites a logs/queue path
cited: dict[str, list[str]] = {}
for f in list(PROJ.rglob("*.md")) + list(PROJ.rglob("*.json")):
    if "/logs/verify/" in str(f) or "/logs/worklog/" in str(f):
        continue
    # The archive MANIFEST copy is a move record: its paths are the
    # "from -> to" of the tidy-up, i.e. paths inside the archive.  They
    # are not references to a live file.
    if f.name.startswith("queue_archive_MANIFEST"):
        continue
    try:
        txt = f.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        continue
    for m in re.finditer(r"logs/queue/[A-Za-z0-9_\-./{}]*", txt):
        cited.setdefault(m.group(0).rstrip('."\''), []).append(str(f.relative_to(PROJ)))

print(f"引用 logs/queue/ 路徑的來源檔：{len({f for v in cited.values() for f in v})} 個")
print(f"被引用的不同路徑：{len(cited)} 個\n")

broken = []
for path, sources in sorted(cited.items()):
    # strip a trailing glob/placeholder like {gate}
    if "{" in path:
        continue
    rel = path.split("logs/queue/", 1)[1]
    if (ROOT / "logs/queue" / rel).exists():
        continue
    # look for the same basename elsewhere
    base = Path(rel).name
    found = []
    for d in PLACES:
        for p in d.glob(f"*{base.split('.')[0]}*"):
            found.append(str(p.relative_to(ROOT)))
    broken.append((path, sorted(set(sources))[:2], found))

if not broken:
    print("全部可解析")
else:
    print(f"=== {len(broken)} 個引用路徑已失效 ===")
    for path, sources, found in broken:
        print(f"\n  引用: {path}")
        print(f"  出處: {sources}")
        print(f"  現存: {found if found else '（找不到對應檔）'}")

print(f"\n合計失效 {len(broken)} 個")
