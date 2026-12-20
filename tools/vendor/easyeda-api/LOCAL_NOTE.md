# 本機說明（Kiro 2026-12-14，Redmine #155／#156）

這份是 EasyEDA 官方 AI SKILL（easyeda-api）的**文件部分**，只當 API 參考。

- 不使用 WebSocket bridge：`scripts/bridge-server.mjs`、`bridge-watchdog.sh`、`package*.json`、`node_modules/` 沒有複製。
- Agent 呼叫 EasyEDA 一律照舊用 EasyEDA MCP（`easyeda-pro --mcp stdio`）與 `tools/scripts/sch_draw.py`。
- SKILL.md 裡「啟動 bridge」「安裝 run-api-gateway 擴充」的步驟不要執行（封鎖規則 `*bridge-server*`、`*bridge-watchdog*` 也會擋）。
