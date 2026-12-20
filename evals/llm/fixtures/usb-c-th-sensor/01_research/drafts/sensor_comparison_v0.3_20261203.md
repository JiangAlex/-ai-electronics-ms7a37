# 感測器選型 v0.3 — SHT40 單一主選（SHT40-AD1B-R3 / C2848306）

專案：usb-c-th-sensor
版本：v0.3（草稿）
日期：2026-12-03
對應關卡：G1（元件選型與電路架構）
狀態：**AI 草稿，待老闆確認**（本檔不構成批准）

前置說明：**G0 尚未批准**，本文件僅為選型草稿，不得作為正式 Schematic 或 BOM 依據。
依 D-032：上一輪以 AHT20 為前提之結論一律作廢，舊稿 `sensor_comparison_v0.1/v0.2` 保留為歷史草稿，未覆蓋。

**資料層級**
- **Tier A**：EasyEDA 系統元件庫（2026-12-03 實際 `part_lookup` 查核 19 料號）→ 見 `part_lookup_lcsc_SHT40_powerpath_set_20261203.md`
- **Tier B**：**Sensirion 原廠 Datasheet** `HT_DS_Datasheet_SHT4x_V7.3.pdf`（Version 7.3 – June 2026，25 頁）→ **本次已成功取得**（前兩輪抓取失敗之項目部分解除）
- **Tier C**：業界通識值，未驗證
- 庫存／單價：JLCPCB API 2026-12-03 快照

---

## 1. SHT40 最終參數（Tier B 原廠 Datasheet V7.3，§2.1 / §2.2 / §3.1 / §3.3 / §4.9 / §5.4）

| 項目 | 值 | 出處（V7.3） |
|---|---|---|
| 供電電壓 VDD | **1.08 V … 3.6 V**（typ 3.3 V） | §3.3 Electrical Specifications，Table 4 |
| 開機時間 tPU | typ 0.3 ms / max 1 ms（VDD ≥ VPOR 後） | §3.1 Timings，Table 5 |
| Soft reset tSR | max 1 ms | §3.1，Table 5 |
| 量測時間 tMEAS | low 1.3–1.6 ms／med 3.7–4.5 ms／high 6.9–8.3 ms | §3.1，Table 5 |
| RH 精度 | typ ±1.8 %RH（max 見 Figure 2） | §2.1，Table 1 |
| RH 解析度／遲滯／量測範圍 | 0.01 %RH／±0.8 %RH@25 °C／0–100 %RH（extended） | §2.1，Table 1 |
| RH 重複性 | high 0.08／med 0.15／low 0.25 %RH | §2.1，Table 1 |
| RH 響應時間 τ63% | 4 s | §2.1，Table 1 |
| RH 長期漂移 | typ < 0.2 %RH/yr | §2.1，Table 1 |
| 溫度精度 | typ **±0.2 °C**（max 見 Figure 10） | §2.2，Table 2 |
| 溫度解析度／響應時間／量測範圍 | 0.01 °C／τ63% 2 s／–40…+125 °C | §2.2，Table 2 |
| 溫度長期漂移 | typ < 0.03 °C/y | §2.2，Table 2 |
| 供電電流（heater off） | idle typ 0.08 µA；量測中 typ 320 / max 500 µA；avg(low rep, 1 Hz) **0.4 µA** | §3.3，Table 4 |
| 加熱器功率 | **20 / 110 / 200 mW（typ @3.3 V）**；時長 0.1 s 或 1 s；最大佔空比 **10 %** | §4.9 Heater Operation，Table 9 |
| 加熱器電流 | 200 mW 檔 typ 60 / max 100 mA；110 mW 檔 typ 33 / max 55 mA；20 mW 檔 typ 6 / max 10 mA | §3.3，Table 4 |
| I2C | FM+；**每筆讀值附 8-bit CRC**（CRC-8，poly 0x31）；多個預設位址 0x44 / 0x45 / 0x46 | §4.3 / §4.4 / §5.4 |
| 上拉電阻 Rp | VDD<1.62 V：min 820 Ω；VDD≥1.62 V：min 390 Ω | §3.3，Table 4 |
| 腳位 | **1 SDA、2 SCL、3 VDD、4 VSS**；中央 die pad 未接任何腳 | §5.4 Pin Assignment，Figure 18 |
| 熱阻 θJA | heater off、die pad 已焊：246 K/W；heater on、pad 已焊：357 K/W | §5.5 Thermal Information |

### 1.1 對 v0.2 草稿的實質修正

| # | 項目 | v0.2 說法 | v0.3（Tier B 已驗證） | 影響 |
|---|---|---|---|---|
| B1 | SHT40 溫度精度 | ±0.2 °C（Tier A 庫端） | **±0.2 °C typ（V7.3 Table 2）** | 與 Tier A 一致，確認無誤植 |
| B2 | SHT40 供電上限 | 1.08–3.6 V（Tier A） | **1.08–3.6 V（V7.3 Table 4）** | 禁接 5 V 之硬約束成立（D-028） |
| B3 | 加熱器 | 「存在，額定未驗證」 | **20/110/200 mW，0.1/1 s，最大佔空比 10 %** | Q17 結露路徑**已具備可評估參數** |
| B4 | I2C CRC | 未驗證 | **有，CRC-8（poly 0x31），每筆讀值附 CRC** | 韌體需實作 CRC-8（Q-M8 解除） |
| B5 | 轉換時間 | 未驗證 | **low 1.3 ms / med 3.7 ms / high 6.9 ms（typ）** | 1 Hz 取樣裕裕充足 |
| B6 | 上電時序 | 未驗證 | **tPU ≤ 1 ms** | 原「延遲 >5 ms」不適用於 SHT40 |
| B7 | 腳位 | 未驗證 | **SDA/SCL/VDD/VSS 四腳，die pad 懸空** | ERC 清單可直接對應 |
| B8 | RH 長期漂移 | 未驗證 | **typ < 0.2 %RH/yr** | 長期穩定度可量化（優於需求草稿 ±3 %RH） |

