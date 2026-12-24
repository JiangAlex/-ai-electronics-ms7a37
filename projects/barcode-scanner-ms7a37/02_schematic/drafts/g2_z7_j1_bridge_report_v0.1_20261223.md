# G2 Z7_J1_Bridge 原理圖報告 v0.1（草稿）

專案：barcode-scanner-ms7a37　對應關卡：G2（Schematic、Datasheet、ERC）
撰寫角色：ms7a37-rd（electronics-agent）　日期：2026-12-24（佇列批次 g2-z7p1-batch4，第 1/1 棒）
EasyEDA 專案（草稿）：`/home/alex_chiang/Documents/EasyEDA-Pro/projects/barcode-scanner-ms7a37-g2-draft`
頁面 UUID：Z7_J1_Bridge = `01f318a5db098846`
session：`657f7ca9-e50c-4337-923a-ea0ad51e76e8`

自我檢查：料號 OK（J6＝C7497835，part_lookup 實查、原廠 datasheet 連結可回溯）／極性 不適用（被動連接器）／圖面 OK（原廠匯出 PNG，J6 20 腳全數落腳、12 個網路、6 腳 nc 綠叉）

---

## 1. 本頁範圍

- 內容：自研板 ↔ Waveshare ESP32-S3-Touch-LCD-2.8 整板之跨板連接器 J6。網表 20 腳：14 腳有接、6 腳 nc。
- 前置關卡：G1 已批准（2026-12-23）；G2 審核中。本頁為草稿，非正式 Schematic。
- 設計網表（位號與網路唯一依據，本棒未修改）：`/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/design_netlist_g2_v0.1_20261223.json`
  - 網表原文：`"J6-1": "SYS_3V3", "J6-2": "GND", "J6-3": "PANEL_SCLK", "J6-4": "PANEL_MOSI", "J6-5": "PANEL_CS", "J6-6": "PANEL_DC", "J6-7": "PANEL_RST", "J6-8": "BL_PWM", "J6-9": "I2C_SDA", "J6-10": "I2C_SCL", "J6-11": "TOUCH_INT", "J6-12": "TOUCH_RST", "J6-13": "GND", "J6-14": "GND"`；nc 清單含 `J6-15`～`J6-20`。
- 本棒未畫新圖（重派複核）：spec 與實際頁面一致，故未清頁、未重畫（sch_draw.py 非 idempotent，重畫會產生重複圖元）；改以獨立 API 讀回＋重新匯出 PNG 做驗證。

## 2. 料號（每顆的查詢方式與日期）

| 位號 | 內容 | C 編號 | 製造商／型號 | 封裝 | 查詢方式 | 日期 | Tier | 狀態 |
|---|---|---|---|---|---|---|---|---|
| J6 | 跨板連接器 20 腳（2×10 直插） | **C7497835** | Sullins SBH11-PBPC-D10-RA-BK | TH-2X10P, P=2.54 mm | `python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/part_lookup.py search "2x10P 2.54mm header" 10` ＋ `python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/part_lookup.py lcsc C7497835 C41359944 C7501638 C54582211` | 2026-12-24 | A（元件庫欄位 Manufacturer／Manufacturer Part／Supplier Footprint／Datasheet 連結皆可回溯） | 已定案（本棒） |
| J6（替代料 1） | 同上 | C41359944 | 12251210CNG0S190001（無廠商名） | 插件, P=2.54 mm, 2x10P | 同上 `lcsc` 查詢 | 2026-12-24 | C（無製造商、無 datasheet 欄位） | 備選，未採用 |
| J6（替代料 2） | 同上（彎插） | C7501638 | XUNPU(讯普) IDC2.54-05-10PWS | 弯插, P=2.54 mm, 2x10P, 3 A, 250 V, 鍍金, −40～+105 °C | 同上 `lcsc` 查詢 | 2026-12-24 | A | 備選（彎插，非直插），未採用 |
| J6（替代料 3） | 同上 | C54582211 | HMT-JN254-2*10W | TH-2X10P, P=2.54 mm | 同上 `lcsc` 查詢 | 2026-12-24 | A | 備選，未採用 |

