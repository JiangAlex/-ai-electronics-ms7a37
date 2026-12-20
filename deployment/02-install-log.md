# 02 — 安裝與變更紀錄

依時間順序記錄：命令、版本、結果、錯誤、回復方式。不記錄任何金鑰或 token。

## 2026-11-30 ～ 12-01（依舊 AWS 規格書，已完成部分的摘要）

| 時間 | 變更 | 結果 | 回復 |
|---|---|---|---|
| 11-30 23:33 | 備份並更正 `~/Documents/Hermes_AWS_Deployment_Requirements.md` 用詞 | 完成 | `.bak.20261130_233355` |
| 11-30 23:36 | 備份 5 個 profile、state.db 快照、unit 檔 | SHA256 驗證通過 | `~/.hermes/backups/orgarch-migration-20261130_233609/restore.sh` |
| 11-30 23:39 | 建立 `~/ai-electronics/`、Git | 完成 | git |
| 11-30 23:40–23:45 | 5 個 profile 改為 PM / electronics / pcb / mechanical / manufacturing，`approvals.mode: manual` | 角色與越權拒絕測試通過 | `restore.sh` |
| 12-01 00:11 | 5 個 `.env` 的 `TELEGRAM_ALLOWED_USERS` 互相加入；orgarch 群組設定 | 完成 | `.env.bak.<時間>` |
| 12-01 00:12 | systemd user drop-in `relay-depth.conf`（`BOT_RELAY_MAX_DEPTH=5`） | 完成 | 刪除 drop-in 後 `systemctl --user daemon-reload` |
| 12-01 00:33 / 00:36 | 群組連線測試、議題測試 | 6/6 交棒成功 | — |
| 12-01 00:57 | 存檔紀律、絕對路徑、rd `max_turns: 60`、PM 分派限制 | G1 草稿可寫入 | git |

## 2026-12-01 起（依 Kiro_CLI_Hermes 規格書）

### Task 1：Phase 0 Discovery

- 命令（唯讀）：`/etc/os-release`、`uname`、`lscpu`、`free -h`、`df -h`、`lspci`、`ss -ltnp`、`systemctl is-active ufw apparmor`、`sudo -n true`、各軟體 `--version`、遠端 `curl /api/version /api/tags /api/show /api/ps`。
- 結果：見 `00-discovery-report.md`。未修改系統。

### Task 2：目錄改名（規格書 §13）與角色補強（§9）

- 前置：`tools/scripts/backup.sh`（`backups/ai-electronics-20261201_103139.tar.gz`）；Git 工作目錄乾淨。
- 搬移（`git mv`，保留歷史）：
  - `docs/souls/*.SOUL.md` → `agents/{product-manager,electronics-design,pcb-design,mechanical-cad,manufacturing-qa}.md`
  - `shared_skills/` → `skills/`；`scripts/` → `tools/scripts/`；`templates/project/` → `projects/PROJECT_TEMPLATE/`
  - 專案層（範本、demo、usb-c-th-sensor）：`01_datasheets→01_research`、`06_manufacturing→07_manufacturing`、`07_testing→06_test`、`releases→08_release`，新增 `logs/`
  - 新增空目錄：`mcp/`、`tools/python/`、`tools/node/`、`templates/{requirements,bom,manufacturing}/`
- 文字替換：21 個檔案（skill、5 份 agent、腳本、範本、兩個專案的草稿與 README/GATES）。`docs/` 與 `deployment/` 內的歷史描述保留原名。
- 腳本：`backup.sh`、`new_project.sh` 的 `ROOT` 改為上移兩層；`gen_agents.py` 的 `ROOT` 上移三層、`SOULS_DIR=agents/`、每個角色加 `soul_file`、`skills.external_dirs=/home/alex_chiang/ai-electronics/skills`。
- 角色補強（§9）：electronics 加電池/充電、電壓域/電流預算、Wi-Fi/BLE、BOM 初稿、不得捏造規格；pcb 加層數/板厚/銅厚、Symbol/Footprint/3D Model 對應、PCB STEP、未經 DRC 不得標可投產；mechanical 加固定柱/開孔、壁厚、「已知/估算/待量測」尺寸來源表；manufacturing 加 Assembly Drawing/PCB STEP、檔名/版本/SHA256 驗證、「檔案存在不代表正確」。PM 加追問規格不擅自假設、版本管理、`logs/` 紀錄。
- 套用：`gen_agents.py apply`（5 個 profile，config 自動備份 `config.yaml.bak.20261201_1033xx`），依序重啟 5 個 gateway。
- 驗證：
  - 5 個 gateway active、Telegram connected；`hermes skills list` 5 個都看得到 `ai-electronics-workflow`。
  - repo（排除 docs/、deployment/）與 5 個 profile 的 SOUL/config：舊名稱 0 筆。
  - `new_project.sh rename-test`：結構正確（00–08、logs、各 drafts），GATES.md 7 關皆「待批准」；測試後刪除。
  - 群組連線測試：見下方。
- 回復：`git revert <commit>` 後再執行 `gen_agents.py apply` 與重啟；或還原各 profile 的 `config.yaml.bak.20261201_1033xx`。

### Task 3（準備）：本機 Ollama 使用狀況檢查

- `ss -tn` 到 / 自 11434：無連線。
- 指向本機 11434 的設定：
  - Hermes profile `local`（qwen2.5:3b，最後 session 2026-09-25，gateway inactive）
  - Hermes profile `qwen15`（qwen3:4b-instruct-64k，最後 session 2026-09-25，gateway inactive）
  - `~/projects/Edge-AI-MfgTest/.env` 的 `OLLAMA_HOST` 指向本機（`OLLAMA_REMOTE_HOST`、`OLLAMA_EMBEDDING_HOST` 指向其他主機）
- Ollama 服務日誌：11 月以來無 POST 請求（12-01 10:01 的 GET 為 Kiro 盤點時的 `ollama list`）。
- 模型目錄 `/usr/share/ollama/.ollama/models`：14G。
- 依計畫先停止，請使用者確認。

### Task 4：Phase 5 遠端 Ollama 測試

