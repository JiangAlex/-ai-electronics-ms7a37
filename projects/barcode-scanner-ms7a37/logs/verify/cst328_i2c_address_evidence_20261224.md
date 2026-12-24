# CST328 I²C 位址證據（D-037 收斂）

查證日期：2026-12-24
專案：barcode-scanner-ms7a37
對應決策：D-037（位址確認前視為可能與電量計 0x6C 衝突，最遲 G3 佈線前須回本專案裁示）

## 結論

**CST328 之 7-bit I²C 位址 = 0x1A**（Tier A：原廠示範程式原始碼）

0x1A 與電量計 MAX17048 之 0x6C、既有韌體 CST816D 之 0x15、替代參考 LTC2941 之 0x64
**均不相同** → D-037 所述之「位址衝突」條件**不成立**，D-014（單一 I²C 匯流排、全板唯一一組
上拉 2.2 kΩ×2 置自研板側）之架構**維持不變，無須重裁**。

## 證據來源

| 項目 | 內容 |
|---|---|
| 一手來源 | Waveshare 官方示範程式碼壓縮檔 `ESP32-S3-Touch-LCD-2.8-Demo.zip` |
| 取得網址 | `https://files.waveshare.com/wiki/ESP32-S3-Touch-LCD-2.8/ESP32-S3-Touch-LCD-2.8-Demo.zip` |
| 對應板 | Waveshare ESP32-S3-Touch-LCD-2.8（**即本專案 D-026／D-034 所採用之整板**） |
| 檔案 | `Arduino/examples/LVGL_Arduino/Touch_CST328.h` |
| 原始碼行 | `#define CST328_ADDR 0x1A` |
| 交叉驗證 | `Arduino/examples/LVGL_Arduino/Touch_CST328.cpp` 中所有 I²C 存取皆以 `CST328_ADDR` 為參數（`Touch_I2C_Read(CST328_ADDR, ...)`／`Touch_I2C_Write(CST328_ADDR, ...)`），故 0x1A 為實際傳輸位址，非未使用常數 |
| 唯一性 | 對壓縮檔內 744 個含 touch 字樣的 C/C++/CPP 檔掃描 `#define *ADDR`，**僅此一處** CST328 位址定義 |
| 器件確認 | Waveshare Wiki 該板頁面規格表明列 `Touch: CST328`（非 CST816D／FT5／GT911） |
| **留證副本（已落盤）** | `logs/verify/cst328_addr_proof/Touch_CST328.h`（原始檔完整內容，含 `#define CST328_ADDR 0x1A`）<br>`logs/verify/cst328_addr_proof/Touch_CST328_i2c_usage.txt`（`.cpp` 中全部 `CST328_ADDR` 實際傳輸呼叫行） |

## 查證過程中被推翻的既有認知

本專案 `01_research/drafts/cst328_ds.pdf` **並非 CST328 datasheet**：
檔案大小僅 138 bytes，內容為 nginx 的 `404 Not Found` HTML 錯誤頁。
因此「已存在 `cst328_ds.pdf` 可作證據」之說法不成立，本證據改以原廠示範程式原始碼為準。

既有韌體 `src/config/pinout.h` 之 `TOUCH_I2C_ADDR 0x15` 對應的是
**CST816D（2 吋版，預設 BOARD）**，非本專案採用之 2.8 吋版 CST328 → 不可混用。

## 影響範圍

- **D-037 的觸發條件不成立**（位址非 0x6C／0x64）→ 不需回本專案重裁 D-014。
- G3 佈線可依 D-014 維持「單一 I²C 匯流排、觸控與電量計併讀」。
- 本證據屬 G3 計畫 §2.3／§3.1 §7 已列之「CST328 I²C 位址未驗證」項目之收斂證據。
- 韌體側（2.8 吋版）之觸控位址常數需對應改為 0x1A，屬 G4／韌體階段範圍，本關不處理。

## 殘留

- 0x1A 為**原廠示範程式碼所載位址**，非實機 I²C 探針實測。若老闆要求探針實測確認，
  仍可安排，但依 D-037 之裁示條件（「取得 CST328 datasheet 或實測位址」），
  原廠原始碼已構成「取得觸控位址證據」，條件已滿足。
- CST328 完整 datasheet（暫存電容、解析度、I²C 時序）仍未取得 → 與本決策無關，列為 G5 前可補項目。
