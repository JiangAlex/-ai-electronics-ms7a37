# 回復方式（rollback）

依影響範圍由小到大。執行前先確認目前狀態，並先跑 `tools/scripts/backup.sh`。

## 1. 工作站資料與目錄結構

- 回到某次 commit：`cd ~/ai-electronics && git log --oneline`，再 `git revert <commit>`（保留歷史）。
- 目錄改名（2026-12-01 commit `bb0346b`）：`git revert bb0346b`，之後執行第 2 節重新套用 profile。
- 資料備份：`backups/ai-electronics-<時間>.tar.gz`（含 `.sha256`），解壓即可。

## 2. 5 個 Hermes profile 的角色設定

- 重新產生並套用：
  ```
  cd ~/ai-electronics
  ~/.hermes/hermes-agent/venv/bin/python tools/scripts/gen_agents.py souls
  ~/.hermes/hermes-agent/venv/bin/python tools/scripts/gen_agents.py apply orgarch --group
  for p in orgarch-rd orgarch-product orgarch-ceo orgarch-qa; do ~/.hermes/hermes-agent/venv/bin/python tools/scripts/gen_agents.py apply $p; done
  for p in orgarch orgarch-rd orgarch-product orgarch-ceo orgarch-qa; do systemctl --user restart hermes-gateway-$p; done
  ```
- 單一 config：每次 `apply` 會留下 `~/.hermes/profiles/<p>/config.yaml.bak.<時間>`，複製回去後重啟該 gateway。
- `.env`：`~/.hermes/profiles/<p>/.env.bak.<時間>`。

## 3. 回到改造前的 orgarch（組織架構顧問）

```
~/.hermes/backups/orgarch-migration-20261130_233609/restore.sh --dry-run   # 先看
~/.hermes/backups/orgarch-migration-20261130_233609/restore.sh
```
會停 5 個 gateway、把目前 profile 改名為 `*.pre-restore-<時間>`、還原 profile 與 state.db 快照、unit 檔，再重啟。

## 4. relay 轉手上限 drop-in

```
rm ~/.config/systemd/user/hermes-gateway-orgarch*.service.d/relay-depth.conf
systemctl --user daemon-reload
for p in orgarch orgarch-rd orgarch-product orgarch-ceo orgarch-qa; do systemctl --user restart hermes-gateway-$p; done
```
注意：移除後上限回到 4，群組最後交回 PM 那一步會被擋。

## 5. 測試 profile

```
~/.hermes/hermes-agent/venv/bin/hermes profile delete aie-localmodel-test
```

## 6. CAD 軟體（需 sudo）

| 軟體 | 移除 |
|---|---|
| EasyEDA Pro | `cd ~/Downloads/easyeda-pro && sudo bash uninstall.sh`（使用者資料在 `~/.config/EasyEDA-Pro`、`~/Documents/EasyEDA-Pro`，需要時另外刪） |
| FreeCAD | `sudo snap remove freecad` |
| OpenSCAD / Blender | `sudo apt remove openscad blender && sudo apt autoremove` |

## 7. 本機 Ollama

目前**未刪除**（使用者決定暫緩）。若之後刪除又要重裝：依官方 `https://ollama.com/download/linux` 安裝；模型可從 100.114.188.22 對應的名稱重新 `ollama pull`。若只想停止對外開放，改 `override.conf` 為 `OLLAMA_HOST=127.0.0.1:11434` 後 `sudo systemctl daemon-reload && sudo systemctl restart ollama`。

## 8. 規格書文字

`~/Documents/Hermes_AWS_Deployment_Requirements.md.bak.20261130_233355`。

## 2026-12-07：5 個正式 profile 從本地 Qwen4 回復 MiniMax

```bash
for p in orgarch orgarch-rd orgarch-product orgarch-ceo orgarch-qa; do
  cp ~/.hermes/profiles/$p/config.yaml.bak-minimax-20261207 ~/.hermes/profiles/$p/config.yaml
  systemctl --user restart hermes-gateway-$p
done
# 遠端服務不用時：ssh alex_chiang@100.70.162.36 '~/llm/serve.sh stop'
```
`.env` 多出的 `LOCAL_LLM_API_KEY` 不影響 MiniMax，可保留。
