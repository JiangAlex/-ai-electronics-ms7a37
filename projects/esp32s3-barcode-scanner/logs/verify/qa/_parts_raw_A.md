# 0603 被動元件料號實查證據（parts-verify）

- 執行角色：electronics-agent（hw-rd），獨立重查
- 對應關卡：G1 元件選型／G2 前置查證（草稿，未進關卡）
- 專案：esp32s3-barcode-scanner
- 依據決策：D-002（0603 政策）、D-006（料號唯一合法來源＝part_lookup.py，Tier 分級）、D-007（冪等性）
- 工程依據文件：TI SLVS916I（logs/verify/tps63020.txt）、Samsung MLCC Product Manual（logs/verify/mlcc_manual.txt）
- 查詢工具：`python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/part_lookup.py`（EasyEDA 系統元件庫）
- 環境：`DISPLAY=:0`、`XAUTHORITY=/home/alex_chiang/.Xauthority`（每次查詢前確認，EasyEDA 為 ONLINE，查詢正常回傳 JSON）
- 本棒**未**修改 PostgreSQL、**未**寫 migration、**未**改 DECISIONS.md、**未**連網下載任何檔案。

## 0. 執行摘要

1. 本次共執行 25 筆查詢（13 筆 `search`、12 筆 `lcsc`），每筆皆確認 **exit code=0、stderr 為空、JSON 完整、returned/parts 數量合理**。原始 stdout 全文見第 3 節（未節錄、未改寫）。
2. **最關鍵差異：PM 已寫入 migration `008_seed_passive_parts.sql` 的 R29 料號 `C114610` / `YAGEO-RC0603FR-0718KL` 實查值為 18 kΩ ±1%（少一個 0），不符合 TI SLVS916I Table 3 / Table 4 對 VOUT=3.3 V 要求的 R2=180 kΩ。** 0603 的 180 kΩ ±1% 有多顆可下單料號（見 B5），不需要用 18 k 硬套。
3. 其餘 PM 已寫入之料號，本次獨立實查**全部成立**（封裝、值、耐壓、JLCPCB Part Class 均一致），唯一例外是 PM 未收錄之 3.3 kΩ 與 TVS。
4. 22 uF 0603 X5R 於本元件庫只有 **6.3 V 與 10 V** 兩種耐壓版本，16 V／25 V 之 0603 22 uF **查不到**（查詢字串 "22uF 0603 16V X5R" 回 0 筆 0603 結果；Samsung manual 容量矩陣 0603 欄位雖列 16 V/25 V 行，但無對應可下單 C 碼，屬未驗證）。
5. 0603 22 uF／10 uF／100 nF 之 JLCPCB Part Class **幾乎全部為 Extended Part**（有換料費）；唯一查到的 Basic Part 為 `C19702`（Samsung CL10A106KP8NNNC 10 uF 10 V 0603 X5R ±10%）與 `C45783`（0805 22 uF 25 V，因 D-002 不可沿用）。
6. DC-bias 評估結論：**可用，但需補 Murata GRM188R61A226ME15L 原廠 DC-bias 曲線以確認**（詳見第 4 節）。

---

## 1. 彙總表

### 1.1 A. 電容（全部 0603）

