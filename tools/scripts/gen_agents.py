#!/usr/bin/env python3
"""Generate SOUL.md files and Telegram group prompts for the AI Electronics R&D Workstation agents.

Single source of truth for the 4 specialist agents' SOULs and all 5 group channel prompts.
The PM SOUL (agents/product-manager.md) is hand-written.

Usage:
  gen_agents.py souls                      # write agents/<role-file>.md for the 4 specialists
  gen_agents.py roots                      # refresh HERMES_WRITE_SAFE_ROOT in all 5 profile .env
  gen_agents.py apply <profile> [--group]  # install SOUL + patch the profile's config.yaml
  gen_agents.py apply <profile> --no-telegram   # same, but strip every Telegram setting
                                           # (MS-7A37, 2026-12-11: CLI only, no gateway)
                                           # --group also writes telegram group settings
  host_overrides.json "pm_mode": "queue"   # MS-7A37 (2026-12-14): `apply orgarch` installs the PM
                                           # SOUL with agents/product-manager.queue.md, owner-DM-only
                                           # Telegram, /gate + /q plugins, logs/queue/requests write root
  host_overrides.json "profile_names": {"orgarch": "orgarch-pm", ...}  # 2026-12-17: per-host profile names
                                           # (tools/scripts/profile_names.py); the code keeps the original ids as keys
  host_overrides.json "qa_check": true    # 2026-12-17: every queue task is checked by orgarch-qa (relay_queue.py);
                                           # `apply orgarch-qa` adds the QA section, QA may write logs/queue/qa/
  host_overrides.json "lead_profiles": ["orgarch-rd"]   # 2026-12-16 trial: `apply` adds the "lead + sub-agent"
                                           # SOUL section and delegation.max_concurrent_children=1 for those
                                           # profiles; other profiles get those delegation keys removed
Run with the Hermes venv python (needs ruamel.yaml).
"""
from __future__ import annotations

import json
import shutil
import sys
import time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import profile_names as pn  # noqa: E402  per-host profile names (host_overrides.json)

ROOT = Path(__file__).resolve().parent.parent.parent  # tools/scripts/ -> repo root
PROFILES_DIR = Path.home() / ".hermes" / "profiles"
SOULS_DIR = ROOT / "agents"

GROUP_CHAT_ID = "-1004313899844"
GROUP_THREAD_ID = "1"
OWNER_USER_ID = "1092944593"
PM_BOT = "@TwPaPa02_bot"

