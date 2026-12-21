"""Prove the plugin, not the .env, makes a new project writable.

The test must separate the two mechanisms:
  * the .env of a gateway that started BEFORE the project existed
    (the project is not in it)
  * the plugin, which recomputes the roots on the first write

So: remove the probe project from the profile .env, then start a fresh
process (which loads the plugin), let it run one write_file hook, and
check whether the sandbox picked the project up again.

Usage: python3 check_plugin_not_env.py
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
PROBE = "plugin-live-probe"
PROFILE = Path("/home/alex_chiang/.hermes/profiles/ms7a37-pm")
ENV_FILE = PROFILE / ".env"
BACKUP = Path("/tmp/ms7a37-pm.env.backup")

CHILD = r'''
import os, sys
from pathlib import Path
os.environ["HERMES_HOME"] = {profile!r}
sys.path.insert(0, "/home/alex_chiang/.hermes/hermes-agent")
for sp in Path("/home/alex_chiang/.hermes/hermes-agent/venv/lib").glob("python*/site-packages"):
    sys.path.append(str(sp))
from hermes_cli.plugins import get_plugin_manager, invoke_hook
manager = get_plugin_manager()
manager.discover_and_load()
before = os.environ.get("HERMES_WRITE_SAFE_ROOT", "")
print("BEFORE_HAS_PROBE:", {probe!r} in before)
invoke_hook("pre_tool_call", tool_name="write_file",
           args={{"path": "projects/{probe}/06_test/probe.md"}}, session_id="s")
after = os.environ.get("HERMES_WRITE_SAFE_ROOT", "")
print("AFTER_HAS_PROBE:", {probe!r} in after)
'''


def main() -> int:
    original = ENV_FILE.read_text(encoding="utf-8")
    lines = []
    removed = 0
    for line in original.splitlines():
        if line.startswith("HERMES_WRITE_SAFE_ROOT="):
            roots = [r for r in line.split("=", 1)[1].split(":") if r]
            keep = [r for r in roots if PROBE not in r]
            removed = len(roots) - len(keep)
            lines.append("HERMES_WRITE_SAFE_ROOT=" + ":".join(keep))
        else:
            lines.append(line)
    BACKUP.write_text(original, encoding="utf-8")
    ENV_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"removed {removed} probe root(s) from {ENV_FILE}")
    try:
        code = CHILD.format(profile=str(PROFILE), probe=PROBE)
        r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True,
                           env={**os.environ, "HERMES_HOME": str(PROFILE)})
        print(r.stdout)
        if r.stderr.strip():
            print("--- stderr ---")
            print(r.stderr.strip()[:600])
        ok = "AFTER_HAS_PROBE: True" in r.stdout and "BEFORE_HAS_PROBE: False" in r.stdout
    finally:
        shutil.copyfile(BACKUP, ENV_FILE)
        print("restored", ENV_FILE)
    print()
    print("RESULT: PASS - the plugin (not the .env) made it writable"
          if ok else "RESULT: FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
