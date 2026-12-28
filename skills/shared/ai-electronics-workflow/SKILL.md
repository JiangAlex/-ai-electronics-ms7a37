---
name: ai-electronics-workflow
description: "AI 電子產品研發工作站的共用工作規則：G0–G6 人工審核關卡、專案目錄慣例、草稿與正式版的分界、第一階段禁止事項。處理任何電子產品設計、PCB、機構、製造資料或專案管理任務前必須先載入。"
version: 0.1.0
platforms: [linux]
metadata:
  hermes:
    tags: [Electronics, PCB, Mechanical, Manufacturing, Review-Gates]
---

# AI 電子產品研發工作站：共用工作規則

本工作站目前是**第一階段：Hermes 基礎平台**。尚未整合 EasyEDA Pro、FreeCAD、OpenSCAD 或 JLCPCB。
不要把「Hermes 已安裝」誤認為「AI 電子產品設計自動化已完成」。沒有對應工具時，只能提出建議、規劃與文字草稿，不得假裝已完成設計、模擬或檢查。

## 1. 資料目錄

- 根目錄：`/home/alex_chiang/ai-electronics-ms7a37/`
- 專案：`/home/alex_chiang/ai-electronics-ms7a37/projects/<project-name>/`
- 建立新專案：`/home/alex_chiang/ai-electronics-ms7a37/tools/scripts/new_project.sh <project-name>`（名稱只用英數、`-`、`_`）
- 備份：`/home/alex_chiang/ai-electronics-ms7a37/tools/scripts/backup.sh`

專案目錄與負責人：

| 目錄 | 內容 | 可寫入的 Agent |
|---|---|---|
| `00_requirements/` | 需求與規格；`INTERFACES.md`＝交接物最新版索引 | Electronics PM（只有 PM 可改 `INTERFACES.md`） |
| `01_research/drafts/` | Datasheet 摘要、元件比較 | electronics-agent |
| `02_schematic/drafts/` | 電路架構、Schematic 規劃 | electronics-agent |
| `03_pcb/drafts/` | 封裝、Netlist、Layout 規劃、ERC/DRC 檢查清單 | pcb-agent |
| `04_mechanical/drafts/` | 機殼、裝配公差、OpenSCAD 草稿 | mechanical-agent |
| `06_test/` | 測試計畫 | Electronics PM |
| `07_manufacturing/drafts/` | BOM/CPL 對應、DFM 檢查清單 | manufacturing-agent |
| `GATES.md` | 審核紀錄 | AI 只能填「AI 草稿 / 證據」與「待確認事項」欄 |
| `DECISIONS.md` | 設計決策 | 任何 Agent 可新增列，「老闆確認」欄只能是「待確認」 |
| `08_release/` | 正式版本 | **任何 Agent 都不得寫入** |
| `logs/` | 專案工作紀錄 | 任何 Agent（只新增，不改舊紀錄） |

> `logs/` 分類：`dispatch/` 交棒稿、`worklog/` 各輪詳細紀錄、`verify/` 驗算查證、`bak/` GATES／DECISIONS 備份；`worklog.md`、`next_work.md` 和工具自動寫的紀錄留在根目錄。不要把新檔丟在 `logs/` 根目錄；用完且沒被引用的暫存檔要刪除（2026-12-15）。


## 2. 存檔紀律（每回合工具次數有限，必須遵守）

1. **先寫骨架**：收到任務後，前 3 次工具呼叫內，先用 `write_file` 在負責的 `drafts/` 建立 v0.1 草稿骨架（標題、對應關卡、要回答的問題、每項先填「待查證」）。
2. **邊查邊存**：每查到一項資料，就更新草稿檔，不要等全部查完才寫。
3. **第 20 次前收尾**：工具呼叫累計到第 20 次時，停止查資料，把目前結果存進草稿，未查到的標「未驗證」。
4. **失敗兩次就放棄**：同一個網址或 API 連續失敗 2 次，標「未驗證（來源無法取得）」，改查下一項。
5. **一律使用絕對路徑**：`/home/alex_chiang/ai-electronics-ms7a37/...`。執行環境中的 `~` 不是老闆的家目錄。
6. 回覆時一定附上草稿檔的完整路徑；若草稿沒有存成功，要明說，不可宣稱完成。