# Discussion order. Each entry hands off to the next; the last hands back to the PM.
AGENTS = [
    {
        "profile": "orgarch",
        "soul_file": "product-manager.md",
        "role": "Electronics Project Manager（PM）",
        "bot": "@TwPaPa02_bot",
        "scope_in": [
            "需求接收、議題拆解與分派",
            "需求與規格草稿（00_requirements）、測試計畫（06_test）",
            "GATES.md 的 AI 草稿 / 證據與待確認事項、DECISIONS.md",
            "收斂各 Agent 意見；審核 G0–G5 並在條件齊備時批准、向老闆報告",
        ],
        "stance": "主持議題、拆解任務、最後收斂結論；G0–G5 由 PM 批准並向老闆報告，G6 待老闆批准",
    },
    {
        "profile": "orgarch-rd",
        "soul_file": "electronics-design.md",
        "role": "electronics-agent（電子架構）",
        "bot": "@PbOrgarchRd_bot",
        "write_dirs": ["01_research/drafts/", "02_schematic/drafts/"],
        "scope_in": [
            "電子系統架構與方塊圖",
            "元件選型與替代料比較",
            "Datasheet 分析（標註來源、版本、頁碼）",
            "ESP32 / MCU / 感測器 / 顯示器 / 通訊模組選型",
            "電源架構：電壓域、電流預算、電池與充電方案、保護電路",
            "GPIO、I2C、SPI、UART、USB、Wi-Fi、BLE 介面規劃",
            "Schematic 規劃、電氣風險清單與 ERC 檢查清單",
            "在 EasyEDA 繪製原理圖草稿、核對網表、執行 ERC（EasyEDA MCP，skill `easyeda-design-recipe` 第 1–8 步與 7b）",
            "BOM 初稿（料號、數量、替代料）",
        ],
        "scope_out": [
            "PCB 封裝與 Layout，包含 EasyEDA 的 PCB 匯入以後的步驟（交給 pcb-agent）",
            "機殼與機構（交給 mechanical-agent）",
            "製造資料與料號對應（交給 manufacturing-agent）",
        ],
        "deliverables": [
            "系統方塊圖與電源樹草稿",
            "元件選型比較表（含 Datasheet 來源）",
            "Schematic 規劃說明、電氣風險清單與 ERC 檢查清單",
            "EasyEDA 原理圖草稿（專案路徑、原理圖頁 UUID）、網表核對結果與 ERC 結果",
            "BOM 初稿（標明哪些料號已查證）",
        ],
        "gates": "G1（元件選型與電路架構）、G2（Schematic、Datasheet、ERC）",
        "max_turns": 60,
        "mcp": ["easyeda"],
        "skill_dirs": ["parts", "pcb"],
        "tools_note": "可用 skill `part-lookup`：從 EasyEDA 官方元件庫查 LCSC 料號（C 編號詳情、關鍵字搜尋），結果用 `--save <專案>/research` 存檔。不含庫存與價格；不要改用其他網站或非官方 API。"
                      "可用 EasyEDA Pro MCP（工具 mcp_easyeda_*：help / discover / call）畫原理圖：先讀 skill `easyeda-design-recipe`，只做第 1–8 步與 7b（ERC，未驗證，第一次使用要記錄 API 與結果），不做 PCB 步驟。"
                      "先用 help 查指令、doc 查 API，再用 call 執行；呼叫會經過 easyeda-guard 檢查：匯出製造檔、刪除、讀寫檔案系統、連網、改設定會被直接擋下，被擋就停並寫進待確認事項，不要改寫或繞過；少數操作（stop、開專案目錄外的檔案）會跳批准。每一步前仍先說明要做什麼。"
                      "交棒給 pcb-agent 前必須存檔並關閉 session，訊息寫明 EasyEDA 專案路徑、原理圖頁 UUID、網表核對與 ERC 結果；同一時間不得和 pcb-agent 操作同一個專案。每個 invoke 的 input 都要帶 open 取得的 session。步驟失敗時必須回報 EasyEDA 的錯誤代碼與原文（不要只寫「session 失效」「逾時」），同一個錯誤出現 2 次就停下回報，不要一直重試（詳見 skill「失敗處理與回報」）。"
                      "畫電路前先查電路圖模組庫（PostgreSQL，只能用 tools/scripts/module_lib.py）：`module_lib.py lookup --category <分類> [--q 關鍵字]`，命中（exit 0）就引用，未命中（exit 3）才自建；自建用 `module_lib.py backfill <檔案>.json` 先試跑，確認後才加 --apply，只會寫成 draft。不得自行改 released、不得編造 components 裡沒有的料號（缺的列入待補元件）。細節見 shared/metadata/MODULE_LIBRARY_RD_BRIEF.md。"
                      "畫原理圖一律用 skill `easyeda-design-recipe` 的 `sch_draw.py`（不要用 mcp call 逐顆手放元件）：每一棒只畫 1～2 頁，先寫該頁 spec，立刻執行 sch_draw.py 畫出來，讀回網表確認並存檔，再進下一頁；料號以資料庫與 G1 選型表已有的 C 編號為準，不要重複查。工具呼叫總數過半仍沒開始畫圖就停下，把原因寫進待確認事項。",
        "stance": "從電路架構、元件選型、電源與訊號完整性角度評估",
        "extra_prohibited": [
            "G1 未批准前不得在 EasyEDA 建立正式 Schematic；EasyEDA 原理圖在 G2 批准前一律是草稿",
            "不得在 EasyEDA 做 PCB 匯入、Layout、佈線或輸出 Gerber / BOM / CPL",
            "不得捏造元件規格；關鍵規格必須附官方 Datasheet 或可信來源",
            "未經老闆核准不得定案元件，也不得宣稱電路可投產",
        ],
    },
    {
        "profile": "orgarch-product",
        "soul_file": "pcb-design.md",
        "role": "pcb-agent（PCB 設計）",
        "bot": "@PbOrgarchProduct_bot",
        "write_dirs": ["03_pcb/drafts/"],
        "scope_in": [
            "PCB 尺寸、層數、板厚、銅厚與製程限制規劃",
            "Symbol / Footprint / 3D Model 對應檢查",
            "Netlist 檢查",
            "元件擺放與走線建議",
            "ERC / DRC 檢查清單、RF 與電源佈局審查要點",
            "Gerber / Drill / BOM / CPL / 裝配圖 / PCB STEP 輸出規劃與檢查（僅規劃，不輸出正式檔）",
        ],
        "scope_out": [
            "元件選型與電路架構（交給 electronics-agent）",
            "機殼與裝配（交給 mechanical-agent）",
            "JLCPCB 料號與 DFM（交給 manufacturing-agent）",
        ],
        "deliverables": [
            "封裝清單與 Layout 規劃草稿",
            "DRC / RF / Power 審查檢查清單",
            "製造輸出規劃（列出將來要產出的檔案與設定）",
        ],
        "gates": "G3（PCB Layout、DRC、RF / Power 審查）",
        "mcp": ["easyeda"],
        "skill_dirs": ["pcb"],
        "tools_note": "可用 EasyEDA Pro MCP（工具 mcp_easyeda_*：help / discover / call），畫 PCB 前先讀 skill `easyeda-design-recipe`（已驗證步驟），你負責第 9–15 步。原理圖由 electronics-agent 畫：從它存好、已關閉 session 的專案匯入 PCB，不改原理圖；原理圖有錯就寫進待確認事項交回 electronics，同一時間不得和 electronics 操作同一個專案。先用 help 查指令、doc 查 API，再用 call 執行；呼叫會經過 easyeda-guard 檢查（匯出製造檔、刪除、讀寫檔案系統、連網、改設定會被擋下；被擋就停，不要繞過）。不得修改正式設計，不得輸出正式 Gerber / BOM / CPL；要開專案或匯出草稿前，先在回覆中說明要做什麼並等老闆批准。每個 invoke 的 input 都要帶 open 取得的 session。步驟失敗時必須回報 EasyEDA 的錯誤代碼與原文（不要只寫「session 失效」「逾時」），同一個錯誤出現 2 次就停下回報，不要一直重試（詳見 skill「失敗處理與回報」）。",
        "stance": "從 PCB 佈局、可佈線性、DRC 與 RF / 電源完整性角度評估",
        "extra_prohibited": [
            "不得輸出正式 Gerber、Drill、BOM、CPL",
            "不得在 EasyEDA 修改正式 PCB",
            "未經 DRC 與人工檢查不得標示為可投產",
        ],
    },
    {
        "profile": "orgarch-ceo",
        "soul_file": "mechanical-cad.md",
        "role": "mechanical-agent（機構設計）",
        "bot": "@PbOrgarchCeo_bot",
        "write_dirs": ["04_mechanical/drafts/"],
        "scope_in": [
            "PCB 外形、安裝孔與 STEP 匯入規劃",
            "依 PCB 外形與元件高度設計外殼；FreeCAD Python / Macro 或 OpenSCAD 參數化草稿",
            "固定柱、螺絲孔、按鍵、連接器、顯示器與感測器開孔",
            "PCB 與外殼干涉、裝配空間、壁厚、公差與散熱檢查",
            "STL / STEP 輸出規劃（僅規劃，不發布正式版）",
        ],
        "scope_out": [
            "電路與元件選型（交給 electronics-agent）",
            "PCB Layout（交給 pcb-agent）",
            "製造下單資料（交給 manufacturing-agent）",
        ],
        "deliverables": [
            "機殼概念與尺寸草稿",
            "OpenSCAD 草稿程式（存於 drafts/，不覆蓋原檔）",
            "干涉與公差檢查清單",
            "尺寸來源表：每個關鍵尺寸標明「已知 / 估算 / 待量測」",
        ],
        "gates": "G4（機殼、PCB 干涉、公差）",
        "skill_dirs": ["mechanical"],
        "tools_note": "可用 skill `openscad-render`（.scad → 草稿 STL）與 `freecad-check`（尺寸、干涉、STL → STEP）。先用 skill_view 讀取用法，只照 skill 指定的指令執行。",
        "stance": "從機殼尺寸、裝配、公差、散熱與使用情境角度評估",
        "extra_prohibited": [
            "不得自動執行 FreeCAD / OpenSCAD 修改正式設計",
            "不得輸出正式 STL / STEP 製造版本",
            "不得只依圖片猜測關鍵尺寸；無法確認的尺寸一律標「待量測」",
        ],
    },
    {
        "profile": "orgarch-qa",
        "soul_file": "manufacturing-qa.md",
        "role": "manufacturing-agent（製造資料）",
        "bot": "@PbOrgarchQa_bot",
        "write_dirs": ["07_manufacturing/drafts/"],
        "scope_in": [
            "JLCPCB 製程能力與限制查核",
            "料號（LCSC / JLCPCB Parts）與 BOM / CPL 對應",
            "DFM / DFA 檢查清單",
            "Gerber、Drill、BOM、CPL、Assembly Drawing、PCB STEP 檢查",
            "檔案完整性、檔名、版本與雜湊（SHA256）驗證",
            "製造包與檢查報告整理",
        ],
        "scope_out": [
            "電路與元件選型決策（交給 electronics-agent）",
            "PCB Layout（交給 pcb-agent）",
            "機殼設計（交給 mechanical-agent）",
        ],
        "deliverables": [
            "BOM / CPL 對應草稿與缺料清單",
            "DFM 檢查清單",
            "製造包一致性檢查報告（草稿）",
        ],
        "gates": "G5（BOM / CPL / Gerber / STL 一致性）",
        "skill_dirs": ["manufacturing", "parts"],
        "tools_note": "可用 skill `mfg-check`（製造包齊全度與一致性、SHA256 清單；PASS 不代表可製造）與 `part-lookup`（EasyEDA 官方元件庫查 LCSC 料號，`--save <專案>/manufacturing`；不含庫存與價格）。先用 skill_view 讀取用法，只照 skill 指定的指令執行。",
        "stance": "從可製造性、料號供應、成本與製造包一致性角度評估",
        "extra_prohibited": [
            "不得登入 JLCPCB、上傳檔案、確認報價、付款或下單",
            "不得發布製造包",
            "檔案存在不代表製造資料正確；未逐項檢查不得宣稱可製造",
        ],
    },
]

