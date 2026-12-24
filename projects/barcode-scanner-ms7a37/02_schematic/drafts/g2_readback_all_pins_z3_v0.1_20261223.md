# G2 Z3_I2C_Gauge 全腳讀回比對 v0.1（草稿）

專案：barcode-scanner-ms7a37　關卡：G2　日期：2026-12-23　棒次：ms7a37-g2-z3z4-batch2
EasyEDA 專案：`/home/alex_chiang/Documents/EasyEDA-Pro/projects/barcode-scanner-ms7a37-g2-draft`
原理圖頁：Z3_I2C_Gauge，pageUuid `89f74db323637c89`
session：`657f7ca9-e50c-4337-923a-ea0ad51e76e8`
設計網表：`/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/design_netlist_g2_v0.1_20261223.json`（v0.2，2026-12-23）
讀回方式：MCP `easyeda_pro_call`（`path: "invoke"`，`input.session` 為上述 session，`input.code` 先 `openDocument(89f74db323637c89)` 再 `eda.sch_Netlist.getNetlist()`），於 2026-12-23 執行。

## 1. EasyEDA 回傳原文

```json
{
  "ok": true,
  "path": "invoke",
  "data": {
    "page": "89f74db323637c89",
    "componentsOnPage": 28,
    "parts": {
      "U4": {
        "1": { "net": "GND", "name": null, "num": null },
        "2": { "net": "", "name": null, "num": null },
        "3": { "net": "VBAT_RAW", "name": null, "num": null },
        "4": { "net": "GND", "name": null, "num": null },
        "5": { "net": "ALRT", "name": null, "num": null },
        "6": { "net": "GND", "name": null, "num": null },
        "7": { "net": "I2C_SCL", "name": null, "num": null },
        "8": { "net": "I2C_SDA", "name": null, "num": null },
        "9": { "net": "GND", "name": null, "num": null }
      },
      "C17": {
        "1": { "net": "VBAT_RAW", "name": null, "num": null },
        "2": { "net": "GND", "name": null, "num": null }
      },
      "R5": {
        "1": { "net": "SYS_3V3", "name": null, "num": null },
        "2": { "net": "ALRT", "name": null, "num": null }
      },
      "R6": {
        "1": { "net": "SYS_3V3", "name": null, "num": null },
        "2": { "net": "I2C_SDA", "name": null, "num": null }
      },
      "R7": {
        "1": { "net": "SYS_3V3", "name": null, "num": null },
        "2": { "net": "I2C_SCL", "name": null, "num": null }
      }
    }
  }
}
```

（`componentsOnPage: 28` 為 `getNetlist()` 回傳之整個 schematic 的元件總數，非本頁元件數；本頁元件為 5 顆，已在下方逐腳列出。）

## 2. 逐腳比對（EasyEDA 讀回 vs 設計網表）

### 2.1 U4 = MAX17048G+T10（C2682616）

| 腳 | 腳名（EasyEDA 符號） | 設計網表 | EasyEDA 讀回 | 結果 |
|---|---|---|---|---|
| U4-1 | CTG | GND | GND | ✔ |
| U4-2 | CELL | nc | （空字串，無網路名） | ✔ |
| U4-3 | VDD | VBAT_RAW | VBAT_RAW | ✔ |
| U4-4 | GND | GND | GND | ✔ |
| U4-5 | ALRT# | ALRT | ALRT | ✔ |
| U4-6 | QSTRT | GND | GND | ✔ |
| U4-7 | SCL | I2C_SCL | I2C_SCL | ✔ |
| U4-8 | SDA | I2C_SDA | I2C_SDA | ✔ |
| U4-9 | EP | GND | GND | ✔ |

腳名對照來源：`sch_draw.py --pins C2682616` 於本頁實測（EasyEDA 原廠 symbol 的 pin name：CTG／CELL／VDD／GND／ALRT#／QSTRT／SCL／SDA／EP），與 `MAX17048_datasheet.txt` L417–L433 之 Pin/Bump Descriptions 一致。

### 2.2 C17 = CL10B104KB8NNNC 100 nF（C1591）

| 腳 | 設計網表 | EasyEDA 讀回 | 結果 |
|---|---|---|---|
| C17-1 | VBAT_RAW | VBAT_RAW | ✔ |
| C17-2 | GND | GND | ✔ |

### 2.3 R5 = RC0603FR-0710KL 10 kΩ（C98220）

