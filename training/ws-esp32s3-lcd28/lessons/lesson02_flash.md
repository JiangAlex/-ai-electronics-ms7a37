# 第 2 課：SPI Flash 區塊

先複習 `lesson00_tools.md`（特別是 0.2 呼叫格式、0.6 完成標準、0.8 失敗規則）。第 1 課已通過，LDO 區塊不要動。

## 2.1 這塊電路在做什麼

W25Q128JVSIQ 是 128 Mbit（16 MB）的 SPI NOR Flash，ESP32-S3 從這顆讀程式。6 支訊號腳接到 ESP32-S3 的 SPI 腳，供電是 VDD_SPI（ESP32-S3 內部給 Flash 的電源輸出，不是 3V3）。C7 100nF 是 Flash 的去耦電容。

參考圖：`reference/ws_grid.png` 第 2 列中間「U2 W25Q128JVSIQ」，就在第 1 課 LDO 的右邊。

## 2.2 接線表（官方原理圖讀出）

| 接腳 | 名稱 | 網路 |
|---|---|---|
| U2-1 | /CS | SPICS0 |
| U2-2 | DO | SPIQ |
| U2-3 | /WP | SPIWP |
| U2-4 | GND | GND |
| U2-5 | DI | SPID |
| U2-6 | CLK | SPICLK |
| U2-7 | /HOLD | SPIHD |
| U2-8 | VCC | VDD_SPI |
| C7-1 / C7-2 | 100nF | GND / VDD_SPI |

這一區沒有空腳，`nc` 給空陣列 `[]`。

## 2.3 料號（老師已查過，本課不用 part_lookup）

| 位號 | 官方 | 用這個料號 |
|---|---|---|
| U2 | W25Q128JVSIQ | **C97521** |
| C7 | 100nF | **C307331**（跟第 1 課的 C11、C10 相同） |

## 2.4 你要做的事

1. **開專案**（0.2 第 1 點「開練習專案」），記下 sessionId。
2. **`init_docs.js`**，確認 `pageUuid` 還是 `63f479142d597cdd`。
3. **放元件與接線**：`block_build.js`，區域 x 1100–1600、y 3000–3250。
   - 位置：U2 (1200, 3100) `rot` 0；C7 (1400, 3100) `rot` 270。
   - `power`: `["VDD_SPI"]`，`ground`: `["GND"]`，`nc`: `[]`。
   - SPICS0、SPIQ、SPIWP、SPID、SPICLK、SPIHD 是網路標籤，不是電源，**不要**放進 `power`。
   - 看回傳的 `placed[].pins`：C7 接 VDD_SPI 的腳要在上（y 較大）。不對就 `clear_region.js`（x1 1100, y1 3000, x2 1600, y2 3250）清掉、換 `rot` 重放。**不要清到 x 1100 以左（第 1 課的區塊）。**
4. **檢查**：`check.js`，確認 `shorted` = 0，第 1 課的 13 支腳仍然跟原本一樣。
   - 6 條 SPI 網路在主晶片（第 12 課）畫好之前只有一端，出現 `SHOWDANDLING` 是正常的，寫進報告即可。
5. **關 session**，照第 0 課 0.6 回報。

預算：大約 6 次 EasyEDA 呼叫（open、init_docs、block_build、check、close，加一次可能的重放）。

不要畫第 2 課以外的元件。
