"""Is the hook really registered with the Hermes plugin manager?

Loading the plugin module by hand proves the logic. This proves the
wiring: it asks the real PluginManager to discover the plugins of the
profile, then checks that a pre_tool_call hook is registered and that
calling it refreshes the sandbox.

Usage: python3 check_hook_registered.py
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

PROFILE_HOME = Path("/home/alex_chiang/.hermes/profiles/ms7a37-pm")
PROBE = "plugin-live-probe"


def main() -> int:
    os.environ["HERMES_HOME"] = str(PROFILE_HOME)
    # hermes_cli lives in the hermes-agent checkout; the venv site-packages
    # are added so its dependencies resolve too.
    sys.path.insert(0, "/home/alex_chiang/.hermes/hermes-agent")
    for sp in Path("/home/alex_chiang/.hermes/hermes-agent/venv/lib").glob("python*/site-packages"):
        sys.path.append(str(sp))

    from hermes_cli.plugins import get_plugin_manager, invoke_hook

    manager = get_plugin_manager()
    manager.discover_and_load()

    # Which plugins are loaded, and do any of them register pre_tool_call?
    loaded = getattr(manager, "plugins", None) or getattr(manager, "_plugins", None)
    names = []
    if isinstance(loaded, dict):
        names = list(loaded.keys())
    elif isinstance(loaded, (list, tuple)):
        names = [getattr(p, "name", str(p)) for p in loaded]
    print("loaded plugins:", len(names))
    print("write-root-guard loaded:", any("write-root-guard" in str(n) for n in names))

    before = os.environ.get("HERMES_WRITE_SAFE_ROOT", "")
    print("BEFORE_HAS_PROBE:", PROBE in before)

    # Call the hook exactly the way the tool executor does.
    results = invoke_hook(
        "pre_tool_call",
        tool_name="write_file",
        args={"path": f"projects/{PROBE}/06_test/probe.md"},
        session_id="probe",
    )
    after = os.environ.get("HERMES_WRITE_SAFE_ROOT", "")
    print("HOOK_CALLED:", True)
    print("AFTER_HAS_PROBE:", PROBE in after)
    print("AFTER_ROOTS:", len([r for r in after.split(":") if r]))
    print()
    ok = PROBE in after
    print("RESULT: PASS" if ok else "RESULT: THE REGISTERED HOOK DID NOT REFRESH")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
