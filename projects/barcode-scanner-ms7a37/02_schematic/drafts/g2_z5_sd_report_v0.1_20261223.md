# G2 原理圖報告：Z5_SD（microSD 卡座頁）v0.1

- **專案**：barcode-scanner-ms7a37（條碼掃描器，ESP32-S3-WROOM-1-N16R8）
- **關卡**：G2（Schematic / Datasheet / ERC）— **草稿階段，前置 G1 已批准**
- **對應關卡**：本棒交付 Z5_SD 頁草稿；未執行任何 gate_approve，未修改 GATES.md／DECISIONS.md
- **日期**：2026-12-24
- **產製**：electronics-agent（ms7a37-rd）

---

## 1. 專案與檔案路徑

| 項目 | 路徑 |
|---|---|
| 專案根目錄 | `/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37` |
| EasyEDA 專案 | `/home/alex_chiang/Documents/EasyEDA-Pro/projects/barcode-scanner-ms7a37-g2-draft` |
| 原理圖頁 | Z5_SD，**pageUuid `60ac0ad7f39f5316`** |
| EasyEDA session | `657f7ca9-e50c-4337-923a-ea0ad51e76e8`（EasyEDA Pro v4.1.118） |
| spec | `projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_z5_sd_spec_v0.1_20261223.json` |
| result | `projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_z5_sd_spec_v0.1_20261223.result.json` |
| 圖面證據 PNG | `projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_z5_sd_spec_v0.1_20261223.png`（144 023 bytes，來自原廠 `sch_export_png.py`，非內建 canvas 截圖） |
| 全腳讀回 | `projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_readback_all_pins_z5_v0.1_20261223.md` |
| 料號查證輸出 | `projects/barcode-scanner-ms7a37/02_schematic/drafts/part_lookup_z5z6_output.txt` |
| 本報告 | `projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_z5_sd_report_v0.1_20261223.md` |
| 畫圖用網表 | `projects/barcode-scanner-ms7a37/02_schematic/drafts/design_netlist_g2_v0.2_20261223.json`（**PROPOSED**，見 §7 #1） |
| 派工主規格 | `projects/barcode-scanner-ms7a37/logs/dispatch/g2_parts_by_page_v0.1_20261223.md` 第 4 節 |
| G1 選型 | `projects/barcode-scanner-ms7a37/01_research/drafts/g1_part_selection_v0.1_20261221.md` |

## 2. 元件清單與料號（每個 C 編號的查詢方式與日期）

| 位號 | 料號 | MPN | 廠商 | 封裝 | 值 | Tier | 查詢方式／日期 |
|---|---|---|---|---|---|---|---|
| J3 | **C2680620** | 693071010811 | Würth（伍尔特） | SMD（拔插式 MicroSD 卡座） | — | A | `part_lookup.py lcsc`（EasyEDA 官方系統庫）／2026-12-24；`module_lib.py parts --code` 命中（source_tier A、mpn_confidence confirmed） |
| R11 | **C98220** | RC0603FR-0710KL | Yageo（国巨） | 0603 | 10 kΩ ±1 % 100 mW | A（電阻本體）／值為 Tier C | `part_lookup.py lcsc`／2026-12-24；`module_lib.py` 未命中（exit 3），非模組庫問題 |
| R12 | **C98220** | RC0603FR-0710KL | Yageo（国巨） | 0603 | 10 kΩ ±1 % 100 mW | A（電阻本體）／值為 Tier C | 同上 |

- 原始輸出全文：`part_lookup_z5z6_output.txt`。
- **R11／R12 之 10 kΩ 值是 G1 沒有寫的 Tier C 慣例值**（G1 只指定了「SD_D3 上拉」「SD_DET 上拉」，未給數值）。**未經任何 datasheet 計算依據**。
- 電阻庫資料（`RC0603FR-0710KL`）：±1 %、100 mW、75 V max、±100 ppm/°C、−55～+155 °C。

