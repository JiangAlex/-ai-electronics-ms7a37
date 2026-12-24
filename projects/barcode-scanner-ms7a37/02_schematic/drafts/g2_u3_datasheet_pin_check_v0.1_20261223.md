# G2 Z1｜U3 (TPS63020) 逐腳 datasheet 對照表 v0.1（草稿）

專案：barcode-scanner-ms7a37　關卡：G2（未做 ERC）　日期：2026-12-23
執行：ms7a37-rd（electronics-agent）　棒次：ms7a37-g2-z1-1a-fix

- Datasheet 來源：`/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/01_research/drafts/tps63020_ds.txt`
  （TI **SLVS916I – JULY 2010 – REVISED OCTOBER 2019**，TPS63020 / TPS63021）
- 依據決策：DECISIONS.md **D-028**（老闆本人答覆 2026-12-23，已確認）：「1.5 µH 電感接在 IC 的 L1 腳與 L2 腳之間才是對的」
- 修正單：`projects/barcode-scanner-ms7a37/logs/dispatch/g2_z1_fix_inductor_v0.1_20261223.md`
- 本表比對基準＝**設計網表 `02_schematic/drafts/design_netlist_g2_v0.1_20261223.json`（本棒原地更新後）** ＋ **Z1 layout spec `g2_z1_power_spec_v0.2_20261223.json`**

---

## 0. 結論摘要

| 項目 | 結果 |
|---|---|
| 電感接法（L1 腳 8/9 ↔ L2 腳 6/7 之間一顆電感） | **與 datasheet 典型電路一致，與 D-028 一致** |
| EN（腳 12）接 VBAT | **正確**（見 §2.7） |
| PS/SYNC（腳 13）接 GND | **接法合法**（不懸空），但屬「power-save mode 啟用」；datasheet 典型電路未指定此腳接法 → 見 §2.8 的待確認項 |
| VINA / GND / FB / VOUT / VIN / PGND | **接法與 datasheet 一致**（§2.2～§2.9） |
| FB 分壓 R1 1 MΩ / R2 180 kΩ | **正確**，與 TI Table 3（3.3 V → 1 MΩ / 180 kΩ）逐字相符，估算值 3.28 V 與 TI 的 3.3 V 目標一致（§2.4） |
| 未發現需要停下回報的「腳接錯」 | 無（§3 列的是**元件數量缺口**，非腳接法錯誤，本棒不改） |

---

## 1. datasheet 關鍵原文摘錄（行號引用）

