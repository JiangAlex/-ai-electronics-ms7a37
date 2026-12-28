# 人工審核關卡紀錄（G0–G6）

專案：{{PROJECT_NAME}}
建立日期：{{CREATED_DATE}}

> **規則**
> - 「狀態」、「批准人」、「批准日期」三個欄位**只能由老闆本人批准**：群組 `@TwPaPa02_bot /gate approve <專案> <Gx>`，或 hermes chat 輸入 `!/home/alex_chiang/ai-electronics/tools/scripts/gate_approve.py approve <專案> <Gx>`（會留紀錄於 `logs/gate_approvals.jsonl` 並 git commit）。
> - AI Agent 不得將任何關卡改為「已批准」，也不得代填批准人或批准日期，也不得執行 gate_approve.py。
> - AI 只能在「AI 草稿 / 證據」欄附上草稿路徑與檢查結果，並在「待確認事項」列出問題；草稿齊備時 PM 寫審核包於 `reviews/`。
> - 前一關未批准，不得進行下一關的正式工作（只能做草稿）；關卡依序批准。

| 關卡 | 內容 | 未批准時 | 狀態 | 批准人 | 批准日期 | AI 草稿 / 證據 | 待確認事項 |
|---|---|---|---|---|---|---|---|
| G0 | 產品需求與規格 | 不可開始正式電路設計 | 待批准 | | | `00_requirements/product_spec_v0.1_20261228.md`；`reviews/gate_review_G0_v0.1_20261228.md`；`DECISIONS.md`；`logs/worklog/g0_spec_worklog_20261228.md` | Q1 電源電容封裝：本專案 D-002（全案 0603 含電源電容）與姊妹專案 D-016（電源電容允許 0805）衝突，是否維持 0603？PM 建議 (a) 維持 0603。D-002 已列四項須由 RD 回填（既有 0805 料號 C45783 不可沿用、0603 於 3.3 V 之等效容量重算、鋼網開窗覆核、板面面積與 L1 帶重排）。｜Q2 面板取得方式：沿用 Waveshare 面板模組／整板／裸面板？PM 建議 (a) 面板模組；惟觸控控制器型號與 I²C 位址現為未驗證，須新硬體重驗。｜Q3 電量計：獨立電量計 IC（MAX17048 同類，DFN-8-EP 2×2）與權威站 D-150 之分壓＋ADC 方向擇一？PM 建議 (b) 分壓＋ADC。｜另有 B-1～B-11 十一項不阻擋 G0 之未解項，交回 G1／G3／G4／G5／韌體，詳見規格書 §12.2 |
| G1 | 元件選型與電路架構 | 不可建立正式 Schematic | 待批准 | | | | |
| G2 | Schematic、Datasheet、ERC | 不可進入 PCB Release | 待批准 | | | | |
| G3 | PCB Layout、DRC、RF / Power 審查 | 不可輸出正式 Gerber | 待批准 | | | | |
| G4 | 機殼、PCB 干涉、公差 | 不可輸出正式機構版本 | 待批准 | | | | |
| G5 | BOM / CPL / Gerber / STL 一致性 | 不可發布製造包 | 待批准 | | | | |
| G6 | 使用者最終批准 | 不可送交製造 | 待批准 | | | | |

狀態只允許三種值：`待批准`、`已批准`（僅老闆可填）、`退回`（僅老闆可填）。
