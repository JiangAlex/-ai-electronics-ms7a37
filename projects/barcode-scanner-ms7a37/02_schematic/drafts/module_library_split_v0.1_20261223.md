# 電路圖模組庫分拆草稿 v0.1（2026-12-23）

- 產出者：electronics-agent（RD）
- 專案：barcode-scanner-ms7a37
- 對應關卡：**G2（Schematic）之準備工作**；前置關卡 G1 已於 2026-12-23 由 PM 批准（`reviews/gate_approval_report_G1_20261223.md`）
- 任務單：`shared/metadata/MODULE_LIBRARY_RD_BRIEF.md`
- 狀態：**AI 草稿，非正式版。本棒未寫入資料庫（未使用 `--apply`），未批准任何關卡，未修改 GATES.md / DECISIONS.md。**
- 修訂：v0.1-r2（2026-12-23，QA 第 1 次退回後修正）。本版相對前版的變更：§2.2 補 D-017 封裝衝突與 BOM／G1 選型分歧、§2.2 VBUS 描述刪除 Rs 2.2 kΩ／454.5 mA、§2.6 與 §3 補「未驗證」標記、§5 新增第 10、11 項待確認事項；`module_li_ion_charger.json` 與 `module_led_indicator_driver.json` 同步更新。

---

## 0. 本棒做了什麼／沒做什麼

做了：
1. 用 `tools/scripts/module_lib.py lookup` 查了全部 11 個合法分類。
2. 讀 `shared/metadata/pg_export/bom_items.psv`（27 列）、`components.psv`（27 筆元件）、`sourcing_gaps.psv`（10 筆缺口）與 `modules.psv`（既有 1 筆模組）。
3. 把 BOM 拆成 6 個模組草稿，每個寫一份 JSON，跑 `backfill` 試跑，全部通過。
4. 對 11 列沒有元件的 BOM 列，用 `tools/scripts/part_lookup.py`（EasyEDA 官方系統元件庫）查料。

沒做（刻意不做）：
- **沒有加 `--apply`**：資料庫 `modules` 仍是原來的 1 筆（`power.esp32s3_core`），`module_ports` 3 筆、`module_components` 2 筆，與本棒開始前相同（實測 SQL 見 §4）。
- 沒有替 11 列缺元件的 BOM 列編造料號、沒有把沒有元件的 refdes 放進任何模組。
- 沒有批准關卡、沒有改 GATES.md / DECISIONS.md、沒有碰 SQLite。

---

## 1. 查庫結果（全部 11 個合法分類）

`python3 tools/scripts/module_lib.py lookup --category <分類>`，2026-12-23 實測：

| 分類 | 結果 | 結束碼 | 既有 module_key |
|---|---|---|---|
| power_buck_boost | **命中 1 筆** | 0 | `power.esp32s3_core`（draft，v0.1，3 ports／2 components） |
| power_charger | 未命中 `[]` | 3 | — |
| power_protection | 未命中 `[]` | 3 | — |
| mcu_core | 未命中 `[]` | 3 | — |
| storage | 未命中 `[]` | 3 | — |
| usb | 未命中 `[]` | 3 | — |
| power_ldo | 未命中 `[]` | 3 | — |
| sensor_i2c | 未命中 `[]` | 3 | — |
| scanner | 未命中 `[]` | 3 | — |
| connector | 未命中 `[]` | 3 | — |
| other | 未命中 `[]` | 3 | — |

> 結束碼 3 是「未命中」的一般結果，非錯誤。
> **除 `power_buck_boost` 之外全部未命中 → 本棒自建的 6 個模組中，除 buck-boost 外全部是新建；未與既有模組重複。**

### 1.1 與既有 `power.esp32s3_core` 的比對結果（重疊檢查）

既有模組 `power.esp32s3_core` 內容（`modules.psv` / `module_ports.psv` / `module_components.psv` 實讀）：

