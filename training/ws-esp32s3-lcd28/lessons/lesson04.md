# 第 4 課：TF 卡

先複習 `lesson00_tools.md`（0.2 呼叫格式、0.6 完成標準、0.8 失敗規則）。第 1 課到第 3 課已通過，那些區塊不要動。

## 4.1 這塊電路在做什麼

TF（microSD）卡座 TF1，SD 的 6 條訊號經 0R 串接（R26、R27、R37、R39、R41）接到 ESP32-S3，R30–R35 10K 上拉到 3V3；R38、R40、R42、R43–R45 是與 LCD 共用腳位的選配電阻。

參考圖：`reference/ws_grid.png`（官方原理圖）。

## 4.2 元件（老師已查料號、已在老師專案實測接腳與方向）

本課 18 個元件，區域 x 300–6300、y 2670–2900。

| 位號 | 值 | 料號 | 位置 | rot | 備註 |
|---|---|---|---|---|---|
| TF1 | TF-110 | C266613 | (480, 2780) | 0 |  |
| R26 | 0R | C17168 | (810, 2830) | 0 |  |
| R27 | 0R | C17168 | (1110, 2830) | 0 |  |
| R30 | 10K | C25744 | (1320, 2810) | 90 |  |
| R31 | 10K | C25744 | (1420, 2810) | 90 |  |
| R32 | 10K | C25744 | (1520, 2810) | 90 |  |
| R33 | 10K | C25744 | (1620, 2810) | 90 |  |
| R34 | 10K | C25744 | (1720, 2810) | 90 |  |
| R35 | 10K | C25744 | (1820, 2810) | 90 |  |
| R37 | 0R | C17168 | (2000, 2830) | 0 |  |
| R38 | 0R | C17168 | (2330, 2830) | 0 |  |
| R39 | 0R | C17168 | (2590, 2830) | 0 |  |
| R40 | 0R | C17168 | (2920, 2830) | 0 |  |
| R41 | 0R | C17168 | (3180, 2830) | 0 |  |
| R42 | 0R | C17168 | (3490, 2830) | 0 |  |
| R43 | 10K | C25744 | (3680, 2810) | 270 | 官方 NC/10K，放 10K |
| R44 | 10K | C25744 | (3780, 2810) | 270 | 同 R43 |
| R45 | 10K | C25744 | (3880, 2810) | 270 | 同 R43 |

接線（每支腳接哪條網路、哪些腳空接）已經寫在老師的程式裡，依官方原理圖產生，老師已在老師專案逐腳驗證過。部分元件的 EasyEDA 腳號跟官方不同（例如 USB-C 的 A1B12、接頭固定腳、二極體 1/2 腳相反），老師批改時會換算，你不用處理。

## 4.3 你要做的事

1. **開專案**（0.2「開練習專案」），記下 sessionId。
2. **`init_docs.js`**，確認 `pageUuid` 是 `63f479142d597cdd`。
3. **依序執行這 3 個程式**（每個都要回傳 `mismatches: []` 才做下一個；不要改 args、不要自己加元件）：
   1. `{"path": "invoke", "input": {"session": "<sessionId>", "codeFile": "/home/alex_chiang/ai-electronics/training/ws-esp32s3-lcd28/lessons/code/lesson04_part1.js", "args": {"page": "63f479142d597cdd"}, "timeout": 170000}}`
   2. `{"path": "invoke", "input": {"session": "<sessionId>", "codeFile": "/home/alex_chiang/ai-electronics/training/ws-esp32s3-lcd28/lessons/code/lesson04_part2.js", "args": {"page": "63f479142d597cdd"}, "timeout": 170000}}`
   3. `{"path": "invoke", "input": {"session": "<sessionId>", "codeFile": "/home/alex_chiang/ai-electronics/training/ws-esp32s3-lcd28/lessons/code/lesson04_part3.js", "args": {"page": "63f479142d597cdd"}, "timeout": 170000}}`
4. **檢查**：`check.js`（`{"page": "63f479142d597cdd"}`），確認 `shorted` = 0。網路只有一端的 `SHOWDANDLING` 在別的區塊畫好之前是正常的；其他警告要寫出來。
5. **關 session**，照第 0 課 0.6 回報（料號填上表即可）。

出現錯誤：照 0.8，同一個錯誤 2 次就停，回報錯誤代碼與原文。程式回 `designator did not stick` 或 `is already on the page` 時也停下回報，不要自己 clear_region。
