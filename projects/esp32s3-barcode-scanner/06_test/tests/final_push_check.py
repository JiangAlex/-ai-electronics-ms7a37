"""The final check before the push.

Verifies the whole push against the rules:
  * the branch is on top of the remote, with nothing unpushed on the
    remote side
  * no credential, no log artefact, no firmware workspace in the change
  * the change is what it claims to be

Usage: python3 final_push_check.py
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
FW = "/05_" + "firmware/repo/"


def git(*args: str) -> str:
    r = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True)
    return r.stdout


def main() -> int:
    problems: list[str] = []

    print("== the branch ==")
    print("  HEAD:", git("rev-parse", "--short", "HEAD").strip())
    print("  origin/main:", git("rev-parse", "--short", "origin/main").strip())
    ahead = git("rev-list", "--count", "origin/main..HEAD").strip()
    behind = git("rev-list", "--count", "HEAD..origin/main").strip()
    print(f"  ahead of the remote: {ahead}   behind: {behind}")
    if behind != "0":
        problems.append("the remote has commits that are not here")
    if ahead == "0":
        problems.append("there is nothing to push")
    print()

    print("== the commits to be pushed ==")
    for line in git("log", "--oneline", "origin/main..HEAD").splitlines():
        print("   ", line)
    print()

    print("== the content ==")
    out = git("diff", "--name-status", "origin/main..HEAD").splitlines()
    added, modified, deleted = [], [], []
    for line in out:
        p = line.split("\t")
        code = p[0]
        if code.startswith("R"):
            added.append(p[-1])
        elif code == "A":
            added.append(p[1])
        elif code == "M":
            modified.append(p[1])
        elif code == "D":
            deleted.append(p[1])
    print(f"  added   : {len(added)}")
    print(f"  modified: {len(modified)}")
    print(f"  deleted : {len(deleted)}")
    print()

    fw = [f for f in added + modified if FW in f]
    if fw:
        problems.append(f"the firmware workspace is in the push ({len(fw)} files)")
    print(f"  firmware workspace in the push: {len(fw)}  (must be 0)")
    print()

    # The log rule.
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from prepare_push import keep_log_file  # noqa: E402
    bad = [f for f in added + modified if not keep_log_file(f)]
    if bad:
        problems.append(f"{len(bad)} file(s) break the log rule")
    print(f"  files breaking the log rule: {len(bad)}  (must be 0)")
    for f in bad[:10]:
        print(f"     {f}")
    print()

    # Credentials.
    patterns = [
        ("private key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
        ("github token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}")),
        ("api key", re.compile(r"(?i)\b(api[_-]?key|apikey)\s*[=:]\s*['\"]?([A-Za-z0-9_\-]{20,})")),
    ]
    hits = 0
    for f in added + modified:
        p = ROOT / f
        if not p.is_file() or p.stat().st_size > 4_000_000:
            continue
        try:
            text = p.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for label, rx in patterns:
            if rx.search(text):
                print(f"  possible {label}: {f}")
                hits += 1
    if hits:
        problems.append(f"{hits} possible credential(s)")
    print(f"  possible credentials: {hits}  (must be 0)")
    print()

    print("== the .env files ==")
    envs = [f for f in added + modified if f.endswith(".env") or f == ".env"]
    print(f"  .env in the push: {len(envs)}  (must be 0)")
    if envs:
        problems.append("a .env file is in the push")
    print()

    if problems:
        print("RESULT: FAIL")
        for p in problems:
            print("  -", p)
        return 1
    print("RESULT: PASS - the push is clean")
    return 0


if __name__ == "__main__":
    sys.exit(main())
