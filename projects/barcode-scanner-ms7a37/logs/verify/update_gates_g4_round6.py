"""Repair the G4 row of GATES.md and add the round-6 evidence.

Two things are wrong with the G4 row:

1. it ends with "||" instead of "|  |", so the row has a ninth (empty)
   column and the markdown table does not line up with the header
   (which has 8 columns).  Every other gate row ends with "|  |".
2. the evidence column (field 7) does not mention the round-6
   material: the D-048 instruction file, the PM's independent fact
   checks, and the reopen fix.

This script:
  - splits the row on "|", keeps the first 8 fields,
  - appends the round-6 evidence to field 7,
  - writes the row back with exactly 8 columns and the "|  |" ending,
  - leaves fields 3/4/5 (status, approver, date) and field 8 (open
    items) untouched.

It prints the resulting row's fields so they can be checked by eye.
"""
from pathlib import Path

GATES = Path("/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/GATES.md")

ADD = (
    "；`logs/dispatch/g4_d048_apply_instruction_20251226.md`（第 6 輪補件指示："
    "落實老闆第 6 題裁示 D-048＝掃描鍵孔位置採握持段上緣 Y 85–90.5 區段，"
    "含行號、不可動數值與 7 項驗收條件）；"
    "`logs/verify/verify_g4_request_r6.py`（PM 對第 6 輪 request 之獨立複核，17 項全過："
    "work_prompt 帶 D-048、老闆原話、指向第 6 輪指示檔、review/work timeout 皆 3600、"
    "produces 仍為 ceo 可寫的 04_mechanical/drafts/）；"
    "`logs/verify/verify_reopen_on_pm_verdict.py`（PM 退回可重開之雙向校準："
    "好版 5 項全過、7 個壞版全被擋）；"
    "`logs/verify/verify_g4_rescue_path.py`（PM 對 G4 實體 state 之救援路徑複核，"
    "21 項全過，state 檔已逐位元還原）；"
    "`logs/worklog/g4_round8_d048_dispatch_20251226.md`（第 6 輪派工紀錄）"
)

lines = GATES.read_text(encoding="utf-8").splitlines()
idx = next((i for i, ln in enumerate(lines) if ln.startswith("| G4 ")), None)
if idx is None:
    raise SystemExit("G4 row not found")

raw = lines[idx]
cells = raw.split("|")
# cells[0] is the empty string before the first "|"; cells[-1] is after the last.
fields = cells[1:-1]
if len(fields) < 8:
    raise SystemExit(f"G4 row has only {len(fields)} fields, expected 8")

fields = fields[:8]
fields[6] = fields[6].rstrip() + "；" + ADD

# 8 columns.  gate_approve.parse_rows() does
#   line.strip().strip("|").split("|")
# so the row must be: "|" + " | ".join(8 cells) + "|"
# -> strip the outer pipes -> 8 cells.  If the last cell is empty the row
# must end with "|  |" so the last cell still parses as an empty string.
last = fields[7].strip()
new = "| " + " | ".join(f.strip() for f in fields) + " |"
if not last:
    new = new[:-1].rstrip() + " |  |"
lines[idx] = new
GATES.write_text("\n".join(lines) + "\n", encoding="utf-8")

after = GATES.read_text(encoding="utf-8").splitlines()[idx]
print("pipes:", after.count("|"))
for j, c in enumerate(after.split("|")[1:-1], 1):
    print(" field", j, repr(c[:70]))
print("ends with '|  |':", after.rstrip().endswith("|  |"))
print("field 4 (status):", after.split("|")[4].strip())
print("field 5 (approver):", repr(after.split("|")[5].strip()))
print("field 6 (date):", repr(after.split("|")[6].strip()))
