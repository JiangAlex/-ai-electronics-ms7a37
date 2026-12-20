# {{GATE}} 審核包：{{PROJECT}}

檔名：`projects/{{PROJECT}}/reviews/gate_review_{{GATE}}_v0.1_{{YYYYMMDD}}.md`（一個關卡一份；改版就升版號，不覆蓋）
撰寫：Electronics PM（AI 草稿）　日期：{{YYYY-MM-DD}}
前置關卡：{{上一關}} {{已批准 / 尚未批准}}

## 1. 這次要批准什麼（一句話）

{{例：產品需求 v0.2 定案，作為正式電路設計的依據。}}

## 2. 要看的檔案（最多 5 個，依重要性）

| # | 檔案 | 一句話內容 |
|---|---|---|
| 1 | `00_requirements/...` | |

## 3. 檢查清單

| # | 項目 | 結果（通過 / 不通過 / 未驗證） | 證據 |
|---|---|---|---|
| 1 | 規格都有數值與單位 | | |
| 2 | 每個數值都有來源（Datasheet / 元件庫 / 老闆決策） | | |
| 3 | 與 DECISIONS.md 已確認決策沒有衝突 | | |

## 4. 老闆要先回答的問題（批准前必須有答案；每題附 PM 建議）

| # | 問題 | 選項 | PM 建議 | 不回答的影響 |
|---|---|---|---|---|
| Q1 | | | | |

## 5. 已知風險與未驗證事項（批准後仍成立的風險）

- 

## 6. 批准方式（G0–G5：PM 批准並報告老闆；G6：只有老闆）

- G0–G5：PM 在 terminal 執行 `python3 /home/alex_chiang/ai-electronics/tools/scripts/gate_approve.py pm-approve {{PROJECT}} {{GATE}}`，會寫報告 `reviews/gate_approval_report_{{GATE}}_<日期>.md` 並通知群組。老闆不同意：`@TwPaPa02_bot /gate revoke {{PROJECT}} {{GATE}}`
- G6（或老闆想自己批准 G0–G5）：
- 先看這次會批准什麼：`@TwPaPa02_bot /gate show {{PROJECT}} {{GATE}}`
- Telegram 群組：`@TwPaPa02_bot /gate approve {{PROJECT}} {{GATE}}`
- 或在 `hermes chat --profile orgarch` 輸入：`!/home/alex_chiang/ai-electronics/tools/scripts/gate_approve.py approve {{PROJECT}} {{GATE}}`
- 查狀態：`@TwPaPa02_bot /gate status {{PROJECT}}`

批准的是 GATES.md 該列「AI 草稿 / 證據」欄列出的檔案。PM 寫完審核包後，要確認該欄列齊第 2 節的檔案，並在老闆回答第 4 節問題後清空「待確認事項」欄；否則批准會被擋下（只有老闆可加 `--force`，PM 不行）。

除了 PM 的 `pm-approve`（G0–G5），AI 不得執行上述指令，也不得直接修改 GATES.md 的狀態、批准人、批准日期。
