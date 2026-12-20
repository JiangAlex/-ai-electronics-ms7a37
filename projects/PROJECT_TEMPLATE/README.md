# {{PROJECT_NAME}}

建立日期：{{CREATED_DATE}}

| 目錄 | 用途 | 負責 Agent（只能寫 drafts/） |
|---|---|---|
| `00_requirements/` | 產品需求與規格（G0）；`INTERFACES.md` 是各角色交接物的最新版索引（只有 PM 可改） | Electronics PM |
| `01_research/` | Datasheet 與元件分析 | electronics-agent |
| `02_schematic/` | 電路架構與 Schematic 規劃（G1、G2） | electronics-agent |
| `03_pcb/` | 封裝、Netlist、Layout、ERC / DRC（G3） | pcb-agent |
| `04_mechanical/` | 機殼、STEP、FreeCAD / OpenSCAD（G4） | mechanical-agent |
| `05_firmware/` | 韌體 | （第一階段未指派） |
| `06_test/` | 測試計畫與紀錄 | Electronics PM |
| `07_manufacturing/` | Gerber / BOM / CPL 對應、DFM 檢查（G5） | manufacturing-agent |
| `08_release/` | 正式版本，**AI 不可寫入**，僅老闆於 G6 批准後建立 | — |
| `logs/` | 專案工作紀錄（Agent 執行摘要、工具輸出） | 任何 Agent（只新增，不改舊紀錄） |

審核紀錄見 `GATES.md`，設計決策紀錄見 `DECISIONS.md`。
