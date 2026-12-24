"""Negative calibration for the waiting-for-the-owner tests.

A test that passes before and after the fix proves nothing. This
script puts both defects back and runs the tests - they MUST fail - then
restores the source.

Usage: python3 calibrate_web_waiting_answer_tests.py
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

GUI = Path("/home/alex_chiang/ai-electronics-ms7a37/projects/esp32s3-barcode-scanner/06_test/web_gui_ms7a37.py")
TESTS = Path("/home/alex_chiang/ai-electronics-ms7a37/projects/esp32s3-barcode-scanner/06_test/tests/test_web_waiting_answer_display.py")

BREAKS = [
    ("the waiting_answer branch is removed again",
     '        elif status == "waiting_answer":\n'
     '            # 2026-12-21: the queue was waiting for the owner\'s answers to\n'
     '            # 13 G0 questions, but the web page showed "完成" because the\n'
     '            # output files existed and prog["done"] overrode the state.\n'
     '            # The owner\'s answer is what unblocks the queue - showing\n'
     '            # "完成" here would hide the only thing they have to do.\n'
     '            pass\n',
     ''),
    ("the queue questions are not added to asks.now",
     '        for q in queue_questions(g["project"]):\n'
     '            asks["now"].append(q)\n',
     ''),
]


def run_tests() -> tuple[int, str]:
    r = subprocess.run(["/usr/bin/pytest", str(TESTS), "-q"],
                       capture_output=True, text=True, timeout=180)
    return r.returncode, (r.stdout or "")[-1000:]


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
