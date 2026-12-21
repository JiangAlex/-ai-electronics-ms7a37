"""Negative calibration for the write-sandbox refresh tests.

Break a check on purpose and confirm the suite catches it. A suite that
only ever passes proves nothing.

Guards broken one at a time:

  1. create_project() does not refresh the sandbox
  2. the sandbox is written without the new project
  3. the roles are widened - every role gets every directory
  4. the .env rewrite drops the other variables
  5. the .env rewrite leaves two sandbox lines

Usage: python3 _calibrate_write_roots_refresh.py
"""
from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
TESTS = HERE / "test_write_roots_refresh.py"
TARGET = ROOT / "projects" / "esp32s3-barcode-scanner" / "06_test" / "queue_core.py"


def run_suite() -> tuple[str, bool]:
    """Return the last pytest line and whether the suite is clean."""
    r = subprocess.run(["python3", "/usr/bin/pytest", str(TESTS), "-q"],
                       capture_output=True, text=True, cwd=str(ROOT))
    out = (r.stdout or "") + (r.stderr or "")
    last = [ln for ln in out.strip().splitlines() if ln.strip()][-1] if out.strip() else "(no output)"
    clean = r.returncode == 0
    return last, clean


def main() -> None:
    original = TARGET.read_text(encoding="utf-8")
    results = []

    breaks = [
        ("create_project() does not refresh the sandbox",
         "        refreshed = refresh_write_roots()",
         "        refreshed = {}"),
        ("the sandbox misses the new project",
         '    for proj in projects:\n        if not proj.is_dir() or proj.name == "PROJECT_TEMPLATE" or proj.name.startswith((".", "_")):\n            continue',
         '    for proj in projects:\n        if not proj.is_dir() or proj.name != "brand-new":\n            continue'),
        ("the roles are widened",
         '        for rel in ROLE_WRITE.get(role, []) + COMMON_WRITE:',
         '        for rel in ROLE_WRITE.get(role, []) + list(ROLE_WRITE.get("orgarch", [])) + COMMON_WRITE:'),
        ("the .env rewrite drops the other variables",
         "        out.append(line)",
         "        pass"),
        ("the .env rewrite leaves two sandbox lines",
         '    if not done:\n        out.append("# File-tool write sandbox, managed by ai-electronics/tools/scripts/gen_agents.py")\n        out.append(f"{key}={value}")',
         '    out.append(f"{key}={value}")'),
    ]

    for label, old, new in breaks:
        if old not in original:
            print(f"壞版（{label}）: ANCHOR NOT FOUND - skipped")
            results.append((label, False))
            continue
        TARGET.write_text(original.replace(old, new, 1), encoding="utf-8")
        last, clean = run_suite()
        failed = not clean
        print(f"壞版（{label}）:")
        print("  ", last)
        print("   有測試失敗 :", failed)
        results.append((label, failed))

    TARGET.write_text(original, encoding="utf-8")
    last, good_ok = run_suite()
    print("好版（還原後）:")
    print("  ", last)

    print()
    all_caught = all(caught for _, caught in results)
    if all_caught and good_ok:
        print("RESULT: THE SUITE IS TRUSTWORTHY")
    else:
        print("RESULT: THE SUITE IS NOT TRUSTWORTHY")
        for label, caught in results:
            if not caught:
                print(f"  NOT CAUGHT: {label}")
        sys.exit(1)


if __name__ == "__main__":
    main()
