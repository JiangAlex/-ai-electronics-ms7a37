"""Stage the real work-tree changes, then verify the index.

After `git reset --soft origin/main` the index still held the old
content, so the edits in the work tree (queue_core.py, web_gui_ms7a37.py,
gen_agents.py, the evidence json) were not part of the change. This
stages what the rules allow and leaves everything else out.

Usage: python3 stage_worktree.py
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
SCRATCH = ("pp.py", "cps.py", "crs.py", "cu.py", "bpp.py", "atr.py", "rlc.py",
           "sc.py", "crl.py", "fwr.py", "cre.py", "pgl.py", "check_pgfw.py",
           "_cal_fww.py", "build_fw.py")


def git(*args: str) -> str:
    r = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True)
    return r.stdout


def main() -> int:
    # The scratch symlinks must not go in.
    for name in SCRATCH:
        p = ROOT / name
        if p.is_symlink() or p.exists():
            try:
                p.unlink()
                print("removed scratch:", name)
            except OSError as e:
                print("could not remove", name, e)

    # Stage every change in the work tree. The .gitignore rules keep the
    # log trees out by themselves.
    r = subprocess.run(["git", "-C", str(ROOT), "add", "-A", "."],
                       capture_output=True, text=True)
    if r.returncode != 0:
        print("git add failed:")
        print(r.stderr)
        return 1

    # The scratch symlink may have been staged above - drop it again.
    subprocess.run(["git", "-C", str(ROOT), "rm", "--cached", "-q", "--ignore-unmatch"]
                   + list(SCRATCH), capture_output=True, text=True)
    # stop_api_run.py is a one-off helper at the repo root, not part of
    # the workstation. It stays on this machine.
    subprocess.run(["git", "-C", str(ROOT), "rm", "--cached", "-q", "--ignore-unmatch",
                    "stop_api_run.py"], capture_output=True, text=True)

    print()
    print("== the change against the remote ==")
    out = git("diff", "--cached", "--name-status", "origin/main").splitlines()
    counts: dict[str, int] = {}
    for line in out:
        code = line.split("\t")[0]
        counts[code[0]] = counts.get(code[0], 0) + 1
    print(f"  added   : {counts.get('A', 0)}")
    print(f"  modified: {counts.get('M', 0)}")
    print(f"  deleted : {counts.get('D', 0)}")
    print(f"  renamed : {counts.get('R', 0)}")
    print()

    print("== the modified files ==")
    for line in out:
        p = line.split("\t")
        if p[0] == "M":
            print(f"   M  {p[1]}")
    print()
    print("== the renamed files ==")
    for line in out:
        p = line.split("\t")
        if p[0].startswith("R"):
            print(f"   R  {p[1]}  ->  {p[2]}")
    print()

    scratch_left = [f for f in git("diff", "--cached", "--name-only", "origin/main").splitlines()
                    if f in SCRATCH]
    if scratch_left:
        print("RESULT: FAIL - scratch files are staged:", scratch_left)
        return 1
    print("RESULT: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
