"""What is about to be pushed?

Checks the staged content for the things that must never leave the
machine: credentials, the profile .env files, the whole log and backup
trees, and the 2.5 GB firmware workspace.

Usage: python3 check_push_safety.py
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")

# Patterns that look like a secret. The value is never printed.
SECRET_PATTERNS = [
    ("api key", re.compile(r"(?i)\b(api[_-]?key|apikey)\s*[=:]\s*['\"]?([A-Za-z0-9_\-]{16,})")),
    ("bearer", re.compile(r"(?i)\bBearer\s+([A-Za-z0-9._\-]{20,})")),
    ("private key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("password", re.compile(r"(?i)\b(password|passwd|pwd)\s*[=:]\s*['\"]?([^\s'\"]{8,})")),
    ("token", re.compile(r"(?i)\b(secret[_-]?token|access[_-]?token|ghp_|github_pat_)\s*[=:]\s*['\"]?([A-Za-z0-9_\-]{16,})")),
]

# Paths that must never be in the commit. The log trees have their own
# rule and are checked separately.
FORBIDDEN_PREFIXES = (
    "backups/",           # whole backup tree
    ".env",
)


def staged_files() -> list[str]:
    """The files this push adds or changes.

    A file that is only marked for deletion is not being pushed - it is
    being removed from the remote - so it does not count as content.
    """
    r = subprocess.run(["git", "-C", str(ROOT), "diff", "--cached", "--name-status",
                        "--diff-filter=ACMRT", "origin/main"],
                       capture_output=True, text=True)
    out = []
    for line in r.stdout.splitlines():
        parts = line.split("\t")
        if not parts:
            continue
        # A rename lists the old and the new name; the new one is the
        # file that goes into the commit.
        out.append(parts[-1])
    return [f for f in out if f]


def main() -> int:
    files = staged_files()
    print(f"staged files: {len(files)}")
    problems: list[str] = []

    print()
    print("== forbidden paths ==")
    forbidden_hits = []
    for f in files:
        for pat in FORBIDDEN_PREFIXES:
            if pat.endswith("/"):
                if f.startswith(pat) or ("/" + pat) in "/" + f:
                    forbidden_hits.append((f, pat))
            elif f == pat or f.endswith("/" + pat):
                forbidden_hits.append((f, pat))
    if forbidden_hits:
        for f, pat in forbidden_hits[:40]:
            print(f"  {f}   (matches {pat})")
        if len(forbidden_hits) > 40:
            print(f"  ... and {len(forbidden_hits)-40} more")
        problems.append(f"{len(forbidden_hits)} forbidden path(s) staged")
    else:
        print("  none")

    print()
    print("== the log tree rule (only the skeleton and the reports) ==")
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from prepare_push import keep_log_file  # noqa: E402

    bad_logs = [f for f in files if not keep_log_file(f)]
    if bad_logs:
        for f in bad_logs[:20]:
            print(f"   {f}")
        if len(bad_logs) > 20:
            print(f"   ... and {len(bad_logs)-20} more")
        problems.append(f"{len(bad_logs)} log file(s) break the rule")
    else:
        print("  clean")

    print()
    print("== the firmware workspace ==")
    fw = [f for f in files if "/05_firmware/repo/" in f]
    print(f"  staged files under 05_firmware/repo/: {len(fw)}")
    if fw:
        problems.append("the firmware workspace is staged")
    else:
        print("  correctly excluded")

    print()
    print("== secret scan (values are never printed) ==")
    hits: dict[str, list[str]] = {}
    binary_skipped = 0
    for f in files:
        p = ROOT / f
        if not p.is_file() or p.stat().st_size > 4_000_000:
            binary_skipped += 1
            continue
        try:
            text = p.read_text(encoding="utf-8", errors="strict")
        except (UnicodeDecodeError, OSError):
            binary_skipped += 1
            continue
        for label, rx in SECRET_PATTERNS:
            for m in rx.finditer(text):
                val = m.group(m.lastindex or 0)
                if len(val) < 8:
                    continue
                hits.setdefault(label, []).append(f"{f} (len={len(val)})")
    if hits:
        for label, where in sorted(hits.items()):
            print(f"  {label}: {len(where)} hit(s)")
            for w in where[:8]:
                print(f"     {w}")
            if len(where) > 8:
                print(f"     ... and {len(where)-8} more")
        problems.append("possible secrets in the staged content")
    else:
        print(f"  clean (skipped {binary_skipped} non-text or large file(s))")

    print()
    print("== size of what would be pushed ==")
    r = subprocess.run(["git", "-C", str(ROOT), "diff", "--cached", "--numstat"],
                       capture_output=True, text=True)
    total = 0
    biggest = []
    for line in r.stdout.splitlines():
        parts = line.split("\t")
        if len(parts) < 3:
            continue
        try:
            size = int(parts[0]) + int(parts[1])
        except ValueError:
            size = 0
        total += size
        biggest.append((size, parts[2]))
    biggest.sort(reverse=True)
    print(f"  lines added+removed: {total:,}")
    print("  biggest files:")
    for size, name in biggest[:8]:
        print(f"    {size:9,d}  {name}")

    print()
    if problems:
        print("RESULT: FAIL")
        for p in problems:
            print("  -", p)
        return 1
    print("RESULT: PASS - nothing forbidden is staged")
    return 0


if __name__ == "__main__":
    sys.exit(main())