選料理由（實據，非臆造）：
1. `part_lookup.py search "2x10P 2.54mm header"` 共 10 筆命中；其中 `pseudo_code=false`（可採購、非 C99 偽碼）且腳數相符者為 C7497835、C41359944、C7501638、C54582211 等；其餘多筆為 `pseudo_code=true`（偽編號，不可採購）或腳數不符（1×6／2×32／2×5／2×8／SMD 等）。
2. C7497835 有製造商（Sullins）與完整型號（SBH11-PBPC-D10-RA-BK），元件庫附原廠 datasheet 連結（`https://item.szlcsc.com/datasheet/SBH11-PBPC-D10-RA-BK/8566856.html`），可回溯；C41359944 之製造商與 datasheet 欄位皆空。
3. 封裝為 TH 直插 2×10／2.54 mm，符合 D-017「IC／連接器限手焊友善封裝」；腳數 20 與網表 J6-1～J6-20 一一對應（實測符號腳位見 §6.1）。
4. 本機 PostgreSQL 元件庫查詢 `python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/module_lib.py lookup --category connector --q 跨板` → `[]`（未命中）→ J6 屬**待補元件**，本棒僅查詢、**未** backfill、未動元件庫。

完整查詢輸出存檔：`/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/part_lookup_z7_output.txt`

## 3. 產出檔案

- spec：`/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_z7_j1_bridge_spec_v0.1_20261223.json`
- result：`/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_z7_j1_bridge_spec_v0.1_20261223.result.json`
- 圖面證據（原廠匯出 PNG）：`/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_z7_j1_bridge_spec_v0.1_20261223.png`
  - 匯出命令：`python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/sch_export_png.py --session 657f7ca9-e50c-4337-923a-ea0ad51e76e8 --project barcode-scanner-ms7a37 --page Z7_J1_Bridge --width 1600`（2026-12-24，exit 0），輸出 `drafts/hd/20261224/Z7_J1_Bridge.png` 後 `cp` 覆蓋指定檔名。
  - 註：width 3600 會失敗（`RESULT_TOO_LARGE`），1600 可正常輸出。
- 全腳讀回：`/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_readback_all_pins_z7_v0.1_20261223.md`
- 腳位實查輸出：`/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/z7_j6_pins_20261224.json`
- 報告（本檔）：`/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_z7_j1_bridge_report_v0.1_20261223.md`

## 4. 整板接腳定義 vs 網表 J6 — 逐腳對照表（本棒核心查證）

### 4.1 已取得之原廠文件（本棒實際讀取）

| 文件 | 本機路徑 | 取得之接腳資訊 | 行號 |
|---|---|---|---|
| Waveshare wiki `ESP32-S3-Touch-LCD-2.8` | `01_research/drafts/ws_wiki_lcd28.html`（104,048 bytes） | **Internal Hardware Connection → LCD** 表：VCC 3.3V／GND／MISO(NC)／MOSI(GPIO45)／SCLK(GPIO40)／LCD_CS(GPIO42)／LCD_DC(GPIO41)／LCD_RST(GPIO39)／LCD_BL(GPIO5)／TP_SDA(GPIO1)／TP_SCL(GPIO3)／TP_INT(GPIO4)／TP_RST(GPIO2) | L707–782 |
| 同上 | 同上 | **Interfaces → 12PIN connector** 表（12 腳）：GND／VBus(5V, USB power supply)／D-(GPIO19)／D+(GPIO20)／GND／3V3(3.3V **external output**)／SCL(GPIO10, 註 cannot be used as GPIO)／SDA(GPIO11)／TXD(GPIO43)／RXD(GPIO44)／IO18／IO15 | L461–554 |
| 同上 | 同上 | **Interfaces → I2C interface** 表（4 腳）：GND／3V3(3.3V external output)／SCL(GPIO10)／SDA(GPIO11)；註「Connecting with internal chip, only supports the I2C peripherals and cannot be mapped to other functions」；另註「Onboard devices have occupied addresses 0x51, 0x6B, 0x7E」 | L555–594 |
| 同上 | 同上 | **Interfaces → UART interface** 表（5 腳）：GND／3V3／TXD(GPIO43)／RXD(GPIO44) | L595–632 |
| 同上 | 同上 | Onboard Resources 第 17～20 項：12PIN multi-functional pin header／I2C interface／UART interface／**Battery header（MX1.25 2PIN，3.7 V 鋰電，供充放電）**；第 16 項 USB Type-C port；第 14／15 項 RESET／BOOT button | L438–451 |
| 產品頁 | `01_research/drafts/ws_esp32s3_touch_lcd_2.8.html`（328,512 bytes） | 規格：2.8 吋 240×320 電容觸控、內建 ESP32-S3R8、12PIN multi-functional pin header、MX1.25 battery header；尺寸 73.06×50.54 mm | 已讀 |
| 產品頁 | `01_research/drafts/ws_touch_lcd_28.html`（328,512 bytes） | 同上（12PIN multi-functional pin header／I2C header／UART header／MX1.25 battery header） | 已讀 |
| 檔案頁 | `01_research/drafts/ws_files_28.html` | **檔案大小 0 bytes（空檔）** → 原廠原理圖／datasheet／檔案清單**未能取得** | — |

