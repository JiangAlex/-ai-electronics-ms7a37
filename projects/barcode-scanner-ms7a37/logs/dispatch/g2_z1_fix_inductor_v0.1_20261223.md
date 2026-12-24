# G2 Z1 修正單：TPS63020 電感改為單顆接在 L1 與 L2 腳之間（v0.1，草稿，待 PM 派工）

專案：barcode-scanner-ms7a37　日期：2026-12-23　撰寫：Kiro　老闆確認：「1.5 µH 電感接在 IC 的 L1 腳和 L2 腳之間才是對的」
對象：ms7a37-pm（派工）、ms7a37-rd（執行）。我沒有修改任何網表、spec、EasyEDA 檔案。

## 1. 問題

TPS63020 是單電感升降壓，一顆 1.5 µH 電感接在 IC 的 L1 腳（8、9）與 L2 腳（6、7）之間（`01_research/drafts/tps63020_ds.txt` 第 52 行、第 722-732 行典型電路；腳位表第 247-248 行）。

目前的 `design_netlist_g2_v0.1_20261223.json` 是兩顆電感，各接到電源的一端，IC 的 L1 與 L2 腳之間沒有電感：

| 位置 | 現況 |
|---|---|
| 網表第 30 行 | `"L1-1": "VBAT", "L1-2": "IND_L1"` |
| 網表第 31 行 | `"L2-1": "IND_L2", "L2-2": "SYS_3V3"` |
| spec 第 7-8 行 | 兩顆 C316358（L2、L1） |
| spec 第 27-28 行 | 同網表 |

G1 §9.1 與選型表只有一顆電感（SWPA4030S1R5MT，C316358），沒有 `IND_L1`／`IND_L2` 這兩個網路，這兩個網路是 G2 網表自己加的。RD 的報告 `g2_z1_power_report_v0.1_20261223.md` 第 75 行有寫「網表為雙電感拓撲，兩顆同料號」，但沒有當成問題提出。

為什麼沒被抓到：`sch_draw.py` 的 `consistent: ok`、QA、PM 的磁碟驗證，檢查的都是「圖與網表一致」，不判斷電路是否正確。G2 計畫中的「Datasheet 逐腳比對」還沒做，那一步才會發現。

## 2. 正確的接法

- 只留一顆電感：**L1，C316358**。
- `L1-1 = IND_L1`、`L1-2 = IND_L2`。IND_L1 接 U3 腳 8、9；IND_L2 接 U3 腳 6、7。
- **刪除 L2。** VBAT 與 SYS_3V3 不經過電感：VBAT 仍接 U3 的 VINA（腳 1）、VIN（腳 10、11）、EN（腳 12）與輸入電容；SYS_3V3 仍接 U3 的 VOUT（腳 4、5）與輸出電容、R1。

## 3. 要改的檔案與預期結果（RD 執行）

1. **設計網表** `02_schematic/drafts/design_netlist_g2_v0.1_20261223.json`
   - 第 30 行改為 `"L1-1": "IND_L1", "L1-2": "IND_L2"`；刪除第 31 行（L2）。
   - 改完後 `pins` 條目從 176 減為 174。版本號與日期照既有規則處理，原檔先備份到 `logs/bak/`。
2. **Z1 spec** `g2_z1_power_spec_v0.1_20261223.json`
   - 刪除 `parts` 中的 L2（第 7 行）；L1 改到 U3 的 L1 腳與 L2 腳之間的位置，重新排版。
   - `nets` 第 27-28 行改成與網表一致。
   - `external` 只留真正跨頁的網路；`IND_L1`、`IND_L2` 現在都在本頁內，是否還要列由 RD 判斷並說明。
3. **EasyEDA Z1_Power 頁**（pageUuid `c1677f317d802079`）
   - 用 recipe 的重畫流程：`tools/easyeda/clear_region.js` 只清 Z1 的區塊（原 region 在 `g2_z1_power_spec_v0.1_20261223.result.json` 的 `region`：[435, 2780, 1580, 3240]），再用 `sch_draw.py --netlist` 重畫。**只動 Z1，不要動其他頁。**
4. **讀回與驗收**
   - 全腳讀回預期從 62 腳減為 60 腳（少 L2 的 2 腳）。
   - 重新比對 `result.json`（`ok`、`consistent`、`problems`）、磁碟檔的存活元件數（正式元件 18 → 17）、全腳讀回。
   - 圖面證據用 `sch_export_png.py`，不用 `sch_draw.py` 自動產生的 PNG。
5. **文件**：更新 `g2_readback_all_pins_v0.1_20261223.md`、`g2_z1_power_report_v0.1_20261223.md`（第 75 行與 BOM）；BOM 的 C316358 由 2 顆改為 1 顆。
6. **PM**：QA 通過後才更新 `INTERFACES.md` 的網表、EasyEDA 專案、BOM 草稿三列（這些列還不應該指向舊網表）。

## 4. 修正時一併做（避免同類問題）

- 在本單的修正中，RD 要**先對照 datasheet 典型電路**（`tps63020_ds.txt` 第 722 行附近）逐腳檢查 U3，結果寫進報告。
- 我只看了 U3 的接法是否與典型電路相符，**沒有做完整驗證**：U3 的 VINA、GND、FB、VOUT、VIN、EN、PS/SYNC、PGND 看起來合理；FB 分壓 R1 1 MΩ／R2 180 kΩ 以 VFB＝0.5 V 估算約為 3.28 V。EN（腳 12）接 VBAT、PS/SYNC（腳 13）接 GND 的極性與條件，我沒有對照 datasheet 驗證，RD 要查。
- Z2 以後每一頁的 spec，在畫圖前先寫「IC 腳位對照 datasheet 典型電路」一小段，不只比對圖與網表。

## 5. 還沒驗證的事

- 這個修正尚未執行，EasyEDA 的 Z1 目前仍是雙電感版本。
- 「少 2 腳、少 1 顆」是依網表計算的預期值，尚未實際讀回。
- 舊的 QA 報告與 PM 驗收紀錄是針對雙電感版本，修正後要重新驗收。