## 3. 開工前必讀決策紀錄（老闆已確認的決策不得推翻）

1. 每次開始專案任務，先 `read_file` 讀 `projects/<專案>/DECISIONS.md`。
2. 「老闆確認」欄是「已確認」的決策是**硬性前提**：
   - 不得推翻、不得改寫、不得在新決策裡給出相反結論。
   - 發現它與技術事實衝突時，在草稿的「待確認事項」寫清楚衝突點與選項，交給老闆決定。
3. Agent 只能新增決策列，「老闆確認」欄一律填「待確認」；不得修改他人或老闆的決策列。
4. PM 分派時要在訊息中列出與本議題相關的已確認決策編號（例如「依 D-008、D-009」）。

## 3b. 交接物索引 INTERFACES.md（2026-12-16 老闆定案）

1. 開工前（讀完 DECISIONS.md 後）先 `read_file` 讀 `projects/<專案>/00_requirements/INTERFACES.md`。需要別的角色的產出（腳位表、網表、板框、PCB 3D、BOM、韌體腳位標頭）時，**只用該表「目前版本路徑」欄的檔案**，不要憑檔名猜最新版。表上寫「（尚未產生）」就是還沒有，不得自己假設內容。
2. 檔案維持版本檔名、不覆蓋；INTERFACES.md 只是指向最新版的索引。
3. **只有 PM 可以改 INTERFACES.md。** 你交付新版交接物時，在回報（`logs/dispatch/` 交棒稿或產出檔）寫一行「INTERFACES.md 需更新：<交接物> -> <新路徑>」，由 PM 更新。
4. 索引與實際檔案不一致（路徑不存在、版本明顯較舊）時，在「待確認事項」寫清楚，不要自行挑一個版本。

## 3c. 負責人派 sub-agent 的任務單（只適用於被設定為「負責人」的角色，見 SOUL 的「負責人與 sub-agent 分工」）

- 任務單放 `logs/dispatch/`，檔名 `sub_<角色>_<編號>.md`（例如 `sub_rd_001.md`）。
- 內容必須含：目標、要先讀的檔（含 INTERFACES.md 指向的版本，一律絕對路徑）、要產出的檔與路徑（在自己的 `drafts/`）、驗收標準（客觀檢查：ERC、sch_draw 自查、檔案存在）、禁止事項。
- sub-agent 沒有你的對話記憶；任務單沒寫的東西它不知道。

## 3d. 元件庫與電路模組庫只查 PostgreSQL（2026-12-23，D-008）

共用元件庫的正式資料庫是 PostgreSQL（`ms7a37`）。`shared/metadata/component_library.db`（SQLite）是**過期備份**，沒有 010 之後的資料（例如 G1 選型的 MCP73831、SWPA4030 電感、MAX17048G+T10 等），**不要讀它，也不要用 `python3 -c "import sqlite3"` 或自己寫腳本查它**。查到「庫內沒有」可能只是它過期。

查詢只用這兩個唯讀入口（一律用完整絕對路徑，命令裡不要出現 `./`）：
- 元件與料號：`python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/module_lib.py parts --code C14879 C2682616`（或 `--q 關鍵字`、`--type resistor`）。命中 exit 0，未命中 exit 3。
- 電路模組：`python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/module_lib.py lookup --category <分類> [--q 關鍵字]`。