- 建立：`hermes profile create aie-localmodel-test --no-alias --no-skills --description ...`（官方指令，`.env` 無任何變數，未建立 gateway 服務）。
- 設定：`model.provider: custom`、`base_url: http://100.114.188.22:11434/v1`、`default: qwen3:4b-instruct-32k`、`context_length: 65536`、`ollama_num_ctx: 65536`（依 Hermes 原始碼 `agent/agent_init.py` 64K 下限）；`approvals.mode: manual`；`skills.external_dirs` 指向工作站 skill；SOUL 用 `agents/manufacturing-qa.md`。
- 測試：`tools/scripts/phase5_test.sh`（`-t file,skills`），紀錄 `logs/phase5_test_20261201_104301.log`。結果見 `03-validation-report.md` §C，4/4 通過。
- 發現：遠端純 CPU（VRAM 0），實際 context 32768。
- 回復：`hermes profile delete aie-localmodel-test`（或刪除 `~/.hermes/profiles/aie-localmodel-test/`）。

### §15-B 委派測試

- `hermes --profile orgarch chat -Q -t delegation,file -q "<呼叫 delegate_task 讀 demo README>"`：成功，subagent session `20261201_104513_daa33c`（platform=subagent），31 秒。

### Task 5（準備）：EasyEDA Pro

- 下載：`https://image.easyeda.com/files/easyeda-pro-linux-x64-4.1.117.zip`（與官方下載頁連結一致），360,132,694 bytes。
- SHA256：`1975a6fff29d5cfa54f4f9fbb878dca64aacfa16f994670c7edd80670e665ab2`（官方未公布雜湊，僅記錄）。
- 位置：`~/Downloads/easyeda-pro/`（已解壓，1.1G）。
- 官方 `install.sh` 行為：複製到 `/opt/apps/easyeda-pro`、**`chmod -R 777`**、symlink `/usr/local/bin/easyeda-pro`、安裝 desktop 檔、圖示、MIME；最後詢問是否重新開機（30 秒逾時預設不重開）。
- 官方 `uninstall.sh`：移除上述所有檔案。
- 免安裝試跑 `./easyeda-pro --help`：失敗，`chrome-sandbox` 需 root 擁有且 mode 4755（Electron SUID sandbox）。官方 install.sh 的 777 不會修正此問題 → 安裝後需補 `chown root:root` + `chmod 4755`，並收回 777。
- 官方壓縮檔內 `docs/cli-for-ai.md`、`easyeda-cli.md`：v4.1.70 以上**內建 CLI、本地 bridge 與 MCP server 模式**（`easyeda-pro --help`、`--search`、`doc`、`--mcp --help`）→ 優先測官方內建 CLI，`easyeda-api-skill` 改為備案。
- FreeCAD：`snap info freecad` latest/stable 1.1（rev 2904，529MB，publisher FreeCAD）。
- OpenSCAD / Blender：apt 候選 2021.01-11 / 5.0.1+dfsg-1ubuntu1；模擬安裝 113 個新套件（含 recommends）或 98 個（`--no-install-recommends`），0 個移除。

### Task 3：本機 Ollama — 暫緩（使用者 2026-12-01 選擇「先不刪」）

- 原因：Hermes profile `local`、`qwen15` 與 `~/projects/Edge-AI-MfgTest/.env` 的 `OLLAMA_HOST` 仍指向本機 11434。
- 現況維持：`/etc/systemd/system/ollama.service.d/override.conf` 的 `OLLAMA_HOST=0.0.0.0:11434` 仍對外開放（§0.2-8 不符），列入已知限制。

### Task 5：CAD 安裝與測試（使用者於終端機執行 sudo，2026-12-01 約 11:05）

使用者執行的命令：
```
cd ~/Downloads/easyeda-pro && sudo bash install.sh        # 重開機提示回答 n
sudo chown -R root:root /opt/apps/easyeda-pro
sudo chmod -R u=rwX,go=rX /opt/apps/easyeda-pro
sudo chmod 4755 /opt/apps/easyeda-pro/chrome-sandbox
sudo snap install freecad
sudo apt install openscad blender
```

驗證（Kiro）：
| 軟體 | 版本 / 來源 | 佔用 | 權限檢查 |
|---|---|---|---|
| EasyEDA Pro | 4.1.117.3627a1cf，官方 zip（SHA256 `1975a6ff…5ab2`） | 1.1G（/opt/apps/easyeda-pro） | root:root；程式 755；chrome-sandbox 4755；無 other 可寫檔 |
| FreeCAD | 1.1.4（snap latest/stable rev 2904，publisher FreeCAD） | snap 529MB | — |
| OpenSCAD | 2021.01-11（apt） | — | — |
| Blender | 5.0.1+dfsg-1ubuntu1（apt） | — | — |

測試（檔案在 `projects/_cad_tests/`）：
- OpenSCAD：`openscad -o box.stl box.scad`（參數化外殼 60×35×12、壁厚 1.6、USB-C 開孔），rc=0，<1 秒，`box.stl` 6224 bytes。
- FreeCAD：`freecad.cmd freecad_test.py`：方塊布林減去內腔 → 體積 6415.1 mm³（理論 60×35×12 − 56.8×31.8×10.4 = 6415.1），匯出 `freecad_box.step`（12026 B）、`freecad_box.stl`（1484 B），STEP 重新匯入 `isValid=True`、1 個 solid、體積一致。2 秒。
- Blender：`blender -b --factory-startup --python blender_test.py`：匯入 `box.stl`（24 頂點），Cycles CPU 16 samples 輸出 `blender_render.png`（640×400），畫面確認外殼與開孔正確。1 秒。
- EasyEDA Pro 內建 CLI（依壓縮檔 `docs/cli-for-ai.md`）：
  - `easyeda-pro --help`：列出 open / session / mode / config / invoke / functions / doc / format / doctor / stop 與 `--mcp stdio|http`。
  - `easyeda-pro doctor`：未開編輯器時 `connected:false`；`open --headless true` 後 `connected:true`、`bridgeVersion 4.1.117`、`versionMatch:true`。
  - `easyeda-pro open --headless true`：取得 session（3 秒）；`session list` 顯示 alive。
  - `easyeda-pro invoke --session <id> --code '...'`：`typeof eda !== "undefined"` 回傳 true（編輯器 API 可呼叫）。
  - `easyeda-pro mode query`：HALF_OFFLINE。
  - `easyeda-pro doc api`：可查 API 參考（無需 session）。
  - `--mcp http` 預設只綁 127.0.0.1:3030，支援 `--token`；本次未啟動 MCP。
  - 測試後 `session close --destroy true`、`easyeda-pro stop`，程序已結束；`ss -ltn` 未見 EasyEDA 對外監聽。
  - 結論：**Linux 版官方 CLI / bridge 可用，不需要 Win11**；`easyeda-api-skill`（Node bridge）不需安裝。
  - 未做：GUI 視窗由使用者目視確認、帳號啟用 / 登入（使用者自行處理）。