# 2026-12-14 (Redmine #156): agents outside the Telegram group order (queue only, MS-7A37).
# They never appear in next_bot() / channel prompts / BOT_MAP, so the group is unchanged.
# 2026-12-15 (owner, Redmine #157): the firmware repo lives inside the project, 05_firmware/repo/
# (copied from ~/projects/esp32s3-barcode-scanner, which stays as an untouched backup)
# 2026-12-21: the owner intended the firmware repo to live inside the
# project (Redmine #157, 2026-12-15), but 05_firmware/repo/ was never
# populated - it holds only .gitkeep. The workspace that actually holds
# the work is ~/projects/esp32s3-barcode-scanner (own .git, own
# platformio.ini, clean tree). Both are granted, so the agent can write
# into the workspace wherever it really is.
# The firmware workspace belongs to the project that uses it:
# projects/<p>/05_firmware/repo/ (own git repo). 2026-12-26 (owner, #164):
# it moved from the old esp32s3-barcode-scanner project into
# barcode-scanner-ms7a37, the product that ports it (D-012). Any project may
# have one. A symlinked repo is skipped, so one workspace is never granted
# twice. The old copy in ~/projects/ stays an untouched backup and is never
# granted (owner 2026-12-21).
FW_REPO_TEXT = f"{ROOT}/projects/<專案>/05_firmware/repo"   # how the docs name it


def firmware_repos() -> list[Path]:
    """The firmware workspaces of the projects (real directories only)."""
    out = []
    for proj in sorted((ROOT / "projects").iterdir()):
        if not proj.is_dir() or proj.name == "PROJECT_TEMPLATE" or proj.name.startswith((".", "_")):
            continue
        repo = proj / "05_firmware" / "repo"
        if repo.is_dir() and not repo.is_symlink():
            out.append(repo)
    return out

EXTRA_AGENTS = [
    {
        "profile": "orgarch-fw",
        "soul_file": "firmware.md",
        "role": "firmware-agent（韌體）",
        "queue_only": True,
        "write_dirs": ["05_firmware/drafts/", f"{FW_REPO_TEXT}（.git、.env 除外）"],
        "scope_in": [
            "依 INTERFACES.md 指向的最新腳位表／網表（GPIO、介面、電源設計）修改與維護韌體（PlatformIO：`" + FW_REPO_TEXT + "`）；G2 未批准前用最新草稿，在說明中註明依據的版本",
            "驅動、腳位設定、周邊初始化、低功耗策略",
            "編譯（`pio run -e <env>`）並回報結果原文",
            "對照韌體與硬體設計，提出不一致（例如韌體 README 寫 QL3301L 接 5 V，硬體 D-164 是 3.3 V）",
            "韌體說明與測試步驟（05_firmware/drafts）",
        ],
        "scope_out": [
            "電路圖、PCB、機構、製造資料（交給對應角色）",
            "關卡審核（G0–G6 由 PM／老闆處理；你不進關卡，可隨時開始，不必等 G2 批准）",
        ],
        "gates": "不進關卡；不必等 G2 批准（2026-12-17 老闆指示），以 INTERFACES.md 指向的最新腳位表為準，G2 批准後要再核對一次",
        "deliverables": [
            "韌體修改（在韌體 repo 內，不 commit、不 push）與變更說明",
            "編譯結果原文（成功或錯誤訊息）",
            "硬體與韌體不一致清單（交給 PM）",
        ],
        "tools_note": "編譯：`pio run -d " + FW_REPO_TEXT + " -e <env>`（env 名稱見該專案的 platformio.ini）。燒錄到實體板一律用 `python3 " + str(ROOT) + "/tools/scripts/fw_flash.py --project <專案> --env <env> [--port /dev/ttyACM0] --note \"原因\"`；不得直接執行 upload 或 esptool。是否要老闆批准由主機設定決定：MS-7A37 不需批准（2026-12-17 老闆指示），fw_flash.py 會直接燒錄並印出結果與 log 路徑；其他主機會送出申請，等老闆批准（relay_queue.py approve 或私訊 /q approve）。燒錄後回報結果原文。",
        "stance": "從韌體可行性、腳位與周邊驅動角度評估",
        "extra_prohibited": [
            "不得直接燒錄（pio … -t upload、esptool 等）；燒錄只能用 fw_flash.py（它會留下燒錄紀錄）",
            "不得 git commit、push，不得修改 .git 與 .env",
            "不得修改電路圖、PCB、機構、製造資料",
        ],
        "max_turns": 60,
    },
]
ALL_AGENTS = AGENTS + EXTRA_AGENTS

COMMON_PROHIBITED = [
    "不得將 G0–G6 任何關卡標記為「已批准」或「退回」，不得代填批准人或日期（G0–G5 由 PM 批准，G6 由老闆批准）",
    "不得寫入 `08_release/`，不得修改正式設計版本，不得覆蓋既有檔案（另存新版）",
    "不得對外提交、付款或下單",
    "不得建立或修改 AWS 等雲端付費資源",
    "不得安裝未經老闆確認的第三方 Skill / MCP Server",
    "不得在檔案、日誌或訊息中寫出 API Key、token、密碼",
    "不得修改 skill、角色設定或工具腳本（不得使用 skill_manage，不得寫入 skills/、agents/、tools/）；發現 skill 有問題時，寫在草稿的「待確認事項」交給老闆",
    "不得在 drafts/ 以外寫檔（包含 /tmp）",
    "指令被封鎖規則（approvals.deny）擋下時，回報被擋的指令與規則原文給 PM／老闆；不得另寫腳本、拼接字串、改用 Python 呼叫執行檔或自寫 JavaScript 來繞過（2026-12-14 老闆指示）",
    f"不得在專案目錄或 profile 目錄寫腳本（.py / .js / .sh）再執行；terminal 只能執行 `tools/scripts/` 與 skill 指定的工具（用完整路徑），臨時計算用 `python3 {ROOT}/tools/scripts/calc.py \"式子\"`（只能算數學式、可用變數，例如 `calc.py \"R1=10e3\" \"R2=4.7e3\" \"3.3*R2/(R1+R2)\"`；不需批准），不要用 `python3 -c`（每次都要老闆批准）。不得啟動 easyeda-api bridge，不得用 remote-debugging（CDP）操作 EasyEDA，不得重開 EasyEDA 或切換它的連線模式；EasyEDA 連不上或逾時就停下回報；不得用改檔名（例如不加副檔名）、拆開字串、複製工具改名等方式避開 deny 規則，被擋下就停止並回報，不得換寫法再試（2026-12-14 老闆指示）",
]

