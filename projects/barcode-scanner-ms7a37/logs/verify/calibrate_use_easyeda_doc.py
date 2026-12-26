"""Calibration for verify_use_easyeda_doc.py.

A verifier that only ever passes is worthless.  This copies the real
doc, breaks it in several different ways, and checks that the
verifier's rules actually reject each broken version.

Run:  python3 <this file>
"""
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
DOC = ROOT / "docs/Use-EasyEDA.md"
SRC = ROOT / "projects/barcode-scanner-ms7a37/logs/bak/use_easyeda_doc.md"
VER = ROOT / "projects/barcode-scanner-ms7a37/logs/verify/verify_use_easyeda_doc.py"

fails = []


def ck(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name, detail)
    if not cond:
        fails.append(name)


def run_verifier():
    r = subprocess.run(
        ["python3", str(VER)], capture_output=True, text=True, timeout=240)
    return r.returncode, r.stdout


# --- 0. the good version must pass --------------------------------------
good = SRC.read_text(encoding="utf-8")
DOC.write_text(good, encoding="utf-8")
rc, out = run_verifier()
ck("好版通過", rc == 0, f"rc={rc}")
ck("好版有 120 項以上 PASS", out.count("PASS ") >= 120,
   str(out.count("PASS ")))

# --- the broken versions -----------------------------------------------
# each entry: (name, old, new)  -> the verifier must FAIL
BREAKS = [
    ("拿掉 DISPLAY 實測值",
     "export DISPLAY=:0.0", "export DISPLAY=:0"),
    ("拿掉 unhandledRejection 雜訊說明",
     "**`unhandledRejection {}` 是雜訊，不是原因。**",
     "**`unhandledRejection {}` 是故障指紋。**"),
    ("刪掉 OFFLINE 規則",
     "### 1.1.1 OFFLINE 模式：料號查不到時不要自行切換",
     "### 1.1.1 雜項"),
    ("把 path 欄位寫成選填",
     "**漏了 `path` 工具完全不會被執行**",
     "**漏了 `path` 也沒關係**"),
    ("拿掉先查飛線規則",
     "**正確順序是「先查飛線，再決定要不要重跑」**",
     "**每次都重跑自動佈線**"),
    ("拿掉 session.abort 禁止",
     "| `session.abort` | ❌ **絕對不行**",
     "| `session.abort` | ✅ 可以用"),
    ("允許另開 session 畫圖",
     "**畫圖／佈線不可**", "**畫圖佈線都可以**"),
    ("把 --pins 上限改錯",
     "一次最多 8 個 C 編號", "一次最多 80 個 C 編號"),
    ("把 parts 上限改錯",
     "| `parts` | 1–60 個（大區塊要拆頁） |",
     "| `parts` | 1–600 個（大區塊要拆頁） |"),
    ("把 5 的倍數規則拿掉",
     "`parts[].x` / `.y` | 數字且**是 5 的倍數**",
     "`parts[].x` / `.y` | 數字"),
    ("把 16.06 覆銅值寫成現況（已推翻）",
     "**16.06 mm² 是尺度混用造成的量測假象**", "**16.06 mm²**"),
    ("把補測值 0.00 拿掉",
     "補測（0.25 mm 網格 6048 點 ＋ 0.1 mm 細網格 37980 點）實測交集為 **0.00 mm²**",
     "補測（0.25 mm 網格 6048 點 ＋ 0.1 mm 細網格 37980 點）實測交集為 **16.06 mm²**"),
    ("把 10 mil / 1 mil 尺度差拿掉",
     "**10 mil**", "**10 mm**"),
    ("把板框讀回值改錯",
     "X −0.127–50.027／Y −0.127–69.127 mm",
     "X 0–50.027／Y 0–69.127 mm"),
    ("把 OpenSCAD 路徑改錯",
     "`/usr/bin/openscad`", "`/opt/openscad`"),
    ("把 FreeCAD 路徑改錯",
     "`/snap/bin/freecad`", "`/usr/bin/freecad`"),
    ("把 DISPLAY 取得方式寫成猜的",
     "for p in $(pgrep -f owner | head -3); do",
     "for p in $(ps aux | grep easyeda); do"),
    ("把 CLI drc 改回會失敗（已過時）",
     "**CLI 的 `drc` 現在可用**", "**CLI 的 `drc` 會失敗**"),
    ("把 DISPLAY 改回兩種寫法不通用（已過時）",
     "兩種寫法都可用", "兩種寫法不通用"),
    ("把 MCP 一段一段畫改回允許",
     "**畫原理圖不要用 MCP 一段一段畫**",
     "**畫原理圖可以用 MCP 一段一段畫**"),
    ("拿掉 evidence 章節",
     "## 5. 證據紀律", "## 5. 雜記"),
    ("把料號上限改錯",
     "一次最多 **20 個** C 編號", "一次最多 **200 個** C 編號"),
    ("把 part_lookup 段的 DISPLAY 改回 :0",
     "export DISPLAY=:0.0", "export DISPLAY=:0"),
    ("加一個憑證進文件",
     "## 0. 三個角色、一條主線",
     "## 0. 三個角色、一條主線\n\napi_key = sk-abcdef1234567890"),
]

for name, old, new in BREAKS:
    if old not in good:
        ck(f"壞版來源存在：{name}", False, f"找不到 {old[:40]!r}")
        continue
    broken = good.replace(old, new, 1)
    if broken == good:
        ck(f"壞版真的改到：{name}", False)
        continue
    DOC.write_text(broken, encoding="utf-8")
    rc, out = run_verifier()
    ok = rc != 0
    detail = ""
    if ok:
        # find which rule caught it
        for line in out.splitlines():
            if line.startswith("FAIL "):
                detail = line[5:].strip()
                break
    else:
        detail = "驗證器居然放行了！"
    ck(f"壞版被擋：{name}", ok, detail)

# --- restore ------------------------------------------------------------
DOC.write_text(good, encoding="utf-8")
rc, out = run_verifier()
ck("還原後仍然通過", rc == 0, f"rc={rc}")

print()
if fails:
    print(f"{len(fails)} FAIL:", fails)
    sys.exit(1)
print("ALL PASS")