### 4.2 逐腳對照表（網表 J6 20 腳 vs 整板對外接腳）

| 網表腳 | 網表訊號 | 整板是否有對外接腳可對應 | 對應之整板接腳 | 判定 |
|---|---|---|---|---|
| J6-1 | SYS_3V3 | **有**（12PIN 第 6 腳） | 12PIN #6 = 3V3「3.3V external output」 | **形式吻合，但電位方向相反：整板此腳為「輸出」，非輸入** |
| J6-2 | GND | 有 | 12PIN #1 / #5 = GND | 吻合 |
| J6-3 | PANEL_SCLK | **無** | 面板 LCD 之 SCLK 為 GPIO40，屬**板內**連接（Internal Hardware Connection → LCD 表），未列入 12PIN／I2C／UART 任一對外接腳表 | **無法對應（未引出）** |
| J6-4 | PANEL_MOSI | **無** | LCD MOSI = GPIO45，板內 | **無法對應（未引出）** |
| J6-5 | PANEL_CS | **無** | LCD_CS = GPIO42，板內 | **無法對應（未引出）** |
| J6-6 | PANEL_DC | **無** | LCD_DC = GPIO41，板內 | **無法對應（未引出）** |
| J6-7 | PANEL_RST | **無** | LCD_RST = GPIO39，板內 | **無法對應（未引出）** |
| J6-8 | BL_PWM | **無** | LCD_BL = GPIO5，板內 | **無法對應（未引出）** |
| J6-9 | I2C_SDA | **部分有** | 12PIN #9 = SDA(GPIO11)；I2C interface #4 = SDA(GPIO11) | **可對應，但為整板「外部 I²C」匯流排（wiki 明載 connecting with internal chip），非面板觸控 CST328 之 TP_SDA(GPIO1)** |
| J6-10 | I2C_SCL | **部分有** | 12PIN #8 = SCL(GPIO10)；I2C interface #3 = SCL(GPIO10) | **同上：為外部 I²C 匯流排，非面板 TP_SCL(GPIO3)** |
| J6-11 | TOUCH_INT | **無** | TP_INT = GPIO4，板內 | **無法對應（未引出）** |
| J6-12 | TOUCH_RST | **無** | TP_RST = GPIO2，板內 | **無法對應（未引出）** |
| J6-13 | GND | 有（多個 GND 腳） | 12PIN #1 / #5 | 吻合（網表額外加 2 支 GND，數量充裕） |
| J6-14 | GND | 有（多個 GND 腳） | 12PIN #1 / #5 | 吻合（數量充裕） |
| J6-15～J6-20 | nc（6 腳） | 不適用 | — | 與整板無對應需求；網表標 nc 合理（保留擴充） |

### 4.3 對照表結論（僅列證據，不裁定方案）

1. **已取得**整板對外接腳定義。整板**對外可用的接腳僅**：12PIN multi-functional header（12 腳：GND×2／VBus 5V／D-/D+ USB／3V3 輸出／SCL／SDA／TXD／RXD／IO18／IO15）、I2C interface（4 腳）、UART interface（5 腳）、MX1.25 電池接頭（2 腳）、USB Type-C。
2. **面板 SPI（SCLK／MOSI／CS／DC／RST）、面板背光 PWM、面板觸控 INT、面板觸控 RESET 這 8 項訊號，在整板文件中均只出現於「Internal Hardware Connection → LCD」表（板內 GPIO 對應），未出現於任何對外接腳表。**
3. **觸控 I²C**：整板對外確有 I²C 接腳（SCL=GPIO10／SDA=GPIO11），但 wiki 明載該 I²C interface 是「connecting with internal chip, only supports the I2C peripherals and cannot be mapped to other functions」，且面板觸控 CST328 在 LCD 表中走的是 **TP_SDA=GPIO1／TP_SCL=GPIO3**，與對外 I²C 的 GPIO10／GPIO11 **不是同一組腳**。故網表把 I2C_SDA／I2C_SCL 視為「面板觸控 I²C」而跨接，**與已取得文件不符**。
4. **供電條件**：12PIN 有 VBus（5 V，標註為 USB power supply）與 3V3（標註為 3.3 V **external output**，即整板對外**輸出** 3.3 V，不是輸入）；整板主供電路徑為 USB Type-C 或 MX1.25 電池接頭（內建充電管理與 ME6217C33M5G LDO，800 mA max）。**整板可接受之「外部 3.3 V 輸入」接腳在已取得文件中查無結果。**
5. **依 D-026／G1 §11 第 12／13 項之規定**：上述為「若整板未引出所需接腳 → 須回本專案重裁」之觸發證據。本棒**不自行裁定方案 A 成立或不成立**，僅將證據交老闆裁示（見 §8 第 1 項）。

