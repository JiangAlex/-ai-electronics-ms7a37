# 共用元件文件索引（Datasheets Index）

專案：esp32s3-barcode-scanner（但本索引為全域共用資源，依 D-004）

維護者：PM（orgarch-pm）
最後更新：2026-12-20
共用庫位置：`shared/reference/datasheets/`
索引規則：D-003（檔名格式、必填欄位）

本索引的每一列 SHA-256 皆由 `sha256sum` 實際計算，搬入前後與來源檔逐一比對相符。

欄位說明：

- 料號：對應的元件／模組識別碼（MPN 或文件自身料號）
- 檔名：共用庫內的實際檔名（含副檔名）
- 類型：`datasheet` / `hardware_guideline` / `integration_manual` / `mechanical_drawing`
- 供應商：製造商或文件發行方
- 版本／下載日期：文件版本或本機搬入日期
- 來源網址：原始下載網址；不可追溯者明確標註
- SHA-256：檔案完整雜湊值
- 用途：此文件支撐哪顆元件／哪條電路

---

## 1. Espressif ESP32-S3 系統

| 料號 | 檔名 | 類型 | 供應商 | 版本／下載日期 | 來源網址 | SHA-256 | 用途 |
|---|---|---|---|---|---|---|---|
| ESP32-S3 | datasheet_espressif_esp32-s3-series_v2.2.pdf | datasheet | Espressif | v2.2 / 2026-12-20 | https://www.espressif.com/sites/default/files/documentation/esp32-s3_datasheet_en.pdf | 2d5a7cb7fd559d8d972bd88db32669c0196d23f22d7afaafb0f63d099b589a3f | U1 ESP32-S3-WROOM-1 模組本體規格（Flash/PSRAM/GPIO 限制） |
| ESP32-S3-WROOM-1 / WROOM-1U | datasheet_espressif_esp32-s3-wroom-1_wroom-1u.pdf | datasheet | Espressif | 2026-12-20 | https://www.espressif.com/sites/default/files/documentation/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf | 27d71971da07c280c6068d08c74720d1a25b8f20cf8494dc1765bdd28d40d435 | U1 模組封裝尺寸、腳位對應與天线規格 |
| ESP32-S3 | hardware_guideline_espressif_esp32-s3_hw_guidelines.pdf | hardware_guideline | Espressif | 2026-12-20 | https://www.espressif.com/sites/default/files/documentation/esp32-s3_hardware_guidelines_en.pdf | f2d24a58733307bab0f4b751ee1bfed6c936d2fb9491f9cb9adf6f6c2d57a26d | 硬體設計規範：strapping 腳位、keep-out、電源與天線擺放 |

文字版：無對應乾淨文字層（來源僅 PDF）。

## 2. 電源轉換

| 料號 | 檔名 | 類型 | 供應商 | 版本／下載日期 | 來源網址 | SHA-256 | 用途 |
|---|---|---|---|---|---|---|---|
| TPS63020 | datasheet_ti_tps63020.pdf | datasheet | Texas Instruments | SLVS916I / 2026-12-20 | 未追溯（RD 抓取，原始 URL 未記錄） | d117773bb7370fd79377bc70ce987eec3469ea5979547a09df52fca5f95b2e69 | U2 升降壓電源：§8.2.2.3「three times 22 µF」輸出電容、Table 1/4 電容電阻組合、DC-bias derating 註記 |
| TPS63020 | datasheet_ti_tps63020.txt | datasheet | Texas Instruments | 同上 / 2026-12-20 | 同上 | 9f491bb6e7eda2ad8fbf7525efc34a02a9b35720f7b7aea860a171c5cbe2d19b | 同上（文字層，供 grep 檢索用） |
| ETA6098 | datasheet_eta_eta6098.pdf | datasheet | ETA (Everest Semiconductor) | 2026-12-20 | 未追溯（RD 抓取，原始 URL 未記錄） | 27c352eeefd302bb7b2624af2e95e37e218701f6ef6282fc13081e21583db928 | U3 電源管理／充電 IC：ISET 電阻設定、充放電路徑 |
| ETA6098 | datasheet_eta_eta6098.txt | datasheet | ETA (Everest Semiconductor) | 同上 / 2026-12-20 | 同上 | 51327586e1556cc5ac7f367e46804301486d36046cf3b9fe9f832af6d0a50ae6 | 同上（文字層） |

## 3. 電池與電壓監測