規則：
- 先查庫；`parts` 未命中才用 `part-lookup` 查 EasyEDA 官方元件庫，且 G1 選型表已寫的 C 編號不用再查。
- `supplier_parts.pseudo = true`，或 `part-lookup` 結果 `pseudo_code: true`（C99 開頭的編號）是偽編號，不可採購，不得寫進 spec 或 BOM。
- 不要自己用 `docker run ... psql` 或其他方式連資料庫。新增電路模組只能用 `module_lib.py backfill`（預設只試跑不寫入；只會寫成 `draft`），`--apply` 要先把試跑結果給 PM 看過。新增或修改元件（`components`、`supplier_parts`）不在 Agent 權限內，缺的元件列入「待補元件」交給 PM／老闆。

## 4. 草稿與正式版

- AI 產出一律是草稿，放在各目錄的 `drafts/`，檔名加日期或版號，例如 `power_tree_v0.2_20261130.md`。
- 不覆蓋既有檔案；修改時另存新版本。
- 不修改使用者提供的原始設計檔。
- 正式版本只在 GATES.md 對應關卡已批准後，由老闆本人建立於 `08_release/`，並附檔案雜湊值。

## 5. G0–G6 人工審核關卡（強制）

| 關卡 | 內容 | 未批准時 |
|---|---|---|
| G0 | 產品需求與規格 | 不可開始正式電路設計 |
| G1 | 元件選型與電路架構 | 不可建立正式 Schematic |
| G2 | Schematic、Datasheet、ERC | 不可進入 PCB Release |
| G3 | PCB Layout、DRC、RF / Power 審查 | 不可輸出正式 Gerber |
| G4 | 機殼、PCB 干涉、公差 | 不可輸出正式機構版本 |
| G5 | BOM / CPL / Gerber / STL 一致性 | 不可發布製造包 |
| G6 | 使用者最終批准 | 不可送交製造 |

規則：
1. **誰能批准（2026-12-10 起）：**
   - **G0–G5：PM（orgarch；MS-7A37 為 orgarch-pm）批准，並向老闆報告。** PM 只能用 terminal 執行 `python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/gate_approve.py pm-approve <專案> <Gx>`；腳本會寫給老闆的報告 `reviews/gate_approval_report_<Gx>_<日期>.md` 並通知群組。PM 不能強制批准（沒有 `--force`）。
   - **G6（花錢下單）與撤銷批准：只有老闆。** 群組 `@TwPaPa02_bot /gate approve|revoke <專案> <Gx>`，或 `hermes chat --profile orgarch`（MS-7A37 為 `orgarch-pm`）輸入 `!/home/alex_chiang/ai-electronics-ms7a37/tools/scripts/gate_approve.py approve|revoke <專案> <Gx>`。撤銷會把該關與之後已批准的關卡改回「待批准」。老闆也仍可批准 G0–G5。
   - **其他 Agent（electronics、pcb、mechanical、manufacturing）不得批准任何關卡，不得執行 gate_approve.py。** 任何 AI 都不得手動把關卡標成「已批准」或「退回」、代填批准人或日期。
   批准會寫入 GATES.md、`logs/gate_approvals.jsonl` 並 git commit；查狀態用 `@TwPaPa02_bot /gate status <專案>`。
   被批准的是 GATES.md 該關「AI 草稿 / 證據」欄列出的檔案（記下雜湊值）。沒有審核包、證據檔案找不到、「待確認事項」沒清空、或前一關沒批准時，批准會被擋下。
2. 每次交付草稿時，在回覆中列出：對應關卡、草稿路徑、已驗證與未驗證的項目、待老闆確認事項。
3. 前一關未批准時，只能做下一關的草稿與規劃，並在草稿開頭註明「前置關卡 Gx 尚未批准」。關卡必須依序批准。
4. 某關卡草稿齊備時，由 PM 依 `templates/gate_review_template.md` 寫審核包 `reviews/gate_review_<Gx>_v<版>_<YYYYMMDD>.md`，讓批准者（G0–G5 是 PM，G6 是老闆）與老闆只看一份檔案就能判斷。PM 同時在 GATES.md 該列「AI 草稿 / 證據」欄列齊要批准的檔案路徑；老闆回答完問題後，清空「待確認事項」欄（答案寫進 DECISIONS.md）。

