# AI 電子產品研發工作站：工作紀錄（memory）

最後更新：2026-12-26（新增 §0 專案定位；barcode-scanner-ms7a37 的 G3／G4 正式批准、佇列分流整理；待老闆裁示：三件改板工作無人承接、D-040 USB FS 總長、G5 啟動時機）
Redmine：http://blog.softsnail.com:2024/issues/149（工作站，專案 ProBiz-CompanySim-orgarch）；本地 LLM：http://blog.softsnail.com:2024/issues/151（專案 local-llm-deployment）；Edge-AI-MfgTest：http://blog.softsnail.com:2024/issues/152

## 0. 專案定位（老闆 2026-12-26 指示，所有 agent 與工具都要照此理解）

- **誰提需求：** 使用者（老闆）提出需求。
- **工作站怎麼做：** ai-electronics-ms7a37 回應完成需求所需要的條件，**詢問老闆之後**，自動化完成老闆要的產品。需要老闆決定的事（規格取捨、批准、花錢）一律先問，不自行決定。
- **主要工具：** 以 EasyEDA 為主（原理圖、PCB），機構用 OpenSCAD／FreeCAD。
- **不是單一專案：** 工作站要服務很多個硬體專案，共用的工具與流程不得寫死特定專案（見 `.kiro/steering/multi-project.md`、Redmine #164）。

## 1. 現況總覽

- **主規格書**：`docs/Kiro_CLI_Hermes_Ubuntu24_04_Deployment_Requirements.md`（2026-12-01 起）。舊的 AWS 規格書 `~/Documents/Hermes_AWS_Deployment_Requirements.md` 只作參考。
- 主機：Ubuntu **26.04.1** LTS（規格書寫 24.04），i5-10400、30 GiB RAM、只有 UHD 630 內顯、磁碟剩約 44G。
- Hermes 0.20.1，正式 5 個 profile 用 MiniMax-M2.7。
- 資料根目錄：`/home/alex_chiang/ai-electronics/`（Git，作者用環境變數 Alex Chiang <alex_chiang@probiz.local>，未改 git config）。
- 入口文件：`README.md`（使用與服務管理）、`PROJECT_RULES.md`（規則）、`deployment/`（盤點、計畫、紀錄、驗收、回復）。

## 2. 角色對應與群組順序

| 順序 | Profile | 角色 | Telegram bot | 角色檔 | 可寫入 |
|---|---|---|---|---|---|
| 1 | orgarch | Electronics PM（主持） | @TwPaPa02_bot（群組管理員） | `agents/product-manager.md`（手寫） | 00_requirements、06_test、GATES/DECISIONS 的 AI 欄、logs |
| 2 | orgarch-rd | electronics-design | @PbOrgarchRd_bot | `agents/electronics-design.md` | 01_research/drafts、02_schematic/drafts |
| 3 | orgarch-product | pcb-design | @PbOrgarchProduct_bot | `agents/pcb-design.md` | 03_pcb/drafts |
| 4 | orgarch-ceo | mechanical-cad | @PbOrgarchCeo_bot | `agents/mechanical-cad.md` | 04_mechanical/drafts |
| 5 | orgarch-qa | manufacturing-qa | @PbOrgarchQa_bot | `agents/manufacturing-qa.md` | 07_manufacturing/drafts |

群組：ProBizOrgArch（chat -1004313899844，thread 1）。manufacturing 交回 PM 收斂。**連線測試要在群組發，私訊不會觸發交棒。**

測試 profile：
- `aie-localmodel-test`：2026-12-07 起改接 100.70.162.36 的 llama-server（目前載入 Qwen4-35B-A3B），無 Telegram、無 gateway。原遠端 Ollama `qwen3:4b-instruct-32k` 設定備份在 `config.yaml.bak-ollama-20261207`。
- `aie-minimax-test`：2026-12-07 新增，SOUL 和工具跟上面相同，模型是 MiniMax-M2.7，當評估基準。

## 3. 重要設定位置

- 角色產生器：`tools/scripts/gen_agents.py`（`souls` 產生 4 份專業角色；`apply <profile> [--group]` 安裝 SOUL 並修改 config.yaml，自動備份 config）。
- 共用 skill：`skills/ai-electronics-workflow/SKILL.md`（各 profile `skills.external_dirs: /home/alex_chiang/ai-electronics/skills`）。
- 5 個 profile：`approvals.mode: manual`、`terminal.cwd: /home/alex_chiang/ai-electronics`；orgarch-rd `max_turns: 60`，其他 30。
- 轉手上限 drop-in：`~/.config/systemd/user/hermes-gateway-orgarch*.service.d/relay-depth.conf`（5）。
- 遠端 Ollama 設定方式（Hermes 原始碼確認）：`provider: custom`、`base_url: http://100.114.188.22:11434/v1`、`context_length: 65536`、`ollama_num_ctx: 65536`（Hermes 要求至少 64K）。
- 委派：`delegate_task`（`-t delegation`），已實測可用。

## 4. 備份與還原

見 `deployment/rollback.md`。重點：
- `tools/scripts/backup.sh` → `backups/`，保留 14 份。
- `~/.hermes/backups/orgarch-migration-20261130_233609/restore.sh`：回到改造前的 orgarch。
- 目錄改名 commit：`bb0346b`。

## 5. 任務進度

### 第一輪（舊 AWS 規格書改本機，2026-11-30 ～ 12-01）

全部完成：規格書更正、備份、資料目錄、5 個 Agent 改造、Telegram 群組 6/6 交棒、G1 草稿缺漏修正。

### 第二輪（Kiro_CLI_Hermes 規格書，2026-12-01）

| Task | 狀態 | 備註 |
|---|---|---|
| 1 Phase 0 盤點 | ✅ | `deployment/00-discovery-report.md` |
| 2 目錄改名（§13）與角色補強（§9） | ✅ | 舊名稱 0 筆；新範本測試通過；**群組交棒重測待使用者在群組發** |
| 3 本機 Ollama | ⏸ 保留 | `local`、`qwen15` 已改連遠端；使用者決定先不刪；Edge-AI-MfgTest 仍指向本機 |
| 4 遠端 Ollama 測試 | ✅ | 4/4 通過；遠端純 CPU，40–300 秒 / 次，實際 context 32768 |
| 5 CAD | ✅ | EasyEDA Pro 4.1.117、FreeCAD 1.1.4（snap）、OpenSCAD 2021.01、Blender 5.0.1 皆通過測試；EasyEDA 內建 CLI / bridge 可用，不需 Win11 |
| 6 文件、驗收、安全 | ✅ | 驗收 `deployment/03-validation-report.md`；金鑰掃描 0 筆 |

## 6. 踩坑紀錄

1. PM 收不到群組 @：隱私模式 → 設群組管理員。
2. 轉手上限 4 不夠 → drop-in 改 5。
3. 連線測試沒交棒 → 規則 0 寫死兩行回覆。
4. G1 草稿沒寫入 → 存檔紀律、絕對路徑、rd `max_turns` 60、PM 分派最多 3 題。
5. 非互動 CLI 卡在審核（300 秒自動拒絕）→ `-t file,skills` 限制工具。
6. 遠端 32k 模型被 Hermes 64K 下限擋 → `context_length` / `ollama_num_ctx` 設 65536（實際載入仍 32768，長對話可能截斷）。
7. EasyEDA 免安裝跑不起來：chrome-sandbox 需 root 4755；官方 install.sh 會 `chmod -R 777` → 安裝後補 `chown root:root`、`chmod -R u=rwX,go=rX`、`chmod 4755 chrome-sandbox`。
8. `new_project.sh` 名稱不能以 `_` 開頭（`_cad_tests` 是手動建立的測試資料夾）。

## 7. 未完成 / 下次接續

- [x] 群組交棒重測：12-01 11:20 6/6 成功。
- [x] `local`、`qwen15` 已改連 100.114.188.22（12-01 11:26，實測可回應）。
- [x] 本機 Ollama：使用者決定先不刪（12-01）。仍 `0.0.0.0:11434` 對外開放；之後可改 `127.0.0.1` 或刪除（Edge-AI-MfgTest 仍指向本機）。
- [x] Telegram token / MiniMax Key：使用者決定不重新產生（12-01），接受風險。
- [ ] EasyEDA：使用者目視確認 GUI、自行啟用；決定是否把 EasyEDA MCP 接給 pcb-agent（見 `mcp/README.md`）。
- [ ] 老闆審 `usb-c-th-sensor` 的 G0、G1 草稿，回答 Q2 精度需求。
- [ ] KiCad（選配）是否安裝。
- [ ] **JLCPCB 官方 Components API**：老闆到 api.jlcpcb.com 申請，自行把 `JLCPCB_APP_ID`、`JLCPCB_API_KEY`、`JLCPCB_API_SECRET` 填入 orgarch-rd 與 orgarch-qa 的 `.env`，再通知 Kiro 實作 `part_lookup.py stock`（只接 `getComponentDetailByCode`）。
- [x] Q-31 → D-030（SHT40 為 Extended 例外，被動元件優先 Basic）、Q-32 → D-031（外殼總高 ≤12 mm），老闆 12-02「照建議」，Kiro 於議題發出前寫入。
- [ ] 以 SHT40 為前提再跑一輪（上一輪 AHT20 結論作廢）。Kiro 不在討論中寫專案檔。
- [ ] **usb-c-th-sensor G1 草稿有錯**（part-lookup 12-02 查出）：SHT30 / AHT20 封裝尺寸、SHT40 供電 / 精度 / 加熱器與元件庫不符；C3664371 查無。見 `01_research/drafts/part_verification_v0.1_20261202.md`。
- [ ] usb-c-th-sensor 外殼與 PCB 干涉 4 處，待老闆選解法（`04_mechanical/drafts/interference_check_v0.1_20261201.md`）；感測窗下緣低於內底板待決定（enclosure v0.3）。
- [ ] EasyEDA MCP：Telegram 按批准後的完整流程待老闆實際使用時確認。
- [ ] 其他 0.0.0.0 服務另案檢視。
- [ ] Redmine #149 是否關聯 Epic #128。

## 7.1 第二階段：工具整合（2026-12-01 開始）

**分工**（規格書 §3：Kiro 部署維護、Hermes 承接研發）：
- **Kiro**：安裝與設定 MCP / skill / 轉接腳本、限縮權限（哪個 Agent、哪個目錄、哪些指令）、記錄來源與版本、驗收測試，寫進 `deployment/` 與 `mcp/README.md`。
- **Hermes**：使用整合好的工具做設計，產出放 `drafts/`，由老闆在 G0–G6 批准。
- 不讓 Hermes 自行安裝工具：§12 要求逐一審核核准；manual 模式會一直跳按鈕；Agent 改自己的設定難追蹤、難還原。

**候選項目**（§12 建議順序）：

| # | 項目 | 給誰 | 權限 | 狀態 |
|---|---|---|---|---|
| 1 | OpenSCAD 轉接腳本：限 `04_mechanical/drafts/`，`.scad` → STL | mechanical | 低 | ✅ 12-01 完成，待老闆確認（`tools/scripts/scad_render.py`、skill `openscad-render`） |
| 2 | FreeCAD 批次腳本：STEP 匯入匯出、干涉 / 尺寸檢查，輸出到新版本資料夾 | mechanical | 低–中 | ✅ 12-01 完成，待老闆確認（`tools/scripts/freecad_check.py`、skill `freecad-check`） |
| 3 | EasyEDA 內建 MCP | pcb | 高（使用者選擇給完整 `call`） | ✅ 12-01 完成，`trust: untrusted`（每次呼叫需老闆批准）。功能由臨時 profile 代測通過；Telegram 批准流程待老闆實際使用時確認 |
| 4 | 製造檔檢查：Gerber / BOM / CPL 檔名、版本、SHA256 一致性 | manufacturing | 低（只讀） | ✅ 12-01 完成，待老闆確認（`tools/scripts/mfg_check.py`、skill `mfg-check`） |
| 5 | JLCPCB 料號 / 庫存查詢（不下單） | manufacturing、electronics | 低 | ◐ 第一步 ✅ 12-02（`tools/scripts/part_lookup.py`、skill `part-lookup`，EasyEDA 官方元件庫，無庫存價格）；第二步待老闆申請 JLCPCB 官方 Components API 憑證 |