## 3. 畫圖流程（逐頁落盤）

1. `write_file` 寫 spec → `g2_z5_sd_spec_v0.1_20261223.json`
2. `sch_draw.py --page 60ac0ad7f39f5316 --pins C2680620 C98220` → 腳位實查（exit 0）
3. `sch_draw.py --netlist design_netlist_g2_v0.2_20261223.json g2_z5_sd_spec_v0.1_20261223.json` → **exit 0，problems 空**
4. `sch_export_png.py --project barcode-scanner-ms7a37 --page Z5_SD --width 1200` → 原廠匯出 PNG，再 `cp` 覆蓋指定檔名
5. `easyeda_pro_call`（path=`invoke`，codeFile=`tools/easyeda/check.js`）讀 `sch_Netlist.getNetlist` + `sch_Drc.check` → 讀回原文寫入 `g2_readback_all_pins_z5_v0.1_20261223.md`

### 3.1 sch_draw 回傳（result.json 原文摘要）

```json
{"ok": true, "persist": "ok", "consistent": "ok",
 "parts": ["J3", "R11", "R12"], "nets": 7, "wires": 16,
 "power_symbols": 2, "ground_symbols": 2, "labels": 5,
 "label_fallback": [], "problems": [], "pins_not_in_spec": [],
 "region": [570, 2920, 960, 3280], "polarity": []}
```

- `problems`＝**空陣列**，`pins_not_in_spec`＝**空陣列**（圖上所有腳都在 spec 內）。
- `consistent`＝"ok"。

## 4. 腳位對照結論

### 4.1 J3（C2680620）腳位 — **推定，未驗證**

- **EasyEDA 官方符號實查**：C2680620 之符號**只有 10 腳**（腳號 1～10），腳名在符號內為**數字**（1…10），沒有 microSD 標準腳名。腳 1、8 為無接腳。
- **官方元件庫對 C2680620 之描述只有**：`Card Connection Mode: Push-Pull`、`Card Type: MicroSD Card (TF Card)`、`Height Above Board: 1.98 mm`、`Operating Temperature: -25 ℃ ~ +85 ℃`、封裝 `SMD`。**沒有腳數欄位、沒有腳位定義**。
- **原廠 datasheet**：`https://www.we-online.com/components/products/datasheet/693071010811.pdf` — **取用回 Access Denied，未取得（未驗證）**。
- **結論：設計網表之 J3 腳位（2=SD_D3、3=SD_CMD、4=SYS_3V3、5=SD_CLK、6=GND、7=SD_D0、9=SD_DET、10=GND，1/8 nc）係依 microSD 標準接腳順序之推定，未經原廠腳位圖驗證。**
  - 對應關係（推定）：腳 1 = 卡片插入偵測/DET 候選、2 = DAT3/CD-DAT3、3 = CMD、4 = VDD、5 = CLK、6 = VSS、7 = DAT0、8 = DAT1、9 = 卡片偵測開關、10 = 殼體/接地。
  - 替代料 C7498123（LX XDTP-1001-098）之 EasyEDA 符號腳名可對應 microSD 標準：DAT2/CD-DAT3、CMD、VDD、CLK、VSS、DAT0、DAT1、SWITCH、SHELL → 與 C2680620 之 10 腳數一致（此為**符號層級**佐證，非原廠腳位圖驗證）。
- **矛盾未解**：C7498123 庫參數寫 `Additional Card Detection Pins: No`，但其符號含 SWITCH 腳；而 C2680620 庫參數無此欄位。**本設計 J3-9 已接 SD_DET（卡片偵測）**，是否實體具偵測腳**未驗證**。
- **不得臆造卡座腳位功能** → 本報告只列「推定」與「未驗證」，未對任何腳位下功能性定義。

### 4.2 R11／R12

