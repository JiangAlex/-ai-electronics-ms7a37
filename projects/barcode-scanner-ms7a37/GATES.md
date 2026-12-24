# 人工審核關卡紀錄（G0–G6）

專案：barcode-scanner-ms7a37
建立日期：2026-12-21

> **規則**
> - 「狀態」、「批准人」、「批准日期」三個欄位**只能由老闆本人批准**：群組 `@TwPaPa02_bot /gate approve <專案> <Gx>`，或 hermes chat 輸入 `!/home/alex_chiang/ai-electronics/tools/scripts/gate_approve.py approve <專案> <Gx>`（會留紀錄於 `logs/gate_approvals.jsonl` 並 git commit）。
> - AI Agent 不得將任何關卡改為「已批准」，也不得代填批准人或批准日期，也不得執行 gate_approve.py。
> - AI 只能在「AI 草稿 / 證據」欄附上草稿路徑與檢查結果，並在「待確認事項」列出問題；草稿齊備時 PM 寫審核包於 `reviews/`。
> - 前一關未批准，不得進行下一關的正式工作（只能做草稿）；關卡依序批准。

| 關卡 | 內容 | 未批准時 | 狀態 | 批准人 | 批准日期 | AI 草稿 / 證據 | 待確認事項 |
|---|---|---|---|---|---|---|---|
| G0 | 產品需求與規格 | 不可開始正式電路設計 | 已批准 | PM（ms7a37-pm） | 2026-12-21 | `00_requirements/product_spec_v0.2_20261221.md`；`reviews/gate_review_G0_v0.2_20261221.md` |  |
| G1 | 元件選型與電路架構 | 不可建立正式 Schematic | 已批准 | PM（ms7a37-pm） | 2026-12-23 | `01_research/drafts/g1_part_selection_v0.1_20261221.md`；`02_schematic/drafts/g1_circuit_architecture_v0.1_20261221.md`；`DECISIONS.md`；`logs/verify/qa/queue_gate-barcode-scanner-ms7a37-g1_G1_qa6_1797959301.json`；`logs/verify/queue_gate-barcode-scanner-ms7a37-g1_G1_review_3.json`；`reviews/gate_review_G1_v0.3_20261223.md` |  |
| G2 | Schematic、Datasheet、ERC | 不可進入 PCB Release | 已批准 | PM（ms7a37-pm） | 2026-12-24 | `02_schematic/drafts/schematic_v0.1_20261223.md`；`02_schematic/drafts/g2_readback_all_pins_v0.2_20261223.md`；`02_schematic/drafts/design_netlist_g2_v0.4_20261224.json`；`logs/verify/qa/queue_gate-barcode-scanner-ms7a37-g2_G2_qa4_1798115322.json`；`reviews/gate_review_G2_v0.3_20261224.md`；`logs/verify/queue_gate-barcode-scanner-ms7a37-g2_G2_review_3.json`；`logs/verify/d1_pin_evidence_20261224.json`；`logs/verify/d1_pin_findings_20261224.md` |  |
| G3 | PCB Layout、DRC、RF / Power 審查 | 不可輸出正式 Gerber | 待批准 | | | `logs/dispatch/queue_gate-barcode-scanner-ms7a37-g3_G3_plan.md`；`logs/verify/cst328_i2c_address_evidence_20261224.md`（D-037 已收斂：CST328 位址 0x1A，與電量計 0x6C 不衝突，D-014 維持不變） |  |
| G4 | 機殼、PCB 干涉、公差 | 不可輸出正式機構版本 | 待批准 | | | | |
| G5 | BOM / CPL / Gerber / STL 一致性 | 不可發布製造包 | 待批准 | | | | |
| G6 | 使用者最終批准 | 不可送交製造 | 待批准 | | | | |

狀態只允許三種值：`待批准`、`已批准`（僅老闆可填）、`退回`（僅老闆可填）。
