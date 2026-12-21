"""Build the push list and check it against the rules.

The rules (owner, 2026-12-20, commit fe253c0 "推送清單改以 git index
為準"):

  * the push list is the git index
  * execution evidence files do not go into git: the raw query dumps
    under logs/verify/qa/raw*/ (one json + one err per query) and the
    other machine output of a run
  * the firmware workspace (05_firmware/repo/) stays out - it has its
    own git history
  * credentials never go in

What stays in:
  * the directory skeleton of logs/ (.gitkeep, README.md)
  * the reports a human reads (the QA report, the evidence json that
    the gate cites)
  * the code and the tests

Usage: python3 build_push_plan.py
"""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")

# The raw per-query dumps of a verification run. One json + one err per
# query; they are machine output, not something a reader needs.
RAW_DUMP = re.compile(r"/logs/verify/qa/raw[^/]*/")

# A whole directory of the same thing.
ARCHIVE = re.compile(r"/logs/verify/qa/_archive")

# The leftovers of an interactive session: probes, dumps, one-off
# inspection scripts.
SCRATCH = re.compile(
    r"/logs/verify/(check_[a-z_]*|dump_status|inspect_pending|probe_write_root|"
    r"enable_write_root_guard)\.py$"
)

# A scratch file at the repo root.
ROOT_SCRATCH = re.compile(r"^(stop_api_run|cu|cps|crs|build_fw|fwr|cre|check_pgfw|_cal_fww)\.py$")


def git(*args: str) -> str:
    r = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True)
    return r.stdout


def classify(path: str) -> str:
    """'keep', 'drop-evidence' or 'drop-scratch'."""
    if path.startswith("projects/") and "/05_" + "firmware/repo/" in path:
        return "drop-firmware"
    if RAW_DUMP.search(path) or ARCHIVE.search(path):
        return "drop-evidence"
    if SCRATCH.search(path) or ROOT_SCRATCH.match(path):
        return "drop-scratch"
    return "keep"


def main() -> None:
    tracked = [f for f in git("diff", "--name-only", "origin/main").splitlines() if f]
    untracked = [f for f in git("ls-files", "--others", "--exclude-standard").splitlines() if f]
    deleted = [f for f in git("diff", "--name-only", "--diff-filter=D", "origin/main").splitlines() if f]

    print("== what the remote carries today that the rules say must go ==")
    remote = [f for f in git("ls-tree", "-r", "--name-only", "origin/main").splitlines() if f]
    stale = [f for f in remote if classify(f) != "keep"]
    print(f"  files on the remote that break the rules: {len(stale)}")
    for f in stale[:20]:
        print(f"     {f}")
    if len(stale) > 20:
        print(f"     ... and {len(stale)-20} more")
    print()

    keep, drop_e, drop_s, drop_fw = [], [], [], []
    for f in tracked + untracked:
        c = classify(f)
        if c == "keep":
            keep.append(f)
        elif c == "drop-evidence":
            drop_e.append(f)
        elif c == "drop-scratch":
            drop_s.append(f)
        else:
            drop_fw.append(f)

    print("== the push list ==")
    print(f"  keep            : {len(keep)}")
    print(f"  drop (evidence) : {len(drop_e)}")
    print(f"  drop (scratch)  : {len(drop_s)}")
    print(f"  drop (firmware) : {len(drop_fw)}")
    print(f"  already deleted : {len(deleted)}")
    print()
    print("  the files that will be added or changed:")
    for f in sorted(keep):
        state = "M" if f in tracked else "A"
        print(f"     {state}  {f}")
    print()
    print("  the files that will be removed from the remote:")
    for f in sorted(stale):
        print(f"     D  {f}")


if __name__ == "__main__":
    main()
