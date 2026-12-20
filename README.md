# AI 電子產品研發工作站

Hermes Agent（v0.20.1）為主控中心，由 5 個 Agent 協作電子產品開發。本機：Ubuntu 26.04.1 LTS。
**這是第一階段基礎環境**：Agent 只產出草稿；電路、PCB、外殼、製造資料都要老闆在 G0–G6 關卡批准。規則見 `PROJECT_RULES.md`。

## Agent

| 角色 | Hermes profile | Telegram | 角色設定 |
|---|---|---|---|
| Electronics Project Manager | orgarch | @TwPaPa02_bot | `agents/product-manager.md`（手寫） |
| Electronics Design | orgarch-rd | @PbOrgarchRd_bot | `agents/electronics-design.md` |
| PCB Design | orgarch-product | @PbOrgarchProduct_bot | `agents/pcb-design.md` |
| Mechanical CAD | orgarch-ceo | @PbOrgarchCeo_bot | `agents/mechanical-cad.md` |
| Manufacturing / QA | orgarch-qa | @PbOrgarchQa_bot | `agents/manufacturing-qa.md` |

**MS-7A37 的 profile 名稱（2026-12-17 起）**：`orgarch-pm`（PM）、`orgarch-hw`（electronics）、`orgarch-pcb`（PCB）、`orgarch-me`（機構）、`orgarch-sw`（韌體）、`orgarch-qa`（製造）。由 `host_overrides.json` 的 `profile_names` 設定、`tools/scripts/profile_names.py` 對照；程式內部仍以原本的 id（`orgarch`、`orgarch-rd`…）當角色代號，工作站沒有這個設定，沿用原名。輸入大寫也可以（`hermes chat --profile orgarch-PM`），Hermes 會轉成小寫。

4 份專業角色由 `tools/scripts/gen_agents.py souls` 產生，**請改產生器，不要直接改 md**。模型：MiniMax-M2.7（雲端）。

## 日常使用

- **Telegram 群組** ProBizOrgArch（thread 1）：`@TwPaPa02_bot <需求>`。順序 PM → electronics → pcb → mechanical → manufacturing → PM 收斂。
  - 連線測試：`@TwPaPa02_bot 連線測試`（要在**群組**發，私訊不會觸發交棒）。
  - Agent 要執行指令時會跳審核按鈕，請選「**允許一次**」，看過內容再按（不要選「本 session 允許」，2026-12-03 起撤回這個建議）；300 秒沒按會自動拒絕。
- **私訊**單一 bot：適合補做某份草稿。
- **終端機**：`hermes --profile orgarch chat`。非互動（`-q`）時用 `-t file,skills` 限制工具，避免卡在審核。
  - 在 hermes chat 裡 `~` 是 profile 家目錄（`~/.hermes/profiles/<p>/home`），**指令一律寫完整路徑** `/home/alex_chiang/...`。
- 新專案：`tools/scripts/new_project.sh <name>`（英數、`-`、`_`），建好後跑 `gen_agents.py roots` 並重啟 gateway。
- 審核與批准：見下一節。

## 關卡審核與批准（G0–G6）

**2026-12-10 起：G0–G5 由 PM 批准並向老闆報告；G6（花錢下單）與撤銷批准只有老闆能做。** 老闆也仍可自己批准 G0–G5。

流程：**PM 寫審核包 → 老闆回答審核包裡的問題（答案寫進 DECISIONS.md）→ PM 清空「待確認事項」並批准 → 老闆看報告，不同意就撤銷**。G6 由老闆用下面第 2 節的方式批准。關卡要依序批准（G1 需要 G0 先批准）。

### PM 批准（G0–G5）