| 料號 | 檔名 | 類型 | 供應商 | 版本／下載日期 | 來源網址 | SHA-256 | 用途 |
|---|---|---|---|---|---|---|---|
| MAX17048 | datasheet_analog-devices_max17048.pdf | datasheet | Analog Devices / Maxim | 2026-12-20 | 未追溯（RD 抓取，原始 URL 未記錄） | 70dc8eef0e012276dcdc58b6dce64af08258304bcf865ceace64e856b8029330 | 電池電量計：真腳位（VDD/CTG/CELL/GND/ALRT/QSTRT/SCL/SDA＋EP→GND）、電壓量測 |
| MAX17048 | datasheet_analog-devices_max17048.txt | datasheet | Analog Devices / Maxim | 同上 / 2026-12-20 | 同上 | da112a1c8a89b7439f00486515effa530277334de9d16f14fd973361cb276ed1 | 同上（文字層） |

## 4. 被動元件

| 料號 | 檔名 | 類型 | 供應商 | 版本／下載日期 | 來源網址 | SHA-256 | 用途 |
|---|---|---|---|---|---|---|---|
| C02E21 | datasheet_murata_c02e21_mlcc-general.pdf | datasheet | Murata | 2026-12-20 | 未追溯（RD 抓取，原始 URL 未記錄） | 9a8a89cd730ba1b1b678b51bad5ab28083f45ed6a8d1ee61fcf7180834feebb5 | 0603 MLCC 通用規格：容值代碼、電壓代碼、DC-bias 曲線（用於 22 µF 0603 選料） |
| C02E21 | datasheet_murata_c02e21_mlcc-general.txt | datasheet | Murata | 同上 / 2026-12-20 | 同上 | 9167643e3589c399aead9e4e4ac04417d4384b5186a1b25190d340cfbbee4dd9 | 同上（文字層） |
| CL10A226MP8NRNC | datasheet_samsung_cl10a226mp8nrnc.pdf | datasheet | Samsung Electro-Mechanics | 2026-12-20 | 未追溯（RD 抓取，原始 URL 未記錄） | 840495d4eebfaceda78a267b615b2082840e8fcd6dc67df297899a2634440fde | 0603 22 µF 10 V X5R 參考料號規格（文推導 MPN，非 part_lookup 實查） |
| CL10A226MP8NRNC | datasheet_samsung_cl10a226mp8nrnc.txt | datasheet | Samsung Electro-Mechanics | 同上 / 2026-12-20 | 同上 | f5374a67deb3a038b97a9692014b93845ea72de31f6e3d6952f8b15bb36073af | 同上（文字層） |
| MLCC Product Manual | datasheet_samsung_mlcc_product_manual_2014.pdf | datasheet | Samsung Electro-Mechanics | 2014 / 2026-12-20 | 未追溯（RD 抓取，原始 URL 未記錄） | 96baebe4bd0ce363e87be28b5b003f511f1502e084a6fc4f02333ded56c808f6 | 0603／0805 MLCC 料號對照表與 §2-7.1 DC-bias 曲線（用於 D-002 之 0603 電源電容驗算） |
| MLCC Product Manual | datasheet_samsung_mlcc_product_manual_2014.txt | datasheet | Samsung Electro-Mechanics | 同上 / 2026-12-20 | 同上 | 666a3ef1350ebed9d8143075a71eda792a7287717efa478f57beea87f8565845 | 同上（文字層） |

## 5. 介面與保護

| 料號 | 檔名 | 類型 | 供應商 | 版本／下載日期 | 來源網址 | SHA-256 | 用途 |
|---|---|---|---|---|---|---|---|
| TPD2E2U06 | datasheet_ti_tpd2e2u06_rev-c.pdf | datasheet | Texas Instruments | Rev. C / 2026-12-20 | 未追溯（RD 抓取，原始 URL 未記錄） | a133b86ea3d3c3d34667339b92d3b5e98d541d10e9775d63e7cdfa153794f4ed | USB-C 端口 ESD 保護：腳位配置與接法 |
| TPD2E2U06 | datasheet_ti_tpd2e2u06_rev-c.txt | datasheet | Texas Instruments | 同上 / 2026-12-20 | 同上 | c7f44dcf12d0ab60515e5f5d6a26335808242ed759db2fccedd74ee0e84f364e | 同上（文字層） |
| SN74LVC2T45 | datasheet_tx_sn74lvc2t45.pdf | datasheet | Texas Instruments | 2026-12-20 | 未追溯（RD 抓取，原始 URL 未記錄） | e8f75e820b0976633b5a740c4ea8e4565bab7b42986a05f2812b0e5a0644acd6 | 雙向位準轉換器（I2C／UART）：方向控制腳位與供應電壓 |
| SN74LVC2T45 | datasheet_tx_sn74lvc2t45.txt | datasheet | Texas Instruments | 同上 / 2026-12-20 | 同上 | b24e514cb66b5ed44061dd248863def4d3d7910bd32cad0352e4d3e7720581e7 | 同上（文字層） |

