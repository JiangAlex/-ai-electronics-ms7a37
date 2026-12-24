"""Negative calibration for the web stage-fail tests.

A test that passes both before and after the fix proves nothing. This
script breaks the fix in the real source file, runs the tests, and
restores the file - the tests MUST fail while the fix is broken.

It edits the file in place and restores it in a finally block, so the
source is back exactly as it was afterwards.

Usage: python3 calibrate_web_stage_fail_tests.py
"""
from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

GUI = Path("/home/alex_chiang/ai-electronics-ms7a37/projects/esp32s3-barcode-scanner/06_test/web_gui_ms7a37.py")
TESTS = Path("/home/alex_chiang/ai-electronics-ms7a37/projects/esp32s3-barcode-scanner/06_test/tests/test_web_stage_fail_display.py")

# The three ways the fix could be undone.
BREAKS = [
    ("drop the last_fail payload", [
        ('"last_fail": ({"by": last_by,', '"last_fail": ({"by": "",'),
    ]),
    ("let prog['done'] override running", [
        ("        still_running = status == \"running\" and alive",
         "        still_running = False"),
    ]),
]


def run_tests() -> tuple[int, str]:
    r = subprocess.run(["/usr/bin/pytest", str(TESTS), "-q"],
                       capture_output=True, text=True, timeout=180)
    return r.returncode, (r.stdout or "")[-1500:]


def main() -> int:
    original = GUI.read_text(encoding="utf-8")
    backup = Path(tempfile.mkdtemp()) / "web_gui_backup.py"
    backup.write_text(original, encoding="utf-8")

    try:
        rc, out = run_tests()
        if rc != 0:
            print("FAIL: the tests do not pass with the fix in place")
            print(out)
            return 1
        print("baseline: the tests pass with the fix in place")
        print()

        for label, edits in BREAKS:
            broken = original
            for old, new in edits:
                if old not in broken:
                    print(f"FAIL: could not apply the break for {label!r}")
                    return 1
                broken = broken.replace(old, new, 1)
            GUI.write_text(broken, encoding="utf-8")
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
        shutil.rmtree(backup.parent, ignore_errors=True)
        print("the source file was restored")


if __name__ == "__main__":
    sys.exit(main())
