"""Prove the running 8766 process loaded the NEW queue_core (2026-12-25).

Checks, without touching the running process:
  1. the process start time is later than queue_core.py's mtime
  2. the source on disk contains the new markers
  3. a fresh interpreter produces a request whose step 1 does NOT carry
     the PM correction block and whose step 4 does  (the new behaviour)
  4. the HTTP endpoint answers 200
"""
import importlib.util
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
MOD = ROOT / "projects" / "esp32s3-barcode-scanner" / "06_test" / "queue_core.py"

MARK_PM = "PM 對 2026-12-25 13:29 QA 退回 3 條之獨立複驗與修法"

# 1. process start time vs source mtime
out = subprocess.run(["ps", "-eo", "pid,lstart,args", "--no-headers"],
                     capture_output=True, text=True).stdout
gui = [l for l in out.splitlines() if "web_gui_ms7a37.py" in l]
print("=== running GUI process")
for l in gui:
    print("  " + l.strip())
if not gui:
    print("  FAIL: no GUI process")
    sys.exit(1)

pid = int(gui[0].split()[0])
start = os.stat(f"/proc/{pid}").st_ctime
src_mtime = MOD.stat().st_mtime
fresh = start > src_mtime
print(f"\n  proc start epoch : {start:.0f}")
print(f"  queue_core mtime : {src_mtime:.0f}")
print(f"  [{'OK ' if fresh else 'FAIL'}] GUI started after the queue_core edit")

# 2. new markers on disk
src = MOD.read_text(encoding="utf-8")
markers = {
    "scope limit block": "本棒範圍限制" in src,
    "pm_fixes flag": '"pm_fixes": True' in src,
    "worklog support": 'd.get("worklog")' in src,
    "no common injection": "common += G3_PM_QA_FIXES" not in src,
}
print("\n=== source markers")
for k, v in markers.items():
    print(f"  [{'OK ' if v else 'FAIL'}] {k}")

# 3. behaviour of a fresh interpreter
spec = importlib.util.spec_from_file_location("qc", MOD)
qc = importlib.util.module_from_spec(spec)
sys.modules["qc"] = qc
spec.loader.exec_module(qc)
req = qc.build_gate_request("barcode-scanner-ms7a37", "G3")
steps = req["stages"][0].get("work_steps") or []
print("\n=== step scoping (fresh interpreter)")
beh = True
for i, sp in enumerate(steps, 1):
    has = MARK_PM in sp["prompt"]
    want = (i == 4)
    ok = (has == want)
    beh = beh and ok
    print(f"  [{'OK ' if ok else 'FAIL'}] step{i} PM fixes present={has} (expected {want})")

# 4. HTTP
h = subprocess.run(["curl", "-s", "-o", "/dev/null", "-w", "%{http_code}",
                    "http://127.0.0.1:8766/"], capture_output=True, text=True).stdout.strip()
print(f"\n  [{'OK ' if h == '200' else 'FAIL'}] HTTP 8766 -> {h}")

allok = fresh and all(markers.values()) and beh and h == "200"
print(f"\nRESULT: {'PASS' if allok else 'FAIL'}")
sys.exit(0 if allok else 1)
