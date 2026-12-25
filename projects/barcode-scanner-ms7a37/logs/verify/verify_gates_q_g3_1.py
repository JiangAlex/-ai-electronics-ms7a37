"""Check the GATES.md table after the Q-G3-1 row (2026-12-25).

The gate table has 8 columns. The row must be parseable by the REAL
parser (tools/scripts/gate_approve.py parse_rows), which strips the
outer pipes and splits on "|": a row whose last cell holds text must end
with a single trailing "|", and a row whose last cell is empty must end
with "|  |". A row that parses to fewer than 8 cells is IGNORED by
gate_approve - so that is the failure mode to check for.
"""
import importlib.util
import sys
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
GA = ROOT / "tools" / "scripts" / "gate_approve.py"
GATES = ROOT / "projects" / "barcode-scanner-ms7a37" / "GATES.md"

fails = []


def ck(name, cond, detail=""):
    print(f"  [{'OK ' if cond else 'FAIL'}] {name}" + (f"  -- {detail}" if detail else ""))
    if not cond:
        fails.append(name)


spec = importlib.util.spec_from_file_location("ga", GA)
ga = importlib.util.module_from_spec(spec)
sys.modules["ga"] = ga
spec.loader.exec_module(ga)

text = GATES.read_text(encoding="utf-8")
rows = ga.parse_rows(text)
ck("the real parser finds all 7 gates", set(rows) == {f"G{i}" for i in range(7)},
   str(sorted(rows)))

for g in ("G0", "G1", "G2", "G3", "G4", "G5", "G6"):
    if g not in rows:
        ck(f"{g} row is parsed", False)
        continue
    cells = rows[g][1]
    ck(f"{g} row parses to 8 cells", len(cells) == 8, f"{len(cells)} cells")
    if len(cells) >= 8:
        ck(f"{g} 待確認事項 is the last cell", cells[7] == cells[7].strip(),
           repr(cells[7][:40]))
        ck(f"{g} has no 9th stray cell", len(cells) == 8, f"{len(cells)}")

print("\n=== the G3 row")
cells = rows["G3"][1]
for i, c in enumerate(cells, 1):
    print(f"  col{i}: {c[:100]}")
ck("G3 status is still 待批准", cells[3] == "待批准", cells[3])
ck("G3 approver is empty", cells[4] == "", repr(cells[4]))
ck("G3 approval date is empty", cells[5] == "", repr(cells[5]))
ck("G3 待確認事項 carries Q-G3-1", "Q-G3-1" in cells[7])
ck("Q-G3-1 states the 16.06 mm2 figure", "16.06" in cells[7])
ck("Q-G3-1 names the convergence gate G4", "G4" in cells[7])
ck("Q-G3-1 carries the owner's question",
   "G3 能否帶著" in cells[7])
ck("Q-G3-1 has the PM recommendation marked", "PM 建議" in cells[7])
ck("Q-G3-1 evidence points at the instruction file",
   "redo_g3_step4_keepout_pour_20261225.md" in cells[6],
   f"cells[6]={cells[6][:160]!r}")
ck("Q-G3-1 evidence points at the G4 todo", "todo_d040_layer_reassign" in cells[6])

print("\n=== the other gates' open items are unchanged (empty)")
for g in ("G0", "G1", "G2", "G4", "G5", "G6"):
    if g in rows:
        ck(f"{g} has no open items", rows[g][1][7] == "", repr(rows[g][1][7][:40]))

print(f"\nRESULT: {'PASS' if not fails else 'FAIL -> ' + ', '.join(fails)}")
raise SystemExit(1 if fails else 0)