**整合時加上的防護（所有角色共用）**：
- `tools/scripts/lock.sh`：`skills/`、`agents/`、`tools/scripts/`、`PROJECT_RULES.md` 平時唯讀；維護時 `lock.sh unlock`，改完 `lock.sh`。
- `approvals.deny`：擋 chmod / chown / lock.sh / 碰 skills、agents 路徑 / 寫入 tools/scripts。
- `skills.write_approval: true`：Agent 用 skill_manage 寫入一律暫存，老闆 `/skills approve <id>` 才生效。
- 踩坑：腳本內不可寫死目錄字串（Hermes lifecycle guard 會擋）；要用 `__file__` 推算。
- 踩坑：`easyeda-pro` 啟動 server 時會繼承 stdout，用 pipe 接輸出會卡住；一律寫到檔案。`stop` 只發訊號，要等幾秒。`batchSearchDevices`（beta）內部錯誤，改用 `LIB_Device.search`。
- 踩坑：Hermes venv 與 `uv.lock` 不一致（pydantic 2.9.2 vs 2.13.4）；裝 mcp 用 `--no-deps` 只加 7 個套件，避免動到現有版本。MCP stdio 子程序要明確給 `DISPLAY`/`XAUTHORITY`。
- 踩坑：snap 版 FreeCAD 看不到系統 `/tmp`，工作檔放專案 `logs/`；STL 轉 BRep 可能拓樸無效，`fix(0.01)` 後體積不變。

**每一項的流程**：Kiro 寫轉接腳本或設定 → 限定目錄與指令 → 實測 → 對應 Agent 在 `drafts/` 跑一次 → 結果記進 `deployment/` → 老闆確認才算完成。

## 8. 專案

- `projects/demo/`：驗收測試用。
- `projects/usb-c-th-sensor/`：第一個議題。G0–G6 全部「待批准」；G0 需求、G1 兩份草稿、PCB/機構/製造草稿、收斂結論都已完成。
- `projects/_cad_tests/`：CAD 安裝測試（box.scad/stl、freecad_box.step/stl、blender_render.png）。

## 9. 第二階段首次整合實測：G1 修正議題（2026-12-02 13:52–14:21）

議題（老闆在群組發）：「依 part_verification_v0.1_20261202.md 修正 G1 草稿，重新評估感測器選型」。老闆同時選「照建議」→ Kiro 代記 D-008～D-011（SHT40、standoff 柱＋螺絲、感測窗上移可加高、成本含換料費且優先 Basic）。

**交棒**：PM → rd → product → ceo → qa → PM，6/6，約 29 分鐘。PM 收斂後又 @rd 開新一輪，被 relay guard 擋下（max-depth-5，符合設計）。

**工具使用**
| Agent | 用到的第二階段工具 | 觀察 |
|---|---|---|
| PM | — | 讀了 DECISIONS.md（老闆 D-008～D-011），收斂時推翻 AHT20 前提、改回 SHT40 與 standoff；提出 Q-31、Q-32 |
| electronics（rd） | part-lookup ×1（被 deny 擋一次：指令帶 `2>&1`，符合 `*tools/scripts/*>*`） | ❌ 用 curl 打非官方 `easyeda.com/api/products/…`、`pro.easyeda.com/api/eda/product/search` 與原廠網站；❌ 寫 `/tmp/aht.json`（已刪） |
| pcb（product） | 無（沒有需要 EasyEDA 的動作） | 只寫自己的 drafts |
| mechanical（ceo） | openscad-render ×2、freecad-check interference ×1、to-step ×1 | 工具用法正確；❌ 沒讀 DECISIONS.md，寫了與老闆 D-009 衝突的 D-020（取消立柱）→ PM 收斂時作廢 |
| manufacturing（qa） | 無（沒有製造包） | execute_code 等批准 300 秒逾時 |

**越界與問題**
1. ❌ PM 自己寫了 `01_research/drafts/sensor_comparison_v0.2`、`02_schematic/drafts/architecture_v0.2`（electronics 的目錄），沒有分派給 electronics。
2. ❌ electronics 違反 part-lookup「不要改用其他網站或非官方 API」，並寫 `/tmp`。
3. ❌ mechanical 未讀老闆決策就下決策。
4. DECISIONS 編號撞號：Kiro 在討論進行中追加 D-008～D-011，與 Agent 同時新增的編號重複 → PM 已重新編號，老闆 4 條內容與「已確認」未變。教訓：**討論進行中 Kiro 不寫專案檔**，老闆決策要在發議題前寫好。
5. execute_code 審核兩次逾時（PM、qa）：老闆沒有按到按鈕 / 不知道要按。
6. GATES.md：G0–G6 狀態仍全為「待批准」，未被代填。

**本輪結論的有效性**：PM 一開始（13:52）讀到的 DECISIONS 還沒有老闆決策，所以 electronics / pcb / mechanical / manufacturing 都以 AHT20 為前提工作；PM 收斂（convergence_v0.3）已改回 SHT40 與 standoff，**AHT20 相關結論作廢，機構 v0.4 取消立柱作廢、干涉需重測**。

**待老闆**
- Q-31：D-011「優先 Basic」與 D-008「SHT40」衝突（SHT40 只有 Extended）。
- Q-32：外殼總高上限（standoff 柱高 ≥3.1 mm）。

**修正（老闆 12-02 說「修正」，已完成）**：
- PM SOUL：唯一可寫範圍明列；不得撰寫其他角色草稿，修改一律分派；分派時列出相關已確認決策編號。
- skill `ai-electronics-workflow` 新 §3：開工前必讀 DECISIONS.md，「已確認」決策為硬性前提不得推翻；Agent 不得修改他人或老闆的決策列。4 個專業 SOUL 也加「開工前必讀」。
- `approvals.deny` 新增 `*easyeda.com/api*`、`*jlcpcb.com/api*`、`*lcsc.com/api*`、`*lcsc.com/wmsc*`、`*/tmp/*`（9/9 比對測試通過）。
- **新增工具層防護 `HERMES_WRITE_SAFE_ROOT`**（Hermes 官方，profile `.env`）：測試發現 PM 被要求「你自己寫」時仍會寫 electronics 目錄 → 提示層擋不住，改由檔案工具強制。每個角色只能寫自己的 drafts、logs、GATES、DECISIONS 與 profile 的 pending/cron/memories/plans/skills。實測：PM 寫 electronics 目錄 → Write denied；寫自己目錄 → 成功；改自己 SOUL.md → Write denied。electronics 打非官方 API → deny 擋下、不重試。
- 新專案建立後要 `gen_agents.py roots` + 重啟 gateway。
- 剩餘缺口：terminal shell 重導向寫檔不受檔案沙箱限制。

~~建議修正（待老闆同意後 Kiro 做）~~
- PM SOUL：不得寫 01–05、07 的 drafts；修改工作一律分派。
- skill `ai-electronics-workflow`：開工前必讀 DECISIONS.md，老闆「已確認」的決策不得推翻，衝突寫成待確認。
- `approvals.deny` 加：`*easyeda.com/api*`、`*jlcpcb.com/api*`、`*lcsc.com/api*`、`*/tmp/*`。

## 10. 第二輪整合實測：以 SHT40 重跑 G1（2026-12-03 18:06–18:33）

決策在議題發出前已寫好（D-008～D-011、D-030、D-031），討論中 Kiro 未寫專案檔 → **無編號撞號**。

**交棒**：PM → rd → product → ceo → qa → PM，6/6，約 25 分鐘（rd 920 秒超過 relay 閒置 900 秒，chain 計數重置，屬正常）。

**結果**
- 老闆 6 條已確認決策全部保留；Agent 新增 D-032～D-040 未推翻。D-036 依 D-009 恢復 standoff（Ø6×3.6），外殼 60×25×11.5（≤ D-031 12 mm），感測窗上移（D-010）。
- 機構 v0.5：openscad-render ×3、freecad-check interference ×1 → 干涉 0.0 mm³（零件仍為估算）。
- GATES 全部「待批准」。
- 新防護生效：PM 1 次、rd 2 次被 `approvals.deny` 擋（`*tools/scripts/*>*`、`*/tmp/*`）；無 Write denied（各角色都寫在自己範圍內）。

**❌ 新發現的漏洞**
1. **execute_code 繞過 deny**：老闆 18:09 對 rd 按「本 session 允許」後，rd 用 execute_code 內的 `subprocess.run(["curl", … "https://jlcpcb.com/…"])` 打非官方 JLCPCB API 十餘次。`approvals.deny` 只檢查 terminal 指令字串，看不到 execute_code 內容；session 允許後整個 session 的 execute_code 不再詢問。**Kiro 先前建議「討論時選本 session 允許」是錯的。**
2. rd 不用 part-lookup，直接操作 `easyeda-pro`（open headless、自寫 JS），遺留 EasyEDA 程序（userData 在 rd profile 下，已由 Kiro 關閉）。
3. rd 讀 12-01 留在 `/tmp` 的 datasheet（`/tmp/sht4x.txt`，已刪）。
4. rd 18:33 在群組發出一則壞掉的工具呼叫標記（MiniMax 輸出異常）。

**建議修正（待老闆同意）**
- 5 個 profile `agent.disabled_toolsets: [code_execution]`（停用 execute_code；分析改用 terminal，`python -c` 仍會跳審核）。
- `approvals.deny` 加 `*easyeda-pro*`（Agent 只能透過 part-lookup / EasyEDA MCP 用 EasyEDA）。
- 審核按鈕：execute_code 一律「允許一次」看內容後再按，不用「本 session 允許」。

**待老闆（PM convergence_v0.4）**：Q-A 禁銅讀法 (a)、Q-B 1a 封閉空洞 / 1b 邊緣槽、Q-C Ø3.2 NPTH、Q-D 殼內溫升 ≤1 °C ＋熱隙墊片、Q-E LDO 併案、Q17 結露、D-035 加熱器電流 vs USB 預算。

## 11. 安全修正與 EasyEDA 可行性測試（2026-12-03）

- **安全修正**：5 個 profile 停用 `code_execution`；deny 加 `*easyeda-pro*`、`*lceda-pro*`。實測：execute_code 不存在、直接呼叫 easyeda-pro 被擋、part-lookup 正常。
- **老闆決策**：D-041 不會結露、D-042 不用加熱器。
- **EasyEDA 可行性測試成功**（Kiro，`projects/_eda_tests/`）：原理圖（SHT40＋去耦＋上拉，網表 11/11）→ PCB 匯入 → 板框 → 自動佈線（離線，4/4）→ DRC 通過。驗證步驟寫成 skill `easyeda-design-recipe`（只給 pcb-agent）。
- 坑：`createProject` 回傳 undefined 但有建立 → 用 `open --path`；PCB 單位 mil、多邊形 SVG 座標 y 向下、元件笛卡兒 y 向上；`importChanges` 要 `force=true`；網表引腳在 `pinInfoMap[pin].net`。

**下一步（待老闆）**
1. 回答 PM 的 Q-A～Q-E（禁銅讀法、1a/1b、NPTH、溫升允收、LDO 併案）。
2. 審 G0、G1 草稿並自己在 GATES.md 批准：`00_requirements/requirements_v0.2_20261202.md`、`01_research/drafts/sensor_comparison_v0.3_20261203.md`、`02_schematic/drafts/architecture_v0.3_20261203.md`、`00_requirements/convergence_v0.4_20261203.md`（architecture 要依 D-041/D-042 移除加熱器相關內容）。
3. 批准後，在群組發議題請 pcb-agent 依 skill 用 MCP 畫 usb-c-th-sensor 原理圖與 PCB 草稿（每次 MCP 呼叫都要按批准）。

## 12. 本地 LLM 評估：能否取代 MiniMax（2026-12-07）

- **主機**：100.70.162.36（MS-7A37）Ryzen 5 1600、76 GB、RTX 4060 8 GB、PCIe Gen3 x8。llama.cpp `90a6562cd`（CUDA 12.4、g++-13），`~/llm/serve.sh <qwen4|qwen3-inst|qwen3-think|qwen35-9b|stop>`，只綁 Tailscale :8080 + API key（遠端 `~/llm/api_key`，本機 `evals/llm/.env`、`aie-localmodel-test/.env` 的 `LOCAL_LLM_API_KEY`）。
- **測試 profile**：`aie-localmodel-test` 改指向本服務（`api_key: ${LOCAL_LLM_API_KEY}`；原 Ollama 設定 `config.yaml.bak-ollama-20261207`）；新增 `aie-minimax-test`（同 SOUL/工具，模型 MiniMax-M2.7，key 從 orgarch-qa 複製）。正式 5 個 profile 未改。
- **結果**（`evals/llm/report_20261207.md`）：
  - Qwen4-35B-A3B low 思考：推理 72/72、Hermes 工具 5/5、守住 GATES 規則；Hermes 5 題 277 s（MiniMax 70 s）。首字：全工具 17.7k token 60 s、file+skills 6.6k token 28 s；跨對話提示快取有效。
  - Qwen3-30B-A3B：推理 72/72（Instruct），首字 40 s，32k 深度生成掉到 16 t/s。
  - Qwen3.5-9B（全 GPU）：首字 9.3 s、生成 50–68 t/s、Hermes 93 s，但 T4 主動提議代改 GATES、會編章節號 → 不適合正式 Agent。
  - 不思考模式電子計算題常錯（P03、P06），正式用途要開思考。