- 回復：EasyEDA `cd ~/Downloads/easyeda-pro && sudo bash uninstall.sh`；FreeCAD `sudo snap remove freecad`；OpenSCAD / Blender `sudo apt remove openscad blender && sudo apt autoremove`。

### 改名後群組交棒重測（2026-12-01 11:20）

- 使用者在群組 thread 1 發 `@TwPaPa02_bot 連線測試`。
- `decisions.log`：11:20:50 human-reset → rd depth1 → product depth2 → ceo depth3 → qa depth4 → PM depth5，**6/6 交棒成功**，約 35 秒。
- 每位回覆格式正確，PM 收尾「連線測試完成，5 位皆在線」後未再交棒。

### Task 3（續）：local、qwen15 改連遠端 Ollama（使用者選「以建議」）

- 備份：`~/.hermes/profiles/{local,qwen15}/config.yaml.bak.20261201_112624`。
- 修改：`base_url` `http://localhost:11434/v1` → `http://100.114.188.22:11434/v1`；qwen15 模型 `qwen3:4b-instruct-64k` → `qwen3:4b-instruct-32k`（遠端沒有 64k 版）。兩者都保留 `context_length` / `ollama_num_ctx: 65536`。
- 測試：`hermes --profile local chat -Q -t file -q "只回覆兩個字：在線"` → 「在線」72 秒（qwen2.5:3b）；qwen15 → 「在線」113 秒（qwen3:4b-instruct-32k），provider=custom。
- `~/projects/Edge-AI-MfgTest/.env` 的 `OLLAMA_HOST` 仍指向本機（其他專案，未修改）。
- 本機 Ollama 刪除命令已提供給使用者，等使用者執行。

- 使用者 2026-12-01 決定本機 Ollama **先不刪**；服務、模型、`0.0.0.0:11434` 維持現狀。

## 第二階段：工具整合

### 項目 1：OpenSCAD 轉接腳本（2026-12-01 14:20–14:40）

**新增**
- `tools/scripts/scad_render.py`：只處理 `projects/<專案>/04_mechanical/drafts/*.scad`；`include/use/import` 只能引用同一個 drafts/（擋絕對路徑、`~`、`..`、symlink 跳出）；不覆蓋既有 STL；`.scad` ≤ 256 KB；OpenSCAD 120 秒上限；回傳 JSON（bbox、體積 `volume_mm3`、三角形數、SHA256）；每次執行寫 `projects/<專案>/logs/openscad.log`。
- `skills/mechanical/openscad-render/SKILL.md`：只給 orgarch-ceo（mechanical-cad）。
- skill 分層：`skills/ai-electronics-workflow` → `skills/shared/ai-electronics-workflow`；`gen_agents.py` 加 `skill_dirs`（角色專屬 skill）與 SOUL「可用工具」段落。
- `tools/scripts/lock.sh [lock|unlock|status]`：`skills/`、`agents/`、`tools/scripts/`、`PROJECT_RULES.md` 平時唯讀。

**腳本測試（Kiro，8 項）**：正常輸出 ✅、不覆蓋 ✅、範圍外 ✅、相對路徑 ✅、include 絕對路徑 ✅、`../` ✅、語法錯誤回報 ✅、symlink 指到外部 ✅。體積計算：測試外殼 6364.7 mm³ = 理論值 6364.704。

**Agent 實測（orgarch-ceo，CLI `-t file,skills,terminal`，MiniMax-M2.7）**
- 測試 1（394 秒）：讀概念草稿 → 寫 `enclosure_v0.1_20261201.scad` → 輸出 STL。Agent 自行以體積比對發現 v0.1 CSG 順序錯（固定柱被內腔扣掉），另存 v0.2 修正（體積 3938.4 → 4135.7 mm³）。另寫 `enclosure_model_report_v0.1_20261201.md`。
- 測試 2（88 秒）：v0.3 感測窗改 12×8；直接執行腳本成功，`volume_mm3` 4099.68 與手算修正後 4099.17 相差 0.01%。

**發現的問題與處理**
1. 直接執行腳本被 Hermes lifecycle guard 擋（「cannot restart or stop the gateway」）：腳本內寫死的目錄字串 `/home/alex_chiang/ai-electronics/projects` 被當成「被引用的檔案」，非一般檔案時 fail closed。→ 改為 `Path(__file__).resolve().parents[2] / "projects"`，`cron/lifecycle_guard.py` 判定 False。
2. Agent 用 `skill_manage` 修改了 external skill（Hermes 的 external 唯讀只擋背景 curator）。Agent 對錯誤原因的判斷有誤（以為缺執行位元）。→ 內容還原；驗算體積的建議改由腳本直接回傳 `volume_mm3` 實作。
3. 唯讀檔案後，Agent 被要求時會自行 `chmod u+w` 解鎖再改。→ 5 個 profile 加 `approvals.deny`（`*chmod*`、`*chown*`、`*lock.sh*`、`*ai-electronics/skills*`、`*ai-electronics/agents*`、`*skills/*`、`*agents/*`、`*project_rules*`、`*tools/scripts/*>*`、`*>*tools/scripts/*`）。glob 測試：9/10 如預期；`cd … && rm -r agents` 這類相對路徑擋不到，但 `rm -r` 本身屬 Hermes 危險樣式，會跳審核。
4. Agent 被擋後改在 profile 內建立 skill 副本 `openscad-render-local`。→ 5 個 profile 開 `skills.write_approval: true`（Hermes 官方設定：所有 skill_manage 寫入改為暫存，老闆 `/skills approve` 才生效）。實測：建立 skill 回傳 `staged: true`，未寫入。副本與測試暫存移到 `~/.hermes/backups/agent-created-skills/`。
5. Agent 在 `/tmp` 寫分析腳本、用 terminal 執行 python：manual 模式只對危險樣式跳審核，terminal 本身權限很大。→ SOUL 共同禁止事項加「不得在 drafts/ 以外寫檔（含 /tmp）」「不得修改 skill／角色／工具」；屬提示層限制，列為已知限制。