## 5. 未驗證清單

1. **整板對外接腳之完整定義（部分未驗證）**：已取得 wiki 之 12PIN／I2C／UART／LCD 四張表；但原廠**原理圖／datasheet／檔案清單**未取得（`ws_files_28.html` 為 0 bytes 空檔）→ 無法排除「另有未記載之排針／測試點」之可能。
2. **整板可接受之輸入電壓／電流／接頭型式：未驗證（查無結果）**。已知僅：12PIN 之 VBus＝5 V 標為 USB power supply、3V3 標為 external output；主供電為 USB Type-C 與 MX1.25 電池接頭。**整板能否由外部灌 3.3 V、或需 5 V，本棒無資料可判**。
3. **J6 跨板連接器之腳數與腳位功能對應整板：未驗證**。網表 20 腳係設計網表之推定值；上表僅 6 腳（GND×3、3V3、I2C_SCL/SDA 之形式對應）與整板對外接腳「形式吻合」，其餘 8 腳（面板 SPI／BL／INT／RST）無對外接腳可對應。
4. **面板 INT 極性與最小脈寬：未驗證（查無結果）**。已取得資料僅有 GPIO 對應（TP_INT＝GPIO4），無有效位準（高有效／低有效）、無最小脈寬、無中斷型態說明（延續 G1 §11 第 10 項）。
5. **面板觸控 RESET 時序：未驗證（查無結果）**。已取得資料僅有 TP_RST＝GPIO2，無有效位準、無最小脈寬（≥ 多少 ms）、無「何時必須拉低／解除」之序列說明（延續 G1 §11 第 10 項）。
6. **CST328 之 I²C 7-bit 位址：未驗證**（G1 §11 第 8 項），與電量計 0x6C 之衝突可能性仍待原廠確認；另本棒新證據顯示面板觸控 I²C 走 GPIO1／GPIO3、與對外 I²C 匯流排 GPIO10／GPIO11 不同，該位址問題之解讀須一併重估。（補充：wiki 之 I2C interface 段另載整板內建裝置已占用 0x51／0x6B／0x7E。）
7. **J6 之 C7497835 尚未納入本機元件庫**（`module_lib.py lookup --category connector --q 跨板` → `[]`）→ 待補元件，待 PM／老闆決定是否 backfill。
8. **J6 之原廠 datasheet 內容未逐條讀取**：本棒僅經由元件庫欄位取得 Sullins SBH11-PBPC-D10-RA-BK 之 datasheet **連結**，未下載並讀取 PDF 全文（接腳耐壓／額定電流／插拔壽命未查證）。
9. **ERC warning `OBJECTOUTSIDESHEET`（144 筆，專案級）未消除**：全草稿專案各頁座標超出 A4 圖框，須於正式 G2 審查前統一處理。
10. **未做 DRC／未做製造可達性／未做實機驗證**：本頁僅為草稿原理圖。

## 6. 實測讀回與核對（2026-12-24，本棒重跑）

### 6.1 腳位實查（`sch_draw.py --pins C7497835`，exit 0）

C7497835 符號實際有 **20 腳（1～20）**，rot 0 時奇數腳 1/3/5/…/19 在左（leaves=left）、偶數腳 2/4/…/20 在右（leaves=right），與設計網表 J6-1～J6-20 腳號一一對應；**無缺腳、無多腳**。輸出存檔 `z7_j6_pins_20261224.json`。

### 6.2 sch_draw.py 執行結果（result.json 原值）

`ok: true`、`persist: ok`、`consistent: ok`、`nets: 12`、`wires: 15`、`power_symbols: 1`、`ground_symbols: 3`、`labels: 10`、`label_fallback: []`、`problems: []`、`pins_not_in_spec: []`、`region: [510, 2995, 690, 3205]`、`bom: [{ref:"J6", code:"C7497835", name:"SBH11-PBPC-D10-RA-BK"}]`、`polarity: []`。

