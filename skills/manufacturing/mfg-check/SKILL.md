---
name: mfg-check
description: "manufacturing-agent 專用：檢查製造包（Gerber / Drill / BOM / CPL，資料夾或 zip）的齊全度與一致性，產生 SHA256 清單與檢查報告。G5 前置檢查、核對製造資料時使用。只讀，不修改製造包。"
version: 0.1.0
platforms: [linux]
metadata:
  hermes:
    tags: [Manufacturing, Gerber, BOM, CPL, JLCPCB]
---

# mfg-check：製造包一致性檢查

先遵守 `ai-electronics-workflow`。本 skill 只讀取製造包並寫檢查報告，**不修改、不上傳、不下單**。

## 指令（唯一允許的用法，用 `terminal` 執行，一次一個，不加管線或重導向）

```
/home/alex_chiang/ai-electronics-ms7a37/tools/scripts/mfg_check.py <製造包資料夾或 .zip 的絕對路徑>
```

- 製造包必須直接放在 `projects/<專案>/07_manufacturing/drafts/` 或 `03_pcb/drafts/` 底下。
- 不要自己解壓 zip、不要用 `execute_code`、不要自己寫程式分析檔案。

## 會檢查什麼

| 項目 | 內容 |
|---|---|
| 齊全度 | 頂/底銅、頂絲印、頂/底防焊、板框、鑽孔、BOM、CPL |
| Gerber | `%FS` 格式、`%MO` 單位、`M02*` 結尾、各層單位一致 |
| 鑽孔 | 單位、刀具數、孔數；與 Gerber 單位比較 |
| 版號 | 檔名的 `vX.Y` 是否一致 |
| BOM ↔ CPL | 位號雙向比對、重複位號、BOM 數量與位號數 |
| 板框 | 從板框層算外形尺寸 |
| 清單 | 每個檔案的 bytes 與 SHA256 |

## 結果

- 回傳 JSON：`verdict`（PASS / WARN / FAIL）、`issues`、`warnings`、`board_outline_extent`、`bom_cpl`、報告路徑。
- 報告：`07_manufacturing/drafts/<製造包>_mfgcheck_<時間>.md` 與 `.json`（不覆蓋）。
- 紀錄：`projects/<專案>/logs/mfg_check.log`。

## 回報時要寫清楚

- `PASS` 只代表**檔案齊全、格式與 BOM/CPL 一致**，**不是** DRC、DFM 或可製造的保證。
- 板框尺寸要和機構草稿（04_mechanical）比對，不一致要列為待確認。
- 料號是否有庫存、能否 SMT，要另外查（不在本工具範圍）。
- G5 由 PM 用 `gate_approve.py pm-approve` 批准並向老闆報告（2026-12-10 起）；你不得批准，也不得改 GATES.md 的狀態。
