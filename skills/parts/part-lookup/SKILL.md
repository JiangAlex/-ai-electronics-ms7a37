---
name: part-lookup
description: "electronics-agent 與 manufacturing-agent 用：從 EasyEDA Pro 官方系統元件庫查 LCSC / JLCPCB 料號（C 編號查詳情、關鍵字模糊搜尋），取得 MPN、製造商、封裝、Basic/Extended 類別、datasheet 與參數。元件選型、BOM 料號核對時使用。目前不含庫存與價格。"
version: 0.1.0
platforms: [linux]
metadata:
  hermes:
    tags: [LCSC, JLCPCB, BOM, Parts, EasyEDA]
---

# part-lookup：LCSC / JLCPCB 料號查詢

先遵守 `ai-electronics-workflow`。本 skill 只查詢元件庫，**不查庫存與價格、不下單**。

## 指令（唯一允許的用法，用 `terminal` 執行，一次一個，不加管線或重導向）

```
/home/alex_chiang/ai-electronics-ms7a37/tools/scripts/part_lookup.py lcsc <C編號> [C編號 ...]     # 最多 20 個
/home/alex_chiang/ai-electronics-ms7a37/tools/scripts/part_lookup.py search "<關鍵字>" [1-10]
```

要把結果存成草稿時加 `--save <專案>/research`（electronics，寫到 `01_research/drafts/`）或 `--save <專案>/manufacturing`（manufacturing，寫到 `07_manufacturing/drafts/`）。只能用自己角色的那一個。

- 不要直接呼叫 `easyeda-pro`、不要用 `execute_code`、不要改用其他網站或 API 查庫存。
- 每次查詢約 10 秒（背景啟動 EasyEDA）。一次查多個 C 編號比逐個查快。

## 怎麼用

| 情境 | 用法 |
|---|---|
| 已知 C 編號，要確認 MPN、封裝、Basic/Extended | `lcsc` |
| 選型時找候選料 | `search`，再把候選的 C 編號用 `lcsc` 確認 |
| BOM 核對 | 把 BOM 的 LCSC 欄位一次丟給 `lcsc`，比對 MPN 與封裝 |

## 結果怎麼看

- `JLCPCB Part Class`：`Basic Part` 通常沒有額外換料費；`Extended Part` 會有換料費（費用以 JLCPCB 官網為準）。
- `search` 是**模糊搜尋**：
  - 排序不保證最常用的料在前面。
  - `pseudo_code: true`（C99 開頭）是社群偽編號，不能直接當正式料號。
- `lcsc` 查不到時回傳 `null`：編號可能錯誤或已下架。

## 回報時要寫清楚

- 來源：EasyEDA 系統元件庫。
- **庫存與價格未查**（JLCPCB 官方 API 尚未設定）。
- 料號只是候選，元件定案要老闆在 G1 批准。
