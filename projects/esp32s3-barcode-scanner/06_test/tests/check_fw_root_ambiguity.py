"""Which firmware roots does the firmware agent get, and are they ambiguous?

Both locations exist now: the copy inside the project (the working
place) and the old path (the backup the owner kept). If both are in the
sandbox, the same relative path exists twice and the agent can write
into the backup by accident.

Usage: python3 check_fw_root_ambiguity.py
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
sys.path.insert(0, str(ROOT / "projects" / "esp32s3-barcode-scanner" / "06_test"))

import queue_core as qc  # noqa: E402

FW_DIR = ROOT / "projects" / "esp32s3-barcode-scanner" / ("05_" + "firmware")


def main() -> int:
    roots = qc.write_roots("orgarch-fw")
    inside = [r for r in roots if str(FW_DIR) in r]
    backup = Path("/home/alex_chiang/projects/esp32s3-barcode-scanner")
    outside = [r for r in roots if str(backup) in r]
    print(f"fw roots total: {len(roots)}")
    print(f"  inside the project : {len(inside)}")
    print(f"  the old backup path : {len(outside)}")
    print()

    inside_rel = {Path(r).name for r in inside}
    outside_rel = {Path(r).name for r in outside}
    both = sorted(inside_rel & outside_rel)
    print(f"names present in BOTH places ({len(both)}):")
    for n in both:
        print(f"   {n}")
    print()
    print("only inside the project:", sorted(inside_rel - outside_rel))
    print("only in the backup     :", sorted(outside_rel - inside_rel))

    print("consequence: the agent can write 'src/main.cpp' into either copy.")
    print("The old one is the backup the owner wants kept untouched.")
    print()
    print("suggested: the firmware role should get ONLY the copy inside the project")
    return 0


if __name__ == "__main__":
    sys.exit(main())