- R11：pin1 = SYS_3V3、pin2 = SD_D3 → SD_D3 上拉。
- R12：pin1 = SYS_3V3、pin2 = SD_DET → SD_DET 上拉。
- 電阻符號實查：C98220 為 2 腳（pin1 dx −20、pin2 dx +20，rot 0；rot 90 時 pin1 朝上、pin2 朝下）。

## 5. 全腳讀回結果（詳見 `g2_readback_all_pins_z5_v0.1_20261223.md`）

| 位號-腳 | 讀回網路 | 網表 | 判定 |
|---|---|---|---|
| J3-1 | （空） | nc | 一致 |
| J3-2 | SD_D3 | SD_D3 | 一致 |
| J3-3 | SD_CMD | SD_CMD | 一致 |
| J3-4 | SYS_3V3 | SYS_3V3 | 一致 |
| J3-5 | SD_CLK | SD_CLK | 一致 |
| J3-6 | GND | GND | 一致 |
| J3-7 | SD_D0 | SD_D0 | 一致 |
| J3-8 | （空） | nc | 一致 |
| J3-9 | SD_DET | SD_DET | 一致 |
| J3-10 | GND | GND | 一致 |
| R11-1 | SYS_3V3 | SYS_3V3 | 一致 |
| R11-2 | SD_D3 | SD_D3 | 一致 |
| R12-1 | SYS_3V3 | SYS_3V3 | 一致 |
| R12-2 | SD_DET | SD_DET | 一致 |

**Z5_SD 頁 14 支實體腳位全部一致，0 支不一致。**

ERC（`sch_Drc.check`）：`ercPass: true`、`shorted: 0`、`ercCount: 147`（全為 warning）。與本頁相關者為 8 筆 `OBJECTOUTSIDESHEET`（J3、SD_D3、SD_CLK、SD_D0、SD_CMD、SYS_3V3、GND ×2）——**屬圖框尺寸問題，非接線錯誤**（Z1～Z6 全頁同一現象）。無 error 級項目。

## 6. 未驗證清單

1. **J3 腳數與腳位功能未經原廠文件驗證**（datasheet Access Denied；官方庫只有封裝資訊）。網表腳位為**推定**。
2. **J3 是否具卡片偵測腳未確認**（C7498123 庫參數 `Additional Card Detection Pins: No` 與其符號之 SWITCH 腳互相矛盾）。
3. **R11／R12 之 10 kΩ 值無計算依據**（Tier C 慣例值，G1 未寫值）。
4. **圖框尺寸**：全專案元件皆被 ERC 判 `OBJECTOUTSIDESHEET`，正式 G2 審查前需處理。
5. **SD_D3 上拉電阻是否需要**：microSD 規範中 DAT3 之上拉（card detect pull-up）通常由**卡端**提供，主機端上拉並非常規需求；本設計 R11 上拉 10 kΩ 之必要性**未經規範原文驗證**（Tier C 慣例）。
6. **視覺複核**：曾以 vision 檢視 PNG，讀出的 R12 接線與網表不符（誤讀為分壓）；**以 `sch_Netlist.getNetlist` 原文為準**，vision 結果不採信。

## 7. 流程要求與變更說明

### 7.1 「Z2 以後每頁畫圖前先寫 IC 腳位對照 datasheet 典型電路」

**本棒對 Z5_SD 之適用性判讀**：Z5_SD 頁**無 IC**，僅一個被動式連接器（J3 卡座）＋ 2 顆電阻，故無「IC 腳位對照 datasheet 典型電路」可寫。
**已改以等效方式完成**：於畫圖前實查 C2680620 之 EasyEDA 官方符號（腳號 1～10）與 microSD 標準接腳之對應（見 §4.1），並於畫圖前先寫 spec（含推定註記）。
Z6_USBC_Charge 頁因含 IC（U2 MCP73831），**已依此要求另寫 IC 腳位對照文件**：`g2_u2_j4_datasheet_pin_check_v0.1_20261223.md`（U2 逐腳對照 DS21984A、典型應用電路 §6.1、PROG 公式、STAT 特性、CIN/COUT 值）。

