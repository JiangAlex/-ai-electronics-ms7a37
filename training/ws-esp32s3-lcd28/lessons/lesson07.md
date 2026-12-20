# 第 7 課：Type-C

先複習 `lesson00_tools.md`（0.2 呼叫格式、0.6 完成標準、0.8 失敗規則）。第 1 課到第 6 課已通過，那些區塊不要動。

## 7.1 這塊電路在做什麼

USB-C 接頭 J2：VBUS 經 D3（B5819WS）給 VCC，CC1 / CC2 各接 5.1K（R4、R10）下拉，D+ / D− 接到 U_P / U_N；LED2 + R28 是 USB 電源指示燈，C2 濾波。

參考圖：`reference/ws_grid.png`（官方原理圖）。

## 7.2 元件（老師已查料號、已在老師專案實測接腳與方向）

本課 7 個元件，區域 x 300–6300、y 1520–1770。

| 位號 | 值 | 料號 | 位置 | rot | 備註 |
|---|---|---|---|---|---|
| J2 | USB Type-C 16P | C2765186 | (450, 1640) | 0 |  |
| D3 | B5819WS | C191023 | (640, 1680) | 90 |  |
| R4 | 5.1K | C25905 | (740, 1680) | 90 |  |
| R10 | 5.1K | C25905 | (840, 1680) | 90 |  |
| R28 | 2.2K | C25879 | (940, 1680) | 90 |  |
| LED2 | Red | C2286 | (1040, 1680) | 270 |  |
| C2 | 1uF | C52923 | (1140, 1680) | 90 |  |

接線（每支腳接哪條網路、哪些腳空接）已經寫在老師的程式裡，依官方原理圖產生，老師已在老師專案逐腳驗證過。部分元件的 EasyEDA 腳號跟官方不同（例如 USB-C 的 A1B12、接頭固定腳、二極體 1/2 腳相反），老師批改時會換算，你不用處理。

## 7.3 你要做的事

1. **開專案**（0.2「開練習專案」），記下 sessionId。
2. **`init_docs.js`**，確認 `pageUuid` 是 `63f479142d597cdd`。
3. **依序執行這 1 個程式**（每個都要回傳 `mismatches: []` 才做下一個；不要改 args、不要自己加元件）：
   1. `{"path": "invoke", "input": {"session": "<sessionId>", "codeFile": "/home/alex_chiang/ai-electronics/training/ws-esp32s3-lcd28/lessons/code/lesson07_part1.js", "args": {"page": "63f479142d597cdd"}, "timeout": 170000}}`
4. **檢查**：`check.js`（`{"page": "63f479142d597cdd"}`），確認 `shorted` = 0。網路只有一端的 `SHOWDANDLING` 在別的區塊畫好之前是正常的；其他警告要寫出來。
5. **關 session**，照第 0 課 0.6 回報（料號填上表即可）。

出現錯誤：照 0.8，同一個錯誤 2 次就停，回報錯誤代碼與原文。程式回 `designator did not stick` 或 `is already on the page` 時也停下回報，不要自己 clear_region。