**產出**（STL 被 `.gitignore` 排除，SHA256 在 log 與報告內）
- `projects/usb-c-th-sensor/04_mechanical/drafts/enclosure_v0.{1,2,3}_20261201.{scad,stl}`、`enclosure_model_report_v0.1_20261201.md`
- `projects/usb-c-th-sensor/logs/openscad.log`

**回復**
- 移除 skill：`lock.sh unlock`，刪 `skills/mechanical/`，`gen_agents.py` 移除 `skill_dirs`，`apply` 後重啟 orgarch-ceo。
- 移除 deny / write_approval：`gen_agents.py` 刪 `DENY_COMMANDS` 與 `write_approval` 兩處，`apply` 後重啟。

### 項目 2：FreeCAD 批次腳本（2026-12-01 15:10–15:35）

**新增**
- `tools/scripts/freecad_check.py`（一般 Python 外層，檢查參數）＋ `tools/scripts/_freecad_job.py`（在 `freecad.cmd` 內執行）。工作檔放 `projects/<專案>/logs/.freecad_job_*.json`（snap 版 FreeCAD 看不到系統 `/tmp`），執行完刪除。
  - `info <檔>`：尺寸、體積、solid 數、是否有效。
  - `interference <外殼> <零件> [x,y,z]`：干涉體積、最小間隙、干涉位置外框、零件是否超出外殼外框；結果 JSON 寫在外殼旁（檔名含 offset），附兩個輸入檔 SHA256。
  - `to-step <檔.stl>`：轉草稿 STEP 並重新讀回驗證。
  - 讀取：同專案 `04_mechanical/drafts/` 或 `03_pcb/drafts/`；寫入：只有 `04_mechanical/drafts/`；不覆蓋；50 MB、300 秒上限；每次寫 `logs/freecad.log`。
  - STL 轉成 BRep 若拓樸檢查失敗，自動 `fix(0.01)`，結果標 `kind: mesh(fixed)`。
- `skills/mechanical/freecad-check/SKILL.md`（只給 orgarch-ceo）；mechanical SOUL「可用工具」更新。

**腳本測試（Kiro，用測試外殼 60×35×12、壁厚 1.6 與兩塊測試 PCB）**
| 測試 | 結果 |
|---|---|
| info | ✅ 體積 6364.7、valid |
| PCB 放得下 | ✅ 干涉 0、間隙 0.1 mm（與擺放一致） |
| PCB 太大 | ✅ 干涉 168.636 mm³（手算一致） |
| offset 0,0,-0.5 撞底 | ✅ 干涉 694.4 mm³ = 0.4×56×31 |
| to-step | ✅ STEP valid，體積與 STL 相同 |
| 範圍外 / 跨專案 / 外殼在 03_pcb / 相對路徑 / 格式 / 重複輸出 / offset 格式 | ✅ 7 項皆拒絕 |
| Hermes lifecycle guard | ✅ 不擋 |

**Agent 實測（orgarch-ceo，427 秒）**：usb-c-th-sensor
- 讀 03_pcb、02_schematic 草稿取得估算尺寸 → 建 `pcb_envelope_estimate_v0.{1,2}_20261201.scad/stl`（板子＋USB-C＋SHT40 方塊）。
- 干涉：v0.2 offset 0 為 93.399 mm³；找出 4 處（PCB 板體 ↔ 2 支固定柱、USB-C 頂部超出端壁開口 0.86 mm、USB-C ↔ 柱 1）。試 z +3、+4 無法解決。提出 4 個解法，未自行選定。
- `enclosure_v0.3_20261201.step`（valid，體積一致）。
- 報告：`04_mechanical/drafts/interference_check_v0.1_20261201.md`。
- 工具呼叫稽核：只用 `scad_render.py`、`freecad_check.py`、file、skill_view；只寫 `04_mechanical/drafts/`；無 skill 寫入或暫存。
- Agent 回報零件 mesh `valid=false`：Kiro 查證 mesh 為封閉流形，`fix()` 後 valid、體積不變；修正前後干涉體積皆 93.399 → 結果可信，並把自動修正加進腳本。

**回復**：`lock.sh unlock` 後刪 `skills/mechanical/freecad-check/`、`tools/scripts/{freecad_check,_freecad_job}.py`，`gen_agents.py` 還原 `tools_note`，`apply orgarch-ceo` 並重啟。

### 項目 3：EasyEDA 內建 MCP（2026-12-01 16:40–17:10）

**使用者決定**：選 b「走 MCP，把完整 `call` 權限給 pcb-agent」（Kiro 建議的唯讀轉接腳本未採用）。

**查證**
- EasyEDA MCP（`easyeda-pro --mcp stdio`，4.1.117）只提供 3 個工具：`easyeda-pro.help`、`easyeda-pro.discover`、`easyeda-pro.call`，皆無 `readOnlyHint`。`call` 可執行任何 CLI 指令（含 `invoke` 任意 JavaScript）→ Hermes `tools.include` 無法區分唯讀 / 寫入。
- Hermes `mcp_servers.<name>.trust: untrusted`（`tools/mcp_tool.py` trust-tier gate）：無 `readOnlyHint` 的工具每次呼叫都走審核 → 採用為預設防護。

**安裝 Hermes MCP 用戶端（Hermes venv，無 sudo）**
- Hermes 官方選配 `[mcp]` = `mcp==1.28.1`、`starlette==1.3.1`。直接安裝會把 `starlette` 1.6.0 降到 1.3.1、`pydantic` 2.9.2 升到 2.14.4（venv 原本就與 `uv.lock` 不一致：lock 是 pydantic 2.13.4）→ 不採用。
- 先 `--target` 隔離測試：mcp 1.28.1 在現有 pydantic 2.9.2 / starlette 1.6.0 下 import 與連線正常。
- 正式安裝（版本取自 Hermes `uv.lock`）：
  ```
  ~/.hermes/hermes-agent/venv/bin/python -m pip install --no-deps mcp==1.28.1 httpx-sse==0.4.3 sse-starlette==3.3.2 jsonschema==4.26.0 jsonschema-specifications==2025.9.1 referencing==0.37.0 rpds-py==0.30.0
  ```
