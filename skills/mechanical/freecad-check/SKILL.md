---
name: freecad-check
description: "mechanical-agent 專用：用 FreeCAD 批次檢查外殼草稿。查 STEP/STL 尺寸與體積、外殼與 PCB / 零件的干涉體積與最小間隙、把 OpenSCAD 的 STL 轉成 STEP。做 G4 前置的干涉、裝配空間檢查時使用。"
version: 0.1.0
platforms: [linux]
metadata:
  hermes:
    tags: [Mechanical, FreeCAD, STEP, Interference]
---

# freecad-check：FreeCAD 批次檢查

先遵守 `ai-electronics-workflow`。外殼本身用 `openscad-render` 產生；本 skill 負責檢查與轉檔。

## 指令（唯一允許的用法，用 `terminal` 執行，一次一個，不加管線或重導向）

```
/home/alex_chiang/ai-electronics-ms7a37/tools/scripts/freecad_check.py info <絕對路徑.step|.stl>
/home/alex_chiang/ai-electronics-ms7a37/tools/scripts/freecad_check.py interference <外殼絕對路徑> <零件絕對路徑> [x,y,z]
/home/alex_chiang/ai-electronics-ms7a37/tools/scripts/freecad_check.py to-step <絕對路徑.stl>
```

- 不要直接呼叫 `freecad` / `freecad.cmd`，不要用 `execute_code`，不要自己寫程式分析模型。

## 各指令

| 指令 | 讀取 | 輸出 | 用途 |
|---|---|---|---|
| `info` | `04_mechanical/drafts/` 或 `03_pcb/drafts/` 的 STEP/STL | 只回傳 JSON | 尺寸、體積、是否為有效實體 |
| `interference` | 外殼：`04_mechanical/drafts/`；零件：同專案 `04_mechanical/drafts/` 或 `03_pcb/drafts/` | `04_mechanical/drafts/<外殼>__<零件>[_off…]_interference.json` | 干涉體積、最小間隙、干涉位置外框 |
| `to-step` | `04_mechanical/drafts/` 的 STL | 同名 `.step` | 把 OpenSCAD STL 轉成草稿 STEP |

`[x,y,z]` 是把零件平移的量（mm），用來試不同擺放位置。

## 結果怎麼看

- `interference_volume_mm3 > 0`：有干涉，看 `interference_bbox_min/max` 找位置。
- `interference_volume_mm3 = 0` 且 `min_clearance_mm` 很小：貼合或間隙不足，對照公差需求判斷。
- `part_outside_enclosure_bbox: true`：零件超出外殼外框。
- 結果與輸入檔都記了 SHA256；不會覆蓋舊結果，要改就另存新版本再檢查。

## 沒有 PCB 3D 模型時

- 可以先用 `openscad-render` 在 `04_mechanical/drafts/` 做一個 **PCB 外形估算模型**（板子＋主要高元件的方塊），檔名寫 `pcb_envelope_estimate_v0.1_<日期>.scad`，參數區每個尺寸標「估算 / 待量測」與來源。
- 回報時必須寫明「零件模型為估算」，結果只能當初步參考。
- 真正的 PCB STEP 要等 pcb-agent / EasyEDA 匯出到 `03_pcb/drafts/`。

## 回報時要寫清楚

- 這是草稿檢查，不代表 G4 通過。
- STL 是 mesh，轉換有小誤差；未含公差堆疊。
- 哪些零件模型是估算。
