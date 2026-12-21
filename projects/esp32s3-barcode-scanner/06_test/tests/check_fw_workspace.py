"""Where does the firmware workspace actually live?

gen_agents.py:212-214 says (owner decision, Redmine #157, 2026-12-15):
  "the firmware repo lives inside the project, 05_firmware/repo/
   (copied from ~/projects/esp32s3-barcode-scanner, which stays as an
    untouched backup)"

But that directory does not exist. This checks what is actually there,
so the write sandbox points at the real workspace.

Usage: python3 check_fw_workspace.py
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
PLACES = {
    "project 05_firmware (claimed by gen_agents)": ROOT / "projects" / "esp32s3-barcode-scanner" / "05_firmware",
    "project 05_firmware/repo": ROOT / "projects" / "esp32s3-barcode-scanner" / "05_firmware" / "repo",
    "external backup ~/projects/esp32s3-barcode-scanner": Path("/home/alex_chiang/projects/esp32s3-barcode-scanner"),
}


def main() -> None:
    for label, path in PLACES.items():
        print(f"{label}")
        print(f"  path   : {path}")
        print(f"  exists : {path.exists()}")
        if path.is_dir():
            names = sorted(x.name for x in path.iterdir())
            print(f"  entries: {len(names)} -> {names[:20]}")
            print(f"  .git   : {(path / '.git').exists()}"
                  f" | platformio.ini: {(path / 'platformio.ini').exists()}")
        print()


if __name__ == "__main__":
    main()
