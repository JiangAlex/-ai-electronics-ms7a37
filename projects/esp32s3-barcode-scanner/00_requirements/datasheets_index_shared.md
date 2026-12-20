# 共用元件文件索引（Datasheet Index）

本檔為**全域共用**索引，不屬於任何單一專案。
對應決策：D-003（命名／欄位規範）、D-004（共用歸屬，2026-12-19）。

規則：
1. 新增或更新任何共用文件，**必須**在本表增／改一列。
2. 檔名格式：`<kind>_<mfr>_<mpn>_<version>.<ext>`，全小寫、底線分隔。
3. 版本更新**不覆蓋**舊檔：新檔 + 新列；舊列標註「已被 X 取代」，並把 `is_current` 設為 0。
4. 「用途」欄不可留空，須寫明是哪顆元件／哪條電路。
5. SHA-256 由 `sha256sum <file>` 產生。

---

## 索引

| 料號 / 型號 | 檔名 | 類型 | 供應商 | 版本 / 日期 | 來源網址 | SHA-256 | 用途 |
|---|---|---|---|---|---|---|---|
| ESP32-S3-WROOM-1-N16R8 | `datasheet_espressif_esp32-s3-wroom-1_n16r8_v1.4.pdf` | datasheet | Espressif | v1.4 | https://www.espressif.com/sites/default/files/documentation/esp32-s3-wroom-1_wroom-1n16r8_datasheet_en.pdf | （待填，檔案尚未搬入） | ESP32-S3 主控模組；腳位、Flash/PSRAM 容量、strapping 腳 |
| MAX17048 | `datasheet_analog-devices_max17048_slvs.pdf` | datasheet | Analog Devices / Maxim | SLVS873 | https://www.analog.com/media/en/technical-documentation/data-sheets/max17048.pdf | （待填，檔案尚未搬入） | 1S 鋰電 fuel gauge；真腳位 VDD/CTG/CELL/GND/ALRT/QSTRT/SCL/SDA + EP |
| TPS63020 | `datasheet_ti_tps63020_slvs916i.pdf` | datasheet | Texas Instruments | SLVS916I | https://www.ti.com/lit/ds/symlink/tps63020.pdf | （待填，檔案尚未搬入） | Buck-boost 電源；輸出電容 sizing §8.2.2.3、ISET 計算 |
| CL21A226MAQNNNE | `datasheet_samsung_cl21a226maqnnne_r01.pdf` | datasheet | Samsung Electro-Mechanics | R01 | https://product.samsungsem.com/mlcc | （待填，檔案尚未搬入） | 22 µF 25 V X5R 0603 電源電容；DC-bias 降容依 Product Manual §2-7.1 |

---

## 狀態

- 資料庫內已登記 4 份文件（`shared/metadata/component_library.db` 的 `documents` 表）。
- **檔案本體尚未搬入** `shared/reference/datasheets/`；需派棒給 electronics／RD 執行搬遷、重命名、算 SHA-256，再回填本表。
- 權威 repo `/home/alex_chiang/ai-electronics/projects/esp32s3-barcode-scanner/` 內既有 31 份 PDF 待整治（含試抓殘檔 `dg_try.pdf`、`dg_try3.pdf`、`dg_pdf_try.pdf`、`_hw_latest.pdf`，以及命名不规范的 `xfl4020.pdf`、`grm21_226.pdf`、`ws28_sch.pdf`、`q.txt`）。