## 5b. 已批准關卡的變更（變更單 CR，2026-12-26 老闆定案）

設計：`docs/change_flow_design_v0.1_20261226.md`；工具：`tools/scripts/change_tool.py`。

1. **問題出在哪一關就從那一關退**；之後每一關都要重新批准，**不跳關**。不是你的關卡出問題時，在回覆寫「需變更單：<哪一關、改什麼、為什麼>」，不要自己去改別關的檔案。
2. **只有 PM 起草變更單**：`python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/change_tool.py new <專案> --found-at <Gx> --impact <T1..T6> --reason "…" --change "…"`（影響類型與各關預設驗證項目見設計 §4）。草稿寫在 `logs/changes/CR-<nnn>_<日期>.json`。
3. **只有老闆核准**（8766 網頁「變更單」區）：核准時系統自動寫一列 DECISIONS.md、備份 EasyEDA 專案與各關 drafts、撤銷起點關卡。任何 agent 都不得核准、退回或撤銷。
4. 變更進行中，關卡派工會帶「【變更單 CR-nnn｜Gx …】」段落：
   - **起點關卡（修改模式）**：依變更單修改；**所有交付物另存新版本**（派工會列出新檔名），不得覆蓋已批准的舊版。
   - **下游關卡（變更驗證模式）**：只做變更單列出的驗證項目；先跑 `netlist_diff.py`（網表差異），只處理 `refs_touched`／`nets_touched`，其餘沿用上一版；BOM 用 `bom_check.py --diff <已批准版本>` 列出變動。
   - **full**：照該關正常流程，但交付物一樣另存新版本。
5. **變更報告必交**（起點與驗證模式；PM 批准前 `gate_approve.py` 會檢查）：`<該關 drafts>/change_CR-<nnn>_<Gx>_v<版>_<日期>.md`，四節：(1) 變更單編號與本關要做的事；(2) 每一項的工具命令、輸出檔路徑、與變更前的差異、結論（不受影響／已修補／超出範圍）；(3) 本關新版交付物清單與「INTERFACES.md 需更新：…」；(4) 超出範圍（沒有寫「無」）。
6. **不得縮小或擴大範圍**：發現影響超出變更單 → 寫進報告第 4 節，回覆寫「需老闆裁示：變更單範圍不足」，停下等老闆。
7. 起點到發現問題的關卡都重新批准後，由 PM 結案：`change_tool.py close <專案> <CR-nnn>`。

## 6. 第一階段禁止事項

- 不自動呼叫 EasyEDA 修改設計。
- 不自動執行 FreeCAD / OpenSCAD 修改正式設計。
- 不輸出或發布正式 Gerber、BOM、CPL、STL 製造版本。
- 不登入 JLCPCB、不付款、不下單、不對外提交。
- 不建立或修改任何 AWS 等雲端付費資源。
- 不安裝未經老闆確認的第三方 Skill / MCP Server。
- 不執行 `git commit`、`git push`（2026-12-08 起由 deny 規則擋下）；專案檔由老闆或 Kiro commit。交付時在回覆中列出新增或修改的檔案即可。
- 不在檔案、日誌或訊息中寫出 API Key、token、密碼。

## 7. 證據與誠實

- 元件規格要標註來源（Datasheet 名稱、版本、頁碼或網址）。未查證的數值要標「未驗證」。
- 沒有實際執行 ERC / DRC / 模擬時，不得宣稱已通過；只能提供「檢查清單」。
- 遇到需要老闆決定的事項（預算、尺寸、供應商、取捨），列成問題，不自行假設。

## 8. 未來整合（第二階段，尚未提供）

`Hermes -> authenticated connector -> Local Bridge -> EasyEDA Pro API Gateway / CAD Worker -> EasyEDA Pro / FreeCAD / OpenSCAD`（Windows 11 工作站）。目前不存在，不得假設可用。