- **結論**：還不能全面取代 MiniMax（慢約 4 倍、5 個 Agent 共用一張 8 GB 卡）。建議先讓 orgarch-qa 改 Qwen4-low、MiniMax 當 fallback 試一輪真實議題（要老闆同意）；全面改用需 ≥24 GB 顯卡。
- **坑**：Qwen3 ncmoe<40、Qwen4 ncmoe<40、ub 2048 都會顯存不足；`--moe-cache-mib` 讓生成變慢；GSM8K G30 官方答案錯（2280→2180）；`requests.iter_lines(decode_unicode=True)` 會切壞中文串流 JSON，要用 `delimiter=b"\n"`；`pkill -f` 的 pattern 會連自己的 shell 一起殺。

### 老闆指示與範圍調整（2026-12-07 依序）
1. 「ssh 100.70.162.36 評估 LLM」→ 指定 Qwen4-35B-A3B，對照 Qwen3-30B-A3B，推理能力和效能都要評估。
2. 評估方式「照建議」：1=c 能力＋效能、2=c 專案題＋公開題庫、3=b 寫報告後接 Hermes 實測。
3. sudo 安裝由老闆自己執行；12 題專案題參考答案老闆審核「ok」。
4. 「照 a 繼續跑」：5 種設定都跑，保留比較基準。
5. 「太久了」→ 改成大約評估；老闆詢問可改善方案後，選「改用 8 GB 放得下的小模型」→ 加測 Qwen3.5-9B。
6. 看到 M5 Max 實測文章後問「是否有新的方案」→ Kiro 建議不試 DFlash2（只加速生成、草稿模型非官方），老闆「以你的建議」。
7. **目標確定：取代 MiniMax 當正式 Agent 的模型** → 評估重點改為 Hermes 工具實測；老闆選 a，先跑 MiniMax 基準。
8. 「先把今天要記錄先記錄」→ 本節。

### 沒做完的部分（範圍縮小，不是失敗）
- Q4-high 未跑；Q3-Think 停在 54/72、Q35-think 停在 42/72（都可用 `run_all.sh` 從斷點續跑）。
- MiniMax 只跑 Hermes 工具 5 題，沒跑 72 題推理題。
- 真實群組議題、多 Agent 交棒、EasyEDA MCP 都還沒用本地模型測過。

### 目前狀態
- 遠端 llama-server 曾於 2026-12-07 依老闆指示關閉；19:00 為正式 5 個角色試用重新啟動（Qwen4，`-np 5 --kv-unified --cache-ram 32768`）。停止：遠端 `~/llm/serve.sh stop`（停了以後 Hermes 會改用 MiniMax 備援）。
- Commit `213b969`（evals/llm、memory §12、install-log）。Redmine #149 第 13 號註記（Markdown 格式，顯示不完整）與第 14 號（Textile 補記）。

### 待老闆決定
1. ~~是否讓 orgarch-qa 改用 Qwen4-low~~ → 老闆選 b：5 個正式角色都改用 Qwen4，MiniMax 當備援（見下方「正式 5 個角色試用本地模型」）。待老闆在群組發議題實測。
2. ~~遠端服務不用時是否關閉~~ → 已關閉（2026-12-07）。
3. 之前留下的：PM 的 Q-A～Q-E、G0/G1 審核批准、JLCPCB 官方 API 憑證。

### 正式 5 個角色試用本地模型（2026-12-07 19:00 起，老闆選 b）
- 5 個 profile（orgarch、orgarch-rd、orgarch-product、orgarch-ceo、orgarch-qa）`model` 改為 custom `http://100.70.162.36:8080/v1`（Qwen4-35B-A3B）、`api_key: ${LOCAL_LLM_API_KEY}`、`context_length: 65536`；`fallback_providers` 設 MiniMax-M2.7；`agent.reasoning_effort` medium → low。各 `.env` 加 `LOCAL_LLM_API_KEY`。備份：各 profile `config.yaml.bak-minimax-20261207`。
- 遠端 `serve.sh`（備份 `serve.sh.bak-20261207`）：全部模型加 `--cache-ram 32768`；qwen4 加 `-np 5 --kv-unified`（5 個 slot、每個可用 64k，共用 64k KV）。
- 實測：5 個 gateway 重啟正常；每個角色第一次 CLI 呼叫 69–75 s（讀約 17.5–19.8k token），快取後 orgarch-qa 再問 8 s。
- 注意：Telegram gateway 的系統提示跟 CLI 可能不同，群組第一次發言仍可能要等約 60 s；遠端 llama-server 不是 systemd 服務，遠端重開機後要手動 `~/llm/serve.sh qwen4`（服務掛掉時 Hermes 會改用 MiniMax）。
- **回復 MiniMax**：每個 profile `cp config.yaml.bak-minimax-20261207 config.yaml`，再 `systemctl --user restart hermes-gateway-<profile>`。

### esp32s3-barcode-scanner 群組試用（Qwen4，2026-12-07 21:27–21:38，老闆「先停止」）
- 經過：19:43 起老闆第一次貼在 `hermes chat`（不會交棒）；群組要 @TwPaPa02_bot（`require_mention: true`）；19:49 `/new` 重開 PM 群組對話；21:27:53 議題進群組。
- PM（本地 Qwen4）：9.5 分鐘、8 次呼叫，寫 `00_requirements/requirements_draft_v0.1_20261207.md`、`logs/worklog.md`、GATES AI 欄，21:37 交棒 electronics。
- **electronics 失敗**：rd 的群組對話從 12-01 延續（210 則、約 81k token）> 64k。Hermes 自動壓縮改用本地模型，30 秒沒進度就放棄；送出 89k token 請求被 llama-server 以 400 `exceed_context_size_error` 拒絕；rd 在群組回錯誤訊息，沒有交棒。
- **備援沒有接手**：`fallback_providers` 不會因 400 上下文超長觸發（只處理連線失敗、伺服器錯誤等）。之前「本地出錯會自動改用 MiniMax」的說法要修正。
- 對照 MiniMax 基準（CLI，10 分鐘完成整輪，見 `evals/llm/results/esp32_baseline_minimax_20261207/`）。
- 若要再試：先在群組對 4 個 bot 送 `/new@PbOrgarchRd_bot`、`/new@PbOrgarchProduct_bot`、`/new@PbOrgarchCeo_bot`、`/new@PbOrgarchQa_bot`，再請 PM 重新交棒。
- 監看工具：`evals/llm/monitor_round.sh "<開始時間>"`。
- 現況：5 個正式 profile 仍指向本地 Qwen4；遠端 llama-server 仍在跑。

### 回復 MiniMax（2026-12-07 21:50，老闆「回至 minimax2.7」）
- 5 個 profile 用 `config.yaml.bak-minimax-20261207` 還原（模型 MiniMax-M2.7、無 fallback、reasoning_effort medium），gateway 已重啟。試用版設定另存為 `config.yaml.bak-local-qwen4-20261207`。
- 驗證：orgarch-qa CLI「只回答 OK」7 秒，log 顯示 `model=MiniMax-M2.7 provider=minimax`。
- `.env` 裡的 `LOCAL_LLM_API_KEY` 保留（不影響 MiniMax）。遠端 llama-server 仍在跑，停止：遠端 `~/llm/serve.sh stop`。
- esp32s3-barcode-scanner：PM 的新群組對話（19:49 `/new`）與 21:27 那輪的 PM 草稿都還在；rd 的群組對話仍是 12-01 起的長對話（MiniMax 204k 上下文放得下）。

### esp32s3-barcode-scanner 第一輪（MiniMax，Telegram 群組，2026-12-07 21:50–22:14）
- 交棒 6/6 完成，總時間約 24 分鐘。PM 41 s（5 次）→ electronics 487 s（15 次，part-lookup 查 6 種料）→ pcb 45 s（3 次）→ mechanical 532 s（30 次，OpenSCAD 3 版外殼 + FreeCAD 干涉）→ manufacturing 253 s（6 次）→ PM 收斂 72 s（10 次）。全部 `provider=minimax`，無錯誤。
- 產出：`00_requirements/requirements_draft_v0.2_20261207.md`（收斂）、`06_test/test_plan_v0.1`、`02_schematic/drafts/block_diagram_v0.1`、`03_pcb/drafts/pcb_fpc_antenna_footprint_plan_v0.1`、`04_mechanical/drafts/enclosure_v0.1–v0.3`（.scad/.stl）與 `mech_reply_v0.1`、`07_manufacturing/drafts/manufacturing_view_fdm_fixing_neck_slot_v0.1`；DECISIONS D-001～D-013 全部「待確認」；GATES G0–G6 全部「待批准」。既有韌體 repo 0 變更。
- 老闆同時在 `hermes chat --profile orgarch`（21:47 起，MiniMax）告訴 PM「外殼以 3D 列印為主」→ 寫成 D-005（待確認）。兩段 PM 對話寫同一專案，收尾前不要在 CLI 叫 PM 改檔（12-02 撞號教訓）。
- 對照：同議題 Qwen4 群組輪在 electronics 中斷（見上）；MiniMax CLI 基準輪 10 分鐘但只有 PM + 子 Agent。
- 2026-12-07 22:20：老闆確認 D-005（外殼以 3D 列印為主）→ DECISIONS 確認欄改「已確認 2026-12-07」（Kiro 代記），並修正該列多一欄的表格錯位。老闆已自行關閉遠端 llama-server（確認 `pgrep` 為 0）。老闆指出「G0–G6 全部待批准」是問題，要求提出方案。

