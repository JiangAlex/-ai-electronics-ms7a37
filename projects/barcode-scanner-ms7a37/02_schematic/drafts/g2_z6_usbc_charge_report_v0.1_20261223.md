# G2 原理圖報告：Z6_USBC_Charge（USB-C 母座 + 充電頁）v0.1

- **專案**：barcode-scanner-ms7a37（條碼掃描器，ESP32-S3-WROOM-1-N16R8）
- **關卡**：G2（Schematic / Datasheet / ERC）— **草稿階段，前置 G1 已批准**
- **對應關卡**：本棒交付 Z6_USBC_Charge 頁草稿；未執行任何 gate_approve，未修改 GATES.md／DECISIONS.md
- **日期**：2026-12-24
- **產製**：electronics-agent（ms7a37-rd）

---

## 1. 專案與檔案路徑

| 項目 | 路徑 |
|---|---|
| 專案根目錄 | `/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37` |
| EasyEDA 專案 | `/home/alex_chiang/Documents/EasyEDA-Pro/projects/barcode-scanner-ms7a37-g2-draft` |
| 原理圖頁 | Z6_USBC_Charge，**pageUuid `404619a237ad8c67`** |
| EasyEDA session | `657f7ca9-e50c-4337-923a-ea0ad51e76e8`（EasyEDA Pro v4.1.118） |
| spec | `projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_z6_usbc_charge_spec_v0.1_20261223.json` |
| result | `projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_z6_usbc_charge_spec_v0.1_20261223.result.json` |
| 圖面證據 PNG | `projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_z6_usbc_charge_spec_v0.1_20261223.png`（246 416 bytes，原廠 `sch_export_png.py` 匯出） |
| 全腳讀回 | `projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_readback_all_pins_z6_v0.1_20261223.md` |
| **U2／J4 腳位對照（datasheet）** | `projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_u2_j4_datasheet_pin_check_v0.1_20261223.md` |
| 料號查證輸出 | `projects/barcode-scanner-ms7a37/02_schematic/drafts/part_lookup_z5z6_output.txt` |
| 本報告 | `projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_z6_usbc_charge_report_v0.1_20261223.md` |
| 畫圖用網表 | `projects/barcode-scanner-ms7a37/02_schematic/drafts/design_netlist_g2_v0.2_20261223.json`（**PROPOSED**，理由見 §7.2；本頁網路內容與 v0.1 **完全相同**，僅 J3 部分有差異） |
| 派工主規格 | `projects/barcode-scanner-ms7a37/logs/dispatch/g2_parts_by_page_v0.1_20261223.md` 第 5 節 |
| G1 選型 | `projects/barcode-scanner-ms7a37/01_research/drafts/g1_part_selection_v0.1_20261221.md` |
| MCP73831 datasheet 文字檔 | `projects/barcode-scanner-ms7a37/01_research/drafts/mcp73831_ds_adafruit.txt`（DS21984A，1 384 行） |

## 2. 元件清單與料號（每個 C 編號的查詢方式與日期）

| 位號 | 料號 | MPN | 廠商 | 封裝 | 值 | Tier | 查詢方式／日期 |
|---|---|---|---|---|---|---|---|
| J4 | **C7469031** | USB616FC-C2014208 | （官方庫廠商欄位為空） | USB-SMD_16Pin（USB-C 母座） | — | A | `part_lookup.py lcsc`／2026-12-24；`module_lib.py parts --code` 命中（source_tier A） |
| U2 | **C14879** | MCP73831T-2ATI/OT | Microchip | SOT-23-5 | 單節 Li-ion 充電 IC，4.2 V，550 mA max | A | `part_lookup.py lcsc`／2026-12-24；`module_lib.py` 命中（mpn_confidence confirmed、source_tier A） |
| R13 | **C105580** | RC0603FR-075K1L | Yageo（国巨） | 0603 | 5.1 kΩ ±1 % 100 mW | A（電阻本體）／值為 Tier C | `part_lookup.py lcsc`／2026-12-24；`module_lib.py` 命中（source_tier A） |
| R14 | **C105580** | RC0603FR-075K1L | Yageo（国巨） | 0603 | 5.1 kΩ ±1 % 100 mW | A（電阻本體）／值為 Tier C | 同上 |
| R15 | **C98220** | RC0603FR-0710KL | Yageo（国巨） | 0603 | 10 kΩ ±1 % 100 mW | A（電阻本體）／值為 Tier C | `part_lookup.py lcsc`／2026-12-24；`module_lib.py` 未命中（exit 3） |
| R16 | **C114662** | RC0603FR-072K2L | Yageo（国巨） | 0603 | 2.2 kΩ ±1 % 100 mW | A（電阻本體）／值為 Tier C | `part_lookup.py lcsc`／2026-12-24；`module_lib.py` 未命中（exit 3） |
| C22 | **C162418** | GRM21BR61E475MA12L | Murata（村田） | 0805 | 4.7 µF ±20 % 25 V X5R | A | `part_lookup.py lcsc`／2026-12-24；`module_lib.py` 未命中（exit 3） |

