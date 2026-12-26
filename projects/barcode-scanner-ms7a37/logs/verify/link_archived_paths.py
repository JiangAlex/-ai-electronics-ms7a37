"""Keep the cited paths of the archived queues resolvable.

Why
---
Two things broke the paths that the decision records cite as the
source of an owner's ruling:

1. the runner renames an answer file once it has used it
   (<queue>__<gate>.json -> <queue>__<gate>.used<n>.json,
   relay_queue.py:1319), so the original name is gone;
2. archiving a queue moves its request and state into
   archive/<shelf>/<id>/ with the short names request.json /
   state.json, so the old paths under logs/queue/ no longer resolve.

The files are the audit trail of a ruling, so the path must keep
working.  This script drops symlinks at the old paths - no content is
copied, nothing is duplicated, and the archive stays the single copy.

Symlinks are used because they are cheap, keep one copy of the data,
and make the direction obvious (old path -> new home).
"""
import json
import os
import shutil
import sys
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
Q = ROOT / "logs/queue"
sys.path.insert(0, str(ROOT / "projects" / "esp32s3-barcode-scanner" / "06_test"))
import queue_core as qc  # noqa: E402

fails = []


def ck(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name, detail)
    if not cond:
        fails.append(name)


def link(old: Path, new: Path) -> str:
    """(Re)create a symlink at old pointing to new.  Returns a status."""
    if not new.exists():
        return "target missing"
    if old.is_symlink():
        if old.resolve() == new.resolve():
            return "already ok"
        old.unlink()
    elif old.exists():
        return "occupied by a real file"
    rel = os.path.relpath(new, old.parent)
    old.parent.mkdir(parents=True, exist_ok=True)
    old.symlink_to(rel)
    return "linked"


print("=== 1. 已封存佇列：request / state / runner log 的舊路徑 ===")
archived = []
for cat in qc.archive_categories():
    d = qc.archive_root() / cat
    if not d.is_dir():
        continue
    for folder in sorted(d.iterdir()):
        if not folder.is_dir():
            continue
        rid = folder.name
        # only the folders that use the current layout have request.json
        # / state.json; the older ones kept their original names and
        # their old paths still work.
        if (folder / "request.json").exists():
            archived.append((rid, cat, folder))

for rid, cat, folder in archived:
    st = link(Q / "requests" / f"{rid}.json", folder / "request.json")
    ck(f"{rid}: requests/{rid}.json", st in ("linked", "already ok"), st)
    # a folder may legitimately have no state.json (a request that was
    # written but never started); then there is nothing to link.
    if (folder / "state.json").exists():
        st = link(Q / f"{rid}.state.json", folder / "state.json")
        ck(f"{rid}: {rid}.state.json", st in ("linked", "already ok"), st)
    else:
        ck(f"{rid}: 沒有 state.json（未執行過的 request），不需連結", True)

    # the baton logs used to sit in logs/queue/<id>/; they are now in
    # <folder>/runs/.  Link the whole old directory so every cited
    # baton log path keeps resolving.
    runs = folder / "runs"
    if runs.is_dir():
        old_dir = Q / rid
        if old_dir.is_symlink():
            if old_dir.resolve() != runs.resolve():
                old_dir.unlink()
                old_dir.symlink_to(os.path.relpath(runs, old_dir.parent))
        elif old_dir.is_dir():
            # a real directory is still there: link the files into it
            for f in sorted(runs.iterdir()):
                t = old_dir / f.name
                if not t.exists():
                    t.symlink_to(os.path.relpath(f, old_dir))
        else:
            old_dir.symlink_to(os.path.relpath(runs, old_dir.parent))
        ck(f"{rid}: 舊的 {rid}/ 目錄仍可解析", old_dir.exists())

print("\n=== 2. 老闆答案檔：原始名稱要能解析 ===")
# The runner renames the answer file when it uses it.  The original
# name must point at the newest answer of that gate, and the older
# ones stay in the archive.
for cat in qc.archive_categories():
    d = qc.archive_root() / cat
    if not d.is_dir():
        continue
    for folder in sorted(d.iterdir()):
        adir = folder / "answers"
        if not adir.is_dir():
            continue
        files = sorted(adir.glob("*.json"))
        if not files:
            continue
        # group by the base name without the .usedN part, but KEEP the
        # .json suffix: the cited path is "<queue>__<gate>.json" and
        # splitting on ".used" would drop it.
        groups: dict[str, list[Path]] = {}
        for f in files:
            base = f.name.split(".used")[0] + ".json"
            groups.setdefault(base, []).append(f)
        for base, fs in groups.items():
            newest = max(fs, key=lambda p: p.stat().st_mtime)
            old = Q / "answers" / base
            # remove a wrongly named link from an earlier run (the one
            # without the .json suffix)
            stale = Q / "answers" / base[:-len(".json")]
            if stale.is_symlink():
                stale.unlink()
            st = link(old, newest)
            ck(f"{folder.name}: answers/{base}", st in ("linked", "already ok"),
               f"{st} -> {newest.name}")

print("\n=== 3. 引用路徑全部可解析 ===")
cited = {}
for f in list((ROOT / "projects/barcode-scanner-ms7a37").rglob("*.md")) + \
        list((ROOT / "projects/barcode-scanner-ms7a37").rglob("*.json")):
    if "/logs/verify/" in str(f) or "/logs/worklog/" in str(f):
        continue
    try:
        txt = f.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        continue
    import re
    for m in re.finditer(r"logs/queue/[A-Za-z0-9_\-./{}]*", txt):
        cited.setdefault(m.group(0).rstrip('."\''), []).append(f)

broken = []
for path, sources in sorted(cited.items()):
    if "{" in path:
        continue
    rel = path.split("logs/queue/", 1)[1]
    if (Q / rel).exists():
        continue
    broken.append((path, sorted({str(s.relative_to(ROOT)) for s in sources})[:2]))

for path, sources in broken:
    print(f"  仍失效: {path}  ← {sources}")
ck("DECISIONS.md 與審核包引用的 logs/queue 路徑皆可解析",
   not broken, f"{len(broken)} 個仍失效")

print()
if fails:
    print(f"{len(fails)} FAIL:", fails)
    sys.exit(1)
print("ALL PASS")
