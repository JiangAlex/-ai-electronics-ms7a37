"""Where do the QA round-3 reasons route to? (2026-12-25 17:0x)

The owner ruled that the report must expose the 16.06 mm2 and that step 4
must add U-21/U-22. QA round 3 (issued after step 3's 16:38 re-run) instead
demanded that every 16.06 be changed to 0.00 mm2 - the opposite direction.
The PM must not arbitrate that in prose, so step 3 has been given a
falsifiable re-measurement brief and step 4 must write whichever number
step 3 measures.

QA round 3 has a second reason: the step-4 worklog claims it added a
D-039 annotation to step 2's file (pcb_s2_place_stackup) that was never
written. That reason names TWO files owned by TWO steps:
  * pcb_s2_place_stackup_v0.1_20251225.md  -> step 2 (place_stackup)
  * logs/worklog/g3_work4_rf_power_report_20251225.md -> step 4

This probe prints the routing result so the owner can see which step gets
which reason, and checks that the reason does not leak into steps 1 and 3.
"""
import json
import sys
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
sys.path.insert(0, str(ROOT / "projects" / "esp32s3-barcode-scanner" / "06_test"))

import queue_core as qc  # noqa: E402

PROJECT = "barcode-scanner-ms7a37"
GATE = "G3"

routed = qc._split_qa_reasons_by_file(PROJECT, GATE)
print("=== routed reason counts per step")
for k, v in sorted(routed.items()):
    print(f"  {k:>16}: {len(v)}")

print("\n=== step 2 (place_stackup) gets")
for r in routed.get("place_stackup", []):
    print("  -", r[:220])

print("\n=== step 3 (route_drc) gets")
for r in routed.get("route_drc", []):
    print("  -", r[:220])

print("\n=== step 4 (rf_power_report) gets")
for r in routed.get("rf_power_report", []):
    print("  -", r[:220])

print("\n=== reasons that went to EVERY step ('_all')")
for r in routed.get("_all", []):
    print("  -", r[:220])

print("\n=== steps that must NOT get anything")
for key in ("parity", "outline_place"):
    got = routed.get(key, [])
    print(f"  {key}: {len(got)} reason(s)")
    for r in got:
        print("     -", r[:160])