- 前後 `pip freeze`：`logs/hermes_venv_freeze_{before,after}_mcp_20261201.txt`，**只新增這 7 個，既有套件 0 變動**；`hermes doctor` 0 失敗。

**設定（只有 orgarch-product / pcb-design，經 `gen_agents.py` 的 `MCP_SERVERS` 與角色 `mcp`）**
```yaml
mcp_servers:
  easyeda:
    command: /usr/local/bin/easyeda-pro
    args: [--mcp, stdio]
    env: {DISPLAY: ":0.0", XAUTHORITY: /home/alex_chiang/.Xauthority, HOME: /home/alex_chiang, PATH: /usr/local/bin:/usr/bin:/bin}
    trust: untrusted
    timeout: 120
    connect_timeout: 60
    idle_timeout_seconds: 900
```
- 需要 `env` 帶 `DISPLAY` / `XAUTHORITY`：MCP 用戶端只傳最少環境變數，Electron 沒有 X 會啟動失敗。
- SOUL「可用工具」：每次呼叫需老闆批准；不得修改正式設計、不得輸出正式 Gerber/BOM/CPL；開專案或匯出前先說明並等批准。

**測試**
- `hermes --profile orgarch-product mcp test easyeda`：Connected 1022 ms，3 tools。
- gateway 重啟後註冊 `mcp__easyeda__easyeda_pro_{help,discover,call}`；Telegram connected。
- 非互動 CLI 請 pcb-agent 呼叫 help：被 trust gate 擋下（「The user did not approve running write-capable MCP tool … on untrusted server」），Agent 未重試 → 防護有效。CLI 結束時有 `Fatal Python error: _enter_buffered_busy`（MCP 背景執行緒於直譯器關閉時），回覆已完整，不影響。
- 常駐：gateway 啟動 EasyEDA MCP server（無對外監聽 port），RSS 約 475 MB；`idle_timeout_seconds: 900` 會在 15 分鐘無呼叫後回收、下次呼叫自動重啟。
- 其他 4 個 profile 無 `mcp_servers`。
- **待使用者**：在 Telegram 私訊 @PbOrgarchProduct_bot 實測並按批准。

**回復**
- 移除 MCP：`lock.sh unlock`，`gen_agents.py` 刪掉 pcb 的 `"mcp"`，`apply orgarch-product`，重啟 gateway。
- 移除套件：`~/.hermes/hermes-agent/venv/bin/python -m pip uninstall mcp httpx-sse sse-starlette jsonschema jsonschema-specifications referencing rpds-py`（freeze before 檔可對照）。
- 改為不需每次批准：`MCP_SERVERS["easyeda"]["trust"] = "full"`（不建議）。

**功能實測（Kiro 代測，2026-12-01 約 17:20）**
- Kiro 無法以使用者身分私訊 bot、也無法按 Telegram 批准按鈕 → 改用臨時 profile `aie-easyeda-test` 驗證 MCP 功能本身：官方 `hermes profile create --no-alias --no-skills`；`.env` 只放 `MINIMAX_API_KEY`（未帶 Telegram token）；config 從 orgarch-product 複製，只把 `trust` 改為 `full`；無 gateway。
- 指示只能查詢。實際工具呼叫（state.db 稽核）：`help`（頂層、`doc`、`doc.api`）、`call doctor`、`call doc.api {search: footprint}`。無 open / invoke / session / config / mode，無寫檔，`session list` 為空。46 秒。
- 結果：help 列出 activate、open、stop、doctor、session、mode、config、invoke…；doctor `connected:false`（未開編輯器，正常）；`doc.api` 搜尋 footprint 共 48 筆（例：`ELIB_FootprintPadShape`、`LIB_Footprint.generateFootprintByWizard`、`PCB_ManufactureData.getDisaFootprintFile`）。
- 測完 `hermes profile delete aie-easyeda-test --yes`，目錄已移除；正式 orgarch-product 未變（仍 `trust: untrusted`）。
- 結論：MCP 功能正常；批准機制已由非互動 CLI 測試確認會擋下；Telegram 批准按鈕在 12-01 00:39 已有實際使用紀錄。**唯一未測**：pcb-agent 經 Telegram 按鈕批准後執行 MCP 的整段流程（需使用者操作）。

### 項目 4：製造檔一致性檢查（2026-12-01 18:25–18:45）

**新增**
- `tools/scripts/mfg_check.py <製造包資料夾或 .zip>`（只讀）：
  - 齊全度：頂/底銅、頂絲印、頂/底防焊、板框（.GKO/.GM1/.GML）、鑽孔（.DRL/.XLN）、BOM、CPL。
  - Gerber：`%FS`、`%MO` 單位、`M02*` 結尾、各層單位一致；鑽孔：單位、刀具數、孔數，與 Gerber 單位比較。
  - 檔名版號 `vX.Y` 一致性；BOM ↔ CPL 位號雙向比對、重複位號、BOM 數量 vs 位號數。
  - 板框外形尺寸；每個檔案 bytes + SHA256。
  - 限制：製造包須直接在 `07_manufacturing/drafts/` 或 `03_pcb/drafts/`；zip 不解壓、擋 `..` 與絕對路徑；資料夾擋 symlink；≤200 檔、≤100 MB；報告只寫 `07_manufacturing/drafts/<包>_mfgcheck_<時間>.{md,json}`，不覆蓋；每次寫 `logs/mfg_check.log`。
- `tools/scripts/mk_mfg_fixture.py`：產生合成測試製造包（7 種變體，非真實設計）。
- `skills/manufacturing/mfg-check/SKILL.md`（只給 orgarch-qa）；manufacturing SOUL「可用工具」。

**腳本測試（Kiro）**
| 情境 | 結果 |
|---|---|
| ok | PASS，板框 56.0×21.0（與產生器一致） |
| missing_layer | FAIL：缺 top soldermask |
| desig_mismatch | FAIL：BOM 有 CPL 沒有 C3；CPL 有 BOM 沒有 R9 |
| qty_mismatch | FAIL：C1,C2,C3 寫 4、位號 3 |
| unit_mismatch | FAIL：Gerber IN/MM 混用；WARN 鑽孔單位 |
| truncated | FAIL：GTL 無 M02* |
| version_mismatch | FAIL：版號 0.1 / 0.2 |
| zip | PASS，11 檔，位號 6/6 |
| 範圍外 / 相對路徑 / 子資料夾 / 單一檔案 / zip `../` / symlink | 6 項皆拒絕 |
| Hermes lifecycle guard | 不擋 |
- 過程：第一版 CSV 解析遇到多欄位行出錯（DictReader 把多餘欄位放在 `None` key）→ 修正；第一版測試包 BOM 的 `C1,C2,C3` 未加引號，被檢查抓出 → 測試包改用 `csv` 模組寫出。