## 6. 電感

| 料號 | 檔名 | 類型 | 供應商 | 版本／下載日期 | 來源網址 | SHA-256 | 用途 |
|---|---|---|---|---|---|---|---|
| XFL4020 | datasheet_coilcraft_xfl4020.pdf | datasheet | Coilcraft | 2026-12-20 | 未追溯（RD 抓取，原始 URL 未記錄） | 6dca915ac1daa47210f7708a7540221ffef4f34a88a8621c94bd50cdf48647e6 | L3 1.5 µH 功率電感：額定電流、DCR、封裝尺寸（4×4×2 mm） |
| XFL4020 | datasheet_coilcraft_xfl4020.txt | datasheet | Coilcraft | 同上 / 2026-12-20 | 同上 | e6a26f3de80278666cdd3150dc4d349c433c583e4186f1b9dff5291af22eae72 | 同上（文字層） |

## 7. 觸控

| 料號 | 檔名 | 類型 | 供應商 | 版本／下載日期 | 來源網址 | SHA-256 | 用途 |
|---|---|---|---|---|---|---|---|
| GT911 | datasheet_goodix_gt911.pdf | datasheet | Goodix | 2026-12-20 | 未追溯（RD 抓取，原始 URL 未記錄） | 227d240eb4344a643237ffcbff0da08d4765dd75f6d335382c283a77fc26c8ab | 電容式觸控 IC：I2C 位址、INT 腳位、重置時序 |
| GT911 | datasheet_goodix_gt911.txt | datasheet | Goodix | 同上 / 2026-12-20 | 同上 | 1aa19639db44295c78c573614b7fc6997cf27114b9812d63b05d58b5d0a20d3f | 同上（文字層） |

## 8. 連接器

| 料號 | 檔名 | 類型 | 供應商 | 版本／下載日期 | 來源網址 | SHA-256 | 用途 |
|---|---|---|---|---|---|---|---|
| TF-110 | datasheet_lckelec_lck-tf-110hxxxx09-wlg.pdf | datasheet | LCKELEC | 2026-12-20 | 未追溯（RD 抓取，原始 URL 未記錄） | f476018872faebbbb04263808e1b6187022eef03b0a8523c6e00ef15ca06fc67 | J_SD microSD 座：腳位定義、CD 腳有無、板高（2.3 mm 版本） |
| TF-110 | datasheet_lckelec_lck-tf-110hxxxx09-wlg.txt | datasheet | LCKELEC | 同上 / 2026-12-20 | 同上 | fc2baec5e3d42944a5e5793de0b988bcd87edcaa020d47fa7f231974e52d4c93 | 同上（文字層） |

## 9. 模組與機構

| 料號 | 檔名 | 類型 | 供應商 | 版本／下載日期 | 來源網址 | SHA-256 | 用途 |
|---|---|---|---|---|---|---|---|
| QL3301L | integration_manual_quectel_ql3301l_r1.pdf | integration_manual | Quectel | R1 / 2026-12-20 | 未追溯（RD 抓取，原始 URL 未記錄） | 9a3a1e6500ee53fc5613d3af245d16f72c0e4c109141078d84caa2dba09cb4be | 4G 模組整合手冊：天線、SIM、電源時序、射頻佈局 |
| QL3301L | integration_manual_quectel_ql3301l_r1.txt | integration_manual | Quectel | 同上 / 2026-12-20 | 同上 | fb3dbf39eee64d30e3137937110edc40d6272bcf0858b8a176f8862ed30cf610 | 同上（文字層） |
| ESP32-S3-Touch-LCD-2.8 | datasheet_waveshare_esp32-s3-touch-lcd-2.8.pdf | datasheet | Waveshare | 2026-12-20 | https://web.archive.org/web/20260712090102/https://files.waveshare.com/wiki/ESP32-S3-Touch-LCD-2.8/ESP32-S3-Touch-LCD-2.8.pdf | ff9b842b8254e4045c2824f449e0c259f76c3b8658d3ec359f288e458a833c88 | 參考板原理圖與 LCD 介面（Z3_Panel 區段參照） |
| ESP32-S3-Touch-LCD-2.8 | datasheet_waveshare_esp32-s3-touch-lcd-2.8.txt | datasheet | Waveshare | 同上 / 2026-12-20 | 同上 | d0fd4c927cca510726a01ac593dfc7baf9ef2be3cf99316a1bde6cc78b60255f | 同上（文字層） |
| ESP32-S3-Touch-LCD-2.8 | mechanical_drawing_waveshare_esp32-s3-touch-lcd-2.8_structure.pdf | mechanical_drawing | Waveshare | 2026-12-20 | https://web.archive.org/web/20260712090102/https://files.waveshare.com/wiki/ESP32-S3-Touch-LCD-2.8/ESP32-S3-Touch-LCD-2.8%202D.pdf | 15195530aced221846fb3a1e2eaeff3542c899d1bf5d8fad083e5aeecedc4c62 | 參考板 2D 外形圖（機構擺放參照） |
| L5 FPC | mechanical_drawing_l5_fpc_20pin_0.5mm.pdf | mechanical_drawing | （來源未標示） | 2026-12-20 | 未追溯（RD 抓取，原始 URL 未記錄） | aa3c7b4dde3a5627464307e6ba4c6704f6b757c8e11014319e339ec5afdfd891 | L5 20-pin 0.5 mm FPC 連接器尺寸圖（J_QL／J_SD 位置） |
| L5 FPC | mechanical_drawing_l5_fpc_20pin_0.5mm.txt | mechanical_drawing | （來源未標示） | 同上 / 2026-12-20 | 同上 | 3d3e28aef38dc1917c3a25abbf4e16bc44a1f85bf71de0b12378037a0f378967 | 同上（文字層） |

