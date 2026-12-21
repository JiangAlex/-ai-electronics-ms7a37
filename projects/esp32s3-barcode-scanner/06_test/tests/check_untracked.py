"""What should go into this push, and what should not?

The remote already carries 2271 files, including 65 under logs/
directories. The local work tree has 4 modified files, 60 deletions and
24 untracked entries. This lists the untracked ones in detail, so the
decision about the log trees is made on facts.

Usage: python3 check_untracked.py
"""
from __future__ import annotations

import subprocess
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
SKIP_DIRS = {".git", "05_firmware", "node_modules", "__pycache__"}


def main() -> None:
    r = subprocess.run(["git", "-C", str(ROOT), "ls-files", "--others",
                        "--exclude-standard"], capture_output=True, text=True)
    files = [f for f in r.stdout.splitlines() if f]
    print(f"untracked files (git's own list): {len(files)}")
    print()

    groups: dict[str, list[str]] = {}
    for f in files:
        top = "/".join(f.split("/")[:3]) if f.count("/") >= 2 else f.split("/")[0]
        groups.setdefault(top, []).append(f)

    for top, members in sorted(groups.items()):
        size = sum((ROOT / f).stat().st_size for f in members
                   if (ROOT / f).is_file())
        print(f"== {top}  ({len(members)} files, {size/1e3:.1f} KB)")
        for f in sorted(members)[:25]:
            p = ROOT / f
            kb = p.stat().st_size / 1e3 if p.is_file() else 0
            print(f"    {kb:8.1f} KB  {f}")
        if len(members) > 25:
            print(f"    ... and {len(members)-25} more")
        print()

    print("== the 4 modified files (these are the real change) ==")
    d = subprocess.run(["git", "-C", str(ROOT), "diff", "--stat", "origin/main"],
                       capture_output=True, text=True)
    print(d.stdout)


if __name__ == "__main__":
    main()
