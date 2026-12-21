"""The three root generators must agree.

  * gen_agents.py      - the official one, run by hand
  * queue_core.py      - the one the web page calls
  * write-root-guard   - the plugin that refreshes the running gateways

When they drift, an agent can write into a directory after one of them
ran and not after another one. That failure only shows up as "write
denied" in a queue run, hours later.

Usage: python3 check_all_roots_agree.py
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
sys.path.insert(0, str(ROOT / "projects" / "esp32s3-barcode-scanner" / "06_test"))

import queue_core as qc  # noqa: E402

GEN = ROOT / "tools" / "scripts" / "gen_agents.py"
PLUGIN = ROOT / "tools" / "plugins" / "write-root-guard" / "__init__.py"


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def main() -> int:
    gen = load("gen_agents_cmp", GEN)
    plugin = load("wrg_cmp", PLUGIN)
    # The plugin runs inside a gateway process; it reads the role from
    # HERMES_HOME. The comparison does not depend on the role mapping,
    # only on the roots per role.
    bad = 0
    for role in qc.ROLE_NAMES:
        a = sorted(gen.write_roots(role))
        b = sorted(qc.write_roots(role))
        c = sorted(plugin.compute_roots(role))
        if a == b == c:
            print(f"{role:16} OK  ({len(a)} roots)")
            continue
        bad += 1
        print(f"{role:16} DIFFERS")
        for x in sorted(set(a) - set(b)):
            print(f"    only gen_agents : {x}")
        for x in sorted(set(b) - set(a)):
            print(f"    only queue_core : {x}")
        for x in sorted(set(c) - set(b)):
            print(f"    only plugin     : {x}")
        for x in sorted(set(b) - set(c)):
            print(f"    missing in plugin: {x}")
    print()
    if bad:
        print(f"RESULT: {bad} role(s) differ")
        return 1
    print("RESULT: ALL THREE GENERATORS AGREE")
    return 0


if __name__ == "__main__":
    sys.exit(main())
