# 第 10 課：LCD / 觸控 FPC、背光

先複習 `lesson00_tools.md`（0.2 呼叫格式、0.6 完成標準、0.8 失敗規則）。第 1 課到第 9 課已通過，那些區塊不要動。

## 10.1 這塊電路在做什麼

LCD 排線 L4（18P）與觸控排線 L5（6P）：LCD SPI 與控制腳、觸控 I2C；背光 VLED+ 由 R18（0R）從 3V3 接入，VLED− 由 T3（8050）開關（IO5 經 R19 控制），R22–R25 是背光電阻。

參考圖：`reference/ws_grid.png`（官方原理圖）。

## 10.2 元件（老師已查料號、已在老師專案實測接腳與方向）

本課 9 個元件，區域 x 300–6300、y 270–650。

| 位號 | 值 | 料號 | 位置 | rot | 備註 |
|---|---|---|---|---|---|
| L4 | FPC 0.5mm 18P（LCD） | C262666 | (440, 460) | 0 |  |
| L5 | FPC 0.5mm 6P（觸控） | C262655 | (700, 520) | 0 |  |
| T3 | 8050 | C2146 | (980, 560) | 0 |  |
| R18 | 0R | C17168 | (1160, 560) | 270 |  |
| R19 | 1K | C11702 | (1330, 580) | 0 |  |
| R22 | 10R | C25077 | (1630, 580) | 0 |  |
| R23 | 10R | C25077 | (1940, 580) | 0 |  |
| R24 | 10R | C25077 | (2240, 580) | 0 |  |
| R25 | 10R | C25077 | (2540, 580) | 0 |  |

接線（每支腳接哪條網路、哪些腳空接）已經寫在老師的程式裡，依官方原理圖產生，老師已在老師專案逐腳驗證過。部分元件的 EasyEDA 腳號跟官方不同（例如 USB-C 的 A1B12、接頭固定腳、二極體 1/2 腳相反），老師批改時會換算，你不用處理。

## 10.3 你要做的事

1. **開專案**（0.2「開練習專案」），記下 sessionId。
2. **`init_docs.js`**，確認 `pageUuid` 是 `63f479142d597cdd`。
3. **依序執行這 2 個程式**（每個都要回傳 `mismatches: []` 才做下一個；不要改 args、不要自己加元件）：
   1. `{"path": "invoke", "input": {"session": "<sessionId>", "codeFile": "/home/alex_chiang/ai-electronics/training/ws-esp32s3-lcd28/lessons/code/lesson10_part1.js", "args": {"page": "63f479142d597cdd"}, "timeout": 170000}}`
   2. `{"path": "invoke", "input": {"session": "<sessionId>", "codeFile": "/home/alex_chiang/ai-electronics/training/ws-esp32s3-lcd28/lessons/code/lesson10_part2.js", "args": {"page": "63f479142d597cdd"}, "timeout": 170000}}`
4. **檢查**：`check.js`（`{"page": "63f479142d597cdd"}`），確認 `shorted` = 0。網路只有一端的 `SHOWDANDLING` 在別的區塊畫好之前是正常的；其他警告要寫出來。
5. **關 session**，照第 0 課 0.6 回報（料號填上表即可）。

出現錯誤：照 0.8，同一個錯誤 2 次就停，回報錯誤代碼與原文。程式回 `designator did not stick` 或 `is already on the page` 時也停下回報，不要自己 clear_region。
