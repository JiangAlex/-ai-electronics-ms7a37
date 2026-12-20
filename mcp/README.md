# MCP Server 清單

規格書 §12：每個 MCP Server 都要記錄來源、版本、權限、啟動方式、網路需求、可存取資料，並經老闆核准才能啟用。

## 已啟用

| Server | 給誰 | 來源 / 版本 | 啟動 | 網路 | 權限 | 核准 |
|---|---|---|---|---|---|---|
| `easyeda` | orgarch-rd（electronics，原理圖，2026-12-08 起）、orgarch-product（pcb-design，PCB） | EasyEDA Pro 官方客戶端 `/opt/apps/easyeda-pro`，4.1.117.3627a1cf | gateway 以 stdio 啟動 `easyeda-pro --mcp stdio`；15 分鐘無呼叫自動回收 | 無對外監聽 port | 3 個工具 `help` / `discover` / `call`；**`call` 可執行任何 EasyEDA CLI 指令（含 `invoke` 任意 JavaScript）**。`trust: untrusted` → 每次呼叫都要老闆批准 | 2026-12-01 老闆選擇給完整 call 權限 |

Hermes 端需要的套件（Hermes venv，`--no-deps` 安裝）：`mcp==1.28.1`、`httpx-sse==0.4.3`、`sse-starlette==3.3.2`、`jsonschema==4.26.0`、`jsonschema-specifications==2025.9.1`、`referencing==0.37.0`、`rpds-py==0.30.0`。

設定來源：`tools/scripts/gen_agents.py` 的 `MCP_SERVERS`；角色用 `"mcp": [...]` 指定。

## 不採用

| 候選 | 原因 |
|---|---|
| easyeda-api-skill（Node bridge） | 官方客戶端已內建同等 CLI / bridge / MCP |
| 唯讀轉接腳本 `easyeda_query.py` | Kiro 建議方案；老闆選擇 MCP。若之後要收回寫入能力，可改用此方案 |

## 注意

- EasyEDA MCP 工具沒有 `readOnlyHint`，Hermes 無法分辨唯讀 / 寫入。2026-12-08 起改用 `trust: full` ＋ `tools/plugins/easyeda-guard`（pre_tool_call 依指令與程式碼內容決定放行 / 擋下 / 要批准，並記錄每筆呼叫）；`untrusted` 會每次都問且記不住 always。外掛載入失敗時 `trust: full` 沒有防護，所以 `gen_agents.py apply` 會強制連結並啟用外掛，重啟後要檢查 log 有 `easyeda-guard`。
- 改成 `trust: full` 會讓 pcb-agent 不經批准就能改 EasyEDA 設計，不建議。
