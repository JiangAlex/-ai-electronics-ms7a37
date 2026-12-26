"""Keep only the links that the project documents actually cite.

Why
---
Archiving a queue moves its files, and the runner renames an answer
file when it uses it (<queue>__<gate>.json -> <queue>__<gate>.usedN.json,
relay_queue.py:1319).  The decision records cite those paths as the
source of an owner's ruling, so the cited path must keep resolving.

But linking EVERY archived queue puts 40+ symlinks back into the
working directory - which is exactly the mess the owner complained
about ("看起來很亂").  The archive resolver (queue_core.state_path /
request_path) already finds the files on its own, so a link is only
needed where a document points at a path.

This script therefore:
  1. finds every logs/queue/... path the project documents cite
  2. creates a symlink ONLY for those, pointing into the archive
  3. removes every symlink in logs/queue/ that no document cites

Nothing is copied and nothing is deleted: the archive keeps the only
copy of every byte.
"""
import os
import re
import shutil
import sys
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
Q = ROOT / "logs/queue"
PROJ = ROOT / "projects/barcode-scanner-ms7a37"
sys.path.insert(0, str(ROOT / "projects" / "esp32s3-barcode-scanner" / "06_test"))
import queue_core as qc  # noqa: E402

fails = []


def ck(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name, detail)
    if not cond:
        fails.append(name)


def cited_paths() -> set[str]:
    """The logs/queue/... paths the project documents point at."""
    out: set[str] = set()
    for f in list(PROJ.rglob("*.md")) + list(PROJ.rglob("*.json")):
        if "/logs/verify/" in str(f) or "/logs/worklog/" in str(f):
            continue
        # The archive MANIFEST copy is a move record; its paths point
        # inside the archive and are not references to a live file.
        if f.name.startswith("queue_archive_MANIFEST"):
            continue
        try:
            txt = f.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        for m in re.finditer(r"logs/queue/[A-Za-z0-9_\-./{}]*", txt):
            p = m.group(0).rstrip('."\'')
            if "{" not in p:
                out.add(p)
    return out


def find_in_archive(rel: str) -> Path | None:
    """Where the file behind a cited path now lives."""
    parts = rel.split("/")
    for cat in qc.archive_categories():
        base = qc.archive_root() / cat
        if not base.is_dir():
            continue
        for folder in sorted(base.iterdir()):
            if not folder.is_dir() or folder.name != parts[0]:
                continue
            if len(parts) == 1:
                for cand in (folder / "state.json", folder / "request.json"):
                    if cand.exists():
                        return cand
                continue
            for cand in (folder / "runs" / "/".join(parts[1:]),
                         folder / "/".join(parts[1:])):
                if cand.exists():
                    return cand
    # the answer files are grouped by base name
    name = Path(parts[-1]).name
    for cat in qc.archive_categories():
        base = qc.archive_root() / cat
        if not base.is_dir():
            continue
        for folder in sorted(base.iterdir()):
            adir = folder / "answers"
            if not adir.is_dir():
                continue
            stem = name.split(".used")[0]
            cands = [f for f in adir.glob(f"{stem}*") if f.suffix == ".json"]
            if cands:
                return max(cands, key=lambda p: p.stat().st_mtime)
    return None


def main() -> int:
    cited = cited_paths()
    print(f"專案文件引用了 {len(cited)} 個 logs/queue 路徑\n")

    # --- 1. make the cited paths resolve -------------------------------
    made = 0
    for path in sorted(cited):
        rel = path.split("logs/queue/", 1)[1]
        old = Q / rel
        if old.exists():
            continue
        target = find_in_archive(rel)
        if target is None:
            print(f"  無對應檔（略過）: {path}")
            continue
        old.parent.mkdir(parents=True, exist_ok=True)
        old.symlink_to(os.path.relpath(target, old.parent))
        made += 1
        print(f"  linked {path} -> {target.relative_to(ROOT)}")
    print(f"\n新建連結 {made} 個")

    # --- 2. remove the links nobody cites ------------------------------
    removed = 0
    for p in list(Q.rglob("*")):
        if not p.is_symlink():
            continue
        # a link is worth keeping when the path it provides is cited
        provided = str(p.relative_to(Q))
        keep = False
        for c in cited:
            rel = c.split("logs/queue/", 1)[1]
            if rel == provided or rel.startswith(provided.rstrip("/") + "/"):
                keep = True
                break
        if keep:
            continue
        # a directory link is worth keeping only if a cited path goes
        # through it
        p.unlink()
        removed += 1
    # remove the now-empty real directories that only held links.
    # The shared work directories (answers/, pending/, questions/, qa/)
    # are NOT removed: the tools write into them without creating them
    # first, so removing them would break the next run.  The archive is
    # NOT touched either: an archived item may legitimately be an empty
    # folder (flash, smoke), and the MANIFEST records it.
    KEEP_DIRS = {"answers", "pending", "questions", "qa", "archive",
                 "requests"}
    for p in sorted(Q.rglob("*"), reverse=True):
        if p.is_dir() and not p.is_symlink() and p != Q:
            if p.name in KEEP_DIRS or p.parent.name in KEEP_DIRS:
                continue
            if "archive" in p.relative_to(Q).parts:
                continue
            try:
                if not any(p.iterdir()):
                    p.rmdir()
            except OSError:
                pass
    # make sure the shared work directories exist
    for name in ("answers", "pending", "questions", "qa"):
        (Q / name).mkdir(parents=True, exist_ok=True)
    print(f"移除多餘連結 {removed} 個")

    # --- 3. verify -----------------------------------------------------
    broken = [c for c in sorted(cited) if not (Q / c.split("logs/queue/", 1)[1]).exists()]
    ck("所有被引用的 logs/queue 路徑皆可解析", not broken, str(broken))

    real_states = [p.name for p in Q.glob("*.state.json") if not p.is_symlink()]
    ck("live 沒有實體 state 檔", real_states == [], str(real_states))
    real_req = [p.name for p in (Q / "requests").glob("*.json") if not p.is_symlink()]
    ck("live requests/ 只剩可啟動的 request",
       real_req == ["ms7a37-g2-docs-evidence-1.json"], str(real_req))
    links = [p for p in Q.rglob("*") if p.is_symlink()]
    print(f"\nlive 目錄現況：{len(links)} 個 symlink（都是文件引用的路徑）")

    print()
    if fails:
        print(f"{len(fails)} FAIL:", fails)
        return 1
    print("ALL PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
