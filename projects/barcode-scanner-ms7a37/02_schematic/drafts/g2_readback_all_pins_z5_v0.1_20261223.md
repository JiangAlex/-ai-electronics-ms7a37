# G2 Z5_SD 讀回全部腳位（readback）v0.1

專案：barcode-scanner-ms7a37　關卡：G2（草稿，前置 G1 已批准）　日期：2026-12-24
EasyEDA 專案路徑：`/home/alex_chiang/Documents/EasyEDA-Pro/projects/barcode-scanner-ms7a37-g2-draft`
原理圖頁：Z5_SD　pageUuid：`60ac0ad7f39f5316`
session：`657f7ca9-e50c-4337-923a-ea0ad51e76e8`
讀回 API：`eda.sch_Netlist.getNetlist()`（經 MCP `easyeda_pro_call`，path=`invoke`，codeFile=`tools/easyeda/check.js`）
設計網表：`design_netlist_g2_v0.2_20261223.json`（PROPOSED 版，理由見 Z5 報告 §7 #1）

> 註：`check.js` 讀回的是**整個 EasyEDA 專案**（Z1～Z6 已畫的頁一併回傳）。本棒只驗收 Z5_SD 頁的 3 顆元件（J3、R11、R12），其餘元件屬 Z1～Z4／Z6，不在本棒驗收範圍。

## 1. 讀回原文：Z5_SD 頁元件之全部腳位（`pinNets`，逐腳原文，取自 check.js 回傳）

```json
{
  "J3-1": "",
  "J3-2": "SD_D3",
  "J3-3": "SD_CMD",
  "J3-4": "SYS_3V3",
  "J3-5": "SD_CLK",
  "J3-6": "GND",
  "J3-7": "SD_D0",
  "J3-8": "",
  "J3-9": "SD_DET",
  "J3-10": "GND",
  "R11-1": "SYS_3V3",
  "R11-2": "SD_D3",
  "R12-1": "SYS_3V3",
  "R12-2": "SD_DET"
}
```

腳數：J3 10 腳、R11 2 腳、R12 2 腳，合計 **14 腳全部讀回**。空字串 `""` 表示該腳未接（nc）。

## 2. 與設計網表逐腳對照（design_netlist_g2_v0.2_20261223.json）

| 位號-腳 | 讀回網路 | 網表（v0.2） | 判定 |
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

結論：**Z5_SD 頁 14 支實體腳位全部與網表一致，0 支不一致。**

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

### 3.1 與 Z5_SD 相關的 warning 明細（逐條列名）

| # | 規則 | 項目 |
|---|---|---|
| 1 | OBJECTOUTSIDESHEET | J3 |
| 2 | OBJECTOUTSIDESHEET | SD_D3 |
| 3 | OBJECTOUTSIDESHEET | SD_CLK |
| 4 | OBJECTOUTSIDESHEET | SD_D0 |
| 5 | OBJECTOUTSIDESHEET | SD_CMD |
| 6 | OBJECTOUTSIDESHEET | SYS_3V3 |
| 7 | OBJECTOUTSIDESHEET | GND |
| 8 | OBJECTOUTSIDESHEET | GND |

判讀：`OBJECTOUTSIDESHEET` 是整個草稿專案的圖框大小問題（Z1～Z4／Z6 的元件同樣全部被列），**不是接線錯誤**。正式 G2 審查前需把各頁區塊座標移進 A4 圖框（或放大圖框）才能消除此警告。

## 4. 與舊版網表（v0.1）的差異

設計網表 v0.1 另有 `J3-11`～`J3-18` 共 8 支接地腳。**EasyEDA 官方元件庫 C2680620 的符號實查只有 10 腳（腳號 1～10），沒有腳 11～18**，故 v0.1 的這 8 支腳在實體元件上不存在。本棒以 v0.2（移除這 8 腳）為畫圖依據，v0.1 原檔未竄改。

## 5. 重驗證（第二次獨立讀回，2026-12-24）

本棒在寫出上述讀回檔後，又以獨立程式碼再讀一次（僅挑本頁 16 支腳 + 查詢不存在之腳號 + ERC 統計），結果**完全相同**：

```json
{"consistent": "ok",
 "out": {"J3-1":"","J3-2":"SD_D3","J3-3":"SD_CMD","J3-4":"SYS_3V3","J3-5":"SD_CLK",
   "J3-6":"GND","J3-7":"SD_D0","J3-8":"","J3-9":"SD_DET","J3-10":"GND",
   "J3-11":"(no-such-pin)","J3-18":"(no-such-pin)",
   "R11-1":"SYS_3V3","R11-2":"SD_D3","R12-1":"SYS_3V3","R12-2":"SD_DET"},
 "ercPass": true, "ercCount": 147, "shorted": 0}
```

- `J3-11` 與 `J3-18` 明確回報 **`(no-such-pin)`** → **實體元件確實沒有腳 11～18**，再次實證 §4「網表 v0.1 之 J3-11～J3-18 為臆設」之判斷。
- `consistent`＝"ok"、`ercPass`＝true、`shorted`＝0 再次確認。

## 6. 未驗證項目

1. **J3 腳數與腳位功能未經原廠文件驗證**：官方庫對 C2680620 只寫封裝 `SMD`，無腳數／腳位定義；原廠 datasheet（we-online.com）取用回 Access Denied。網表腳位為依 microSD 標準接腳順序之**推定**。
2. **J3 是否含卡片偵測（DET／SWITCH）腳未確認**：C2680620 庫參數無此欄位；替代料 C7498123 寫 `Additional Card Detection Pins: No` 但其符號有 SWITCH 腳，兩者矛盾。
3. **R11／R12 之 10 kΩ 值無 datasheet 計算依據**（Tier C 慣例值，G1 未寫值）。
4. **圖框尺寸**：全專案元件（含 Z1～Z4／Z6）皆被 ERC 判 `OBJECTOUTSIDESHEET`，屬圖框問題，需於正式 G2 審查前處理。