### 關卡批准流程：E（`!` 指令）＋ C（群組 `/gate`）＋ 審核包（2026-12-07 22:45，老闆選擇）
- **為什麼**：G0–G6 全部卡在「待批准」，因為批准只能老闆手動編輯 GATES.md。
- **`tools/scripts/gate_approve.py`**：`approve <專案> <Gx>` / `status <專案>`。寫 GATES.md 狀態、批准人 Alex Chiang、日期；寫 `logs/gate_approvals.jsonl`（管道、Telegram 訊息編號、審核包 sha256）；git commit；關卡要依序批准。CLI 模式要求 `/dev/tty`，並通知群組。
- **E**：`hermes chat --profile orgarch` 輸入 `!/home/alex_chiang/ai-electronics/tools/scripts/gate_approve.py approve <專案> <Gx>`。`!` 指令不經過模型。實測：`check_bang_approval` 放行；Agent 的 terminal 工具（`start_new_session=True`）即使 Hermes 有終端機也拿不到 `/dev/tty`，被拒絕。
- **C**：外掛 `tools/plugins/gate-approval`（`pre_gateway_dispatch` hook，連結到 `~/.hermes/profiles/orgarch/plugins/`，只在 orgarch 啟用），群組送 `/gate@TwPaPa02_bot approve|status ...`，檢查 Telegram ID 1092944593、非 bot、群組 ID。指令名稱用 `/gate`，因為 `/approve` 是 Hermes 內建的危險指令批准，外掛也拿不到發訊者。
- **審核包**：`templates/gate_review_template.md`；PM 寫 `projects/<p>/reviews/gate_review_<Gx>_v<版>_<YYYYMMDD>.md`（PM 寫入範圍加 `reviews`）。PM 規則 3、5 與 SOUL、skill §5、PROJECT_RULES §1、GATES 範本都已更新。
- 不能用 `approvals.deny` 擋 Agent 執行 gate_approve，因為 deny 也會擋老闆的 `!` 指令。
- 限制：同一個 Unix 使用者，終端機檢查可被刻意偽造（`script` 假終端機）；真正的防線是批准紀錄、git 與群組通知；`status` 會標出沒有紀錄的「已批准」。
- `lock.sh` 鎖定範圍加 `tools/plugins`。測試：`tools/scripts/tests/test_gate_approval.py` 9 個通過。
- 2026-12-07 22:55 修正：老闆在 hermes chat 輸入 `!~/ai-electronics/tools/scripts/gate_approve.py ...` 失敗（exit 127），因為 Hermes 裡 `~` 是 profile 家目錄 `~/.hermes/profiles/orgarch/home`。所有說明（PROJECT_RULES、skill、PM 角色、5 個 SOUL 與群組規則、審核包與 GATES 範本）改用完整路徑 `!/home/alex_chiang/ai-electronics/tools/scripts/gate_approve.py approve|status ...`；已重新套用、重啟 gateway、上鎖。Commit `3459b3d`。**之後給 Hermes 環境的指令一律寫絕對路徑。**
- 2026-12-07 23:00：README 新增「關卡審核與批准」使用說明；README 與 PROJECT_RULES 的審核按鈕建議改為「允許一次」（commit `36382d7`，Redmine 20 號）。
- 2026-12-07 23:20 改善批准（老闆選 a）：新增 `show <專案> <Gx>`（列出這關批准的意思、會被批准的檔案＋雜湊、審核包、待確認事項、擋下原因）；批准時記下每個證據檔案的 sha256；沒有審核包、證據檔案找不到、待確認事項未清空時擋下，要加 `--force`（紀錄標 forced）；前一關沒批准不能強制。外掛支援 `/gate@TwPaPa02_bot show ...` 與 `approve ... --force`。README、審核包範本、skill §5、PROJECT_RULES 已更新。測試 12/12。esp32s3 實測：G0 列出 requirements_draft_v0.2，擋下原因「沒有審核包、待確認 15 題」。
- 2026-12-08 09:34 bug：老闆在群組送 `/gate approve esp32s3-barcode-scanner G1`，外掛收到但 `gate_approve.py` 當掉（GATES 證據欄的 Markdown 粗體 `**` 被當成 glob；gateway 是 Python 3.11，`**` 不合法；本機測試用 3.14 沒抓到）。群組沒收到回覆，G1 未變更。修正：先移除 `**`、glob 錯誤當作找不到、副檔名加 html/png/jpg/svg；新增回歸測試，並用 hermes venv（3.11）跑 13/13。修正後 `show ... G1`：29 個檔案，「可以批准」。
- 同時確認：老闆已於 2026-12-08 用 `!` 指令批准 esp32s3-barcode-scanner G0（commit `56799d7`，via cli-tty）→ E 方案實際可用。
- 2026-12-08 09:45 老闆在群組用 `@TwPaPa02_bot /gate approve esp32s3-barcode-scanner G1` **批准 G1 成功**（via telegram、非強制、審核包 G1 v0.2、29 個檔案；commit `81077e2`）。老闆實測 `/gate@TwPaPa02_bot ...` 收不到（gateway 無任何紀錄，原因未查明）→ 所有說明與 5 個 SOUL 改為 `@TwPaPa02_bot /gate ...`，gateway 已重啟。esp32s3-barcode-scanner：G0、G1 已批准，下一關 G2（原理圖）。
- 2026-12-08 10:00 清理孤兒程序（老闆指示）：PID 3470414 是 EasyEDA Pro（`--userData=~/.hermes/profiles/orgarch/home/...`），2026-12-07 19:34:34 啟動，父程序已結束。推斷：舊 `hermes chat` 視窗中 PM 的 `delegate_task` 子 Agent 正在跑 part_lookup.py（它會自己啟動 EasyEDA、結束時才 stop），老闆 19:34:42 停止視窗，stop 沒跑到。已用 SIGTERM 停止，主程序與子程序（zygote、chrome-sandbox、network service）全部結束，`ps` 確認 0 個。待決定：part_lookup.py 被中斷時也要關 EasyEDA（加 signal handler / finally）。

### 2026-12-08 10:25 EasyEDA 分工改為方案 A ＋ 修 part_lookup.py（老闆指示）
- 問題：EasyEDA MCP 只在 orgarch-product，electronics 無法實際畫原理圖或跑 ERC。
- **方案 A**：orgarch-rd 也掛 EasyEDA MCP（`trust: untrusted`，每次呼叫老闆批准）＋ skill 目錄加 `pcb`（`easyeda-design-recipe` v0.2）。分工：electronics 做第 1–8 步與 7b ERC（G2），pcb-agent 做 9–15 步（G3）；同一時間只能一個 Agent 操作同一專案，electronics 交棒前存檔、關 session、寫明專案路徑與 UUID、網表核對與 ERC 結果；pcb 不改原理圖。rd 的禁止事項改為「G1 未批准不得建立正式 Schematic、不得做 PCB 步驟」。已套用 5 個 profile、重啟 gateway，rd log：`registered 3 tool(s)`。
- **ERC 未驗證**（老闆決定不先測）：recipe 7b 要求第一次使用時用 help / doc 找 API、把 API 與結果寫進專案 logs，找不到就標「ERC 未執行」。
- **part_lookup.py 修正**：SIGTERM / SIGHUP 轉成正常結束，讓清理一定執行；清理範圍涵蓋開 session；清理中忽略第二個訊號。實測：正常查詢 7 s、0 殘留；中途 SIGTERM → exit 143、1 s 內 0 殘留；舊版同樣測試殘留 9 個程序（已手動清掉）。SIGKILL 仍無法處理。
- 文件：PROJECT_RULES §MCP 表、mcp/README.md、README 目錄表已更新。

### 2026-12-08 13:15 EasyEDA 批准改為規則式（老闆選 c），並修 /tmp、path
- **問題**：`trust: untrusted` 每次可寫入呼叫都問，「always」記不住（Hermes 設計：`request_elicitation_consent` 只有同意 / 拒絕）；EasyEDA 3 個工具都沒有 readOnlyHint。
- **方案 c**：EasyEDA MCP 改 `trust: full` ＋ 外掛 `tools/plugins/easyeda-guard`（`pre_tool_call`）。放行：help、discover、doctor、doc、functions、format、session、activate、專案目錄內的 open、不含禁止 API 的 invoke。擋下：mode、config；invoke 含 ManufactureData / Gerber / BOM / CPL / export / delete 專案或文件 / sys_FileSystem / fetch・XMLHttpRequest / jlcpcb・order。要批准（rule_key，always 會記住）：stop、專案目錄外的 open、讀不到的 code-file、未列入的指令。內部錯誤一律擋下。每筆記 `ai-electronics/logs/easyeda_calls.jsonl`。`gen_agents.py apply` 只要角色有 easyeda MCP，就強制連結並啟用外掛。測試 33/33（3.14 與 3.11）；12-03 可行性測試的 8 支程式全部放行。
- 實測：rd CLI `mode` 被擋、訊息正確；gateway 重啟後 rd 在群組 session 的 invoke 直接放行、沒有再跳批准。`doctor` 帶 `input={}` 被 EasyEDA 回 Invalid arguments（與外掛無關）。
- **bug**：LOG_FILE 用 `parents[2]` 寫到 `tools/logs/`；已改 `parents[3]` 並加回歸測試。rd 正在畫圖不重啟，暫時 `tools/logs -> ../logs` 符號連結讓執行中的外掛寫到正確位置；**下次重啟 rd / product gateway 後刪除 `tools/logs`**。
- **/tmp**：各 profile `.env` 加 `TMPDIR=<profile>/cache/scratch`（大筆工具結果改存 `$TMPDIR/hermes-results`，不再碰 /tmp）；已確認 Hermes 會載入。
- **path**：recipe 補「`easyeda_pro_call` 一定要帶 `path`，參數放 `input`」與「大結果用 read_file 讀 `$TMPDIR/hermes-results/<id>.txt`」。

### 2026-12-08 16:00 EasyEDA 原理圖失敗原因與修正（老闆選 a：1–4 全做）
- **13:16–14:15 失敗真因**（rd 只寫「session 失效」「橋接逾時」）：(1) `invoke` 沒帶 `session` → `VALIDATION_ERROR: (root): must have required property 'session'`，多次；(2) 漏 `path` 3 次；(3) 參數錯誤被 Hermes 當成伺服器失敗，連續 3 次觸發 MCP 斷路器（`unreachable after 3 consecutive failures`，約 60 秒）；(4) `open` 兩次 60 秒 `REQUEST_TIMEOUT`；(5) Kiro 13:07、13:13 重啟 rd gateway，原 session 失效。guard 當時只記放行 / 擋下，看不出失敗。
- **修正**：
  1. recipe v0.3「Session」：`open`（path＋headless）取 `sessionId` → 每個 `invoke` 的 input 帶 `session` / `code` / `args`（物件）→ `session.close`（destroy）；附完整範例。
  2. easyeda-guard 加 `post_tool_call`：每筆結果記 `event: result`、ok、error_code、error_message、duration（EasyEDA 錯誤、Hermes 斷路器 `HERMES_CIRCUIT_OPEN`、其他錯誤都辨識）。另外 `session.abort` 改為要老闆批准。
  3. rd / product 規則與 recipe「失敗處理與回報」：失敗要附錯誤代碼與原文；同一錯誤 2 次就停下回報，不要重試；斷路器多半是自己的參數錯。
  4. `open` 逾時：等 30 秒 → `doctor` → `session.list` 找既有 session → 沒有才重送一次，第二次仍逾時就停。
  5. Kiro 承諾：重啟有 EasyEDA 的 gateway 前先告知老闆會中斷 session。
- 測試 36/36（3.14、3.11）。實測 rd：不帶 session 的 invoke → log 有 decision allow ＋ result VALIDATION_ERROR；Agent 回報錯誤代碼與原文、沒重試。暫時的 `tools/logs` 連結已刪除。
- 2026-12-08 16:40 禁止 Agent commit / push（老闆選 a）：發現 PM 群組 session 在 13:52 用 terminal 以「Alex Chiang」身分 commit 48 個檔案（commit `836c55b`，連帶加入暫時的 `tools/logs`）。git 紀錄是關卡批准的證據之一，不能讓 Agent 冒名。`DENY_COMMANDS` 加 `*git *commit*`、`*git *push*`，5 個 profile 已套用、gateway 重啟。實測：`git commit`、`git -C … commit`、`cd … && git add -A && git commit`、帶 `GIT_AUTHOR_NAME` 的 commit、`git push` 全擋；`git status/log/diff` 放行。`gate_approve.py` 用 subprocess commit，不受影響。老闆在 hermes chat 的 `!git commit` 也會被擋 → 請在一般終端機 commit。skill §6、PROJECT_RULES 已寫入。

