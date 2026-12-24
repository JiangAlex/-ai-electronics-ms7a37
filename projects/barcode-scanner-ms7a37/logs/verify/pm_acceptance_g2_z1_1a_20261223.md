# G2 分棒 1a（Z1_Power）驗收紀錄與失效分析

日期：2026-12-23
PM：orgarch-pm（AI 電子產品研發工作站 主 Agent）
對象：`ms7a37-g2-z1-1a`（queue request `logs/queue/requests/ms7a37-g2-z1-1a.json`）
結果：**不予通過（failed）**。畫圖本身成功，但電路拓撲錯誤（雙電感），且 QA 證據格式兩次不合格。

本文件是 PM 的驗收紀錄，不是專業產物。專業畫圖與讀回由 RD 執行，PM 只做派工與驗收。

---

## 1. 已實際完成的部分（證據）

### 1.1 結果檔（sch_draw 產出）
- `projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_z1_power_spec_v0.1_20261223.result.json`
- `ok=true`、`consistent=ok`、`persist=ok`、`problems=[]`、`pins_not_in_spec=[]`
- 57 條導線、57 條 nets。

### 1.2 磁碟頁面
- `/home/alex_chiang/Documents/EasyEDA-Pro/projects/barcode-scanner-ms7a37-g2-draft/sch/Schematic2/Z1_Power.esch2`
- 38 個非空 COMPONENT＝1 圖框 ＋ 18 個正式元件 ＋ 19 個電源／接地符號。
- 21 個 WIRE 群組、110 條 LINE。
- 18 個 spec refdes 全數到位；10 個料號全數到位。
- 其餘 7 頁（Z2～Z7、P1）未被污染，仍只有圖框。

### 1.3 全腳讀回
- `projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_readback_all_pins_v0.1_20261223.md`
- EasyEDA 原生 `sch_Netlist.getNetlist()` 讀回 62 腳，與設計網表逐腳一致。
- nc 腳：U3-14（PG）、J5-3、J5-4。

### 1.4 PM 獨立驗證（磁碟層，不依賴 RD 自報）
工具：`projects/barcode-scanner-ms7a37/logs/verify/check_eda_z1_wires.py`（v6）、`calibrate_z1_wire_probe.py`、`count_netlist_pins.py`

- 21/21 個 WIRE 群組至少一端落在元件腳上，0 個懸空群組。
- 幾何座標模型由 `probe_eda_z1_geometry.py` 實測校準：92 個端點距離為 0（精確命中）。
- 雙向校準：好版 PASS；將全部 LINE 平移製造壞版 → 驗證器判 CHECK（rc=2）。校準通過。
- 網表 pins 條目實測 176 筆，nc 34 筆。

### 1.5 圖面證據的已知缺陷
- `sch_draw.py` 內建的 canvas 截圖會抓到尚未 repaint 的舊畫面，本棒顯示的是其他電路。
- RD 已改用 `tools/scripts/sch_export_png.py` 的原廠匯出圖覆蓋同名 PNG，因此現在的 PNG 才是真正的 Z1_Power。
- **結論：`sch_draw.py` 自動產生的 PNG 目前不能當圖面證據；圖面證據一律用原廠匯出圖。** 此為待修工具缺陷，列入下一棒注意事項。

---

## 2. 不予通過的原因

### 2.1 根本原因：電感拓撲錯誤（老闆 2026-12-23 裁示，D-028）

原本的設計網表是**雙電感**拓撲：

| 網路 | 原接法 | 裁示後正確接法 |
|---|---|---|
| VBAT | L1-1 | 直接接 U3 之 VINA（腳 1）、VIN（腳 10、11）、EN（腳 12）與輸入電容 |
| IND_L1 | L1-2 | L1-1（電感接在 U3 的 L1 腳 8、9 側） |
| IND_L2 | L2-1 | L1-2（電感接在 U3 的 L2 腳 6、7 側） |
| SYS_3V3 | L2-2 | 直接接 U3 之 VOUT（腳 4、5）與輸出電容、R1 |

老闆裁示（TPS63020 為 buck-boost）：1.5 µH 電感接在 IC 的 L1 腳與 L2 腳之間才是對的。故只留一顆 L1（C316358），刪除 L2，VBAT 與 SYS_3V3 不再經過電感。

已落 D-028（`projects/barcode-scanner-ms7a37/DECISIONS.md`）。

### 2.2 這個錯誤為什麼漏掉

三層檢查都只驗「圖與網表一致」，沒有驗「電路本身對不對」：

1. **RD 自己的報告已寫到但沒有當成問題提出。**
   `g2_z1_power_report_v0.1_20261223.md` 第 75 行寫著「網表為雙電感拓撲，兩顆同料號」，語氣是陳述而非懷疑。