## 2. 選型結論

**唯一主選：SHT40-AD1B-R3 / C2848306（Sensirion）**
- DFN-4-EP 1.5×1.5 mm（Tier A），Part Class = **Extended Part**（D-030 例外已核准）
- 單顆 $1.8502、庫存 20,611（JLCPCB API 2026-12-03）
- I2C 位址 0x44（C2848306；0x45 = C2909890 / -BD1B、0x46 = -CD1B 系列）
- 排除 SHT30（C77361）之理由維持 v0.2：精度同級、單價更高、封裝更大；**C2687423（SHT30-DIS-B10KS）為同家族低價替代但精度較低，不與 SHT40 同級，本案不採用**。
- **AHT20 全部結論依 D-032 作廢**，不再列於候選。

## 3. 加熱器使用方案（SHT40）

- **能力**：三段功率 20 / 110 / 200 mW（typ @3.3 V），時長 0.1 s / 1 s，最大佔空比 10 %（V7.3 §4.9 Table 9）。
- **用途（V7.3 §4.9）**：① 清除感測面冷凝／噴濺水分；② 高濕環境之 creep-free 操作；③ plausibility check。
- **建議韌體策略**：量測前若 RH 異常偏高或讀值無變化，發送短脈衝（20 mW / 0.1 s）→ 量測 → 必要時升級 110 mW / 1 s；佔空比自行限制 ≤ 10 %。
- **電氣影響（Tier B）**：200 mW 檔 typ 60 mA / max 100 mA 額外電流，**會使 3.3 V 軌瞬間拉載**（見 `architecture_v0.3` §2.4 電源裕度與 LDO 選型連動）。
- **未驗證**：加熱對 RH 量測誤差的具體影響、加熱後冷卻時間、殼內凝結復原效果（需實測）。

## 4. 供電與取電預算

| 項目 | 典型值 | 峰值 | 來源 |
|---|---|---|---|
| SHT40 平均（1 Hz, low repeatability, heater off） | 0.4 µA | — | V7.3 Table 4 |
| SHT40 量測中 | 320 µA | 500 µA | V7.3 Table 4 |
| SHT40 加熱器 200 mW 檔 | — | **100 mA** | V7.3 Table 4 |
| SHT40 加熱器 110 mW 檔 | — | 55 mA | V7.3 Table 4 |
| SHT40 加熱器 20 mW 檔 | — | 10 mA | V7.3 Table 4 |

**結論**：常規 1 Hz 量測對 USB 取電預算（<100 mA）**非瓶頸**；但 **200 mW 加熱器脈衝（max 100 mA）會單獨超出 100 mA 預算**，必須在 LDO 與 USB 供電側做預算分配（詳見架構稿 §2.4）。

## 5. 未驗證項目（Q-M8 剩餘）

1. **原廠 Datasheet 版本對應**：本次取得 V7.3（June 2026）為 SHT4x 家族總表；SHT40-AD1B-R3 的**單品訂貨代碼對應表（Table 11，位置 7/8/9）與 accuracy class 字元**未逐條比對 → 中。
2. **package drawing（recommended land pattern）**：V7.3 §5.4 僅給腳位與雷射標記，**未附 land pattern 尺寸表** → 需 pcb-agent 直接取元件庫 DFN-4-EP footprint。
3. **感測腔／感測面在封裝上的幾何位置**：V7.3 未量化 → 機構 M-05 對位基準仍為估算。
4. **條件限制**：「Fully functional in a condensing environment」為封面規格宣稱，具體允收條件與 RH 漂移需實測驗證。
5. **AHT20 / SHT30 原廠 Datasheet**：本案已不採用，**無需再取得**（D-032）。

## 6. 已驗證 / 未執行

**已驗證（Tier A，19 料號，2026-12-03 實際 part_lookup）**：MPN、製造商、Supplier Footprint、3D Model、Part Class、庫端 parameters。原始輸出見 `part_lookup_lcsc_SHT40_powerpath_set_20261203.md`。
**已驗證（Tier B）**：SHT4x 全系列電氣／精度／時序／加熱器／腳位／I2C CRC 參數。
**已驗證（API）**：19 料號庫存與單價（2026-12-03）。
**未執行**：ERC、DRC、電路模擬、實測；未做任何 EasyEDA 設計寫入。
**未覆蓋**：`sensor_comparison_v0.1`、`sensor_comparison_v0.2` 保留為歷史草稿。

## 7. 待老闆確認

1. **加熱器使用授權**：是否允許韌體在偵測到異常／冷凝時觸發加熱器脈衝（涉及 100 mA 峰值拉載與溫度偏移）？
2. **量測重複性等級**：建議 low（1.3 ms，功耗最低，符合 1 Hz）；若需較低噪聲可用 med（3.7 ms）。請確認取樣模式。
3. **I2C CRC**：韌體實作 CRC-8（poly 0x31）由誰負責（Q15）。
4. **Extended 換料費金額**（D-011）：SHT40 與保護器件、連接器皆為 Extended，換料費金額待老闆提供。
5. 是否同意將「加熱器峰值 100 mA 不得與 MCU/USB 峰值同時發生」列為韌體與硬體共同約束。
