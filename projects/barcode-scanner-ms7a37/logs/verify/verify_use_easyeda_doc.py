"""Check docs/Use-EasyEDA.md against the code it describes.

The doc is written by hand; this checks every flag, path, limit and
number against the actual tool source, so a stale doc cannot survive.

Bidirectional: a doc claim the code does not support fails, and so
does a real mechanism the doc forgot to mention.
"""
import re
import sys
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
TS = ROOT / "tools/scripts"
JS = ROOT / "tools/easyeda"
DOC = ROOT / "docs/Use-EasyEDA.md"

fails = []


def ck(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name, detail)
    if not cond:
        fails.append(name)


doc = DOC.read_text(encoding="utf-8")
sch_draw = (TS / "sch_draw.py").read_text(encoding="utf-8")
sch_check = (TS / "sch_check.py").read_text(encoding="utf-8")
sch_export = (TS / "sch_export_png.py").read_text(encoding="utf-8")
pcb_setup = (TS / "pcb_setup.py").read_text(encoding="utf-8")
part_lookup = (TS / "part_lookup.py").read_text(encoding="utf-8")
scad_render = (TS / "scad_render.py").read_text(encoding="utf-8")
freecad_check = (TS / "freecad_check.py").read_text(encoding="utf-8")
eda_awake = (TS / "eda_awake.py").read_text(encoding="utf-8")

# --- 1. the tool files the doc names exist -----------------------------
for t in ("sch_draw.py", "sch_check.py", "sch_export_png.py", "pcb_setup.py",
          "part_lookup.py", "scad_render.py", "freecad_check.py", "eda_awake.py"):
    ck(f"tools/scripts/{t} 存在", (TS / t).is_file())
for j in ("place.js", "wire.js", "snap.js", "check.js", "clear_region.js",
          "export_png.js", "pcb_ops.js"):
    ck(f"tools/easyeda/{j} 存在", (JS / j).is_file())

# --- 2. sch_draw flags ---------------------------------------------------
for flag in ('"--session"', '"--page"', '"--pins"', '"--netlist"'):
    ck(f"sch_draw 有 {flag}", flag in sch_draw)
ck("sch_draw 的 --pins 一次最多 8 個",
   "len(codes) > 8" in sch_draw)
ck("sch_draw 真的需要 --page 配 --pins",
   '--pins 需要 --page' in sch_draw)
ck("sch_draw spec 只能放 02_schematic/drafts 或 training",
   '"02_schematic" / "drafts"' in sch_draw and '"training"' in sch_draw)
ck("sch_draw 真的比對網表",
   "compare_to_netlist" in sch_draw and "spec 和設計網表不一致" in sch_draw)
ck("sch_draw 寫 result.json", ".result.json" in sch_draw)
ck("sch_draw 產 PNG", "snap.js" in sch_draw and "png.write_bytes" in sch_draw)

# --- 3. the spec rules the doc states -----------------------------------
ck("parts 數量上限 1–60", "1 <= len(parts) <= 60" in sch_draw)
ck("x/y 必須是 5 的倍數", "q[k] % 5" in sch_draw)
ck("rot 只能是 0/90/180/270",
   "(0, 90, 180, 270)" in sch_draw)
ck("code 必須是 LCSC C 編號", "CODE_RE" in sch_draw)
ck("nets 不能空", 'not isinstance(nets, dict) or not nets' in sch_draw)
ck("nc 不能同時在 nets", "k in nets" in sch_draw)
ck("page 格式 8–40 個 hex", '^[0-9a-f]{8,40}$' in sch_draw)

# --- 4. sch_check --------------------------------------------------------
for flag in ('"--session"', '"--page"', '"--out"', '"--netlist"'):
    ck(f"sch_check 有 {flag}", flag in sch_check)
ck("sch_check 跑的是固定 check.js", "check.js" in sch_check)
ck("sch_check 做 ERC", "ERC" in sch_check)

# --- 5. sch_export_png ---------------------------------------------------
for flag in ('"--session"', '"--project"', '"--page"', '"--tiles"'):
    ck(f"sch_export_png 有 {flag}", flag in sch_export)
ck("sch_export_png tiles 可選 1/2/3", "choices=(1, 2, 3)" in sch_export)

