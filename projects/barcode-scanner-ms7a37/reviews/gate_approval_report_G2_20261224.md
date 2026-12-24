# PM 關卡批准報告：barcode-scanner-ms7a37 G2

- 批准人：PM（ms7a37-pm）（老闆授權 PM 批准 G0–G5，2026-12-10）
- 時間：2026-12-24T20:41:06
- 關卡：G2 Schematic、Datasheet、ERC
- 批准的意思：原理圖本身正確（接法與 Datasheet 一致、ERC 已處理）→ 批准後才能畫正式 PCB
- 審核包：reviews/gate_review_G2_v0.3_20261224.md（sha256 `f4c84d456e3271f1`）
- 檢查結果：審核包存在、證據檔案齊全、待確認事項已清空、前一關已批准（未強制）

## 批准的檔案（批准當下的雜湊值）

| 檔案 | sha256 |
|---|---|
| 02_schematic/drafts/schematic_v0.1_20261223.md | `18c90e08146a0a87` |
| 02_schematic/drafts/g2_readback_all_pins_v0.2_20261223.md | `425b0326a7b4ec55` |
| 02_schematic/drafts/design_netlist_g2_v0.4_20261224.json | `1332c4fbea7da4aa` |
| logs/verify/qa/queue_gate-barcode-scanner-ms7a37-g2_G2_qa4_1798115322.json | `5b7dbcb0b779eb51` |
| reviews/gate_review_G2_v0.3_20261224.md | `f4c84d456e3271f1` |
| logs/verify/queue_gate-barcode-scanner-ms7a37-g2_G2_review_3.json | `231517e8deb2b500` |
| logs/verify/d1_pin_evidence_20261224.json | `b3ebc252fedf66fe` |
| logs/verify/d1_pin_findings_20261224.md | `91cfcb54a03a0526` |

## 老闆不同意時

- 群組：`@TwPaPa02_bot /gate revoke barcode-scanner-ms7a37 G2`
- hermes chat：`!/home/alex_chiang/ai-electronics-ms7a37/tools/scripts/gate_approve.py revoke barcode-scanner-ms7a37 G2`
- 撤銷會把 G2 和之後所有已批准的關卡改回「待批准」，並記錄在 logs/gate_approvals.jsonl。