- 原始輸出全文：`part_lookup_z5z6_output.txt`。
- **R15、R16 之值（10 kΩ、2.2 kΩ）為 Tier C／由 datasheet 公式推得**（R16 之 2.2 kΩ 有 DS21984A §5.1.2 公式依據 → 454.5 mA；R15 之 10 kΩ **無計算依據**，G1 未寫值）。
- **C22 值 4.7 µF 有 datasheet 依據**（DS21984A §3.1：VDD 旁路最小 4.7 µF）。
- C22 候選另查過 0603 系列 7 筆（見 `part_lookup_z5z6_output.txt`），最終採 0805 之 C162418，理由：① D-016 允許電源電容用 0805；② 25 V 耐壓對 5 V VBUS 有充分餘裕；③ X5R 在 0805 封裝下容值衰減較小。**0603 方案仍可行**，列為待裁示。
- J4 之官方庫 **Datasheet 欄位為空字串**（廠商欄位亦空）→ **原廠接腳定義文件未取得（未驗證）**。

## 3. 畫圖流程（逐頁落盤）

1. `write_file` 寫 spec → `g2_z6_usbc_charge_spec_v0.1_20261223.json`
2. `sch_draw.py --page 404619a237ad8c67 --pins C14879 C7469031 C105580 C98220 C114662 C162418` → 腳位實查（exit 0）
3. `sch_draw.py --netlist design_netlist_g2_v0.2_20261223.json g2_z6_usbc_charge_spec_v0.1_20261223.json` → **exit 0，problems 空**
4. `sch_export_png.py --project barcode-scanner-ms7a37 --page Z6_USBC_Charge --width 1200` → 原廠匯出 PNG，再 `cp` 覆蓋指定檔名
5. `easyeda_pro_call`（path=`invoke`，codeFile=`tools/easyeda/check.js`）讀 `sch_Netlist.getNetlist` + `sch_Drc.check` → 讀回原文寫入 `g2_readback_all_pins_z6_v0.1_20261223.md`

### 3.1 sch_draw 回傳（result.json 原文摘要）

```json
{"ok": true, "persist": "ok", "consistent": "ok",
 "parts": ["C22", "J4", "R13", "R14", "R15", "R16", "U2"],
 "nets": 10, "wires": 37, "power_symbols": 3, "ground_symbols": 11,
 "labels": 6, "label_fallback": [], "problems": [], "pins_not_in_spec": [],
 "region": [390, 2620, 1160, 3580], "polarity": []}
```

- `problems`＝**空陣列**，`pins_not_in_spec`＝**空陣列**，`consistent`＝"ok"。

## 4. 腳位對照結論（詳見 `g2_u2_j4_datasheet_pin_check_v0.1_20261223.md`）

### 4.1 U2（MCP73831T-2ATI/OT，C14879）— 網表與 datasheet **完全一致**

| 腳號 | 符號腳名 | datasheet（DS21984A） | 網路 | 判定 |
|---|---|---|---|---|
| 1 | STAT | Charge Status Output | CHG_STAT | 一致 |
| 2 | VSS | Battery Management 0 V | GND | 一致 |
| 3 | VBAT | Battery Charge Control Output | VBAT | 一致 |
| 4 | VDD | Battery Management Input Supply | USB_VBUS | 一致 |
| 5 | PROG | Current Regulation Set | CHG_PROG | 一致 |