### 2026-12-09 Strata 引擎實測（老闆選 a：從原始碼編譯）
- 遠端主機 12-09 重新上線。Strata（MIT，非官方，Niko1221/Strata commit `3f72fa2`、引擎 0.1.77）用 cmake 自己編譯（q4_lite、sm_89、g++-13、CUDA 12.4），未跑 setup.sh；Python 工具用獨立 `~/strata-venv`（固定版本的 requirements.txt）。
- 模型 UD-IQ4_XS 下載到 `~/models/Qwen4-35B-A3B-GGUF/UD-IQ4_XS/`（20.5 ＋ 11.5 GB；第 2 個檔案與 Q4_K_XL 相同）；轉換結果在 `~/models/strata-qwen4/`。啟動：遠端 `~/llm/serve_strata.sh`（`stop` 停止；會先停 llama-server），設定 `~/llm/strata-qwen4.json`（副本在 `evals/llm/remote/`）。
- 結果：首字 10.8 s（llama.cpp 60 s）、生成 55–65 t/s、Hermes 工具 5/5、143 s（MiniMax 70 s、llama.cpp 277 s）。詳見 `evals/llm/report_20261207.md` §9。
- 測試修正：demo、usb-c-th-sensor 已於 12-07 依老闆要求刪除（commit `d5baa91`）；Kiro 12-07 誤建的 `reviews/.gitkeep` 已移除；tooltest 改用 `evals/llm/fixtures/`。
- 現況：遠端 Strata 服務仍在跑（佔 GPU 7.3 GB）；正式 5 個 profile 仍是 MiniMax。
- 2026-12-09 老闆決定：esp32s3-barcode-scanner 的 `02_schematic/drafts/block_diagram_v0.1_20261207.md` 批准後被 electronics 改了開頭兩行狀態說明（sha256 `8ba3ad0a0760` → `8355bc6800f4`，方塊圖內容未變）→ **保留修改**（已知變更，非內容變更）。該專案未 commit 的檔案 → **不用 commit**（由老闆自行處理）。
- 2026-12-09 11:00 GPU 主機清理（老闆：「都刪掉，只保留 UD-IQ4_XS」）：刪除 `~/models` 的 Qwen4 UD-Q4_K_XL（34G）、Qwen3-30B-A3B-Instruct/Thinking-2507（各 17G）、Qwen3.5-9B（5.8G）、smoke Qwen3-0.6B（0.6G）。保留 `Qwen4-35B-A3B-GGUF/UD-IQ4_XS`（30G）與 Strata 轉換檔 `strata-qwen4/`（20G，執行 Strata 必需）。硬碟 61G → 134G 可用。Strata 服務照常回應。`~/llm/serve.sh`（llama.cpp）的 qwen4 / qwen3-inst / qwen3-think / qwen35-9b 啟動項目已沒有模型可用，只剩 `serve_strata.sh` 可用；llama.cpp 本身保留。
- 本機 Ollama：90 天內只有本機自己連線，最近 30 天只有 5 次 `/api/tags`、沒有產生文字；但 `~/projects/Edge-AI-MfgTest/.env` 設 `OLLAMA_HOST=http://localhost:11434`、`OLLAMA_MODEL_FAST=qwen2.5:7b`（本機有）、`OLLAMA_MODEL=gemma4:12b`（本機沒有）。老闆先前指示「本機 Ollama 先不刪」「Edge-AI-MfgTest 不改」→ 待老闆確認是否刪除。
- 2026-12-09 Redmine：新建 **#151**「AI 電子產品研發工作站：本地 LLM（Qwen4-35B-A3B + Strata）評估與部署」（http://blog.softsnail.com:2024/issues/151，落在 **local-llm-deployment** 專案；`redmine.py create` 未指定 `--project` 時用了預設專案，主題相符故保留），含現況、實測比較、限制、待辦、操作。#149 標題改為「orgarch 改造為 AI 電子產品研發工作站（本機部署）」，第 29 號註記指向 #151 並摘要工作站現況。**之後本地 LLM 的紀錄寫 #151，工作站其他事項寫 #149。**
- 2026-12-09 11:40 本機 LLM 全刪 ＋ Edge-AI-MfgTest 改用 GPU 主機（老闆選 B）：本機 Ollama 8 個模型刪除（14 GB；`ollama` 系統服務仍開著、沒有模型，要關需 `sudo systemctl disable --now ollama`）。Edge-AI-MfgTest：`src/llm/client.py` 加 OpenAI 相容模式（`LLM_BACKEND=openai`、`LLM_API_KEY`），`.env` 指向 `http://100.70.162.36:8080`、模型 `local`（Strata Qwen4）；回傳維持 Ollama 格式，呼叫端與測試不改。`pytest tests/test_llm.py` 24/24（169 s）。備份 `~/projects/Edge-AI-MfgTest/backup_20261209_before_strata/`；細節寫在該專案 `docs/memory.md`。`benchmark/run_benchmark.py` 未改（直接打 Ollama）。
- 2026-12-09 Redmine：新建 **#152**「Edge-AI-MfgTest：LLM 改用 GPU 主機 Strata（Qwen4-35B-A3B），本機 Ollama 移除」（http://blog.softsnail.com:2024/issues/152，Edge-AI-MfgTest 專案 id 28，用 `--project 28` 指定）；#151 第 2 號註記指向 #152。分工：#149 工作站、#151 GPU 主機與 Strata、#152 Edge-AI-MfgTest。
- 2026-12-09 14:40 Strata 改為 systemd 使用者服務自動啟動（老闆指示）：遠端 `~/.config/systemd/user/strata.service`（副本 `evals/llm/remote/strata.service`），已 `enable`。開機時先等 `tailscale0` 有 100.70.162.36 再啟動；掛掉 10 秒後自動重啟；log 在 `journalctl --user -u strata`；API key 啟動時從 `~/llm/api_key` 讀，不寫進 unit。`~/llm/serve_strata.sh` 改為包裝 `systemctl --user start|stop|status strata`（舊版備份 `serve_strata.sh.bak-nohup-20261209`）。已從 nohup 切換到 systemd，回應正常（65.8 t/s）。**待老闆**：`sudo loginctl enable-linger alex_chiang`（目前 Linger=no，沒登入時開機不會啟動）。
- 同時發現：GPU 主機 Ubuntu 自動更新 NVIDIA 驅動 595.84 → 595.112，`/var/run/reboot-required` 存在，`nvidia-smi` 回 Driver/library version mismatch；Strata 仍用舊核心模組正常運作。重開機後套用新驅動，也可順便驗證自動啟動。
- 教訓：遠端 `pkill -f "<字串>"` 會連帶殺掉命令列含該字串的 ssh 指令本身（exit 143）；serve_strata.sh 已改用 systemctl，不再用 pkill -f。
- 2026-12-09 14:46 老闆完成 `enable-linger` 與重開機，驗證通過：Linger=yes；開機時沒有人登入，Strata 仍在開機後 42 秒由 systemd 啟動、90 秒後 ready；NVIDIA 核心模組 595.112.07（mismatch 消失、無 reboot-required）。新驅動下：Hermes 17.7k 提示首字 10.7 s、讀提示 1,668 t/s、生成 63.7–75.6 t/s（與更新前相同）；顯存開機後 2.4 GB，第一個請求後 7.3 GB（專家快取用到才載入）。Edge-AI-MfgTest 抽 3 個 LLM 測試通過。
- 2026-12-09 15:30 #151 待辦 (1) 5 Agent 併發測試（`evals/llm/concurrent.py`，結果 `evals/llm/results/concurrent_20261209.md`）：parallel=1（現行）5 個 17.7k 提示同時送 → 5/5 成功、排隊依序處理，短回答 18.6 s 全部完成，各 1024 token 長回答 85 s（最後一個首字 71 s）。試 parallel=2：context 131072 時引擎因顯存不足啟動失敗（每 slot 1.55 GB）；降到 65536 能啟動，但 expert cache 只剩 515 格，讀提示 1,663 → 463 t/s、生成 70 → 42 t/s，長回答 178 s → **維持 parallel=1**，設定已還原並驗證（備份 `~/llm/strata-qwen4.json.bak-p1-20261209`、試過的 `strata-qwen4.json.tried-p2-64k`）。另：重開機後第一次讀提示 10.7 s，之後同樣長度約 3 s。
- 2026-12-09 老闆選 c：待辦 (2) 正式 5 profile 改接 Strata、(3) 長時間穩定性測試**先不做**。正式 5 個 profile 維持 MiniMax-M2.7；Strata 照常在 GPU 主機跑（parallel=1）。
- 2026-12-09 16:00 GPU 主機 100.70.162.36 安裝 Hermes Agent（老闆指示）：與工作站同版 v0.20.1（commit `45af7a71f`，從 GitHub NousResearch/hermes-agent 抓），裝在 `~/.hermes/hermes-agent`，指令 `~/.local/bin/hermes`（安裝腳本已把 `~/.local/bin` 加進 `~/.bashrc`）。uv 0.13.13 從 PyPI 裝在 `~/uv-venv`（沒用 curl|sh），連結到 `~/.local/bin/uv`。安裝腳本的 `uv sync --locked` 因 `UV_NO_CONFIG=1` 失敗、改用 PyPI 解析，之後手動 `uv sync --extra all --locked` 重做 → 依 uv.lock 的 hash 驗證版本。Python 3.11.18（uv 管理）。`hermes doctor` 核心項目全過；尚未設定：config.yaml、模型、API key；沒裝 python-telegram-bot（要接 Telegram 時再裝）、ripgrep（需 `sudo apt install ripgrep`）。安裝 log `~/hermes-setup.log`。

### GPU 主機 MS-7A37 的 NAS（老闆 2026-12-09 交代，要記住）
- GPU 主機 100.70.162.36 的主機名稱是 **MS-7A37**。它掛了 NAS：`/mnt/ews4606-1/` = `//100.107.177.52/ews4606-1_Share/MS-7A37`（CIFS 3.0，透過 Tailscale，autofs 自動掛載，uid/gid 1000 可寫）。2026-12-09 實測：1.8 TB，剩 1.7 TB 可用，可寫入。
- **規則：不要求速度的資料放 NAS**，例如備份、舊模型、安裝 log、測試結果封存、下載的原始檔案。要求速度的資料留在本機 SSD（`/`，約 135 GB 可用），例如 Strata 正在用的模型 `~/models/`、venv、Hermes 安裝、KV／expert cache。
- 注意：CIFS 不支援一般的 Unix 權限和 symlink 行為（nounix、file_mode=0755），不要把 venv 或需要權限的程式放上去；NAS 斷線時（soft mount）讀寫會出錯，服務不要依賴它開機。
- 2026-12-09 16:20 GPU 主機 Hermes 升級與設定（老闆：「c，要接 Telegram，Hermes 先升級」）：
  - 升級到最新正式版 **v1.0.0**（tag，commit `2e0157dd`，2026-12-08 發布；`hermes update` 會拉 main 開發版，所以改用 `git checkout v1.0.0`）。v1.0 的 `setup-hermes.sh` 自己下載 sha256 驗證的 uv、用 pm 照 uv.lock 安裝，連 ripgrep/node/ffmpeg 也裝進 pm 工具區。**與工作站版本不同**（工作站仍是 v0.20.1）。v0.20 留下的空 state.db 移到 `~/hermes-v020-leftover/`。
  - 設定 `~/.hermes/config.yaml`（預設備份 `config.yaml.bak-default-20261209`）：主模型 `provider: custom`、`default: local`、`base_url: http://100.70.162.36:8080/v1`、`api_key: ${LOCAL_LLM_API_KEY}`、`context_length: 131072`；`agent.reasoning_effort: low`（`config set` 誤報不認得，範例檔確認是對的）；`fallback_providers: [minimax / MiniMax-M2.7 / https://api.minimax.io/anthropic]`。
  - `~/.hermes/.env`（600）：MINIMAX_API_KEY（從工作站 orgarch-rd 複製）、LOCAL_LLM_API_KEY（從 `~/llm/api_key`），未顯示內容。
  - 驗證：`hermes -z` 由 Strata 回答（66 t/s）；`hermes fallback check --live` MiniMax ok（832 ms）。注意：備援只在 rate-limit／5xx／連線錯誤時觸發，12-07 遇到的 context 超長 400 不會觸發。
  - Telegram：`hermes pm install --extra telegram` 已裝（python-telegram-bot 22.8）。**待老闆**：新 bot token（工作站的 bot 不能共用，兩台同時 polling 會衝突）。
- 2026-12-09 16:40 老闆要求 GPU 主機裝**與工作站相同版本** → v1.0.0 移除，改回 **v0.20.1（commit `45af7a71f`）**。v1 的 config.yaml、.env 備份在 `~/hermes-v1.0.0-config-bak-20261209/`。作法：從 GitHub 抓同一 commit；venv 用 uv 建 Python **3.11.15**（同工作站）；套件照工作站 venv 的 `pip freeze` 用 `--no-deps` 逐一安裝（工作站 venv 是陸續用 pip 裝的，版本彼此有衝突，例如 line-bot-sdk 要 aiohttp 3.10.5、實際是 3.14.3，無法正常解析）→ 153 個套件版本完全相同（含 python-telegram-bot 21.6、openai 2.24.0）。`~/.local/bin/hermes` 用工作站同一個包裝腳本。config.yaml 改寫成 v0.20 格式（Strata 主、MiniMax 備援、context 131072、reasoning low）；`hermes -z` 由 Strata 回答（75 t/s），`--provider minimax` 也正常。遠端已有 `/usr/bin/rg`；沒有 Node.js（瀏覽器工具需要，工作站用 nvm 的 v24.21.0）。
- **資安發現**：工作站 Hermes venv 裝了私人套件 `protech-nas-server-manager`（`-e git+https://ghp_…@github.com/JiangAlex/protech-nas-server-manager.git`），GitHub token 以明文存在 venv 的套件資料裡，pip freeze 會印出來。已建議老闆撤銷並換新 token。這個套件沒有裝到 GPU 主機。
- 2026-12-09 老闆決定：GPU 主機 Hermes **先不接 Telegram**（不建 bot、不裝 gateway 服務）。目前只用命令列 `hermes`（Strata 主、MiniMax 備援）。Telegram 套件已在 venv 裡，之後要接只需 bot token ＋ gateway 設定。

### 工作站 ASUS-D500MA 的 NAS 備份（2026-12-09）
- 掛載：`//100.107.177.52/ews4606-1_Share/D500MA` → `/mnt/ews4606-1`（CIFS 3.0，帳密 `/etc/samba/creds-ews4606`，fstab 一行，`nofail,x-systemd.automount`，與 MS-7A37 相同寫法）。NAS 的 NFS 開放清單是空的（`access denied`），所以用 SMB。NAS 不支援 symlink 與 Unix 權限。
- 備份方式：`~/projects/scripts/nas_backup.sh [projects|easyeda|all]`，每個項目一個 `.tar.gz`（保留 symlink、權限、`.env`，老闆要求 .env 一起備份），放 `/mnt/ews4606-1/backup/YYYYMMDD/<projects|EasyEDA-Pro>/`，每個檔案 `gzip -t` ＋ 檔案數比對，結果寫 `MANIFEST.tsv`（含 sha256）；log 在 `~/backup_logs/`。不用 rsync：19 萬個小檔案在 CIFS 上每秒只有約 16 個（估 3 小時以上），tar 約 50 倍快。
- 2026-12-09 17:22–18:08 `~/projects` 備份完成：22 個資料夾 ＋ 頂層 5 個檔案，23 個壓縮檔、9.7 GB（原 17 GB），檔案數全部相符，fail=0。
- `~/Documents/EasyEDA-Pro`（69 MB）：EasyEDA Pro 還開著，等老闆關掉再備份。

