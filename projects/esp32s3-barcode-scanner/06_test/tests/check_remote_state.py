"""What is already on the remote, and what would change?

Usage: python3 check_remote_state.py
"""
from __future__ import annotations

import subprocess
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
FW = "/05_" + "firmware/repo/"


def git(*args: str) -> str:
    r = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True)
    return r.stdout


def main() -> None:
    remote = git("ls-tree", "-r", "--name-only", "origin/main").splitlines()
    print(f"== remote origin/main ==")
    print(f"  files: {len(remote)}")
    logs = [f for f in remote if "/logs/" in f or f.startswith("logs/")]
    print(f"  files under a logs/ directory: {len(logs)}")
    for f in logs[:25]:
        print(f"     {f}")
    if len(logs) > 25:
        print(f"     ... and {len(logs)-25} more")
    print()

    fw = [f for f in remote if FW in f]
    print(f"  firmware workspace files on the remote: {len(fw)}")
    print()

    print("== what the local work tree adds or changes ==")
    diff = git("diff", "--name-status", "origin/main").splitlines()
    added = [d for d in diff if d.startswith("A")]
    modified = [d for d in diff if d.startswith("M")]
    deleted = [d for d in diff if d.startswith("D")]
    print(f"  added   : {len(added)}")
    print(f"  modified: {len(modified)}")
    print(f"  deleted : {len(deleted)}")
    print()
    print("  added:")
    for d in added:
        print(f"     {d}")
    print()
    print("  modified:")
    for d in modified:
        print(f"     {d}")
    print()
    print("  deleted:")
    for d in deleted:
        print(f"     {d}")
    print()

    untracked = git("status", "--porcelain", "--untracked-files=normal").splitlines()
    ut = [u for u in untracked if u.startswith("??")]
    print(f"== untracked (not staged, not on the remote) : {len(ut)} ==")
    for u in ut[:40]:
        print(f"   {u}")
    if len(ut) > 40:
        print(f"   ... and {len(ut)-40} more")


if __name__ == "__main__":
    main()
