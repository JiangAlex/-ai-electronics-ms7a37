"""Set up the push: the index is the push list, and logs/ is cleaned up.

Owner (2026-12-21): only the code and the tests go into git. Under a
logs/ directory only the skeleton (.gitkeep, README.md) and the reports
a human reads stay. The 65 log files the remote carries today are
removed from it.

The firmware workspace keeps its own history and stays out.

Usage: python3 prepare_push.py [--dry-run]
"""
from __future__ import annotations

import fnmatch
import subprocess
import sys
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")

# Under a logs/ directory: keep only the skeleton and the readable
# reports. Everything else is a machine artefact of one run.
KEEP_IN_LOGS = {
    ".gitkeep",
    "README.md",
    # reports a human reads
    "parts_verify_report_20261220.md",
    "fw_build_check_20261220_v0.1.md",
    "parts_lookup_evidence.json",
    "parts_lookup_evidence.md",
    "ds_migration_report.md",
    "pg_migration_20261219.md",
    "gate_start_from_web_20261220.md",
    "g0_plan_20261221.md",
    "parts_verify_20261220_queue_ms7a37-parts-verify-1.md",
}

# The G0-G2 gate queue (2026-12-24) writes a per-gate evidence trail
# under logs/: the dispatch plan of the gate, the QA reports, the PM
# review verdicts and the approval audit trail. These are the readable
# reports a reviewer needs and GATES.md cites them, so they stay.
#
# The rule is: under logs/ keep the skeleton and the reports, drop the
# machine artefacts (raw dumps, archives, one-off probes). The whitelist
# used to be a hand-written list of file names; it cannot enumerate a
# per-gate trail that grows with every gate, so it is expressed as a
# pattern over the path instead.
LOG_KEEP_PATTERNS = (
    "dispatch/*.md",
    "verify/qa/queue_*_qa*.json",
    "verify/queue_*_review_*.json",
    "verify/*.md",
    "verify/*.json",
    "verify/cst328_addr_proof/*",
    "gate_approvals.jsonl",
)

# Directories that are never pushed at all. The paths are relative to
# the logs/ directory, i.e. they are matched against the tail of the
# path below logs/ - not against the full path. (They used to carry a
# "/logs/" prefix and therefore never matched anything.)
DROP_DIRS = (
    "verify/qa/raw",
    "verify/qa/raw_rd",
    "verify/qa/_archive",
    "verify/guardtest",
    "verify/pm_probe",
    "queue_smoke",
)

# One-off inspection scripts that were left in logs/verify/.
SCRATCH = {
    "check_homoglyph.py",
    "check_stage_pos.py",
    "check_waiting_owner.py",
    "dump_status.py",
    "enable_write_root_guard.py",
    "inspect_pending.py",
    "patch_gen_agents_restart.py",
    "probe_write_root.py",
    "status_dump.json",
}


def git(*args: str) -> str:
    r = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True)
    return r.stdout


def keep_log_file(rel: str) -> bool:
    """True when a file under a logs/ directory may be pushed."""
    parts = rel.split("/")
    try:
        i = parts.index("logs")
    except ValueError:
        return True  # not under logs/
    tail = "/".join(parts[i + 1:])
    if any(tail.startswith(d.lstrip("/")) for d in DROP_DIRS):
        return False
    name = parts[-1]
    if name in SCRATCH:
        return False
    if name in KEEP_IN_LOGS:
        return True
    # fnmatch's "*" crosses a "/", so "verify/*.json" would also match
    # "verify/qa/raw/x.json" and let a dropped directory back in. The
    # pattern is therefore matched against each path segment on its
    # own: a "*" never reaches into a subdirectory.
    segs = tail.split("/")
    for pat in LOG_KEEP_PATTERNS:
        pat_segs = pat.split("/")
        if len(pat_segs) != len(segs):
            continue
        if all(fnmatch.fnmatch(s, p) for s, p in zip(segs, pat_segs)):
            return True
    return False


def main() -> int:
    dry = "--dry-run" in sys.argv

    tracked = [f for f in git("ls-files").splitlines() if f]
    untracked = [f for f in git("ls-files", "--others", "--exclude-standard").splitlines() if f]
    remote = [f for f in git("ls-tree", "-r", "--name-only", "origin/main").splitlines() if f]

    # What to remove from the remote: anything under logs/ that the
    # rules no longer allow.
    remove = [f for f in remote if not keep_log_file(f)]
    # What to add or keep.
    add = [f for f in untracked if keep_log_file(f)]

    print("== the plan ==")
    print(f"  files to add        : {len(add)}")
    print(f"  files to remove     : {len(remove)}")
    print(f"  files already there : {len([f for f in remote if keep_log_file(f)])}")
    print()

    if dry:
        print("== would be added ==")
        for f in sorted(add):
            print(f"   A  {f}")
        print()
        print("== would be removed ==")
        for f in sorted(remove):
            print(f"   D  {f}")
        print()
        print("RESULT: dry run, nothing changed")
        return 0

    # 1. remove from the index the files that must not be tracked
    for f in remove:
        subprocess.run(["git", "-C", str(ROOT), "rm", "--cached", "-q", "--", f],
                       capture_output=True, text=True)
    print(f"removed {len(remove)} file(s) from the index")

    # 2. add the new files that are allowed
    if add:
        subprocess.run(["git", "-C", str(ROOT), "add", "--"] + add,
                       capture_output=True, text=True)
        print(f"added {len(add)} file(s) to the index")

    # 3. the index must not contain anything the rules forbid
    staged = [f for f in git("diff", "--cached", "--name-only").splitlines() if f]
    bad = [f for f in staged if not keep_log_file(f)]
    # the deleted ones are still listed as deleted - that is fine
    bad = [f for f in bad if f not in remove]
    if bad:
        print("RESULT: FAIL - forbidden files are still staged:")
        for f in bad:
            print("   ", f)
        return 1

    print()
    print("index size:", len([f for f in git("diff", "--cached", "--name-only").splitlines() if f]))
    print("RESULT: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
