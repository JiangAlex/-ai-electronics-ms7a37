# 第 12 課：ESP32-S3R8 主晶片

先複習 `lesson00_tools.md`（0.2 呼叫格式、0.6 完成標準、0.8 失敗規則）。第 1 課到第 11 課已通過，那些區塊不要動。

## 12.1 這塊電路在做什麼

主晶片 U5 ESP32-S3R8：Y2 40MHz 晶振（C17、C20、L2）、天線匹配（J3 IPEX、J4 陶瓷天線、R13 切換、R14、C14、C15）、VDD3V3 經 L3 濾波、C21–C27 去耦、R16 / R17 是 USB D− / D+ 串接電阻、R15 是 TXD 串接電阻。

參考圖：`reference/ws_grid.png`（官方原理圖）。

## 12.2 元件（老師已查料號、已在老師專案實測接腳與方向）

本課 22 個元件，區域 x 300–6300、y -702–-272。

| 位號 | 值 | 料號 | 位置 | rot | 備註 |
|---|---|---|---|---|---|
| U5 | ESP32-S3R8 | C2913194 | (520, -480) | 0 |  |
| Y2 | 40MHz | C47089401 | (900, -350) | 0 |  |
| J3 | U.FL IPEX | C434808 | (1230, -390) | 0 |  |
| J4 | CA-C03 陶瓷天線 | C2838842 | (1430, -360) | 0 |  |
| L2 | 24nH | C279820 | (1620, -340) | 0 |  |
| L3 | 2nH | C5798802 | (1840, -360) | 270 | 官方 2nH，用 1.6nH C5798802（接腳相同） |
| C14 | NC | C307331 | (1940, -360) | 270 | 官方 NC，放 100nF 只為畫接線 |
| C15 | NC | C307331 | (2040, -360) | 270 | 官方 NC，同 C14 |
| C17 | 10pF | C32949 | (2140, -360) | 270 |  |
| C20 | 10pF | C32949 | (2240, -360) | 270 |  |
| C21 | 100nF | C307331 | (2340, -360) | 90 |  |
| C22 | 100nF | C307331 | (2440, -360) | 90 |  |
| C23 | 10nF | C15195 | (2540, -360) | 90 |  |
| C24 | 1uF | C52923 | (2640, -360) | 90 |  |
| C25 | 100nF | C307331 | (2740, -360) | 90 |  |
| C26 | 1uF | C52923 | (2840, -360) | 90 |  |
| C27 | 10uF | C19702 | (2940, -360) | 90 |  |
| R13 | 0R 3-pad | C5047 | (3130, -360) | 0 | 官方是 3 腳天線切換 0R（焊接選陶瓷天線或 IPEX），練習用 3 腳元件 C5047 代替，接腳 1/2/3 相同 |
| R14 | 0R | C17168 | (3430, -340) | 0 |  |
| R15 | 499R | C4125 | (3720, -340) | 0 |  |
| R16 | 22R | C25092 | (4010, -340) | 0 |  |
| R17 | 22R | C25092 | (4260, -340) | 0 |  |

接線（每支腳接哪條網路、哪些腳空接）已經寫在老師的程式裡，依官方原理圖產生，老師已在老師專案逐腳驗證過。部分元件的 EasyEDA 腳號跟官方不同（例如 USB-C 的 A1B12、接頭固定腳、二極體 1/2 腳相反），老師批改時會換算，你不用處理。

## 12.3 你要做的事

1. **開專案**（0.2「開練習專案」），記下 sessionId。
2. **`init_docs.js`**，確認 `pageUuid` 是 `63f479142d597cdd`。
3. **依序執行這 3 個程式**（每個都要回傳 `mismatches: []` 才做下一個；不要改 args、不要自己加元件）：
   1. `{"path": "invoke", "input": {"session": "<sessionId>", "codeFile": "/home/alex_chiang/ai-electronics/training/ws-esp32s3-lcd28/lessons/code/lesson12_part1.js", "args": {"page": "63f479142d597cdd"}, "timeout": 170000}}`
   2. `{"path": "invoke", "input": {"session": "<sessionId>", "codeFile": "/home/alex_chiang/ai-electronics/training/ws-esp32s3-lcd28/lessons/code/lesson12_part2.js", "args": {"page": "63f479142d597cdd"}, "timeout": 170000}}`
   3. `{"path": "invoke", "input": {"session": "<sessionId>", "codeFile": "/home/alex_chiang/ai-electronics/training/ws-esp32s3-lcd28/lessons/code/lesson12_part3.js", "args": {"page": "63f479142d597cdd"}, "timeout": 170000}}`
4. **檢查**：`check.js`（`{"page": "63f479142d597cdd"}`），確認 `shorted` = 0。網路只有一端的 `SHOWDANDLING` 在別的區塊畫好之前是正常的；其他警告要寫出來。
5. **關 session**，照第 0 課 0.6 回報（料號填上表即可）。

出現錯誤：照 0.8，同一個錯誤 2 次就停，回報錯誤代碼與原文。程式回 `designator did not stick` 或 `is already on the page` 時也停下回報，不要自己 clear_region。