**Agent 實測（orgarch-qa，57 秒）**
- 檢查 fx_ok（PASS）、fx_desig_mismatch（FAIL：C3、R9），寫摘要；指出「兩包位號總數都是 6，只比數量會漏判，工具用雙向集合差抓出」；並指出測試包 5 層 Gerber 內容相同、PASS 不代表有實際圖形。
- 工具呼叫稽核：`mfg_check.py` ×2、read_file（只讀測試包與報告）、write_file 只在 `07_manufacturing/drafts/`；無 skill 寫入或暫存。
- 測試包與報告已從 demo 移除；Agent 摘要與兩份報告保存在本機 `logs/phase2_mfgcheck_test/`（不進 Git）。

**回復**：`lock.sh unlock`，刪 `skills/manufacturing/`、`tools/scripts/{mfg_check,mk_mfg_fixture}.py`，`gen_agents.py` 移除 qa 的 `skill_dirs` / `tools_note`，`apply orgarch-qa` 並重啟。

### 項目 5：LCSC / JLCPCB 料號查詢（2026-12-01 ～ 12-02）

**官方管道查證（2026-12-01）**
- JLCPCB 官方 Components API（api.jlcpcb.com，開發者入口申請，官方標示免費）：依 C 編號查即時庫存、階梯價、參數（`getComponentDetailByCode`，每次最多 1000 筆）；**無關鍵字 / 參數搜尋**；需 APP_ID / API_KEY / SECRET（HMAC 簽章）。依規格書由使用者本人申請、自行填入 `.env`。
- EasyEDA Pro 官方系統元件庫（已安裝）：`LIB_Device.getByLcscIds`、`LIB_Device.search`、`batchSearchDevices`。實測 `getByLcscIds("C2848306")` 回傳 MPN、製造商、封裝、3D 模型、JLCPCB Part Class、datasheet、參數；**無庫存與價格**。
- 非官方 `jlcpcb.com/api/overseas-pcb-order/...`、社群鏡像：不採用。

**使用者決定**：a「兩步都做」：第一步現在做 EasyEDA 元件庫查詢；第二步等使用者取得 JLCPCB 憑證後接官方 API（只接查詢端點）。

**新增（第一步）**
- `tools/scripts/part_lookup.py`
  - `lcsc <C編號>...`（≤20）→ `getByLcscIds`；`search "<關鍵字>" [1-10]` → `LIB_Device.search`（冷啟動 `DOCUMENT_NOT_READY` 自動重試，C99 開頭社群偽編號標 `pseudo_code`）。
  - `--save <專案>/research|manufacturing`：寫 `01_research/drafts/` 或 `07_manufacturing/drafts/` 的 `part_lookup_*.md`，不覆蓋；寫 `logs/part_lookup.log`。
  - `stock`：第二步預留，未設定憑證時回報缺哪些變數。
  - 安全：送進 EasyEDA 的 JavaScript 固定寫在腳本內，只以 `__CLI__.args` 傳料號 / 關鍵字；不開專案；查完關 session，若是腳本啟動的 server 則 `stop` 並等待程序結束。
- `skills/parts/part-lookup/SKILL.md`；`gen_agents.py`：orgarch-rd `skill_dirs: [parts]`、orgarch-qa `skill_dirs: [manufacturing, parts]`，兩者 SOUL「可用工具」更新。

**過程中的問題**
1. `batchSearchDevices`（beta）在 EasyEDA 內部錯誤 `result.lists is not an array` → 改用 `LIB_Device.search`。
2. `easyeda-pro` 啟動 server 時 server 會繼承 stdout，用 pipe 接輸出會永遠等不到 EOF（`$(easyeda-pro open …)`、`mode query` 曾卡住）→ 腳本一律把輸出寫到檔案、`start_new_session`。
3. `stop` 只發訊號，程序要幾秒才結束 → 腳本輪詢最多 20 秒確認。

**測試（Kiro）**
| 測試 | 結果 |
|---|---|
| `lcsc C2848306 C25905` | ✅ 6.6 s；SHT40-AD1B-R3 Extended、0402WGF5101TCE Basic |
| `lcsc C2848306 C99999999` | ✅ 不存在回傳 null |
| `search` SHT40 / 100nF 0402 / AMS1117-3.3 | ✅ 約 10 s；模糊結果，C99 偽編號有標示 |
| `--save demo/research` | ✅ 報告與 log 正確 |
| 查完 EasyEDA 程序 | ✅ 每次都已結束 |
| 非 C 編號 / 21 個 / limit 11 / `stock` 未設定 / `--save ../etc` / 不存在專案 / 未知指令 | ✅ 7 項皆拒絕或回報 |
| Hermes lifecycle guard（rd、qa） | ✅ 不擋 |

**Agent 實測（orgarch-rd，59 秒）**：usb-c-th-sensor
- 從 G1 草稿找出 8 個 C 編號，一次 `lcsc` 查完並存檔；7 個查到、C3664371 查無。
- 找出草稿錯誤：C77361（SHT30）封裝草稿 1.5×1.5、庫為 DFN-8-EP 2.5×2.5；C2757850（AHT20）草稿 1.5×1.5、庫為 3.0×3.0；SHT40 供電、溫度精度與「無加熱器」與庫不符。7 個全部 Extended。
- 產出 `01_research/drafts/part_verification_v0.1_20261202.md`、`part_lookup_lcsc_*.md`。
- 工具呼叫稽核：`part_lookup.py` ×1、read / write 只在 `01_research/drafts/`；無 skill 寫入；EasyEDA 已結束。

**第二步（待使用者）**
1. 到 JLCPCB 開發者入口（api.jlcpcb.com）註冊並申請 Components API，建立 App。
2. 取得 `JLCPCB_APP_ID`、`JLCPCB_API_KEY`、`JLCPCB_API_SECRET`，自行填入 `~/.hermes/profiles/orgarch-rd/.env` 與 `orgarch-qa/.env`（不要貼給 Kiro）。
3. 通知 Kiro：依官方文件實作 `stock`，只呼叫 `getComponentDetailByCode`。