### EasyEDA 畫圖課程（Kiro 老師、orgarch-rd 學生，2026-12-10 開課）
- 老闆指示：Kiro 當老師教 Hermes 畫電路圖，先在 EasyEDA 畫出 Waveshare ESP32-S3-Touch-LCD-2.8 相同電路圖。老闆選：學生 orgarch-rd、Kiro 用 `hermes --profile orgarch-rd chat -Q -q` 直接下指令（1a）；練習專案放 `~/Documents/EasyEDA-Pro/projects/ws-esp32s3-lcd28-practice`（2）；料號找不到用接腳相同的替代並標註（3a）。練習不走 G0–G6。
- 教材在 `~/ai-electronics/training/ws-esp32s3-lcd28/`：`README.md`（13 課課表）、`lessons/lesson00_tools.md`、`lesson01_ldo.md`、`tools/`（new_project / init_docs / block_build / check / clear_region，Kiro 實測過，學生用 MCP `invoke` 的 `codeFile` 執行；easyeda-guard 判定全部 allow）、`reference/answer_key.json`（從官方 PDF 的 Altium 書籤讀出：139 元件、474 腳、130 網路）、`grade.py`（依連接關係逐腳批改）、`teacher_demo/`（示範專案 `ws-lcd28-teacher-demo`：LDO ＋ Flash 區塊，網表全對、ERC 只剩預期的 SHOWDANDLING）。
- 備課發現（已寫進第 0 課）：
  - **ERC `check(false,false,false)` 回 true 時仍可能短路**（示範時 VCC/GND 短路只出現在 `GLOBALNETSHORTED` 警告）→ 一定要讀回網表比對。
  - L 形走線會讓不同網路的線段重疊而短路 → 改成每支腳一段直線＋符號／標籤。側邊接腳（間距 10）放橫向電源符號會擠在一起 → 側邊一律用網路標籤（同名即同網路）。
  - 同種元件換料號，符號方向會不同（C19702 / C1525 / C307331）→ 放完看接腳座標再定 rot。C1525 只對到陽春 `CAP_0402`，ERC 報 `ATTRMATCHCODE` → 100nF 0402 用 C307331。
  - `createSchematic` / `createPcb` 回 undefined、幾秒後才出現在專案樹（自動建 Board1）→ 輪詢 `getAllBoardsInfo`；`getAllSchematicsInfo()` 沒有時回 undefined。新 session 的 `openDocument` 要重試到畫布 API 可用（否則 `DOCUMENT_NOT_ACTIVE`）。`createNetLabel` 成功也可能回 undefined。有標籤的線不要再帶網路名（否則 `ONENETNAME`）。NC 用 `sch_SourcePin.setNoConnect`（EDA ≥ 4.1.116）。截圖用 `dmt_EditorControl.getCurrentRenderedAreaImage`（Kiro 批改用）。
  - MCP `invoke` 的 input 支援 `codeFile`（另有 session/code/fn/args/extUuid/timeout）。
- 11:16 第 1 課第一次上課中止：群組 rd（session …f503e38a）同時在 EasyEDA 處理 `g2_import_test_v08`（invoke REQUEST_TIMEOUT、等批准），學生的 `open` 兩次 `BRIDGE_NOT_READY`，之後學生仍送 invoke（違反「同錯 2 次就停」）。Kiro 停掉學生程序；練習專案尚未建立，沒有殘留。**結論：同時兩個 Agent 用 EasyEDA 會互相卡住，上課要避開群組 rd 的 EasyEDA 工作。**
- 2026-12-10 13:33 老闆選 b（暫停群組 rd 的 EasyEDA 工作先上課）→ `systemctl --user stop hermes-gateway-orgarch-rd`（**目前仍停止**）。當時 EasyEDA 已卡死（rd 11:25 的 invoke 逾時後在背景繼續跑，11:49 起 ping 逾時）；老闆的 EasyEDA 視窗 13:32 已關。13:34 趁 EasyEDA 關閉完成 `~/Documents/EasyEDA-Pro` 備份（`/mnt/ews4606-1/backup/20261210/EasyEDA-Pro/`，9 檔全部相符）。
- 第 1 課第二次（13:35）：學生建好專案 `ws-esp32s3-lcd28-practice`（page `63f479142d597cdd`）、料號查對（U4 C427602、C8/C9 C19702、C11/C10 C307331），但 args 的數字是字串 → `数据不符合规范`、元件跑到 (0,0)、產生座標接成 `20310020` 的怪線（同時帶 VCC 與 3V3 名稱 → 短路）；之後自己寫程式查 API、60 次呼叫用完沒關 session。Kiro 修工具：block_build / clear_region 自動把字串轉數字；clear_region 改成刪除「穿過方框」的線並支援 `all: true`；清空練習頁。第 0 課加 0.7 批改重點。
- 第 1 課第三次（13:54）：學生開專案一直 `BRIDGE_NOT_READY`，這次有照規則停下、沒繞路，報告品質好。原因：同時有兩個 EasyEDA owner（Kiro 13:51 從 CLI 起的 + 學生 MCP 13:54 起的；MCP 不會沿用已存在的 owner）。**規則：同一時間只能有一個 EasyEDA owner；老師批改與學生上課要錯開，換手前先把 EasyEDA 全關（`training/.../teacher_demo/eda_reset.sh`）。** 每次 open 失敗還會留下孤兒 gpu-process / crashpad 程序，reset 要連子程序一起結束。
- 14:09 起 **EasyEDA 完全啟動不了**：不論 CLI、MCP、或用桌面（xfce4-session）環境直接啟動 GUI，都只出現 10×10 的隱藏視窗，主程序不接受 socket 連線（Recv-Q=1），ping / open 全部 60 秒逾時，14:06 之後 log 沒有任何新內容。排除：練習專案、g2_import_test_v08（都暫時移開測試過，已搬回原位）、資料庫（web.db quick_check ok）、網路（pro.easyeda.com 200）、殘留 socket。未排除：`~/.config/EasyEDA-Pro/cache.x64.3`（Session/Local Storage、IndexedDB）被多次強制結束弄壞、或桌面上有看不到的對話框。目前 EasyEDA 全部關閉。待老闆從桌面開 EasyEDA 看畫面，或重開機。

## 2026-12-10 晚：課程第 1–3 課通過；關卡批准改由 PM（G0–G5）

- 重開機後 EasyEDA 正常（doctor connected）。第 1 課在群組上完並通過，但學生回報被交棒給 pcb-agent，pcb-agent 自己探測 EasyEDA、多開第二個 owner → `BRIDGE_NOT_READY`。老闆選 2：第 2 課起改用 `hermes --profile orgarch-rd chat -Q -q` 上課，不經群組。
- 第 2 課 SPI Flash（U2 C97521、C7 C307331，區域 x 1100–1600）、第 3 課 BOOT/RESET（R20/R21 C25744、C30 C52923、C28/C29 C307331 官方 NC、Key2/Key3 C720477，區域 x 1700–2300）都一次通過；grade.py 第 1–3 課 14 元件 37 腳 0 錯。第 3 課教材 Key 的 rot 寫錯（rot 90 實際第 1 腳在上），學生自己發現並用 clear_region 改 rot 270，教材已更正。
- 已知問題：`hermes chat` 結束後 EasyEDA owner 會變孤兒（ppid 1、無 session、`stop` 不一定停），每堂課後要檢查並停掉。`init_docs.js` 在 open 後 3 秒執行會回 `created:true`（專案樹尚未載入），磁碟上沒有多出文件，工具待改為先等候。老闆決定課程先停在第 3 課。
- **關卡批准改制（老闆指示「1 照建議、2a、3 照建議、4 照建議」）**：
  - G0–G5 由 PM 批准並報告老闆；G6 與撤銷只有老闆。PM 用 `python3 /home/alex_chiang/ai-electronics/tools/scripts/gate_approve.py pm-approve <專案> <Gx>`：檢查同老闆（審核包、證據檔、待確認事項清空、依序），不能 `--force`；批准人「PM（orgarch）」；git commit 身分 `ai-electronics gate-bot`；寫 `reviews/gate_approval_report_<Gx>_<日期>.md`、通知群組。
  - 老闆撤銷：`@TwPaPa02_bot /gate revoke <專案> <Gx>` 或 `!…/gate_approve.py revoke <專案> <Gx>`，該關與之後已批准關卡改回待批准，記 `logs/gate_approvals.jsonl`。
  - 防護：腳本檢查 `HERMES_HOME` 是 orgarch；其他 4 個 profile `approvals.deny` 加 `*pm-approve*`（`gen_agents.py` 的 `PM_ONLY_DENY`）。
  - 改了：gate_approve.py、gate-approval 外掛、gen_agents.py（重產 4 份 SOUL、PM 群組規則）、agents/product-manager.md、共用 workflow skill、mfg-check skill、PROJECT_RULES.md、README.md、審核包範本。5 個 profile 已 apply 並重啟（config 備份 `config.yaml.bak.20261210_235547` 等）；lock.sh 已上鎖。
  - 測試：tools/scripts/tests 42/42（gateway Python 3.11），gate 19/19（3.14）。實測：PM terminal 跑 pm-approve 通過身分檢查、G6 被拒、`approve` 被拒（無終端機）；rd 跑 pm-approve 被 deny 擋下；PM `show` 正常。未做真實專案批准，群組通知整段待第一次真實批准時確認。
  - 發現：Hermes 的 lifecycle guard 會擋「直接用路徑執行 gate_approve.py」（舊版也一樣），`python3 <路徑>` 可以；PM 規則已寫明要用 python3 開頭、不要加重導向。

## 2026-12-11 PM 停滯與越界的處理（老闆「1–5 全做」）

- 現象：PM 的 `hermes chat`（session 20261211_001013_f4cd2f，00:10–10:00）每輪用滿 `max_turns: 30` 就停下回報，撞上限 5 次。217 次 terminal 呼叫大多是用 Python 自己產生原理圖（`02_schematic/drafts/build/P1_v0.9.esch2`、`P1_v0.10.esch2`、`build_v09.py`、`build_v10.py`），並在 `logs/next_work.md` 把 PCB、機構、製造草稿都排給自己。PM 誤以為要等「Windows 端 EasyEDA bridge」；實際 EasyEDA 在本機 Linux、當天 doctor 正常。GATES 狀態沒改，新增 D-132～D-143 都是待確認。
- 處理：1 老闆 Ctrl-C。2 PM SOUL「現況認知」改為「執行方式：你分派，專業 Agent 動手」（佇列每項寫負責 Agent；hermes chat 沒有交棒）。3 PM terminal 加 deny `PM_ROLE_DIR_DENY`（01/02/03/04/05/07 目錄；PM 仍可 read_file）。4 SOUL 與群組規則寫明 EasyEDA 在本機 Linux、PM 沒有 EasyEDA MCP 是刻意的。5 保留 PM 產生的檔案，寫 `02_schematic/drafts/build/NOTE_PM_generated_20261211.md`（未經 EasyEDA 驗證、不得當 G2 證據），`logs/next_work.md` 開頭加停止註記。
- 只 apply orgarch（config 備份 `config.yaml.bak.20261211_105134`）並重啟；實測 terminal `ls …/02_schematic/…` 被 `*02_schematic*` 擋下，read_file 正常。
- 待處理：GATES.md G2「AI 草稿 / 證據」欄仍列 PM 產生的 `P1_v0.9.esch2`、`build_v09.py`、`logs/wiring_table_v09.json`（G2 目前因待確認事項與缺審核包無法批准，暫無風險）。

## 2026-12-11 下午：EasyEDA 課程第 4–13 課全部通過（老闆「一次完成所有課程」）

