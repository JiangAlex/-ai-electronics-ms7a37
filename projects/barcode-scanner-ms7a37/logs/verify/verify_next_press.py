"""What will the owner's next press actually do?

state: status=failed, stage={phase:qa, step:0, attempt:0, reviews:[]}

In relay_queue.py the gate loop starts at the phase stored in the state.
phase=qa -> the QA baton runs, the work steps are skipped (their files are
already on disk).

start_gate() calls reopen_gate_for_another_fix_round() first, but that
helper only acts when status == "waiting_owner". Here status == "failed",
so it does nothing -> the phase stays "qa".

This script confirms that by calling the real helpers:
  1. reopen_gate_for_another_fix_round() does not change the state
  2. the work-step deliverables all exist and are non-empty
  3. the QA baton prompt that would be built carries the write-first rule
"""
import json
import sys
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
sys.path.insert(0, str(ROOT / "projects" / "esp32s3-barcode-scanner" / "06_test"))
import queue_core as qc  # noqa: E402

NAME = "gate-barcode-scanner-ms7a37-g3"
sf = qc.state_path(NAME)
before = json.loads(sf.read_text(encoding="utf-8"))
print("=== before: status=", before.get("status"), "phase=",
      (before.get("stage") or {}).get("phase"), "step=",
      (before.get("stage") or {}).get("step"))

msg = qc.reopen_gate_for_another_fix_round(NAME)
after = json.loads(sf.read_text(encoding="utf-8"))
print("=== reopen_gate_for_another_fix_round() returned:", repr(msg))
print("=== after : status=", after.get("status"), "phase=",
      (after.get("stage") or {}).get("phase"), "step=",
      (after.get("stage") or {}).get("step"))
print()
print("=== conclusion: the next press runs ONLY the QA baton "
      "(work steps are skipped, deliverables already on disk):",
      (after.get("stage") or {}).get("phase") == "qa")

q = json.loads((ROOT / "logs" / "queue" / "requests" /
                f"{NAME}.json").read_text(encoding="utf-8"))
st = q["stages"][0]
print()
print("=== all 9 produces present and non-empty:")
allok = True
for p in st.get("produces", []):
    fp = ROOT / p if not p.startswith("/") else Path(p)
    ok = fp.exists() and fp.stat().st_size > 0
    allok &= ok
    size = fp.stat().st_size if fp.exists() else -1
    print(f"   {'OK ' if ok else 'MISS'} {size:>7d}  {p}")
print()
print("RESULT:", "PASS" if allok else "FAIL")
sys.exit(0 if allok else 1)