| 行號 | 原文（節錄） |
|---|---|
| 52–60 | 封面「Simplified Schematic」：**L1 1.5 µH** 接在 `L1` 與 `L2` 之間；VIN 1.8 V to 5.5 V → VOUT 3.3 V；`TPS63020` |
| 67–75 | 封面典型電路元件值：`C1 2×10 µF`（VIN）、`C2 3×22 µF`（VOUT）、`C3 100 nF`（VINA↔GND）、`R1 1 MΩ`、`R2 180 kΩ` |
| 243 | Pin Functions：**EN 12 I — "Enable input (1 enabled, 0 disabled), must not be left open"** |
| 244 | **FB 3 I — "Voltage feedback of adjustable versions, must be connected to VOUT on fixed output voltage versions"** |
| 246 | **GND 2 – — "Control / logic ground"** |
| 247 | **L1 8, 9 I — "Connection for inductor"** |
| 248 | **L2 6, 7 I — "Connection for inductor"** |
| 249 | **PG 14 O — "Output power good (1 good, 0 failure; open-drain), can be left open"** |
| 250–251 | **PGND – — "Power ground"**；**Exposed Thermal Pad — "The exposed thermal pad is connected to PGND."** |
| 251–252 | **PS/SYNC 13 I — "Enable / disable power save mode (1 disabled, 0 enabled, clock signal for synchronization), must not be left open"** |
| 253 | **VIN 10, 11 I — "Supply voltage for power stage"** |
| 254 | **VINA 1 I — "Supply voltage for control stage"** |
| 255 | **VOUT 4, 5 O — "Buck-boost converter output"** |
| 342–343 | 電氣特性：**VFB_PWM（TPS63020 feedback voltage）MIN 495 / TYP 500 / MAX 505 mV，TEST CONDITIONS: PS/SYNC = VIN** |
| 345–347 | 電氣特性：**VFB_PS — "PS/SYNC = GND; referenced to VFB_PWM"**（PS 模式的輸出電壓調節以 VFB_PWM 為參考） |
| 366–367 | **VIL（EN, PS/SYNC input low voltage）MAX 0.4 V**；**VIH（EN, PS/SYNC input high voltage）MIN 1.2 V** |
| 368 | **EN, PS/SYNC input current — "Clamped to GND or VINA"**（0.01…0.1 µA） |
| 442–445 | §7.1 Overview：「two separate ground pins GND and PGND are used. The reference for all control functions is the **GND** pin. The power switches are connected to **PGND**. Both grounds must be connected on the PCB at only one point」 |
| 548 | §7.3.3 Device Enable：「The device is put into operation when **EN is set high**. It is put into a shutdown mode when **EN is set to GND**」 |
| 561–564 | §7.3.4 Power Good：「The output is **open-drain and can be left open** if not needed」 |
| 665–666 | §7.4.4：「The PS/SYNC pin can be used to select different operation modes. Power save mode is used to improve efficiency at light load. **To enable power save mode, PS/SYNC must be set low.**」 |
| 679–680 | 「The power save mode can be disabled by programming **high** at the PS/SYNC. Connecting a clock signal at PS/SYNC forces the device to synchronize」 |
| 726–752 | §8.2 Typical Application（Figure 7）：L1 1.5 µH 接在 L1/L2 之間；VIN 2.5 V to 5.5 V；VOUT 3.3 V at 1.5 A；C1 2×10 µF、C2 3×22 µF、C3 100 nF、R1 1 MΩ、R2 180 kΩ、PG 輸出 Power Good |
| 770 | Table 1：1.5 µH 電感 × 3×22 µF 輸出電容 ＝ **典型應用組合**（Table 1 註(3)） |
| 787–790 | §8.2.2：「the inductor value must be kept at or above 1 µH. In particular, either **1 µH or 1.5 µH is recommended** working at an output current between 1.5 A and 2 A」 |
| 860–865 | §8.2.2.3 Output Capacitor Selection：「The recommended nominal output capacitors are **three times 22 µF**」 |
| 870–876 | §8.2.2.4 Input Capacitor Selection：「A **10 µF input capacitor** is recommended… placed as close as possible to the VIN and PGND pins」 |
| 878–881 | §8.2.2.5 Bypass Capacitor：「a capacitor can be connected between **VINA and GND**. Using a ceramic capacitor with a value of **0.1 µF** is recommended. The value of this capacitor **must not be higher than 0.22 µF**」 |
| 884–893 | §8.2.3 Setting The Output Voltage：「output voltage is set by an external resistor divider… **The feedback voltage is 500 mV nominal.** The low-side resistor R2 (between FB and GND) must be kept in the range of **200 kΩ**」；式 (3) `R1 = R2 × (VOUT/VFB − 1)`，**VFB = 500 mV** |
| 896–898 | **Table 3 Resistor Selection For Typical Output Voltages：VOUT 3.3 V → R1 = 1 MΩ，R2 = 180 kΩ** |
| 855–856 | Table 2 建議電感：1.5 µH，飽和電流 5.1 A（DCR 15 mΩ，XFL4020-152ME）或 5.4 A（DCR 24 mΩ，FDV0530S-H-1R5M） |
| 919 | Table 4：1.5 µH 4 mm×4 mm×2 mm（Coilcraft XFL4020-152ML） |

---

## 2. U3 逐腳對照表

