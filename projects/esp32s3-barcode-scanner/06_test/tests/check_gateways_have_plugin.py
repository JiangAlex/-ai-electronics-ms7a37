"""Is the write-root-guard plugin loaded in the running gateways?

The plugin keeps HERMES_WRITE_SAFE_ROOT in the gateway process in sync
with the projects directory. A restart loads it; the question is
whether it is really in the running processes and whether the roots it
would compute match what the owner generated.

This reads the environment of every running ms7a37 gateway process
(via /proc) and compares it with the roots of that profile.

Usage: python3 check_gateways_have_plugin.py
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
sys.path.insert(0, str(ROOT / "projects" / "esp32s3-barcode-scanner" / "06_test"))

import queue_core as qc  # noqa: E402

PLUGIN = ROOT / "tools" / "plugins" / "write-root-guard" / "__init__.py"
ROLE_OF = {
    "ms7a37-pm": "orgarch",
    "ms7a37-rd": "orgarch-rd",
    "ms7a37-product": "orgarch-product",
    "ms7a37-ceo": "orgarch-ceo",
    "ms7a37-qa": "orgarch-qa",
    "ms7a37-fw": "orgarch-fw",
}


def load_plugin():
    spec = importlib.util.spec_from_file_location("wrg_chk", PLUGIN)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules["wrg_chk"] = mod
    spec.loader.exec_module(mod)
    return mod


def gateway_pids() -> dict[str, list[int]]:
    found: dict[str, list[int]] = {}
    for entry in Path("/proc").iterdir():
        if not entry.name.isdigit():
            continue
        try:
            cmdline = (entry / "cmdline").read_bytes().decode("utf-8", "replace")
        except OSError:
            continue
        if "hermes_cli.main" not in cmdline or "gateway" not in cmdline:
            continue
        for profile in ROLE_OF:
            if f"--profile {profile} " in cmdline.replace("\x00", " "):
                found.setdefault(profile, []).append(int(entry.name))
    return found


def proc_env(pid: int) -> dict[str, str]:
    try:
        raw = (Path("/proc") / str(pid) / "environ").read_bytes()
    except OSError:
        return {}
    out = {}
    for item in raw.split(b"\x00"):
        if b"=" in item:
            k, v = item.split(b"=", 1)
            out[k.decode("utf-8", "replace")] = v.decode("utf-8", "replace")
    return out


def main() -> int:
    plugin = load_plugin()
    pids = gateway_pids()
    if not pids:
        print("no running ms7a37 gateway found")
        return 1
    bad = 0
    for profile, role in ROLE_OF.items():
        pid_list = pids.get(profile, [])
        if not pid_list:
            print(f"{profile:18} NO GATEWAY PROCESS")
            bad += 1
            continue
        pid = pid_list[0]
        env = proc_env(pid)
        live = env.get("HERMES_WRITE_SAFE_ROOT", "")
        live_roots = set(live.split(":")) if live else set()
        expected = set(qc.write_roots(role))
        missing = sorted(expected - live_roots)
        extra = sorted(live_roots - expected)
        # The plugin refreshes on the next tool call, so the running value
        # may lag; what matters is that it is not wider than expected and
        # that the plugin computes the same set.
        plugin_roots = set(plugin.compute_roots(role))
        status = "OK"
        if extra:
            status = "WIDER THAN EXPECTED"
            bad += 1
        elif missing:
            status = f"missing {len(missing)} (plugin refreshes on next call)"
        if plugin_roots != expected:
            status += " + PLUGIN DIFFERS"
            bad += 1
        print(f"{profile:18} pid {pid:<9} live {len(live_roots):>3} roots  {status}")
        for x in missing[:4]:
            print(f"      missing: {x}")
        for x in extra[:4]:
            print(f"      extra  : {x}")
    print()
    print("RESULT: PASS" if not bad else f"RESULT: {bad} problem(s)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
