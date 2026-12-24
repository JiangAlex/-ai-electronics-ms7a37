---
name: openscad-render
description: "mechanical-agent 專用：把 04_mechanical/drafts/ 裡的 OpenSCAD 草稿輸出成 STL，並取得尺寸外框（bbox）與 SHA256。寫外殼、固定柱、開孔的參數化草稿，需要確認能否成形或量測外形尺寸時使用。"
version: 0.1.0
platforms: [linux]
metadata:
  hermes:
    tags: [Mechanical, OpenSCAD, STL, Enclosure]
---

# openscad-render：OpenSCAD 草稿輸出 STL

先遵守 `ai-electronics-workflow`（G0–G6、存檔紀律、禁止事項）。本 skill 只增加「把草稿輸出成 STL」這一個能力。

## 指令（唯一允許的用法）

```
/home/alex_chiang/ai-electronics-ms7a37/tools/scripts/scad_render.py /home/alex_chiang/ai-electronics-ms7a37/projects/<專案>/04_mechanical/drafts/<檔名>_v<版本>_<YYYYMMDD>.scad
```

- 用 `terminal` 執行，**只執行這一個指令**，不要加管線、重導向或其他指令。
- 參數必須是絕對路徑。
- 不要直接呼叫 `openscad`，也不要用 `execute_code`，也不要自己寫程式分析 STL（腳本已回傳 bbox 與體積）。

## 步驟

1. 用 `write_file` 在 `04_mechanical/drafts/` 寫 `.scad`。
   - 所有尺寸集中在檔案開頭的參數區，每個參數加註解標明「已知 / 估算 / 待量測」與來源。
   - `include` / `use` / `import` 只能引用同一個 `drafts/` 內的檔案。
2. 執行上面的指令。
3. 讀回傳的 JSON：
   - `ok: true`：記下 `output`、`bbox.size_mm`、`bbox.volume_mm3`、`sha256`，寫進草稿說明檔。
   - `ok: false`：照 `error` 修正。語法錯誤看 `stderr_tail`。
4. 要改設計時，**另存新版本**（v0.1 → v0.2）再輸出；腳本不會覆蓋已存在的 STL。
5. **驗證特徵有做出來**：bbox 相同不代表開孔、固定柱存在。在 `.scad` 註解裡先手算預期體積，
   再和 `bbox.volume_mm3` 比對。差距明顯時檢查 CSG 順序（例如先 union 固定柱再 subtract
   內腔，柱子會被整個扣掉）。

## 限制（腳本會強制）

| 限制 | 說明 |
|---|---|
| 位置 | 只處理 `projects/<專案>/04_mechanical/drafts/*.scad` |
| 引用 | 不能用絕對路徑、`~` 或 `..` |
| 覆蓋 | STL 已存在就拒絕 |
| 大小 / 時間 | `.scad` ≤ 256 KB；OpenSCAD 最多 120 秒 |
| 紀錄 | 每次執行寫入 `projects/<專案>/logs/openscad.log` |

## 回報時要寫清楚

- 這是**草稿 STL**，不是正式製造版本（G4 未批准前不得當正式版）。
- `bbox` 只是外框尺寸，**不是干涉檢查**；PCB 與外殼干涉、公差要另外檢查。
- 哪些尺寸是估算或待量測。