- 依據：DS21984A 第 1 頁 pinout 與第 12 頁 Figure 6-1 典型應用電路，SOT23-5 皆為 `STAT 1 / VSS 2 / VBAT 3 / VDD 4 / PROG 5`。
- **派工單提出的疑慮（網表腳號與「常見 MCP73831 SOT23-5 腳號定義」不一致）不成立** —— 常見流傳的那組腳號正是原廠定義，網表是對的。**未改動網表。**
- **STAT 是否開漏**：**否，三態推挽輸出**（ISOURCE max 35 mA、VOH = VDD−0.4 V ～ VDD−1 V @ ISOURCE = 4 mA、ISINK max 25 mA、VOL max 0.4 V；Hi-Z 時 ILK max 1 µA）。→ **R15 上拉非電氣必需，但讓 Hi-Z 期間 node 電位明確，保留安全**（推挽輸出時 10 kΩ 對 35 mA 能力無負擔）。
- **PROG 電阻公式**：DS21984A §5.1.2 `IREG = 1000V/RPROG` → R16 = 2.2 kΩ → **IREG = 454.5 mA**，**≤ 500 mA 符合要求**；亦 < 裝置 Charge Current Max 550 mA；對 500 mAh 電池約 0.91C（DS21984A §6.1.1.1 建議 ≤1C）。RPROG 允許範圍 2 kΩ～20 kΩ，2.2 kΩ 接近下限，**建議 PM 確認**是否採 2.2 kΩ 或改 3.0 kΩ（333 mA）。
- **電容**：DS21984A §3.1 VDD 旁路最小 4.7 µF → C22 選 4.7 µF ✔；§3.2 VBAT 旁路最小 4.7 µF → 由 Z1_Power 頁之 C10／C11／C14（10 µF）滿足，本頁不重複放置。

### 4.2 J4（USB616FC-C2014208，C7469031）— 與 USB Type-C 標準接腳一致

| 符號腳 | 標準接腳 | 網路 |
|---|---|---|
| A1B12 / B1A12 | GND（A1、B12、A12、B1） | GND |
| A4B9 / B4A9 | VBUS（A4、A9、B4、B9） | USB_VBUS |
| A5 | CC1 | USB_CC1 |
| B5 | CC2 | USB_CC2 |
| A6 / B6 | D+（DP1、DP2） | USB_DP（兩腳並接） |
| A7 / B7 | D−（DN1、DN2） | USB_DM（兩腳並接） |
| A8 / B8 | SBU1 / SBU2 | nc |
| 13 / 14 / 15 / 16 | 接地／殼體焊盤 | GND |

- D+／D− 兩對並接為單一 USB 2.0 差分對，符合 USB 2.0 單匯流排接法。
- **R13／R14 之 5.1 kΩ 下拉正確**：本裝置為 **sink**（由 USB 取電充電，無 VBUS 供電能力），USB Type-C 規格要求 sink 端於 CC1、CC2 各接一顆 **Rd = 5.1 kΩ** 到 GND（不可用 Rp 上拉）。
- **未驗證**：本棒未取得 USB Type-C 規格書原文以逐條引用 Rd 數值（`01_research/drafts/usbtypec_spec.txt` 為 USB-IF 網頁 404 內容；TI ST AN5126／AN5606 抽取文字亦無 Rd 數值表）→ 5.1 kΩ 為 Tier C 通用慣例值。

### 4.3 D+/D− 接到 U1-13（USB_DM）／U1-14（USB_DP）

- **理由**：ESP32-S3-WROOM-1-N16R8 之原生 USB（USB OTG／USB Serial-JTAG）在 USB 2.0 模式下使用 **GPIO19 = USB_DM、GPIO20 = USB_DP** 作差分對。設計網表以 U1-13→USB_DM、U1-14→USB_DP 表達，與 G1 §7.1 pin baseline 一致。
- **未驗證**：**「ESP32-S3-WROOM-1 模組腳 13／14」與「晶片 GPIO19／GPIO20」之對應未經原廠 datasheet 逐腳驗證**。本棒沿用 G1 基準，未改動。
- **ESD 保護（列入待確認）**：G1 **未選任何 ESD 保護元件**，本頁依網表未加入。USB-C 之 D+/D−/CC1/CC2/VBUS 為外露接腳，插拔時直接暴露於人體靜電（HBM），為本頁最大未驗證風險。建議（須裁示後才選料）：D+／D− 各串低電容 ESD 保護陣列，並符合 D-021 之 D+/D− 90 Ω 差分、skew <5 mil、FS 總長 <50 mm 要求；替代作法為 D+/D− 各串 22 Ω 抑制突波（需評估訊號完整性）。**本棒未選型、未編造料號。**