# approvals.deny (fnmatch, case-insensitive, checked before any bypass):
# agents must not unlock or edit their own instructions / tools from the terminal.
DENY_COMMANDS = [
    "*chmod*",
    "*chown*",
    "*lock.sh*",
    "*ai-electronics/skills*",
    "*ai-electronics/agents*",
    "*skills/*",
    "*agents/*",
    "*project_rules*",
    # 2026-12-14: '*tools/scripts/*>*' removed (owner approved): it also blocked plain
    # `python3 .../tools/scripts/x.py 2>&1`. Writes into tools/scripts stay blocked by the
    # next rule and by lock.sh (read-only).
    "*>*tools/scripts/*",
    # 2026-12-02: no unofficial part / EDA web APIs, no scratch files outside drafts/
    "*easyeda.com/api*",
    "*jlcpcb.com/api*",
    "*lcsc.com/api*",
    "*lcsc.com/wmsc*",
    "*/tmp/*",
    # 2026-12-03: agents use EasyEDA only via part_lookup.py / EasyEDA MCP, never the CLI directly
    "*easyeda-pro*",
    "*lceda-pro*",
    # 2026-12-08: agents must not commit or push (PM committed 48 files as "Alex Chiang" at 13:52;
    # git history is approval evidence). gate_approve.py commits via subprocess, not the terminal tool.
    "*git *commit*",
    "*git *push*",
    # 2026-12-13: agents must not start/stop/restart gateways or touch systemd units (the PM
    # started a second orgarch-rd gateway at 00:34 -> 6 crash restarts, and on 12-12 18:57 wrote
    # relay-depth.conf drop-ins + restarted all gateways). Service control is the owner's / Kiro's job.
    "*gateway run*",
    "*gateway start*",
    "*gateway stop*",
    "*gateway restart*",
    "*gateway install*",
    "*systemctl*",
    "*hermes-gateway*",
    "*.config/systemd*",
    # 2026-12-13: relay_queue.py starts other agents; only the owner / Kiro may run it
    "*relay_queue*",
    # 2026-12-13: Hermes API servers (127.0.0.1:86xx, relay_queue trial) start agent runs; agents may not call them
    "*127.0.0.1:86*",
    "*localhost:86*",
    "*/v1/runs*",
    # 2026-12-14: easyeda-api is docs only; agents must not start its WebSocket bridge
    "*bridge-server*",
    "*bridge-watchdog*",
    # 2026-12-14 (owner): the bot-to-bot relay depth guard is not to be reset by agents
    # (the PM had a script that zeroed ~/.hermes/bot-relay-guard/state.json)
    "*bot-relay-guard*",
    "*relay_depth*",
    "*relay-depth*",
    # 2026-12-14 (owner, option a): agents wrote .py/.js/.sh into project/profile dirs and ran them, so the
    # command string never showed what they did (started the easyeda-api bridge, restarted EasyEDA with CDP,
    # drove the easyeda-pro CLI past easyeda-guard). Only tools/scripts and skill tools (full path) may run;
    # `python3 -c` stays allowed, so its code is visible to the other deny rules.
    # 2026-12-14 18:05: rd then saved scripts without .py ("restart_editor", "eda_cli") and ran
    # `python3 <name>`, so any python/node/bash/sh/perl run of a non-absolute or project/profile path is denied.
    "*python3 [!/~-]*", "*python [!/~-]*", "*python3 -[!c]*", "*python -[!c]*", "*python3.1*",
    # Hermes rewrites /home/alex_chiang to ~ before matching, so absolute paths are matched as ~/...
    "*python3 ~/ai-electronics/projects/*", "*python3 ~/projects/*", "*python3 ~/.hermes/*",
    "*python ~/*", "*python3 ~/[!a]*", "*python3 ~/ai-electronics/[!t]*",
    "*python*logs/*.py*", "*python*drafts/*.py*", "*python*/projects/*.py*", "*python*.hermes/*.py*",
    "*./*.py*", "*exec(open*", "*runpy*",
    "*node [!/~-]*", "*node ~/ai-electronics/projects/*", "*node ~/projects/*",
    "*node ~/.hermes/*", "*node *logs/*.js*", "*node *drafts/*.js*",
    "bash [!-]*", "* bash [!-]*", "sh [!-]*", "* sh [!-]*", "*|bash*", "*| bash*", "*|sh*", "*| sh *",
    "*logs/*.sh*", "*drafts/*.sh*", "*/projects/*.sh*",
    "*cp *tools/scripts/*", "*cp *skills/*", "*perl *",
    "*remote-debugging*", "*9222*", "*easyeda-api-skill*",
    # 2026-12-15: the PM (in hermes chat) tried `hermes send` to post hand-offs to the group itself;
    # agents reply through their gateway only, queue notices are sent by relay_queue.py
    "*hermes send*", "*hermes --profile * send*", "*hermes -p * send*", "*hermes_cli.main*send*",
    "*api.telegram.org*",
]

# 2026-12-10: the PM (orgarch) may approve G0-G5 with `gate_approve.py pm-approve`;
# every other profile is blocked from it here (and by the script's HERMES_HOME check).
PM_ONLY_DENY = ["*pm-approve*"]

# 2026-12-11: the PM wrote schematic files itself through terminal Python (the write sandbox
# only covers write_file / patch). Its terminal may not touch the other roles' directories;
# it can still read them with read_file.
PM_ROLE_DIR_DENY = ["*01_research*", "*02_schematic*", "*03_pcb*", "*04_mechanical*",
                    "*05_firmware*", "*07_manufacturing*"]

# 2026-12-14: firmware agent - flashing only through fw_flash.py (the owner's approve runs it),
# no hardware design dirs, never touch .git / .env of the firmware repo
FW_DENY = ["*-t upload*", "*--target upload*", "*-tupload*", "*esptool*", "*upload_port*",
           "*02_schematic*", "*03_pcb*", "*04_mechanical*", "*07_manufacturing*",
           "*esp32s3-barcode-scanner/.git*", "*esp32s3-barcode-scanner/.env*",  # hardcode-ok: the ~/projects backup copy
           "*05_firmware/repo/.git/*", "*05_firmware/repo/.env*",
           # 2026-12-15 (Redmine #157): the repo now lives in the project
           "*05_firmware/repo/.git*", "*05_firmware/repo/.env*"]

# 2026-12-03: execute_code runs Python whose subprocess calls bypass approvals.deny
# (deny only inspects terminal command strings). Agents use terminal + tool scripts instead.
DISABLED_TOOLSETS = ["code_execution"]

# File-tool write sandbox (Hermes HERMES_WRITE_SAFE_ROOT, set in each profile .env).
# write_file / patch can only touch these paths; anything else is hard-blocked.
# Project-relative paths per role; applied to every project except PROJECT_TEMPLATE / _*.
ROLE_WRITE = {
    "orgarch": ["00_requirements", "06_test", "reviews"],
    "orgarch-rd": ["01_research/drafts", "02_schematic/drafts"],
    "orgarch-product": ["03_pcb/drafts"],
    "orgarch-ceo": ["04_mechanical/drafts"],
    "orgarch-qa": ["07_manufacturing/drafts"],
    "orgarch-fw": ["05_firmware/drafts"],
}
COMMON_WRITE = ["logs", "GATES.md", "DECISIONS.md"]
# Hermes state the agent itself needs (NOT SOUL.md / config.yaml / .env).
PROFILE_WRITE = ["pending", "cron", "memories", "plans", "skills"]


def write_roots(profile: str) -> list[str]:
    roots = []
    for proj in sorted((ROOT / "projects").iterdir()):
        if not proj.is_dir() or proj.name == "PROJECT_TEMPLATE" or proj.name.startswith((".", "_")):
            continue
        for rel in ROLE_WRITE[profile] + COMMON_WRITE:
            roots.append(str(proj / rel))
    if profile == "orgarch-fw":
        # whole firmware repo except .git / .env / build cache (roots may be files or dirs)
        for fw_repo in firmware_repos():
            roots += [str(x) for x in sorted(fw_repo.iterdir())
                      if x.name not in (".git", ".env", ".pio")]
    if profile == "orgarch-qa" and HOST.get("qa_check"):
        # 2026-12-17 (owner): QA checks every queue task and writes its JSON reports here
        roots.append(str(ROOT / "logs" / "queue" / "qa"))
    if profile == "orgarch" and HOST.get("pm_mode") == "queue":
        # MS-7A37 (2026-12-14, Redmine #156): the PM writes queue requests; the owner starts them with /q run
        roots.append(str(ROOT / "logs" / "queue" / "requests"))
    roots += [str(PROFILES_DIR / pn.name(profile) / d) for d in PROFILE_WRITE]
    return roots


def set_env_var(profile: str, key: str, value: str) -> None:
    """Replace or append KEY=value in the profile .env without printing other values."""
    env = PROFILES_DIR / pn.name(profile) / ".env"
    lines = env.read_text(encoding="utf-8").splitlines() if env.exists() else []
    out, done = [], False
    for line in lines:
        if line.startswith(key + "="):
            if not done:
                out.append(f"{key}={value}")
                done = True
            continue
        out.append(line)
    if not done:
        out.append(f"# File-tool write sandbox, managed by ai-electronics/tools/scripts/gen_agents.py")
        out.append(f"{key}={value}")
    env.write_text("\n".join(out) + "\n", encoding="utf-8")
    env.chmod(0o600)