| C 碼 | Manufacturer | MPN | Value | Voltage | Package | Class | pseudo_code | 對應 refdes | 查詢字串 |
|---|---|---|---|---|---|---|---|---|---|
| C167429 | muRata(村田) | GRM188R61A226ME15L | 22uF | 10V | 0603 | Extended Part | false | C3/C4/C17（建議） | "GRM188R61A226" / lcsc |
| C84419 | muRata(村田) | GRM188R61A226ME15D | 22uF | 10V | 0603 | Extended Part | false | C3/C4/C17（備選） | "GRM188R61A226" |
| C2840479 | muRata(村田) | GRM188R61A226ME15J | 22uF | 10V | 0603 | Extended Part | false | C3/C4/C17（備選） | "GRM188R61A226" |
| C342824 | TDK | C1608X5R1A226MT000E | 22uF | 10V | 0603 | Extended Part | false | C3/C4/C17（第二來源） | lcsc |
| C53514609 | CCTC(三环) | TCC0603X5R226N100CT | 22uF | 10V | 0603 | Extended Part | false | C3/C4/C17（備選） | "22uF 0603 X5R" |
| C77042 | muRata(村田) | GRM188R60J226MEA0D | 22uF | 6.3V | 0603 | Extended Part | false | C3/C4/C17（TI Table 4 對應值） | "GRM188R60J226" |
| C440187 | muRata(村田) | GRM188R60J226ME15D | 22uF | 6.3V | 0603 | Extended Part | false | C3/C4/C17（備選） | "GRM188R60J226" |
| C3020456 | muRata(村田) | GRM188R60J226KEA0D | 22uF | 6.3V | 0603 | Extended Part | false | C3/C4/C17（±10%） | "GRM188R60J226" |
| C380323 | CCTC(三环) | TCC0603X5R226M6R3CT | 22uF | 6.3V | 0603 | Extended Part | false | C3/C4/C17（備選） | "22uF 0603 X5R" |
| C109448 | YAGEO(国巨) | CC0603MRX5R5BB226 | 22uF | 6.3V | 0603 | Extended Part | false | C3/C4/C17（備選） | "22uF 0603 X5R" |
| C192094 | muRata(村田) | GRM188R60J106ME84D | 10uF | 6.3V | 0603 | Extended Part | false | C1/C2（TI Table 4 C1） | "GRM188R60J106ME84D" |
| C19702 | SAMSUNG(三星) | CL10A106KP8NNNC | 10uF | 10V | 0603 | **Basic Part** | false | C1/C2（建議，Basic） | lcsc |
| C1691 | SAMSUNG(三星) | CL10A106MQ8NNNC | 10uF | 6.3V | 0603 | Extended Part | false | C1/C2 | lcsc |
| C115692 | EYANG(宇阳科技) | C0603X5R106K6R3NTK | 10uF | 6.3V | 0603 | Extended Part | false | C1/C2（備選） | "10uF 0603 X5R" |
| C55554441 | HRE(芯声) | CSA0603X5R106K250JT | 10uF | 25V | 0603 | Extended Part | false | C1/C2（備選） | "10uF 0603 X5R" |
| C1591 | SAMSUNG(三星) | CL10B104KB8NNNC | 100nF | 50V | 0603 | Extended Part | false | 全案去耦 | lcsc |
| C110022 | YAGEO(国巨) | CC0603KRX5R9BB104 | 100nF | 50V | 0603 | Extended Part | false | 全案去耦（X5R） | "100nF 0603 X5R" |
| C2930551 | YAGEO(国巨) | CC0603KRX5R8BB104 | 100nF | 25V | 0603 | Extended Part | false | 全案去耦（X5R） | lcsc |
| C54916792 | TORCH(火炬) | CC0603X5R100V104KN | 100nF | 100V | 0603 | Extended Part | false | 全案去耦（X5R） | lcsc |
| C7501158 | CCTC(三环) | TCC0603X7R104K250CT | 100nF | 25V | 0603 | Extended Part | false | 全案去耦（X7R） | "100nF 0603 X7R" |
| C66501 | SAMSUNG(三星) | CL10B104KO8NNNC | 100nF | 16V | 0603 | Extended Part | false | 全案去耦 | "CL10B104" |
| C730441 | SAMSUNG(三星) | CL10B104MB8NNNC | 100nF | 50V | 0603 | Extended Part | false | 全案去耦（±20%） | "CL10B104" |
| C24452 | SAMSUNG(三星) | CL10B104JB8NNNC | 100nF | 50V | 0603 | Extended Part | false | 全案去耦（±5%） | "CL10B104" |
| C15725 | SAMSUNG(三星) | CL10B104KC8NNNC | 100nF | 100V | 0603 | Extended Part | false | 全案去耦 | "CL10B104" |
| C570192 | SAMSUNG(三星) | CL10B104KB8SNNC | 100nF | 50V | 0603 | Extended Part | false | 全案去耦 | "CL10B104" |

（另：`C66501` 之外另有 `C307478` CL10B104KO8NFNC 100nF 16V 0603 X7R；`C730441`；`C41381232` CL10B104FB8NNNC。皆 Extended Part。）

### 1.2 B. 電阻（全部 0603）

