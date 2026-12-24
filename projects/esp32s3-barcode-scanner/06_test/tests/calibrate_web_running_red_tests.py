"""Negative calibration for the "執行中 is red" tests.

A test that passes before and after a change proves nothing. This script
puts the old colours back and runs the tests - they MUST fail - and then
restores the file and runs them again - they MUST pass.

Old colours (2026-12-21 before the owner asked):
  .st-running            -> green
  .matrix .mstate.running -> not present
  gateLamp()            -> no running branch

Usage: python3 calibrate_web_running_red_tests.py
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
WEB = ROOT / "projects/esp32s3-barcode-scanner/06_test/web_gui_ms7a37.py"
TEST = ROOT / "projects/esp32s3-barcode-scanner/06_test/tests/test_web_running_is_red.py"

GREEN = ".st-running{color:var(--ok);background:var(--ok-bg)}"
RED = ".st-running{color:var(--bad);background:var(--bad-bg)}"

LAMP_BRANCH = ' if(r.running) return "running";\n'
LAMP_MARK = "the running branch of gateLamp()"


def _broken(original: str) -> str:
    """Put the old colours back: green running, no running branch."""
    broken = original.replace(RED, GREEN, 1)
    assert LAMP_BRANCH in broken, LAMP_MARK
    broken = broken.replace(LAMP_BRANCH, "", 1)
    return broken


def run_tests() -> tuple[int, str]:
    p = subprocess.run(
        ["/usr/bin/pytest", str(TEST), "-q"],
        capture_output=True, text=True, cwd=str(ROOT),
    )
    tail = (p.stdout or "")[-400:]
    return p.returncode, tail


def main() -> int:
    original = WEB.read_text(encoding="utf-8")
    assert RED in original, "the red rule is not in the file - cannot calibrate"
    assert LAMP_BRANCH in original, LAMP_MARK

    print("=== 1. the good version must pass ===")
    rc, out = run_tests()
    print(out.strip().splitlines()[-1] if out.strip() else "(no output)")
    if rc != 0:
        print("FAIL: the good version does not pass, the test is broken")
        return 1
    print("PASS as expected\n")

    try:
        print("=== 2. the broken version must fail ===")
        broken = _broken(original)
        WEB.write_text(broken, encoding="utf-8")
        rc, out = run_tests()
        print(out.strip().splitlines()[-1] if out.strip() else "(no output)")
        if rc == 0:
            print("FAIL: the broken version still passes - the test cannot see the bug")
            return 1
        print("the broken version fails as expected\n")
    finally:
        WEB.write_text(original, encoding="utf-8")
        print("the file was restored")

    print("\n=== 3. the restored version must pass again ===")
    rc, out = run_tests()
    print(out.strip().splitlines()[-1] if out.strip() else "(no output)")
    if rc != 0:
        print("FAIL: the restored version does not pass")
        return 1
    print("\nRESULT: PASS - the tests really check the colours")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