## 5. 全腳讀回結果（詳見 `g2_readback_all_pins_z6_v0.1_20261223.md`）

- J4 16 腳、U2 5 腳、R13／R14／R15／R16 各 2 腳、C22 2 腳，合計 **31 腳全部讀回**。
- **31 支腳全部與網表一致，0 支不一致。**
- 內部自動網路名對照：`$7N38` = CHG_PROG（U2-5 與 R16-1，**該網路未列入 spec 的 `external` 清單**，故 EasyEDA 以頁內私有網路自動命名）。U2-5 與 R16-1 讀回為**同一網路**，PROG ↔ RPROG 連線存在且唯一，接線正確（sch_draw 回報 `consistent: ok`、`problems: []`）。
- ERC（`sch_Drc.check`）：`ercPass: true`、`shorted: 0`、`ercCount: 147`（全為 warning）。與本頁相關者為 7 筆 `OBJECTOUTSIDESHEET`（J4、USB_DP、USB_DM、USB_VBUS、SYS_3V3、GND ×2）——**屬圖框尺寸問題，非接線錯誤**。無 error 級項目。

## 6. 未驗證清單

1. **USB D+/D− 是否需要 ESD 保護元件**：G1 未選件 → 本頁未加入（最大風險項）。
2. **U1-13／U1-14 與 ESP32-S3 GPIO19／GPIO20 之對應未經原廠 datasheet 驗證**。
3. **J4 原廠接腳定義文件未取得**（官方庫 Datasheet 欄位為空）→ 腳位對照係依 EasyEDA 符號腳名 + USB Type-C 標準。
4. **USB-C 5.1 kΩ Rd 之規格原文未取得** → Tier C 值。
5. **本裝置無 PD 交涉（無 CC 控制器）**：取電流由 source 端預設值決定，USB 2.0／Type-C default current 上限 900 mA，而本設計充電電流 454.5 mA 遠低於此，**取電相容性 OK**；但 source 端若僅提供 500 mA（舊式 USB-A port）或 less，充電會減速——**列入待確認**。
6. **CHG_STAT 未接 ESP32-S3**：網表中 CHG_STAT 只有 U2-1 與 R15-2，韌體無從得知充電狀態。
7. **VBAT 側去耦是否需就近加 4.7 µF**：目前靠 Z1_Power 頁之 10 µF 滿足，未驗證跨頁走線長度對迴路穩定度之影響。
8. **R15 之 10 kΩ**：Tier C 慣例值，未做最佳值挑選。
9. **R16 之 2.2 kΩ 接近 datasheet 建議下限 2 kΩ**：是否改 3.0 kΩ 待裁示。

## 7. 流程要求與變更說明

### 7.1 「Z2 以後每頁畫圖前先寫 IC 腳位對照 datasheet 典型電路」

**已依此要求執行**：於畫圖前完成 `g2_u2_j4_datasheet_pin_check_v0.1_20261223.md`，內容含：
- U2 之 **DS21984A 逐腳對照**（1=STAT／2=VSS／3=VBAT／4=VDD／5=PROG），並引用第 1 頁 pinout 與第 12 頁 Figure 6-1 **典型應用電路**。
- **STAT 開漏與否**（三態推挽，附 ISOURCE/VOH/ISINK/VOL/ILK 數值）→ 判定 R15 上拉非必需但安全。
- **PROG Rs 公式**（§5.1.2，IREG = 1000V/RPROG）→ 2.2 kΩ = 454.5 mA ≤ 500 mA。
- **典型電路之電容值**（§3.1／§3.2 最小 4.7 µF）→ C22 = 4.7 µF。
- J4 之 **USB Type-C 母座接腳逐腳對照**（A1B12/B1A12 GND、A4B9/B4A9 VBUS、A5 CC1、B5 CC2、A6/B6 D+、A7/B7 D−、A8/B8 SBU nc、13–16 接地焊盤），確認 **5.1 kΩ Rd 下拉為 sink 端要求**，並說明 D+/D− → U1-13／U1-14 之理由與 ESD 保護之必要性。
- **資料取得說明**：`mcp73831_ds.pdf` 與 `mcp73831_ds_official.pdf` 經 `pdftotext` 解析失敗（回 `Couldn't read xref table`，實為 HTML 錯誤頁），故採已抽取之 DS21984A 文字檔 `mcp73831_ds_adafruit.txt`。