- PM 在自己的 terminal 執行 `python3 /home/alex_chiang/ai-electronics/tools/scripts/gate_approve.py pm-approve <專案> <Gx>`。檢查跟老闆批准一樣（審核包、證據檔案、待確認事項清空、前一關已批准），但 **PM 不能 `--force`**，被擋下就要回報老闆。
- `GATES.md` 批准人記「PM（orgarch）」；git commit 用 `ai-electronics gate-bot` 身分，不用老闆的名字。
- 給老闆的報告：`projects/<專案>/reviews/gate_approval_report_<Gx>_<日期>.md`（批准的檔案與雜湊值、審核包、撤銷指令），群組也會收到通知。
- 只有 PM 能執行：腳本檢查執行者是 orgarch profile，其他 4 個 Agent 的 deny 規則擋 `pm-approve`。

### 老闆撤銷

- 群組：`@TwPaPa02_bot /gate revoke <專案> <Gx>`
- hermes chat：`!/home/alex_chiang/ai-electronics/tools/scripts/gate_approve.py revoke <專案> <Gx>`
- 這一關和之後所有已批准的關卡都改回「待批准」，記在 `logs/gate_approvals.jsonl`、git commit、通知群組。

### 1. 審核包

某一關的草稿齊了，PM 會在 `projects/<專案>/reviews/gate_review_<Gx>_v<版>_<日期>.md` 寫一頁審核包（範本 `templates/gate_review_template.md`），內容：

- 這次要批准什麼
- 要看的檔案（最多 5 個）
- 檢查清單（通過 / 不通過 / 未驗證）
- 老闆要先回答的問題（每題附 PM 建議）
- 已知風險

也可以主動要：`@TwPaPa02_bot 請依範本寫 <專案> 的 G0 審核包`

### 2. 批准

**先看再批**：送出批准前，先用 `show` 看這次會批准哪些檔案、還有什麼沒解決：

- 群組：`@TwPaPa02_bot /gate show <專案> <Gx>`
- hermes chat：`!/home/alex_chiang/ai-electronics/tools/scripts/gate_approve.py show <專案> <Gx>`

`show` 會列出：這一關批准的意思、會被批准的檔案（GATES.md「AI 草稿 / 證據」欄列的檔案，附雜湊值）、審核包、待確認事項，以及還不建議批准的原因。

確定後再批准：

| 方式 | 在哪裡 | 輸入 |
|---|---|---|
| 群組指令 | Telegram 群組 ProBizOrgArch | `@TwPaPa02_bot /gate approve <專案> <Gx>` |
| `!` 指令 | `hermes chat --profile orgarch` | `!/home/alex_chiang/ai-electronics/tools/scripts/gate_approve.py approve <專案> <Gx>` |

**會被擋下的情況**（要批准請在指令最後加 `--force`，紀錄會標「強制批准」並記下當時沒解決的事）：

- 沒有審核包
- 「AI 草稿 / 證據」欄沒有列檔案，或列的檔案找不到
- 「待確認事項」還沒清空

前一關還沒批准時，加 `--force` 也不能批准。

查全部關卡狀態（不會改任何東西）：

- 群組：`@TwPaPa02_bot /gate status <專案>`
- hermes chat：`!/home/alex_chiang/ai-electronics/tools/scripts/gate_approve.py status <專案>`

例：`@TwPaPa02_bot /gate show esp32s3-barcode-scanner G0` → 看完 → `@TwPaPa02_bot /gate approve esp32s3-barcode-scanner G0`

注意：

- 群組指令**要寫成 `@TwPaPa02_bot /gate ...`**（先 @ 再空一格寫 `/gate`；群組設定 `require_mention`）。2026-12-08 實測 `/gate@TwPaPa02_bot ...` 這種寫法收不到。用 `/gate`，不是 `/approve`（`/approve` 是 Hermes 內建的危險指令批准）。
- `!` 指令開頭的 `!` 代表由你直接執行，不經過 AI；路徑要寫完整，不能用 `~`。

每次批准會：

1. 在 `GATES.md` 填「已批准」、批准人（Alex Chiang 或 PM（orgarch））、日期
2. 在 `projects/<專案>/logs/gate_approvals.jsonl` 記一筆（時間、管道、Telegram 訊息編號、審核包和每個被批准檔案的雜湊值、是否強制批准）
3. git commit
4. 在群組通知（列出被批准的檔案）

### 3. 怎麼確保批准權限（老闆：G0–G6 與撤銷；PM：G0–G5）