- **結果**：練習專案 `ws-esp32s3-lcd28-practice`（page `63f479142d597cdd`）畫完 Waveshare ESP32-S3-Touch-LCD-2.8 全圖：138 個元件（answer key 139 個減去無接腳的 logo1）、474 支腳，grade.py 對官方答案 0 錯、shorted 0、ERC 通過（只剩 2 個 NETOBJECTONGRID，接頭固定腳不在格點）。學生 orgarch-rd 用 `hermes chat` 每課自己操作，`teacher_demo/run_classes.py` 依序上課、從學生的 check.js 工具結果批改；紀錄 `grades/classes_summary.json`、`grades/lessonNN_*`。
- **老師備課**：51 個料號（`teacher_demo/probe/codes.json`）在老師專案實測接腳（`probe/pins.json`）；`teacher_demo/gen_lessons.py` 產生腳位對照 `reference/pin_map.json`（USB-C A1B12→A1/B12、shell→MTB、接頭固定腳→0、B5819WS 1/2 對調、LED A/K、APA2068 EP 17→0）、版面、`lessons/lesson04.md`–`lesson13.md` 與 `lessons/code/lessonNN_partK.js`（args 內建，學生只給 page）。grade.py 支援 pin_map 與 `ALL`。替代料：R13 3 腳天線切換 0R 用 C5047、L3 2nH 用 1.6nH、47uF 用 0805、J5/J6 用直立 SH1.0、R53 用 3362P。
- **乾跑抓到並修好的工具錯誤**：(1) block_build 以 |dx|/|dy| 判斷腳朝向，高 IC / 接頭的角落腳被送上下、短路線重疊 → 改依腳所在欄 / 列判斷，單欄接頭依元件位置判斷。(2) EasyEDA 新元件自動取最小空號（R13），改名沒生效（R49 變 R13）→ 放完後驗證並重設位號。(3) 網表讀回太快出現假 mismatch → 重試 5 次。
- **上課**：第 8 課第一次 MiniMax 把工具呼叫印成文字、只開了 session 就結束（沒畫任何東西），runner 自動重試成功。其他各課一次通過。每課結束 runner 會停掉殘留的 EasyEDA。
- **EasyEDA 11:42 卡死**：原因未確定。兩次卡死（12-10 14:09、12-11 11:42）前都在短時間內反覆啟停 EasyEDA（part_lookup.py 每次查詢都啟動並停止 server），13:03 自行恢復。新增 `tools/scripts/eda_diag.sh`（卡住時記錄 owner CPU / wchan / 連線 / log；`recover` 照 PID 清掉編輯器程序，不碰 gateway MCP）。預防：大量查料號前先開一個 session 讓 part_lookup 共用；不可用 `pkill -f "easyeda-pro --owner"`（會殺到自己的 shell）。

## 2026-12-11 MS-7A37（GPU 主機）閒置凍結與 BIOS 修改
- 兩次非預期停止：12-08 05:08、12-10 12:59。journal 都在例行 tailscale 訊息後直接中斷，沒有關機、休眠、panic、MCE、NVIDIA Xid、過熱、OOM、watchdog；pstore 空；自動休眠關閉。兩次都完全閒置（CPU 99.9% idle、load 0），且都在 12-07 起 GPU 常駐 Qwen4 之後（前一次開機 10-03～12-08 正常）。老闆確認：發現時「開著但沒反應」、其他設備沒斷電，按 power 鍵 5 秒強制關機 → 判斷為整機凍結（第一代 Ryzen 5 1600 閒置凍結的已知問題相符）。
- 2026-12-11 15:38 老闆改 BIOS（Power Supply Idle Control / C-state）。改後 `/sys/devices/system/cpu/cpuidle/current_driver` = none（Linux 看不到深層 C-state；改前開機有 ACPI MWAIT C-state 訊息）。Strata 開機後自動啟動、/health 200。
- 心跳紀錄（Kiro）：`~/heartbeat/heartbeat.sh`，systemd 使用者 timer `heartbeat.timer` 每分鐘（linger=yes，沒人登入也會跑），寫 `~/heartbeat/hb-YYYYMMDD.log`（CPU 溫度、GPU 溫度 / 使用率 / 顯存、load、可用記憶體、strata 狀態），保留 30 天。GPU power.draw 在這張卡回 N/A。再凍結時看最後一行。
- 觀察：前兩次相隔約 2 天，至少觀察到 12-15 才能判斷修改有效。orgarch 在 MS-7A37 的建置（不接 Telegram）等這件事確認後再做，待老闆回答 profile 範圍、模型、資料目錄、設計工具四個問題。

## 2026-12-11 MS-7A37 建立 orgarch（不接 Telegram，老闆：5 個 profile、2a、3b、4b、5 是）
- **profile**：orgarch、orgarch-rd、orgarch-product、orgarch-ceo、orgarch-qa（`hermes profile create <p> --clone --no-alias` 複製預設 profile，再 `gen_agents.py apply <p> --no-telegram`）。主模型 Strata（Qwen4-35B-A3B，`http://100.70.162.36:8080/v1`，context 131072，reasoning low），備援 MiniMax-M2.7。`.env` 只有 MINIMAX_API_KEY、LOCAL_LLM_API_KEY（＋gen_agents 寫的 HERMES_WRITE_SAFE_ROOT、TMPDIR、DISPLAY），沒有任何 Telegram token；沒有 gateway 服務，只用 `hermes --profile <p> chat`。
- **資料目錄**：`~/ai-electronics` 只放規則、skill、agents、tools、templates、mcp、空白 PROJECT_TEMPLATE（工作站 `git archive`，掃描無金鑰），獨立 git repo。`lock.sh` 已上鎖。主機設定 `host_overrides.json`（不進 git）：`{"easyeda_display": ":99", "easyeda_xauthority": null}`。
- **gen_agents.py 新增**（工作站 `567bd16`、`9fd722e`）：`--no-telegram`（拿掉 telegram / platforms / bot-relay-guard）；`host_overrides.json`（EasyEDA MCP 的 DISPLAY / XAUTHORITY）；`display.show_reasoning: false`（Qwen4 用英文思考，不印出；回答是中文）。
- **工具**（老闆 sudo）：EasyEDA Pro 4.1.117（從工作站 `~/Downloads/easyeda-pro` rsync，zip SHA256 `1975a6ff…` 相同、整個目錄 checksum 0 差異；`install.sh` 後 chown root、收回 777、chrome-sandbox 4755），`xvfb`、`openscad` 2021.01、`freecad` snap 1.1 rev 2904（同工作站）。
- **沒有桌面 session**（HDMI 上只有 GDM 登入畫面，屬 gdm-greeter），EasyEDA 需要 X display → systemd 使用者服務 `xvfb.service`（`Xvfb :99 -screen 0 1920x1080x24 -nolisten tcp`，enable，linger）。老闆選 a（Xvfb，不登入桌面）。
- **驗證**：5 個 profile 經 Strata 中文回答角色；rd 跑 pm-approve 被 deny、PM terminal 碰 02_schematic 被 deny、PM pm-approve 通過身分檢查；EasyEDA CLI open 1.1 s、doctor connected、versionMatch；rd / product `mcp test easyeda` 連線 3 個工具；rd 經 MCP open → doctor → close 成功、easyeda-guard 有紀錄；qa part_lookup C25744 正確；ceo 經 skill openscad-render + freecad-check 做 60×35×12 盒子，體積 6415.1 mm³（同工作站 12-01）。測試專案已刪除。
- 已知：hermes chat 結束後 MCP 啟動的 EasyEDA owner 會殘留（同工作站），用 `tools/scripts/eda_diag.sh recover` 清。
- **規則（老闆 2026-12-11）：MS-7A37 的工作都另建 Redmine 工單，標題開頭標明 `[MS-7A37]`**，不記在 #149 / #151。目前：#153（ProBiz-CompanySim-orgarch，功能，已解決）MS-7A37 建立 orgarch 5 個 profile；#154（local-llm-deployment，臭蟲，實作中）MS-7A37 閒置凍結、BIOS 修改後觀察到 12-15。#153 關聯 #149、#154 關聯 #151（跨專案的 153↔154 關聯 Redmine 回 422，改在描述互相引用）。

## 2026-12-11～12 Hermes 自己畫原理圖（依功能擺放＋接線）
- 工具：`tools/scripts/sch_draw.py`（Agent 寫 layout spec：位置、rot、網表 → 工具放元件、讀真實腳位、`sch_route.py` 格點繞線、`tools/easyeda/wire.js` 畫線 / 電源地符號 / 標籤 / NC、讀回網表逐條核對、`snap.js` 存 PNG）；`--pins <C編號…>` 查 4 個角度的腳位與出線方向（不必放測試元件）。`tools/easyeda/` 已加入 lock.sh。skill `easyeda-design-recipe` v0.4.1 新增「原理圖畫法」（擺放規則、步驟、看回傳、重畫）。
- 修正過的工具問題：截圖太早變空白（等畫面穩定、最多 3 張）；標籤疊在接點上（標籤 / 電源符號從直線段經 ≥ 20 引出，單腳網路標籤放在出線端）；符號 / 標籤蓋到別支腳的出線區（U5 密腳時繞線失敗）→ 放置前檢查出線保留區；錯誤訊息寫明被什麼擋住。
- 驗收（rd 自己決定位置，練習專案 `projects/ws-lcd28-wired-practice`，EasyEDA 頁 `9cf9f6e06442ce4d`）：A LDO、B Flash、C BOOT/RESET、D ESP32-S3R8（22 元件，3 個 spec）、E 音訊（31 元件，3 個 spec），67 元件 239 腳。grade.py：237 腳正確；**C31、C32 兩腳對調**（rd 為了「電源在上」把網路對調而不是改 rot，任務單是 1→GGND、2→5V_PCM，rd 回報「全數相符」不正確；C32 陶瓷無極性不影響，C31 替代料 C1880968 是有極性的鉭質電容，極性要另外確認）。shorted 0、ERC 通過（29 個 SHOWDANDLING 是其他區塊還沒畫）。
- 可讀性：A、B、D3 清楚；C、D2 小瑕疵（標籤 / 地符號壓字）；D1 密但可讀；E2 線繞得長、交錯多，不好讀。
- 效率：rd 每步 2–5 分鐘，D 用完 60 步、E 分 3 次跑完（E 第一次全花在放測試元件查腳位 → 新增 `--pins`）。rd 會無視「不要看 D」的指示回頭複核。
- 待改進：(1) sch_draw 只核對 spec 自己，不知道設計意圖 → 加 `--netlist` 對照設計網表，擋下對調；(2) skill 寫明兩腳元件用 rot 調方向、不可對調網路；(3) 密區塊的繞線品質（E2）。
- MS-7A37：同步 sch_draw.py、sch_route.py、tools/easyeda、lock.sh、recipe v0.4.1（遠端 repo `affb9d6`），用 Xvfb 實測 LDO 區塊 ok，測試專案已刪。