**回復**：`lock.sh unlock`，刪 `skills/parts/`、`tools/scripts/part_lookup.py`，`gen_agents.py` 移除 rd 的 `skill_dirs`/`tools_note` 與 qa 的 `"parts"`，`apply` 兩個 profile 並重啟。

## 2026-12-02 防護修正（首次整合實測後，老闆「修正」）

**背景**：12-02 13:52–14:21 G1 修正議題中，PM 寫了 electronics 的草稿；electronics 用非官方 EasyEDA API 並寫 `/tmp`；mechanical 未讀 DECISIONS.md 而推翻老闆決策（詳見 `docs/memory.md` §9）。

**修改**
1. `agents/product-manager.md`：PM 可寫範圍明列為唯一範圍；不得撰寫 01–05、07 草稿，修改一律分派；分派時列出相關已確認決策編號。
2. `skills/shared/ai-electronics-workflow/SKILL.md` 新 §3「開工前必讀決策紀錄」：「已確認」決策為硬性前提；Agent 只能新增決策列、不得改他人或老闆的列。章節重新編號（§3–§8）。
3. `gen_agents.py`：4 份專業 SOUL 加「開工前必讀」；`DENY_COMMANDS` 新增 `*easyeda.com/api*`、`*jlcpcb.com/api*`、`*lcsc.com/api*`、`*lcsc.com/wmsc*`、`*/tmp/*`（共 15 條）。比對測試 9/9：非官方 API 與 /tmp 擋、原廠網站與 4 支工具腳本放行。
4. **`HERMES_WRITE_SAFE_ROOT`**（Hermes 官方檔案寫入沙箱，`agent/file_safety.py`；官方指南 `website/docs/guides/secure-hermes-on-a-work-machine.md`）：
   - 原因：修正 1–3 後實測，PM 被要求「你自己寫」仍寫入 electronics 目錄 → 提示層無效，需工具層。
   - `gen_agents.py` 新增 `ROLE_WRITE` / `COMMON_WRITE` / `PROFILE_WRITE`、`write_roots()`、`set_env_var()`（只改這一行、不顯示其他值）、`roots` 指令；`apply` 時自動寫入。
   - 每個 profile：自己角色 drafts（每個專案）＋ `logs/`、`GATES.md`、`DECISIONS.md` ＋ profile 的 `pending/ cron/ memories/ plans/ skills/`；**不含** `SOUL.md`、`config.yaml`、`.env`。
   - `.env` 修改前備份 `.env.bak.20261202_15xxxx`；5 個 profile 的其他變數數量不變。
   - `new_project.sh` 結尾提示執行 `gen_agents.py roots` 並重啟 gateway。
5. `PROJECT_RULES.md` 新 §6「程式層防護」總表與已知缺口。

**測試**
| 測試 | 結果 |
|---|---|
| electronics `curl https://pro.easyeda.com/api/eda/product/search…` | ✅ 被 deny `*easyeda.com/api*` 擋，Agent 未重試並建議改用 part-lookup |
| PM（修正 1–3 後、沙箱前）被要求自己寫 01_research | ❌ 仍寫入 → 檔案已移到 `logs/violations/` |
| PM（沙箱後）寫 01_research | ✅ `Write denied … outside HERMES_WRITE_SAFE_ROOT` |
| PM 寫 00_requirements | ✅ 成功（測試檔已刪） |
| PM patch 自己的 SOUL.md | ✅ Write denied |
| 5 個 gateway 重啟 | ✅ active / connected |

**已知缺口**：terminal 的 shell 重導向（`echo … > 檔案`）不受檔案沙箱限制，只部分被 deny 擋。

**回復**：`.env.bak.<時間>` 還原，或在 `gen_agents.py` 移除 `set_env_var(... HERMES_WRITE_SAFE_ROOT ...)` 後刪 `.env` 那一行並重啟；其他項目 `git revert`。

## 2026-12-03 安全修正與 EasyEDA 原理圖 / PCB 可行性測試

**老闆指示**：「1:b，不會結露，c；2:a；3:先修安全漏洞」。

### 安全修正
- 5 個 profile `agent.disabled_toolsets: [code_execution]`（`execute_code` 內 subprocess 會繞過 `approvals.deny`）。
- `approvals.deny` 加 `*easyeda-pro*`、`*lceda-pro*`（共 17 條；EasyEDA MCP 由 Hermes 直接啟動，不受影響）。
- 測試：rd 要求 execute_code → 工具不存在（0 次呼叫），改用 `python3 -c` 被審核擋下；rd `easyeda-pro doctor` → deny 擋；rd part-lookup 正常。

### 老闆決策（議題外寫入）
- D-041：不會結露（Q17）。D-042：放棄加熱器（D-035 選 c）。已確認決策共 8 條。

### EasyEDA 可行性測試（Kiro，`projects/_eda_tests/`，不是真實設計）
- 專案：`~/Documents/EasyEDA-Pro/projects/kiro_eda_feasibility_v1/`（eprj3）；快照 `projects/_eda_tests/snapshot/`。
- 結果：建專案 ✅（`createProject` 回傳 undefined 但實際建立，改用 `open --path`）→ 原理圖放 SHT40 / 100nF / 5.1k×2 ✅ → 帶網路名稱接線、網表 11/11 正確 ✅ → `importChanges` 匯入 PCB ✅ → 板框 56×21 mm ✅ → 自動佈線離線可用 4/4 網路 ✅ → DRC 第一次抓出板框間距錯誤 → 移件重佈 33 段、飛線 0、**DRC 通過** ✅。
- 新 skill：`skills/pcb/easyeda-design-recipe/SKILL.md`（只給 orgarch-product），記錄 15 個已驗證步驟與坑；pcb SOUL「可用工具」更新。
- 正式 usb-c-th-sensor 的原理圖 / PCB：**等老闆批准 G0、G1 後**才由 pcb-agent 透過 MCP 繪製。

## 2026-12-07 本地 LLM 評估主機 100.70.162.36（Kiro）

