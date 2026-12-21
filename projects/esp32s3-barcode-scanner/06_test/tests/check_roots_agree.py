"""The two root generators must produce the same sandbox.

gen_agents.py (the official one, run by hand) and queue_core.py (the one
the web page calls) both compute the write sandbox. When they drift, the
agent can write into a directory after one of them ran and not after the
other one - a failure that only shows up as "write denied" in a queue
run, hours later.

This test runs both and compares them.

Usage: python3 check_roots_agree.py
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
sys.path.insert(0, str(ROOT / "projects" / "esp32s3-barcode-scanner" / "06_test"))

import queue_core as qc  # noqa: E402

GEN = ROOT / "tools" / "scripts" / "gen_agents.py"


def load_gen_agents():
    spec = importlib.util.spec_from_file_location("gen_agents_cmp", GEN)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules["gen_agents_cmp"] = mod
    spec.loader.exec_module(mod)
    return mod


def main() -> int:
    gen = load_gen_agents()
    roles = list(qc.ROLE_NAMES)
    bad = 0
    for role in roles:
        a = sorted(gen.write_roots(role))
        b = sorted(qc.write_roots(role))
        if a == b:
            print(f"{role:16} OK  ({len(a)} roots)")
            continue
        bad += 1
        only_gen = sorted(set(a) - set(b))
        only_core = sorted(set(b) - set(a))
        print(f"{role:16} DIFFERS")
        for x in only_gen:
            print(f"    only gen_agents : {x}")
        for x in only_core:
            print(f"    only queue_core : {x}")
    print()
    if bad:
        print(f"RESULT: {bad} role(s) differ")
        return 1
    print("RESULT: THE TWO GENERATORS AGREE")
    return 0


if __name__ == "__main__":
    sys.exit(main())
