# 00 — Phase 0 Discovery 報告（唯讀盤點）

依據：`docs/Kiro_CLI_Hermes_Ubuntu24_04_Deployment_Requirements.md` §5
盤點日期：2026-12-01
執行者：Kiro CLI（kiro-cli 2.35.1）
盤點方式：只讀指令，未安裝、移除或修改任何系統設定。

## 1. 與規格書的平台差異

| 項目 | 規格書 §2 | 實際 | 影響 |
|---|---|---|---|
| 作業系統 | Ubuntu 24.04 LTS | **Ubuntu 26.04.1 LTS（resolute）** | 套件版本與可用性以 26.04 為準（見第 7 節）。其餘要求照規格書執行。 |
| 主機型態 | 實體主機 x86_64 | 實體主機 x86_64 | 一致 |
| Ollama | 本機，評估後安裝 | 本機原有一套（將刪除）；改用 Tailscale 上的 100.114.188.22 | §10.2 允許經 VPN 存取遠端，需記錄核准 |

## 2. 作業系統與硬體

| 項目 | 實際值 |
|---|---|
| OS | Ubuntu 26.04.1 LTS |
| Kernel | 7.0.0-43-generic |
| 架構 | x86_64 |
| CPU | Intel Core i5-10400 @ 2.90GHz，12 執行緒 |
| RAM | 30 GiB（盤點時可用約 23 GiB） |
| GPU | Intel UHD Graphics 630（CometLake-S GT2）內顯；**無 NVIDIA / AMD，無 CUDA / ROCm** |
| 磁碟 | NVMe（SanDisk SN530 系列）233G，已用 178G（81%），**剩 44G** |
| 桌面 | X11 + XFCE |
| 網路 | Tailscale 啟用，本機 100.82.234.117 |

硬體限制：只能 CPU 推論；本機不適合跑 7B 以上模型。磁碟剩 44G，CAD 軟體約 3–5 GB 可容納，大模型不放本機。

## 3. 使用者與權限

| 項目 | 實際值 |
|---|---|
| 使用者 | alex_chiang（一般使用者） |
| sudo | 需要密碼（`sudo -n true` 失敗）→ 需 sudo 的步驟由使用者自行在終端機執行 |
| Shell | /bin/bash |
| systemd linger | yes（既有設定，Hermes gateway user service 依賴它） |

## 4. 已安裝軟體與版本

| 軟體 | 狀態 / 版本 | 路徑 / 來源 |
|---|---|---|
| kiro-cli | 2.35.1 | ~/.local/bin/kiro-cli |
| Hermes Agent | v0.20.1（2026.8.13），`hermes doctor` 全部通過 | ~/.hermes/hermes-agent（venv，Python 3.11.15） |
| git | 2.53.0 | apt |
| python3 | 3.14.4 | apt（系統 Python，不直接 pip install） |
| pipx | 1.8.0 | apt |
| node / npm | v24.21.0 / 11.19.0 | nvm（~/.nvm） |
| docker | 29.1.3 | apt |
| snapd | 2.78 | apt |
| sqlite3 / curl / jq | 3.46.1 / 8.18.0 / 1.8.1 | apt |
| ollama（本機） | 已安裝，systemd 服務，User=ollama | /usr/local/bin/ollama（**將刪除**） |
| uv / tree / flatpak | 未安裝 | — |
| FreeCAD / OpenSCAD / Blender / EasyEDA Pro / KiCad | 未安裝 | — |

## 5. 安全狀態

| 項目 | 狀態 |
|---|---|
| UFW | active（詳細規則需 sudo，未讀取） |
| AppArmor | active |
| Hermes 執行身分 | 一般使用者 alex_chiang，非 root |

### 對外監聽的 port（非 127.0.0.1）

| 位址 | 程式 | 本次處理 |
|---|---|---|
| `*:11434` | 本機 Ollama（`OLLAMA_HOST=0.0.0.0:11434`，違反 §0.2-8、§10.2） | **Task 3 刪除** |
| 0.0.0.0:8000 | uvicorn（cs-system） | 不在範圍，列為安全建議 |
| 0.0.0.0:8090 | python | 不在範圍，列為安全建議 |
| 0.0.0.0:19000 | python | 不在範圍，列為安全建議 |
| 0.0.0.0:7070 / [::]:7070 | （非本使用者程式，未識別） | 不在範圍，列為安全建議 |
| 0.0.0.0:8080 / [::]:8080 | （非本使用者程式，未識別） | 不在範圍，列為安全建議 |
| *:5001 | （非本使用者程式，未識別） | 不在範圍，列為安全建議 |
| 0.0.0.0:59326 / [::]:59326 | （未識別） | 不在範圍，列為安全建議 |
| 0.0.0.0:22 / [::]:22 | sshd（Hermes 安全稽核提示密碼登入為預設開啟） | 不在範圍，列為安全建議 |
| 100.82.234.117:48409、Tailscale IPv6 | tailscaled | 正常 |

