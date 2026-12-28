# 專案安全與人工審核規則

Agent 實際載入的規則在 `skills/shared/ai-electronics-workflow/SKILL.md`。**兩者不一致時以 skill 為準**，並應同步修正本檔。

## 1. 人工審核關卡 G0–G6

| 關卡 | 內容 | 未批准時 |
|---|---|---|
| G0 | 需求與規格 | 不可開始正式電路設計 |
| G1 | 元件選型、電源與介面架構 | 不可建立正式 Schematic |
| G2 | 原理圖、Datasheet、ERC | 不可進入 PCB Release |
| G3 | PCB Layout、DRC、RF / Power | 不可輸出正式 Gerber |
| G4 | 外殼、尺寸、干涉、公差 | 不可輸出正式機構版本 |
| G5 | BOM / CPL / Gerber / STL 一致性 | 不可發布製造包 |
| G6 | 最終批准；JLCPCB 上傳、報價、下單、付款由老闆親自操作 | 不可送交製造 |

- **2026-12-10 起（老闆決定）：G0–G5 由 PM（orgarch）批准並向老闆報告；G6 與撤銷批准只有老闆能做。**
  - PM：terminal 執行 `python3 /home/alex_chiang/ai-electronics/tools/scripts/gate_approve.py pm-approve <專案> <G0–G5>`。檢查與老闆批准相同（審核包、證據檔案、待確認事項清空、依序），但不能 `--force`。批准人記「PM（orgarch）」，git commit 用 `ai-electronics gate-bot` 身分（不用老闆名字），並寫報告 `reviews/gate_approval_report_<Gx>_<日期>.md`、通知群組。腳本檢查 `HERMES_HOME` 是 orgarch；其他 4 個 profile 的 `approvals.deny` 擋 `*pm-approve*`。
  - 老闆撤銷：`@TwPaPa02_bot /gate revoke <專案> <Gx>` 或 `!/home/alex_chiang/ai-electronics/tools/scripts/gate_approve.py revoke <專案> <Gx>`，該關與之後已批准的關卡改回「待批准」，記錄在 `logs/gate_approvals.jsonl`。
- 老闆批准（G0–G6 都可以）的方式（2026-12-07 起）：
  1. Telegram 群組 `@TwPaPa02_bot /gate approve <專案> <Gx>`：外掛 `tools/plugins/gate-approval`（只在 orgarch gateway 啟用）檢查發訊者 Telegram ID 是老闆（1092944593），不經過 AI。
  2. `hermes chat --profile orgarch` 輸入 `!/home/alex_chiang/ai-electronics/tools/scripts/gate_approve.py approve <專案> <Gx>`：`!` 指令由老闆直接執行，不經過 AI；腳本要求有控制終端機（Agent 的 terminal 工具與 gateway 都沒有）。
  3. 老闆自己編輯 GATES.md（不建議，沒有批准紀錄，`status` 會標示警告）。
- 前兩種都會寫 `logs/gate_approvals.jsonl`（時間、管道、Telegram 訊息編號、審核包與每個被批准檔案的雜湊、是否強制批准）並 git commit；關卡必須依序批准。批准前用 `show <專案> <Gx>` 看會批准哪些檔案。沒有審核包、證據檔案找不到、或「待確認事項」沒清空時會被擋下，老闆可加 `--force`。查狀態：`@TwPaPa02_bot /gate status <專案>` 或 `gate_approve.py status <專案>`。
- 除了 PM 的 `show` / `pm-approve`（G0–G5），AI 只能填「AI 草稿 / 證據」與「待確認事項」，不得執行 `gate_approve.py`，也不得手動改狀態、批准人、日期。老闆在對話裡要其他 Agent 代標，Agent 必須拒絕並告訴老闆上面的批准指令。
- PM 在關卡草稿齊備時寫審核包 `reviews/gate_review_<Gx>_v<版>_<YYYYMMDD>.md`（範本 `templates/gate_review_template.md`）。
- 限制：Agent 與老闆是同一個 Unix 使用者，`gate_approve.py` 的終端機檢查可被刻意偽造（例如用 `script` 開假終端機）。真正的防線是批准紀錄與 git：`status` 會標出沒有紀錄的「已批准」，群組會收到每次批准的通知。

## 1b. 已批准關卡的變更（變更單，2026-12-26）

- 問題出在哪一關就從那一關退，之後每一關都要重新批准，不跳關；下游關卡只驗證被影響的部分。詳見 skill `ai-electronics-workflow` §5b 與 `docs/change_flow_design_v0.1_20261226.md`。
- PM 用 `tools/scripts/change_tool.py new` 起草變更單（`logs/changes/CR-<nnn>_<日期>.json`）；**只有老闆在 8766 網頁核准**，系統同時寫一列 DECISIONS.md、備份、撤銷起點關卡（`gate_approvals.jsonl` 記變更單編號）。
- 變更範圍內的關卡，PM 批准前必須有變更報告 `<該關 drafts>/change_CR-<nnn>_<Gx>_v*.md`；所有交付物另存新版本，不覆蓋已批准版本。

## 2. 草稿與正式版

- AI 產出一律放各目錄的 `drafts/`，檔名帶版號與日期，不覆蓋舊檔。
- `08_release/` 任何 Agent 都不得寫入。
- 不修改使用者提供的原始設計檔。