### 6.3 全腳讀回（EasyEDA API 實測，2026-12-24）

- `sch_Netlist.getNetlist()`：本頁 J6 → `supplierPart: C7497835`、`partName: SBH11-PBPC-D10-RA-BK`、`footprint: TH-2X10P,P=2.54mm`、`pinCount: 20`；20 腳逐腳網路與設計網表**逐腳一致**（J6-1→SYS_3V3 … J6-14→GND，J6-15～20→空）。
- 同次讀回 `componentCount: 43`（全專案 8 頁）、`netlistVersion: "2.0.0"`。
- `sch_Drc.check(false,false,true)`：`ercTotal: 144`、`ercRules: ["warn:OBJECTOUTSIDESHEET"]`（**全部為 warning，error 級 0 筆**），shorted = 0。
- 完整逐腳讀回（含全專案 43 個元件）見 `g2_readback_all_pins_z7_v0.1_20261223.md`。

### 6.4 圖面（PNG）觀察

原廠匯出 PNG（1600 px）顯示：J6 直立置中，左側 6 條平行線接 SYS_3V3／GND／PANEL_SCLK／PANEL_MOSI／PANEL_CS／PANEL_DC，右側 6 條平行線接 PANEL_RST／BL_PWM／I2C_SDA／I2C_SCL／TOUCH_INT／TOUCH_RST，左右下方各一條接地線，底部 6 個 nc 腳畫綠叉。**導線彼此無電氣交叉、無文字裁切**；但左側 5 組藍色網路標籤（PANEL_SCLK／PANEL_CS／PANEL_RST／I2C_SDA／TOUCH_INT）壓在元件外框與腳位編號上，畫面右半部有未利用空白。**本棒不宣稱「版面已最佳」**；版面整理列 §8 第 6 項。

> 註：位號與料號之判定一律以 API 讀回與 `sch_draw.py` 的 `bom` 欄位為準；vision 僅用於觀察線擁擠與空白，不作數值來源。

## 7. Z2 以後每頁畫圖前先寫 IC 腳位對照 datasheet 典型電路（要求回填）

- 本頁**無 IC**，僅一個被動連接器（2×10 直插排針），故該要求在本頁**不適用**。
- 本頁之等效替代證據：**§4.2 逐腳對照表**（網表 J6 每腳 ↔ 整板原廠接腳定義，含行號出處）＋ **§6.1 符號腳位實查**（C7497835 之 20 腳與網表腳號對應，rot 0 之左右腳分布）。
- 此要求自 Z2 起每頁適用，本頁記錄「不適用 ＋ 等效替代證據（已列）」。

## 8. 待確認事項（交老闆裁示，本棒不自行裁定）

1. **方案 A 之跨板接腳可行性（架構前提，最高優先）**：依 §4.2，Waveshare 整板**對外接腳表未引出**面板 SPI（SCLK／MOSI／CS／DC／RST）、背光 PWM、觸控 INT、觸控 RESET 共 **8 項**；觸控 I²C 之對外腳（SCL=GPIO10／SDA=GPIO11）**與面板觸控實際使用之腳（TP_SCL=GPIO3／TP_SDA=GPIO1）不同**。依 G1 §11 第 12／13 項「條件式：若整板未引出所需接腳 → 須回本專案重裁」，本棒僅提交證據，**請老闆裁示**：①維持方案 A 並補做整板改裝／飛線／改用面板模組之替代方案；②改採方案 B（自研板自行驅動面板）；③指定其他路徑。**本棒未自行改架構、未改設計網表。**
2. **J6 供電腳位之重新確認**：網表 J6-1＝SYS_3V3（3.3 V），但整板 12PIN 之 3V3 腳原廠標為「3.3 V **external output**」，整板主供電為 USB Type-C／MX1.25 電池接頭。請裁示：①供電改由 5 V（VBUS 級）跨接並於自研板側轉 3.3 V；②保留 3.3 V 但須確認整板允許外部灌電（**該項待原廠文件**）；③其他。**在裁示前，本棒保留網表原值 3.3 V，未自行更改。**
3. **J6 腳數（20 腳）與腳位功能**：目前僅 6 腳與整板對外接腳「形式吻合」，8 腳無對應。請裁示是否維持 20 腳（預留擴充）／改為對應整板 12PIN 之 12 腳／改為其他配置。**在裁示前維持網表 20 腳原值。**
4. **元件庫補錄**：C7497835 尚未收錄於本機 PostgreSQL 元件庫（`module_lib.py lookup --category connector --q 跨板` → `[]`）。請裁示是否由 PM 以 `module_lib.py backfill` 納入（本棒未自行 backfill）。
5. **面板 INT 極性與 RESET 時序**：請提供原廠 TP_INT／TP_RST 之有效位準與最小脈寬，或授權以其他來源取得；未取得前本頁維持「未驗證（查無結果）」，Z3～Z6 之對應電路設計亦受此限制。
6. **版面**：Z7 頁左側 5 組藍色網路標籤壓在 J6 外框與腳位編號上，右半部有空白。請裁示是否於正式 G2 審查前統一做版面整理（與全專案 144 筆 `OBJECTOUTSIDESHEET` warning 一併處理）。

