"""Reconcile the counts: 65 log files on the remote, 46 marked for deletion.

Which of the 65 are handled, and which are not?

Usage: python3 reconcile_log_counts.py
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

    staged = [f for f in git("diff", "--cached", "--name-status", "origin/main").splitlines() if f]
    by_file: dict[str, str] = {}
    for line in staged:
        parts = line.split("\t")
        code = parts[0]
        if code.startswith("R"):
            by_file[parts[2]] = "R"      # the new name
            by_file[parts[1]] = "R"      # the old name
        else:
            by_file[parts[1]] = code

    print(f"log files on the remote: {len(logs)}")
    print()
    unaccounted = []
    for f in sorted(logs):
        code = by_file.get(f)
        if code is None:
            unaccounted.append(f)
        elif code == "D":
            pass
        else:
            pass
    print(f"marked for deletion : {len([f for f in logs if by_file.get(f) == 'D'])}")
    print(f"unchanged           : {len([f for f in logs if by_file.get(f) is None])}")
    print(f"added or modified   : {len([f for f in logs if by_file.get(f) in ('A', 'M', 'R')])}")
    print()
    print("== the log files the staged change does not touch ==")
    for f in logs:
        if by_file.get(f) is None:
            print(f"   {f}")


if __name__ == "__main__":
    main()