2. **consistent: ok、QA、PM 的磁碟驗證都只比對圖與網表。**
   這是三層檢查共同的方法限制：它們證明「畫出來的等於要求的」，不證明「要求本身是對的」。
3. **G2 計畫裡的「Datasheet 逐腳比對」這一步還沒做。**
   那一步才會發現電感接法與 TPS63020 典型電路不符。

### 2.3 附帶發現：老闆已自行核對的項目
- VINA、GND、FB、VOUT、VIN、PGND 的接法看起來合理。
- FB 分壓 R1 1 MΩ ＋ R2 180 kΩ，以 VFB 0.5 V 估算約 3.28 V。
- **尚未驗證**：EN（腳 12）接 VBAT、PS/SYNC（腳 13）接 GND 的極性。

---

## 3. 對 QA 證據格式的處理

QA 兩輪都被 queue 的證據規則退件：

1. 第一輪：實質檢查大致通過，但兩個 pass 的 evidence 沒寫絕對路徑與行號。
2. 第二輪（重寫版）：格式合格，但實質 fail 一項——產出檔沒有明寫 INTERFACES.md 需更新哪一列。

補充記錄：QA 曾在 `logs/queue/ms7a37-g2-z1-1a/03_g2-z1-power-qa-1r.log` 卡在一個唯讀 shell for-loop 指令（Tirith 判為 nested executable body）。PM 以
`python3 tools/scripts/relay_queue.py approve --choice once` 放行該次（內容只是對 4 個已知檔案 `grep -c "INTERFACES"`，無副作用）。

教訓：新棒次的 request 必須在交棒稿要求裡就寫死「INTERFACES.md 需更新：網表（Netlist）-> …；EasyEDA 專案 -> …；BOM 草稿 -> …」的完整三段文字，避免 QA 因「沒明寫哪一列」退件。

---

## 4. 已派出的重工

Request：`logs/queue/requests/ms7a37-g2-z1-1a-fix.json`
Queue 名稱：`ms7a37-g2-z1-1a-fix`
負責角色：`ms7a37-rd`（1 棒，timeout 2400s，max_turns 60）

本棒內容：
1. **先做**對照 `01_research/drafts/tps63020_ds.txt` 的 TPS63020 典型電路，逐腳核對 U3，重點查 EN（腳 12）與 PS/SYNC（腳 13）。若與 D-028 不一致則停下回報，不得自行改裁示或改其它腳。
2. 網表原地更新（176→174 筆 pins，nc 34 筆不變），改前備份到 `logs/bak/`。
3. spec 另存 v0.2，parts 17 個，刪掉 L2，L1 改接到 U3 的 L1 腳與 L2 腳之間。
4. EasyEDA 只清 Z1 的 region（`clear_region.js`，x1=435 y1=2780 x2=1580 y2=3240）再重畫，不動其他頁。
5. 圖面證據改用 `sch_export_png.py` 原廠匯出圖。
6. 交棒稿寫「Z2 以後每頁畫圖前先寫 IC 腳位對照 datasheet 典型電路」。

---

## 5. PM 驗收門檻（本棒完成後 PM 逐條實測）

1. 網表 pins 條目＝174 筆，nc＝34 筆不變。
2. `result.json`：`ok=true`、`consistent=ok`、`problems=[]`、`pins_not_in_spec=[]`。
3. 磁碟 `Z1_Power.esch2` 帶 refdes 的正式元件＝17 個；L2 不見；L1 只剩一顆。
4. 全腳讀回＝60 腳，逐腳與設計網表一致（少掉的正是 L2 的 2 腳）。
5. 圖面證據 PNG 存在且為原廠匯出圖。
6. BOM：C316358 由 2 顆改為 1 顆。

---

## 6. 待老闆裁示（不影響本棒執行，於 Z2 之前彙整）

1. J5 新選料號 `C2842697`（PH2.0 臥貼 2P）——G1 原本沒有。
2. C14 新選料號 `C54916820`（10 µF/10 V X5R 0805）——G1 原本沒有。
3. SW1 實體是否確為 4 腳 SPST（網表 4 腳 vs G1 單刀單擲）。
4. C18～C21 四顆 0.1 µF 在 G1 沒有對應條目，RD 沿用 `C1591`。
5. SYS_3V3、VBAT 目前畫成電源符號，跨頁連接規則尚未統一。
6. J5 是電池接點還是電池座；若為電池座，封裝可能需調整。
7. J5-3／J5-4 是否正確判為 nc。
8. C17／C22／C23 的頁面歸屬。
9. G1 架構文件與設計網表的 R3／R4／R8／R9 位號差異——Z2 起以網表為準。
10. 本棒未做 ERC、未做 Datasheet 逐腳比對、未確認庫存與價格。