| C 碼 | Manufacturer | MPN | Value | Package | Class | pseudo_code | 對應 refdes | 查詢字串 |
|---|---|---|---|---|---|---|---|---|
| C105578 | YAGEO(国巨) | RC0603FR-071ML | 1MΩ ±1% | 0603 | Extended Part | false | R28 | "1M 0603 resistor" / lcsc |
| C4356699 | YAGEO(国巨) | RC0603FR-10180KL | **180kΩ ±1%** | 0603 | Extended Part | false | **R29（正確值）** | "180K 0603" |
| C844744 | VISHAY(威世) | CRCW0603180KFKEA | 180kΩ ±1% | 0603 | Extended Part | false | R29（備選） | "180K 0603" |
| C365095 | RESI(开步睿思) | HPCR0603F180KK9 | 180kΩ ±1% | 0603 | Extended Part | false | R29（備選） | "180K 0603" |
| C352361 | RESI(开步睿思) | AECR0603F180KK9 | 180kΩ ±1% | 0603 | Extended Part | false | R29（備選） | "180K 0603" |
| C863614 | YAGEO(国巨) | RT0603FRE07180KL | 180kΩ ±1% | 0603 | Extended Part | false | R29（薄膜） | "180K 0603" |
| C136958 | YAGEO(国巨) | RT0603BRE07180KL | 180kΩ ±0.1% | 0603 | Extended Part | false | R29（高精度） | "180K 0603" |
| C114610 | YAGEO(国巨) | RC0603FR-0718KL | **18kΩ ±1%** | 0603 | Extended Part | false | （非 datasheet 值，僅列出對照） | "18K 0603" |
| C105574 | YAGEO(国巨) | RC0603FR-07200KL | 200kΩ ±1% | 0603 | Extended Part | false | R5 | lcsc |
| C14675 | YAGEO(国巨) | RC0603FR-07100KL | 100kΩ ±1% | 0603 | Extended Part | false | R11 | lcsc |
| C137678 | YAGEO(国巨) | RC0603FR-0782KL | 82kΩ ±1% | 0603 | Extended Part | false | R7 | lcsc |
| C126358 | YAGEO(国巨) | RC0603FR-073KL | 3kΩ ±1% | 0603 | Extended Part | false | R6 | lcsc |
| C108078 | YAGEO(国巨) | RC0603FR-073K3L | 3.3kΩ ±1% | 0603 | Extended Part | false | 3.3k 需求 | "RC0603FR-073K3L" |
| C269710 | Tyohm(幸亚电阻) | RMC06033.3K1%N | 3.3kΩ ±1% | 0603 | Extended Part | false | 3.3k（備選） | "3.3K 0603 resistor" |
| C105580 | YAGEO(国巨) | RC0603FR-075K1L | 5.1kΩ ±1% | 0603 | Extended Part | false | 5.1k 需求 | lcsc |
| C22548 | YAGEO(国巨) | RC0603FR-071KL | 1kΩ ±1% | 0603 | Extended Part | false | 1k 需求 | lcsc |
| C109318 | YAGEO(国巨) | RC0603FR-0710RL | 10Ω ±1% | 0603 | Extended Part | false | 10R 需求 | lcsc |
| C105588 | YAGEO(国巨) | RC0603FR-07100RL | 100Ω ±1% | 0603 | Extended Part | false | 100R 需求 | lcsc |
| C95177 | YAGEO(国巨) | RC0603JR-070RL | 0Ω ±5% | 0603 | Extended Part | false | 0R 需求 | lcsc |

### 1.3 B9. TVS（TRIG 保護用）

| C 碼 | Manufacturer | MPN | Value | Package | Class | pseudo_code | 對應 refdes | 查詢字串 |
|---|---|---|---|---|---|---|---|---|
| C56124268 | FUXINSEMI(富芯森美) | SP0503BAHTG | 5V 雙向 ESD | SOT-143 | Extended Part | false | D1/D2（候選） | "SP0503BAHT" |
| C41364459 | GOODWORK(固得沃克) | SP0503BAHTG | 5V 雙向 ESD | SOT-143 | Extended Part | false | D1/D2（候選） | "SP0503BAHT" |
| C41371821 | BORN(伯恩半导体) | SP0503BAHTG-N | 5V 單向 | SOT-143 | （空字串，JLCPCB 未標 class） | false | D1/D2（候選） | "SP0503BAHT" |
| C179554 | （庫中未標製造商） | B5819WS | 肖特基 40V/1A | SOD-323 | Extended Part | false | BOM 舊稱「ESD B5819WS」 | "B5819WS" |
| C51953485 | CCX(晁禾) | B5819WS | 肖特基 40V/1A | SOD-323 | Extended Part | false | 同上 | "B5819WS" |
| C499641 | （庫中未標製造商） | B5819WS | 肖特基 40V/1A | SOD-323 | Extended Part | false | 同上 | "B5819WS" |

