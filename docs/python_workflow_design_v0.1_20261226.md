# 多專案 Python + Workflow 架構（設計稿 v0.1，待老闆確認）

日期：2026-12-26　撰寫：Kiro　狀態：**設計稿，尚未實作**
結構圖：`docs/python_workflow_architecture_20261226.png`

## 1. 要解決的問題

這個工作站要服務很多個硬體專案（`projects/<p>/`，新專案從 `projects/PROJECT_TEMPLATE` 建立），但目前的流程是圍繞單一專案 `barcode-scanner-ms7a37` 長出來的，而且每一棒的實際執行都交給 AI。

### 1.1 Python 管流程、AI 做內容，代價都在 AI 那段

| 部分 | 現在由誰做 | 例子 |
|---|---|---|
| 排程、關卡、派工、核准、網頁 | Python | `queue_core.py`、`gate_approve.py`、`web_gui_ms7a37.py` |
| 固定工具 | Python／JS | `sch_draw.py`、`sch_check.py`、`pcb_setup.py`、`bom_check.py`、`tools/easyeda/*.js` |
| 每一棒的執行（選工具、寫 invoke、寫證據 JSON 與報告） | **AI** | hermes 各角色 |
| 驗收、審查 | **AI** | PM、QA |

G3 的實際紀錄：

- G3 跑到第 49 棒，後段多棒的 notes 寫「本棒未重新量測，只改敘述」。
- QA 退回 4 輪，PM 處理紀錄（`qa4_pm_handling`）寫「退回是格式問題不是內容問題」。
- 禁布區覆銅量出 16.06 mm² 與 0.00 mm² 兩個互斥結論，原因是 AI 臨時寫量測程式、混用兩種座標尺度。
- 工作區根目錄累積一百多個一次性 `check_*.py`／`diag_*.py`。

### 1.2 共用程式寫死了單一專案

2026-12-26 盤點（字串 `ms7a37`／`barcode-scanner` 出現次數，含註解）：

| 檔案 | 次數 | 寫死的內容 |
|---|---|---|
| `projects/esp32s3-barcode-scanner/06_test/queue_core.py` | 94 | `ROOT`、角色 profile（`ms7a37-pm/rd/product/ceo/qa/fw`）、派工文字裡的專案路徑與檔名、session id、G3 parity 合格數（45／45、37／37）、PM API 金鑰檔路徑 |
| `tools/scripts/gen_agents.py` | 18 | profile 名稱 |
| `projects/esp32s3-barcode-scanner/06_test/archive_queue_move.py` | 14 | 專案名、佇列路徑 |
| `projects/esp32s3-barcode-scanner/06_test/web_gui_ms7a37.py` | 10 | 檔名本身、專案名 |
| `tools/scripts/relay_queue.py`、`build_parts_evidence.py` | 各 8 | 專案名 |
| `tools/scripts/gate_approve.py` | 6 | 角色 profile |
| 其他 8 支工具 | 1–3 | 路徑、預設值 |

另外，共用引擎本身放在**某個專案的** `06_test/` 底下（`projects/esp32s3-barcode-scanner/06_test/`）。

## 2. 原則

| # | 原則 | 理由 |
|---|---|---|
| P1 | **三層分離**：共用引擎／關卡模板／專案設定 | 新專案只寫設定，不改程式 |
| P2 | 共用程式**不得出現專案名、料號、尺寸、EasyEDA 路徑、session id、合格數** | 多專案前提（`.kiro/steering/multi-project.md`） |
| P3 | 每一步標明類型 `python`／`ai`／`owner`；**能用固定程式做的就不交給 AI** | 數字由工具產生，AI 不轉寫，就不會為了改敘述多跑棒數 |
| P4 | AI 步驟只做**判斷**，輸入是 python 步驟產出的證據，輸出要經 python 步驟檢查格式 | QA 不必再為格式退回 |
| P5 | 某專案的教訓要寫成**通用規則或通用工具**，再進模板 | 不把一次性數值變成通用規則 |
| P6 | **逐關遷移、新舊並行**；正在跑的專案（ms7a37 的 G5／G6、變更單）不受影響 | 降低風險 |
| P7 | 沿用既有的核准、變更單、DECISIONS 機制，不另造 | 已經過驗證 |