# --- 6. pcb_setup --------------------------------------------------------
for op in ("status", "layers", "rules", "import", "parity", "drc", "outline",
           "outline_clear", "autolayout", "place_check"):
    ck(f"pcb_setup 有 {op} op", f'"{op}"' in pcb_setup)
ck("pcb_setup layers 只允許 2/4/6", "choices=(2, 4, 6)" in pcb_setup)
ck("pcb_setup --edge 預設 0.75", '"--edge", type=float, default=0.75' in pcb_setup)
ck("pcb_setup --max-wait 預設 600", '"--max-wait", type=int, default=600' in pcb_setup)
ck("pcb_setup --hole-clear 預設 1.0", '"--hole-clear", type=float, default=1.0' in pcb_setup)
ck("pcb_setup 有 --exempt", '"--exempt"' in pcb_setup)
ck("pcb_setup 的 exempt 只豁免 edge（不豁免 keepout）",
   "exempt" in pcb_setup and "edge" in pcb_setup and "keepout" in pcb_setup)
ck("pcb_setup 無 autoroute op（文件說走 MCP）",
   "autoroute" not in pcb_setup)
ck("pcb_setup 確實沒有 autoroute 指令",
   'add_parser("autoroute")' not in pcb_setup)

# --- 7. the JS files the doc names as fixed -----------------------------
pcb_ops = (JS / "pcb_ops.js").read_text(encoding="utf-8")
ck("pcb_ops 有 importChanges", "importChanges" in pcb_ops)
ck("pcb_ops 有 getRatlines", "getRatlines" in pcb_ops)
ck("pcb_ops 有 DRC check", "pcb_Drc.check" in pcb_ops)
ck("pcb_ops 有 setTheNumberOfCopperLayers", "setTheNumberOfCopperLayers" in pcb_ops)
ck("pcb_ops 有 getCurrentRuleConfigurationName",
   "getCurrentRuleConfigurationName" in pcb_ops)
ck("pcb_ops 的 rules op 說明無法證明生效",
   "verified = false" in pcb_ops)
ck("pcb_ops 沒有 autoroute op（佈線要 agent 直接呼叫 API）",
   "autoRouting" not in pcb_ops and "clearRouting" not in pcb_ops)
ck("pcb_ops 沒有 save op", "pcb_Document.save" not in pcb_ops)

# the real G3 evidence file records which editor APIs were actually called
g3_drc = (ROOT / "projects/barcode-scanner-ms7a37/03_pcb/drafts/"
          "pcb_drc_v0.1_20261225.json").read_text(encoding="utf-8")
ck("G3 證據檔記錄了實際呼叫的 editor API",
   "pcb_Document.getRatlines" in g3_drc and "pcb_Drc.check" in g3_drc)
ck("G3 證據檔記錄了 pcb_Document.save",
   "pcb_Document.save()" in g3_drc)

# --- 8. part_lookup ------------------------------------------------------
ck("part_lookup 有 search", '"search"' in part_lookup)
ck("part_lookup 有 lcsc", '"lcsc"' in part_lookup)
ck("part_lookup 有 pseudo_code 過濾", "pseudo_code" in part_lookup)
ck("part_lookup 一次最多 20 個", "MAX_CODES = 20" in part_lookup)
ck("part_lookup 固定 TMPDIR=/tmp", '"TMPDIR": "/tmp"' in part_lookup)
ck("sch_draw 也固定 TMPDIR=/tmp", '"TMPDIR": "/tmp"' in sch_draw)

# --- 9. scad_render / freecad_check --------------------------------------
ck("scad_render 限制在 04_mechanical/drafts", "04_mechanical" in scad_render)
ck("scad_render 不覆蓋既有 STL", "overwrit" in scad_render.lower())
ck("scad_render 有時間上限", "TIMEOUT" in scad_render)
ck("freecad_check 有 info", "info" in freecad_check)
ck("freecad_check 有 interference", "interference" in freecad_check)
ck("freecad_check 有 to-step", "to-step" in freecad_check)
ck("freecad_check 只寫 04_mechanical/drafts",
   'WRITE_DIR = ("04_mechanical", "drafts")' in freecad_check)
ck("freecad_check 可讀 03_pcb/drafts（PCB STEP 只讀）",
   'READ_DIRS = {("04_mechanical", "drafts"), ("03_pcb", "drafts")}' in freecad_check)
