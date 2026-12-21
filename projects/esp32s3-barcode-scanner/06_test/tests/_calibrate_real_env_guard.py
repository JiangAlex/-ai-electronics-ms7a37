"""Negative calibration for the real-profile guard.

Break the isolation in the gate tests on purpose and confirm the guard
reports it. A guard that never fires proves nothing.

The script:
  1. removes the _isolate_profiles() calls from the gate tests
  2. runs the guard - it must report the real profiles as touched
  3. puts the file back
  4. runs the guard again - it must report them as safe

Usage: python3 _calibrate_real_env_guard.py
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
TESTS = ROOT / "projects" / "esp32s3-barcode-scanner" / "06_test" / "tests"
TARGET = TESTS / "test_gate_start.py"
GUARD = TESTS / "check_real_env_untouched.py"
CALL = "    _isolate_profiles(tmp_path, monkeypatch)\n"


def run_guard() -> str:
    r = subprocess.run(["python3", str(GUARD)], capture_output=True, text=True, cwd=str(ROOT))
    out = (r.stdout or "") + (r.stderr or "")
    lines = [ln for ln in out.strip().splitlines() if ln.strip()]
    return lines[-1] if lines else "(no output)"


def main() -> None:
    original = TARGET.read_text(encoding="utf-8")
    try:
        if CALL not in original:
            print("ANCHOR NOT FOUND - the isolation call is not there")
            sys.exit(1)
        TARGET.write_text(original.replace(CALL, ""), encoding="utf-8")
        print("壞版（測試沒有隔離 profile 目錄）:")
        print("  ", run_guard())
    finally:
        TARGET.write_text(original, encoding="utf-8")

    print("好版（還原後）:")
    print("  ", run_guard())


if __name__ == "__main__":
    main()
