"""Remove the probe project and everything the probes left behind.

Usage: python3 cleanup_probe_project.py
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
PROBE = "plugin-live-probe"
PROFILES = Path("/home/alex_chiang/.hermes/profiles")


def main() -> int:
    proj = ROOT / "projects" / PROBE
    if proj.exists():
        import shutil

        shutil.rmtree(proj)
        print("removed:", proj)
    else:
        print("nothing to remove")

    # The sandbox of every profile must not mention the probe any more.
    left = []
    for profile in sorted(PROFILES.glob("ms7a37-*")):
        env = profile / ".env"
        if not env.exists():
            continue
        for line in env.read_text(encoding="utf-8").splitlines():
            if line.startswith("HERMES_WRITE_SAFE_ROOT=") and PROBE in line:
                left.append(profile.name)
                break
    print("profiles still holding the probe:", left or "none")
    return 1 if left else 0


if __name__ == "__main__":
    sys.exit(main())
