# G2 Z6_USBC_Charge 讀回全部腳位（readback）v0.1

專案：barcode-scanner-ms7a37　關卡：G2（草稿，前置 G1 已批准）　日期：2026-12-24
EasyEDA 專案路徑：`/home/alex_chiang/Documents/EasyEDA-Pro/projects/barcode-scanner-ms7a37-g2-draft`
原理圖頁：Z6_USBC_Charge　pageUuid：`404619a237ad8c67`
session：`657f7ca9-e50c-4337-923a-ea0ad51e76e8`
讀回 API：`eda.sch_Netlist.getNetlist()`（經 MCP `easyeda_pro_call`，path=`invoke`，codeFile=`tools/easyeda/check.js`）
設計網表：`design_netlist_g2_v0.2_20261223.json`（PROPOSED 版）

> 註：`check.js` 讀回的是**整個 EasyEDA 專案**（Z1～Z6 已畫的頁一併回傳）。本棒只驗收 Z6_USBC_Charge 頁的 7 顆元件（J4、U2、R13、R14、R15、R16、C22），其餘屬 Z1～Z5，不在本棒驗收範圍。

## 1. 讀回原文：Z6_USBC_Charge 頁元件之全部腳位（`pinNets`，逐腳原文，取自 check.js 回傳）

```json
{
  "J4-A1B12": "GND",
  "J4-A4B9": "USB_VBUS",
  "J4-A5": "USB_CC1",
  "J4-A6": "USB_DP",
  "J4-A7": "USB_DM",
  "J4-A8": "",
  "J4-B1A12": "GND",
  "J4-B4A9": "USB_VBUS",
  "J4-B5": "USB_CC2",
  "J4-B6": "USB_DP",
  "J4-B7": "USB_DM",
  "J4-B8": "",
  "J4-13": "GND",
  "J4-14": "GND",
  "J4-15": "GND",
  "J4-16": "GND",
  "U2-1": "CHG_STAT",
  "U2-2": "GND",
  "U2-3": "VBAT",
  "U2-4": "USB_VBUS",
  "U2-5": "$7N38",
  "R13-1": "USB_CC1",
  "R13-2": "GND",
  "R14-1": "USB_CC2",
  "R14-2": "GND",
  "R15-1": "SYS_3V3",
  "R15-2": "CHG_STAT",
  "R16-1": "$7N38",
  "R16-2": "GND",
  "C22-1": "USB_VBUS",
  "C22-2": "GND"
}
```

腳數：J4 16 腳、U2 5 腳、R13／R14／R15／R16 各 2 腳、C22 2 腳，合計 **31 腳全部讀回**。空字串 `""` 表示該腳未接（nc）。

**內部網路名對照（本頁內部連線，EasyEDA 自動編號）**

| 內部名 | 對應設計網路名 | 該網路上的腳 |
|---|---|---|
| `$7N38` | CHG_PROG | U2-5、R16-1 |

- `USB_CC1`／`USB_CC2`／`CHG_STAT` 在本頁各出現在一對腳上，且已列入 spec 的 `external` 清單，故 sch_draw 以網路標籤連接 → 讀回為**命名網路**。
- `CHG_PROG`（U2-5 與 R16-1）**未列入 spec 的 `external` 清單**（本棒 spec 的 external 為 `CHG_STAT, VBAT, USB_DP, USB_DM, USB_CC1, USB_CC2`），故 sch_draw 以實體導線直接連接 U2-5 ↔ R16-1，EasyEDA 對這條頁內私有網路自動指派內部名 **`$7N38`**（讀回原文即為 `$7N38`）。
- **判定：接線正確** —— U2-5 與 R16-1 讀回為**同一個網路**（同為 `$7N38`），即 PROG ↔ RPROG 之連接存在且唯一。此為 EasyEDA 對頁內私有網路的呈現方式，非接線錯誤（sch_draw 回報 `consistent: ok`、`problems: []`）。若後續要讓此網路在跨頁時以名稱出現，可將 `CHG_PROG` 加入 spec 的 `external` 清單後重畫；本棒未變更，因 G1／網表未要求 PROG 跨頁。

## 2. 與設計網表逐腳對照（design_netlist_g2_v0.2_20261223.json）

| 位號-腳 | 讀回網路 | 網表（v0.2） | 判定 |
|---|---|---|---|
| J4-A1B12 | GND | GND | 一致 |
| J4-A4B9 | USB_VBUS | USB_VBUS | 一致 |
| J4-A5 | USB_CC1 | USB_CC1 | 一致 |
| J4-A6 | USB_DP | USB_DP | 一致 |
| J4-A7 | USB_DM | USB_DM | 一致 |
| J4-A8 | （空） | nc | 一致 |
| J4-B1A12 | GND | GND | 一致 |
| J4-B4A9 | USB_VBUS | USB_VBUS | 一致 |
| J4-B5 | USB_CC2 | USB_CC2 | 一致 |
| J4-B6 | USB_DP | USB_DP | 一致 |
| J4-B7 | USB_DM | USB_DM | 一致 |
| J4-B8 | （空） | nc | 一致 |
| J4-13 | GND | GND | 一致 |
| J4-14 | GND | GND | 一致 |
| J4-15 | GND | GND | 一致 |
| J4-16 | GND | GND | 一致 |
| U2-1 | CHG_STAT | CHG_STAT | 一致 |
| U2-2 | GND | GND | 一致 |
| U2-3 | VBAT | VBAT | 一致 |
| U2-4 | USB_VBUS | USB_VBUS | 一致 |
| U2-5 | $7N38 | CHG_PROG | 一致（內部網路名） |
| R13-1 | USB_CC1 | USB_CC1 | 一致 |
| R13-2 | GND | GND | 一致 |
| R14-1 | USB_CC2 | USB_CC2 | 一致 |
| R14-2 | GND | GND | 一致 |
| R15-1 | SYS_3V3 | SYS_3V3 | 一致 |
| R15-2 | CHG_STAT | CHG_STAT | 一致 |
| R16-1 | $7N38 | CHG_PROG | 一致（內部網路名） |
| R16-2 | GND | GND | 一致 |
| C22-1 | USB_VBUS | USB_VBUS | 一致 |
| C22-2 | GND | GND | 一致 |

