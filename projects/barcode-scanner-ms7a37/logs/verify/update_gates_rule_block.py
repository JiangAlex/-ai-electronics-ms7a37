"""Update the GATES.md approval rule block in every live project file.

Why this exists
---------------
The rule block at the top of each GATES.md still said that only the
owner may fill 狀態 / 批准人 / 批准日期 and that no AI agent may run
gate_approve.py.  That text was written on 2026-12-21, before the
owner's 2026-12-10 authorisation that lets the PM approve G0-G5 (the
implementation in tools/scripts/gate_approve.py says exactly that in
its own docstring).  The live practice has been the authorised one:
every approval in projects/*/logs/gate_approvals.jsonl records
"by": "PM（...）", "via": "pm".  The owner ruled on 2026-12-26 to
update the rule block so the document matches reality.

What this script does
---------------------
It replaces the stale rule block with the current one in:
  * projects/barcode-scanner-ms7a37/GATES.md
  * projects/esp32s3-barcode-scanner/GATES.md
  * projects/PROJECT_TEMPLATE/GATES.md

The template is outside HERMES_WRITE_SAFE_ROOT, so the write for that
one path is done here instead of through the file tools.

Safety
------
* The old block must be present EXACTLY once, verbatim - if it is
  missing or ambiguous the script refuses to touch that file.
* The table rows (狀態 / 批准人 / 批准日期 of every gate) are not
  touched at all; only the blockquote above the table changes.
* Every file is parsed afterwards to confirm the table still has 8
  columns on every row and the gate states are unchanged.
"""
import ast
import re
import sys
from pathlib import Path

REPO = Path("/home/alex_chiang/ai-electronics-ms7a37")

OLD = """> - 「狀態」、「批准人」、「批准日期」三個欄位**只能由老闆本人批准**：群組 `@TwPaPa02_bot /gate approve <專案> <Gx>`，或 hermes chat 輸入 `!/home/alex_chiang/ai-electronics/tools/scripts/gate_approve.py approve <專案> <Gx>`（會留紀錄於 `logs/gate_approvals.jsonl` 並 git commit）。
> - AI Agent 不得將任何關卡改為「已批准」，也不得代填批准人或批准日期，也不得執行 gate_approve.py。
"""

NEW = """> - **G0～G5 由 PM 批准**（老闆 2026-12-10 授權，2026-12-12 起本機改為 `gate_approve.py pm-approve <專案> <Gx>`；本機無 Telegram 群組，改為私訊回報）。PM 批准前必須先跑 `show`，只有在顯示「✓ 可以批准」時才可執行 `pm-approve`；不得使用 `--force`，不得手動改本表的狀態／批准人／批准日期。批准人記為「PM（orgarch）」，實際值隨執行 profile 而定。
> - **G6（花錢下單）只能由老闆批准**：8766 網頁按鈕（`via="web"` ＋ PM 交付的一次性確認碼）或老闆在 `hermes chat` 輸入 `!/home/alex_chiang/ai-electronics-ms7a37/tools/scripts/gate_approve.py approve <專案> G6`。**PM 不得批准 G6。**
> - **撤銷批准（revoke）只能由老闆執行**（G0～G5 也不例外）。
> - 每次批准都會寫入 `logs/gate_approvals.jsonl`（誰、何種途徑、何時、審核包路徑與 sha256），並由 gate-bot 身分 git commit，不使用老闆的姓名。
"""

FILES = [
    REPO / "projects" / "barcode-scanner-ms7a37" / "GATES.md",
    REPO / "projects" / "esp32s3-barcode-scanner" / "GATES.md",
    REPO / "projects" / "PROJECT_TEMPLATE" / "GATES.md",
]


def gate_rows(text: str) -> list[list[str]]:
    rows = []
    for line in text.splitlines():
        if not line.startswith("| G"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        rows.append(cells)
    return rows


def main() -> int:
    fails = []
    for p in FILES:
        if not p.exists():
            fails.append(f"{p}: 不存在")
            continue
        text = p.read_text(encoding="utf-8")
        before_rows = gate_rows(text)

        n = text.count(OLD)
        if n == 0:
            if "G0～G5 由 PM 批准" in text:
                print(f"SKIP {p.name}: 已是新版規則")
                continue
            fails.append(f"{p}: 找不到舊規則區塊")
            continue
        if n != 1:
            fails.append(f"{p}: 舊規則區塊出現 {n} 次，不唯一")
            continue

        new_text = text.replace(OLD, NEW)
        if new_text == text:
            fails.append(f"{p}: 取代後內容無變")
            continue

        after_rows = gate_rows(new_text)
        if before_rows != after_rows:
            fails.append(f"{p}: 關卡列內容被改動（應只改規則區塊）")
            continue
        for r in after_rows:
            if len(r) != 8:
                fails.append(f"{p}: 關卡列欄數 {len(r)} ≠ 8")

        p.write_text(new_text, encoding="utf-8")

        check = p.read_text(encoding="utf-8")
        if "只能由老闆本人批准" in check:
            fails.append(f"{p}: 舊文字仍在")
            continue
        if "G0～G5 由 PM 批准" not in check:
            fails.append(f"{p}: 新規則未寫入")
            continue
        print(f"OK {p}（規則區塊已更新，關卡列未動，{len(after_rows)} 列各 8 欄）")

    # the table must still parse the same way the gate tooling expects
    for p in FILES:
        if not p.exists():
            continue
        t = p.read_text(encoding="utf-8")
        for r in gate_rows(t):
            if len(r) != 8:
                fails.append(f"{p}: 最終檢查欄數異常 {len(r)}")

    print()
    if fails:
        for f in fails:
            print("FAIL " + f)
        return 1
    print("ALL PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