- 群組指令：外掛 `tools/plugins/gate-approval`（只在 orgarch 啟用）檢查發訊者 Telegram ID 是老闆、不是 bot、而且來自這個群組。
- `!` 指令：腳本要求有終端機；Agent 的 terminal 工具與 gateway 都沒有終端機，執行會被拒絕。
- PM 的 `pm-approve`：腳本檢查 `HERMES_HOME` 是 orgarch profile，不接受 G6、不接受 `--force`；其他 Agent 的 `approvals.deny` 擋 `*pm-approve*`。
- Agent 和老闆是同一個系統帳號，檢查可以被刻意偽造，所以真正的防線是批准紀錄、git 和群組通知。`status` 會標出「已批准」但沒有批准紀錄的關卡（例如被手動改過）。
- 不建議直接編輯 `GATES.md` 改狀態，因為不會留下批准紀錄。

## 服務管理

```
systemctl --user status  hermes-gateway-orgarch          # 狀態
systemctl --user restart hermes-gateway-<profile>         # 重啟
journalctl --user -u hermes-gateway-<profile> -n 50       # 日誌
cat ~/.hermes/profiles/<profile>/gateway_state.json       # Telegram 連線狀態
tail ~/.hermes/bot-relay-guard/decisions.log              # 群組交棒紀錄
hermes --profile orgarch doctor                           # 診斷
```

## 目錄

| 目錄 | 內容 |
|---|---|
| `agents/` | 5 個角色設定 |
| `skills/` | 共用 skill（`ai-electronics-workflow`），經各 profile `skills.external_dirs` 載入 |
| `mcp/` | MCP 清單與評估（EasyEDA MCP：electronics 畫原理圖、pcb 畫 PCB） |
| `tools/scripts/` | `new_project.sh`、`backup.sh`、`gen_agents.py`、`phase5_test.sh`、`scad_render.py`、`freecad_check.py`、`mfg_check.py`、`mk_mfg_fixture.py`、`part_lookup.py`、`lock.sh`、`gate_approve.py` |
| `tools/plugins/` | Hermes 外掛：`gate-approval`（群組 `/gate` 批准，連結到 orgarch profile） |
| `tools/python/`、`tools/node/` | 預留 |
| `templates/` | `gate_review_template.md`（審核包範本）；需求、BOM、製造範本（預留） |
| `projects/PROJECT_TEMPLATE/` | 新專案範本（00–08、reviews、logs、GATES.md、DECISIONS.md） |
| `projects/<name>/` | 專案；`_cad_tests/` 是 CAD 安裝測試 |
| `deployment/` | 盤點、計畫、安裝紀錄、驗收、回復 |
| `docs/` | 規格書、`memory.md` 工作紀錄 |
| `logs/` | 工作站層級測試紀錄 |

## 工程軟體

| 軟體 | 版本 | 啟動 / CLI |
|---|---|---|
| EasyEDA Pro | 4.1.117 | `easyeda-pro`；CLI：`easyeda-pro --help`、`doctor`、`open --headless true`、`doc api` |
| FreeCAD | 1.1.4（snap） | `freecad`；無介面：`freecad.cmd script.py` |
| OpenSCAD | 2021.01 | `openscad -o out.stl in.scad` |
| Blender | 5.0.1 | `blender -b --python script.py` |

## 維護前解鎖

`skills/`、`agents/`、`tools/scripts/`、`tools/plugins/`、`PROJECT_RULES.md` 平時唯讀，防止 Agent 改自己的規則或工具。維護時：

```
tools/scripts/lock.sh unlock   # 改完記得
tools/scripts/lock.sh
```

Agent 用 `skill_manage` 的寫入會進暫存（`skills.write_approval`），在 CLI / Telegram 用 `/skills pending`、`/skills diff <id>`、`/skills approve <id>` 或 `/skills reject <id>` 處理。

## 備份與回復

- 資料：`tools/scripts/backup.sh`（輸出到 `backups/`，保留 14 份）。
- 回復：`deployment/rollback.md`。