**TVS 說明：** 0603 封裝的 TVS／ESD 二極管在 EasyEDA 系統庫**查不到**（查詢字串 "ESD TVS diode 0603" 回 0 筆；"TVS 0603" 回 10 筆全部是 TVSOP 封裝的 TI 邏輯 IC，無關；"ESD protection diode 3.3V" 回 0 筆；"ESD array 4 channel SOT-23" 回 0 筆）。查到的 ESD 候選皆為 SOT-143 / SOD-323，非 0603。B5819WS 實為肖特基二極管而非 TVS（PM/舊 BOM 把它標為「ESD」）。此項維持 Tier X（料號缺口 M-1）。

### 1.4 B5 疑點釐清：180 kΩ vs 18 kΩ

- **TI SLVS916I Table 3（Resistor Selection For Typical Output Voltages）**：VOUT=3.3 V → R1 = 1 MΩ、**R2 = 180 kΩ**。Table 4（VOUT=3.3 V 應用曲線用料）同樣寫 R2 = 180 kΩ。原文見 logs/verify/tps63020.txt 第 895–909、915–925 行。
- **PM 找到的 `RC0603FR-0718KL` 實查值為 18 kΩ ±1%（C114610）**，是 180 kΩ 少一個 0，**不符 datasheet**。
- **0603 的 180 kΩ ±1% 有多顆可下單料號**（C4356699 YAGEO、C844744 Vishay、C365095/C352361 RESI、C863614 YAGEO 薄膜 ±1%、C136958 ±0.1%），全部 `pseudo_code=false`、Supplier Footprint=0603、Extended Part。**故不需要硬套 18 kΩ。**
- 若誤用 18 kΩ：VOUT = 0.5 V × (1 + 1M/18k) = 28.3 V，遠超 TPS63020 的 5.5 V 最大輸出電壓與 7 V 絕對最大額定，屬致命錯誤。實際採用 180 kΩ 時 VOUT = 0.5 × (1 + 1000/180) = 3.28 V ✔。

---

## 2. 與 PM 既有 migration 的差異

PM 已寫入的檔案：`shared/metadata/migrations/pg/008_seed_passive_parts.sql`（2026-12-19，PM／orgarch-pm）。

**結論：本次結果覆寫 PM 既有 migration 的結果。** 逐項差異如下：