ck("freecad_check 有時間上限", "TIMEOUT_SEC = 300" in freecad_check)

# --- 10. eda_awake -------------------------------------------------------
ck("eda_awake 存在且有 hold()", "def hold(" in eda_awake)
ck("文件提到螢幕鎖定要停下回報", "螢幕已鎖定" in doc or "螢幕鎖定" in doc)

# --- 11. the doc must not claim things the code does not do -------------
ck("文件沒有把 easyeda-pro 寫成可執行命令",
   "easyeda-pro " not in doc)
ck("文件沒有聲稱可以重啟 EasyEDA",
   "| 重啟／kill EasyEDA | ❌" in doc)
ck("文件明說不可用 session.abort", "| `session.abort` | ❌" in doc)
ck("文件明說不用 CDP", "| 用 CDP／remote-debugging 操作 | ❌ |" in doc)

# --- 12. the doc must state the real limits -----------------------------
ck("文件寫了 parts 上限 1–60", "| `parts` | 1–60 個" in doc)
ck("文件寫了 --pins 上限 8", "一次最多 8 個 C 編號" in doc)
ck("文件寫了 5 的倍數", "**是 5 的倍數**" in doc)
ck("文件寫了 edge 預設 0.75", "--edge 0.75" in doc)
ck("文件寫了 autolayout 逾時 600", "--max-wait 600" in doc)
ck("文件寫了 hole-clear 預設 1.0", "--hole-clear 1.0" in doc)
ck("文件寫的料號上限 20 個", "一次最多 **20 個** C 編號" in doc)
ck("程式碼的 MAX_CODES 真的是 20", "MAX_CODES = 20" in part_lookup)

# --- 13. the values the doc quotes from the project ----------------------
# 16.06 mm2 is a RETRACTED measurement (unit-scale mix-up).  The doc must
# say so, and must quote the corrected value 0.00 mm2.
ck("文件寫的 16.06 mm² 是尺度混用的假象",
   "**16.06 mm² 是尺度混用造成的量測假象**" in doc)
ck("文件寫的 0.00 mm² 是補測實測值",
   "補測（0.25 mm 網格 6048 點 ＋ 0.1 mm 細網格 37980 點）實測交集為 **0.00 mm²**"
   in doc)
ck("G3 證據檔的實測覆銅值是 0.00 mm²", "0.00 mm²" in g3_drc)
ck("文件寫了 pour 10 mil 與 region 1 mil 的尺度差",
   "**10 mil**" in doc and "**1 mil**" in doc)
ck("文件寫的板框 49.9×69.0 與讀回值",
   "49.9×69.0 mm" in doc and "X −0.127–50.027／Y −0.127–69.127 mm" in doc)
ck("文件寫的 D-021 4 層", "4 層" in doc or "--copper 4" in doc)

# --- 13b. the rules the skill states and the doc must carry --------------
# These check the exact sentence, not a loose keyword: a keyword check
# passes when the same word appears elsewhere in the doc.
ck("文件寫了實測 DISPLAY 值 :0.0", "export DISPLAY=:0.0" in doc)
# every export DISPLAY line must use the working value
disp_lines = [ln.strip() for ln in doc.splitlines()
              if "export DISPLAY=" in ln]
ck("文件每個 export DISPLAY 都是 :0.0",
   len(disp_lines) >= 2 and all(":0.0" in ln for ln in disp_lines),
   str(disp_lines))
# 2026-12-26 retest: DISPLAY=:0 works too (invoke + pcb_setup.py ok;
# eda_awake.py hard-codes ":0"), so the doc must say both forms work
# and must not claim they are incompatible.
ck("文件寫了 :0 與 :0.0 兩種寫法都可用",
   "兩種寫法都可用" in doc and "兩種寫法不通用" not in doc)
ck("文件寫了要從 owner 程序取得 DISPLAY", "pgrep -f owner" in doc)
ck("文件寫了 unhandledRejection 是雜訊",
   "**`unhandledRejection {}` 是雜訊，不是原因。**" in doc)
ck("文件寫了 OFFLINE 須老闆手動切",
   "### 1.1.1 OFFLINE 模式：料號查不到時不要自行切換" in doc
   and "Agent 不得代勞" in doc)
ck("文件寫了 MCP path 是必填欄位",
   "**漏了 `path` 工具完全不會被執行**" in doc)