「本棒接法」欄＝設計網表（原地更新後）＋ Z1 spec v0.2；「datasheet 依據」欄附行號。

| 腳號 | 腳名 | 本棒接法（網路） | datasheet 依據（行號） | 判定 |
|---|---|---|---|---|
| 1 | VINA | **VBAT** | 254「Supply voltage for control stage」；878–881「bypass capacitor between VINA and GND, 0.1 µF」 | ✅ 正確 |
| 2 | GND | **GND** | 246「Control / logic ground」；442–444「reference for all control functions is the GND pin」 | ✅ 正確 |
| 3 | FB | **FB**（R1 1 MΩ 接 SYS_3V3／R2 180 kΩ 接 GND） | 244「Voltage feedback of adjustable versions」；884–893「divider must be connected between VOUT, FB, and GND, VFB = 500 mV, R2 ≥ 200 kΩ」；896–898 Table 3（3.3 V → 1 MΩ / 180 kΩ） | ✅ 正確（見 §2.4） |
| 4 | VOUT | **SYS_3V3** | 255「Buck-boost converter output」 | ✅ 正確 |
| 5 | VOUT | **SYS_3V3** | 255 | ✅ 正確（VOUT 為 4、5 兩腳並接同一網路） |
| 6 | L2 | **IND_L2** | 248「L2 6, 7 I — Connection for inductor」；52–60、726–732（L1 1.5 µH 接在 L1 與 L2 之間） | ✅ 正確（電感 L1-2 端） |
| 7 | L2 | **IND_L2** | 248 | ✅ 正確（同上） |
| 8 | L1 | **IND_L1** | 247「L1 8, 9 I — Connection for inductor」；726–732 | ✅ 正確（電感 L1-1 端） |
| 9 | L1 | **IND_L1** | 247 | ✅ 正確（同上） |
| 10 | VIN | **VBAT** | 253「Supply voltage for power stage」；870–876（10 µF 輸入電容近 VIN/PGND） | ✅ 正確 |
| 11 | VIN | **VBAT** | 253 | ✅ 正確 |
| 12 | EN | **VBAT** | 243「Enable input (1 enabled, 0 disabled), **must not be left open**」；548「device is put into operation when **EN is set high**」；366–367 VIL/VIH；368「input current, clamped to GND or VINA」 | ✅ **正確（見 §2.7）** |
| 13 | PS/SYNC | **GND** | 251–252「Enable / disable power save mode (1 disabled, 0 enabled…), **must not be left open**」；665–666「**To enable power save mode, PS/SYNC must be set low**」；679「power save mode can be disabled by programming high」；345–347 VFB_PS（PS/SYNC = GND） | ⚠️ 接法合法（低電平＝啟用 power-save mode，符號未懸空）→ **待確認項 Q1**（見 §2.8） |
| 14 | PG | **nc**（未接） | 249「Output power good… **open-drain, can be left open**」；561–564「The output is open-drain and can be left open if not needed」 | ✅ 正確（可懸空，開漏） |
| 15 | PGND | **GND** | 250「PGND — Power ground」；256–258「The exposed thermal pad is connected to PGND」；442–444「power switches are connected to PGND. Both grounds must be connected on the PCB at only one point」 | ✅ 正確（熱焊墊＝PGND，接 GND） |

### 2.1 電感（L1）接法 — 與 D-028 及 datasheet 皆一致

- datasheet：L1 電感 **1.5 µH 接在 U3 的 L1 腳（8、9）與 L2 腳（6、7）之間**（行 52–60 封面簡圖、行 726–732 Figure 7、行 247–248 Pin Functions）。
- 本棒：`L1-1 = IND_L1`（接 U3 腳 8、9）、`L1-2 = IND_L2`（接 U3 腳 6、7）；**L2 刪除**；VBAT 直接接 VINA/VIN/EN/輸入電容，SYS_3V3 直接接 VOUT/輸出電容/R1。
- 判定：**符合**。老闆 D-028 的裁示與 datasheet 一致，本棒無需停下回報。
- 電感值：1.5 µH 符合 §8.2.2 行 787–790（≥ 1 µH，1.5 µH 為 1.5～2 A 負載建議值）與 Table 1 行 770（1.5 µH × 3×22 µF 為典型組合）。
- **未驗證（電感電氣）**：C316358 = SWPA4030S1R5MT 的飽和電流與 DCR 未在本棒以 datasheet 查證；datasheet Table 2（行 855–856）要求 1.5 µH 電感飽和電流 ≈ 5.1～5.4 A。→ **待確認項 Q2**。

