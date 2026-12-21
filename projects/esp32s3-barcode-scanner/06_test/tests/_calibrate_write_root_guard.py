"""Negative calibration for the write-root-guard tests.

Break a check on purpose and confirm the suite catches it. A suite that
only ever passes proves nothing.

Guards broken one at a time:

  1. role directories widened (the PM gets the schematic directories)
  2. the template project included
  3. the new project not picked up (the refresh does nothing)
  4. the hook firing for reads as well
  5. the hook blocking a write
"""
from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
PLUGIN = ROOT / "tools" / "plugins" / "write-root-guard" / "__init__.py"
TESTS = ROOT / "projects" / "esp32s3-barcode-scanner" / "06_test" / "tests" / "test_write_root_guard.py"

ORIGINAL = PLUGIN.read_text(encoding="utf-8")

# (label, original text, replacement text)
BREAKS = [
    ("role directories widened",
     '"orgarch": ["00_requirements", "06_test", "reviews"],',
     '"orgarch": ["00_requirements", "06_test", "reviews", "02_schematic"],'),
    ("template project included",
     'if not proj.is_dir() or proj.name == "PROJECT_TEMPLATE" or proj.name.startswith((".", "_")):',
     'if not proj.is_dir():'),
    ("new project not picked up",
     '    os.environ["HERMES_WRITE_SAFE_ROOT"] = new',
     '    return False, roots'),
    ("hook fires for reads too",
     '    if not _is_write_tool(str(tool_name)):\n        return None',
     '    pass'),
    ("hook blocks a write",
     '    if changed:\n        logger.info("write-root-guard: %s write roots refreshed for %s", len(roots), role)\n    return None',
     '    if changed:\n        logger.info("write-root-guard: %s write roots refreshed for %s", len(roots), role)\n    return {"action": "block", "message": "blocked by the calibration"}'),
]


def run_suite() -> tuple[str, bool]:
    r = subprocess.run(["python3", "/usr/bin/pytest", str(TESTS), "-q"],
                       capture_output=True, text=True, cwd=str(ROOT))
    out = r.stdout.strip().splitlines()
    last = out[-1] if out else ""
    clean = r.returncode == 0
    return last, clean


def main() -> int:
    results = []
    for label, old, new in BREAKS:
        if old not in ORIGINAL:
            print(f"壞版（{label}）: 找不到要替換的原文，跳過")
            results.append((label, False))
            continue
        PLUGIN.write_text(ORIGINAL.replace(old, new, 1), encoding="utf-8")
        try:
            last, clean = run_suite()
            failed = not clean
            print(f"壞版（{label}）:")
            print("  ", last)
            print("   有測試失敗 :", failed)
            results.append((label, failed))
        finally:
            PLUGIN.write_text(ORIGINAL, encoding="utf-8")

    last, good_ok = run_suite()
    print("好版（還原後）:")
    print("  ", last)

    print()
    broken = [label for label, failed in results if not failed]
    for label, failed in results:
        print(f"  {'OK  ' if failed else 'MISS'} {label}")
    print()
    if broken:
        print("RESULT: NOT TRUSTWORTHY - 破壞下列守衛時測試沒有失敗：")
        for label in broken:
            print("  -", label)
        return 1
    if not good_ok:
        print("RESULT: NOT TRUSTWORTHY - 還原後測試沒有全過")
        return 1
    print("RESULT: THE SUITE IS TRUSTWORTHY")
    return 0


if __name__ == "__main__":
    sys.exit(main())
