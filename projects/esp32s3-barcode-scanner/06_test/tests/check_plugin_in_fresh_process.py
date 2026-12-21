"""Does the plugin refresh the sandbox inside a fresh process?

This starts a NEW python process that loads the plugin the same way a
gateway does (the plugin manager discovers it), then asks it for the
roots. It then checks whether the environment of that process carries
the new project.

The point: a gateway started before the project existed must still be
able to write into it, because the plugin refreshes on the first write.

Usage: python3 check_plugin_in_fresh_process.py
"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
PROBE = "plugin-live-probe"
PROFILE_HOME = Path("/home/alex_chiang/.hermes/profiles/ms7a37-pm")

CHILD = r'''
import os, sys
os.environ["HERMES_HOME"] = {profile_home!r}
sys.path.insert(0, {plugin_dir!r})
import importlib.util
spec = importlib.util.spec_from_file_location("wrg", {plugin_file!r})
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
role = mod._profile_role()
print("ROLE:", role)
before = os.environ.get("HERMES_WRITE_SAFE_ROOT", "")
print("BEFORE_HAS_PROBE:", {probe!r} in before)
# The hook the plugin registers: simulate one write_file call.
mod.guard(tool_name="write_file", args={{"path": "x"}}, session_id="s")
after = os.environ.get("HERMES_WRITE_SAFE_ROOT", "")
print("AFTER_HAS_PROBE:", {probe!r} in after)
print("AFTER_ROOTS:", len([r for r in after.split(":") if r]))
'''


def main() -> int:
    plugin_file = ROOT / "tools" / "plugins" / "write-root-guard" / "__init__.py"
    code = CHILD.format(
        profile_home=str(PROFILE_HOME),
        plugin_dir=str(plugin_file.parent),
        plugin_file=str(plugin_file),
        probe=PROBE,
    )
    r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True,
                       env={**os.environ, "HERMES_HOME": str(PROFILE_HOME)})
    print(r.stdout)
    if r.stderr.strip():
        print("--- stderr ---")
        print(r.stderr.strip()[:800])
    ok = "AFTER_HAS_PROBE: True" in r.stdout
    print()
    print("RESULT: PASS" if ok else "RESULT: THE PLUGIN DID NOT ADD THE NEW PROJECT")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