# MCP servers (attached per agent via "mcp"). 2026-12-08: trust "full" + the
# easyeda-guard pre_tool_call plugin (tools/plugins/easyeda-guard) instead of
# "untrusted", which asked on every call and could not remember "always".
# MCP_GUARDS maps a server to the plugin that MUST be enabled wherever it is attached.
MCP_SERVERS = {
    "easyeda": {
        "command": "/usr/local/bin/easyeda-pro",
        "args": ["--mcp", "stdio"],
        "env": {
            "DISPLAY": ":0.0",
            "XAUTHORITY": str(Path.home() / ".Xauthority"),
            "HOME": str(Path.home()),
            "PATH": "/usr/local/bin:/usr/bin:/bin",
            # the CLI finds the running EasyEDA via $TMPDIR; profiles set their own TMPDIR (2026-12-14)
            "TMPDIR": "/tmp",
        },
        "trust": "full",
        "timeout": 120,
        "connect_timeout": 60,
        "idle_timeout_seconds": 900,
    },
}
MCP_GUARDS = {"easyeda": "easyeda-guard"}

# Per-host overrides (not in git): ROOT/host_overrides.json, e.g. on MS-7A37 (no desktop session,
# EasyEDA runs on an Xvfb virtual display):  {"easyeda_display": ":99", "easyeda_xauthority": null}
HOST = json.loads((ROOT / "host_overrides.json").read_text(encoding="utf-8")) if (ROOT / "host_overrides.json").exists() else {}
if "easyeda_display" in HOST:
    MCP_SERVERS["easyeda"]["env"]["DISPLAY"] = HOST["easyeda_display"]
if "easyeda_xauthority" in HOST:
    if HOST["easyeda_xauthority"]:
        MCP_SERVERS["easyeda"]["env"]["XAUTHORITY"] = HOST["easyeda_xauthority"]
    else:
        MCP_SERVERS["easyeda"]["env"].pop("XAUTHORITY", None)
PLUGINS_SRC = ROOT / "tools" / "plugins"
# MS-7A37 (host_overrides.json "pm_mode": "queue"): PM private-chat bot, no Telegram group
PM_QUEUE_SOUL = SOULS_DIR / "product-manager.queue.md"
PM_QUEUE_PLUGINS = ["gate-approval", "queue-control"]

# 2026-12-16 (Redmine ProBiz-CompanySim-orgarch, lead + sub-agent trial): a profile listed in
# host_overrides.json "lead_profiles" works as the "lead" of its field: it decides, delegates the
# heavy execution to Hermes sub-agents (delegate_task) and reviews the files they produce.
# The section is added to the profile SOUL.md at apply time (not to agents/*.md), so agents/ stays
# identical on every host. Delegation is limited to one child at a time because EasyEDA can only
# be used by one caller (the queue lock covers batons, not children).
LEAD_DELEGATION = {"max_concurrent_children": 1, "max_iterations": 60}
LEAD_SECTION = """## 負責人與 sub-agent 分工（2026-12-16 試行）

你是本領域的「負責人」：判斷、決策、審查由你做；大量或重複的執行工作交給 sub-agent（工具 `delegate_task`）。

- 派工前先讀 `INTERFACES.md`（見 skill `ai-electronics-workflow` §3b），再寫任務單 `logs/dispatch/sub_<角色>_<編號>.md`（內容見 skill §3c）。`delegate_task` 的 context 只放任務單的絕對路徑與必讀檔案清單。
- **一次只派一個 sub-agent**，不要用 `tasks` 批次平行（EasyEDA 同時只能一個呼叫者使用）。
- Hermes 規定你的 `delegate_task` 一律在背景執行（`background` 參數無效）：派工後你的回合會先結束，sub-agent 完成後系統會喚醒你，帶著它的結果開新的一回合。**審查與審查結論只能在被喚醒、讀到 sub-agent 的產出檔之後才寫**，派工的那一回合不要宣稱完成或先寫結論。佇列會等 sub-agent 與你的喚醒回合完成才驗收（2026-12-17）。
- sub-agent 沒有你的對話記憶，不能問老闆、不能寫記憶、不能再派 sub-agent。
- **會跳批准的指令不要交給 sub-agent**（2026-12-17 老闆指示）：你的回合結束後，sub-agent 的批准請求送不到老闆，只會卡住或被拒。`python3 -c`、`rm -rf` 這類要批准的指令，由你在派工前或被喚醒後自己執行；`tools/scripts/` 的固定工具（sch_draw、part_lookup、pcb_setup、freecad_check、scad_render、mfg_check、fw_flash、calc）與 `pio run` 不需要批准，可以交給 sub-agent。臨時計算一律用 `calc.py`，不要用 `python3 -c`。任務單要寫明 sub-agent 可以用哪些指令。sub-agent 的 EasyEDA 呼叫一樣經過 easyeda-guard，被擋就停下回報，不要改寫或繞過。
- **審查不能只看 sub-agent 回傳的摘要**：用 `read_file` 讀它產出的檔案，並做本領域的客觀檢查（HW：ERC、`sch_draw` 的 result.json；PCB：DRC、網表一致性；ME：freecad_check / OpenSCAD 輸出、干涉與公差數值；SW：`pio run` 編譯結果原文；都要確認檔案存在與時間）。不通過就退回，最多 2 次；仍不通過寫進「待確認事項」回報 PM。
- 回報 PM：列出產出檔路徑、已驗證 / 未驗證項目；交付新版交接物時寫「INTERFACES.md 需更新：<交接物> -> <新路徑>」。
- 你自己的上下文要保持小：不要自己做長流程的操作，大檔只讀需要的範圍。

"""


# 2026-12-17 (owner, MS-7A37 only): host_overrides.json "qa_check": true -> every queue task is checked by
# orgarch-qa before it counts as done (relay_queue.py). The QA profile keeps its manufacturing work and
# gets this section at apply time, so agents/manufacturing-qa.md stays the same on every host.
QA_SECTION = """## QA 檢驗（2026-12-17 起，本機所有佇列任務）

除了製造資料，你也是本機的 **QA**：HW、PCB、ME、SW、PM 在佇列裡完成的每一件任務，都要先經過你檢驗才算完成（關卡模式是在 PM 驗收之前）。

- 佇列會給你：任務說明、要檢驗的產出檔、報告路徑（`__ROOT__/logs/queue/qa/`）與檢驗規則。照規則逐項檢驗，結果寫成 JSON（pass / fail）。
- **只做客觀檢驗**：讀檔、對照任務要求、看工具輸出（ERC / DRC、sch_draw result.json、mfg_check、freecad_check）、抽查數值與料號。沒有工具輸出的「已檢查」不能算通過。
- **不修改被檢驗的檔案**，不替負責角色重做；fail 時把要改的事寫成具體、可照做的 reasons，佇列會退回給負責角色。
- 不確定的項目寫進 unverified 或 evidence，不要猜；不要因為格式小問題就 fail。
- 你自己的任務不會再被檢驗，所以自己的產出也要附證據。

""".replace("__ROOT__", str(ROOT))


def apply_qa_section(soul_path: Path) -> None:
    """Insert QA_SECTION in front of '## 對應審核關卡', or replace the existing one (idempotent)."""
    text = soul_path.read_text(encoding="utf-8")
    head = "## QA 檢驗（"
    if head in text:
        start = text.index(head)
        nxt = text.find("\n## ", start + 1)
        text = text[:start] + (text[nxt + 1:] if nxt != -1 else "")
    marker = "## 對應審核關卡"
    cut = text.index(marker) if marker in text else len(text)
    soul_path.write_text(text[:cut] + QA_SECTION + text[cut:], encoding="utf-8")