| 項目 | 既有模組內容 | 本棒 `power.buck_boost_3v3` | 是否重疊 |
|---|---|---|---|
| 描述 | 「WROOM-1 supply rails: 3V3 buck-boost + bulk/decoupling per 0603 policy」 | SYS_3V3 buck-boost 完整級（IC＋電感＋Cin/Cout＋R28） | **描述意圖重疊** |
| components | C1 = SAMSUNG-CL21A226MAQNNNE（22 uF/25 V/**0805**，role=bulk）；C2 = SAMSUNG-CL10B104KB8NNNC（100 nF，role=decoupling） | C1/C2 = MURATA-GRM188R60J106ME84D（10 uF/0603，role=buck_boost_cin）；C3/C4/C17 = 22 uF/0603；另有 U2/L3/R28 | **refdes 相同但元件不同 → 內容不一致** |
| BOM 對照 | BOM 的 C1/C2 是 **10 uF/0603（TPS63020 CIN）**，不是 0805/22 uF；100 nF 的 C2 在 BOM 27 列裡**沒有對應列** | 與 BOM 一致 | **既有模組的 refdes 與 BOM 衝突** |

**結論**：既有模組 `power.esp32s3_core` 是一個 2 元件的殘缺 stub，其 refdes（C1/C2）與 BOM 的 C1/C2（10 uF/0603 buck-boost CIN）**指向不同元件**，且它的 C2（100 nF）在 BOM 中根本不存在。本棒**沒有**去修改既有模組（限制：只新增、不覆蓋），而是另建 `power.buck_boost_3v3` 完整描述 SYS_3V3 供電級。兩者是否合併、或既有 stub 應改掛到 `mcu.esp32s3_wroom`，**留待 PM／老闆裁示**（§5 第 1 項）。

---

## 2. 模組逐項說明

### 2.1 `power.buck_boost_3v3`

- **分類**：power_buck_boost
- **查庫結果**：**命中**（同分類既有 `power.esp32s3_core`）；因該既有模組為殘缺 stub 且 refdes 與 BOM 衝突，另建完整級，見 §1.1
- **ports（3）**

| port | 方向 | net_type | 說明 | 來源 |
|---|---|---|---|---|
| VIN | in | pwr | 電池 VBAT 輸入，3.0–4.2 V | G1 電源樹；D-015 電池 |
| SYS_3V3 | out | pwr | 3.3 V 系統輸出（TPS63020DSJR 3 A／DSJT 2 A）；FB 設定 3.278 V | `g1_circuit_architecture_v0.1_20261221.md` §2；TI SLVS916I |
| GND | bidir | gnd | 共地；IC EPAD 接 GND | G1 §7.4 |

- **components（8）**

| refdes | component_key | 數量 | 角色 | 值 | 料號 | 來源 |
|---|---|---|---|---|---|---|
| U2 | TI-TPS63020 | 1 | regulator | — | C15483 | BOM row 2；D-025（VSON-14-EP 為 D-017 例外） |
| L3 | COILCRAFT-XFL4020-152MEC | 1 | inductor | 1.5uH | C3033018 | BOM row 4；part_lookup 2026-12-23（Isat 4.1 A、DCR 14.4 mΩ） |
| C1 | MURATA-GRM188R60J106ME84D | 1 | buck_boost_cin | 10uF | C192094 | BOM row 24；TI SLVS916I Table 4 |
| C2 | MURATA-GRM188R60J106ME84D | 1 | buck_boost_cin | 10uF | C192094 | BOM row 25 |
| C3 | MURATA-GRM188R61A226ME15L | 1 | buck_boost_cout | 22uF | C167429 | BOM row 26；TI SLVS916I §8.2.2.3 |
| C4 | MURATA-GRM188R61A226ME15L | 1 | buck_boost_cout | 22uF | C167429 | BOM row 27 |
| C17 | MURATA-GRM188R61A226ME15L | 1 | buck_boost_cout | 22uF | C167429 | BOM row 28 |
| R28 | YAGEO-RC0603FR-071ML | 1 | feedback_divider | 1M | C105578 | BOM row 22；part_lookup 實測 1MΩ ±1% |

- **試跑輸出原文**：`試跑通過（已 ROLLBACK，未寫入）：power.buck_boost_3v3`
- **未納入**：R29（FB 下側電阻）——元件庫只有 `YAGEO-RC0603FR-0718KL`（part_lookup 實測 **18 kΩ**），而 BOM row 23 寫 180k、TPS63020 分壓需 180k（0.5×(1+1M/180k)=3.2778 V；若用 18k 得 28.3 V）。正確料號 `RC0603FR-07180KL` / **C123419**（part_lookup 實測 180 kΩ ±1%）**尚未在元件庫**。見 §3 待補元件 #1。
- **JSON 檔**：`/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/module_buck_boost_3v3.json`

### 2.2 `power.li_ion_charger`（**不完整版**）

- **分類**：power_charger
- **查庫結果**：**未命中**（exit 3）→ 自建
- **ports（4）**

| port | 方向 | net_type | 說明 | 來源 |
|---|---|---|---|---|
| VBUS | in | pwr | USB-C 5 V 輸入。**本模組不含 Rs 程式設定電阻**：Rs 2.2 kΩ／454.5 mA 屬 G1 選定之 MCP73831 方案，既不在本模組 components（§2.2 components 表）內，也不在 `bom_items.psv` 全 27 列內；ETA6098 以 R6=3k／R7=82k 設 ISET，**實際充電電流未驗證（Tier X，gap M-5），待 G2 依 ETA6098 datasheet 確認** | `g1_part_selection_v0.1_20261221.md` L83/L326（Rs 來源，但非本模組元件） |
| VBAT | out | pwr | 電池正極，充至 4.2 V；**無 power-path** | components 描述「no power-path」 |
| ISET | bidir | analog | 充電電流設定節點，R6=3k／R7=82k；**實際充電電流未驗證（Tier X，gap M-5）** | BOM row 31/32 |
| GND | bidir | gnd | 共地 | — |

- **components（3）**

| refdes | component_key | 數量 | 角色 | 值 | 料號 | 來源 |
|---|---|---|---|---|---|---|
| U3 | ETA-ETA6098D3K | 1 | charger | — | C3033061 | BOM row 3（**TDFN-10-EP 3×3**；元件庫 `components.psv` 第 3 行、part_lookup C3033061 實測 Supplier Footprint = TDFN-10-EP(3x3)）；距袋體投影 ≥8.0 mm（D-187）。**⚠ 封裝限制衝突（見下）**；**⚠ 與 G1 已批准選型分歧（見下）** |
| R7 | YAGEO-RC0603FR-0782KL | 1 | charger_iset | 82k | C137678 | BOM row 31；part_lookup 實測 82 kΩ ±1% |
| R6 | YAGEO-RC0603FR-073KL | 1 | charger_iset | 3k | C126358 | BOM row 32；part_lookup 實測 3 kΩ ±1% |

- **試跑輸出原文**：`試跑通過（已 ROLLBACK，未寫入）：power.li_ion_charger`
- **刻意未納入**：L1（2.2 uH/1.9 A/2520）、Q1/Q2（AO3401 P-FET）——兩者皆無元件（見 §3 待補元件 #2、#3）。因此這是**部分模組**，charge 電流為 Tier X、**未驗證**（gap M-5）。
- **⚠ 封裝限制衝突（D-017）**：ETA6098D3K 之封裝為 **TDFN-10-EP 3×3**（元件庫 `shared/metadata/pg_export/components.psv` 第 3 行；part_lookup `C3033061` 實測 Supplier Footprint = `TDFN-10-EP(3x3)`、3D Model = `TDFN-10_L3.0-W3.0-H0.8-P0.50`）。DECISIONS.md 第 23 行 **D-017（已確認）** 規定「IC／連接器／機構件封裝限制為手焊友善封裝（SOP／SOT），不採難手焊之 QFN／BGA 等」。TDFN-10-EP **不屬** SOP／SOT，屬難手焊封裝。D-017 已核准的例外僅兩項：**D-024（MAX17048，8-Lead TDFN-EP）** 與 **D-025（TPS63020，VSON-14-EP）**；**ETA6098D3K 不在例外之列** → 本元件與 D-017 直接衝突。本棒不自行改選（RD 不得推翻已確認決策），列入 §5 待確認事項第 10 項（是否改選 SOT 封裝充電 IC，或由老闆增列封裝例外裁示）。
- **⚠ 與 G1 已批准選型之分歧**：G1 已批准的選型是 **MCP73831T-2ATI/OT（C14879，SOT23-5，符合 D-017）**，來源 `01_research/drafts/g1_part_selection_v0.1_20261221.md` 第 83 行（元件選型表「充電 IC」列）與第 326 行（§9.2 充電鏈），以及 `02_schematic/drafts/g1_circuit_architecture_v0.1_20261221.md` 第 42 行（電源樹方塊圖「充電 IC MCP73831T-2ATI/OT（C14879，SOT23-5）」）與第 370 行（§9.1 方案 A 電路塊 B1「充電 IC MCP73831T-2ATI/OT（C14879）＋ Rs 2.2 kΩ」）。**但 BOM row 3 是 ETA6098D3K（C3033061，TDFN-10-EP）**。**本模組的處理方式：以 BOM 為準**（本棒任務單要求「把現有 BOM 拆成模組」，且 BOM 是目前元件庫中唯一有 `component_key` 的充電 IC 列，ETA6098D3K 已存在元件庫 `components` 表 id 3），因此模組採用 ETA6098D3K；**但此為未解分歧**，G1 審核包已批准的選型與 BOM 不一致，須由 PM／老闆裁示是「以 G1 選型 MCP73831 為準（BOM 改列）」還是「以 BOM ETA6098 為準（G1 選型需重審，且須先解 D-017 封裝衝突）」。列入 §5 待確認事項第 11 項。
- **ISET 公式與充電電流**：ETA6098 以 R6=3k／R7=82k 設 ISET，**實際充電電流未驗證（Tier X，gap M-5）**，ETA6098 之 ISET 公式亦**未重新查 datasheet**（僅引用 BOM row 3 註記）。D-187「距袋體投影 ≥8.0 mm」之數值來源同樣**未重新查 datasheet**。
- **JSON 檔**：`/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/module_li_ion_charger.json`

### 2.3 `power.battery_adc_divider`

- **分類**：power_protection
- **查庫結果**：**未命中**（exit 3）→ 自建
- **ports（3）**

| port | 方向 | net_type | 說明 | 來源 |
|---|---|---|---|---|
| VBAT | in | pwr | 電池正極 3.0–4.2 V | BOM row 29/30 |
| ADC_SENSE | out | analog | 分壓節點 = VBAT×100k/(200k+100k) = VBAT/3（4.2 V → 1.4 V，calc.py 實測 1.4） | calc.py 2026-12-23 |
| GND | bidir | gnd | 分壓下端參考 | — |

- **components（2）**

| refdes | component_key | 數量 | 角色 | 值 | 料號 | 來源 |
|---|---|---|---|---|---|---|
| R5 | YAGEO-RC0603FR-07200KL | 1 | divider_top | 200k | C105574 | BOM row 29；part_lookup 實測 200 kΩ ±1% |
| R11 | YAGEO-RC0603FR-07100KL | 1 | divider_bottom | 100k | C14675 | BOM row 30；part_lookup 實測 100 kΩ ±1% |

- **試跑輸出原文**：`試跑通過（已 ROLLBACK，未寫入）：power.battery_adc_divider`
- **⚠ 用途衝突**：D-013 已裁示電量偵測改採獨立電量計 IC（MAX17048，D-024），**不再採權威站 D-150 的分壓＋ADC 方案**；G1 審核包亦載明「IO8 舊分壓路徑因 D-013 不再使用」。此模組在目前決策下可能是**不採用**的電路，列出供 PM 裁示（§5 第 2 項）。因 BOM 仍有這兩列，先建立以保持 BOM 與模組庫對應完整。
- **JSON 檔**：`/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/module_battery_adc_divider.json`

### 2.4 `storage.microsd_socket`

- **分類**：storage
- **查庫結果**：**未命中**（exit 3）→ 自建
- **ports（6）**

| port | 方向 | net_type | 說明 | 來源 |
|---|---|---|---|---|
| SYS_3V3 | in | pwr | 卡座 3.3 V 供電（專用去耦電容尚未在 BOM 指派） | G1 §6 |
| SD_CLK | in | signal | SD_MMC 時脈 | G1 §7.1 |
| SD_CMD | bidir | signal | SD_MMC 命令線 | G1 §6 |
| SD_D0 | bidir | signal | SD_MMC 資料 0 | G1 §7.1 |
| SD_D3 | bidir | signal | SD_MMC 資料 3（候選料 2 上為卡偵測腳） | G1 §6 |
| GND | bidir | gnd | 共地 | — |

- **components（1）**

| refdes | component_key | 數量 | 角色 | 值 | 料號 | 來源 |
|---|---|---|---|---|---|---|
| J_SD | XUNPU-TF-110 | 1 | sd_socket | — | C266613 | BOM row 6；part_lookup 實測：Push-Pull、**Height Above Board 1.32 mm**、**無卡偵測腳** |

- **試跑輸出原文**：`試跑通過（已 ROLLBACK，未寫入）：storage.microsd_socket`
- **二選一註記**：另一候選 `LCKELEC-LCK-TF-110H2309-WLG`（BOM row 7，C50380695；part_lookup 實測：**有卡偵測腳**、板高 **2.3 mm**）。因 sourcing gap **M-4 未凍結**（CD 腳有無、板高差 0.98 mm 影響 SD 走廊與板背開口），本草稿採候選 1，並在 notes 與本報告標明二選一，最終由 PM／老闆裁示（§5 第 3 項）。兩者 refdes 同為 J_SD，不可同時放入。
- **JSON 檔**：`/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/module_microsd_socket.json`

### 2.5 `mcu.esp32s3_wroom`

- **分類**：mcu_core
- **查庫結果**：**未命中**（exit 3）→ 自建
- **ports（4）**

| port | 方向 | net_type | 說明 | 來源 |
|---|---|---|---|---|
| SYS_3V3 | in | pwr | 3.3 V 模組供電 | BOM row 1 |
| GND | bidir | gnd | 共地 | — |
| IO | bidir | signal | 通用 GPIO 群（I²C SDA 11／SCL 10、SD_MMC 14/17/16/21、掃碼 UART 44/43/TRIG 18、BOOT GPIO0） | G1 §7.1、§7.5 |
| EN | in | signal | Enable 輸入，**不得懸空**（10k 上拉＋RESET 鍵），pin 3 | G1 §7.4 |

- **components（1）**

| refdes | component_key | 數量 | 角色 | 值 | 料號 | 來源 |
|---|---|---|---|---|---|---|
| U1 | ESPRESSIF-ESP32-S3-WROOM-1-N16R8 | 1 | mcu_module | — | C2913202 | BOM row 1；SMD-76P 25.5×18 mm；Octal PSRAM → IO35/36/37 不可用、IO47/48 因 Flash 不可用（G1 §7.2）；D-018 板載天線、不設外接天線 |

- **試跑輸出原文**：`試跑通過（已 ROLLBACK，未寫入）：mcu.esp32s3_wroom`
- **依據**：D-026 已裁示面板採 Waveshare 整板（該區段自研取消）；G1 §1.3 方案 A 收斂結果＝自研板仍帶 WROOM-1 作唯一主控。
- **JSON 檔**：`/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/module_esp32s3_wroom.json`

### 2.6 `other.led_indicator_driver`

- **分類**：other
- **查庫結果**：**未命中**（exit 3）→ 自建
- **ports（3）**

| port | 方向 | net_type | 說明 | 來源 |
|---|---|---|---|---|
| CTRL | in | signal | MCU GPIO 驅動 NPN 基極（經基極電阻，阻值**未驗證／TBD**，G2 待辦） | G2 待辦 |
| LED_DRV | out | pwr | LED 陰極驅動節點（LED 與限流電阻尚未在 BOM，阻值**未驗證／TBD**） | BOM row 5 註記 |
| GND | bidir | gnd | 射極參考 | — |

- **components（1）**

| refdes | component_key | 數量 | 角色 | 值 | 料號 | 來源 |
|---|---|---|---|---|---|---|
| Q3 | MDD-S8050 | 1 | transistor | — | C139514 | BOM row 5；NPN SOT-23 |

- **試跑輸出原文**：`試跑通過（已 ROLLBACK，未寫入）：other.led_indicator_driver`
- **註記**：BOM row 5 註明「DLED 是否實作待裁（Q-E11）；位號將於 G2 重編（Q-E5）」。因 Q3 是 BOM 中唯一有元件卻無對應電路模組的元件，本棒補建此模組以免漏拆；LED 本體與限流電阻不在 BOM，屬待補（§3 #12）。**基極電阻阻值與 LED 限流電阻阻值皆未驗證／TBD（G2 待辦）**，不可視為已定案。
- **JSON 檔**：`/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/module_led_indicator_driver.json`

### 2.7 明確不建立的模組（理由）

| 建議模組 | 查庫 | 不建立理由 |
|---|---|---|
| `usb.type_c_input` | usb 分類未命中（exit 3） | J1（USB-C 母座）與 D1/D2（ESD）**皆無元件**（BOM row 10、16）。J1 雖查得 `USB616FC-C2014208` / **C7469031**（16Pin、SMD），但新增元件列屬另一棒的工作（且 C7469031 在 G1 架構文中已作為候選出現），本棒不擅自建元件行 → 模組無法完整建立，故不建立，列入待補元件（§3 #4、#5）。 |
| LDO 模組 | power_ldo 未命中（exit 3） | **BOM 無對應電路**，不憑空建模組。（G1 電源樹亦無獨立 LDO 級；SYS_3V3 由 TPS63020 供。） |
| I²C 電量計模組（MAX17048） | sensor_i2c 未命中（exit 3） | BOM 27 列**沒有** MAX17048 這列（元件庫有 `MAXIM-MAX17048` id 2，但 BOM 無其列）；且 D-013 已改採電量計 IC，該電路**尚未在 BOM 中建立** → 本棒不憑空建模組。列為待補（§3 #11）。 |
| 掃描模組（QL3301L） | scanner 未命中（exit 3） | BOM 27 列**沒有**掃描模組本體（只有 J_QL 接頭與 FFC，兩者皆無元件）→ 不憑空建模組。列為待補（§3 #7、#8）。 |
| 按鍵組 | connector 未命中（exit 3） | SW1–SW4 無元件；查得候選 `HX 3x4x2-2P-1.6N TACTILE SWITCH` / C49234124，但同 J1 理由，不擅自建元件行 → 不建立模組。列待補（§3 #6）。 |
| 電池座（J_BAT） | — | 無元件（查得 MX1.25-2P 系列僅偽編號 C9900xxxx，見 §3 #9）→ 不建立。 |
| 觸控 FPC 座（L5） | — | 無元件 → 不建立（§3 #10）。 |

---

## 3. 待補元件清單（component_key 為空 / 元件庫無對應）

BOM 27 列中，11 列 `component_key` 為空（`bom_items.psv` 的 `is_placeholder=1`、tier=X）。以下逐列列出已知資訊與 `part_lookup`（EasyEDA 官方系統元件庫）查料結果。**查不到的一律標「查不到」，不猜料號。**

| # | refdes | 已知資訊 | BOM 來源 | 查料結果（2026-12-23，part_lookup） | 結論 |
|---|---|---|---|---|---|
| 1 | R29 | 180k / 0603，FB 下側電阻 | BOM row 23（value=180k，供應商碼 C114610） | `C114610` = `RC0603FR-0718KL` = **18 kΩ**（實測）；正確 180 kΩ 為 `RC0603FR-07180KL` / **C123419**（實測 180 kΩ ±1%） | **有料號但元件庫未建此列**。元件庫現有 `YAGEO-RC0603FR-0718KL` 的 value 欄誤植為 18k，而 BOM 標 180k（**資料不一致，待裁示**）。本棒不放入模組。 |
| 2 | L1 | 2.2 uH / 1.9 A / 2520，charger 電感 | BOM row 8 | 關鍵字「2.2uH 2520 inductor」「2.2uH power inductor 2520 2A」「SWPA2520」→ 皆無**真實** 2520 2.2 uH 命中；最接近 `APSWPA252012S2R2MTF` / **C5363910** = 2.2 uH ±20%、**Isat 1.85 A**、DCR 216 mΩ、SMD 2.5×2 mm（實測） | **有近似候選 C5363910**（Isat 1.85 A vs BOM 標 1.9 A，幾乎相同，但製造商/封裝不同）。元件庫未建此列，且 BOM 未指定 MPN → **未驗證**，待裁示後補元件。 |
| 3 | Q1/Q2 | SOT-23 ×2，AO3401 charger 切換 | BOM row 9 | `AO3401` → **C305433**（BLUE ROCKET、SOT-23、P-ch、-4.2 A、-30 V、RDS(on) 60 mΩ@10 V；**LCSC 標「停产」**；part_lookup 實測 LCSC Part Name = 「P沟道,电流:-4.2A,耐压:-30V 停产」）；另有 `AO3401-L` / C41376482（PIELENST） | **有料號但 C305433 官方標示已停產（未驗證之替代料尚未選定）**；需改選在售 P-FET → 待裁示。 |
| 4 | J1 | USB-C 母座，SMD 16P | BOM row 10 | `USB Type-C 16pin SMD receptacle` → **C7469031** = `USB616FC-C2014208`、USB-SMD_16Pin、pseudo_code=false（實測）；其餘命中多為偽編號 C99xxxx | **有真實料號 C7469031**（G1 架構文已引用）。元件庫未建此列 → 待補。 |
| 5 | D1/D2 | USB-C ESD，B5819WS | BOM row 16 | `B5819WS` → **C179554**（SOD-323、Vf 600 mV@1 A、Vr 40 V、Io 1 A；實測）；另有 C51953485（CCX 同名）、C46471522（B5819WSL, SOD-323FL） | **有料號 C179554**（SOD-323，符合 D-016/封裝限制），元件庫未建此列 → 待補。 |
| 6 | SW1–SW4 | 按鍵 ×4：BOOT/RESET/掃描/滑動電源，封裝未定 | BOM row 12 | `SMD tactile switch 3x4` → `HX 3x4x2-2P-1.6N TACTILE SWITCH` / **C49234124**（SMD 4×3 mm、SPST、1.6 N、壽命 100k 次、實測）；`TS263065A` / C49023761（SMD 2.6×3 mm） | **有候選 C49234124**。但 SW1–SW4 之實際鍵盤配置/功能分工（尤其滑動電源鍵）尚未由 G4 確定 → 待裁示後補。 |
| 7 | J_QL | SMD 12P 0.5 mm，QL3301L 板端接頭 | BOM row 13（BOM 註：偽編號 C9900036520／C9900000203 不可用） | `FPC connector 12P 0.5mm horizontal` → 命中皆偽編號（C9900036520、C9900000203、C9900171718、C9900292676、C9900018562…），無真實料號 | **查不到可用的真實料號**（僅偽編號）→ 缺口保留 M-1。 |
| 8 | FFC | 200 mm 同面直連 12P/0.5 mm | BOM row 15（gap M-2） | `FFC 12P 200mm same side` → **returned 0**；`FPC 12P 0.5mm 200mm` → 全偽編號 | **查不到**（gap M-2 維持 open）。 |
| 9 | J_BAT | MX1.25 2P 電池座 | BOM row 11 | `MX1.25 2P` → 命中皆偽編號（C9900013951 MX1.25-2P-T、C9900097986、C9900005929…），無真實料號 | **查不到可用的真實料號**（僅偽編號）→ 缺口保留 M-1。 |
| 10 | L5 | SMD 6P 0.5 mm，觸控 FPC 座 | BOM row 14（BOM 註：僅偽編號不可用；D-156 待 electronics 於 G2 複核） | `FPC 0.5mm 6P connector` → 命中皆偽編號（C9900007660 FPC6-0.5mm、C9900007336、C9900018583…），無真實料號 | **查不到可用的真實料號** → 待 G2 複核（且 D-026 後觸控面板已改採 Waveshare 整板，L5 是否仍需要請裁示）。 |
| 11 | （不在 BOM）MAX17048 電量計 IC | 1S Li-ion 電量計，TDFN-8-EP，I²C 0x6C | 依 D-013／D-024 必須存在，但 **BOM 27 列無此列**；元件庫有 `MAXIM-MAX17048`（id 2，C2682616）但 lifecycle=obsolete、package 欄記 TQFN-12 | 元件庫已有該元件（但 lifecycle 標 obsolete 與 D-024 已定案之 TDFN-8-EP 不一致） | **BOM 缺列** → 需補 BOM 列與元件 lifecycle 修正後才能建 `sensor_i2c` 模組。**未驗證**：lifecycle=obsolete 與 package 欄位 TQFN-12 均為元件庫現況值，未向原廠 datasheet 覆核；**未驗證**：I²C 7-bit 位址／ALRT 門檻設定方式（G1 待辦）。 |

### 3.1 補充：BOM 既有元件但元件庫 value 不一致者

| 元件 | 元件庫 value | BOM value | 說明 |
|---|---|---|---|
| `YAGEO-RC0603FR-0718KL`（id 19） | 18k | 180k（BOM row 23） | 元件庫與 BOM 對同一 MPN 給不同阻值；TPS63020 分壓需 180k（C123419）。**待裁示**（見 #1）。 |

---

## 4. 資料庫狀態聲明

本棒**全程未使用 `--apply`**，`backfill` 皆為預設試跑（`ROLLBACK;`）。

試跑完成後實測（`psql -At`，2026-12-23；v0.1-r2 修正後再次實測，輸出相同）：

```
SELECT (SELECT count(*) FROM modules)||'|'||(SELECT count(*) FROM module_ports)||'|'||(SELECT count(*) FROM module_components)||'|'||(SELECT string_agg(module_key||':'||status,',') FROM modules);
-> 1|3|2|power.esp32s3_core:draft
```

**資料庫 `modules` 仍是原來的 1 筆**（`power.esp32s3_core`，status=draft），ports 3 筆、components 2 筆，與本棒開始前完全一致 → **沒有任何資料被寫入**。本棒產出的 6 個模組僅存在於 `02_schematic/drafts/` 的 JSON 檔，等待 PM 核准後才可 `--apply`。

另註：既有 `power.esp32s3_core` 的 status 為 `draft`，非 `released`；本棒未變更任何模組狀態（RD 不得自行改 released）。

---

## 5. 待確認事項（需 PM／老闆裁示）

1. **既有 `power.esp32s3_core` 與新建 `power.buck_boost_3v3` 的關係**（§1.1）：既有模組是 2 元件 stub，其 refdes C1/C2 與 BOM 的 C1/C2（10 uF/0603 buck-boost CIN）**指向不同元件**，且其 C2（100 nF）在 BOM 中不存在。選項：(a) 以 `power.buck_boost_3v3` 取代既有 stub（需刪除或改寫既有模組，超出 RD 權限，需 PM 指示）；(b) 既有 stub 改掛到 `mcu.esp32s3_wroom` 作為其供電子集合；(c) 兩者並存、G2 再整併。
2. **`power.battery_adc_divider` 是否仍採用**（§2.3）：D-013 已裁示採 MAX17048 電量計 IC，權威站 D-150 的分壓＋ADC 方案在本專案不採用；BOM 的 R5/R11 應保留還是移除？目前先建立模組以維持 BOM 對應完整。
3. **SD 卡座二選一**（§2.4）：`XUNPU-TF-110`（C266613，無 CD 腳、板高 1.32 mm）vs `LCKELEC-LCK-TF-110H2309-WLG`（C50380695，**有 CD 腳**、板高 2.3 mm）。sourcing gap **M-4 未凍結**，板高差 0.98 mm 直接影響 SD 走廊與板背開口（G2/G4 議題）。本棒採候選 1。
4. **R29 料號與元件庫資料修正**（§3 #1）：BOM row 23 標 180k，但元件庫 `YAGEO-RC0603FR-0718KL`（C114610）實為 18 kΩ；TPS63020 需 180 kΩ（正確料號 C123419）。需修正元件庫列（新增 C123419 或改 value）並同步 BOM，之後才能把 R29 納入模組。
5. **Q1/Q2 之 AO3401 已停產**（§3 #3）：C305433 在 LCSC 標示「停产」（part_lookup 實測 LCSC Part Name 含「停产」），需改選在售之 SOT-23 P-FET（**替代料未驗證／尚未選定**）；charge 電流仍為 Tier X、**未驗證**（gap M-5）。
6. **L1 電感候選**（§3 #2）：`APSWPA252012S2R2MTF`（C5363910，2.2 uH / Isat 1.85 A / 2520 級）與 BOM 標示「2.2 uH/1.9 A/2520」幾乎相符，但元件庫無此列且 BOM 未指定 MPN → **未驗證**，請裁示是否採此候選。
7. **缺元件列何時補進元件庫**（§3 #4、#5、#6、#11）：J1（D1/D2 已有料號）、SW1–SW4、MAX17048 BOM 列。補齊後即可建 `usb.type_c_input` 與 `sensor_i2c.fuel_gauge_max17048` 模組。
8. **DLED 是否實作**（§2.6）：Q-E11 未決；若不實作，`other.led_indicator_driver` 模組應一併撤除。
9. **`other.led_indicator_driver` 的分類**：本棒暫歸 `other`（無專屬分類），若 PM 認為需自訂分類，請提出後再改（RD 不自行改 migration）。
10. **⚠ ETA6098D3K 封裝與 D-017 衝突**（§2.2）：ETA6098D3K（C3033061）封裝為 **TDFN-10-EP 3×3**（元件庫 `components.psv` 第 3 行；part_lookup C3033061 實測 `TDFN-10-EP(3x3)`），不符 DECISIONS.md 第 23 行 D-017「IC 限手焊友善封裝（SOP／SOT）」；D-017 之例外僅 MAX17048（D-024）與 TPS63020（D-025），**ETA6098 不在例外之列**。選項：(a) 改選符合 D-017 之 SOT 封裝充電 IC（即 G1 已批准之 MCP73831T-2ATI/OT，SOT23-5）；(b) 由老闆增列封裝例外裁示，維持 ETA6098；(c) 維持 ETA6098 但承擔手焊風險（須評估熱風槍／SMT 貼裝）。RD 不自行改選。
11. **⚠ BOM 與 G1 已批准選型之分歧（充電 IC）**（§2.2）：G1 已批准選型為 **MCP73831T-2ATI/OT（C14879，SOT23-5）**（`g1_part_selection_v0.1_20261221.md` L83／L326、`g1_circuit_architecture_v0.1_20261221.md` L42／L370），**BOM row 3 卻是 ETA6098D3K（C3033061，TDFN-10-EP）**。本模組**以 BOM 為準**建置（理由：本棒任務單要求拆現有 BOM，且 ETA6098 是元件庫中唯一有 `component_key` 的充電 IC 列），但分歧未解，須裁示：(a) 以 G1 選型 MCP73831 為準，BOM 改列並重算 ISET/Rs；(b) 以 BOM ETA6098 為準，G1 選型須重審且須先解 D-017 封裝衝突（第 10 項）；(c) 兩案並陳，G2 裁示。

---

## 6. JSON 檔對應表（PM 可逐一檢查）

| # | module_key | 分類 | ports | components | 試跑 | 查庫 | JSON 檔完整絕對路徑 |
|---|---|---|---|---|---|---|---|
| 1 | power.buck_boost_3v3 | power_buck_boost | 3 | 8 | 通過 | 命中（power.esp32s3_core，見 §1.1） | /home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/module_buck_boost_3v3.json |
| 2 | power.li_ion_charger | power_charger | 4 | 3 | 通過 | 未命中 | /home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/module_li_ion_charger.json |
| 3 | power.battery_adc_divider | power_protection | 3 | 2 | 通過 | 未命中 | /home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/module_battery_adc_divider.json |
| 4 | storage.microsd_socket | storage | 6 | 1 | 通過 | 未命中 | /home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/module_microsd_socket.json |
| 5 | mcu.esp32s3_wroom | mcu_core | 4 | 1 | 通過 | 未命中 | /home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/module_esp32s3_wroom.json |
| 6 | other.led_indicator_driver | other | 3 | 1 | 通過 | 未命中 | /home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/module_led_indicator_driver.json |

## 7. 試跑輸出原文（全部 6 筆，逐一執行）

```
=== module_buck_boost_3v3.json ===
試跑通過（已 ROLLBACK，未寫入）：power.buck_boost_3v3
EXIT=0
=== module_li_ion_charger.json ===
試跑通過（已 ROLLBACK，未寫入）：power.li_ion_charger
EXIT=0
=== module_battery_adc_divider.json ===
試跑通過（已 ROLLBACK，未寫入）：power.battery_adc_divider
EXIT=0
=== module_microsd_socket.json ===
試跑通過（已 ROLLBACK，未寫入）：storage.microsd_socket
EXIT=0
=== module_esp32s3_wroom.json ===
試跑通過（已 ROLLBACK，未寫入）：mcu.esp32s3_wroom
EXIT=0
=== module_led_indicator_driver.json ===
試跑通過（已 ROLLBACK，未寫入）：other.led_indicator_driver
EXIT=0
```

（單檔重跑亦已確認：`module_buck_boost_3v3.json` 與 `module_led_indicator_driver.json` 各自單獨執行，輸出同樣為 `試跑通過（已 ROLLBACK，未寫入）…`，EXIT=0。）

**v0.1-r2 修正後之重跑（2026-12-23 13:06:39，6 檔逐一執行，輸出與上列逐字相同）**：`module_li_ion_charger.json` 與 `module_led_indicator_driver.json` 修正後重新試跑仍為「試跑通過（已 ROLLBACK，未寫入）：power.li_ion_charger」／「試跑通過（已 ROLLBACK，未寫入）：other.led_indicator_driver」，EXIT=0。

---

## 8. 來源清單

| 項目 | 來源 | 日期 |
|---|---|---|
| BOM 27 列 | `shared/metadata/pg_export/bom_items.psv`（id 1–32，含跳號） | 2026-12-23 讀 |
| 元件庫 27 筆 | `shared/metadata/pg_export/components.psv` ＋ PostgreSQL `components` 表實查 | 2026-12-23 |
| 既有模組 | `shared/metadata/pg_export/modules.psv`、`module_ports.psv`、`module_components.psv` ＋ PostgreSQL 實查 | 2026-12-23 |
| 料號缺口 | `shared/metadata/pg_export/sourcing_gaps.psv`（M-1…M-10） | 2026-12-23 |
| 查庫結果 | `tools/scripts/module_lib.py lookup --category <cat>`（全部 11 類） | 2026-12-23 |
| 試跑結果 | `tools/scripts/module_lib.py backfill <json>`（預設 ROLLBACK，無 `--apply`） | 2026-12-23 |
| 料號查詢 | `tools/scripts/part_lookup.py search / lcsc`（EasyEDA 官方系統元件庫；庫存與價格未查） | 2026-12-23 |
| 計算 | `tools/scripts/calc.py`：0.5×(1+1M/180k)=3.277777778；0.5×(1+1M/18k)=28.27777778；4.2/(200k+100k)×100k=1.4；1000/2.2=454.5454545（**最後一項為 MCP73831 之 Rs 程式電流公式，非 ETA6098、非本模組元件；本模組充電電流未驗證**） | 2026-12-23 |
| 料號複驗 | `tools/scripts/part_lookup.py lcsc C3033061`（ETA6098D3K, Supplier Footprint = TDFN-10-EP(3x3)）、`lcsc C14879`（MCP73831T-2ATI/OT, SOT-23-5, Charge Current Max 550mA）、`lcsc C305433`（AO3401, LCSC Part Name 含「停产」） | 2026-12-23 |
| 電路架構 | `projects/barcode-scanner-ms7a37/02_schematic/drafts/g1_circuit_architecture_v0.1_20261221.md` | 2026-12-21 |
| 元件選型 | `projects/barcode-scanner-ms7a37/01_research/drafts/g1_part_selection_v0.1_20261221.md` | 2026-12-21 |
| 決策 | `projects/barcode-scanner-ms7a37/DECISIONS.md`（D-002～D-027） | 2026-12-23 讀 |

---

**本文件為 AI 草稿。未批准任何關卡；未寫入 PostgreSQL；未修改 GATES.md / DECISIONS.md。**
