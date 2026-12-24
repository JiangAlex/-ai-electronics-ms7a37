# 電路圖模組庫：RD 分拆任務單

日期：2026-12-23　對象：electronics-agent（RD）　來源：老闆指示「回填只寫 PostgreSQL，從現有 BOM 的電路拆出來，給 RD 分拆」

## 目標

把現有 BOM（`bom_items` 27 列）的電路拆成可重用模組，寫進 PostgreSQL `ms7a37` 的 `modules` / `module_ports` / `module_components`。

## 流程（每個模組都照做）

1. **先查庫**：`python3 tools/scripts/module_lib.py lookup --category <分類> [--q 關鍵字]`
   - exit 0：已有，直接引用，不要重建。
   - exit 3：未命中，才自建。
2. **自建**：寫一份 JSON（格式見 `module_lib.py` 檔頭），先試跑：
   `python3 tools/scripts/module_lib.py backfill <檔案>.json`（預設 ROLLBACK，不寫入）
3. 試跑通過、且列出的內容給 PM 看過後，才加 `--apply` 寫入。寫入的模組一律是 `draft`。
4. `released` 需 PM / 老闆核准，RD 不得自行改。

## 限制

- 只寫 PostgreSQL，不動 SQLite（SQLite 已降為備份）。
- 只新增，不覆蓋、不刪除既有模組。`module_key` 已存在會被拒絕。
- `module_components` 以 `component_key` 對應 `components`。**BOM 中 `component_key` 為空的列**（L1、Q1/Q2、J1、J_BAT、SW1-SW4、J_QL、L5、FFC、D1/D2）在 `components` 裡還沒有對應元件，回填會失敗。這些先列入「待補元件」，需要先查料（`part-lookup`）再補 `components`，不要編造料號。
- 分類只能用：`power_ldo`、`power_buck_boost`、`power_charger`、`power_protection`、`mcu_core`、`sensor_i2c`、`storage`、`scanner`、`usb`、`connector`、`other`。要新分類，先提出，不要自行改 migration。
- `module_key` 格式：`<類別>.<名稱>`，小寫英數與底線，例如 `power.buck_boost_3v3`。
- 每個模組至少要有 ports（`in` / `out` / `bidir`）與 components。

## 建議的第一批拆法（RD 可調整，需在回覆中說明理由）

| 建議模組 | 分類 | BOM 來源 |
|---|---|---|
| `power.buck_boost_3v3` | `power_buck_boost` | U2 TPS63020、L3、C1–C4、C17、R28、R29（`power.esp32s3_core` 已存在，先比對是否重疊，不要重複建立） |
| `power.li_ion_charger` | `power_charger` | U3 ETA6098D3K、R6、R7、Q1/Q2（Q1/Q2 待補元件） |
| `power.battery_adc_divider` | `power_protection` 或 `other` | R5、R11 |
| `storage.microsd_socket` | `storage` | J_SD（XUNPU-TF-110、LCKELEC-LCK-TF-110H2309-WLG 是兩個候選，只能挑一個，或註明二選一） |
| `usb.type_c_input` | `usb` | J1、D1/D2（待補元件） |
| `mcu.esp32s3_wroom` | `mcu_core` | U1 |

目前 BOM 沒有的分類（LDO、I²C 電量計、掃描模組）：先查庫，沒有就回報「BOM 無對應電路，暫不建立」，不要憑空建模組。

## 回報格式

寫入 `projects/<專案>/01_research/` 或 `02_schematic/` 的草稿區，內容包含：每個模組的 `module_key`、分類、ports、components、查庫結果（命中／未命中）、待補元件清單、待確認事項。不得自行批准任何關卡。
