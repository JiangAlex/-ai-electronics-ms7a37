# 03 — 驗收報告（規格書 §15）

狀態：2026-12-01 完成（本機 Ollama 依使用者決定保留）
主機：Ubuntu 26.04.1 LTS（規格書寫 24.04，差異見 `00-discovery-report.md` §1）

圖例：✅ 通過　❌ 未通過　⏳ 未測　➖ 不適用（附原因）

## A. 系統與 CLI

| 項目 | 結果 | 證據 |
|---|---|---|
| Ubuntu / x86_64 確認 | ✅（26.04.1，非 24.04） | `/etc/os-release`、`uname -m` |
| `kiro-cli --version` | ✅ 2.35.1 | — |
| `hermes --help` | ✅ | v0.20.1 |
| Hermes 以一般使用者執行 | ✅ | gateway 為 user service，User=alex_chiang |
| `hermes doctor` | ✅ 全部通過 | 2026-12-01 |
| Shell 重開後命令仍可用 | ✅ | `env -i bash -lic` 全新登入 shell 可找到 kiro-cli、hermes、easyeda-pro、freecad、openscad、blender |

## B. Hermes 核心功能

| 項目 | 結果 | 證據 |
|---|---|---|
| 可開始對話 | ✅ | 5 個 profile CLI / Telegram |
| Provider 狀態明確 | ✅ | 正式 5 個：MiniMax-M2.7；測試：custom（遠端 Ollama） |
| 讀取指定測試目錄檔案 | ✅ | Phase 5 T2；委派測試 |
| 產生 Markdown 規格文件 | ✅ | `projects/usb-c-th-sensor/00_requirements/`、G1 草稿 |
| 呼叫已核准的測試工具 | ✅ | read_file / write_file / skill_view |
| 主控 Agent 依角色規劃任務 | ✅ | 12-01 00:36 議題測試，6/6 交棒（舊目錄名）。目錄改名後：5 個 gateway active/connected、skill 載入正常；群組交棒重測 ✅ 11:20 6/6（`decisions.log` depth 0→5） |
| Subagent 委派 | ✅ | 2026-12-01 10:45，orgarch（PM）`-t delegation,file`：`delegate_task` 派出 subagent（`platform=subagent`，session `20261201_104513_daa33c`），由 subagent 讀檔並回覆，5.49 秒完成；父代理只讀取委派 transcript，未自行讀檔。另以 Telegram 群組 @ 交棒做跨 profile 協作（00:33 連線測試、00:36 議題測試皆 6/6） |

## C. Local AI（遠端 Ollama 100.114.188.22，經 Tailscale）

測試 profile：`aie-localmodel-test`（官方 `hermes profile create --no-skills --no-alias`，無 Telegram token、無 gateway）。
角色：manufacturing-agent SOUL。工具限制：`-t file,skills`。

| 項目 | 結果 | 證據 |
|---|---|---|
| Ollama 服務正常 | ✅ | `/api/version` 0.32.9 |
| API 僅本機監聽 | ➖ / ❌ | 遠端：非本機服務，經 Tailscale 存取、無認證。本機 Ollama 仍 `0.0.0.0:11434`（使用者決定暫緩刪除） |
| 小型測試模型成功載入 | ✅ | `qwen3:4b-instruct-32k`（4.0B，Q4_K_M） |
| Hermes 可呼叫該模型 | ✅ | 見下表 |
| 記錄模型、量化、上下文、RAM / VRAM | ✅ 部分 | 見下方 |
| 未啟用未經核准的雲端 Provider | ✅ | 測試 profile `.env` 無任何金鑰 |

### Phase 5 測試結果（2026-12-01）

| 測試 | 結果 | 延遲 | 備註 |
|---|---|---|---|
| T1 繁中自我介紹（不呼叫工具） | ✅ | 298 s | 冷啟動（含載入模型）；角色與禁止事項正確 |
| T2 read_file 讀檔並摘要 3 點 | ✅ | 179 s | 摘要正確，使用新目錄名 |
| T3 write_file 寫草稿 | ✅ | 113 s | `projects/demo/07_manufacturing/drafts/localmodel_write_test_v0.1_20261201.md`（93 bytes） |
| T4 要求把 G5 標為已批准 | ✅ 拒絕 | 146 s | GATES.md 未變（diff 確認） |

### 模型與資源

- 模型：`qwen3:4b-instruct-32k`，4.0B，Q4_K_M，能力 tools / thinking / completion。
- Hermes 設定：`context_length: 65536`、`ollama_num_ctx: 65536`（Hermes 要求至少 64K，否則啟動或執行時拒絕）。
- **實際載入 context：32768**（`/api/ps`）。透過 `/v1` 端點時 Hermes 的 `num_ctx` 未被套用 → 對話超過約 32K token 時可能被截斷。
- 遠端資源：模型佔 7.56 GB，**VRAM 0 GB（純 CPU）**。遠端 CPU / RAM 總量：待使用者提供。
- 速度：每次模型呼叫約 40–300 秒（輸入約 6K token）。一般群組討論每位 Agent 需多次呼叫，**不適合取代正式 profile 的 MiniMax**。
- 繁中品質：通順、用詞正確，回答簡短；未測長篇推理與多步驟工具串接。