## 9. 本棒未做的事（合規聲明）

未改 DECISIONS.md、未改 GATES.md、未執行 gate_approve.py、未動 Z1～Z6 頁、未寫 08_release/、未產出 Gerber／正式 BOM／CPL、未編造料號、未修改設計網表、未動元件庫、未對方案 A 成立與否自行裁定、未宣稱任何未實際執行過的檢查已通過。

## 10. 本棒（重派）之獨立複核紀錄，2026-12-24

同一 baton 重派，本棒先比對 spec 與實際圖面，**內容一致，故不重畫**（避免 sch_draw.py 非 idempotent 造成重複圖元），改以獨立 API 讀回與重新匯出 PNG 做驗證：

1. **獨立讀回**（`easyeda_pro_call` path=`invoke`，codeFile=`02_schematic/drafts/readback_pins.js`，args `{"page":"01f318a5db098846"}`）：`sch_Netlist.getNetlist()` → `componentCount: 43`、`netlistVersion: "2.0.0"`、`ercTotal: 144`、`ercRules: ["warn:OBJECTOUTSIDESHEET"]`；本頁 J6 supplierPart=C7497835、partName=SBH11-PBPC-D10-RA-BK、footprint=TH-2X10P,P=2.54mm、pinCount=20，20 腳逐腳網路與設計網表**逐腳一致**，無多腳、無缺腳。完整原文見 `g2_readback_all_pins_z7_v0.1_20261223.md`。
2. **腳位實查重跑**：`sch_draw.py --pins C7497835` exit 0，輸出 `z7_j6_pins_20261224.json`（20 腳，左右分布如 §6.1）。
3. **料號複查**：`part_lookup.py search "2x10P 2.54mm header" 10` ＋ `part_lookup.py lcsc C7497835 C41359944 C7501638 C54582211` exit 0，輸出存 `part_lookup_z7_output.txt`；**未更換料號**（設計網表與已畫圖面一致）。本棒另新增 C7501638（XUNPU，彎插）與 C54582211 之比對。
4. **模組庫複查**：`module_lib.py lookup --category connector --q 跨板` → `[]` → 未命中，**未執行 backfill、未動元件庫**。
5. **PNG 重新匯出（原廠）**：`sch_export_png.py --project barcode-scanner-ms7a37 --page Z7_J1_Bridge --width 1600` → exit 0，輸出 `drafts/hd/20261224/Z7_J1_Bridge.png`，已覆蓋本棒指定之 `g2_z7_j1_bridge_spec_v0.1_20261223.png`。
6. **視覺複核（vision_analyze，僅看版面不看數值）**：J6 完整繪出、20 腳編號可見、導線無電氣交叉、無文字裁切；左側 5 組藍色網路標籤壓在元件外框與腳號上，右半部空白較多（已列入 §8 第 6 項，未自行搬移座標）。
7. **本棒未修改任何圖面**：Z7 頁畫面內容與重派前一致，**未清頁、未重畫、未動 Z1～Z6 頁**。

## 11. 交棒稿（逐字）

INTERFACES.md 需更新：網表 -> /home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/design_netlist_g2_v0.1_20261223.json（Z7_J1_Bridge 頁：J6；P1 頁：無元件）；EasyEDA 專案 -> /home/alex_chiang/Documents/EasyEDA-Pro/projects/barcode-scanner-ms7a37-g2-draft（Z7_J1_Bridge 頁 uuid 01f318a5db098846；P1 頁 uuid 09dcdfe0e697660a）；BOM 草稿 -> /home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/schematic_v0.1_20261223.md（Z7：J6＝跨板連接器 20 腳（料號待選定）；P1：電源樹總覽頁，無 BOM 項目）。
