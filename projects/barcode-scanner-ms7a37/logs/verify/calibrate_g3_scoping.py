"""Two-way calibration of the G3 scoping check (2026-12-25 14:1x).

The scoping check must not be a tautology. Calibration:
  GOOD - the current source (fix in place)                       -> must PASS
  BAD  - the same request with the PM fixes injected back into
         every step (the 13:52 defect)                            -> must FAIL
The BAD variant is built in memory by monkeypatching the module; the
real source file is never modified.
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


def evaluate(req) -> list[str]:
    """The same assertions verify_g3_scoping.py makes."""
    fails = []
    st = req["stages"][0]
    steps = st.get("work_steps") or []
    wp = st.get("work_prompt", "")
    for i, sp in enumerate(steps, 1):
        p = sp["prompt"]
        if not ("本棒範圍限制" in p or "本棒就是負責修正" in p):
            fails.append(f"step{i} has scope limit")
        if "logs/worklog/g3_work" not in p:
            fails.append(f"step{i} lists a worklog")
        if not any("logs/worklog/" in x for x in sp.get("produces", [])):
            fails.append(f"step{i} worklog in produces")
        has = MARK_PM in p
        if i == 4:
            if not has:
                fails.append("step4 carries PM fixes")
            if MARK_R16 not in p:
                fails.append("step4 carries R16 formula")
        elif has:
            fails.append(f"step{i} does NOT carry PM fixes")
    if "PM 對上一輪 QA 退回 3 條的獨立複驗結果" not in wp:
        fails.append("QA prompt carries PM verification summary")
    if "0.45 mW" not in wp:
        fails.append("QA prompt carries correct R16 power")
    return fails


orig_build = qc.build_gate_request

good = orig_build(PROJECT, GATE)
good_fails = evaluate(good)
print("=== GOOD variant (fix in place)")
print(f"  failures: {good_fails if good_fails else 'none'}")


def bad_build(project, gate):
    """Re-create the 13:52 defect: PM fixes into every step."""
    req = orig_build(project, gate)
    steps = req["stages"][0].get("work_steps") or []
    for sp in steps:
        sp["prompt"] = sp["prompt"] + "\n" + qc.G3_PM_QA_FIXES
    return req


qc.build_gate_request = bad_build
bad = bad_build(PROJECT, GATE)
bad_fails = evaluate(bad)
print("\n=== BAD variant (PM fixes leaked into every step)")
for f in bad_fails:
    print(f"  caught: {f}")

ok = (not good_fails) and bool(bad_fails)
print(f"\nCALIBRATION: {'PASS' if ok else 'FAIL'}"
      f"  (good must pass: {not good_fails}; bad must be caught: {bool(bad_fails)})")
sys.exit(0 if ok else 1)
