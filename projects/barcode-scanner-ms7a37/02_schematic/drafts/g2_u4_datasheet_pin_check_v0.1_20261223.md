# U4（MAX17048G+T10）Datasheet 腳位對照 v0.1（草稿）

專案：barcode-scanner-ms7a37　對應關卡：G2（Schematic／Datasheet）　日期：2026-12-23　撰寫：ms7a37-rd（electronics-agent）
依據：`01_research/drafts/MAX17048_datasheet.txt`（Maxim/ADI 19-6171 Rev 7；11/16）、`01_research/drafts/g1_part_selection_v0.1_20261221.md` §3.1、設計網表 `02_schematic/drafts/design_netlist_g2_v0.1_20261223.json` v0.2
前置關卡：G1 已批准（2026-12-23）。本檔為 Z3_I2C_Gauge 頁畫圖前的腳位對照，**不改設計網表**。

## 1. Datasheet 腳位定義（TDFN 8-Lead-EP）

來源行號＝`MAX17048_datasheet.txt` 行號。

| TDFN 腳 | 名稱 | Datasheet 功能敘述（原文摘要） | 出處行號 |
|---|---|---|---|
| 1 | CTG | "Connect to Ground" | L417 |
| 2 | CELL | "MAX17048: Not internally connected. MAX17049: Voltage sense input." | L419–L420 |
| 3 | VDD | "Power-Supply Input. Bypass with 0.1µF to GND." / "MAX17048: Voltage sense input. Connect to positive battery terminal." | L421–L423 |
| 4 | GND | "Ground. Connect to negative battery terminal." | L424 |
| 5 | ALRT | "Open-Drain, Active-Low Alert Output. Optionally connect to interrupt input of the system microcontroller." | L425–L427 |
| 6 | QSTRT | "Quick-Start Input. Allows reset of the device through hardware. Connect to GND if not used." | L428 |
| 7 | SCL | "I2C Clock Input. SCL has an internal pulldown (IPD) for sensing disconnection." | L429 |
| 8 | SDA | "Open-Drain I2C Data Input/Output. SDA has an internal pulldown (IPD) for sensing disconnection." | L430–L432 |
| EP（腳 9） | EP | "Exposed Pad (TDFN Only). Connect to GND." | L433 |

TDFN 腳位圖（Top View, PAD SIDE DOWN）：下排 1 CTG、2 CELL、3 VDD、4 GND；上排 8 SDA、7 SCL、6 QSTRT、5 ALRT（L392–L393、L405–L408）。

## 2. 與設計網表逐腳對照

網表來源：`design_netlist_g2_v0.1_20261223.json` v0.2（L27–L28、L82）。

| 網表鍵 | 網路 | Datasheet 對應腳 | 判定 | 依據 |
|---|---|---|---|---|
| U4-1 | GND | 腳 1 CTG（Connect to Ground） | ✅ 一致 | L417 |
| U4-2 | nc | 腳 2 CELL（MAX17048: Not internally connected） | ✅ 一致 | L419–L420 |
| U4-3 | VBAT_RAW | 腳 3 VDD（MAX17048: Voltage sense input, 接電池正極） | ✅ 一致 | L421–L423、L677–L681 |
| U4-4 | GND | 腳 4 GND（接電池負極） | ✅ 一致 | L424 |
| U4-5 | ALRT | 腳 5 ALRT（開漏、低電有效） | ✅ 一致 | L425–L427、L673–L676 |
| U4-6 | GND | 腳 6 QSTRT（不用時接 GND） | ✅ 一致 | L428、L975（Table 3：1S pack-side → QSTRT 接 GND） |
| U4-7 | I2C_SCL | 腳 7 SCL | ✅ 一致 | L429 |
| U4-8 | I2C_SDA | 腳 8 SDA | ✅ 一致 | L430–L432 |
| U4-9 | GND | EP Exposed Pad（接 GND） | ✅ 一致 | L433 |

**結論：U4-1～U4-9 全部與 datasheet 一致，網路無誤，不需停下回報。**

## 3. 三項特別確認

### 3.1 CELL（腳 2）是否真的可以 nc

- Datasheet L419–L420 明載 MAX17048 之 CELL 為 "Not internally connected"；MAX17049 才作電壓感測輸入。
- L677–L681：MAX17048 的 VCELL 量測是在 **VDD 與 GND 之間**；MAX17049 才在 CELL 與 GND 之間。
- L111–L113：Voltage-Measurement Range — MAX17048 用 VDD pin（2.5 V～5 V）；MAX17049 用 CELL pin（5 V～10 V）。
- L72：Absolute Maximum Ratings 中 CELL to GND 為 −0.3 V～+12 V，屬單獨列出的容許電壓範圍，**並非必須連接**。
- 判定：**U4-2 標 nc 正確**。Cell input 實際由 VDD（腳 3）兼任，nc 不會造成量測失效。

### 3.2 VDD（腳 3）＝ VBAT_RAW 是否正確