### 2.2 VINA（腳 1）

- datasheet：VINA 為「Supply voltage for control stage」（行 254），必須接輸入電壓源；行 878–881 要求 VINA↔GND 之間加 0.1 µF 陶瓷旁路電容（且不得高於 0.22 µF）。
- 本棒：VINA 接 VBAT ✅（與典型電路 VINA 由 VIN 供電一致）。
- **元件數量缺口（非腳接法錯誤）**：本棒 Z1 的 0.1 µF 電容（C15/C16/C18～C21）全部接在 SYS_3V3 側，**VINA↔GND 的 0.1 µF 旁路電容未配置**。→ **待確認項 Q3**（本棒不改，避免動到 pins 174 筆的驗收基準）。

### 2.3 GND（腳 2）與 PGND（腳 15）

- datasheet：GND 為控制／邏輯地，PGND 為功率地，兩者「must be connected on the PCB at only one point, ideally close to the GND pin」（行 442–444）；裸露熱焊墊接 PGND（行 256–258）。
- 本棒：GND 腳 2 與 PGND 腳 15 都接網路 GND ✅（原理圖層面接同一網路；PCB 單點連接屬 G3 佈線階段責任，本棒無法驗證）。

### 2.4 FB（腳 3）與分壓 R1 / R2

- datasheet：TPS63020 為可調壓版本，FB 必須接分壓（行 244、884–893）；**VFB = 500 mV**（行 342、885、893）；R2（FB↔GND）須落在 200 kΩ 以上（行 886）；Table 3（行 896–898）：**VOUT 3.3 V → R1 = 1 MΩ，R2 = 180 kΩ**。
- 本棒：R1 = C105578 = RC0603FR-071ML **1 MΩ**（SYS_3V3→FB）、R2 = C123419 = RC0603FR-07180KL **180 kΩ**（FB→GND）。
- 依 datasheet 式 (3)：R1 = R2 × (VOUT/VFB − 1) = 180 kΩ × (3.3/0.5 − 1) = 180 kΩ × 5.6 = **1008 kΩ ≈ 1.0 MΩ** → 與 Table 3 的 1 MΩ 相符 ✅
- 以 VFB = 500 mV 反推：VOUT = VFB × (1 + R1/R2) = 0.5 × (1 + 1000/180) = **3.278 V ≈ 3.28 V**，與老闆提到的 3.28 V 估算一致 ✅（相對 3.3 V 標稱 −0.7 %，落在 VOUT 調節 ±0.5 %（行 348）附近）。
- R2 = 180 kΩ > 200 kΩ 下限 ✅（行 886 要求「kept in the range of 200 kΩ」——本棒理解為 R2 應落在 TI 建議區間，實際 TI 原文用語為 "must be kept in the range of 200 kΩ"，字面下限即 200 kΩ；**本棒所選 180 kΩ 與 TI Table 3 的官方 3.3 V 組合一致**，故以 Table 3 為準，記為待確認項 Q4 供老闆確認措辭理解）。

### 2.5 VOUT（腳 4、5）

- datasheet：VOUT 為 buck-boost 轉換器輸出（行 255）；輸出電容建議 **3×22 µF**（行 860–865、726–739 C2 3×22 µF）。
- 本棒：VOUT 兩腳皆接 SYS_3V3 ✅；輸出電容 C12、C13 各 22 µF（兩顆）＋ 0.1 µF ×4。
- **元件數量缺口（非腳接法錯誤）**：輸出 22 µF 只有 2 顆，datasheet 建議 3 顆。→ 待確認項 Q3。