---

## 索引統計

```text
PDF  文件：18 份
文字版   ：14 份
合計     ：32 個檔案
```

文字版與 PDF 對應關係：

- 有對應文字層：14 組（max17048、coilcraft_xfl4020、eta6098、goodix_gt911、lckelec、
  murata_c02e21、samsung_cl10a226mp8nrnc、samsung_mlcc_product_manual_2014、
  ti_tpd2e2u06_rev-c、ti_tps63020、tx_sn74lvc2t45、waveshare_esp32-s3-touch-lcd-2.8、
  integration_manual_quectel_ql3301l_r1、mechanical_drawing_l5_fpc）
- 有 PDF 但無有效文字層：4 份
  - datasheet_espressif_esp32-s3-series_v2.2.pdf
  - datasheet_espressif_esp32-s3-wroom-1_wroom-1u.pdf
  - hardware_guideline_espressif_esp32-s3_hw_guidelines.pdf
  - mechanical_drawing_waveshare_esp32-s3-touch-lcd-2.8_structure.pdf
    （1 頁 A4 純向量圖，`pdftotext` 抽出 0 字元；其原 `.txt` 僅 1 byte
      form feed，無文字內容，已於本次收斂中從共用庫移除，不列為有效文件）

## 已知殘檔（不搬不刪，僅記錄）

以下來源檔位於權威 repo，判定為下載殘檔，未搬入共用庫；權威 repo 未經老闆裁示不可刪除：

| 來源路徑 | 大小 | 判定原因 |
|---|---|---|
| 01_research/drafts/wurth_693071010811.pdf | 433 B | HTML「Access Denied」 |
| 01_research/drafts/cl10a226mq.pdf | 13,893 B | HTML「Access to this page has been denied」 |
| 01_research/drafts/dg_pdf_try.pdf | 4,808 B | Wayback Machine HTML |
| 01_research/drafts/dg_try.pdf | 15,429 B | Espressif 網站 HTML（hash f87184bc…） |
| 01_research/drafts/dg_try3.pdf | 15,429 B | 同上，與 dg_try.pdf 同 hash |
| 01_research/drafts/esp32-s3-wroom-1_datasheet.pdf | 15,429 B | 同上，同 hash |
| 01_research/drafts/_hw_latest.pdf | 15,429 B | 同上，同 hash |
| 01_research/drafts/dg_wb.pdf | 4,511 B | gzip 壓縮的 HTML |
| 01_research/drafts/esp32s3_hw_dg.pdf | 15,510 B | HTML（有效版本已有 hardware_guideline…pdf） |
| 01_research/drafts/hw_dg.pdf | 400 B | S3 404 NoSuchKey |

有效對應版本已採用：

- ESP32-S3 datasheet → datasheet_espressif_esp32-s3-series_v2.2.pdf
- ESP32-S3-WROOM-1 datasheet → datasheet_espressif_esp32-s3-wroom-1_wroom-1u.pdf
- ESP32-S3 HW guideline → hardware_guideline_espressif_esp32-s3_hw_guidelines.pdf
- 0603 22 µF 10 V X5R → datasheet_samsung_cl10a226mp8nrnc.pdf