結論：**Z6_USBC_Charge 頁 31 支實體腳位全部與網表一致，0 支不一致。**

## 3. ERC（`eda.sch_Drc.check`）讀回原文摘要

```json
{
  "consistent": "ok",
  "ercPass": true,
  "ercCount": 147,
  "shorted": 0
}
```

- `consistent`＝"ok"（EasyEDA v4.1.118+ 之 `waitForAllDocsConsistent`）。
- `ercPass`＝**true**。
- `shorted`＝**0**（`GLOBALNETSHORTED` 數量為 0，無任何網路互短）。
- `ercCount`＝147 筆，全部為 **warning**，規則只有兩種：
  1. `OBJECTOUTSIDESHEET`（元件／網路超出圖框）：約 137 筆。
  2. `SHOWDANDLING`（顯示設定相關）：10 筆。
- **無任何 error 級項目，無 net short。**

### 3.1 與 Z6_USBC_Charge 相關的 warning 明細（逐條列名）

| # | 規則 | 項目 |
|---|---|---|
| 1 | OBJECTOUTSIDESHEET | J4 |
| 2 | OBJECTOUTSIDESHEET | USB_DP |
| 3 | OBJECTOUTSIDESHEET | USB_DM |
| 4 | OBJECTOUTSIDESHEET | USB_VBUS |
| 5 | OBJECTOUTSIDESHEET | SYS_3V3 |
| 6 | OBJECTOUTSIDESHEET | GND |
| 7 | OBJECTOUTSIDESHEET | GND |

判讀：`OBJECTOUTSIDESHEET` 是整個草稿專案的圖框大小問題（Z1～Z5 的元件同樣全部被列），**不是接線錯誤**。正式 G2 審查前需把各頁區塊座標移進 A4 圖框（或放大圖框）才能消除此警告。

## 3.2 重驗證（第二次獨立讀回，2026-12-24）

本棒在寫出上述讀回檔後，又以獨立程式碼再讀一次（僅挑本頁 31 支腳 + ERC 統計），結果**完全相同**：

```json
{"consistent": "ok",
 "out": {"J4-A1B12":"GND","J4-A4B9":"USB_VBUS","J4-A5":"USB_CC1","J4-A6":"USB_DP","J4-A7":"USB_DM","J4-A8":"",
   "J4-B1A12":"GND","J4-B4A9":"USB_VBUS","J4-B5":"USB_CC2","J4-B6":"USB_DP","J4-B7":"USB_DM","J4-B8":"",
   "J4-13":"GND","J4-14":"GND","J4-15":"GND","J4-16":"GND",
   "U2-1":"CHG_STAT","U2-2":"GND","U2-3":"VBAT","U2-4":"USB_VBUS","U2-5":"$7N38",
   "R13-1":"USB_CC1","R13-2":"GND","R14-1":"USB_CC2","R14-2":"GND",
   "R15-1":"SYS_3V3","R15-2":"CHG_STAT","R16-1":"$7N38","R16-2":"GND",
   "C22-1":"USB_VBUS","C22-2":"GND"},
 "ercPass": true, "ercCount": 147, "shorted": 0}
```

`consistent`＝"ok"、`ercPass`＝true、`shorted`＝0 再次確認。

## 4. 未驗證項目

1. **USB D+/D− 是否需要 ESD 保護元件**：G1 未選 ESD 元件，本頁照網表未加入。USB-C 外露接腳在插拔時直接暴露於人體靜電，是本頁最大的未驗證風險項。
2. **CHG_STAT 未接到 ESP32-S3**：網表中 CHG_STAT 只有 U2-1 與 R15-2 兩點，韌體無從得知充電狀態。
3. **USB-C 5.1 kΩ Rd 之規格依據**：本棒未取得 USB Type-C 規格書原文（`01_research/drafts/usbtypec_spec.txt` 為 USB-IF 404 頁面；TI ST AN5126 / AN5606 抽取文字中亦無 Rd 數值表），5.1 kΩ 為 USB-C sink 端通用慣例值（Tier C）。
4. **VBAT 側去耦電容**：MCP73831 datasheet §3.2 要求 VBAT 對 VSS 最小 4.7 µF 以確保電池拔除時迴路穩定；網表中 VBAT 的去耦（C10／C11／C14 各 10 µF）在 Z1_Power 頁，本棒未在 Z6 頁重複放置，是否需就近再加一顆 4.7 µF 待 PM／老闆裁示。
5. **R15 之 10 kΩ**：Tier C 慣例值（G1 未寫值），未依 datasheet 之 ISOURCE 35 mA 上限做除錯計算之外的最佳值挑選。
