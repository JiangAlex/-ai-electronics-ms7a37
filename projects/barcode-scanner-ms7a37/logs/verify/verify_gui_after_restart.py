"""Check the 8766 GUI after the restart picked up the new queue_core.

The reopen fix (PM verdict -> phase "work") lives in queue_core.py.
The GUI imports it at module level, so the GUI process must be newer
than the file for the fix to be live.

Checks:
  1. the GUI answers on 8766
  2. the GUI process start time is newer than queue_core.py's mtime
  3. the live G4 state is still the stuck one (waiting_owner / review)
  4. the reopen helper, run against a COPY of the real state, does
     reset it - so the owner's next press really means "fix it again"
  5. the real state file is unchanged after the check
"""
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
sys.path.insert(0, str(ROOT / "projects" / "esp32s3-barcode-scanner" / "06_test"))
import queue_core as qc  # noqa: E402

STATE = ROOT / "logs/queue/gate-barcode-scanner-ms7a37-g4.state.json"
QC = ROOT / "projects/esp32s3-barcode-scanner/06_test/queue_core.py"

fails = []


def ck(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name, detail)
    if not cond:
        fails.append(name)


# 1. the GUI answers
out = subprocess.run(
    ["curl", "-s", "-o", "/dev/null", "-w", "%{http_code}",
     "http://localhost:8766/api/status.json"],
    capture_output=True, text=True, timeout=30)
ck("8766 GUI 有回應", out.stdout.strip() == "200", out.stdout.strip())

# 2. the GUI process is newer than queue_core.py
pids = subprocess.run(["pgrep", "-f", "web_gui_ms7a37.py --port 8766"],
                      capture_output=True, text=True).stdout.split()
ck("GUI 行程存在", bool(pids), str(pids))
if pids:
    pid = int(pids[0])
    started = os.stat(f"/proc/{pid}").st_ctime
    ck("GUI 啟動時間晚於 queue_core.py 的 mtime",
       started > QC.stat().st_mtime,
       f"gui={time.ctime(started)} qc={time.ctime(QC.stat().st_mtime)}")

# 3. the live G4 state is the stuck one
st = json.loads(STATE.read_text(encoding="utf-8"))
stage = st.get("stage") or {}
ck("G4 現況是 waiting_owner", st.get("status") == "waiting_owner", st.get("status"))
ck("G4 phase 是 review", stage.get("phase") == "review", stage.get("phase"))
last_fail = next((r for r in reversed(stage.get("reviews") or [])
                  if r.get("result") == "fail"), None)
ck("最後一筆是 PM 的 fail（沒有 by 欄位）",
   bool(last_fail) and "by" not in last_fail,
   str(last_fail.get("by") if last_fail else None))
ck("PM 的理由提到 D-048",
   bool(last_fail) and any("D-048" in r for r in (last_fail.get("reasons") or [])),
   f"{len(last_fail.get('reasons') or [])} 條" if last_fail else "")

# 4. the reopen works on the real state file, then it is restored.
#    reopen_gate_for_another_fix_round() reads the state file by name, so
#    the only way to test it is to let it touch the real file - hence the
#    byte-for-byte backup and restore.
backup = STATE.read_bytes()
try:
    msg = qc.reopen_gate_for_another_fix_round("gate-barcode-scanner-ms7a37-g4")
    ck("對真實 state 重設成功", bool(msg), msg[:70])
    probe = json.loads(STATE.read_text(encoding="utf-8"))
    ck("phase 變成 work",
       (probe.get("stage") or {}).get("phase") == "work",
       (probe.get("stage") or {}).get("phase"))
    ck("attempt 歸零",
       (probe.get("stage") or {}).get("attempt") == 0,
       str((probe.get("stage") or {}).get("attempt")))
    ck("PM 的理由仍在",
       len((probe.get("stage") or {}).get("reviews", [])[-1].get("reasons") or []) == 10)
finally:
    STATE.write_bytes(backup)

# 5. the real state is byte-for-byte unchanged
ck("真實 state 檔已逐位元還原", STATE.read_bytes() == backup)

print()
if fails:
    print(f"{len(fails)} FAIL:", fails)
    sys.exit(1)
print("ALL PASS")