## 3. 三層架構

```
tools/workflow/                     ← 第 1 層：共用引擎（不含任何專案資訊）
  engine.py        排程、步驟執行、重試、逾時、狀態
  steps/           python 步驟（每個是固定工具的包裝）
  ai_step.py       ai 步驟：組 prompt、派給角色、收產出
  owner_step.py    owner 步驟：網頁核准、裁示
  checks.py        通用檢查（檔案存在、JSON 欄位、數值相等、格式）
  web/             網頁（多專案：先選專案再看關卡）

tools/workflow/gates/               ← 第 2 層：關卡模板（所有專案共用）
  G0.yaml … G6.yaml  每關的步驟清單、交付物、檢查規則；數值用 {{變數}} 引用專案設定

projects/<p>/workflow.json          ← 第 3 層：專案設定（每個專案一份）
  角色對應、EasyEDA 專案、板框與禁布區 spec 路徑、合格數、要覆寫的步驟
```

`projects/PROJECT_TEMPLATE/workflow.json` 提供空白範本，新專案複製後填值。

### 3.1 步驟格式（模板裡的一步）

```yaml
- key: g3_parity
  type: python                 # python | ai | owner
  label: PCB 匯入與 parity
  run: pcb_parity              # tools/workflow/steps/pcb_parity.py
  args:
    netlist: "{{project.netlist_g2}}"
  produces: 03_pcb/drafts/pcb_parity_v{{ver}}_{{date}}.json
  checks:
    - json_eq: {parts_ok: "{{project.parts_count}}", nets_ok: "{{project.nets_count}}"}
    - json_empty: [refs_only_in_netlist, refs_only_in_pcb, net_problems]
  timeout: 600
  on_fail: stop                # stop | retry(n) | ask_owner
```

```yaml
- key: g3_review_summary
  type: ai
  role: pcb                    # 角色名，不是 profile 名；由專案設定對應到 profile
  inputs: [g3_parity, g3_drc, g3_keepout_pour, g3_rf_power]
  produces: 03_pcb/drafts/pcb_review_v{{ver}}_{{date}}.md
  prompt: gates/prompts/g3_review_summary.md
  checks:
    - md_sections: [摘要, 未解項, 證據清單]
    - cites_inputs: true       # 報告中的數字必須等於輸入證據檔的數字
```

### 3.2 專案設定（`projects/<p>/workflow.json`）

```json
{
  "project": "<p>",
  "roles": {"pm": "<p>-pm", "rd": "<p>-rd", "pcb": "<p>-product",
            "me": "<p>-ceo", "qa": "<p>-qa", "fw": "<p>-fw"},
  "easyeda": {"project_dir": "...", "pcb_uuid": "..."},
  "specs": {"outline": "03_pcb/drafts/pcb_outline_v0.1_<date>.json"},
  "netlist_g2": "02_schematic/drafts/design_netlist_g2_v<ver>_<date>.json",
  "expect": {"parts_count": 0, "nets_count": 0},
  "overrides": {"G3": {"skip": [], "extra": []}}
}
```

session id **不寫進設定**，由 python 步驟執行時以 `session.list` 對專案名查出。

## 4. 每一關的步驟分類（初稿）

