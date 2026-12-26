"""Insert the queue section into README.md.

The PM may not write README.md directly (it is outside the write-safe
root), but the owner asked for it on 2026-12-26.  The section text
lives in the project log and is inserted here, before "## 服務管理",
so it can be regenerated and checked.

Idempotent: if the section is already there, nothing changes.
"""
import sys
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
README = ROOT / "README.md"
SECTION = ROOT / "projects/barcode-scanner-ms7a37/logs/bak/readme_section_queue.md"
ANCHOR = "## 服務管理"

fails = []


def ck(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name, detail)
    if not cond:
        fails.append(name)


text = README.read_text(encoding="utf-8")
sec = SECTION.read_text(encoding="utf-8")

ck("README 有服務管理章節", ANCHOR in text)

if "## 佇列與 8766 網頁主控台" in text:
    # already there: replace it with the current text so the section can
    # be regenerated
    start = text.index("## 佇列與 8766 網頁主控台")
    end = text.index(ANCHOR, start)
    text = text[:start] + sec + text[end:]
    README.write_text(text, encoding="utf-8")
    print("已更新章節")
else:
    i = text.index(ANCHOR)
    text = text[:i] + sec + text[i:]
    README.write_text(text, encoding="utf-8")
    print("已插入")

# --- verify -----------------------------------------------------------
new = README.read_text(encoding="utf-8")
ck("章節已存在", "## 佇列與 8766 網頁主控台" in new)
ck("服務管理章節還在", ANCHOR in new)
ck("章節在服務管理之前",
   new.index("## 佇列與 8766 網頁主控台") < new.index(ANCHOR))
ck("章節內容完整（關鍵字都在）",
   all(k in new for k in ("8766", "webgui8766_watchdog.sh", "archive_queue()",
                          "MANIFEST.json", "D-040", "69.954")))
ck("沒有重複插入",
   new.count("## 佇列與 8766 網頁主控台") == 1)

print()
if fails:
    print(f"{len(fails)} FAIL:", fails)
    sys.exit(1)
print("ALL PASS")