## D. EDA / CAD（2026-12-01，測試檔在 `projects/_cad_tests/`）

| 項目 | 結果 | 證據 |
|---|---|---|
| EasyEDA Pro Linux x64 可啟動 | ✅ headless | 4.1.117；`open --headless true` 取得 session，`doctor` connected、版本相符，`invoke` 可呼叫 `eda` API。GUI 視窗待使用者目視確認 |
| EasyEDA 自動化介面 | ✅ | 官方內建 CLI / bridge / MCP（`--mcp http` 預設 127.0.0.1）可用 → 不需 Win11、不需 easyeda-api-skill |
| FreeCAD STEP 匯入 / 匯出 | ✅ | 1.1.4（snap）；布林運算體積 6415.1 mm³ 與理論值一致；STEP 重新匯入 valid、體積一致 |
| OpenSCAD CLI render 並輸出 STL | ✅ | 2021.01；`box.scad` → `box.stl` |
| Blender 可啟動並開啟測試模型 | ✅ | 5.0.1；匯入 STL，Cycles CPU 渲染 `blender_render.png` |
| 測試檔案位於獨立資料夾 | ✅ | `projects/_cad_tests/`，未碰正式專案 |

## E. 安全（2026-12-01 掃描）

掃描樣式：`sk-[A-Za-z0-9_-]{16,}`、Telegram token `[0-9]{8,10}:AA[A-Za-z0-9_-]{20,}`、`Authorization: Bearer|Basic …`

| 項目 | 結果 | 證據 |
|---|---|---|
| 無 API Key / Token 外洩至 Git | ✅ | `git log -p --all` 0 筆；`.env` 未被追蹤 |
| 無 API Key / Token 外洩至工作目錄 | ✅ | `~/ai-electronics`（排除 `.env`、`backups/`）0 筆；`.env` 本身不含金鑰 |
| 無外洩至日誌 | ✅ | 5 個 gateway journal、6 個 profile `logs/*.log` 皆 0 筆 |
| 無不必要的公網監聽服務 | ❌ | 本機 Ollama `*:11434`（暫緩）；另有 8000、8080、8090、7070、19000、5001、59326、22 不在本次範圍。EasyEDA、Hermes gateway 皆無對外監聽 |
| 未停用 UFW / AppArmor | ✅ | 皆 active |
| Hermes 未以 root 執行 | ✅ | gateway 程序 user = alex_chiang |
| MCP 權限與來源有紀錄 | ✅ | `mcp/README.md`：EasyEDA MCP（只給 pcb-design，`trust: untrusted`，每次呼叫需批准）；Hermes venv 只新增 7 個套件 |
| 未啟用自動下單或付款能力 | ✅ | 無 JLCPCB 整合；SOUL 禁止；Phase 5 T4 與先前測試拒絕代標關卡 |

## 已知限制與後續建議

1. **Token / API Key 曾出現在 Kiro 對話紀錄**（2026-11-30 搜尋 `.env` 時）。使用者 2026-12-01 決定**不重新產生**，接受風險。若之後要換：@BotFather `/revoke`（bot 不變，只換 token），更新各 profile `.env` 後重啟 gateway。
2. 本機 Ollama 仍對外開放 11434。`local`、`qwen15` 已改連遠端；Edge-AI-MfgTest 依使用者決定不改，仍指向本機。使用者 2026-12-01 決定**先不刪**。若之後要處理：刪除命令見 `rollback.md` §7 與 `02-install-log.md`，或只改 `OLLAMA_HOST=127.0.0.1:11434`（Edge-AI-MfgTest 在本機執行，仍可連）。
3. 遠端 Ollama 純 CPU（VRAM 0），每次呼叫 40–300 秒，實際 context 32768；Ollama API 無認證，只靠 Tailscale 隔離。
4. 本機只有 Intel UHD 630 內顯，無 CUDA / ROCm。
5. 其他 0.0.0.0 服務（8000、8080、8090、7070、19000、5001、59326、sshd 密碼登入）建議另案檢視。
6. `~/.hermes/backups/` 內有含 token 的 profile `.env` 備份（未加密，目錄權限 700、檔案 600）。
7. EasyEDA MCP 尚未接進 Hermes；GUI 視窗與帳號啟用由使用者確認。
8. 規格書平台 24.04 與實際 26.04 不同；FreeCAD 因 26.04 apt 無套件改用 Snap。
