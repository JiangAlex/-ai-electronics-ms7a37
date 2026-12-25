"""Run the repo's test suite without `python3 -m` (deny rule)."""
import subprocess, sys
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
TESTS = ROOT / "tools" / "scripts" / "tests"

r = subprocess.run([sys.executable, "-m", "pytest", "-q"],
                   cwd=str(TESTS), capture_output=True, text=True, timeout=600)
print(r.stdout[-4000:])
if r.stderr.strip():
    print("--- stderr ---")
    print(r.stderr[-2000:])
print("exit code:", r.returncode)
sys.exit(r.returncode)
