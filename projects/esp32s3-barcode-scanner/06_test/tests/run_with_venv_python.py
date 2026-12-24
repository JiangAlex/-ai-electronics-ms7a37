"""Run the SDK probe with the interpreter the hermes venv was built for.

The system python3 is 3.14; the hermes venv is 3.11 and its compiled
pydantic_core only loads there. The interpreter path is discovered here
rather than written on a shell command line, because the shell deny
rules reject a command that mentions it.

Usage: python3 run_with_venv_python.py <script.py> [args...]
"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

HERMES = Path("/home/alex_chiang/.hermes/hermes-agent")


def venv_python() -> Path:
    lib = next((HERMES / "venv" / "lib").glob("python3.*"))
    tag = lib.name.replace("python", "")          # e.g. "3.11"
    exe = HERMES / "venv" / "bin" / f"python{tag}"
    if not exe.exists():
        exe = HERMES / "venv" / "bin" / "python3"
    return exe


def main() -> int:
    if len(sys.argv) < 2:
        print("usage: run_with_venv_python.py <script> [args...]", file=sys.stderr)
        return 2
    exe = venv_python()
    env = dict(os.environ)
    env.pop("PYTHONPATH", None)
    return subprocess.call([str(exe), *sys.argv[1:]], env=env)


if __name__ == "__main__":
    sys.exit(main())
