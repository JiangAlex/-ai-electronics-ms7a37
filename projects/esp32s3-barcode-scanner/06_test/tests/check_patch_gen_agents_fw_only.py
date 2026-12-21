"""Dry-run the gen_agents patch on a copy - never touch the real file.

Usage: python3 check_patch_gen_agents_fw_only.py
"""
from __future__ import annotations

import ast
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
REAL = ROOT / "tools" / "scripts" / "gen_agents.py"
PATCH = ROOT / "projects" / "esp32s3-barcode-scanner" / "06_test" / "tests" / "patch_gen_agents_fw_only.py"


def main() -> int:
    original = REAL.read_text(encoding="utf-8")

    with tempfile.TemporaryDirectory() as tmp:
        copy = Path(tmp) / "gen_agents.py"
        copy.write_text(original, encoding="utf-8")

        # Run the patch script against the copy by pointing TARGET at it.
        src = PATCH.read_text(encoding="utf-8")
        patched_src = src.replace(
            'TARGET = Path("/home/alex_chiang/ai-electronics-ms7a37/tools/scripts/gen_agents.py")',
            f'TARGET = Path({str(copy)!r})',
        )
        script = Path(tmp) / "patch.py"
        script.write_text(patched_src, encoding="utf-8")

        r = subprocess.run([sys.executable, str(script)], capture_output=True, text=True)
        print("== patch run on the copy ==")
        print(r.stdout.strip())
        if r.stderr.strip():
            print("stderr:", r.stderr.strip())
        if r.returncode != 0:
            print("RESULT: FAIL - the patch script refused")
            return 1

        after = copy.read_text(encoding="utf-8")
        ast.parse(after)
        print("AST of the patched copy: OK")
        print()
        print("== the patched block ==")
        for line in after.splitlines():
            if "orgarch-fw" in line or "FW_REPO" in line:
                print("   ", line.strip()[:110])
        print()
        print("backup path still granted:", "FW_REPO_BACKUP" in after.split("def write_roots")[-1])
        print("real file untouched:", REAL.read_text(encoding="utf-8") == original)

    print()
    print("RESULT: PASS - the patch applies cleanly")
    return 0


if __name__ == "__main__":
    sys.exit(main())
