"""Clear the failed gate-barcode-scanner-ms7a37-g0 run so it can start clean.

What this removes:
  * the failed state file
  * the failed baton logs

What this keeps:
  * the request file (it is valid and is what the run needs)
  * every real output (there are none - the run died at the assign
    stage before producing anything, so nothing is deleted)

The order matters: stop the process first, then delete the files. The
other way round leaves a state file that says "running" with no process
behind it, and the next run would skip the baton forever.

Usage: python3 clear_failed_g0.py [--dry-run]
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
QUEUE = "gate-barcode-scanner-ms7a37-g0"
STATE = ROOT / "logs" / "queue" / f"{QUEUE}.state.json"
BATON_DIR = ROOT / "logs" / "queue" / QUEUE
REQUEST = ROOT / "logs" / "queue" / "requests" / f"{QUEUE}.json"

# The three outputs the G0 stage declares. They must not exist before
# the rerun, otherwise the runner would treat them as already produced.
PROJECT = ROOT / "projects" / "barcode-scanner-ms7a37"
EXPECTED_OUTPUTS = [
    PROJECT / "logs" / "dispatch" / f"queue_{QUEUE}_G0_plan.md",
    PROJECT / "00_requirements" / "product_spec_v0.1_20261221.md",
    PROJECT / "reviews" / "gate_review_G0_v0.1_20261221.md",
]


def main() -> int:
    dry = "--dry-run" in sys.argv

    print(f"request file: {REQUEST}")
    print(f"  exists: {REQUEST.exists()}")
    print()

    print("expected outputs (must be absent before the rerun):")
    for p in EXPECTED_OUTPUTS:
        exists = p.exists()
        flag = "PRESENT" if exists else "absent"
        print(f"  {flag:8} {p}")
        if exists:
            print("    ERROR: an output already exists; the runner would skip the work")
            return 1
    print()

    # 1. stop the runner if it is somehow alive
    if STATE.exists():
        try:
            data = json.loads(STATE.read_text(encoding="utf-8"))
        except Exception:
            data = {}
        pid = data.get("pid")
        alive = bool(pid) and Path(f"/proc/{pid}").exists()
        print(f"state pid={pid} alive={alive}")
        if alive:
            import os
            import signal
            print("  sending SIGTERM")
            if not dry:
                try:
                    os.kill(pid, signal.SIGTERM)
                except Exception as e:
                    print(f"  could not stop it: {e}")
        print(f"  status in state: {data.get('status')}")
        for b in data.get("batons") or []:
            print(f"    {b.get('id')}: {b.get('status')}  rc={b.get('rc')}  "
                  f"produced={len(b.get('produced') or [])}")
            if b.get("note"):
                print(f"      note: {str(b.get('note'))[:160]}")
    else:
        print("no state file")
    print()

    # 2. remove the failed state and the failed baton logs
    targets = []
    if STATE.exists():
        targets.append(STATE)
    if BATON_DIR.is_dir():
        targets.append(BATON_DIR)
    for t in targets:
        print(f"would remove: {t}" if dry else f"removing: {t}")
        if not dry:
            if t.is_dir():
                shutil.rmtree(t)
            else:
                t.unlink()
    if not targets:
        print("nothing to remove")

    print()
    print("kept:")
    print(f"  request: {REQUEST} (exists={REQUEST.exists()})")
    print("RESULT: clean" if not dry else "RESULT: dry run, nothing changed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
