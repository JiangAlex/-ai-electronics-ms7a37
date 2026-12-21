# PM 關卡批准報告：barcode-scanner-ms7a37 G0

- 批准人：PM（ms7a37-pm）（老闆授權 PM 批准 G0–G5，2026-12-10）
- 時間：2026-12-21T21:49:50
- 關卡：G0 產品需求與規格
- 批准的意思：產品要做成什麼樣子（功能、規格、尺寸、電源、環境、成本）→ 批准後才能開始正式電路設計
- 審核包：reviews/gate_review_G0_v0.2_20261221.md（sha256 `823ef65e14a224f1`）
- 檢查結果：審核包存在、證據檔案齊全、待確認事項已清空、前一關已批准（未強制）

## 批准的檔案（批准當下的雜湊值）

| 檔案 | sha256 |
|---|---|
| 00_requirements/product_spec_v0.2_20261221.md | `5c2b563c986d47dd` |
| reviews/gate_review_G0_v0.2_20261221.md | `823ef65e14a224f1` |

## 老闆不同意時

- 群組：`@TwPaPa02_bot /gate revoke barcode-scanner-ms7a37 G0`
- hermes chat：`!/home/alex_chiang/ai-electronics-ms7a37/tools/scripts/gate_approve.py revoke barcode-scanner-ms7a37 G0`
- 撤銷會把 G0 和之後所有已批准的關卡改回「待批准」，並記錄在 logs/gate_approvals.jsonl。