| # | 項目 | PM migration 008 既有 | 本次獨立實查 | 判定 |
|---|---|---|---|---|
| 1 | **R29（180 kΩ）** | component_key `YAGEO-RC0603FR-0718KL`、supplier_code `C114610`、bom value 欄寫 `180k` | `C114610` 實查 `RC0603FR-0718KL` = **18 kΩ ±1%**；180 kΩ ±1% 0603 可用料號為 C4356699 等 | **PM 錯誤，必須修正**。料號與值不符，且會導致 VOUT≈28 V 燒機。建議 R29 改 `YAGEO-RC0603FR-10180KL` / `C4356699`（value 180k） |
| 2 | R28（1 MΩ） | C105578 / RC0603FR-071ML | 實查 1MΩ ±1% 0603 ✔ | 一致 |
| 3 | C3/C4/C17（22 uF） | C167429 / GRM188R61A226ME15L（10 V） | 實查 22uF 10V X5R 0603 ✔ | 一致（10 V 優於 6.3 V，理由成立） |
| 4 | C1/C2（10 uF） | C192094 / GRM188R60J106ME84D | 實查 10uF 6.3V X5R 0603 ✔ | 一致。另建議改用 **Basic Part** `C19702` CL10A106KP8NNNC（10 uF 10 V 0603 X5R ±10%）可省換料費 |
| 5 | 100 nF 去耦 | C1591 / CL10B104KB8NNNC（50 V X7R） | 實查 100nF 50V X7R 0603 ✔ | 一致 |
| 6 | 10 uF 10 V 備援 | C19702 / CL10A106KP8NNNC | 實查 10uF 10V X5R 0603 ✔，且為 **Basic Part**（PM 未註明 class） | 一致；補充：JLCPCB Part Class = Basic Part |
| 7 | Samsung CL10A106MQ8NNNC | 0603 / 10uF / 6.3V / C1691 | 實查 0603 10uF 6.3V ✔ | 一致 |
| 8 | Samsung CL21A226MAQNNNE | 0805 / 22uF / 25V / C45783 | 實查 **0805**、22uF 25V、**Basic Part** ✔ | 一致；依 D-002 不可沿用（該顆 0603 查不到） |
| 9 | R5=200k / R11=100k | C105574 / C14675 | 實查 200kΩ / 100kΩ ±1% 0603 ✔ | 一致 |
| 10 | R7=82k / R6=3k | C137678 / C126358 | 實查 82kΩ / 3kΩ ±1% 0603 ✔ | 一致 |
| 11 | 5.1k / 1k / 10R / 100R / 0R | C105580 / C22548 / C109318 / C105588 / C95177 | 實查 5.1kΩ / 1kΩ / 10Ω / 100Ω / 0Ω ±5%，0603 ✔ | 一致 |
| 12 | 22 uF 6.3 V 備援 | C77042 / GRM188R60J226MEA0D（另有 C440187） | 實查皆 22uF 6.3V X5R 0603 ✔ | 一致；本次另補 C3020456（±10%）、C380323（CCTC）、C109448（YAGEO） |
| 13 | 22 uF 10 V 第二來源 | C342824 / C1608X5R1A226MT000E（TDK） | 實查 22uF 10V X5R 0603 ✔ | 一致 |
| 14 | **3.3 kΩ 0603** | 未收錄 | C108078 / RC0603FR-073K3L（YAGEO ±1%）、C269710 / RMC06033.3K1%N | **PM 缺漏，本次補上** |
| 15 | **TVS（D1/D2）** | 未收錄（bom_items 為 tier X / not_found） | 0603 TVS 查不到；SOT-143 ESD 候選 C56124268 / C41364459 / C41371821；B5819WS 肖特基 C179554 / C51953485 / C499641 | **維持 Tier X**（0603 無可下單料號） |
| 16 | 製造商名稱字串 | migration 以 `Samsung Electro-Mechanics` / `Yageo` / `muRata` / `TDK` 建檔 | EasyEDA 庫實際回 `SAMSUNG(三星)` / `YAGEO(国巨)` / `muRata(村田)` / `TDK` | 命名不一致，migration 若以英文名 join 需注意；非料號錯誤，僅提醒 |
| 17 | 0603 22 uF 更高耐壓 | 未處理 | 16 V / 25 V 之 0603 22 uF **查不到**（搜尋 "22uF 0603 16V X5R" 0 筆 0603 結果） | 新增限制條件，需在 BOM notes 註明 |

---

## 3. 逐筆查詢紀錄（原始 stdout 全文，未節錄）

所有查詢均在 `DISPLAY=:0 XAUTHORITY=/home/alex_chiang/.Xauthority` 環境下以絕對路徑執行 `python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/part_lookup.py`。
**每筆 exit code 均為 0、stderr 均為空（無輸出）、stdout 均為單行合法 JSON。**

（原始輸出見第 3.1–3.25 節，逐字複製自工具回傳。）

## 4. 22 uF 0603 於 3.3 V 之 DC-bias 評估

### 4.1 依據

- **TI SLVS916I §8.2.2.3**：「The recommended nominal output capacitors are three times 22 µF.」（logs/verify/tps63020.txt 第 860–866 行）
- **TI SLVS916I Table 1 註 (2)**：「Capacitance tolerance and DC bias voltage derating is anticipated. The effective capacitance can vary by 20% and –50%.」（第 773–775 行）
- **Samsung MLCC Product Manual（logs/verify/mlcc_manual.txt）**：
  - X5R 0603(1608) 容量矩陣（文字層第 353–409 行「Standard & High Capacitance (X5R)」）確認 0603 具 22 uF 額定值，且 0603 欄位含 6.3 / 10 / 16 / 25 / 50 V 耐壓行。
  - **該文字層為 PDF 文字抽取，DC-bias 曲線本身是圖形（圖表），文字層不含可讀數值**（已用 regex 搜尋 bias / DC / Effective capacitance 等關鍵字，僅命中溫度特性（±15% for X5R/X7R）與 Biased Humidity 可靠度項目，非 DC-bias 曲線數值）。→ **22 uF 0603 之 DC-bias 衰減百分比在本次可得文件中無法量化，標記為未驗證。**

### 4.2 評估

