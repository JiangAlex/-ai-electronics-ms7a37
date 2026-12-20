# 第 6 課：IMU 與 I2C 接頭

先複習 `lesson00_tools.md`（0.2 呼叫格式、0.6 完成標準、0.8 失敗規則）。第 1 課到第 5 課已通過，那些區塊不要動。

## 6.1 這塊電路在做什麼

六軸 IMU U3 QMI8658C 接 I2C（IMU_SCL / IMU_SDA），C12、C13 去耦；J5 是 SH1.0 4P I2C 對外接頭。

參考圖：`reference/ws_grid.png`（官方原理圖）。

## 6.2 元件（老師已查料號、已在老師專案實測接腳與方向）

本課 4 個元件，區域 x 300–6300、y 1920–2180。

| 位號 | 值 | 料號 | 位置 | rot | 備註 |
|---|---|---|---|---|---|
| U3 | QMI8658C | C2842151 | (480, 2050) | 0 |  |
| C12 | 100nF | C307331 | (740, 2090) | 270 |  |
| C13 | 100nF | C307331 | (840, 2090) | 90 |  |
| J5 | SH1.0 4P（I2C） | C160390 | (1040, 2090) | 0 | 官方 SH1.0 臥式，用直立 BM04B C160390（接腳相同） |

接線（每支腳接哪條網路、哪些腳空接）已經寫在老師的程式裡，依官方原理圖產生，老師已在老師專案逐腳驗證過。部分元件的 EasyEDA 腳號跟官方不同（例如 USB-C 的 A1B12、接頭固定腳、二極體 1/2 腳相反），老師批改時會換算，你不用處理。

## 6.3 你要做的事

1. **開專案**（0.2「開練習專案」），記下 sessionId。
2. **`init_docs.js`**，確認 `pageUuid` 是 `63f479142d597cdd`。
3. **依序執行這 1 個程式**（每個都要回傳 `mismatches: []` 才做下一個；不要改 args、不要自己加元件）：
   1. `{"path": "invoke", "input": {"session": "<sessionId>", "codeFile": "/home/alex_chiang/ai-electronics/training/ws-esp32s3-lcd28/lessons/code/lesson06_part1.js", "args": {"page": "63f479142d597cdd"}, "timeout": 170000}}`
4. **檢查**：`check.js`（`{"page": "63f479142d597cdd"}`），確認 `shorted` = 0。網路只有一端的 `SHOWDANDLING` 在別的區塊畫好之前是正常的；其他警告要寫出來。
5. **關 session**，照第 0 課 0.6 回報（料號填上表即可）。

出現錯誤：照 0.8，同一個錯誤 2 次就停，回報錯誤代碼與原文。程式回 `designator did not stick` 或 `is already on the page` 時也停下回報，不要自己 clear_region。