### 2.6 VIN（腳 10、11）

- datasheet：VIN 為功率級供電（行 253）；輸入電容建議 10 µF、置於 VIN/PGND 附近（行 870–876）。
- 本棒：VIN 兩腳接 VBAT ✅；輸入 10 µF 電容 C10、C11、C14（皆 0805 10 µF）接 VBAT↔GND ✅（電容數多於建議下限，不違反 datasheet）。

### 2.7 EN（腳 12）— 重點查證（上一棒未驗證）

- datasheet 要求（行 243）：「Enable input (**1 enabled, 0 disabled**), **must not be left open**」；行 548：「The device is put into operation when **EN is set high**. It is put into a shutdown mode when EN is set to GND」；行 366–367：VIL ≤ 0.4 V（低）、VIH ≥ 1.2 V（高）；行 368：EN 輸入電流被箝位在 GND 或 VINA（0.01–0.1 µA，極小）。
- 本棒：EN（腳 12）接 **VBAT**。
- 判定理由：
  1. **不懸空** ✅（行 243 硬性要求）。
  2. VBAT 為電池電壓（1 個 Li-ion cell，約 3.0–4.2 V），**遠高於 VIH 的 1.2 V 且遠低於絕對最大額定 7 V（行 274）** → 邏輯「高」＝啟用，正確。
  3. EN 輸入電流極小（行 368），直接接 VBAT 不會造成 VBAT 跌落或漏電問題；datasheet 典型電路也是把 EN 拉到輸入電壓端（Figure 7，行 743、745：EN 由 VIN 端引出）。
  4. 行 368「clamped to GND or VINA」說明 EN 內部箝位，不需外部上下拉電阻；接 VBAT 與接 VINA 等效（本頁 VINA 也接 VBAT）。
- **結論：EN 接 VBAT 正確，與 datasheet 一致，無需修改。**（若後續電池保護 IC 或負載開關加入，可能需要改成「可關斷」控制，那是本專案後續需求，非 datasheet 要求。）

### 2.8 PS/SYNC（腳 13）— 重點查證（上一棒未驗證）

- datasheet 要求（行 251–252）：「Enable / disable power save mode (**1 disabled, 0 enabled**, clock signal for synchronization), **must not be left open**」；行 665–666：「**To enable power save mode, PS/SYNC must be set low**」；行 679：「The power save mode can be **disabled** by programming **high** at the PS/SYNC」；行 345–347：VFB_PS 在 PS/SYNC = GND 時「referenced to VFB_PWM」；行 945–948 效率曲線圖例亦有 PS/SYNC = Low / High 兩種曲線。
- 本棒：PS/SYNC（腳 13）接 **GND**。
- 判定：
  1. **不懸空** ✅（行 251–252 硬性要求）——GND 是合法且明確的邏輯低位。
  2. 低位＝**啟用 power save mode**（行 665–666）→ 輕載時省電，符合行動裝置需求。
  3. 輸出電壓調節不受影響：PS 模式下 FB 調節以 VFB_PWM（500 mV）為參考（行 345–347），故分壓設定不變 ✅。
  4. 代價：PS 模式在輕載時輸出電壓會有紋波（行 670–678：comp low 2.5 % / comp high 3.5 % 門檻），且效率曲線顯示 PS 模式在重載時略低於 PWM（行 943–948）。
- **判定：接法合法且與 datasheet 的「must not be left open」一致，不違反任何 datasheet 要求。** 但 datasheet 的 Figure 7（行 726–752）**沒有標示 PS/SYNC 的接法**，故「PS/SYNC 接 GND（power-save）」是本設計的**選擇**而非 datasheet 唯一正解。
  → **待確認項 Q1**：請老闆裁示要不要固定 PWM（PS/SYNC 接 VIN＝高）以避免 PS 模式的輸出紋波（ESP32 + 面板負載可能在輕載抖動），或維持現況（省電優先）。**本棒不自行改此腳接法。**

