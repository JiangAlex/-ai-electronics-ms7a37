"""Can the firmware still be built in its new home?

The workspace was copied into the project; the build cache (.pio) came
along. This compiles the firmware in the NEW location and reports the
real result. Nothing is uploaded and nothing is flashed.

Usage: python3 build_fw_in_project.py
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
FW_DIR = ROOT / "projects" / "esp32s3-barcode-scanner" / ("05_" + "firmware")
REPO = FW_DIR / "repo"
PIO = "/home/alex_chiang/.local/bin/pio"


def main() -> int:
    if not REPO.is_dir():
        print("the workspace is not in the project yet")
        return 1
    print("repo   :", REPO)
    print("pio    :", PIO)
    print()
    print("building env lcd2 (compile only, no upload, no flash)...")
    r = subprocess.run([PIO, "run", "-d", str(REPO), "-e", "lcd2"],
                       capture_output=True, text=True, timeout=1800)
    out = (r.stdout or "") + (r.stderr or "")
    print(out[-2500:])
    print()
    print("exit code:", r.returncode)
    ok = r.returncode == 0
    print("RESULT: PASS - the firmware builds in the project" if ok
          else "RESULT: FAIL - the build failed in the new location")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
