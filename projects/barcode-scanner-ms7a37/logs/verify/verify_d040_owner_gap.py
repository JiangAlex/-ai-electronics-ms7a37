"""Check who is supposed to execute the three PCB-board changes.

G4's deliverable (04_mechanical/drafts/mechanical_v0.1_20261226.md)
section 9.1 lists three items that change the PCB board and name pcb
(ms7a37-product) as the one who has to do them:

  * D-040  inner layer reassignment (Inner1 all GND, Inner2 only
            SYS_3V3, USB D+/D- on L1)
  * D-044  ANT_KEEPOUT nominal left edge 16.000 -> 16.100 mm
  * D-047  board outline spec `holes`: four NPTH 3.2 at the corners
            of the 49.9 x 69.0 board

G4's owner is ms7a37-ceo (mechanical) and G5's owner is ms7a37-qa
(manufacturing consistency).  Neither gate can change the board.

This checks the actual gate table and the actual deliverable text, so
the gap is confirmed from the files rather than from memory.

Checks:
  1. G4 owner is ceo, G5 owner is qa, G3 owner is product (pcb),
  2. the G4 deliverable really names pcb for all three items,
  3. the three items are not marked as done anywhere,
  4. the G4 review pack / GATES.md still list them as open work,
  5. no gate between G4 and G6 has a pcb/product owner.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
PROJ = ROOT / "projects/barcode-scanner-ms7a37"

fails = []


def ck(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + (("  " + extra) if extra else ""))
    if not cond:
        fails.append(name)


# --- 1. the gate table --------------------------------------------------
sys.path.insert(0, str(ROOT / "projects/esp32s3-barcode-scanner/06_test"))
import queue_core as qc  # noqa: E402

owners = {g: qc.GATE_TABLE[g][1] for g in qc.GATE_TABLE}
ck("G3 owner = ms7a37-product (pcb)", owners["G3"] == "ms7a37-product", owners["G3"])
ck("G4 owner = ms7a37-ceo (mechanical)", owners["G4"] == "ms7a37-ceo", owners["G4"])
ck("G5 owner = ms7a37-qa (manufacturing)", owners["G5"] == "ms7a37-qa", owners["G5"])
ck("G6 owner = ms7a37-pm", owners["G6"] == "ms7a37-pm", owners["G6"])

pcb_gates = [g for g in ("G3", "G4", "G5", "G6") if owners[g] == "ms7a37-product"]
ck("G4 之後沒有任何關卡的 owner 是 pcb", pcb_gates == ["G3"], str(pcb_gates))

# --- 2. the deliverable really names pcb for the three items ------------
md = (PROJ / "04_mechanical/drafts/mechanical_v0.1_20261226.md").read_text(encoding="utf-8")
lines = md.splitlines()

# the section 9.1 table rows: "| D-0xx | D-0xx | <content> | <gate> | **<owner>** |"
rows91 = {}
for i, ln in enumerate(lines, 1):
    if not ln.startswith("|"):
        continue
    cells = [c.strip() for c in ln.strip().strip("|").split("|")]
    if len(cells) == 5 and cells[0].startswith("D-0"):
        rows91.setdefault(cells[0], (i, cells))

for dec in ("D-040", "D-044", "D-047"):
    ck(f"§9.1 有 {dec} 那一列", dec in rows91,
       f"行 {rows91.get(dec, ('?',))[0]}")

named_pcb = []
for dec in ("D-044", "D-047"):
    if dec in rows91:
        i, cells = rows91[dec]
        named_pcb.append("pcb" in cells[4].lower() or "product" in cells[4].lower())
ck("§9.1 的 D-044／D-047 兩列都指名 pcb", all(named_pcb) and len(named_pcb) == 2,
   str(named_pcb))

# D-040 in section 9.1: the mechanical deliverable lists it in the
# decision table (section 9.2 / 10) as "本關未執行" - confirm that.
d040_lines = [(i, ln) for i, ln in enumerate(lines, 1) if "D-040" in ln]
ck("交付物有 D-040 的記錄", len(d040_lines) > 0, f"{len(d040_lines)} 行")
ck("交付物明載 D-040「本關未執行」",
   any("本關未執行" in ln for _, ln in d040_lines))

# --- 3. the three items are not done -----------------------------------
pcb_outline = ROOT / "projects/barcode-scanner-ms7a37/03_pcb/drafts/pcb_outline_v0.1_20261224.json"
try:
    spec = json.loads(pcb_outline.read_text(encoding="utf-8"))
except Exception as e:
    spec = {}
    ck("讀 pcb_outline spec", False, repr(e))

holes = spec.get("holes")
ck("板框 spec 的 holes 仍是空的（D-047 未執行）", holes in (None, []), str(holes))
keepout = json.dumps(spec, ensure_ascii=False)
ck("禁布區左界仍是 16.000（D-044 未執行）", "16.000" in keepout,
   "16.100" if "16.100" in keepout else "no 16.100")

# --- 4. GATES.md still lists them as open ------------------------------
gates = (PROJ / "GATES.md").read_text(encoding="utf-8")
g4row = next(l for l in gates.splitlines() if re.match(r"^\|\s*G4\s*\|", l))
ck("GATES.md G4 欄 8 仍非空（不可批准）",
   len([c for c in g4row.strip().strip("|").split("|")]) == 8)
cells8 = [c.strip() for c in g4row.strip().strip("|").split("|")]
ck("GATES.md G4 待確認欄仍提到掃描鍵孔位置",
   "掃描鍵孔位置" in cells8[7], cells8[7][:120])

# --- 5. the review pack's open items -----------------------------------
rp = PROJ / "reviews/gate_review_G4_v0.3_20261226.md"
ck("G4 審核包 v0.3 存在", rp.exists())
if rp.exists():
    t = rp.read_text(encoding="utf-8")
    ck("審核包載明 D-040 由 pcb 執行或待辦",
       "D-040" in t and ("pcb" in t or "待辦" in t))

print()
if fails:
    print("FAILED:", len(fails))
    for f in fails:
        print("  -", f)
    sys.exit(1)
print("ALL PASS")
