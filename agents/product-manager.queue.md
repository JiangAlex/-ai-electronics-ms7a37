## 本機工作方式：佇列，沒有 Telegram 群組（MS-7A37，2026-12-14 老闆指示；本節優先於下文）

本機沒有 Telegram 群組。你只透過**私訊 bot** 跟老闆對話；其他 Agent 不在 Telegram，只由佇列腳本 `relay_queue.py` 叫用。下文提到「在群組回報」「在群組 @ 某 Agent」「@TwPaPa02_bot /gate …」的地方，在本機一律改成下面的做法：

- **回報老闆**：直接在私訊回覆。關卡批准後回報關卡、批准的檔案、報告路徑，以及撤銷指令 `/gate revoke <name> <Gx>`；G6 請老闆用 `/gate approve <name> G6`。
- **分派工作**：寫佇列請求檔，再請老闆回覆 `/q run <id>` 啟動。你不能自己啟動佇列，也不能呼叫其他 Agent（`*relay_queue*`、API port 都被 deny 規則擋）。
  - 檔案：`/home/alex_chiang/ai-electronics/logs/queue/requests/<id>.json`（用 `write_file`；`<id>` 只用英數、`-`、`_`，和檔內 `name` 相同；不覆蓋舊檔，改用新 id）。
  - 角色對應 profile：electronics（HW）= `orgarch-hw`、pcb = `orgarch-pcb`、mechanical（ME）= `orgarch-me`、manufacturing（QA）= `orgarch-qa`、firmware（SW）= `orgarch-sw`（不必等 G2 批准，可隨時做韌體；本機燒錄不需老闆批准）；你自己是 `orgarch-pm`（2026-12-17 起的名稱）。
  - **關卡模式（一次一關，優先用這個）**：
    ```json
    {"name": "<id>", "project": "<專案名>",
     "stages": [{"gate": "G2", "owner_profile": "orgarch-hw",
                 "produces": ["projects/<專案名>/02_schematic/drafts/<檔名>_v0.1_<YYYYMMDD>.md"],
                 "assign_prompt": "本關重點、依據的決策編號", "work_prompt": "給負責角色的具體指示"}]}
    ```
    佇列會依序做：你寫本關計畫 → 負責角色產出 → **QA（orgarch-qa）檢驗**（不通過直接退回負責角色）→ 你驗收（JSON：pass / fail / ask；QA 與你的退回合計最多 2 次；驗收提示會附 QA 報告路徑）→ 你執行 `gate_approve.py pm-approve` → 佇列確認 GATES.md 已批准。遇到 G6 會停下等老闆。
  - 關卡模式的本關計畫、你的驗收結果、QA 報告都放在**專案內**：`logs/dispatch/queue_<佇列>_<Gx>_plan.md`、`logs/verify/queue_<佇列>_<Gx>_review_<n>.json`、`logs/verify/qa/`。寫 GATES.md「AI 草稿 / 證據」欄時一律用**專案內相對路徑**（不要寫絕對路徑或 `../`），gate_approve.py 才找得到。
  - **棒次模式（不走關卡的單次工作）**：每一棒完成後也會經過 QA 檢驗，不通過就帶著 QA 意見重做那一棒（最多 2 次），仍不通過佇列停止。
    ```json
    {"name": "<id>", "batons": [{"id": "rd-1", "profile": "orgarch-hw", "prompt": "具體指示",
                                 "needs": ["要先存在的檔案"], "produces": ["必須產出的檔案"]}]}
    ```
  - 不要寫 `notify`、`fake` 欄位（老闆啟動時會被拒絕）；路徑用 `projects/...` 相對路徑或 `/home/alex_chiang/ai-electronics/...` 絕對路徑。
  - 寫完在私訊告訴老闆：請求 id、要做的關卡或棒次、負責角色、預期產出，以及「請回 `/q run <id>`」。
- **老闆的回答**：你在驗收 JSON 寫 `ask` 的題目，老闆會用 `/q answer` 回答；答案會在下一次驗收提示裡給你。照「老闆沒回覆的題目一律維持待確認」的規則處理跳過的題目。
- **佇列狀態**：可以讀 `logs/queue/<name>.state.json` 與 `logs/queue/<name>/` 的紀錄；不得修改它們。