- L421–L423：MAX17048 之 VDD 既是 "Power-Supply Input. Bypass with 0.1µF to GND"，也是電壓感測輸入，須接到電池正極。
- L975（Table 3，1S pack-side location）：MAX17048 → VDD "Power directly from battery"。
- 設計網表：U4-3 = VBAT_RAW（J5-1 電池正極，SW1 切換到 VBAT）；故量測的是 PACK+ 側電壓，符合 1S pack-side 應用。
- 供電範圍核對：datasheet VDD 2.5 V～4.5 V（L87）；本專案電芯 105080 為 1S Li-ion，放電截止 3.0 V（D-015）、充電截止 4.2 V（D-015）→ 落在 2.5 V～4.5 V 內。**數值：3.0 V～4.2 V，與 2.5 V～4.5 V 相容。**
- 判定：**U4-3 = VBAT_RAW 正確**。另 datasheet 要求 VDD 以 0.1 µF 對 GND 旁路 → 對應網表 C17（VBAT_RAW–GND），值採 0.1 µF（L421），與 C17 = C1591（100 nF）一致。

### 3.3 ALRT 開漏低電有效 → R5 上拉至 SYS_3V3 是否正確

- L425–L427：ALRT 為 Open-Drain, Active-Low；L673–L676：告警時 IC 把 ALRT 拉低，直到韌體寫 CONFIG.ALRT = 0 清除。
- L909–L910："In all cases, the system must provide pullup circuits for ALRT (if used), SDA, and SDL."（原文 "SDL" 為 datasheet 排印誤植，指 SCL）
- L121：VOL（IOL = 4 mA）max 0.4 V；L74：連續 sink 電流（SDA、ALRT）20 mA。
- 網路：R5-1 = SYS_3V3、R5-2 = ALRT，U4-5 = ALRT，U1-7 = ALRT（ESP32-S3 GPIO 中斷腳）→ 開漏線由 10 kΩ 上拉至 3.3 V，邏輯高電位 3.3 V < SDA/SCL/ALRT 之 5.5 V 絕對最大額（L73），安全。
- 判定：**R5 上拉至 SYS_3V3 正確**，符合 datasheet 對 ALRT pull-up 的要求。

### 3.4 SCL／SDA 內建下拉與外加上拉是否衝突

- L429、L430–L432：SCL、SDA 各有 "internal pulldown (IPD) for sensing disconnection"。
- L123–L125：IPD（Low-Detection Current）典型 0.2 µA、max 0.4 µA（VSDA = VSCL = 0.4 V 條件下）；L167：SCL、SDA 輸入電容 CB,IN = 60 pF。
- 判定：**不衝突**。內建的是「弱下拉」（0.2～0.4 µA 量級的漏電流偵測用），外加的是「強上拉」（2.2 kΩ → 3.3 V／2.2 kΩ ≈ 1.5 mA 短路電流），兩者方向相反且量級相差約 4 個數量級。匯流排 idle 高電位由外部上拉決定，內建下拉只在匯流排斷線時把線拉低，讓 slave 偵測到斷線 → 這正是預期行為。
  - 補充：MAX17048 靠「SCL < VIL 且 SDA < VIL 超過 2.5 s」判定匯流排斷線而進入 sleep（Note 6，L174）。若無外部上拉，匯流排永遠低於 VIL，IC 會長期停在 sleep，讀不到 SoC → **外部上拉 R6／R7 為必要**，非選配。
  - 上拉值 2.2 kΩ：G1 §4.3 建議值（Tier C 設計提案），本棒依 G1 已批准內容採用，**未做匯流排電容／上升時間精算**（未驗證）。I²C 速率 100 kHz（D-014）下 2.2 kΩ 屬常見值。

## 4. 這一頁的誠實界線（未驗證項目）

1. R5 = 10 kΩ、R6／R7 = 2.2 kΩ 的**阻值**來自 G1 §3.4／§4.3 的設計提案（Tier C），不是原廠規範值；本棒沿用 G1 已批准內容，未另做精算。
2. C17 = 0.1 µF 有 datasheet 依據（L421 "Bypass with 0.1µF to GND"），電容的實際料號（C1591）為本次選定。
3. ALRT 的門檻值（ATHD 15 %、VALRT.MIN 3.50 V、VALRT.MAX 4.30 V）為 G1 提案值，需韌體寫入 CONFIG／ALRT 暫存器，**本頁硬體不涉及**。
4. 未做 ERC（SCL／SDA 是否在 Z6／Z7 頁有重複上拉）之全板層級檢查，僅確認本頁 R6／R7 為本板唯一一組上拉（依分棒表 §2 備註）。
5. QSTRT（腳 6）本設計接 GND，等同 datasheet 的 "unused → connect to GND"（L428、L975），未啟用硬體 quick-start。

## 5. 待確認事項

1. R5／R6／R7 的阻值仍屬 Tier C 提案（10 kΩ／2.2 kΩ），請 PM 於 G2 審核包確認是否採為定案值。
2. ALRT 目前接 ESP32-S3 的 U1-7（GPIO），韌體需將該腳設為中斷輸入（G1 §3.4 明載「是否接 GPIO 中斷腳待 G2 決定」→ **本棒已定為接 U1-7，請 PM 確認**）。
3. 上拉電阻 R6／R7 依 G1 §4.3 置於「自研板側介面端」；本頁位於 Z3_I2C_Gauge，跨頁匯流排連到 J6-9（J6-9 = I2C_SDA、J6-10 = I2C_SCL）→ 請確認「自研板側」即本自研板，與 J6 跨板接腳不重複上拉。
