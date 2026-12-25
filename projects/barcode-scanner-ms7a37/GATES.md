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
| G3 | PCB Layout、DRC、RF / Power 審查 | 不可輸出正式 Gerber | 待批准 | | | `logs/dispatch/queue_gate-barcode-scanner-ms7a37-g3_G3_plan.md`；`logs/dispatch/redo_g3_step4_keepout_pour_20261225.md`（老闆退回修改指示）；`logs/dispatch/redo_g3_step3_keepout_pour_recheck_20251225.md`（第 3 棒禁布區覆銅可判偽補測指示）；`logs/dispatch/todo_d040_layer_reassign_20251225.md`（§4.4 禁布區覆銅侵入，收斂於 G4）；`logs/verify/todo_qa3_verify_20251225.md`（PM 對 QA 第 3 輪退回理由的獨立複驗）；`logs/verify/todo_pour_scale_correction_20261225.md`（PM 更正自身判斷：pour 的 complexPolygon 單位是 10 mil、region 是 1 mil，兩者混用尺度才是 16.06／0.00 互斥結論的來源；第 3 棒補測實測交集 0.00 mm²）；`logs/verify/qa4_pm_handling_20251225.md`（QA 第 4 輪退回三條的 PM 處理紀錄：qa4 兩次被退是**引用格式**不合 runner 規定——evidence 寫「53 行」是行數不是行號，已在 work_prompt 加證據格式提示；qa4 三條 fail 分派：4d 內層銅厚→第 4 棒、4e 禁布區殘餘未解項→第 2＋4 棒、4f 引用行號漂移→第 2 棒，指示檔 `logs/dispatch/qa4_three_fixes_20261225.md`）；`reviews/gate_review_G3_v0.4_20261225.md`（G3 審核包 v0.4，取代 v0.3：v0.3 寫於 QA 第 3 輪，其中「QA 理由①前提不成立」是 PM 已被證明錯誤的判斷）；`logs/verify/cst328_i2c_address_evidence_20261224.md`（D-037 已收斂：CST328 位址 0x1A，與電量計 0x6C 不衝突，D-014 維持不變） | **Q-G3-1（老闆指定須裁示）**：G3 能否帶著「Inner2（SYS_3V3）覆銅侵入天線禁布區」這項未解問題批准？（2026-12-25 19:1x 更新：**侵入面積已定案為 0.00 mm²**（Inner1_GND 0.00／Inner2_SYS_3V3 0.00）。第 3 棒以「同網路過孔 100% 落在自己覆銅內」做板子無關校準：0.254 mm/unit 下 13/13 命中、0.0254 mm/unit 下 0/13，故 pour 的 complexPolygon 單位是 10 mil、region 是 1 mil，歷史上的 16.06 與 0.00 互斥結論源自兩種 primitive 混用尺度（PM 已更正自己 17:0x 的判斷，見 logs/verify/todo_pour_scale_correction_20261225.md）。**但仍有殘餘未解項**：引擎 NO_POURS 對內層 poured 覆銅是否逐條生效無法由 API 確認，量得 0.00 只代表「API 讀回的 poured fill 多邊形裡禁布區無覆銅」，不等於 GUI 所見內層銅必被挖空（佐證：兩層覆銅在禁布區 x 範圍內最高 y 僅 47.05／47.85 mm，低於禁布區下緣 48.000 mm），需老闆在 EasyEDA 切 Inner2 目視確認（見 §7 U-22）。本題問的是「可否帶著這項未解項批准」而非其數值）該項依老闆 2026-12-25 指示於 G4 與 D-040 內層重分配同批收斂（重鋪 Inner2 覆銅後重量；若仍 >0 則另設禁布區或覆銅挖空），PM 建議：可帶此未解項批准，因禁布區侵入只影響天線效率、且處置路徑已明確 |
| G4 | 機殼、PCB 干涉、公差 | 不可輸出正式機構版本 | 待批准 | | | | |
| G5 | BOM / CPL / Gerber / STL 一致性 | 不可發布製造包 | 待批准 | | | | |
| G6 | 使用者最終批准 | 不可送交製造 | 待批准 | | | | |

狀態只允許三種值：`待批准`、`已批准`（僅老闆可填）、`退回`（僅老闆可填）。