### 7.2 使用 PROPOSED 網表 v0.2 畫圖（需 PM 裁示）

**派工單指定網表為 `design_netlist_g2_v0.1_20261223.json`，其中 J3 寫成 18 腳（J3-10～J3-18 共 8 支接地）。但 EasyEDA 官方元件庫 C2680620 之符號實查只有 10 腳，沒有腳 11～18。**

處理方式：
- **原 v0.1 檔未竄改**。
- 另建 `design_netlist_g2_v0.2_20261223.json`（檔頭明確標示 `status: "PROPOSED — 未經 PM 採用"`、`based_on` 指 v0.1、`change` 說明唯一差異為移除 J3-11～J3-18、`not_verified` 說明 10 腳對應為推定）。
- **本棒畫圖以 v0.2 為依據**，J3 之腳位連線與 v0.1 在腳 1～10 範圍**完全相同**。
- **待 PM／老闆裁示**：是否將 v0.2 併入權威網表，或改以「J3-10～J3-18 為接地焊盤」之描述重新定義（若實體卡座確有 8 個接地焊盤，需改用有對應焊盤腳之料號）。

### 7.3 畫圖期間之頁面狀態處理

本棒開始時偵測到 Z5／Z6 兩頁已有前一輪（sibling run）之繪圖殘留，且其 spec 與網表不一致。為避免兩份來源混雜，本棒以 `tools/easyeda/clear_region.js`（`all: true`）清空 Z5_SD（`60ac0ad7f39f5316`）與 Z6_USBC_Charge（`404619a237ad8c67`）兩頁後重新繪製。**Z1～Z4／Z7／P1 各頁未觸碰**（清空後已以 `sch_PrimitiveComponent.getAll()` 確認 Z1～Z6 各頁元件仍在）。

## 8. 待確認事項（交老闆／PM）

1. **J3 腳位與腳數**：請提供 Würth 693071010811 原廠 datasheet（或可存取之鏡像），以驗證 10 腳對應與卡片偵測腳之存在。**在驗證前，J3 腳位為推定值。**
2. **替代方案 C7498123（LX XDTP-1001-098，push-push 1.85 mm）**：請裁示是否改用此料（庫參數明載卡片偵測腳 = No，與本設計 SD_DET 需求相反）。若改用，SD_DET 網路需另尋來源。
3. **R11／R12 值 10 kΩ**：請裁示是否接受 Tier C 慣例值，或改以 microSD 規範原文重新計算。
4. **SD_D3 上拉之必要性**：請裁示保留（R11）或移除。
5. **網表版本**：請裁示 `design_netlist_g2_v0.2_20261223.json` 是否取代 v0.1 成為權威網表。
6. **圖框尺寸**：全專案 `OBJECTOUTSIDESHEET` 警告（147 筆 warning、0 error、0 short）需在正式 G2 前統一處理，請指定由誰執行。

---

## 9. 交棒稿（INTERFACES / 網表 / EasyEDA 專案 / BOM）

INTERFACES.md 需更新：網表 -> /home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/design_netlist_g2_v0.1_20261223.json（Z5_SD 頁：J3、R11、R12；Z6_USBC_Charge 頁：J4、U2、R13、R14、R15、R16、C22）；EasyEDA 專案 -> /home/alex_chiang/Documents/EasyEDA-Pro/projects/barcode-scanner-ms7a37-g2-draft（Z5_SD 頁 uuid 60ac0ad7f39f5316；Z6_USBC_Charge 頁 uuid 404619a237ad8c67）；BOM 草稿 -> /home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/schematic_v0.1_20261223.md（Z5：J3＝microSD 卡座 C2680620、R11／R12 10 kΩ；Z6：J4＝USB-C 母座 C7469031、U2＝MCP73831T-2ATI/OT C14879、R13／R14 5.1 kΩ、R15 STAT 上拉（待選）、R16 2.2 kΩ、C22 去耦（待選））。