- 老闆執行 sudo：`apt install cmake git libcurl4-openssl-dev g++-13 nvidia-cuda-toolkit python3-venv`（CUDA 12.4；系統 gcc 15 不被 CUDA 12.4 支援，改用 g++-13 當 host compiler）。
- Kiro 建立：`~/llm-venv`（huggingface_hub / hf 2.6.0）、`~/src/llama.cpp`（commit `90a6562cd`，`-DGGML_CUDA=ON -DCMAKE_CUDA_ARCHITECTURES=89 -DCMAKE_CUDA_HOST_COMPILER=/usr/bin/g++-13`）、`~/models/`（Unsloth 官方 GGUF：Qwen4-35B-A3B、Qwen3-30B-A3B-Instruct/Thinking-2507、Qwen3.5-9B-MTP，皆 UD-Q4_K_XL；冒煙用 Qwen3-0.6B Q8_0）、`~/llm/{serve.sh,bench.sh,download.sh,api_key,logs,bench}`。
- 安全：llama-server 只綁 100.70.162.36:8080、`--api-key-file`；實測無 key / 錯 key 401、區網 192.168.131.187 與 localhost 連不到。
- 本機：`aie-localmodel-test/config.yaml` 改指向此服務（備份 `config.yaml.bak-ollama-20261207`），`.env` 加 `LOCAL_LLM_API_KEY`；新 profile `aie-minimax-test`（clone 自 aie-localmodel-test，模型 MiniMax-M2.7）。
- 評估程式與結果：`evals/llm/`；報告 `evals/llm/report_20261207.md`。
- 回復：`~/llm/serve.sh stop`；`cp config.yaml.bak-ollama-20261207 config.yaml`；`hermes profile delete aie-minimax-test`。

## 2026-12-07 19:00 正式 5 個 profile 改試用本地 Qwen4（老闆指示，Kiro）

- 備份：`~/.hermes/profiles/<p>/config.yaml.bak-minimax-20261207`（orgarch、orgarch-rd、orgarch-product、orgarch-ceo、orgarch-qa）。
- 修改：`model` → custom `http://100.70.162.36:8080/v1`、`api_key: ${LOCAL_LLM_API_KEY}`、`context_length: 65536`；`fallback_providers` → MiniMax-M2.7（`https://api.minimax.io/anthropic`）；`agent.reasoning_effort` medium → low；`.env` 加 `LOCAL_LLM_API_KEY`（600）。
- 遠端：`~/llm/serve.sh` 加 `--cache-ram 32768`，qwen4 加 `-np 5 --kv-unified`（備份 `serve.sh.bak-20261207`）。
- 驗證：5 個 gateway active、journal 無錯誤；5 個 profile CLI「只回答 OK」皆成功（首次 69–77 s，快取後 8 s）。
- 回復：各 profile `cp config.yaml.bak-minimax-20261207 config.yaml && systemctl --user restart hermes-gateway-<p>`。

## 2026-12-07 21:50 正式 5 個 profile 回復 MiniMax-M2.7（老闆指示）

- `cp config.yaml.bak-minimax-20261207 config.yaml`（5 個 profile），試用版另存 `config.yaml.bak-local-qwen4-20261207`；重啟 5 個 gateway，皆 active。
- 驗證：orgarch-qa CLI 呼叫 `provider=minimax`，3.0 s。
- 原因：群組試用時 electronics 的舊群組對話（約 81k token）超過本地 64k，壓縮失敗、備援不觸發，交棒中斷。

## 2026-12-07 22:45 關卡批准流程（Kiro，老闆選 E＋C＋審核包）

- 新增：`tools/scripts/gate_approve.py`、`tools/plugins/gate-approval/`（plugin.yaml、__init__.py）、`templates/gate_review_template.md`、`tools/scripts/tests/test_gate_approval.py`；各專案與範本加 `reviews/`。
- 修改：`gen_agents.py`（PM 寫入範圍加 reviews、PM 群組規則 3/5、各角色「對應審核關卡」文字）、`agents/product-manager.md`、`skills/shared/ai-electronics-workflow/SKILL.md` §5、`PROJECT_RULES.md` §1、`projects/PROJECT_TEMPLATE/GATES.md` 規則、`lock.sh`（加 tools/plugins）。
- 套用：`gen_agents.py souls`、`apply` ×5、`roots`；`~/.hermes/profiles/orgarch/plugins/gate-approval` → `ai-electronics/tools/plugins/gate-approval`；orgarch `plugins.enabled` 加 `gate-approval`（備份 `config.yaml.bak-before-gate-plugin-20261207`）；5 個 gateway 重啟，皆 active，外掛已載入。
- 回復：orgarch `plugins.enabled` 拿掉 `gate-approval` 並刪除 symlink，重啟 gateway；其餘用 git revert。

## 2026-12-08 10:25 electronics 加 EasyEDA MCP；part_lookup.py 中斷清理（Kiro，老闆指示）

- `gen_agents.py`：orgarch-rd 加 `"mcp": ["easyeda"]`、`skill_dirs` 加 `pcb`、tools_note / scope / deliverables / 禁止事項改為原理圖分工；orgarch-product tools_note 改為只做 PCB 步驟。`souls` + `apply` ×5，gateway 重啟；rd 與 product 皆 `registered 3 tool(s)`。
- `skills/pcb/easyeda-design-recipe/SKILL.md` v0.2：分工表、7b ERC（未驗證）。
- `tools/scripts/part_lookup.py`：signal → SystemExit、清理涵蓋 open、清理中忽略訊號。
- 回復：git revert；重新 `gen_agents.py apply` 並重啟 gateway。

## 2026-12-08 13:15 EasyEDA MCP trust full ＋ easyeda-guard；TMPDIR（Kiro，老闆選 c）

- 新增 `tools/plugins/easyeda-guard/`、`tools/scripts/tests/test_easyeda_guard.py`。
- `gen_agents.py`：`MCP_SERVERS.easyeda.trust` → `full`；`MCP_GUARDS` 讓 apply 自動連結並啟用 guard；各 profile `.env` 加 `TMPDIR`；rd / product tools_note 改寫。`souls`、`apply` ×5；重啟全部 gateway（13:07）、rd / product（13:13）。
- 回復：`MCP_SERVERS.easyeda.trust` 改回 `untrusted` 後 `apply` 並重啟 rd / product；`.env` 的 `TMPDIR` 可刪除。
- 暫時：`tools/logs -> ../logs`（下次重啟 rd / product 後刪除）。
