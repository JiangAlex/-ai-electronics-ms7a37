"""Negative calibration for the status badge colour tests.

A colour test that passes before and after the change proves nothing.
This script puts the green .st-running back and runs the tests - they
MUST fail. It restores the file afterwards.

Usage: python3 calibrate_web_status_badge_tests.py
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

GUI = Path("/home/alex_chiang/ai-electronics-ms7a37/projects/esp32s3-barcode-scanner/06_test/web_gui_ms7a37.py")
TESTS = Path("/home/alex_chiang/ai-electronics-ms7a37/projects/esp32s3-barcode-scanner/06_test/tests/test_web_status_badge_colours.py")

BREAKS = [
    ("the running badge is green again",
     ".st-running{color:var(--bad);background:var(--bad-bg)}",
     ".st-running{color:var(--ok);background:var(--ok-bg)}"),
    ("done maps back to the running class",
     'done:"done",failed:"stuck"',
     'done:"running",failed:"stuck"'),
    ("QA pass maps back to the running class",
     'pass:["pass","QA 通過"]',
     'pass:["running","QA 通過"]'),
]


def run_tests() -> tuple[int, str]:
    r = subprocess.run(["/usr/bin/pytest", str(TESTS), "-q"],
                       capture_output=True, text=True, timeout=180)
    return r.returncode, (r.stdout or "")[-1200:]


def main() -> int:
    original = GUI.read_text(encoding="utf-8")
    try:
        rc, out = run_tests()
        if rc != 0:
            print("FAIL: the tests do not pass with the fix in place")
            print(out)
            return 1
        print("baseline: the tests pass with the fix in place")
        print()

        for label, old, new in BREAKS:
            if old not in original:
                print(f"FAIL: could not apply the break for {label!r}")
                return 1
            GUI.write_text(original.replace(old, new, 1), encoding="utf-8")
            rc, out = run_tests()
            if rc == 0:
                print(f"FAIL: {label!r} - the tests still passed, they do not detect it")
                return 1
            print(f"OK: {label!r} - the tests fail as they should")
            GUI.write_text(original, encoding="utf-8")

        print()
        print("RESULT: PASS - the tests detect the broken behaviour")
        return 0
    finally:
        GUI.write_text(original, encoding="utf-8")
        print("the source file was restored")


if __name__ == "__main__":
    sys.exit(main())