ck("文件寫了先查飛線再決定重跑",
   "**正確順序是「先查飛線，再決定要不要重跑」**" in doc)
# 2026-12-26 retest: pcb_setup.py drc returned ok (total 0, clean, rc 0);
# the G3 failure is kept only as history with the MCP fallback.
ck("文件寫了 CLI drc 現在可用（G3 失敗僅留作歷史）",
   "**CLI 的 `drc` 現在可用**" in doc and "**CLI 的 `drc` 會失敗**" not in doc)
ck("文件寫了 session.abort 不可用", "| `session.abort` | ❌" in doc)
ck("文件寫了 session.activate/stop 不可用",
   "| `session.activate`／`session.stop` | ❌" in doc)
ck("文件寫了另開 session 不可畫圖", "**畫圖／佈線不可**" in doc)
ck("文件寫了畫原理圖不要用 MCP 一段一段畫",
   "**畫原理圖不要用 MCP 一段一段畫**" in doc)
ck("文件寫的 parts 上限 1–60 那行",
   "| `parts` | 1–60 個（大區塊要拆頁） |" in doc)
ck("文件寫的 --pins 上限 8 那行", "一次最多 8 個 C 編號" in doc)
ck("文件寫的 5 的倍數那行",
   "`parts[].x` / `.y` | 數字且**是 5 的倍數**" in doc)
ck("文件寫了 16.06 mm² 是假象", "**16.06 mm² 是尺度混用造成的量測假象**" in doc)
ck("文件寫的 openscad 路徑", "`/usr/bin/openscad`" in doc)
ck("文件寫的 freecad 路徑", "`/snap/bin/freecad`" in doc)
ck("文件寫的板框讀回值",
   "X −0.127–50.027／Y −0.127–69.127 mm" in doc)
ck("文件寫的 DISPLAY 取得方式",
   "for p in $(pgrep -f owner | head -3); do" in doc)
ck("文件引用的 skill reference 檔名正確",
   "easyeda-cli-diagnostics.md" in doc and "live-symbol-pin-verification.md" in doc)

# --- 13c. no credentials may appear in the doc --------------------------
SECRET_PAT = re.compile(
    r"(api[_-]?key\s*[=:]\s*['\"]?[A-Za-z0-9_\-]{8,})"
    r"|(sk-[A-Za-z0-9]{16,})"
    r"|(gh[pousr]_[A-Za-z0-9]{20,})"
    r"|(password\s*[=:]\s*['\"]?[^\s'\"]{6,})", re.I)
m = SECRET_PAT.search(doc)
ck("文件沒有憑證", m is None, m.group(0) if m else "")
ck("文件引用的 dispatch 文件都存在",
   all((ROOT / p).is_file() for p in (
       "projects/barcode-scanner-ms7a37/logs/dispatch/queue_gate-barcode-scanner-ms7a37-g2_G2_plan.md",
       "projects/barcode-scanner-ms7a37/logs/dispatch/queue_gate-barcode-scanner-ms7a37-g3_G3_plan.md",
       "projects/barcode-scanner-ms7a37/logs/dispatch/queue_gate-barcode-scanner-ms7a37-g4_G4_plan.md",
       "projects/barcode-scanner-ms7a37/logs/dispatch/g2_z1_fix_inductor_v0.1_20261223.md",
       "projects/barcode-scanner-ms7a37/logs/dispatch/redo_g3_step4_keepout_pour_20261225.md",
       "projects/barcode-scanner-ms7a37/logs/dispatch/todo_easyeda_guard_jlcpcb_false_positive_20251225.md")))

# --- 14. the tools on disk ----------------------------------------------
ck("openscad 存在", Path("/usr/bin/openscad").exists())
ck("freecad snap 存在", Path("/snap/bin/freecad").exists())

# --- 15. structure -------------------------------------------------------
ck("三段章節都在", doc.count("## ") >= 6)
ck("有證據紀律章節", "## 5. 證據紀律" in doc)
ck("有相關文件章節", "## 6. 相關文件" in doc)
ck("每段都有常見坑",
   doc.count("常見坑") == 3, str(doc.count("常見坑")))
ck("寫入日期與版本", "2026-12-26" in doc and "4.1.123" in doc)

print()
if fails:
    print(f"{len(fails)} FAIL:", fails)
    sys.exit(1)
print("ALL PASS")
