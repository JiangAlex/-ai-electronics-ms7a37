# 工作紀錄

## 2026-12-07 — G0 草稿輪（PM 主持，四 Agent 交棒）

PM：Electronics Project Manager（orgarch profile）

### 老闆指示
將既有條碼掃描器原型（微雪 Waveshare ESP32-S3 開發板 + QL3301L 掃描頭）改為自研 PCB 產品。
既有韌體專案 `/home/alex_chiang/projects/esp32s3-barcode-scanner/` 唯讀。
PM 主持，依序交棒：electronics → pcb → mechanical → manufacturing → PM 收斂。
本輪只寫草稿，不碰 EasyEDA。

### 派工摘要
| Agent | 任務 | 產出草稿 |
|---|---|---|
| electronics-agent | 硬體方塊圖、電源樹、功能保留/拿掉、元件候選 | `01_research/drafts/hardware_blockmap_v0.1_20261207.md`、`02_schematic/drafts/function_keep_drop_v0.1_20261207.md`、`02_schematic/drafts/component_candidates_v0.1_20261207.md` |
| pcb-agent | 板尺寸、層數、佈線重點、ERC/DRC 檢查清單 | `03_pcb/drafts/board_form_factor_layers_v0.1_20261207.md` |
| mechanical-agent | 手持外殼、掃描窗、按鍵、干涉清單、OpenSCAD 草稿 | `04_mechanical/drafts/enclosure_concept_v0.1_20261207.md`、`enclosure_concept_v0.1_20261207.scad` |
| manufacturing-agent | JLCPCB 打樣選項、可取得性、DFM、BOM/CPL 規則 | `07_manufacturing/drafts/jlcpcb_sample_notes_v0.1_20261207.md` |

### PM 本人已產出
- `00_requirements/requirements_v0.1_20261207.md`（G0 需求草稿 v0.1）
- `00_requirements/questions_v0.1_20261207.md`（**已作廢**，生成時有誤植重複段落）
- `00_requirements/questions_v0.2_20261207.md`（待確認事項 Q1–Q14，現行版本）

### 依據的既有事實來源（唯讀引用）
- 韌體 `README.md`、`docs/gpio-map.md`、`docs/memory.md`、`docs/TODO.md`、`src/config/pinout.h`
- 註：`docs/gpio-map.md` 為舊硬體（ESP32-S3-DevKitC-1 + ILI9341 + OV2640 + 搖桿）對應表，與現況（微雪一體板）不符，引用需註明。

### 本輪禁止事項（已於派工指令中明令）
- 不呼叫／不修改 EasyEDA，不畫圖、不匯出、不開專案
- 不輸出正式 Gerber／BOM／CPL／STL
- 不登入 JLCPCB、不付款、不下單
- 不寫入 `08_release/`
- 不代填 GATES.md 的狀態／批准人／批准日期

### 關卡狀態
G0–G6 全部維持「待批准」，僅老闆本人可批准。
