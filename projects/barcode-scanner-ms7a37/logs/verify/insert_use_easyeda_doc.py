"""Write docs/Use-EasyEDA.md from the project log copy.

The PM may not write docs/ directly (it is outside the write-safe
root), but the owner asked for this file on 2026-12-26.  The text
lives in the project log; this script writes it to docs/ so it can
be regenerated and checked.

Idempotent: rewriting the same content is a no-op in effect.
"""
import sys
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
SRC = ROOT / "projects/barcode-scanner-ms7a37/logs/bak/use_easyeda_doc.md"
DST = ROOT / "docs/Use-EasyEDA.md"

fails = []


def ck(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name, detail)
    if not cond:
        fails.append(name)


ck("來源檔存在", SRC.is_file(), str(SRC))
ck("docs/ 目錄存在", (ROOT / "docs").is_dir())

text = SRC.read_text(encoding="utf-8")

DST.parent.mkdir(parents=True, exist_ok=True)
old = DST.read_text(encoding="utf-8") if DST.exists() else None
DST.write_text(text, encoding="utf-8")
print("已寫入" if old != text else "內容相同（重寫）")

# --- verify -----------------------------------------------------------
new = DST.read_text(encoding="utf-8")
ck("檔案存在且非空", DST.is_file() and len(new) > 10000)
ck("與來源完全相同", new == text)
ck("三個主要章節都在",
   all(s in new for s in ("## 2. 原理圖（Schematic）",
                          "## 3. PCB Layout",
                          "## 4. 機構（Mechanical）")))
ck("開頭有說明為什麼寫這份",
   "本文件寫的是**這個工作站實際在用的做法**" in new)
ck("有寫入日期與版本", "2026-12-26" in new and "4.1.123" in new)
ck("工具鏈每個都列出",
   all(t in new for t in ("sch_draw.py", "sch_check.py", "sch_export_png.py",
                          "pcb_setup.py", "part_lookup.py",
                          "scad_render.py", "freecad_check.py")))
ck("有列常見坑", new.count("常見坑") == 3, str(new.count("常見坑")))
ck("沒有憑證", not any(w in new for w in ("api_key", "API_KEY", "password",
                                          "ghp_", "sk-")))
PLACEHOLDERS = ("（待填）", "（填實中）", "TODO", "（略）")
# the section that explains the rule quotes the words on purpose;
# count only the places that are not that explanation
rules_at = new.find("交付物**必須一次寫成完整內容**")
rules_end = new.find("### 5.4", rules_at)
body = new[:rules_at] + new[rules_end:]
hits = [w for w in PLACEHOLDERS if w in body]
ck("正文沒有空佔位（說明規則那段不算）", not hits, str(hits))

print()
if fails:
    print(f"{len(fails)} FAIL:", fails)
    sys.exit(1)
print("ALL PASS")
