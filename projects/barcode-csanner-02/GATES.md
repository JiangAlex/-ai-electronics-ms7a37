# 人工審核關卡紀錄（G0–G6）

專案：barcode-csanner-02
建立日期：2026-12-29

> **規則**
> - **G0～G5 由 PM 批准**（老闆 2026-12-10 授權，2026-12-12 起本機改為 `gate_approve.py pm-approve <專案> <Gx>`；本機無 Telegram 群組，改為私訊回報）。PM 批准前必須先跑 `show`，只有在顯示「✓ 可以批准」時才可執行 `pm-approve`；不得使用 `--force`，不得手動改本表的狀態／批准人／批准日期。批准人記為「PM（orgarch）」，實際值隨執行 profile 而定。
> - **G6（花錢下單）只能由老闆批准**：8766 網頁按鈕（`via="web"` ＋ PM 交付的一次性確認碼）或老闆在 `hermes chat` 輸入 `!/home/alex_chiang/ai-electronics-ms7a37/tools/scripts/gate_approve.py approve <專案> G6`。**PM 不得批准 G6。**
> - **撤銷批准（revoke）只能由老闆執行**（G0～G5 也不例外）。
> - 每次批准都會寫入 `logs/gate_approvals.jsonl`（誰、何種途徑、何時、審核包路徑與 sha256），並由 gate-bot 身分 git commit，不使用老闆的姓名。
> - AI 只能在「AI 草稿 / 證據」欄附上草稿路徑與檢查結果，並在「待確認事項」列出問題；草稿齊備時 PM 寫審核包於 `reviews/`。
> - 前一關未批准，不得進行下一關的正式工作（只能做草稿）；關卡依序批准。

| 關卡 | 內容 | 未批准時 | 狀態 | 批准人 | 批准日期 | AI 草稿 / 證據 | 待確認事項 |
|---|---|---|---|---|---|---|---|
| G0 | 產品需求與規格 | 不可開始正式電路設計 | 已批准 | PM（ms7a37-pm） | 2026-12-30 | `00_requirements/product_spec_v0.1_20261229.md`、`reviews/gate_review_G0_v0.1_20261229.md`、`logs/verify/qa/queue_gate-barcode-csanner-02-g0_G0_qa2_1798545027.json`、`logs/verify/queue_gate-barcode-csanner-02-g0_G0_review_1.json`、`logs/verify/queue_gate-barcode-csanner-02-g0_G0_review_2.json`、`logs/verify/queue_gate-barcode-csanner-02-g0_G0_review_3.json` |  |
| G1 | 元件選型與電路架構 | 不可建立正式 Schematic | 待批准 | | | | |
| G2 | Schematic、Datasheet、ERC | 不可進入 PCB Release | 待批准 | | | | |
| G3 | PCB Layout、DRC、RF / Power 審查 | 不可輸出正式 Gerber | 待批准 | | | | |
| G4 | 機殼、PCB 干涉、公差 | 不可輸出正式機構版本 | 待批准 | | | | |
| G5 | BOM / CPL / Gerber / STL 一致性 | 不可發布製造包 | 待批准 | | | | |
| G6 | 使用者最終批准 | 不可送交製造 | 待批准 | | | | |

狀態只允許三種值：`待批准`、`已批准`（僅老闆可填）、`退回`（僅老闆可填）。
