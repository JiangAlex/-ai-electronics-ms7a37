# 01 — 安裝計畫與核准紀錄

依據：`docs/Kiro_CLI_Hermes_Ubuntu24_04_Deployment_Requirements.md`
實際平台：Ubuntu 26.04.1 LTS（規格書寫 24.04，差異見 `00-discovery-report.md` §1）

## 核准紀錄

| 日期 | 項目 | 使用者決定（原話摘要） |
|---|---|---|
| 2026-11-30 | 部署位置 | 本機 Linux，沿用 orgarch 5 個 profile（1=a, 2=a） |
| 2026-11-30 | 模型 | 沿用 MiniMax-M2.7（3=a） |
| 2026-11-30 | 角色對應 | orgarch=PM、rd=electronics、product=pcb、ceo=mechanical、qa=manufacturing（2:a） |
| 2026-11-30 | 舊記憶 | 備份後清空（2:a） |
| 2026-12-01 | approvals | 「先用第三個」：維持 manual，討論時選「本 session 允許」 |
| 2026-12-01 | 改以新規格書為準 | 「以 Kiro_CLI_Hermes… 為主」 |
| 2026-12-01 | Ollama | 「Ollama 不在本機在 100.114.188.22」 |
| 2026-12-01 | 目錄 | 「B：要改名」 |
| 2026-12-01 | CAD 平台 | 「查 26.04 的套件是否支援或是需要另一台 Win11」→ 查證後同意 |
| 2026-12-01 | 本機 Ollama | 先說「刪除」並同意不備份模型（1:可以）；發現 `local`、`qwen15`、Edge-AI-MfgTest 仍指向本機後改為「c：先不刪」 |
| 2026-12-01 | Phase 5 | 「2:a」接遠端，先用 1 個測試 profile |
| 2026-12-01 | FreeCAD | Snap（2:可） |
| 2026-12-01 | CAD 安裝 | 使用者自行執行 sudo 命令，回報「Task 5：完成」 |
| 2026-12-01 | local、qwen15 profile | 「以建議」：改連 100.114.188.22（已完成） |
| 2026-12-01 | Telegram token / MiniMax Key 重新產生 | 「不換」：維持原 token 與 Key，接受風險 |
| 2026-12-01 | Edge-AI-MfgTest `OLLAMA_HOST` | 「不改」：維持指向本機 |
| 2026-12-01 | 本機 Ollama | 「先不刪」：保留服務與模型，11434 維持對外開放 |
| — | KiCad | 選配，未核准，未安裝 |

## 階段計畫與狀態

| 階段（§16） | 內容 | 狀態 |
|---|---|---|
| Phase 0 | Discovery | ✅ `00-discovery-report.md` |
| Phase 1 | 基礎套件 | ✅ 既有（git、python3、pipx、node v24、docker、snapd）；未加裝 uv / tree（未需要） |
| Phase 2 | Kiro CLI | ✅ 既有 2.35.1 |
| Phase 3 | Hermes | ✅ 既有 v0.20.1，doctor 通過 |
| Phase 4 | Agent 角色 | ✅ 5 個 profile + `agents/*.md` |
| Phase 5 | Ollama / Qwen | ✅ 遠端 100.114.188.22 測試 profile；⏸ 本機 Ollama 依使用者決定保留 |
| Phase 6 | EDA / CAD | ✅ EasyEDA Pro、FreeCAD、OpenSCAD、Blender |
| Phase 7 | MCP / Skills | ✅ 1 個自建 skill；MCP 無（見 `mcp/README.md`） |
| Phase 8 | 目錄與 Git | ✅ §13 結構 |
| Phase 9 | 備份與常駐 | ✅ `tools/scripts/backup.sh`、`restore.sh`、gateway user service |
| Phase 10 | 驗收 | ✅ `03-validation-report.md` |