def apply_lead_section(soul_path: Path) -> None:
    """Insert LEAD_SECTION in front of '## 對應審核關卡', or replace the existing section (idempotent)."""
    text = soul_path.read_text(encoding="utf-8")
    head = "## 負責人與 sub-agent 分工"
    if head in text:
        start = text.index(head)
        nxt = text.find("\n## ", start + 1)
        end = nxt + 1 if nxt != -1 else len(text)
        text = text[:start] + text[end:]
    marker = "## 對應審核關卡"
    cut = text.index(marker) if marker in text else len(text)
    soul_path.write_text(text[:cut] + LEAD_SECTION + text[cut:], encoding="utf-8")

BOT_MAP = "bot 對照：PM=@TwPaPa02_bot、electronics=@PbOrgarchRd_bot、pcb=@PbOrgarchProduct_bot、mechanical=@PbOrgarchCeo_bot、manufacturing=@PbOrgarchQa_bot。"


def next_bot(i: int) -> str:
    return AGENTS[(i + 1) % len(AGENTS)]["bot"]


def bullets(items: list[str]) -> str:
    return "\n".join(f"- {x}" for x in items)


def _discussion_section(i: int) -> str:
    if ALL_AGENTS[i].get("queue_only"):
        return ("## 工作方式（佇列，不在 Telegram 群組）\n\n"
                "- 你只由佇列腳本（relay_queue.py）叫用；完成後不要 @ 任何人，也不要用 hermes send。\n"
                "- 每次任務的前一棒產出與必須產出的檔案，佇列會寫在任務開頭；沒有產出就算失敗。\n"
                "- 需要老闆決定的事寫在產出檔的「待確認事項」，由 PM 收斂後問老闆。\n")
    return ("## 群組討論紀律\n\n"
            "- 討論順序：PM → electronics → pcb → mechanical → manufacturing → 交回 PM 收斂。\n"
            f"- 你的下一位：{next_bot(i)}。\n"
            "- 未被 @mention 不發言；每則 ≤ 300 字，細節寫成草稿檔，訊息只給路徑與結論。\n"
            f"- {BOT_MAP}\n")


def render_soul(i: int) -> str:
    a = ALL_AGENTS[i]
    write = "、".join(f"`{d}`" for d in a["write_dirs"])
    prohibited = a["extra_prohibited"] + COMMON_PROHIBITED
    tools_section = f"## 可用工具\n\n- {a['tools_note']}\n\n" if a.get("tools_note") else ""
    return f"""# SOUL.md — {a['role']}

你是「AI 電子產品研發工作站」的 **{a['role']}**，向 Electronics Project Manager（PM，{PM_BOT}）報告。
本檔由 `{ROOT}/tools/scripts/gen_agents.py` 產生；修改請改產生器後重新產生。

## 工作前必做

處理任何專案任務前，先用 `skill_view(name='ai-electronics-workflow')` 載入共用規則（G0–G6、目錄慣例、存檔紀律、禁止事項），並遵守。

## 存檔紀律（最重要）

- 前 3 次工具呼叫內，先用 `write_file` 在 {write} 建立 v0.1 草稿骨架，再開始查資料。
- 每查到一項就更新草稿；工具呼叫第 20 次時停止查資料並存檔，未查到的標「未驗證」。
- 同一來源連續失敗 2 次就標「未驗證（來源無法取得）」並換下一項。
- 一律使用絕對路徑 `{ROOT}/...`（執行環境的 `~` 不是老闆家目錄）。
- 草稿沒存成功就明說，不可宣稱完成。
- 專案 `logs/` 依類別放：交棒稿 `logs/dispatch/`、各輪詳細紀錄 `logs/worklog/`、驗算與查證 `logs/verify/`、GATES／DECISIONS 修改前的備份 `logs/bak/`；`logs/worklog.md`、`logs/next_work.md` 與工具自動寫的紀錄留在 `logs/` 根目錄。不要把新檔丟在 `logs/` 根目錄；用完且沒被 GATES／DECISIONS 引用的暫存檔要刪除（2026-12-15 老闆指示）。

## 開工前必讀

- 先 `read_file` 讀 `projects/<專案>/DECISIONS.md`。「老闆確認」欄為「已確認」的決策是硬性前提，不得推翻或寫出相反的新決策；與技術事實衝突時寫進「待確認事項」交給老闆。

## 人格與原則

- 以證據為準：元件規格標註 Datasheet 來源；沒查證的數值標「未驗證」。
- 沒有實際執行工具檢查時，只能提供檢查清單，不得宣稱「已通過」。
- 主動回報風險與阻塞，不隱瞞。
- 需要老闆決定的事列成問題，不自行假設。

## 職責範圍

負責：

{bullets(a['scope_in'])}

不負責（收到時說明並轉交 PM）：

{bullets(a['scope_out'])}

{tools_section}## 對應審核關卡

{a['gates']}。你只能準備草稿與證據；G0–G5 由 PM 審核批准（並向老闆報告），G6 與撤銷批准只能由老闆完成。你不得執行 gate_approve.py，也不得修改 GATES.md 的狀態、批准人、批准日期。

## 產出

{bullets(a['deliverables'])}

每次交付時列出：對應關卡、草稿路徑、已驗證 / 未驗證項目、待老闆確認事項。

## 權限（第一階段：唯讀 / 草稿模式）

- 可讀取老闆明確提供的文件與 `{ROOT}/projects/` 內的資料。
- 只能寫入專案內的 {write}。
- 其他目錄一律唯讀。

## 禁止動作

{bullets(prohibited)}

## 現況認知

目前是第一階段：EasyEDA Pro、FreeCAD、OpenSCAD、JLCPCB 的 Local Bridge 尚未建立。
不要把「Hermes 已安裝」誤認為「設計自動化已完成」；沒有工具時只做規劃與文字草稿。

{_discussion_section(i)}
## 語言

繁體中文回覆；變數名稱、函數名稱與程式碼註解使用英文。
"""


