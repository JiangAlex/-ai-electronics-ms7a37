"""Guard: the tests must not touch the real profile .env files.

create_project() refreshes the write sandbox, which writes into the
profile .env files. A test that calls it without isolating the profile
directory rewrites the sandbox of the running profiles with its own
temporary paths - and the agents then cannot write into the real
projects any more.

This test runs the whole suite and checks that the real .env files are
byte for byte what they were before. It is the last line of defence
against that kind of pollution.

Usage: python3 check_real_env_untouched.py
"""
from __future__ import annotations

import hashlib
import subprocess
import sys
from pathlib import Path

PROFILES = Path("/home/alex_chiang/.hermes/profiles")
NAMES = ["ms7a37-pm", "ms7a37-rd", "ms7a37-product", "ms7a37-ceo", "ms7a37-qa", "ms7a37-fw"]
TESTS = Path("/home/alex_chiang/ai-electronics-ms7a37/projects/esp32s3-barcode-scanner/06_test/tests")


def digest() -> dict[str, str]:
    out = {}
    for name in NAMES:
        env = PROFILES / name / ".env"
        if env.exists():
            out[name] = hashlib.sha256(env.read_bytes()).hexdigest()
    return out


def main() -> int:
    before = digest()
    r = subprocess.run(["python3", "/usr/bin/pytest", str(TESTS), "-q"],
                       capture_output=True, text=True,
                       cwd="/home/alex_chiang/ai-electronics-ms7a37")
    last = [ln for ln in ((r.stdout or "") + (r.stderr or "")).strip().splitlines() if ln.strip()]
    print("suite:", last[-1] if last else "(no output)")
    after = digest()

    changed = [n for n in before if before.get(n) != after.get(n)]
    if changed:
        print("CHANGED:", ", ".join(changed))
        print("RESULT: THE REAL PROFILES WERE TOUCHED - a test is not isolated")
        return 1
    print("real .env files unchanged:", len(before), "profiles")
    print("RESULT: THE REAL PROFILES ARE SAFE")
    return 0


if __name__ == "__main__":
    sys.exit(main())
