# EasyEDA Pro 可行性測試（Kiro，2026-12-03）

**不是真實設計。** 目的：確認 EasyEDA Pro 4.1.117（Linux、half-offline）能否由程式完成「原理圖 → PCB → 自動佈線 → DRC」。

## 結果

| 步驟 | 檔案 | 結果 |
|---|---|---|
| 1 建立 eprj3 專案 | `s1_project.js`、`s1b_docs.js` | ✅ 專案、Schematic1、PCB1、Board1 寫入 `~/Documents/EasyEDA-Pro/projects/kiro_eda_feasibility_v1/`。`createProject` 回傳 `undefined` 但實際有建立；之後用 `open --path <.eprj3>` 開啟 |
| 2 放元件 | `s2_place.js` | ✅ 依 LCSC 編號從系統庫放 SHT40（C2848306）、100nF（C1525）、5.1k ×2（C25905），讀回引腳座標 |
| 3 接線 | `s3_wire.js`、`s3b_netcheck.js` | ✅ 每個引腳拉一段帶網路名稱的短線；網表比對 11/11 引腳正確（SDA、SCL、3V3、GND） |
| 4 轉 PCB | `s4_pcb.js` | ✅ `importChanges(undefined, true)` 匯入 4 個封裝；板框 56×21 mm（BOARD_OUTLINE 層 11） |
| 5 自動佈線 / DRC | `s5_route.js` | ✅ 自動佈線離線可用（4/4 網路，3.8 s）；DRC 抓出 C1 離板框 11 mil < 11.8 mil |
| 6 修正後重跑 | `s6_iterate.js` | ✅ 移動元件 → 清除佈線 → 重新佈線 33 段、飛線 0、**DRC 通過** |

快照：`snapshot/kiro_eda_feasibility_v1/`（eprj3 文字檔）。

執行方式：`eda.sh` 包裝 `easyeda-pro` 並把輸出寫到檔案（server 會繼承 stdout，用 pipe 會卡住）。這些腳本只給 Kiro 驗證用；Agent 一律透過 EasyEDA MCP 或 `part_lookup.py`。
