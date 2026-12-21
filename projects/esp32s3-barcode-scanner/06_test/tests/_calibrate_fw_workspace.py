"""Negative calibration for the firmware-workspace tests.

Breaks the plugin on purpose and confirms the tests catch it. A test
that never fires proves nothing.

Cases:
  1. the backup path is granted as well (the ambiguity the owner
     explicitly ruled out)
  2. the workspace inside the project is not granted
  3. .git / .env / .pio become writable

Usage: python3 _calibrate_fw_workspace.py
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
PLUGIN = ROOT / "tools" / "plugins" / "write-root-guard" / "__init__.py"
TESTS = ROOT / "projects" / "esp32s3-barcode-scanner" / "06_test" / "tests"
PYTEST = "/usr/bin/pytest"

BACKUP = """
    if role == "orgarch-fw" and FW_REPO_BACKUP.exists():
        roots += [str(x) for x in sorted(FW_REPO_BACKUP.iterdir())
                  if x.name not in (".git", ".env", ".pio")]
"""

BAD_DEFINITION = """
FW_REPO_IN_PROJECT = AI_ROOT / "projects" / "esp32s3-barcode-scanner" / "05_firmware" / "repo"
"""


def run_tests() -> tuple[bool, str]:
    r = subprocess.run([PYTEST, str(TESTS / "test_write_root_guard.py"), "-q"],
                       capture_output=True, text=True, cwd=str(ROOT))
    return r.returncode == 0, (r.stdout or "")[-400:]


def breaks(text: str, old: str, new: str) -> bool:
    """True when the replacement really changed the file."""
    return text.replace(old, new, 1) != text


def main() -> int:
    original = PLUGIN.read_text(encoding="utf-8")
    ok = True

    print("good version:")
    passed, out = run_tests()
    print("   ", out.strip().splitlines()[-1] if out.strip() else "(no output)")
    if not passed:
        ok = False
        print("    THE GOOD VERSION FAILS - the test itself is wrong")

    print()
    print("bad version 1: the backup path is granted too")
    anchor1 = '    if role == "orgarch-fw" and FW_REPO_IN_PROJECT.exists():'
    broken = original.replace(
        anchor1,
        anchor1 + "\n" + BACKUP,
        1,
    )
    if not breaks(original, anchor1, anchor1 + "\n" + BACKUP):
        print("    could not build the broken version")
        ok = False
    else:
        PLUGIN.write_text(broken, encoding="utf-8")
        passed, out = run_tests()
        failed = "failed" in out
        print(f"    tests failed: {failed}")
        if not failed:
            ok = False
            print("    NOT CAUGHT")
        PLUGIN.write_text(original, encoding="utf-8")

    print()
    print("bad version 2: the workspace inside the project is not granted")
    anchor2 = '    if role == "orgarch-fw" and FW_REPO_IN_PROJECT.exists():'
    broken = original.replace(
        anchor2,
        '    if role == "orgarch-fw" and False:',
        1,
    )
    if not breaks(original, anchor2, '    if role == "orgarch-fw" and False:'):
        print("    could not build the broken version")
        ok = False
    else:
        PLUGIN.write_text(broken, encoding="utf-8")
        passed, out = run_tests()
        failed = "failed" in out
        print(f"    tests failed: {failed}")
        if not failed:
            ok = False
            print("    NOT CAUGHT")
        PLUGIN.write_text(original, encoding="utf-8")

    print()
    print("bad version 3: .git / .env / .pio become writable")
    anchor3 = ('        roots += [str(x) for x in sorted(FW_REPO_IN_PROJECT.iterdir())\n'
               '                  if x.name not in (".git", ".env", ".pio")]')
    broken = original.replace(
        anchor3,
        '        roots += [str(x) for x in sorted(FW_REPO_IN_PROJECT.iterdir())]',
        1,
    )
    if not breaks(original, anchor3, '        roots += [str(x) for x in sorted(FW_REPO_IN_PROJECT.iterdir())]'):
        print("    could not build the broken version")
        ok = False
    else:
        PLUGIN.write_text(broken, encoding="utf-8")
        passed, out = run_tests()
        failed = "failed" in out
        print(f"    tests failed: {failed}")
        if not failed:
            ok = False
            print("    NOT CAUGHT")
        PLUGIN.write_text(original, encoding="utf-8")

    print()
    print("restored:")
    passed, out = run_tests()
    print("   ", out.strip().splitlines()[-1] if out.strip() else "(no output)")

    print()
    print("RESULT: THE SUITE IS TRUSTWORTHY" if ok else "RESULT: A BREAK WENT UNNOTICED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