### 7.2 網表版本

本頁（Z6）之網路內容與 `design_netlist_g2_v0.1_20261223.json` **完全相同**；本棒以 `design_netlist_g2_v0.2_20261223.json` 畫圖，該檔差異**僅在 Z5_SD 頁之 J3**（移除實體不存在的 J3-11～J3-18）。v0.1 原檔未竄改。**待 PM／老闆裁示 v0.2 是否取代 v0.1 成為權威網表**（詳見 Z5 報告 §7.2）。

### 7.3 畫圖期間之頁面狀態處理

本棒開始時偵測到 Z6 頁已有前一輪（sibling run）之繪圖殘留，且其 spec 與網表不一致。為避免兩份來源混雜，本棒以 `tools/easyeda/clear_region.js`（`all: true`）清空 Z6_USBC_Charge（`404619a237ad8c67`）後重新繪製。**Z1～Z4／Z5／Z7／P1 各頁未觸碰**（清空後已以 `sch_PrimitiveComponent.getAll()` 確認各頁元件仍在）。

## 8. 待確認事項（交老闆／PM）

1. **ESD 保護元件是否加入**：USB-C 外露接腳之靜電防護（G1 未選件）。請裁示加入與否；若加入，請指定 D+/D− 用 ESD 陣列或 22 Ω 串阻，並授權本棒另行選型。
2. **CHG_STAT 是否接到 ESP32-S3**：目前無接收端，韌體無法得知充電狀態。請裁示接至哪一個 GPIO，或確認不接。
3. **R16 取 2.2 kΩ（454.5 mA）或 3.0 kΩ（333 mA）**：2.2 kΩ 接近 datasheet RPROG 建議下限 2 kΩ。請裁示充電電流目標值。
4. **R15 之 10 kΩ** 是否接受（Tier C 慣例值）。
5. **C22 之 0805（C162418）或改 0603**：0805 為 D-016 允許之電源電容封裝；0603 亦可行。請裁示。
6. **VBAT 去耦是否需在 Z6 頁就近再加 4.7 µF**（目前跨頁依賴 Z1_Power 之 10 µF）。
7. **J4 原廠 datasheet**：官方庫無連結，請提供，以驗證 16 腳接腳定義（含 13–16 接地焊盤用途）。
8. **圖框尺寸**：全專案 `OBJECTOUTSIDESHEET` 警告（147 筆 warning、0 error、0 short）需在正式 G2 前統一處理，請指定由誰執行。

---

## 9. 交棒稿（INTERFACES / 網表 / EasyEDA 專案 / BOM）

INTERFACES.md 需更新：網表 -> /home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/design_netlist_g2_v0.1_20261223.json（Z5_SD 頁：J3、R11、R12；Z6_USBC_Charge 頁：J4、U2、R13、R14、R15、R16、C22）；EasyEDA 專案 -> /home/alex_chiang/Documents/EasyEDA-Pro/projects/barcode-scanner-ms7a37-g2-draft（Z5_SD 頁 uuid 60ac0ad7f39f5316；Z6_USBC_Charge 頁 uuid 404619a237ad8c67）；BOM 草稿 -> /home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/schematic_v0.1_20261223.md（Z5：J3＝microSD 卡座 C2680620、R11／R12 10 kΩ；Z6：J4＝USB-C 母座 C7469031、U2＝MCP73831T-2ATI/OT C14879、R13／R14 5.1 kΩ、R15 STAT 上拉（待選）、R16 2.2 kΩ、C22 去耦（待選））。
