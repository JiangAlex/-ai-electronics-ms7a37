"""Two-way calibration of the owner's redo instruction reaching step 4 (2026-12-25).

The owner wrote a detailed correction instruction
(logs/dispatch/redo_g3_step4_keepout_pour_20261225.md) with 8 places to
fix, two new §7 rows (U-21/U-22), what NOT to do, the G4 todo and the
acceptance criteria. It must reach:
  * step 4's prompt, as a PATH the agent has to read (not a paraphrase)
  * the QA baton, so QA can check the 8 places
and it must NOT reach steps 1-3.

Calibration: good version PASS, bad version (the redo_instruction field
removed from GATE_WORK_STEPS) must be CAUGHT.
"""
import importlib.util
import sys
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
MOD = ROOT / "projects" / "esp32s3-barcode-scanner" / "06_test" / "queue_core.py"
INSTR = "projects/barcode-scanner-ms7a37/logs/dispatch/redo_g3_step4_keepout_pour_20261225.md"

fails = []


def ck(name, cond, detail=""):
    print(f"  [{'OK ' if cond else 'FAIL'}] {name}" + (f"  -- {detail}" if detail else ""))
    if not cond:
        fails.append(name)


spec = importlib.util.spec_from_file_location("qc", MOD)
qc = importlib.util.module_from_spec(spec)
sys.modules["qc"] = qc
spec.loader.exec_module(qc)

req = qc.build_gate_request("barcode-scanner-ms7a37", "G3")
stage = req["stages"][0]
steps = stage["work_steps"]
print(f"=== {len(steps)} steps")

print("\n=== step 4 carries the instruction file as a path to read")
p4 = steps[3]["prompt"]
qa = stage.get("work_prompt", "")
ck("step4 prompt names the instruction file", INSTR in p4)
ck("step4 prompt gives the absolute path",
   str(ROOT / INSTR) in p4, str(ROOT / INSTR))
ck("step4 prompt tells the agent to READ it", "read_file" in p4)
ck("step4 prompt says the file wins on conflict", "以指示為準" in p4)

print("\n=== the owner's acceptance criteria are in step 4")
for frag in ("16.06", "U-21", "U-22", "0／339", "0 頂點", "無覆銅",
             "§4.4", "§5.2", "§8 D-018"):
    ck(f"step4 prompt mentions {frag}", frag in p4)

print("\n=== the owner's 16:3x supplement (reason A) reaches step 4")
for frag in ("§3.1 第 114 行", "§8 D-007 第 353 行", "0.17 mm",
             "x=8.15", "15.88", '"result": "ok"'):
    ck(f"step4 prompt mentions {frag}", frag in p4)
ck("step4 prompt states the nominal 0.002 mm over",
   "0.002" in p4)
ck("step4 prompt states the ~3 um real clearance", "3 µm" in p4)
ck("step4 prompt states the --exempt scope (edge only)",
   "只豁免 edge" in p4)

print("\n=== the QA baton checks reason A too")
for frag in ("0.17 mm", "x=8.15", "D-007", "U-21", "U-22",
             "不得被移動", "不得被重跑"):
    ck(f"QA baton mentions {frag}", frag in qa)

print("\n=== steps 1-3 do NOT carry it")
for i, sp in enumerate(steps[:3], 1):
    ck(f"step{i} does not name the instruction file", INSTR not in sp["prompt"])

print("\n=== the QA baton sees it too")
ck("QA baton names the instruction file", INSTR in qa)

print("\n=== the G4 todo carries the U-22 convergence")
todo = (ROOT / "projects" / "barcode-scanner-ms7a37" / "logs" / "dispatch"
        / "todo_d040_layer_reassign_20251225.md").read_text(encoding="utf-8")
ck("G4 todo has a keep-out pour section", "禁布區覆銅侵入" in todo)
ck("G4 todo states the 16.06 baseline", "16.06" in todo)
ck("G4 todo says to rebuild Inner2's pour first", "重鋪覆銅" in todo)
ck("G4 todo has the '>0 means NO_POURS did not work' branch",
   "NO_POURS" in todo)
ck("G4 todo forbids the vertex-count argument",
   "不得只寫「0 頂點」" in todo)

print("\n=== BAD variant: redo_instruction field removed (must be caught)")
# NOTE: the PM fixes block (point 8) also names the instruction file on
# purpose - it tells the step that the file wins over the PM paragraph.
# So removing the field alone does NOT make the file unreachable; what
# must be caught is the loss of the MECHANISM that makes the step read
# the whole file (the path + the "read it" instruction + the acceptance
# criteria). So the bad variant is checked on that mechanism.
src = MOD.read_text()
lines = src.splitlines(keepends=True)
i_field = next((i for i, l in enumerate(lines)
                 if '"redo_instruction":' in l), -1)
i_comment = next((i for i, l in enumerate(lines)
                   if "# 2026-12-25 16:0x (PM): the owner wrote" in l), -1)
ck("the redo_instruction field is in the source", i_field > 0)
if i_field > 0:
    i_end = i_field
    while i_end < len(lines) and '"),' not in lines[i_end]:
        i_end += 1
    i_cut_from = i_comment if i_comment >= 0 else i_field
    kept = lines[:i_cut_from] + lines[i_end + 1:]
    broken = "".join(kept)
    tmp = Path("/tmp/qc_broken_redo.py")
    tmp.write_text(broken)
    spec2 = importlib.util.spec_from_file_location("qc_broken", tmp)
    qc2 = importlib.util.module_from_spec(spec2)
    sys.modules["qc_broken"] = qc2
    try:
        spec2.loader.exec_module(qc2)
        r2 = qc2.build_gate_request("barcode-scanner-ms7a37", "G3")
        s2 = r2["stages"][0]["work_steps"]
        p4b = s2[3]["prompt"]
        still = ("老闆的退回修改指示檔" in p4b
                 and str(ROOT / INSTR) in p4b
                 and "read_file" in p4b)
        ck("BAD version is caught (the read-the-file mechanism is gone)",
           not still)
    except Exception as e:
        ck("BAD version is caught (module still imports)", False, str(e)[:140])
    finally:
        tmp.unlink(missing_ok=True)

print(f"\nRESULT: {'PASS' if not fails else 'FAIL -> ' + ', '.join(fails)}")
raise SystemExit(1 if fails else 0)
