# EasyEDA 畫電路圖課程：Waveshare ESP32-S3-Touch-LCD-2.8

老師：Kiro。學生：orgarch-rd（electronics-agent）。開課：2026-12-10，老闆指示。

**這是練習，不是產品設計**：不走 G0–G6 關卡，也不影響 esp32s3-barcode-scanner。

## 目標

在 EasyEDA Pro 畫出跟 Waveshare 官方原理圖**電氣上完全相同**的電路圖：
- 139 個元件、474 支接腳、130 條網路（`reference/answer_key.json`，由官方 PDF 的 Altium 書籤讀出）。
- 每支接腳接到的網路要跟官方一樣（網路名稱可以不同，連接關係要相同）。
- 料號：用 EasyEDA 元件庫裡跟官方相同的料號；找不到時用**接腳相同**的替代料號，並在課堂報告標註（老闆決定 3a）。

## 地點

| 項目 | 路徑 |
|---|---|
| 練習專案 | `/home/alex_chiang/Documents/EasyEDA-Pro/projects/ws-esp32s3-lcd28-practice/ws-esp32s3-lcd28-practice.eprj3` |
| 參考原理圖 | `reference/ESP32-S3-Touch-LCD-2.8.pdf`、整頁圖 `reference/ws_grid.png`、分區放大 `reference/ws_s1.png`…`ws_s6.png` |
| 老師的工具程式 | `tools/`（學生只讀不改，用 `codeFile` 執行） |
| 課程 | `lessons/lesson00_tools.md`、`lessons/lesson01_ldo.md`… |
| 批改紀錄 | `grades/`（老師寫） |

（以上相對路徑都在 `/home/alex_chiang/ai-electronics/training/ws-esp32s3-lcd28/` 底下。）

## 課程順序

| 課 | 區塊 | 主要元件 | 圖頁區域（左下角 x, y） |
|---|---|---|---|
| 0 | 工具與規則 | — | — |
| 1 | LDO 3.3V | U4 ME6217C33M5G、C8 C11 C9 C10 | (300, 3000) |
| 2 | SPI Flash | U2 W25Q128JVSIQ、C7 | (1100, 3000) |
| 3 | 按鍵 BOOT / RESET | Key2 Key3、R20 R21、C28–C30 | (1700, 3000) |
| 4 | TF 卡 | TF1、R26–R45 | x 300–6300、y 2670–2900（`lessons/lesson04.md`） |
| 5 | RTC | U6 PCF85063ATL、Y1、J7 | x 300–6300、y 2330–2520（`lessons/lesson05.md`） |
| 6 | IMU | U3 QMI8658C | x 300–6300、y 1920–2180（`lessons/lesson06.md`） |
| 7 | Type-C | J2、D3、R4 R10 R28、LED2 | x 300–6300、y 1520–1770（`lessons/lesson07.md`） |
| 8 | 充電 | U1 ETA6098、L1、LED1 | x 300–6300、y 1150–1370（`lessons/lesson08.md`） |
| 9 | 電池開關 | Q1 Q2 AO3401、T2 8050、Key1、J1 | x 300–6300、y 800–1000（`lessons/lesson09.md`） |
| 10 | LCD / 觸控 FPC、背光 | L4 L5、T3 | x 300–6300、y 270–650（`lessons/lesson10.md`） |
| 11 | 音訊 | U8 PCM5101APWR、U7 APA2068、J9 | x 300–6300、y -122–120（`lessons/lesson11.md`） |
| 12 | ESP32-S3R8 主晶片 | U5、Y2、天線 J3 J4、去耦電容 | x 300–6300、y -702–-272（`lessons/lesson12.md`） |
| 13 | 對外接頭 | J5 J6 J8 | x 300–6300、y -1142–-852（`lessons/lesson13.md`） |

每一課：老師寫課程 → 學生畫 → 老師讀回網表逐腳批改、跑 ERC、截圖看圖面 → 學生修到全對 → 下一課。