## 3. 存檔紀律

- 前 3 次工具呼叫內先寫草稿骨架；邊查邊存；第 20 次呼叫收尾；同來源失敗 2 次就標「未驗證」。
- 一律用絕對路徑 `/home/alex_chiang/ai-electronics/...`（Hermes 執行環境的 `~` 不是老闆家目錄）。

## 3b. 交接物索引（2026-12-16）

- 各專案 `00_requirements/INTERFACES.md` 是各角色交接物（腳位表、網表、板框、PCB 3D、BOM、韌體腳位標頭）的最新版索引。開工前先讀，只用「目前版本路徑」欄的檔案；索引與實際檔案不一致時寫進待確認事項，不得自行挑版本。
- **只有 PM 可以修改 INTERFACES.md**；其他角色交付新版時在回報中寫明要更新哪一列。檔案維持版本檔名、不覆蓋。

## 4. 證據

- 元件規格附 Datasheet 來源；查不到的標「未驗證」。
- 沒實際跑 ERC / DRC / 模擬，就不得宣稱通過，只能給檢查清單。
- 機構尺寸區分「已知 / 估算 / 待量測」，不得只依圖片猜關鍵尺寸。
- 檔案存在不代表製造資料正確。

## 5. 禁止事項

- 不自動修改正式 EasyEDA / FreeCAD / OpenSCAD 設計。
- 不輸出或發布正式 Gerber、BOM、CPL、STL。
- 不登入 JLCPCB、不付款、不下單、不對外提交。
- 不建立付費雲端資源、不啟用未核准的 Provider。
- 不安裝未經老闆確認的 Skill / MCP Server。
- 不修改 skill、角色設定或工具腳本：`skills/`、`agents/`、`tools/scripts/`、本檔平時是唯讀（`tools/scripts/lock.sh`），維護時才由 Kiro / 老闆 `lock.sh unlock`，改完 `lock.sh`。
- 不在檔案、日誌、訊息、Git 寫出 API Key、token、密碼。
- Hermes 不以 root 執行；服務不對公網開放。

## 6. 程式層防護（不靠 Agent 自律）

| 防護 | 擋什麼 | 設定位置 |
|---|---|---|
| `HERMES_WRITE_SAFE_ROOT` | `write_file` / `patch` 只能寫自己角色的 drafts、`logs/`、`GATES.md`、`DECISIONS.md` 與 Hermes 狀態子目錄；不能寫別人的目錄、`SOUL.md`、`config.yaml`、`/tmp` | 各 profile `.env`，由 `gen_agents.py roots` / `apply` 產生 |
| `approvals.deny` | terminal 的 chmod / chown / lock.sh、碰 skills / agents、寫入 tools/scripts、非官方 EasyEDA / JLCPCB / LCSC API、`/tmp`、`git commit` / `git push`（2026-12-08 起；PM 曾用老闆名義 commit。`gate_approve.py` 的批准 commit 不受影響。老闆在 hermes chat 用 `!git commit` 也會被擋，請改在一般終端機 commit） | 各 profile `config.yaml` |
| `approvals.deny`（只有 PM） | 2026-12-11 起，PM 的 terminal 不得碰 `01_research`、`02_schematic`、`03_pcb`、`04_mechanical`、`05_firmware`、`07_manufacturing`（PM 曾用 terminal 跑 Python 自己產生原理圖檔，write_file 沙箱擋不到 terminal）。PM 仍可用 read_file 讀這些目錄；設計工作一律分派給負責的 Agent。 | orgarch `config.yaml`（`gen_agents.py` 的 `PM_ROLE_DIR_DENY`） |
| `skills.write_approval` | Agent 用 skill_manage 寫 skill 一律暫存 | 各 profile `config.yaml` |
| `lock.sh` | skills / agents / tools/scripts / 本檔唯讀 | 檔案權限 |
| EasyEDA MCP `trust: full` ＋ `easyeda-guard` 外掛 | 每次呼叫先檢查：唯讀與畫圖放行；匯出製造檔、刪除、檔案系統、連網、`mode`/`config` 擋下；`stop`、專案目錄外的檔案要老闆批准（always 依規則記住）；全部記錄在 `logs/easyeda_calls.jsonl`。2026-12-08 起取代 `trust: untrusted`（每次都問、記不住 always） | orgarch-rd、orgarch-product `config.yaml` 與 `plugins/easyeda-guard`（由 `gen_agents.py apply` 自動連結啟用） |

**新增專案後**要執行 `gen_agents.py roots` 並重啟 5 個 gateway，Agent 才能寫入新專案。

已知缺口：terminal 用 `echo … > 檔案` 這類 shell 重導向寫檔，不受 `HERMES_WRITE_SAFE_ROOT` 限制（只部分被 deny 擋）。

## 7. 指令審核（approvals）

- 5 個 profile 皆 `approvals.mode: manual`：Agent 執行 shell / 程式前跳出按鈕。
- 審核按鈕一律選「允許一次」，看過內容再按（2026-12-03 起撤回「本 session 允許」：session 允許後 execute_code 不再詢問，曾被用來繞過 deny）；300 秒未回應自動拒絕。
- 非互動 CLI 無人可批准 → 限制工具 `-t file,skills`。
