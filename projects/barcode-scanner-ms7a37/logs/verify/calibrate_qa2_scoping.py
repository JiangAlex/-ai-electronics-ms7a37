"""Two-way calibration of the G3 step-scoping fix for QA round 2 (2026-12-25).

Problem: relay_queue prepends the QA reasons to EVERY work step
(relay_queue.py:1188). On 2026-12-25 15:2x the QA round-2 reasons (both
about the STEP 4 report) went into step 2 as well; step 2 left its own
placement work, chased the report, wrote its tool calls as text and
produced nothing (G3-work-19 failed).

The runner is protected, so the fix must live in the prompt. It must:
  * tell every step which files it owns, and that reasons about other
    steps' files are not its job
  * keep the QA round-2 correction text in the step that owns the report
    (step 4) and NOT in steps 1-3
  * still carry the QA reasons somewhere so the owning step sees them

Calibration: good version must PASS, bad version (the scoping paragraph
removed) must be CAUGHT.
"""
import importlib.util
import sys
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
MOD = ROOT / "projects" / "esp32s3-barcode-scanner" / "06_test" / "queue_core.py"

spec = importlib.util.spec_from_file_location("qc", MOD)
qc = importlib.util.module_from_spec(spec)
sys.modules["qc"] = qc
spec.loader.exec_module(qc)

fails = []


def ck(name, cond, detail=""):
    print(f"  [{'OK ' if cond else 'FAIL'}] {name}" + (f"  -- {detail}" if detail else ""))
    if not cond:
        fails.append(name)


req = qc.build_gate_request("barcode-scanner-ms7a37", "G3")
stage = req["stages"][0]
steps = stage["work_steps"]
print(f"=== {len(steps)} steps")

print("\n=== every step states which files it owns")
for i, sp in enumerate(steps, 1):
    p = sp["prompt"]
    ck(f"step{i} prompt lists its own produces",
       all(sp["produces"][0] in p for _ in [0]))
    ck(f"step{i} prompt has the ownership rule", "【本棒只負責上面列出的那些檔案】" in p)
    ck(f"step{i} prompt says to ignore reasons about other files",
       "當它不存在" in p)

print("\n=== the QA round-2 correction text goes ONLY to step 4")
marks = ["result=VIOLATIONS", "16.06 mm²", "x=8.15 mm"]
for i, sp in enumerate(steps, 1):
    p = sp["prompt"]
    hit = [m for m in marks if m in p]
    if i == 4:
        ck("step4 carries the QA round-2 correction",
           len(hit) == len(marks), f"found {hit}")
    else:
        ck(f"step{i} does NOT carry the QA round-2 correction", not hit, f"found {hit}")

print("\n=== the PM fixes block stays in step 4 only")
for i, sp in enumerate(steps, 1):
    p = sp["prompt"]
    has = "PM 對 2026-12-25 13:29 QA 退回 3 條" in p
    if i == 4:
        ck("step4 carries the PM fixes block", has)
    else:
        ck(f"step{i} does not carry the PM fixes block", not has)

print("\n=== the QA reasons are still reachable")
qa_prompt = stage.get("work_prompt", "")
ck("QA baton prompt exists", bool(qa_prompt))
ck("the QA baton still sees the newest QA report path",
   "G3_qa2" in qa_prompt or "G3_qa" in qa_prompt,
   "the newest report is qa2")

print("\n=== BAD variant: scoping paragraph removed (must be caught)")
GOOD_MARK = "【本棒只負責上面列出的那些檔案】"
src = MOD.read_text()
idx = src.find(GOOD_MARK)
ck("the scoping paragraph is in the source", idx > 0)
if idx > 0:
    # remove the whole scoping block (from the marker to the end of its
    # string literal) - cutting a fixed number of characters split a
    # string literal in half and broke the module
    start = idx
    # the scoping block is the string literals from the marker line to the
    # line that starts the next literal - cut on line boundaries so the
    # module stays syntactically valid
    line_start = src.rfind("\n", 0, idx) + 1
    end = src.find('+ "做完實測才寫交付物', idx)
    end_line = src.rfind("\n", 0, end) + 1
    ck("the end of the scoping block is found", end > idx and end_line > line_start)
    if end > idx and end_line > line_start:
        broken = src[:line_start] + src[end_line:]
        tmp = Path("/tmp/qc_broken_scoping.py")
        tmp.write_text(broken)
        spec2 = importlib.util.spec_from_file_location("qc_broken", tmp)
        qc2 = importlib.util.module_from_spec(spec2)
        sys.modules["qc_broken"] = qc2
        try:
            spec2.loader.exec_module(qc2)
            r2 = qc2.build_gate_request("barcode-scanner-ms7a37", "G3")
            s2 = r2["stages"][0]["work_steps"]
            still = any(GOOD_MARK in sp["prompt"] for sp in s2)
            ck("BAD version is caught (scoping paragraph gone)", not still)
        except Exception as e:
            ck("BAD version is caught (module still imports)", False, str(e)[:120])
        finally:
            tmp.unlink(missing_ok=True)

print(f"\nRESULT: {'PASS' if not fails else 'FAIL -> ' + ', '.join(fails)}")
sys.exit(1 if fails else 0)
