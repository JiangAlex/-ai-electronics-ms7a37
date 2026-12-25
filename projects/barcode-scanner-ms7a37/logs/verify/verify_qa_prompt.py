"""Does the QA baton prompt carry the write-first paragraph?

relay_queue.py line 1215-1216 builds the QA task text from
    stage["work_prompt"]
and work_prompt is where queue_core appends GATE_WORK_EXTRA.
So the paragraph must be in work_prompt - NOT in work_steps[].prompt.

Trace the real chain:
  GATE_WORK_EXTRA["G3"]  ->  stage["work_prompt"]  ->  qa_prompt(task,...)
  where task = "專案 ... 關卡 G3 ...\\n" + stage["work_prompt"]
"""
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
sys.path.insert(0, str(ROOT / "projects" / "esp32s3-barcode-scanner" / "06_test"))
import queue_core as qc  # noqa: E402

spec = importlib.util.spec_from_file_location(
    "relay_queue", ROOT / "tools" / "scripts" / "relay_queue.py")
rq = importlib.util.module_from_spec(spec)
sys.modules["relay_queue"] = rq
spec.loader.exec_module(rq)

MARKERS = ["先把 QA 報告寫出來",
           "G3-qa-1 就是這樣失敗的",
           "pour_count=2",
           "不需要重新查證整個板子"]

q = qc.build_gate_request("barcode-scanner-ms7a37", "G3")
st = q["stages"][0]
wp = st.get("work_prompt", "")

print("=== stage work_prompt length:", len(wp))
print("=== work_prompt contains the QA paragraph:")
ok = True
for m in MARKERS:
    hit = m in wp
    ok &= hit
    print(f"   {m!r}: {hit}")

# Build the QA task exactly the way relay_queue does, then qa_prompt.
task = (f"專案 {q['project']} 關卡 G3，負責角色 {st.get('owner_profile')}。"
        f"本關計畫（PM 寫的）：/plan.md\n" + wp)
qa_p = rq.qa_prompt(task, ["/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/03_pcb/drafts/pcb_drc_v0.1_20261225.json"],
                    None, q["project"])
print()
print("=== final QA baton prompt length:", len(qa_p))
print("=== final QA baton prompt contains the markers:")
for m in MARKERS:
    hit = m in qa_p
    ok &= hit
    print(f"   {m!r}: {hit}")

# Negative calibration: the G3-only marker must not leak into another
# gate's work_prompt. G1 is already approved so build_gate_request refuses
# it - check the raw dict instead.
g1_extra = qc.GATE_WORK_EXTRA.get("G1", "")
g1_has = "pour_count=2" in g1_extra
ok &= not g1_has
print()
print("=== negative check: G1's own extra must NOT carry the G3-only marker:")
print(f"   G1 extra has 'pour_count=2': {g1_has} (expect False)")
g3_has = "pour_count=2" in qc.GATE_WORK_EXTRA.get("G3", "")
ok &= g3_has
print(f"   G3 extra has 'pour_count=2': {g3_has} (expect True)")

print()
print("RESULT:", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