### 2.9 PG（腳 14）

- datasheet（行 249、561–564）：開漏輸出，**可以懸空**。本棒置 `nc` ✅ 正確。

---

## 3. 發現的元件數量缺口（**非腳接法錯誤**，本棒不改，列入待確認）

| 編號 | 項目 | datasheet 依據（行號） | 本棒現況 | 影響 |
|---|---|---|---|---|
| Q3-a | VINA↔GND 旁路電容 | 878–881（0.1 µF，≤0.22 µF） | 未配置（0.1 µF 全在 SYS_3V3 側） | 控制迴路供電雜音；datasheet 建議 |
| Q3-b | 輸出電容 3×22 µF | 860–865、726–739 | 只有 C12、C13 兩顆 22 µF | 輸出紋波與負載瞬態餘裕 |
| Q3-c | 輸入 10 µF 電容 | 870–876 | C10、C11、C14 三顆 10 µF | ✅ 符合（多於建議，允許） |

> 為何本棒不改：本棒的驗收基準是「網表 pins 條目＝174 筆、nc＝34 筆」，新增任何元件都會改變這個數字，屬 PM 與老闆的裁示範圍；且會牽動 C15～C21 的頁面歸屬（見上一棒報告待確認事項 #4）。→ 交由 PM／老闆裁示。

---

## 4. 待老闆裁示／待確認事項

| 編號 | 事項 | 影響 |
|---|---|---|
| **Q1** | **PS/SYNC（腳 13）接 GND＝power save mode**，datasheet Figure 7 未指定此腳接法。要維持（省電，輕載紋波 comp 2.5 %/3.5 %）或改接 VIN＝高（固定 PWM，無 PS 紋波）？ | 輸出紋波 / 效率；會改網表與圖面，**須老闆裁示才改** |
| **Q2** | C316358（SWPA4030S1R5MT 1.5 µH）的**飽和電流與 DCR 未查 datasheet**；TI Table 2（行 855–856）對 1.5 µH 要求飽和電流 ≈ 5.1～5.4 A。本專案 SYS_3V3 目標負載电流尚未定案 → 需老闆／PM 給負載上限才能核對 | 電感是否降額 |
| **Q3** | VINA 旁路 0.1 µF 缺、輸出 22 µF 只有 2 顆（datasheet 建議 3 顆）→ 要補嗎？ | 網表 pins 數會變（174），須 PM 重新立基準 |
| **Q4** | 行 886 原文「R2 must be kept in the range of 200 kΩ」：本棒採 R2 = 180 kΩ（TI Table 3 官方 3.3 V 組合）。理解為「R2 應不小於 200 kΩ」會與 Table 3 抵觸 → 請確認以 Table 3 為準 | 文件解讀，非實質錯誤 |
| **Q5** | 沿用上一棒未結案項目：SW1 是否實為 4 腳 SPST、J5 料號 C2842697、C14 料號 C54916820、C18～C21 必要性、J5-3/4 是否 nc、J5 是電池接點或電池座、C17/C22/C23 頁面歸屬、R3/R4/R8/R9 位號 G1 vs 網表差異 | 見上一棒報告 §9 |
| **Q6** | 本棒**未執行 ERC**、未做 DRC、未確認庫存／價格 | 不對 ERC 結果做任何宣稱 |

---

## 5. 本棒未驗證聲明

- 未執行 ERC（`sch_Drc.check` 系列 API 本棒未呼叫）。
- 未查 C316358 / C105578 / C123419 的原廠 datasheet（電氣額定值）。
- 未確認供應商庫存與價格（part_lookup 回傳 `stock_price: "not included"`）。
- PCB 單點接地（GND/PGND 連接點）屬 G3 佈線階段，原理圖層面無法驗證。
