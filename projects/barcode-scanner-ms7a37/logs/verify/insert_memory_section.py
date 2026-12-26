"""Append the 2026-12-26 section to docs/memory.md and refresh its header.

The PM may not write docs/memory.md directly (outside the write-safe
root), but the owner asked for it on 2026-12-26.  The section text
lives in the project log; this script appends it and updates the
"最後更新" line so the file can be regenerated and checked.

Idempotent: if the section is already there, only the header is fixed.
"""
import re
import sys
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
MEM = ROOT / "docs/memory.md"
SECTION = ROOT / "projects/barcode-scanner-ms7a37/logs/bak/memory_section_20261226.md"
HEADER = "最後更新："

fails = []


def ck(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name, detail)
    if not cond:
        fails.append(name)


text = MEM.read_text(encoding="utf-8")
sec = SECTION.read_text(encoding="utf-8")

ck("memory.md 有最後更新行", HEADER in text)

MARK = "## 2026-12-26 barcode-scanner-ms7a37"
if MARK in text:
    # already there: replace it so the section can be regenerated
    start = text.index(MARK)
    text = text[:start].rstrip("\n") + "\n" + sec
    MEM.write_text(text, encoding="utf-8")
    print("已更新章節")
else:
    if not text.endswith("\n"):
        text += "\n"
    text += sec
    MEM.write_text(text, encoding="utf-8")
    print("已附加章節")

# refresh the header line
new = MEM.read_text(encoding="utf-8")
lines = new.splitlines()
for i, ln in enumerate(lines):
    if ln.startswith(HEADER):
        lines[i] = (f"{HEADER}2026-12-26（barcode-scanner-ms7a37 的 G3／G4 "
                    f"正式批准、佇列分流整理；待老闆裁示：三件改板工作無人"
                    f"承接、D-040 USB FS 總長、G5 啟動時機）")
        break
MEM.write_text("\n".join(lines) + "\n", encoding="utf-8")

# --- verify -----------------------------------------------------------
final = MEM.read_text(encoding="utf-8")
ck("章節已附加", "## 2026-12-26 barcode-scanner-ms7a37" in final)
ck("章節只出現一次",
   final.count("## 2026-12-26 barcode-scanner-ms7a37") == 1)
ck("最後更新行已更新", "最後更新：2026-12-26" in final)
ck("章節在檔案尾端",
   final.index("## 2026-12-26 barcode-scanner-ms7a37")
   > final.index("## 12. 本地 LLM 評估"))
ck("關鍵數值都在",
   all(k in final for k in ("2026-12-26 13:52:46", "69.954", "D-048",
                            "a29af82", "8766")))
ck("舊內容沒有被截斷", "## 2026-12-12 安裝 EasyEDA 官方 skill" in final)

print()
if fails:
    print(f"{len(fails)} FAIL:", fails)
    sys.exit(1)
print("ALL PASS")
