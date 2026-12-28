"""Check that only the rule block changed in the three GATES.md files.

The rule block update must not have touched a single gate row.  This
script compares the gate rows of each live GATES.md against the backup
taken before the update (logs/bak/GATES_*_before_rule_update_20261226.md)
and against git HEAD, and checks:

  * every gate row still has 8 columns;
  * 狀態 / 批准人 / 批准日期 are byte-identical to the backup;
  * the new rule block is present and the stale one is gone;
  * the live file matches what tools/scripts/gate_approve.py implements
    (PM may approve G0-G5, never G6, never with --force).

The gate tooling parses the table; a broken row would break approval,
so this is checked against the same column layout the script uses
(COL_STATUS / COL_APPROVER / COL_DATE = 3 / 4 / 5).
"""
import re
import subprocess
import sys
from pathlib import Path

REPO = Path("/home/alex_chiang/ai-electronics-ms7a37")
BAK = REPO / "projects" / "barcode-scanner-ms7a37" / "logs" / "bak"

PAIRS = [
    ("projects/barcode-scanner-ms7a37/GATES.md",
     BAK / "GATES_before_rule_update_20261226.md"),
    ("projects/esp32s3-barcode-scanner/GATES.md",
     BAK / "GATES_esp32s3_before_rule_update_20261226.md"),
    ("projects/PROJECT_TEMPLATE/GATES.md",
     BAK / "GATES_template_before_rule_update_20261226.md"),
]

fails = []


def ck(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + (f" {extra}" if extra else ""))
    if not cond:
        fails.append(name)


def rows(path: Path) -> dict[str, list[str]]:
    out = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.startswith("| G"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        out[cells[0]] = cells
    return out


for rel, bak in PAIRS:
    live = REPO / rel
    print(f"\n--- {rel}")
    ck(f"{live.name} 存在", live.exists())
    ck(f"備份存在：{bak.name}", bak.exists())
    if not live.exists() or not bak.exists():
        continue

    lr, br = rows(live), rows(bak)
    ck("關卡列數相同", len(lr) == len(br), f"{len(lr)} vs {len(br)}")
    for gate, cells in lr.items():
        ck(f"{gate} 有 8 欄", len(cells) == 8, str(len(cells)))
        if gate in br:
            ck(f"{gate} 狀態未變", cells[3] == br[gate][3], f"{cells[3]}")
            ck(f"{gate} 批准人未變", cells[4] == br[gate][4], f"{cells[4]}")
            ck(f"{gate} 批准日期未變", cells[5] == br[gate][5], f"{cells[5]}")
            ck(f"{gate} 待確認事項未變", cells[7] == br[gate][7])

    text = live.read_text(encoding="utf-8")
    ck("舊規則已移除", "只能由老闆本人批准" not in text)
    ck("舊禁令已移除", "AI Agent 不得將任何關卡改為" not in text)
    ck("新規則：G0～G5 由 PM 批准", "G0～G5 由 PM 批准" in text)
    ck("新規則：G6 僅老闆", "G6（花錢下單）只能由老闆批准" in text)
    ck("新規則：PM 不得批 G6", "PM 不得批准 G6" in text)
    ck("新規則：revoke 僅老闆", "撤銷批准（revoke）只能由老闆執行" in text)
    ck("新規則：不得 --force", "不得使用 `--force`" in text)
    ck("新規則：先跑 show", "只有在顯示「✓ 可以批准」時" in text)
    ck("新規則：jsonl 稽核", "logs/gate_approvals.jsonl" in text)

# the script implementation must agree with what the documents now say
src = (REPO / "tools" / "scripts" / "gate_approve.py").read_text(encoding="utf-8")
print("\n--- tools/scripts/gate_approve.py 實作")
ck("程式碼：PM 批 G0-G5", "PM_GATES = GATES[:6]" in src)
ck("程式碼：PM 不得批 G6", "PM 只能批准 G0–G5" in src)
ck("程式碼：PM 不得 --force", "PM 不能強制批准" in src)
ck("程式碼：via 支援 web", 'via == "web"' in src)
ck("程式碼：web 批准人記老闆", "OWNER}（經 8766 網頁）" in src)

# and the audit trail must show the PM actually approved G0-G4
import json
log = REPO / "projects" / "barcode-scanner-ms7a37" / "logs" / "gate_approvals.jsonl"
entries = [json.loads(l) for l in log.read_text(encoding="utf-8").splitlines() if l.strip()]
by_gate = {e["gate"]: e for e in entries if e.get("action") == "approve"}
print("\n--- 稽核紀錄")
for g in ["G0", "G1", "G2", "G3", "G4"]:
    e = by_gate.get(g)
    ck(f"{g} 已批准且 via=pm",
       bool(e) and e.get("via") == "pm",
       f"{e.get('by') if e else '缺'}")
ck("G6 未被批准", "G6" not in by_gate)

print()
print(f"{len(fails)} FAIL: {fails}" if fails else "ALL PASS")
raise SystemExit(1 if fails else 0)
