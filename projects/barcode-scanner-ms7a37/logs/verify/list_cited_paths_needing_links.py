"""List the logs/queue paths that the project documents actually cite.

Only these need to stay resolvable.  The archive resolver
(queue_core.state_path / request_path) already finds the files on its
own, so a symlink for every archived queue is noise - it puts 40+
links back into the working directory, which is exactly the mess the
owner complained about.

This script prints, per cited path, the file it should point at.
"""
import re
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
Q = ROOT / "logs/queue"
PROJ = ROOT / "projects/barcode-scanner-ms7a37"
ARCH = Q / "archive"

# the archived folders and what is inside them
def find_in_archive(rel: str) -> Path | None:
    """rel is relative to logs/queue, e.g. 'gate-x/09_G3-work-8.log'."""
    parts = rel.split("/")
    # try <arch>/<cat>/<id>/<rest>
    for cat in ("completed", "obsolete"):
        base = ARCH / cat
        if not base.is_dir():
            continue
        for folder in base.iterdir():
            if not folder.is_dir():
                continue
            if folder.name != parts[0]:
                continue
            for cand in (folder / "runs" / "/".join(parts[1:]),
                         folder / "/".join(parts[1:])):
                if cand.exists():
                    return cand
            if len(parts) == 1:
                for cand in (folder / "state.json", folder / "request.json"):
                    if cand.exists():
                        return cand
    return None


cited: dict[str, set[str]] = {}
for f in list(PROJ.rglob("*.md")) + list(PROJ.rglob("*.json")):
    if "/logs/verify/" in str(f) or "/logs/worklog/" in str(f):
        continue
    try:
        txt = f.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        continue
    for m in re.finditer(r"logs/queue/[A-Za-z0-9_\-./{}]*", txt):
        cited.setdefault(m.group(0).rstrip('."\''), set()).add(
            str(f.relative_to(PROJ)))

print(f"被引用的不同路徑：{len(cited)}\n")
need = []
for path, sources in sorted(cited.items()):
    if "{" in path:
        continue
    rel = path.split("logs/queue/", 1)[1]
    if (Q / rel).exists():
        continue
    target = find_in_archive(rel)
    if target is None:
        print(f"  無對應檔: {path}  ← {sorted(sources)[:2]}")
        continue
    need.append((path, target, sorted(sources)))
    print(f"  需要連結: {path}")
    print(f"        -> {target.relative_to(ROOT)}")

print(f"\n需要 symlink 的路徑：{len(need)} 個")
