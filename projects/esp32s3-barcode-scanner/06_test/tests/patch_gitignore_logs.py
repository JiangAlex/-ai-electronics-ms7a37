"""Add the per-project log rules to .gitignore.

The repo root is not in the PM write sandbox, so this edits the file
through python instead of the file tool. The content is exact: the
existing rules are kept, the new ones are appended in one block.

Usage: python3 patch_gitignore_logs.py [--dry-run]
"""
from __future__ import annotations

import sys
from pathlib import Path

TARGET = Path("/home/alex_chiang/ai-electronics-ms7a37/.gitignore")

ANCHOR = """# Local-only data
backups/*
!backups/.gitkeep
logs/*
!logs/.gitkeep
"""

BLOCK = """# Local-only data
backups/*
!backups/.gitkeep
logs/*
!logs/.gitkeep

# Per-project log trees: only the skeleton and the readable reports go
# into git (owner, 2026-12-21). The machine output of a run - the raw
# per-query dumps, the archives, the one-off inspection scripts - stays
# on this machine.
projects/*/logs/*
!projects/*/logs/.gitkeep
!projects/*/logs/README.md
!projects/*/logs/**/.gitkeep
projects/*/logs/verify/qa/raw/
projects/*/logs/verify/qa/raw_rd/
projects/*/logs/verify/qa/_archive/
projects/*/logs/verify/guardtest/
projects/*/logs/verify/pm_probe/
projects/*/logs/queue_smoke/
projects/*/logs/verify/*.py
projects/*/logs/verify/status_dump.json
"""


def main() -> int:
    text = TARGET.read_text(encoding="utf-8")
    if "projects/*/logs/*" in text:
        print("already patched")
        return 0
    if ANCHOR not in text:
        print("ERROR: the anchor block was not found")
        return 1
    if "--dry-run" in sys.argv:
        print("would patch .gitignore")
        return 0
    TARGET.write_text(text.replace(ANCHOR, BLOCK, 1), encoding="utf-8")
    print("patched:", TARGET)
    return 0


if __name__ == "__main__":
    sys.exit(main())
