# G2 Z4_Scan 全腳讀回比對 v0.1（草稿）

專案：barcode-scanner-ms7a37　關卡：G2　日期：2026-12-23　棒次：ms7a37-g2-z3z4-batch2
EasyEDA 專案：`/home/alex_chiang/Documents/EasyEDA-Pro/projects/barcode-scanner-ms7a37-g2-draft`
原理圖頁：Z4_Scan，pageUuid `f2abb3e1fe2df8f9`
session：`657f7ca9-e50c-4337-923a-ea0ad51e76e8`
設計網表：`/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/design_netlist_g2_v0.1_20261223.json`（v0.2，2026-12-23）
讀回方式：MCP `easyeda_pro_call`（`path: "invoke"`，`input.session` 為上述 session，`input.code` 先 `openDocument(f2abb3e1fe2df8f9)` 再 `eda.sch_Netlist.getNetlist()`），於 2026-12-23 執行。

## 1. EasyEDA 回傳原文

```json
{
  "ok": true,
  "path": "invoke",
  "data": {
    "page": "f2abb3e1fe2df8f9",
    "componentsOnPage": 32,
    "parts": {
      "J2": {
        "1":  { "net": "SYS_3V3",  "name": null, "num": null },
        "2":  { "net": "GND",      "name": null, "num": null },
        "3":  { "net": "SCAN_TX",  "name": null, "num": null },
        "4":  { "net": "SCAN_TX_ESP", "name": null, "num": null },
        "5":  { "net": "SCAN_TRIG", "name": null, "num": null },
        "6":  { "net": "", "name": null, "num": null },
        "7":  { "net": "", "name": null, "num": null },
        "8":  { "net": "", "name": null, "num": null },
        "9":  { "net": "", "name": null, "num": null },
        "10": { "net": "", "name": null, "num": null },
        "11": { "net": "", "name": null, "num": null },
        "12": { "net": "", "name": null, "num": null }
      },
      "R9": {
        "1": { "net": "SCAN_TX",    "name": null, "num": null },
        "2": { "net": "SCAN_TX_DIV", "name": null, "num": null }
      },
      "R10": {
        "1": { "net": "SCAN_TX_DIV", "name": null, "num": null },
        "2": { "net": "GND",         "name": null, "num": null }
      },
      "R8": {
        "1": { "net": "SCAN_TRIG_ESP", "name": null, "num": null },
        "2": { "net": "SCAN_TRIG",     "name": null, "num": null }
      }
    }
  }
}
```

（`componentsOnPage: 32` 為 `getNetlist()` 回傳之整個 schematic 的元件總數，非本頁元件數；本頁元件為 4 顆，已在下方逐腳列出。）

## 2. 逐腳比對（EasyEDA 讀回 vs 設計網表）

### 2.1 J2 = AM-PM2.54-V10-1*12P（C55020531，單排 12P 2.54 mm 直插）

| 腳 | 設計網表 | EasyEDA 讀回 | 結果 |
|---|---|---|---|
| J2-1 | SYS_3V3 | SYS_3V3 | ✔ |
| J2-2 | GND | GND | ✔ |
| J2-3 | SCAN_TX | SCAN_TX | ✔ |
| J2-4 | SCAN_TX_ESP | SCAN_TX_ESP | ✔ |
| J2-5 | SCAN_TRIG | SCAN_TRIG | ✔ |
| J2-6 | nc | （空字串） | ✔ |
| J2-7 | nc | （空字串） | ✔ |
| J2-8 | nc | （空字串） | ✔ |
| J2-9 | nc | （空字串） | ✔ |
| J2-10 | nc | （空字串） | ✔ |
| J2-11 | nc | （空字串） | ✔ |
| J2-12 | nc | （空字串） | ✔ |

腳名對照來源：`sch_draw.py --pins C55020531` 於本頁實測，EasyEDA 原廠 symbol 的 pin name 為 1～12，與網表的位號一致。

### 2.2 R8 = RC0603FR-071KL 1 kΩ（C22548）

