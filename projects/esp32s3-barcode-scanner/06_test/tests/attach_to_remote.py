"""Attach the local branch to the remote history, then stage the change.

The local repository has no commit at all - the index was built from
scratch - so "git diff --cached" compares against the empty tree and a
deletion cannot be expressed. The remote carries 6 commits; this puts
the local main branch on top of origin/main so the real diff (64 added,
46 deleted, 1 renamed) is what gets committed.

Nothing is pushed here; the push is a separate, explicit step.

Usage: python3 attach_to_remote.py
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")


def git(*args: str, check: bool = True) -> subprocess.CompletedProcess:
    r = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True)
    if check and r.returncode != 0:
        print("git", " ".join(args), "failed:")
        print(r.stdout)
        print(r.stderr)
        sys.exit(1)
    return r


def main() -> int:
    head = git("rev-parse", "--verify", "HEAD", check=False)
    if head.returncode == 0:
        print("the local branch already has commits")
    else:
        print("the local branch has no commits - attaching it to origin/main")
        # Point the branch at the remote history without touching the
        # working tree or the index.
        git("reset", "--soft", "origin/main")
        print("  local main now points at:", git("rev-parse", "--short", "HEAD").stdout.strip())

    print()
    print("== the change against the remote ==")
    r = git("diff", "--cached", "--name-status", "origin/main")
    counts: dict[str, int] = {}
    for line in r.stdout.splitlines():
        if not line.strip():
            continue
        code = line.split("\t")[0]
        counts[code[:1]] = counts.get(code[:1], 0) + 1
    print(f"  added   : {counts.get('A', 0)}")
    print(f"  modified: {counts.get('M', 0)}")
    print(f"  deleted : {counts.get('D', 0)}")
    print(f"  renamed : {counts.get('R', 0)}")
    print()

    print("== the log files that go away from the remote ==")
    d = git("diff", "--cached", "--name-only", "--diff-filter=D", "origin/main").stdout.splitlines()
    for f in d:
        print(f"   D  {f}")
    print()
    print(f"total deleted from the remote: {len(d)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