| 關卡 | python（固定、可重跑） | ai（需要判斷） | owner |
|---|---|---|---|
| G0 | 規格書格式與必填欄檢查 | 需求整理成規格書 | 批准 |
| G1 | `module_lib.py parts`／`part_lookup.py` 查料、BOM v1 產生與 `bom_check.py` | 選料、電路分塊 | 批准 |
| G2 | 依 spec `sch_draw.py` 畫圖、`sch_check.py` ERC、`netlist_diff.py`、PNG 匯出、BOM 累加 | 寫各頁 spec（拓撲）、ERC 結果判讀 | 批准 |
| G3 | 匯入與 parity、`outline`、`place_check`、DRC、**禁布區覆銅量測（新通用工具）**、RF／Power 量測、BOM 累加 | 擺件決策、RF／電源審查摘要 | 批准 |
| G4 | `scad_render.py`、`freecad_check.py` 干涉與尺寸、BOM 累加 | 外殼設計、公差判斷 | 批准 |
| G5 | BOM／CPL／Gerber／STL 一致性檢查、DFM 檢查 | 差異判讀 | 批准 |
| G6 | 報價表格整理 | — | 批准、下單（老闆自己做） |

每一關最後都有一個 python 步驟「審核包組裝」：收齊證據、產審核報告骨架、跑格式檢查；QA 的 ai 步驟只審內容。

## 5. 遷移計畫

| 階段 | 內容 | 驗收 |
|---|---|---|
| S0 盤點 | 列出所有寫死專案的位置（行號、類別），產出 `logs/verify/hardcode_inventory.json` | 清單經老闆確認 |
| S1 搬引擎 | `queue_core.py`、`web_gui_ms7a37.py` 等移到 `tools/workflow/`；舊路徑留轉接（import 轉發），cron／watchdog 路徑同步改 | 既有 pytest 結果不變（現為 395 pass／9 既有失敗）；8766 網頁正常 |
| S2 抽設定 | 角色對應、ROOT、專案路徑、合格數移到 `projects/<p>/workflow.json`；ms7a37 寫一份 | 共用程式 `grep ms7a37` = 0（測試與註解除外） |
| S3 試點 | G3 量測段改 python 步驟：parity、DRC、place_check、禁布區覆銅量測、RF／Power 量測；ai 只寫審查摘要 | 在沙盒專案跑通；比較棒數與 QA 退回次數 |
| S4 推廣 | G2、G4 依同樣方式改；G5 依需要 | 每關在沙盒專案跑通 |
| S5 第二專案 | 從 `PROJECT_TEMPLATE` 建一個新專案，只填 `workflow.json`，跑 G0–G2 | 全程不改共用程式 |

### 5.1 相容與安全

- 遷移期間**不碰真實關卡與核准**；測試一律用沙盒專案（`projects/_sandbox_*`）。
- ms7a37 目前的 G5／G6 與變更單照舊跑；切換到新引擎由老闆決定時間點。
- 每階段開始前備份（`backups/`），每階段一筆 commit。
- 派工文字裡現有的 ms7a37 專屬說明（例如 G3 各棒的「本棒範圍限制」）不搬進模板；確認仍有用的整理成通用規則，其餘留在該專案的歷史紀錄。

## 6. 考慮過但不採用

| 方案 | 不採用的理由 |
|---|---|
| 換成外部 workflow 引擎（Prefect、Temporal、Airflow、n8n） | 要重接關卡、核准、變更單、網頁，多一套服務要維護；核心問題是「步驟交給誰做」，換引擎解決不了 |
| 每個專案複製一份 `queue_core.py` | 修一個錯要改 N 份，正是現在的問題放大 |
| 全部改成 python、不用 AI | 選料、拓撲、擺件、審查需要判斷，固定程式做不到 |

## 7. 待老闆決定

1. **角色 profile**：每個專案各自一組 hermes profile（`<p>-pm`…），還是所有專案共用一組角色、以專案參數區分？
2. **網頁**：一個網頁切換多專案，還是每個專案一個網頁？
3. **模板格式**：YAML（好讀；本機已有 PyYAML）還是 JSON（現有程式都用 JSON）？
4. **試點範圍**：S3 只做 G3 量測段，還是 G2 一起？
5. 根目錄那批一次性腳本：遷移前先移到 `backups/`（不刪），可以嗎？