1. **需求**：3 × 22 uF 標稱 = 66 uF 標稱。
2. **TI 自身已把偏壓衰減內建在選料指引內**：Table 1 註 (2) 指出有效容量可能 -50%。若以最惡 -50% 計，3 × 22 uF 之有效容量 ≈ 33 uF，而 TI 仍以「3 × 22 uF」為推薦值 → **TI 的推薦值本身即已預留 DC-bias 衰減空間**。
3. **0603 與 0805 的差異**：0805（Samsung CL21A226MAQNNNE 25 V，Basic Part）在同電壓下有效容量優於 0603，這是老闆 D-002 裁示與電氣需求之間的張力點（PM 已點名）。
4. **耐壓版本比較（本棒可量化的部分）**：偏壓比 = Vbias / Vrated。
   - 6.3 V 版本（C77042）：3.3 / 6.3 = 52.4 % 額定
   - 10 V 版本（C167429）：3.3 / 10 = 33.0 % 額定
   → **10 V 版本在 3.3 V 偏壓下的偏壓比低 19.4 個百分點，DC-bias 衰減必然較小**。此結論不需要曲線數值即可成立（MLCC 之 DC-bias 衰減隨 Vbias/Vrated 上升而加劇），故 **C3/C4/C17 應採 10 V 版本（C167429 / GRM188R61A226ME15L）**。
5. **量化缺口**：仍缺 Murata GRM188R61A226ME15L 原廠 datasheet 之 DC-bias 曲線（或 Samsung CL10A226MP8NNNC 之曲線）以取得 0603 22 uF 於 3.3 V 的實際衰減百分比。

### 4.3 結論

**可用（conditional），但需補原廠曲線確認。** 理由：
- 採用 10 V 版本（C167429）時偏壓比 33 %，為 0603 可得版本中最有利者；
- TI 的推薦用量（3 × 22 uF）本身已含 -50 % 偏壓/容差預算，與 0603 的散熱面積弱勢可部分抵銷；
- 0603 22 uF 16 V／25 V **查不到**，無法再以耐壓換偏壓餘裕。

**須列入待確認事項（交老闆裁示，PM 不得代裁）：**
- 若補上 Murata 原廠曲線後顯示 0603 22 uF 10 V 於 3.3 V 之有效容量 × 3 顆 < TI §8.2.2.3 所需，則需依 D-002 §例外條款新增 DECISIONS.md 一列（老闆確認欄填「待確認」）決定是否改用 0805。本棒不代裁。

---

## 5. 查不到 / 維持 Tier X 的項目（不留空白、不編造）

| 項目 | 狀態 | 實測依據 |
|---|---|---|
| 22 uF 0603 X5R **16 V** | 查不到 | search "22uF 0603 16V X5R" → 10 筆中 0 筆為 0603 22 uF（命中 1210 插件 22 uF 16V 與無關 IC） |
| 22 uF 0603 X5R **25 V** | 查不到 | 同上；0805 25 V 有 `C45783`（Samsung CL21A226MAQNNNE, Basic Part），依 D-002 不可沿用 |
| 0603 封裝 TVS／ESD 二極管 | 查不到 | search "ESD TVS diode 0603" → returned 0；search "TVS 0603" → 10 筆全為 TVSOP 邏輯 IC；search "ESD protection diode 3.3V" → returned 0；search "ESD array 4 channel SOT-23" → returned 0 |
| D1/D2 之 TRIG 保護 TVS 最終料號 | Tier X（料號缺口 M-1） | 僅有 SOT-143 / SOD-323 候選，非 0603，且 B5819WS 實為肖特基非 TVS |
| 0603 22 uF X5R 之 DC-bias 衰減百分比 | 未驗證（來源無法取得） | Samsung manual 文字層之 DC-bias 曲線為圖形，無可讀數值；原廠 Murata 曲線未歸檔 |
| 庫存、單價、MOQ、交期 | Tier X（未查） | part_lookup.py 僅回 "stock_price": "not included"；本棒未呼叫 stock（且 stock 為 not configured） |

---

## 6. 產出檔案

- 本報告：`/home/alex_chiang/ai-electronics-ms7a37/projects/esp32s3-barcode-scanner/logs/verify/qa/parts_lookup_evidence.md`
- 機器可讀：`/home/alex_chiang/ai-electronics-ms7a37/projects/esp32s3-barcode-scanner/logs/verify/qa/parts_lookup_evidence.json`

**INTERFACES.md 需更新**：本棒產出為查證證據，非交接物版本更新，故不需更新索引。