Hermes gateway 本身不開任何監聽 port（Telegram 用 polling）。

## 6. 既有 Hermes 設定與專案

- 5 個 profile：orgarch（PM）、orgarch-rd（electronics）、orgarch-product（pcb）、orgarch-ceo（mechanical）、orgarch-qa（manufacturing），模型 MiniMax-M2.7（雲端，使用者先前核准）。
- gateway：`hermes-gateway-<profile>.service`（systemd user service，官方 `hermes gateway` 產生），另有 drop-in `relay-depth.conf`（`BOT_RELAY_MAX_DEPTH=5`）。
- 備份：`~/.hermes/backups/orgarch-migration-20261130_233609/`（含 `restore.sh`）。
- 專案目錄：`~/ai-electronics/`（Git），既有專案 `demo`、`usb-c-th-sensor`。
- 目錄結構與規格書 §13 不同 → Task 2 改名。

## 7. Ubuntu 26.04 套件可行性（官方來源，2026-12-01 查證）

| 軟體 | 26.04 安裝方式 | 版本 | 結論 |
|---|---|---|---|
| EasyEDA Pro | 官方 `easyeda-pro-linux-x64-4.1.117.zip`（easyeda.com/page/download），需 kernel ≥ 4.9、64 位元、顯示卡、RAM ≥ 8GB | 4.1.117 | ✅ 可裝。官方 FAQ 已知問題：Linux 版最大化時右上角偏移 |
| EasyEDA API | `easyeda-api-skill`（Node bridge，localhost 49620–49629）＋ EasyEDA 擴充 `run-api-gateway` | — | ⚠️ Linux 用戶端是否支援擴充需實測；失敗才評估 Win11 |
| FreeCAD | **26.04 apt 無**（只有 22.04、26.10、開發版）；官方 Snap stable、GitHub 1.1.4 下載檔 | 1.1.4 | ✅ 用 Snap（snapd 已裝） |
| OpenSCAD | 26.04 apt（universe） | 2021.01-11 | ✅ apt |
| Blender | 26.04 apt（universe） | 5.0.1 | ✅ apt |
| KiCad（選配） | 26.04 apt / 官方 AppImage | 9.0.8 / 10.0.8 | ✅ 可裝，本次不裝 |

## 8. 遠端 Ollama（100.114.188.22，Tailscale 節點 `ml10gen9`）

查詢方式：`curl http://100.114.188.22:11434/api/version`、`/api/tags`、`/api/show`（唯讀）。

- Ollama 版本：0.32.9
- 目前載入中的模型（`/api/ps`）：無

| 模型 | 參數 | 量化 | 大小 | 能力（/api/show） | Context |
|---|---|---|---|---|---|
| qwen3:4b-instruct-32k | 4.0B | Q4_K_M | 2.5 GB | tools, thinking, completion | num_ctx 32768（模型上限 262144） |
| qwen3:4b-instruct | 4.0B | Q4_K_M | 2.5 GB | tools, thinking, completion | 預設 |
| qwen2.5:7b | 7.6B | Q4_K_M | 4.68 GB | completion, tools | 32768 |
| qwen2.5:3b | 3.1B | Q4_K_M | 1.93 GB | 未查 | — |
| qwen2.5:1.5b | 1.5B | Q4_K_M | 0.99 GB | 未查 | — |
| gemma4:12b | 11.9B | Q4_K_M | 7.56 GB | 未查 | — |
| bge-m3:latest | 566.7M | F16 | 1.16 GB | embedding | — |

遠端主機硬體（CPU / RAM / GPU / VRAM）：**待使用者提供**（本機 SSH 金鑰無權限登入，未嘗試其他方式）。

Phase 5 測試首選：`qwen3:4b-instruct-32k`（支援 tools，已設 32k context）。

## 9. 風險與待決事項

1. 規格書平台寫 24.04，實際 26.04 → 文件已註明，FreeCAD 改用 Snap。
2. 本機 Ollama 對外開放 11434 → 使用者已核准刪除（含 7 個模型）。
3. sudo 需要密碼 → 安裝與刪除步驟由使用者在終端機執行。
4. EasyEDA Linux API 支援未知 → 實測，失敗再評估 Win11。
5. 遠端 Ollama 只經 Tailscale 存取，未加認證；Ollama API 本身無認證 → 記錄為已知限制。
6. 其他 0.0.0.0 監聽服務不在本次範圍 → 列入安全建議。
7. 先前對話紀錄曾出現 Telegram token 與 MiniMax API Key 明文 → 建議重新產生。