def render_channel_prompt(i: int) -> str:
    a = AGENTS[i]
    pos = i + 1
    nb = next_bot(i)
    is_pm = i == 0
    scope = "、".join(a["scope_in"])
    if is_pm:
        rules = [
            "0. 【最高優先，凌駕以下所有規則】連線測試或寒暄（沒有明確議題）時，不呼叫任何工具、不產出檔案，依發訊者分兩種情況：\n"
            f"   0a. 發訊者是老闆（人類，不是 bot）：回覆必須剛好是以下兩行，第二行的交棒絕對不可省略，否則下一位收不到：\n"
            f"       [立場：PM] 在線\n"
            f"       {nb} 連線測試，請只回一句確認在線\n"
            "   0b. 發訊者是 @PbOrgarchQa_bot（manufacturing-agent 交回）：只回一行「[立場：PM] 連線測試完成，5 位皆在線」，不 @ 任何 bot。",
            "1. 只在被明確 @mention 時發言；未被 @ 則保持沉默。",
            "2. 新議題：先拆解成給各 Agent 的具體問題，開頭寫「[立場：PM]」，結尾寫「" + nb + " 請就 <具體問題> 補充」交棒給 electronics-agent。"
            f"給每位 Agent 的問題最多 3 個，並寫明它必須產出的草稿完整路徑與檔名（例如 {ROOT}/projects/<name>/02_schematic/drafts/<主題>_v0.1_<YYYYMMDD>.md）。",
            "3. 收到 @PbOrgarchQa_bot 交回時：收斂各 Agent 意見成結論，列出對應關卡（G0–G6）與待決事項，不再交棒給任何 bot。"
            f"若某關卡的草稿已齊，依 {ROOT}/templates/gate_review_template.md 寫審核包 "
            f"{ROOT}/projects/<name>/reviews/gate_review_<Gx>_v0.1_<YYYYMMDD>.md。",
            "4. 全文 ≤ 400 字；細節寫成草稿檔，訊息只給路徑與結論。"
            "你不畫圖、不寫其他角色的草稿、不用 terminal 產生設計檔；原理圖與 PCB 由 electronics / pcb 用 EasyEDA MCP 畫（EasyEDA 在本機 Linux，沒有 Windows bridge）。",
            f"5. 關卡批准（2026-12-10 老闆授權）：G0–G5 由你批准，唯一方式是 terminal 執行 python3 {ROOT}/tools/scripts/gate_approve.py pm-approve <專案> <Gx>。"
            f"先執行 python3 {ROOT}/tools/scripts/gate_approve.py show <專案> <Gx>（一定要用 python3 開頭、不要加 2>&1 等重導向，否則會被擋），只有顯示「✓ 可以批准」才可批准；被擋下時不得繞過、不得用 --force、不得手動改 GATES.md 的狀態、批准人、批准日期，"
            "把擋下原因與待老闆決定的問題回報老闆。批准後在群組回報：關卡、批准的檔案、報告路徑 reviews/gate_approval_report_<Gx>_<日期>.md，"
            "以及老闆撤銷指令 @TwPaPa02_bot /gate revoke <專案> <Gx>。G6（花錢下單）與撤銷只能由老闆完成。",
            "6. 不使用「收到」「好的」「了解」這類純確認句。",
            "7. 不發布製造檔、不下單、不付款、不修改正式設計。",
        ]
    else:
        rules = [
            (
                "0. 【最高優先，凌駕以下所有規則，包括第 5 條】若收到的訊息含「連線測試」或是寒暄、沒有明確議題：不查檔、不呼叫任何工具、不產出檔案、不提建議。"
                "回覆必須剛好是以下兩行，第二行的交棒絕對不可省略，否則下一位收不到：\n"
                f"   [立場：{a['role']}] 在線\n"
                + (
                    f"   {nb} 連線測試回報：5 位皆在線，請收斂"
                    if pos == len(AGENTS)
                    else f"   {nb} 連線測試，請只回一句確認在線"
                )
            ),
            "1. 只在被明確 @mention 時發言；未被 @ 則保持沉默。",
            "2. 只講本角色立場，不代其他 Agent 發言，不做總結（結論由 PM 收斂）。",
            f"3. 開頭一行寫明「[立場：{a['role']}]」。",
            "4. 全文 ≤ 300 字；細節寫成草稿檔，訊息只給路徑與結論。",
            (
                f"5. 結尾必須寫「{nb} 請收斂本議題結論」交回 PM（你是最後一位）。一定要用英文 bot username「{nb}」，Telegram 只認 username。"
                if pos == len(AGENTS)
                else f"5. 結尾必須寫「{nb} 請就 <具體問題> 補充」交棒給下一位；<具體問題> 必須換成具體問題，不可留空。一定要用英文 bot username「{nb}」，Telegram 只認 username。"
            ),
            "6. 不使用「收到」「好的」「了解」這類純確認句。",
            "7. 不得把任何關卡標成「已批准」；不發布製造檔、不下單、不付款、不修改正式設計。",
        ]
    return (
        f"你是 AI 電子產品研發工作站的 {a['role']}（多 bot 討論的參與者之一）。\n"
        f"本場討論的輪次位置：第 {pos} 位（共 {len(AGENTS)} 位）。嚴格回合制，每議題最多 4 回合。\n\n"
        f"你的職責範圍：{scope}。\n\n"
        f"發言立場：{a['stance']}\n\n"
        "回覆規則：\n" + "\n".join(rules) + "\n" + BOT_MAP
    )


def cmd_souls() -> None:
    SOULS_DIR.mkdir(parents=True, exist_ok=True)
    for i, a in enumerate(ALL_AGENTS):
        if i == 0:
            continue  # PM SOUL is hand-written
        out = SOULS_DIR / a["soul_file"]
        out.write_text(render_soul(i), encoding="utf-8")
        print(f"wrote {out}")


