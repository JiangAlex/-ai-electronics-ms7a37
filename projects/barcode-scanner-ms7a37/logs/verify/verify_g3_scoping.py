"""Verify the G3 work-step scoping fix (2026-12-25 14:0x).

Problem: relay_queue prepends the QA reasons to EVERY work step, and the PM
put the corrections in `common` (also injected into every step). Step 1
(parity, 20-min budget) left its own file to edit the final report and
was cut off with nothing produced (G3-work-12, 13:55).

Check (both directions, per the skill's calibration rule):
  * step 1/2/3 prompts must NOT carry the PM correction block
  * step 4 prompt MUST carry it, plus the R16 formula
  * every step must carry its own scope limit
  * every step must list its worklog in produces
  * the QA baton (work_prompt) must carry the PM correction summary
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

PROJECT = "barcode-scanner-ms7a37"
GATE = "G3"

MARK_PM = "PM 對 2026-12-25 13:29 QA 退回 3 條之獨立複驗與修法"
MARK_R16 = "P = (VPROG/RPROG)² × RPROG"
MARK_WL = "logs/worklog/g3_work"

req = qc.build_gate_request(PROJECT, GATE)
st = req["stages"][0]
steps = st.get("work_steps") or []
wp = st.get("work_prompt", "")

fails = []


def check(name, cond, detail=""):
    print(f"  [{'OK ' if cond else 'FAIL'}] {name}" + (f"  -- {detail}" if detail else ""))
    if not cond:
        fails.append(name)


print("=== work steps")
print(f"  steps: {len(steps)}")
for i, sp in enumerate(steps, 1):
    p = sp["prompt"]
    print(f"\n  step {i}: {sp.get('label')}  timeout={sp.get('timeout')}")
    print(f"    produces: {[Path(x).name for x in sp.get('produces', [])]}")
    # step 4 carries its own scope wording ("本棒就是負責修正 QA 退回 3 條的那一棒")
    # instead of the "本棒範圍限制" header the other three use.
    check(f"step{i} has scope limit",
          "本棒範圍限制" in p or "本棒就是負責修正" in p)
    check(f"step{i} lists a worklog", MARK_WL in p)
    check(f"step{i} worklog in produces",
          any("logs/worklog/" in x for x in sp.get("produces", [])))

print("\n=== PM correction block routing")
for i, sp in enumerate(steps, 1):
    p = sp["prompt"]
    has = MARK_PM in p
    if i == 4:
        check("step4 carries PM fixes", has)
        check("step4 carries R16 formula", MARK_R16 in p)
        check("step4 says R16 fix is NOT QA's", "不要照抄 QA" in p or "QA 建議的修法也是錯的" in p)
    else:
        check(f"step{i} does NOT carry PM fixes", not has,
              "leaked to the wrong baton" if has else "")

print("\n=== QA baton (work_prompt)")
check("QA prompt carries PM verification summary", "PM 對上一輪 QA 退回 3 條的獨立複驗結果" in wp)
check("QA prompt carries correct R16 power", "0.45 mW" in wp)
check("QA prompt warns QA's own fix is wrong", "QA 自己給的 R16 修法也是錯的" in wp)

print("\n=== owner ruling (D-040) still reaches the request")
check("D-040 ruling present", "D-040" in wp or "Inner1 恢復成整塊 GND" in wp)

print("\n=== totals")
print(f"  step timeouts: {[sp.get('timeout') for sp in steps]} "
      f"total={sum(sp.get('timeout', 0) for sp in steps)}s")
print(f"\nRESULT: {'PASS' if not fails else 'FAIL -> ' + ', '.join(fails)}")
sys.exit(1 if fails else 0)
