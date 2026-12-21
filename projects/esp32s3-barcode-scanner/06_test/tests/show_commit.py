"""The commit this push would create, in full.

Shows every file that goes in and every file that comes out, so the
commit can be reviewed before it is made.

Usage: python3 show_commit.py
"""
from __future__ import annotations

import subprocess
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")


def git(*args: str) -> str:
    r = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True)
    return r.stdout


def main() -> None:
    out = git("diff", "--cached", "--name-status", "origin/main").splitlines()
    added, modified, deleted, renamed = [], [], [], []
    for line in out:
        p = line.split("\t")
        code = p[0]
        if code.startswith("R"):
            renamed.append((p[1], p[2]))
        elif code == "A":
            added.append(p[1])
        elif code == "M":
            modified.append(p[1])
        elif code == "D":
            deleted.append(p[1])

    print(f"added    : {len(added)}")
    print(f"modified : {len(modified)}")
    print(f"deleted  : {len(deleted)}")
    print(f"renamed  : {len(renamed)}")
    print()

    print("== added ==")
    for f in sorted(added):
        print(f"   A  {f}")
    print()
    print("== modified ==")
    for f in sorted(modified):
        print(f"   M  {f}")
    print()
    print("== renamed ==")
    for a, b in renamed:
        print(f"   R  {a}  ->  {b}")
    print()
    print(f"== deleted ({len(deleted)}) ==")
    for f in sorted(deleted):
        print(f"   D  {f}")


if __name__ == "__main__":
    main()
