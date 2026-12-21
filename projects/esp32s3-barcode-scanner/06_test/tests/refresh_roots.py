"""Recompute the six profile .env write roots from the current tree.

Usage: python3 refresh_roots.py
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
sys.path.insert(0, str(ROOT / "projects" / "esp32s3-barcode-scanner" / "06_test"))

import queue_core as qc  # noqa: E402


def main() -> int:
    changed = qc.refresh_write_roots()
    print(f"refreshed: {changed}")
    backup = Path("/home/alex_chiang/projects/esp32s3-barcode-scanner")
    for role in ("orgarch", "orgarch-rd", "orgarch-product", "orgarch-ceo",
                 "orgarch-qa", "orgarch-fw"):
        roots = qc.write_roots(role)
        has_backup = any(str(backup) in r for r in roots)
        print(f"  {role:16} roots={len(roots):3d}  contains the old backup path: {has_backup}")
    print("RESULT: PASS" if not any(
        str(backup) in r for role in ("orgarch", "orgarch-rd", "orgarch-product",
                                     "orgarch-ceo", "orgarch-qa", "orgarch-fw")
        for r in qc.write_roots(role)) else "RESULT: FAIL - the backup path is still granted")
    return 0


if __name__ == "__main__":
    sys.exit(main())