| 腳 | 設計網表 | EasyEDA 讀回 | 結果 |
|---|---|---|---|
| R5-1 | SYS_3V3 | SYS_3V3 | ✔ |
| R5-2 | ALRT | ALRT | ✔ |

### 2.4 R6 = RC0603FR-072K2L 2.2 kΩ（C114662）

| 腳 | 設計網表 | EasyEDA 讀回 | 結果 |
|---|---|---|---|
| R6-1 | SYS_3V3 | SYS_3V3 | ✔ |
| R6-2 | I2C_SDA | I2C_SDA | ✔ |

### 2.5 R7 = RC0603FR-072K2L 2.2 kΩ（C114662）

| 腳 | 設計網表 | EasyEDA 讀回 | 結果 |
|---|---|---|---|
| R7-1 | SYS_3V3 | SYS_3V3 | ✔ |
| R7-2 | I2C_SCL | I2C_SCL | ✔ |

**合計 17 支腳（U4 9 + C17 2 + R5 2 + R6 2 + R7 2）全部與設計網表一致；無任何一支落到別的網路；唯一沒有網路名的是 U4-2，與網表的 nc 一致。**

## 3. sch_draw.py 自檢結果（同一頁、同一 session）

`g2_z3_i2c_gauge_spec_v0.1_20261223.result.json`：
- `ok: true`、`problems: []`、`consistent: "ok"`、`persist: "ok"`
- `parts: ["C17","R5","R6","R7","U4"]`、`nets: 6`、`wires: 21`、`power_symbols: 1`、`ground_symbols: 5`、`labels: 4`
- `label_fallback: []`（沒有任何一條網路因為找不到乾淨路徑而退化成「只有 stub + 標籤」）
- `pins_not_in_spec: []`（符號上沒有遺漏未列入 spec 的腳）

六條網路：GND、VBAT_RAW、SYS_3V3、ALRT、I2C_SCL、I2C_SDA。

## 4. 磁碟檔證據（EasyEDA 專案 .esch2 實查）

檔案：`/home/alex_chiang/Documents/EasyEDA-Pro/projects/barcode-scanner-ms7a37-g2-draft/sch/Schematic2/Z3_I2C_Gauge.esch2`
- Designator 屬性實查：**U4**（L2331）、**C17**（L2366）、**R5**（L2393）、**R6**（L2422）、**R7**（L2451）→ 五個位號齊全。
- 料號 META 實查：MAX17048G+T10 / C2682616（L357）、CL10B104KB8NNNC / C1591（L355）、RC0603FR-0710KL / C98220（L359）、RC0603FR-072K2L / C114662（L361）。
- 封裝 Footprint 實查：TDFN-8_L2.0-W2.0-P0.50-BL-EP1.2（L350）、R0603（L247、L293）、C0603。

## 5. 圖面證據

- 原廠匯出 PNG：`/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_z3_i2c_gauge_spec_v0.1_20261223.png`
  來源：`sch_export_png.py --session 657f7ca9-e50c-4337-923a-ea0ad51e76e8 --project barcode-scanner-ms7a37 --page Z3 --width 1600`（`--width 2400` 與 3600 皆被 EasyEDA 回 `RESULT_TOO_LARGE` 擋下，1600 可通過），原始檔在 `02_schematic/drafts/hd/20261223/Z3_I2C_Gauge.png`。
- 圖面自檢限制：**vision 讀圖會誤讀位號與料號**（本次視覺模型把 U4 讀成 74HC00、R5 讀成 R4），故位號／料號／阻值證據一律以 `sch_draw.py --pins` 量測、`result.json` 的 bom 欄、`.esch2` grep 與 `getNetlist` 讀回為準；PNG 僅用於看線條擁擠與空白。

## 6. 未驗證項目（本頁）

1. 上拉阻值 10 kΩ／2.2 kΩ 為 G1 設計提案（Tier C），未做匯流排電容與上升時間精算。
2. ALRT 門檻（ATHD 15 %、VALRT.MIN 3.50 V、VALRT.MAX 4.30 V）為韌體設定，本頁硬體不涉及。
3. 未執行全板 ERC（本頁單頁讀回無問題，但與 Z2／Z7 的匯流排重複上拉需全板層級檢查）。
4. TDFN-EP 的焊膏量與散熱鋪銅由 G3（pcb-agent）處理。
