"""Rebuild the G3 request file from the CURRENT queue_core (PM action).

Why: the runner loads the request ONCE when it starts. The request file
on disk was written when the owner pressed the button the last time -
before the PM's 2026-12-25 17:0x fixes (step 3's re-measurement brief,
step 4's dynamic value, the PM override of the QA reason). If the owner
runs the queue with that stale file, the fixes never reach the agents.

The owner still presses the start button / types `/q run <id>` - the PM
does not start the gate (electronics-pm-operations 3.5).

This only writes the request FILE. It does not launch anything.
"""
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
MOD = ROOT / "projects" / "esp32s3-barcode-scanner" / "06_test" / "queue_core.py"
PROJECT = "barcode-scanner-ms7a37"
GATE = "G3"

spec = importlib.util.spec_from_file_location("qc", MOD)
qc = importlib.util.module_from_spec(spec)
sys.modules["qc"] = qc
spec.loader.exec_module(qc)

req = qc.build_gate_request(PROJECT, GATE)
name = req["name"]
path = qc.REQUESTS_DIR / f"{name}.json"
qc.REQUESTS_DIR.mkdir(parents=True, exist_ok=True)

old = path.read_text(encoding="utf-8") if path.exists() else ""
path.write_text(json.dumps(req, ensure_ascii=False, indent=1), encoding="utf-8")
new = path.read_text(encoding="utf-8")

print("request name:", name)
print("path        :", path)
print("changed     :", old != new)
print("bytes old/new:", len(old), "/", len(new))

# verify the three fixes are actually IN the file on disk
checks = {
    "step 3 names the re-measurement brief":
        "redo_g3_step3_keepout_pour_recheck_20251225.md" in new,
    "step 3 has its OWN acceptance criteria":
        "本棒＝第 3 棒補測" in new,
    "step 3's re-measurement is recorded as DONE (19:1x)":
        "本棒的補測已完成並定案" in new,
    "step 4 writes the settled 0.00 figure":
        "本棒照 0.00 mm² 寫" in new,
    "step 4 must not present 16.06 as a real defect":
        "16.06 是量測假象" in new,
    "step 4 names the PM verification files":
        ("todo_qa3_verify_20251225.md" in new
         and "todo_pour_scale_correction_20261225.md" in new),
    # 2026-12-25 20:5x (PM): the PM override is applied at RUN time
    # (_pm_override_qa_reason wraps each QA reason before it is handed to a
    # step), so it never appears in the request's static text. What the
    # request must carry is the settled-ruling wording and the QA list
    # that no longer demands "hard-code neither value".
    "the PM override of the QA reason is present":
        "【PM 裁決" in new,
    "the override now UPHOLDS the QA demand":
        "QA 這條理由要求把 16.06 mm² 改為 0.00 mm² 是成立的" in new
        or "不得再把 16.06 當成待修的真實缺陷" in new,
    "QA baton checks the three-way consistency":
        "antenna_keepout_pour_check" in new,
    "QA is told not to pick a number":
        "不得自行選定任一數值" in new,
    "the stale 'premise disproved' wording is gone":
        "前提已被獨立查證為不成立" not in new,
    "QA is told the accepted evidence citation format":
        "QA 報告的證據寫法" in new,
    "step 2 is told about the qa4 fixes":
        "qa4_three_fixes_20261225.md" in new,
    "step 4 is told about the qa4 fixes":
        "qa4_three_fixes_20261225.md" in new,
    "the qa4 instruction file exists on disk":
        (ROOT / "projects" / "barcode-scanner-ms7a37" / "logs" / "dispatch"
         / "qa4_three_fixes_20261225.md").exists(),
}
bad = []
for k, v in checks.items():
    print(f"  [{'OK ' if v else 'FAIL'}] {k}")
    if not v:
        bad.append(k)

print("\nfile written, all fixes present" if not bad else
      f"\nfile written but MISSING: {bad}")
