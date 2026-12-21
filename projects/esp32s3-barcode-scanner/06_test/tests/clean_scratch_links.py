"""Keep the scratch symlinks out of the repository.

A helper script that lives in the project tree is run through a symlink
at the repo root, so that `python3 <root>/<name>.py` works from
anywhere. Those symlinks must never be committed.

This removes them from the work tree and from the index, and adds the
rule to .gitignore so a later `git add -A` does not pick them up again.

Usage: python3 clean_scratch_links.py
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
GITIGNORE = ROOT / ".gitignore"

NAMES = (
    "pp.py", "cps.py", "crs.py", "cu.py", "bpp.py", "atr.py", "rlc.py",
    "sc.py", "crl.py", "fwr.py", "cre.py", "pgl.py", "check_pgfw.py",
    "_cal_fww.py", "build_fw.py", "sw.py", "csl.py",
    "stop_api_run.py",
    "check_all_roots_agree.py",
    "check_gateways_have_plugin.py", "check_hook_registered.py",
    "check_plugin_in_fresh_process.py", "check_plugin_not_env.py",
    "check_real_env_untouched.py", "check_remote_state.py",
    "check_remote_logs.py", "reconcile_log_counts.py", "prepare_push.py",
    "show_commit.py", "stage_worktree.py", "check_push_safety.py",
    "build_push_plan.py", "check_untracked.py", "patch_gitignore_logs.py",
    "attach_to_remote.py", "verify_fw_copy.py", "copy_fw_workspace.py",
    "build_fw_in_project.py", "check_fw_workspace.py",
    "check_fw_root_ambiguity.py", "fw_workspace_report.py",
    "refresh_roots.py", "cleanup_probe_project.py",
    "patch_gen_agents_fw_only.py", "check_patch_gen_agents_fw_only.py",
)

RULE = """
# The scratch symlinks that link the helper scripts in
# projects/*/06_test/tests/ to the repo root. They are a convenience for
# running a script from anywhere; they are not part of the repository.
"""


def git(*args: str) -> str:
    r = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True)
    return r.stdout


def main() -> int:
    # One-off files at the repo root that are not part of the
    # workstation: the helper that stops a queued API run, and the
    # commit message file.
    for name in ("csl.py",):
        p = ROOT / name
        if p.is_symlink():
            p.unlink()
    removed = []
    for name in NAMES:
        p = ROOT / name
        if p.is_symlink():
            p.unlink()
            removed.append(name)
    print(f"removed {len(removed)} symlink(s) from the work tree")
    for n in removed:
        print("   ", n)

    # And from the index, if any got in.
    tracked = [f for f in git("ls-files").splitlines() if f in NAMES]
    if tracked:
        subprocess.run(["git", "-C", str(ROOT), "rm", "--cached", "-q", "--"] + tracked,
                       capture_output=True, text=True)
        print(f"removed {len(tracked)} from the index")

    # The rule, so it does not come back.
    text = GITIGNORE.read_text(encoding="utf-8")
    if "scratch symlinks" not in text:
        names = " ".join(NAMES)
        GITIGNORE.write_text(text.rstrip("\n") + "\n" + RULE + f"/{names}\n",
                             encoding="utf-8")
        print("added the rule to .gitignore")

    print()
    print("== the index now ==")
    print(git("status", "--short").strip() or "(clean)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
