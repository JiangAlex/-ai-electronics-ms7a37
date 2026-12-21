"""Which log files are still on the remote, and why.

The owner said the 65 log files the remote carries must go. This lists
what is still there after the preparation, so the difference between
"65 files" and "47 files" is accounted for.

Usage: python3 check_remote_logs.py
"""
from __future__ import annotations

import subprocess
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")


def git(*args: str) -> str:
    r = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True)
    return r.stdout


def main() -> None:
    remote = [f for f in git("ls-tree", "-r", "--name-only", "origin/main").splitlines() if f]
    logs = [f for f in remote if "/logs/" in f or f.startswith("logs/")]

    staged = [f for f in git("diff", "--cached", "--name-only").splitlines() if f]
    staged_logs = [f for f in staged if "/logs/" in f or f.startswith("logs/")]
    deleted = [f for f in git("diff", "--cached", "--name-only", "--diff-filter=D").splitlines() if f]

    print(f"log files on the remote now      : {len(logs)}")
    print(f"log files in the staged change   : {len(staged_logs)}")
    print(f"  of which marked for deletion   : {len([f for f in staged_logs if f in deleted])}")
    print(f"  of which kept (skeleton/report): {len([f for f in staged_logs if f not in deleted])}")
    print()
    print("== kept under logs/ (these stay on the remote) ==")
    for f in sorted(f for f in staged_logs if f not in deleted):
        print(f"   {f}")
    print()
    print("== deleted from the remote ==")
    for f in sorted(f for f in staged_logs if f in deleted):
        print(f"   {f}")


if __name__ == "__main__":
    main()