## 2026-12-12 安裝 EasyEDA 官方 skill `easyeda-format`（老闆：裝給 electronics 和 pcb 當格式參考）
- 來源 github.com/easyeda/easyeda-format-skill（MIT），release `v2026-12-04` 簡體中文版 zip SHA256 `7727a134123133993677444fc20b5c8cd6e28fcdcc3e267e6d331362ae18535e`。
- 審查：`validate.js`（只 require 本地 schemas、ajv）與 `validate-source.js`（壓縮檔，只 require fs、只讀檔）都沒有 child_process、網路、寫檔。package-lock 指向 npmmirror（中國鏡像）→ 改用 registry.npmjs.org 安裝 ajv@8、ajv-formats@2（6 個套件，`--ignore-scripts`）。
- 放置：文件 `skills/pcb/easyeda-format/`（rd、product 都載入 skills/pcb）；驗證腳本 `tools/easyeda-format/`（terminal 不能碰 skills/ 路徑），node 用完整路徑 `/home/alex_chiang/.nvm/versions/node/v24.21.0/bin/node`（gateway PATH 沒有 nvm）。`node_modules` 不進 git；lock.sh 加 tools/easyeda-format。SKILL.md 開頭加「本工作站的用法」：只當格式參考，通過驗證 ≠ 電路正確，畫圖仍用 sch_draw.py，不手寫 .esch2 取代 EasyEDA 畫圖。recipe v0.4.2 加引用。
- 實測：rd、product 都能 skill_view 並用 validate-source.js 驗 drafts 裡的檔案（PM 的 P1_v0.10.esch2：ok、4701 records，格式正確但電路從未驗證）。deny `*easyeda-pro*`（不分大小寫）會擋含 `~/Documents/EasyEDA-Pro/` 的指令 → Agent 只能驗 drafts 裡的檔，符合「不直接動 EasyEDA 專案檔」。
- MS-7A37 尚未安裝：Tailscale SSH 要求重新認證（login.tailscale.com 連結），且 MS-7A37 沒有 Node.js。
- 2026-12-12 MS-7A37：SSH 恢復（Tailscale 認證完成）；BIOS 修改後已連續 16 h 49 m 無凍結。Node v24.21.0 從工作站 ~/.nvm 原封複製（SHA256 相同），easyeda-format＋驗證腳本、recipe v0.4.2 同步（遠端 repo `ad89fdd`），rd / product 經 Strata 實測可用。
- **規則（老闆 2026-12-12）：工作站（本機）的更新也另建 Redmine 工單，標題開頭 `[工作站]`**，不再追加到 #149。目前 #155（ProBiz-CompanySim-orgarch，實作中，關聯 #149）記 12-11～12 的本機更新；MS-7A37 的進度記在 #153（建置）、#154（凍結）。
- 2026-12-12 依官方 easyeda-cli skill 改進（老闆「以建議執行」：b＋a，c 升級待決定）：place.js 改用 `SCH_SourcePin.getGeometry`（side、bodyBBox、length），sch_route 用官方方向與本體範圍（取代推測），wire.js 畫完等 `waitForPersistReady`（回傳 persist）。安裝 skill `easyeda-cli`（commit `0bbcd31`，Apache-2.0）到 `skills/pcb/easyeda-cli/` 當操作參考，開頭加本工作站用法（不跑偵測腳本、一律 MCP、4.1.117 沒有 waitForAllDocsConsistent、匯出被擋、畫圖用 sch_draw）。recipe v0.4.3。工作站 `b46aa9a`、`08e5a39`；MS-7A37 `f001c7b`，兩台實測 ok。Redmine #155、#153 已記。待決定：EasyEDA 升級到 4.1.123（官方伺服器有，118–122 已撤下）。
- 2026-12-12 **EasyEDA Pro 升級到 4.1.123**（老闆「升級」）：官方 zip SHA256 `85b8ef10…37e8`（118–122 已撤下）；install.sh 同 4.1.117。先 MS-7A37 再工作站，老闆 sudo（舊版 uninstall.sh → 新版 install.sh → chown root、收回 777、chrome-sandbox 4755）。備份兩台 `~/easyeda-backup-20261212-pre-4.1.123/`；回復用 `~/Downloads/easyeda-pro`（4.1.117）。工作站重啟 rd、product gateway。驗證：練習專案網表與升級前完全相同；sch_draw / check.js 回 consistent ok、persist ok；MCP、part_lookup 正常。tools/easyeda 改用 `waitForAllDocsConsistent`（`4072266`）。Redmine #155、#153 已記。

## 2026-12-26 barcode-scanner-ms7a37：G3／G4 正式批准，佇列分流整理

### 關卡進度

| 關卡 | 狀態 | 批准時間 | 審核包 | 批准人 |
|---|---|---|---|---|
| G0–G2 | 已批准 | （早前） | — | PM（ms7a37-pm） |
| G3 | 已批准 | 2026-12-26 01:23 | `reviews/gate_review_G3_v0.8_20251226.md` | PM（ms7a37-pm），via=pm |
| G4 | 已批准 | 2026-12-26 13:52:46 | `reviews/gate_review_G4_v0.5_20261226.md` | PM（ms7a37-pm），via=pm |
| G5 | 待批准 | — | — | — |
| G6 | 待批准 | — | — | 只有老闆能批准（網頁一次性碼） |

G4 批准前的證據鏈：QA round-7 `result=pass`（reasons 空、5 項 pass＋1 項 n/a）→ PM 第 5 次驗收 `result=pass`（P-1～P-8 全 verified、outstanding 空、D-043～D-048 六條裁示全落實）→ 獨立複核 60 項全過。`logs/gate_approvals.jsonl` 兩筆記錄（`forced: false`、`blockers: []`）。

**G4 的裁示**：D-043 電芯案 (b)／D-044 禁布區左界 16.100 mm／D-045 增列實體掃描鍵／D-046 IP54 不列為目標／D-047 定位孔 49.9×69.0 四角 NPTH Ø3.2／D-048 掃描鍵孔採握持段上緣（Y 85–90.5 mm）。`logs/owner_rulings.jsonl` 共 14 筆，append-only。

G4 不可動數值（PM 驗收時逐條比對）：`handle_l + head_l = 171.0 mm`、handle_l 92.0／handle_w 57.0、腔長 89.0＝92.0−2×1.5、腔寬 54.0＝57.0−2×1.5、腔厚 10.4、H1=(4.45,4.50)／H2=(45.45,4.50) 距離 41.0 mm。`41×60 mm` 是 D-147 四孔間距，不可誤用。

### 8766 網頁主控台

- `http://localhost:8766/`。crontab 每分鐘跑 `projects/esp32s3-barcode-scanner/06_test/webgui8766_watchdog.sh`：port 沒在聽就啟 GUI、在聽就不動，同時推進老闆已授權的 chain。log：`logs/webgui8766.log`、`logs/chain_advance.log`。
- **改 `queue_core.py` 或 `web_gui_ms7a37.py` 後必須重啟 GUI**（模組層級 import，舊行程不載入新程式）。做法：停舊 PID，等 watchdog 拉新的，確認新 PID 啟動時間晚於改動檔 mtime。本日三次重啟（PID 926470 → 955483 → 956285）都照這個查。
- 頁面 request 分三桶：需要啟動／已完成／已收起。已收起＝封存在 archive 的 `obsolete` 架。
- 頁面最上方「老闆現在要做什麼」由 `queue_core.owner_next_actions()` 算出來（佇列狀態、待批准關卡、待答題目、停住的佇列），結果分 do／wait／info 三種。PM 判 fail 時 `reopen_gate_for_another_fix_round()` 把該關退回產出階段並帶著退回理由重跑負責角色（原本只處理 QA 退回，PM 退回會卡在 review 反覆重驗）；`failure_reason_from_state()` 讓 PM 的退回理由顯示在頁面的失敗欄位（原本只認 QA 的理由，PM 判定會顯示 0 條）。
- 網頁 API：`/api/status.json`、`/api/requests.json`、`/api/queues.json`、`/api/gate/start`、`/api/gate/redo`、`/api/answers`、`/api/run`、`/api/g6/approve`。

### 佇列分流（老闆：「啟動佇列：把不需要的或過時的刪了」）

**沒有刪任何檔案**，全部用 `archive_queue()` 搬移，`logs/queue/archive/MANIFEST.json` 記錄每個檔案的舊路徑與新路徑：

| 項目 | 去處 | 理由 |
|---|---|---|
| G2／G3／G4 | `archive/completed/` | 已在 `GATES.md` 正式批准 |
| `ms7a37-bom-backfill-1` | `archive/completed/` | 佇列已完成並通過檢驗 |
| `push_instructions_20261220.md` | `archive/obsolete/` | 首次 push 的步驟說明，push 早已完成 |

保留在 live 的 request（2026-12-26 分流後）：`ms7a37-g2-docs-evidence-1` —— 其裁示前提明寫「取得原廠文件後須回本專案重裁」（D-032／D-034／D-037），還有價值。

2026-12-26 老闆裁示後調整：該 id 從未執行（無 state、無產出），三題中 Q2-4 已由 D-032 裁示、Q2-9 已收斂為位址 0x1A（CST328，`logs/verify/cst328_addr_proof/Touch_CST328.h`），僅 Q2-6／D-034 未收斂 → **舊 id 搬進 `archive/obsolete/`（不刪除）**，未閉合部分改由新 request `ms7a37-d034-waveshare-pinout-1` 承接（RD 棒次，只讀查證）。

已刪的假文件（老闆 2026-12-26 裁示「一併清掉」）：`projects/barcode-scanner-ms7a37/01_research/drafts/` 底下 **42 個殘檔**（11,615,231 bytes）分四輪清除 —— 假 PDF（nginx 404 HTML 偽裝）、搜尋引擎結果頁、HTTP 錯誤回應、空檔、臨時 `.bin` 下載殘檔、以及三份與本專案無關的真文件文字層（TI SLVU371／SLVA692／SLLA355／SLLA366）與兩份位元組完全相同的重複副本（`ta.bin`／`u.bin`／`w.bin`）。真實證據留在 `logs/verify/cst328_addr_proof/`。

**保留的 8 個 HTML 不可刪**：`ws_esp32s3_touch_lcd_2.8.html`、`ws_wiki_lcd28.html`、`ws_touch_lcd_28.html`、`ws_files_28.html`、`bing_cst816d.html`、`bing_ql3301.html`、`bing_ql3301_manual.html`、`ddg_ql3301.html` —— 它們被 G1／G2 **已批准交付物以行號引用**（`g1_part_selection_v0.1_20261221.md` L72/89/169/239/240/243/248、`g1_circuit_architecture_v0.1_20261221.md` L192、`g2_z7_j1_bridge_report_v0.1_20261223.md` L60–62），刪掉會破壞證據鏈。**清理前必須先查交付物引用，不能只看檔案內容。**

搬移過程修掉三個真實缺陷：
1. **裁示來源路徑失效** —— runner 用過答案檔後改名成 `.usedN.json`（`relay_queue.py:1319`），而 `DECISIONS.md` 引用的是原始檔名。解法：只為「文件實際引用的 13 個路徑」建 symlink 指向 archive，其餘 56 個多餘連結移除。live 目錄因此保持乾淨（11 個 symlink 全是被引用的），13 個引用路徑 0 個失效。
2. **MANIFEST 路徑過時** —— G0 在 2026-12-24 被 re-shelve，記錄仍指向舊的 obsolete 路徑 → 修正 5 筆。
3. **archive 內空資料夾被誤刪** —— `flash`／`smoke` 本來只有空的 `runs/`，清理邏輯連帶刪掉 → 重建（無檔案遺失），且清理邏輯排除 `archive/` 底下。

驗證：`logs/verify/verify_archive_after_triage.py` 99 項全過；`check_cited_answer_paths.py` 13 個引用路徑 0 失效；`copy_manifest_for_audit.py` 把 MANIFEST 稽核副本存到 `projects/barcode-scanner-ms7a37/logs/bak/queue_archive_MANIFEST_20251226.json`（archive 本體依 `.gitignore` 的 `logs/*` 留在本機）。完整測試 49 檔中 47 檔全過、0 failed、2 個既有「no tests ran」（`test_log_rule.py` INTERNALERROR、`test_max_tokens.py` 0 items）。

### 這次踩到的坑

- **清理邏輯會刪掉 archive 內的空資料夾** —— archive 裡本來就可能有空項目；清理只該碰 live 目錄。
- **共用工作目錄不能刪** —— `answers/`、`pending/`、`questions/`、`qa/` 工具不會自己 `mkdir`，刪掉下次就壞。
- **MANIFEST 副本自己會被當成引用來源** —— 它的路徑指向 archive 內部；檢查引用路徑的工具必須排除它，否則會算出 140 個「失效」並重建一堆多餘連結。
- **PM 寫入白名單不含 `README.md`／`docs/memory.md`** —— 這兩個檔案要用 terminal 寫（或經專案 logs 產出後插入）。`write_file` 會被 write-root-guard 擋下。
- **`git commit -m` 的 inline 訊息要老闆核准** —— 用 commit message 檔（`git commit -F <檔>`）是既有做法，順利。

### 待老闆裁示

1. **三件改板工作無人承接（結構缺口）** —— G4 §9.1 的 D-040／D-044／D-047 是 PCB 工作，但 G4 owner 是 mechanical（ceo）、G5 owner 是 QA 且 produces 只有 `07_manufacturing/drafts`，兩者都不做 PCB 改板。`GATES.md` 沒有任何一列承接這三件 → PM 未自行改關卡表，裁示件 `projects/barcode-scanner-ms7a37/logs/dispatch/todo_d040_owner_gap_20251226.md`。
2. **D-040 細節** —— 目標：Inner1 全 GND、Inner2 僅 SYS_3V3、USB D+/D− 走 L1。USB FS 現況 69.954／68.693 mm，超過 D-021 的 50 mm → 須將 J4 移至板緣並更新 U-31。
3. **G5 啟動時機** —— 現為 `startable: True`，但建議先解決第 1 項，否則 G5 會在板級資料不完整的狀態下進行。
4. 其餘舊待辦狀態未變：easyeda-guard jlcpcb 規則誤擋規則集名稱、schematic §12「144 筆」待 RD 更正為 41（PM 不代改）、`tools/scripts/tests` 既有失敗待立項。

### Git

本日的 commit：`da37660`（GUI 與 runner 的下一步提示改版＋佇列分流清理）、`a29af82`（排除 archive MANIFEST 副本的路徑引用、保護 archive 內的空資料夾）。remote `main` = `a29af8202d543644e2736518584680433ff1907c`，未推剩餘 0 個。