| 腳 | 設計網表 | EasyEDA 讀回 | 結果 |
|---|---|---|---|
| R8-1 | SCAN_TRIG_ESP | SCAN_TRIG_ESP | ✔ |
| R8-2 | SCAN_TRIG | SCAN_TRIG | ✔ |

### 2.3 R9 = RC0603FR-0710KL 10 kΩ（C98220，**預留暫定值**）

| 腳 | 設計網表 | EasyEDA 讀回 | 結果 |
|---|---|---|---|
| R9-1 | SCAN_TX | SCAN_TX | ✔ |
| R9-2 | SCAN_TX_DIV | SCAN_TX_DIV | ✔ |

### 2.4 R10 = RC0603FR-0710KL 10 kΩ（C98220，**預留暫定值**）

| 腳 | 設計網表 | EasyEDA 讀回 | 結果 |
|---|---|---|---|
| R10-1 | SCAN_TX_DIV | SCAN_TX_DIV | ✔ |
| R10-2 | GND | GND | ✔ |

**合計 18 支腳（J2 12 + R8 2 + R9 2 + R10 2）全部與設計網表一致；無任何一支落到別的網路；J2-6～J2-12 讀回皆無網路名，與網表的 nc 一致。**

## 3. sch_draw.py 自檢結果（同一頁、同一 session）

`g2_z4_scan_spec_v0.1_20261223.result.json`：
- `ok: true`、`problems: []`、`consistent: "ok"`、`persist: "ok"`
- `parts: ["J2","R10","R8","R9"]`、`nets: 7`、`wires: 15`、`power_symbols: 1`、`ground_symbols: 2`、`labels: 5`
- `label_fallback: []`（沒有任何一條網路退化成「只有 stub + 標籤」）
- `pins_not_in_spec: []`

七條網路：SYS_3V3、GND、SCAN_TX、SCAN_TX_ESP、SCAN_TRIG、SCAN_TRIG_ESP、SCAN_TX_DIV。

## 4. 磁碟檔證據（EasyEDA 專案 .esch2 實查）

檔案：`/home/alex_chiang/Documents/EasyEDA-Pro/projects/barcode-scanner-ms7a37-g2-draft/sch/Schematic2/Z4_Scan.esch2`
- Designator 屬性實查：J2、R8、R9、R10（詳見 Z4 報告 §5）。
- 料號 META 實查：AM-PM2.54-V10-1*12P / C55020531、RC0603FR-071KL / C22548、RC0603FR-0710KL / C98220。

## 5. 圖面證據

- 原廠匯出 PNG：`/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_z4_scan_spec_v0.1_20261223.png`
  來源：`sch_export_png.py --session 657f7ca9-e50c-4337-923a-ea0ad51e76e8 --project barcode-scanner-ms7a37 --page Z4 --width 1600`，原始檔在 `02_schematic/drafts/hd/20261223/Z4_Scan.png`。
- 圖面自檢限制：**vision 讀圖會誤讀位號與料號**，故位號／料號／阻值證據一律以 `sch_draw.py --pins` 量測、`result.json` 的 bom 欄、`.esch2` grep 與 `getNetlist` 讀回為準；PNG 僅用於看線條擁擠與空白。

## 6. 本頁的誠實界線

1. **J2-1～J2-5 對應到 QL3301L 模組的哪一腳，未驗證。** 讀回只證明「圖上的連接與設計網表一致」，不證明「與模組實體一致」。QL3301L 原廠手冊未取得（G2-1）。
2. **R9／R10 的 10 kΩ 為預留暫定值**，分壓比未定義（D-003 探針未完成）。讀回一致 ≠ 分壓比正確。
3. J2 料號 C55020531 為本棒依 EasyEDA 官方庫實查選出的候選（單排 12P、2.54 mm、直插、額定 3 A），**最終型式（排針 or 座）待模組外形確認**。
4. 未驗證 QL3301L 的碼制清單、掃碼成功率、工作電流、TX 閘置電位——D-003 明載探針完成前不定案。
