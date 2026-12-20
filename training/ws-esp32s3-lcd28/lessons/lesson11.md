# 第 11 課：音訊

先複習 `lesson00_tools.md`（0.2 呼叫格式、0.6 完成標準、0.8 失敗規則）。第 1 課到第 10 課已通過，那些區塊不要動。

## 11.1 這塊電路在做什麼

音訊：U8 PCM5101A（I2S DAC）把 IO 的 I2S 轉成類比，U7 APA2068（喇叭功放）推 J9 喇叭接頭；5V_PCM 由 R8 從 VCC 引入，GGND 是音訊地，R53 是音量可變電阻。

參考圖：`reference/ws_grid.png`（官方原理圖）。

## 11.2 元件（老師已查料號、已在老師專案實測接腳與方向）

本課 31 個元件，區域 x 300–6300、y -122–120。

| 位號 | 值 | 料號 | 位置 | rot | 備註 |
|---|---|---|---|---|---|
| U8 | PCM5101APWR | C2667024 | (460, 0) | 0 |  |
| U7 | APA2068KAI-TRG | C11147 | (850, -20) | 0 |  |
| J9 | 1.25 4P（喇叭） | C2941233 | (1190, 0) | 0 |  |
| R3 | 0R | C17168 | (1360, 30) | 270 |  |
| R8 | 0R | C17168 | (1460, 30) | 270 |  |
| R36 | 10K | C25744 | (1560, 30) | 270 |  |
| R46 | 1K | C11702 | (1660, 30) | 270 |  |
| R47 | 1K | C11702 | (1760, 30) | 90 | 官方 NC/1K，放 1K |
| R48 | 10K | C25744 | (1860, 30) | 270 |  |
| R49 | 470R | C25117 | (2100, 50) | 0 |  |
| R50 | 1K | C11702 | (2310, 30) | 270 | 同 R47 |
| R51 | 470R | C25117 | (2550, 50) | 0 |  |
| R53 | 10K pot | C5047 | (2870, 30) | 0 | 官方 10K 可變電阻，用 3362P C5047 |
| R54 | 1K | C11702 | (3070, 30) | 270 | 同 R47 |
| R55 | 2K | C4109 | (3170, 30) | 270 |  |
| C31 | 47uF | C1880968 | (3270, 30) | 270 | 47uF 用 0805 C1880968 |
| C32 | 100nF | C307331 | (3370, 30) | 270 |  |
| C33 | 100nF | C307331 | (3600, 50) | 0 |  |
| C34 | 100nF | C307331 | (3820, 30) | 90 |  |
| C35 | 1uF | C52923 | (3920, 30) | 90 |  |
| C36 | 10uF | C19702 | (4020, 30) | 270 |  |
| C37 | 100nF | C307331 | (4120, 30) | 270 |  |
| C38 | 100nF | C307331 | (4360, 50) | 0 |  |
| C39 | 2.2uF | C12530 | (4680, 50) | 0 |  |
| C40 | 100nF | C307331 | (4900, 30) | 270 |  |
| C41 | 2.2uF | C12530 | (5000, 30) | 90 |  |
| C42 | 2.2uF | C12530 | (5100, 30) | 270 |  |
| C43 | 100nF | C307331 | (5200, 30) | 270 |  |
| C44 | 10uF | C19702 | (5300, 30) | 270 |  |
| C45 | 2.2nF | C2171924 | (5400, 30) | 90 |  |
| C46 | 2.2nF | C2171924 | (5500, 30) | 90 |  |

接線（每支腳接哪條網路、哪些腳空接）已經寫在老師的程式裡，依官方原理圖產生，老師已在老師專案逐腳驗證過。部分元件的 EasyEDA 腳號跟官方不同（例如 USB-C 的 A1B12、接頭固定腳、二極體 1/2 腳相反），老師批改時會換算，你不用處理。

## 11.3 你要做的事

1. **開專案**（0.2「開練習專案」），記下 sessionId。
2. **`init_docs.js`**，確認 `pageUuid` 是 `63f479142d597cdd`。
3. **依序執行這 4 個程式**（每個都要回傳 `mismatches: []` 才做下一個；不要改 args、不要自己加元件）：
   1. `{"path": "invoke", "input": {"session": "<sessionId>", "codeFile": "/home/alex_chiang/ai-electronics/training/ws-esp32s3-lcd28/lessons/code/lesson11_part1.js", "args": {"page": "63f479142d597cdd"}, "timeout": 170000}}`
   2. `{"path": "invoke", "input": {"session": "<sessionId>", "codeFile": "/home/alex_chiang/ai-electronics/training/ws-esp32s3-lcd28/lessons/code/lesson11_part2.js", "args": {"page": "63f479142d597cdd"}, "timeout": 170000}}`
   3. `{"path": "invoke", "input": {"session": "<sessionId>", "codeFile": "/home/alex_chiang/ai-electronics/training/ws-esp32s3-lcd28/lessons/code/lesson11_part3.js", "args": {"page": "63f479142d597cdd"}, "timeout": 170000}}`
   4. `{"path": "invoke", "input": {"session": "<sessionId>", "codeFile": "/home/alex_chiang/ai-electronics/training/ws-esp32s3-lcd28/lessons/code/lesson11_part4.js", "args": {"page": "63f479142d597cdd"}, "timeout": 170000}}`
4. **檢查**：`check.js`（`{"page": "63f479142d597cdd"}`），確認 `shorted` = 0。網路只有一端的 `SHOWDANDLING` 在別的區塊畫好之前是正常的；其他警告要寫出來。
5. **關 session**，照第 0 課 0.6 回報（料號填上表即可）。

出現錯誤：照 0.8，同一個錯誤 2 次就停，回報錯誤代碼與原文。程式回 `designator did not stick` 或 `is already on the page` 時也停下回報，不要自己 clear_region。
