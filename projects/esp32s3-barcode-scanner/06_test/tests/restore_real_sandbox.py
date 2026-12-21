"""Restore the real profile write sandboxes.

The test suite rewrote them with temporary paths; this recomputes them
from the real projects directory.

Usage: python3 restore_real_sandbox.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, "/home/alex_chiang/ai-electronics-ms7a37/projects/esp32s3-barcode-scanner/06_test")
import queue_core as qc  # noqa: E402


def main() -> None:
    result = qc.refresh_write_roots()
    print(f"refreshed: {len(result)} profiles")
    for name, roots in result.items():
        print(f"  {name}: {len(roots)} roots")
    bad = [n for n, v in result.items() if "/cache/scratch/pytest" in v]
    print("still polluted:", bad or "(none)")


if __name__ == "__main__":
    main()
