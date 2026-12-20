# 第 1 課：建立練習專案 + LDO 3.3V 區塊

先讀 `lesson00_tools.md`。

## 1.1 這塊電路在做什麼

ME6217C33M5G 是 3.3V、最大 800 mA 的 LDO。輸入 VCC（USB 5V 或電池經過開關後的電壓），輸出 3V3 給整塊板子。
輸入輸出各一顆 10uF（大容量，穩定 LDO）加一顆 100nF（濾高頻雜訊）。CE（致能）直接接 VIN，所以有電就輸出。第 4 腳 NC 不接。

參考圖：`reference/ws_grid.png` 第 2 列左邊「U4 ME6217C33M5G」。

## 1.2 接線表（官方原理圖讀出）

| 接腳 | 名稱 | 網路 |
|---|---|---|
| U4-1 | VIN | VCC |
| U4-2 | GND | GND |
| U4-3 | CE | VCC |
| U4-4 | NC | （空腳，列在 `nc`） |
| U4-5 | VOUT | 3V3 |
| C8-1 / C8-2 | 10uF | GND / VCC |
| C11-1 / C11-2 | 100nF | GND / VCC |
| C9-1 / C9-2 | 10uF | GND / 3V3 |
| C10-1 / C10-2 | 100nF | GND / 3V3 |

## 1.3 你要做的事

1. **建專案**（第二次上課：專案已經建好、頁面已清空，pageUuid = `63f479142d597cdd`，直接從第 2 步開始）：session 不帶專案開 → `new_project.js`，`name` = `ws-esp32s3-lcd28-practice`，`desc` = `Training: replicate Waveshare ESP32-S3-Touch-LCD-2.8 (not a product design)` → 關 session。
2. **開專案** → `init_docs.js`，記下 `pageUuid`。
3. **查料號**（`part_lookup`）：
   - U4：ME6217C33M5G
   - C8、C9：10uF（官方沒寫封裝；用 0603，例如 C19702）
   - C11、C10：100nF（用 0402 有完整資料的料號，例如 C307331）
4. **放元件與接線**：`block_build.js`，區域左下角 (300, 3000)，範圍 x 300–1000、y 3000–3250。
   - 建議位置：C8 (420, 3100)、C11 (480, 3100)、U4 (600, 3100)、C9 (720, 3100)、C10 (780, 3100)。
   - 電容方向：看回傳的接腳座標，接 VCC / 3V3 的腳要在上。不對就 `clear_region.js`（x1 300, y1 3000, x2 1000, y2 3250）清掉、換 `rot` 重放。
   - `power`: `["VCC", "3V3"]`，`ground`: `["GND"]`，`nc`: `["U4-4"]`。
5. **檢查**：`check.js`，確認 `shorted` = 0。
6. **關 session**，照第 0 課 0.6 回報。

不要畫第 1 課以外的元件。
