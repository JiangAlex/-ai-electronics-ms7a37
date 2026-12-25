"""Verify the new step-3 checks actually catch the stackup + pour problems.

Two-way calibration:
  - GOOD: a file shaped like what the new step-3 spec demands (stackup
    section + copper pour census + geometry) must PASS.
    The real pcb_drc_v0.1_20261225.json on disk is the OLD shape (no pour
    census) - the baton must rewrite it, so the good file here is the old
    file plus the new pour section.
  - BAD: strip the stackup / geometry / pour sections -> must FAIL.

Runs against the runner's own step_check_problems, so this is the real
check and not a re-implementation of it.
"""
import importlib.util
import json
import shutil
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
sys.path.insert(0, str(ROOT / "projects" / "esp32s3-barcode-scanner" / "06_test"))
import queue_core as qc  # noqa: E402

spec = importlib.util.spec_from_file_location(
    "relay_queue", ROOT / "tools" / "scripts" / "relay_queue.py")
rq = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rq)

step = qc.GATE_WORK_STEPS["G3"][2]  # route_drc
print("=== step key:", step["key"])

REAL = ROOT / "projects" / "barcode-scanner-ms7a37" / "03_pcb" / "drafts" / "pcb_drc_v0.1_20261225.json"
base = json.loads(REAL.read_text(encoding="utf-8"))

# Build the GOOD file: the old file plus the new pour census section.
good_data = dict(base)
good_data["raw_stdout_copper_pour"] = {
    "pour_count": 2,
    "poured_count": 2,
    "pours": [
        {"layer": 15, "net": "GND", "line_width_mm": 0.254},
        {"layer": 16, "net": "3V3", "line_width_mm": 0.254},
    ],
}

tmp = Path(tempfile.mkdtemp(prefix="g3check_"))
good = tmp / "good.json"
good.write_text(json.dumps(good_data, ensure_ascii=False, indent=1), encoding="utf-8")

# BAD: strip stackup + geometry + pour sections
bad_data = dict(good_data)
for k in ("raw_stdout_physical_stackup", "raw_stdout_geometry_measurements",
          "raw_stdout_copper_pour"):
    bad_data.pop(k, None)
bad = tmp / "bad.json"
bad.write_text(json.dumps(bad_data, ensure_ascii=False), encoding="utf-8")


def run_checks(path):
    st = json.loads(json.dumps(step))
    for c in st["checks"]:
        c["file"] = str(path)
        c["fresh"] = False
    return rq.step_check_problems(st, started=time.time() - 3600)


probs_good = run_checks(good)
print()
print("=== GOOD file problems (expect none):", probs_good or "NONE")

probs_bad = run_checks(bad)
print()
print("=== BAD file problems (expect stackup/pour failures):")
for p in probs_bad:
    print("   -", p)

ok = (not probs_good) and bool(probs_bad)
print()
print("RESULT:", "PASS" if ok else "FAIL")
shutil.rmtree(tmp, ignore_errors=True)
sys.exit(0 if ok else 1)
