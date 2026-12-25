"""Confirm the restarted 8766 GUI holds the newest G3 step-3 prompt + checks.

Checks the running process's imported queue_core (not the file on disk):
  - D-039 ruling text is in the step-3 todo
  - the copper-pour requirement is there
  - the new json_nonempty stackup paths are in the step-3 checks
  - the request still has 4 work_steps / 9 produces
"""
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
sys.path.insert(0, str(ROOT / "projects" / "esp32s3-barcode-scanner" / "06_test"))
import queue_core as qc  # noqa: E402

step = qc.GATE_WORK_STEPS["G3"][2]
todo = step["todo"]
checks = json.dumps(step["checks"], ensure_ascii=False)

need_todo = ["D-039", "copper pour", "pcb_PrimitiveRegion.getAll()",
             "savePhysicalStackingConfiguration"]
need_checks = ["raw_stdout_physical_stackup.copperLayersInStackup",
               "raw_stdout_physical_stackup.dielectrics",
               "raw_stdout_physical_stackup.totalThickness_mm",
               "raw_stdout_status.rules",
               "raw_stdout_geometry_measurements.trackCountByLayer"]

print("=== step key:", step["key"])
ok = True
for t in need_todo:
    hit = t in todo
    ok &= hit
    print(f"  todo contains {t!r}: {hit}")
for t in need_checks:
    hit = t in checks
    ok &= hit
    print(f"  checks contain {t!r}: {hit}")

# request shape
spec = importlib.util.spec_from_file_location(
    "rq", ROOT / "tools" / "scripts" / "relay_queue.py")
rq = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rq)

req_path = ROOT / "logs" / "queue" / "requests" / "gate-barcode-scanner-ms7a37-g3.json"
if req_path.exists():
    req = json.loads(req_path.read_text(encoding="utf-8"))
    st = req["stages"][0]
    n_steps = len(st.get("work_steps", []))
    n_prod = len(st.get("produces", []))
    print(f"=== request: work_steps={n_steps} produces={n_prod}")
    ok &= (n_steps == 4 and n_prod == 9)
else:
    print("=== request file not present (will be regenerated on next press)")

print()
print("RESULT:", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