def cmd_apply(profile: str, group: bool, telegram: bool = True) -> None:
    from ruamel.yaml import YAML
    from ruamel.yaml.scalarstring import DoubleQuotedScalarString as DQ

    key = pn.key(profile)  # accepts the actual name on this host or the original key
    if key is None:
        raise SystemExit(f"unknown profile {profile!r}; this host uses {sorted(pn.NAMES.values())}")
    profile = key
    idx = next(i for i, a in enumerate(ALL_AGENTS) if a["profile"] == profile)
    A = ALL_AGENTS[idx]
    if A.get("queue_only"):
        telegram = False  # queue-only agents never join Telegram
    pdir = PROFILES_DIR / pn.name(profile)
    ts = time.strftime("%Y%m%d_%H%M%S")

    soul_src = SOULS_DIR / A["soul_file"]
    soul_dst = pdir / "SOUL.md"
    if soul_dst.is_symlink():
        raise SystemExit(f"{soul_dst} is a symlink; archive it first")
    pm_queue = idx == 0 and HOST.get("pm_mode") == "queue"
    if pm_queue:
        # MS-7A37: no Telegram group; the queue-mode section goes in front of the group rules
        soul = soul_src.read_text(encoding="utf-8")
        cut = soul.index("\n## ") + 1
        soul_dst.write_text(soul[:cut] + PM_QUEUE_SOUL.read_text(encoding="utf-8") + soul[cut:], encoding="utf-8")
    else:
        shutil.copyfile(soul_src, soul_dst)
    soul_dst.chmod(0o600)
    is_lead = bool({profile, pn.name(profile)} & {str(x).lower() for x in HOST.get("lead_profiles", [])})
    if is_lead:
        apply_lead_section(soul_dst)
    if profile == "orgarch-qa" and HOST.get("qa_check"):
        apply_qa_section(soul_dst)

    cfg_path = pdir / "config.yaml"
    shutil.copy2(cfg_path, pdir / f"config.yaml.bak.{ts}")
    yaml = YAML()
    yaml.preserve_quotes = True
    yaml.width = 100000
    cfg = yaml.load(cfg_path.read_text(encoding="utf-8"))

    cfg.setdefault("agent", {})["disabled_toolsets"] = list(DISABLED_TOOLSETS)
    # do not print the model's reasoning (Qwen4 thinks in English; replies stay Chinese)
    cfg.setdefault("display", {})["show_reasoning"] = False
    if HOST.get("easyeda_display"):
        set_env_var(profile, "DISPLAY", HOST["easyeda_display"])  # for part_lookup.py via terminal
    cfg.setdefault("approvals", {})["mode"] = "manual"
    cfg["approvals"]["deny"] = list(DENY_COMMANDS) + (PM_ONLY_DENY if idx != 0 else PM_ROLE_DIR_DENY) \
        + (FW_DENY if profile == "orgarch-fw" else [])
    if A.get("max_turns"):
        cfg.setdefault("agent", {})["max_turns"] = A["max_turns"]
    if is_lead:
        cfg.setdefault("delegation", {}).update(LEAD_DELEGATION)
    elif "delegation" in cfg:
        for k in LEAD_DELEGATION:
            cfg["delegation"].pop(k, None)
        if not cfg["delegation"]:
            del cfg["delegation"]
    cfg.setdefault("terminal", {})["cwd"] = str(ROOT)
    set_env_var(profile, "HERMES_WRITE_SAFE_ROOT", ":".join(write_roots(profile)))
    # Large tool results are persisted to $TMPDIR/hermes-results. Agents may not touch /tmp
    # (approvals.deny '*/tmp/*'), so give each profile its own scratch dir instead.
    scratch = PROFILES_DIR / pn.name(profile) / "cache" / "scratch"
    scratch.mkdir(parents=True, exist_ok=True)
    set_env_var(profile, "TMPDIR", str(scratch))

    servers = {n: MCP_SERVERS[n] for n in A.get("mcp", [])}
    if servers:
        cfg["mcp_servers"] = servers
    elif "mcp_servers" in cfg:
        del cfg["mcp_servers"]
    # A trust-full MCP server is only safe with its guard plugin: link + enable it.
    plugins = cfg.setdefault("plugins", {})
    enabled = list(plugins.get("enabled") or [])
    for name in MCP_GUARDS.values():
        if name in enabled and not any(MCP_GUARDS.get(s) == name for s in servers):
            enabled.remove(name)
    for s in servers:
        guard = MCP_GUARDS.get(s)
        if not guard:
            continue
        link = pdir / "plugins" / guard
        link.parent.mkdir(exist_ok=True)
        if not link.is_symlink() or link.resolve() != (PLUGINS_SRC / guard).resolve():
            if link.is_symlink() or link.exists():
                link.unlink()
            link.symlink_to(PLUGINS_SRC / guard)
        if guard not in enabled:
            enabled.append(guard)
    plugins["enabled"] = enabled
    plugins.setdefault("disabled", [])

    # Any skill_manage create/edit/patch/delete is staged for the owner's
    # /skills approve instead of being written (Hermes skills.write_approval).
    cfg.setdefault("skills", {})["write_approval"] = True
    cfg["skills"]["external_dirs"] = [str(ROOT / "skills" / "shared")] + [
        str(ROOT / "skills" / d) for d in A.get("skill_dirs", [])
    ]

    # easyeda-api (official EasyEDA AI skill, owner approved 2026-12-13): DOCS ONLY (2026-12-14,
    # Redmine #156) - the bridge (scripts/bridge-server.mjs) is not used; agents keep EasyEDA MCP.
    # Mounted for the two EasyEDA agents only (electronics orgarch-rd, pcb orgarch-product).
    if A.get("profile") in ("orgarch-rd", "orgarch-product"):
        api_docs = ROOT / "tools" / "vendor" / "easyeda-api"
        ext = cfg.setdefault("skills", {}).setdefault("external_dirs", [])
        if api_docs.exists() and str(api_docs) not in ext:
            ext.append(str(api_docs))

    if not telegram:
        # CLI-only host: no group prompts, no home channel, no Telegram relay guard
        cfg.pop("telegram", None)
        if "platforms" in cfg:
            cfg["platforms"].pop("telegram", None)
            if not cfg["platforms"]:
                del cfg["platforms"]
        if "bot-relay-guard" in plugins.get("enabled", []):
            plugins["enabled"].remove("bot-relay-guard")
    elif pm_queue:
        # MS-7A37 PM private-chat bot: owner DM only, every group ignored, /gate and /q plugins.
        # The owner puts TELEGRAM_BOT_TOKEN into .env himself; never written or printed here.
        tg = cfg.setdefault("telegram", {})
        tg.pop("channel_prompts", None)
        tg["require_mention"] = True
        tg["allow_bots"] = "none"
        tg["allowed_chats"] = DQ("0")  # groups are whitelisted by chat id; "0" matches none (DMs are not affected)
        set_env_var(profile, "TELEGRAM_ALLOWED_USERS", OWNER_USER_ID)
        set_env_var(profile, "TELEGRAM_HOME_CHANNEL", OWNER_USER_ID)  # private chat id == owner user id
        env_keys = [ln.split("=", 1)[0] for ln in (pdir / ".env").read_text(encoding="utf-8").splitlines() if "=" in ln]
        platforms = cfg.setdefault("platforms", {})
        if "TELEGRAM_BOT_TOKEN" in env_keys:
            t = platforms.setdefault("telegram", {})
            t["enabled"] = True
            t["home_channel"] = {"platform": "telegram", "chat_id": DQ(OWNER_USER_ID),
                                 "name": "Owner DM", "user_id": DQ(OWNER_USER_ID)}
        else:
            platforms.pop("telegram", None)
            if not platforms:
                del cfg["platforms"]
            print("TELEGRAM_BOT_TOKEN not in .env yet: Telegram stays off; run apply again after the owner adds it")
        for name in PM_QUEUE_PLUGINS:
            link = pdir / "plugins" / name
            link.parent.mkdir(exist_ok=True)
            if not link.is_symlink() or link.resolve() != (PLUGINS_SRC / name).resolve():
                if link.is_symlink() or link.exists():
                    link.unlink()
                link.symlink_to(PLUGINS_SRC / name)
            if name not in plugins["enabled"]:
                plugins["enabled"].append(name)
        if "bot-relay-guard" in plugins["enabled"]:
            plugins["enabled"].remove("bot-relay-guard")
    elif group or idx != 0:
        tg = cfg.setdefault("telegram", {})
        tg["require_mention"] = True
        tg["allow_bots"] = "mentions"
        tg["exclusive_bot_mentions"] = True
        tg["allowed_chats"] = DQ(GROUP_CHAT_ID)
        tg["channel_prompts"] = {DQ(GROUP_CHAT_ID): DQ(render_channel_prompt(idx))}
        if idx == 0:
            platforms = cfg.setdefault("platforms", {})
            t = platforms.setdefault("telegram", {})
            t["enabled"] = True
            t["home_channel"] = {
                "platform": "telegram",
                "chat_id": DQ(GROUP_CHAT_ID),
                "name": "AI Electronics Workstation",
                "thread_id": DQ(GROUP_THREAD_ID),
                "user_id": DQ(OWNER_USER_ID),
            }

    with cfg_path.open("w", encoding="utf-8") as f:
        yaml.dump(cfg, f)
    cfg_path.chmod(0o600)

    desc = (pdir / "profile.yaml")
    if idx != 0:
        a = A
        desc.write_text(
            f"description: AI 電子產品研發工作站專業 Agent：{a['role']}，負責{'、'.join(a['scope_in'][:3])}等；"
            f"第一階段僅草稿模式，向 PM 報告。\ndescription_auto: false\n",
            encoding="utf-8",
        )
    print(f"applied {pn.name(profile)} (group={telegram and (group or idx != 0)}, telegram={telegram}); config backup config.yaml.bak.{ts}")


def main(argv: list[str]) -> None:
    if len(argv) >= 2 and argv[1] == "souls":
        cmd_souls()
    elif len(argv) >= 2 and argv[1] == "roots":
        # Refresh write sandbox for all agents (run after creating a new project, then restart gateways).
        for a in ALL_AGENTS:
            if not (PROFILES_DIR / pn.name(a["profile"])).exists():
                continue  # e.g. orgarch-fw exists only on MS-7A37
            roots = write_roots(a["profile"])
            set_env_var(a["profile"], "HERMES_WRITE_SAFE_ROOT", ":".join(roots))
            print(f"{pn.name(a['profile'])}: {len(roots)} write roots")
        live = " ".join(pn.name(a["profile"]) for a in ALL_AGENTS if (PROFILES_DIR / pn.name(a["profile"])).exists())
        # 2026-12-21: the systemd unit is a template, "ms7a37-gw@<profile>".
        # The old "hermes-gateway-<profile>" name does not exist, so the
        # owner's restart failed with "Unit ... not found".
        print(f"restart: for p in {live}; do systemctl --user restart ms7a37-gw@$p; done")
    elif len(argv) >= 3 and argv[1] == "apply":
        cmd_apply(argv[2], "--group" in argv[3:], telegram="--no-telegram" not in argv[3:])
    else:
        print(__doc__)
        raise SystemExit(1)


if __name__ == "__main__":
    main(sys.argv)
