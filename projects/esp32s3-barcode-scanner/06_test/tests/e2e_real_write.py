"""The real thing: an agent writes into a project the gateway never saw.

Steps:
  1. remove the probe project from the profile .env, so a gateway that
     started before the project existed has no entry for it
  2. start a fresh Hermes session (it loads the plugin)
  3. let it write a file into the project with the write_file tool
  4. check the file on disk

Usage: python3 e2e_real_write.py
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
PROBE = "plugin-live-probe"
PROFILE = Path("/home/alex_chiang/.hermes/profiles/ms7a37-pm")
ENV_FILE = PROFILE / ".env"
BACKUP = Path("/tmp/ms7a37-pm.env.backup2")
HERMES = "/home/alex_chiang/.hermes/hermes-agent/venv/bin/hermes"
TARGET = ROOT / "projects" / PROBE / "06_test" / "_real_write_probe.md"


def strip_probe() -> int:
    original = ENV_FILE.read_text(encoding="utf-8")
    BACKUP.write_text(original, encoding="utf-8")
    out = []
    removed = 0
    for line in original.splitlines():
        if line.startswith("HERMES_WRITE_SAFE_ROOT="):
            roots = [r for r in line.split("=", 1)[1].split(":") if r]
            keep = [r for r in roots if PROBE not in r]
            removed = len(roots) - len(keep)
            out.append("HERMES_WRITE_SAFE_ROOT=" + ":".join(keep))
        else:
            out.append(line)
    ENV_FILE.write_text("\n".join(out) + "\n", encoding="utf-8")
    return removed


def main() -> int:
    if TARGET.exists():
        TARGET.unlink()
    removed = strip_probe()
    print(f"removed {removed} probe root(s) from {ENV_FILE}")
    try:
        prompt = (
            f"Use the write_file tool to create the file "
            f"projects/{PROBE}/06_test/_real_write_probe.md "
            f"with the single line: real write probe. "
            "Do not do anything else. Report the result."
        )
        cmd = [HERMES, "chat", "-q", prompt, "-t", "file", "--max-turns", "6", "-Q"]
        print("running a fresh hermes session (it loads the plugin)")
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=600,
                           cwd=str(ROOT),
                           env={**__import__("os").environ, "HERMES_HOME": str(PROFILE)})
        out = (r.stdout or "") + (r.stderr or "")
        print("--- session output (tail) ---")
        print(out[-1500:])
        print("--- end ---")
    finally:
        shutil.copyfile(BACKUP, ENV_FILE)
        print("restored", ENV_FILE)

    ok = TARGET.exists()
    print()
    print(f"{TARGET}")
    print(f"exists: {ok}")
    if ok:
        print(f"content: {TARGET.read_text(encoding='utf-8', errors='replace').strip()[:80]}")
    print()
    print("RESULT: PASS - a fresh agent wrote into the new project" if ok
          else "RESULT: THE FILE WAS NOT WRITTEN")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
