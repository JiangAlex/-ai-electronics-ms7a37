# 產品需求草稿 v0.1 — ESP32-S3 多功能條碼掃描器（自研硬體）

對應關卡：G0（產品需求與規格）
建立日期：2026-12-07
作者：Electronics PM（AI 草稿）
狀態：**草稿，等待老闆回覆 Q1–Q12 後升版 v0.2**

> 本文件為 AI 草稿。所有「事實來源」欄位的硬體參數皆引自既有韌體專案 `/home/alex_chiang/projects/esp32s3-barcode-scanner/`（唯讀參考），非本 AI 自行查證 Datasheet。
> 凡是本 AI 未取得一手 Datasheet 原文佐證者，一律標「未驗證」。

---

## 1. 專案背景

既有韌體專案（PlatformIO / ESP32-S3）已跑通完整功能，但硬體目前依賴**微雪 Waveshare 開發板**（ESP32-S3-Touch-LCD-2 與 ESP32-S3-LCD-2.8 兩種版本）。
本專案目標：把功能落到**自研 PCB + 自研機構**，成為可量產的產品。

## 2. 產品定位（待老闆確認）

手持式多功能條碼掃描器，配 2.4" TFT 與外接 QL3301L 掃描模組，可選相機條碼辨識。

## 3. 功能需求（FR）

| 編號 | 需求 | 來源 |
|---|---|---|
| FR-01 | 掃描 1D/2D 條碼（QL3301L 模組，UART 9600 8N1） | 韌體 README |
| FR-02 | 相機即時解碼 QR（quirc）與 1D（自製 line-scan 解碼器） | 韌體 README |
| FR-03 | 低解析度標籤自動切 SVGA 800×600 單張精解 | 韌體 TODO（已定案方案 1(b)） |
| FR-04 | 四種掃描模式：查詢 / 輸入(BLE HID) / 輸入(MQTT) / 盤點 | 韌體 memory.md |
| FR-05 | BLE HID 無線條碼槍（裝置名 SoftSnail，US layout + Enter/Tab/None） | 韌體 memory.md |
| FR-06 | MQTT 查詢倉管後端、顯示品項資訊 | 韌體 README |
| FR-07 | WiFi 斷線時 SD 卡暫存，恢復連線自動同步 | 韌體 README |
| FR-08 | 每日工作日誌 `/log_YYYY-MM-DD.json`（NTP 時間戳） | 韌體 README |
| FR-09 | 拍照上傳 server 做 AI OCR 自動填單 | 韌體 README |
| FR-10 | 240×320 TFT + LVGL，中英文 i18n 單鍵（BOOT）導航 | 韌體 README |
| FR-11 | 掃描頁停用省電變暗 | 韌體 TODO |

## 4. 硬體需求（HR）— 平台

| 編號 | 需求 | 來源 |
|---|---|---|
| HR-01 | MCU：ESP32-S3R8，16MB Flash，8MB Octal PSRAM | 韌體 README（型號來自 Waveshare 板，非本 AI 驗證） |
| HR-02 | 掃描模組：QL3301L，TTL-232 UART，9600 8N1，資料以 CR(0x0D) 結尾 | 韌體 memory.md |
| HR-03 | TRIG 低電平觸發，單次讀碼最長 5 s | 韌體 memory.md |
| HR-04 | 顯示：240×320 SPI TFT（ST7789 系） | 韌體 README |
| HR-05 | 相機：OV5640 5MP（RGB565），AF 版支援 VCM 對焦（僅 Touch-LCD-2 版本） | 韌體 README |
| HR-06 | 儲存：MicroSD | 韌體 README |
| HR-07 | IMU QMI8658 @ I2C 0x6B；lcd28 版另有 PCF85063 RTC @ 0x51 | 韌體 README |
| HR-08 | 無線：WiFi 2.4GHz + BLE 5.0（單一 radio，BLE 期間暫停 WiFi/MQTT） | 韌體 README |
| HR-09 | 輸入：BOOT button (GPIO0) 單鍵導航；CST816D 觸控 **硬體不通，不採用** | 韌體 memory.md（實測結論） |
| HR-10 | 供電：鋰電池充放電（開發板內建），ADC 量測 GPIO5(lcd2)/GPIO8(lcd28)，韌體未讀取 | 韌體 README |

## 5. 已知硬體議題（自研 PCB 必須解決）

| 編號 | 議題 | 證據 | 影響 |
|---|---|---|---|
| IS-01 | QL3301L 供電 5V vs 手冊 3.3V 衝突 | memory.md:294/352/2557 | GPIO 耐壓 → 需準位轉換/分壓 |
| IS-02 | QL3301L 出廠為 USB-HID 輸出，須先掃設定碼切 TTL-232 模式 | README 硬體表 | 出廠流程需寫入 SOP |
| IS-03 | LCD 與 SD 共用 SPI bus（僅 CS 不同） | 韌體 README | 頻寬與 pull-up 佈局 |
| IS-04 | Touch 與 IMU 共用 I2C bus | 韌體 README | 同上 |
| IS-05 | 實測模組 TX 為 3.3V 準位（#141） | memory.md:2514 | 與 IS-01 併看，需老闆確認量測條件 |
| IS-06 | LCD-2.8 電源鎖存 GPIO7，USB 供電亦經此路徑 | memory.md:358 | 自研板需重新設計電源策略 |
| IS-07 | GPIO19/20 保留 USB OTG，GPIO26-32 保留 Octal PSRAM | 韌體 README | 選 pin 時禁踩 |

## 6. 待確認事項（Q1–Q14）— 阻擋 G0

詳見同目錄 `questions_v0.2_20261207.md`（v0.1 版有誤植已作廢）。
阻擋 G0 的關鍵題目：**Q1（硬體範圍）、Q2（對應版本）、Q3（PCB 完整度）、Q8（供電系統）**。

## 7. 非功能需求（草稿，待老闆確認）

| 編號 | 項目 | 建議值 | 狀態 |
|---|---|---|---|
| NFR-01 | 作業溫度 | 0–40 °C | 未驗證 |
| NFR-02 | 電池續航 | 待定義 | 未驗證 |
| NFR-03 | 防水防塵 | 待定義 | 未驗證 |
| NFR-04 | 跌落 | 待定義 | 未驗證 |
| NFR-05 | BOM 成本上限 | 待老闆定義 | 未驗證 |
| NFR-06 | 目標量產數量 | 待老闆定義 | 未驗證 |
