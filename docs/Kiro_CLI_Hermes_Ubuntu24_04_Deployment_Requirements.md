# Kiro CLI 部署 Hermes Agent：完整需求與執行規格

文件版本：1.0  
建立日期：2026-11-30  
目標平台：Ubuntu 24.04 LTS（實體主機，x86_64 Intel / AMD）  
執行者：Kiro CLI（`kiro-cli`）  
最終系統：Hermes Agent 作為 AI 電子產品研發主控中心

---

## 0. 給 Kiro CLI 的最高優先指示

你是本文件指定的部署工程代理。請依照本文件，在目前這台 Ubuntu 24.04 LTS 實體 x86_64 主機上，檢查環境、提出計畫、安裝與設定 Hermes Agent 及必要軟體，最後完成驗收與交接。

### 0.1 名詞定義（不可混淆）

- **Kiro CLI**：本次執行部署工作的 CLI 工具，命令名稱為 `kiro-cli`。它不是 AWS CLI，也不是要求你建立 AWS 雲端資源。
- **Hermes Agent**：由 Nous Research 維護的 AI Agent 系統，是部署完成後長期使用的主控 Agent。
- **Subagent / Bot / Skill / MCP**：Hermes 的任務委派及工具擴充機制。請依目前官方 Hermes 文件中實際存在的功能與指令設定，不得自行假設不存在的命令或設定格式。
- **Ubuntu 主機**：本次所有核心軟體安裝目標。這是一台實體 Ubuntu 主機，不是 EC2、VPS、WSL 或 Docker-only 環境。

### 0.2 執行原則

1. 先檢查，再計畫，再安裝。不得一開始就大量修改系統。
2. **Phase 0 Discovery** 只讀取資訊，不安裝、不移除、不修改設定。
3. Discovery 完成後，輸出安裝計畫、套件清單、磁碟空間需求、可能的重啟項目與風險，等待使用者明確批准後才進行系統變更。
4. 不得自行購買服務、啟用付費訂閱、建立雲端帳號、產生 API Key 或使用使用者未提供的憑證。
5. 不得把任何 API Key、密碼、Token 寫入 Git、一般日誌、Shell history、公開設定檔或命令列參數。
6. 不得以 `sudo` 執行 Hermes Agent 本體；Hermes 應以一般使用者身分執行。
7. 不得擅自停用防火牆、AppArmor、Secure Boot、系統安全更新或其他安全機制。
8. 不得開放 Hermes、Ollama、MCP 或其他服務到 `0.0.0.0` / 公網。除非使用者另行批准並完成安全設計，服務預設僅監聽 `127.0.0.1`。
9. 不得使用不明來源的安裝腳本、第三方重打包檔案或未驗證的二進位檔。
10. 所有關鍵步驟都要記錄：執行命令、結果、版本、錯誤及回復方式。
11. 若官方文件與本文件指令有差異，以最新官方文件為準，並先向使用者說明差異。
12. 不要把「安裝完成」宣稱為「AI 電子產品自動化流程完成」。本次首先建立可用、可維護、安全的 Hermes 基礎環境。

---

## 1. 使用者目標與產品研發情境

建立一套由自然語言需求驅動的 AI 電子產品開發系統。使用者未來可以提供文字、圖片、功能需求或尺寸條件，由 Hermes 協調專業 Agent，逐步完成：

1. 需求整理與規格確認。
2. ESP32、感測器、顯示器、Wi-Fi、控制器等元件選型。
3. 電路架構與原理圖草稿。
4. PCB Layout 與設計規則檢查。
5. 3D 外殼、固定柱、開孔與裝配設計。
6. PCB 與外殼干涉檢查。
7. BOM、Gerber、Drill、Pick-and-Place、裝配圖及 3D 檔案整理。
8. 製造資料檢查與 JLCPCB 下單資料準備。

**重要：** 這是一個有人工審核關卡的工程流程。AI 可產生草稿、提出建議、執行可逆的本機任務及檢查檔案，但不得未經使用者核准就批准電路、發布 PCB、下單、付款或對外提交製造資料。

### 1.1 人工核准關卡

- G0：需求與規格確認。
- G1：元件選型、電源與介面架構確認。
- G2：原理圖確認。
- G3：PCB Layout 與 DRC 確認。
- G4：機構外殼、尺寸與干涉確認。
- G5：製造輸出檔案、BOM、CPL、Gerber 最終檢查。
- G6：JLCPCB 上傳、報價、下單及付款，由使用者親自操作或逐次明確授權。

---

## 2. 已知部署條件

| 項目 | 已確認條件 |
|---|---|
| 作業系統 | Ubuntu 24.04 LTS |
| 主機型態 | 實體 Ubuntu 主機 |
| CPU 架構 | x86_64（Intel / AMD） |
| 部署工具 | Kiro CLI（`kiro-cli`） |
| 長期 Agent | Hermes Agent（Nous Research） |
| 研發類型 | ESP32、感測器、顯示器、Wi-Fi、控制器及相關電子產品 |
| CAD / EDA | EasyEDA Pro、FreeCAD、OpenSCAD、Blender |
| 模型策略 | 優先評估 Local LLM；保留雲端 Provider 選項，但未經核准不啟用付費服務 |
| 製造平台 | JLCPCB；只準備製造資料，不自動付款或下單 |

### 2.1 尚未確認、必須由 Discovery 取得的資料

CPU 型號與核心數、RAM、GPU / VRAM、驅動與 CUDA / ROCm 狀態、SSD 容量與剩餘空間、Ubuntu Desktop 或 Server、桌面環境、網路狀態、目前使用者與 sudo 權限、Shell / PATH、已安裝軟體與版本、既有 Hermes 設定及專案目錄。

**不得猜測硬體規格，也不得在未檢查 GPU / RAM 前自行下載大型模型。**

---

## 3. 目標架構

```text
使用者
  |
  v
Kiro CLI（僅負責本次建置與後續維護協助）
  |
  v
Ubuntu 24.04 LTS 實體主機
  |
  +-- Hermes Agent（長期主控中心）
  |     +-- Electronics Design Agent
  |     +-- PCB Design Agent
  |     +-- Mechanical CAD Agent
  |     +-- Manufacturing / QA Agent
  |
  +-- AI Model Layer
  |     +-- Ollama（硬體評估後啟用）
  |     +-- Qwen 等本地模型（核准後下載）
  |     +-- Cloud Provider（選配，未經核准不設定）
  |
  +-- Engineering Software
  |     +-- EasyEDA Pro（Linux x86_64 Desktop）
  |     +-- FreeCAD
  |     +-- OpenSCAD
  |     +-- Blender
  |     +-- KiCad（選配）
  |
  +-- Integration Layer
        +-- Python
        +-- Node.js（需要時安裝）
        +-- MCP Servers（逐一審核）
        +-- Hermes Skills
        +-- Local project scripts / adapters
```

Kiro CLI 負責部署及維護；Hermes 才是長期承接研發任務的 Agent。不得把 Kiro CLI 誤當成 Hermes 的常駐服務。

---

## 4. 官方文件與來源優先順序

安裝前請閱讀並確認最新文件：

### Kiro CLI
- https://kiro.dev/cli/
- https://kiro.dev/docs/cli/
- https://kiro.dev/docs/getting-started/installation/
- https://kiro.dev/docs/steering/
- https://kiro.dev/docs/custom-agents/
- https://kiro.dev/docs/mcp/

### Hermes Agent
- https://hermes-agent.nousresearch.com/docs
- https://hermes-agent.nousresearch.com/docs/getting-started/installation
- https://hermes-agent.nousresearch.com/docs/getting-started/quickstart
- https://hermes-agent.nousresearch.com/docs/configuration
- https://hermes-agent.nousresearch.com/docs/tools
- https://hermes-agent.nousresearch.com/docs/skills
- https://hermes-agent.nousresearch.com/docs/mcp
- https://hermes-agent.nousresearch.com/docs/security
- https://github.com/NousResearch/hermes-agent

### 其他軟體
- Ollama： https://ollama.com/download/linux 、https://docs.ollama.com/
- EasyEDA Pro： https://easyeda.com/page/download 、https://prodocs.easyeda.com/
- FreeCAD： https://www.freecad.org/ 、https://wiki.freecad.org/
- OpenSCAD： https://openscad.org/
- Blender： https://www.blender.org/

不得以搜尋引擎摘要代替官方安裝文件。命令、安裝參數、服務管理及設定檔格式，必須查看官方文件或官方 repository。

---

## 5. Phase 0 — Discovery（唯讀環境盤點）

先執行唯讀檢查，不可修改系統：

```bash
cat /etc/os-release
uname -a
uname -m
lscpu
free -h
lsblk -o NAME,SIZE,TYPE,FSTYPE,MOUNTPOINTS
df -h
id
groups
echo "$SHELL"
echo "$PATH"
sudo -n true && echo "sudo available without prompt" || echo "sudo may require password"
command -v kiro-cli || true
command -v hermes || true
command -v git || true
command -v python3 || true
command -v node || true
command -v npm || true
command -v docker || true
command -v ollama || true
command -v freecad || true
command -v openscad || true
command -v blender || true
command -v easyeda-pro || true
```

GPU 檢查（工具存在時才執行）：

```bash
lspci | grep -Ei 'vga|3d|display' || true
command -v nvidia-smi >/dev/null && nvidia-smi || true
command -v rocminfo >/dev/null && rocminfo | head -n 80 || true
```

服務與安全狀態：

```bash
systemctl --failed --no-pager
systemctl is-active ufw || true
sudo ufw status verbose || true
systemctl is-active apparmor || true
echo "$XDG_SESSION_TYPE"
echo "$XDG_CURRENT_DESKTOP"
```

建立 `deployment/00-discovery-report.md`，包含 OS / Kernel、CPU / RAM / GPU / VRAM / 磁碟、桌面環境、已安裝軟體及版本、權限與安全狀態、可用磁碟空間、硬體限制及待決事項。

完成後停止，輸出 Phase 1 安裝計畫並等待使用者批准。

---

## 6. Phase 1 — 基礎開發環境

優先使用 Ubuntu 官方套件庫。先列出將安裝的套件及用途，再取得批准。

候選套件：
- `curl`, `wget`, `git`, `ca-certificates`, `gnupg`
- `unzip`, `zip`, `jq`, `zstd`
- `build-essential`, `pkg-config`
- `python3`, `python3-venv`, `python3-pip`, `pipx`, `python3-dev`
- `libatomic1`
- `htop`, `tree`, `ripgrep`, `fd-find`, `sqlite3`

規則：

1. 不要無條件安裝所有套件；逐項說明用途。
2. Python 專案使用 venv / uv / pipx 等隔離方式，不破壞 Ubuntu 系統 Python。
3. 不得使用 `sudo pip install`。
4. Node.js 僅在 Skills、MCP server 或整合程式確實需要時安裝，選用官方支援的 LTS 版本並記錄來源。
5. Docker 僅在確實需要隔離工具時安裝。加入 `docker` 群組會擴大權限，須先說明並取得核准。
6. 本階段不需要 Kubernetes。
7. 不安裝不必要的資料庫或大型服務。

---

## 7. Phase 2 — Kiro CLI 安裝

先檢查：

```bash
command -v kiro-cli
kiro-cli --version
```

若未安裝，閱讀 Kiro 官方 Linux 安裝文件，再使用官方安裝方式。官方目前提供的安裝入口：

```bash
curl -fsSL https://cli.kiro.dev/install | bash
```

執行前確認官方文件、下載來源與安裝腳本行為；可先下載腳本檢視。安裝後：

```bash
kiro-cli --version
kiro-cli --help
```

登入由使用者本人操作。不得代替使用者建立帳號、輸入密碼、處理 MFA 或保存登入憑證。若官方命令或登入流程已變更，以最新官方文件為準。

---

## 8. Phase 3 — Hermes Agent 安裝

### 8.1 安裝前檢查
- 確認 Hermes 官方文件仍支援 Ubuntu 24.04 / Linux x86_64。
- 確認安裝方式、Python runtime 管理方式、依賴及安裝路徑。
- 確認安裝使用者與 HOME。
- 若已有 Hermes 設定或資料，不得覆蓋；先備份。
- 確認備份與復原方式。

### 8.2 安裝方式

依 Hermes 官方 Linux 安裝文件執行。官方文件目前列出的 Linux / macOS / WSL2 CLI 安裝入口：

```bash
curl -fsSL https://hermes-agent.nousresearch.com/install.sh | bash
```

不得以 root 身分執行 Hermes 安裝或執行 Hermes 本體。若官方安裝程序要求 sudo 安裝系統相依套件，先列出精確命令與原因並取得核准。

安裝後重新載入 Shell 並檢查：

```bash
source ~/.bashrc
command -v hermes
hermes --help
hermes doctor
```

若官方版本診斷命令不同，依當前文件調整。

### 8.3 Provider 設定

- 不得自動選擇付費 Provider。
- 不得自行建立或填入 API Key。
- 不得預設登入 Nous Portal 或任何雲端服務。
- 先列出 Hermes 當前支援的 Provider、Local Endpoint 與模型設定方式。
- 若尚未提供模型，先完成 Hermes 安裝與無憑證診斷，清楚標示模型連線尚未完成。
- 後續優先評估 Ollama 本機端點及使用者核准的 Qwen 模型。
- 雲端模型為選配，必須由使用者提供憑證並明確核准。

### 8.4 Hermes 執行身分

- Hermes 以一般使用者執行，不以 root / sudo 啟動。
- 設定檔與憑證權限應限制為使用者可讀寫（例如 600，依官方設計調整）。
- 若需開機常駐，先評估官方支援的 user service / systemd 方式。
- 不自行建立不符合官方設計的 systemd unit。
- 若 user service 需登出後持續執行，先說明 `loginctl enable-linger` 影響並取得核准。
- 不預設對外開放 Hermes Web UI 或 API。

---

## 9. Phase 4 — Hermes Agent 組織與專業角色

建立一個主控 Agent 及四個專業角色。實際建立方式必須使用 Hermes 當前官方支援的 Bot Mode、Subagent、Profile、Agent 或其他正式機制；不得杜撰 CLI 子命令。

### 9.1 主控角色：Electronics Product Manager
- 接收使用者自然語言、圖片、尺寸與功能需求。
- 追問必要規格，不擅自假設電壓、電流、電池、尺寸或環境條件。
- 將需求轉換成可追蹤的工程規格。
- 指派專業 Agent。
- 管理版本、檔案、工作狀態及人工核准關卡。
- 維護每個產品的決策紀錄。
- 重大步驟前向使用者提交摘要與待核准項目。

### 9.2 Electronics Design Agent
- ESP32 / MCU / 感測器 / 顯示器 / 通訊模組選型。
- 電源架構、電壓域、電流預算、電池與充電方案。
- GPIO、I2C、SPI、UART、USB、Wi-Fi、BLE 介面規劃。
- 資料表查證與替代料評估。
- 原理圖草稿、電氣風險清單及 BOM 初稿。
- 不得捏造元件規格；關鍵規格附官方 Datasheet 或可信來源。
- 未經核准不得定案元件或宣稱電路可投產。

### 9.3 PCB Design Agent
- PCB 尺寸、層數、板厚、銅厚與製程限制規劃。
- Symbol / Footprint / 3D Model 對應檢查。
- 元件擺放與走線建議。
- DRC / ERC / 製造規則檢查。
- Gerber、Drill、BOM、CPL、裝配圖及 PCB STEP 輸出檢查。
- 未經 DRC 與人工檢查不得標示為可投產；不得自動送出 JLCPCB 訂單。

### 9.4 Mechanical CAD Agent
- 依 PCB 外形與元件高度設計外殼。
- 使用 FreeCAD Python API / Macro 或 OpenSCAD 產生參數化零件。
- 設計固定柱、螺絲孔、按鍵、連接器、顯示器及感測器開孔。
- 檢查 PCB 與外殼干涉、裝配空間、壁厚與公差。
- 匯出 STEP / STL。
- 不得只依圖片猜測關鍵尺寸；區分已知、估算與待量測尺寸。

### 9.5 Manufacturing / QA Agent
- 整理 JLCPCB 製造能力與設計限制。
- 檢查 Gerber、Drill、BOM、CPL、Assembly Drawing、PCB STEP。
- 驗證檔案完整性、檔名、版本與雜湊。
- 整理製造包及檢查報告。
- 不自動下單、付款或提交製造；檔案存在不代表製造資料正確。

---

## 10. Phase 5 — 本機 AI 模型（Ollama / Qwen）

### 10.1 先做硬體評估

依 Discovery 的 CPU、RAM、GPU / VRAM 評估 CPU 推論、CUDA / ROCm 支援、模型大小與量化、記憶體需求、模型磁碟空間及多 Agent 資源壓力。

未取得硬體報告前，不得下載 7B、14B、32B 或更大型模型。

### 10.2 Ollama 安裝

若使用者核准且硬體適合，依 Ollama 官方 Linux 文件安裝。官方目前提供的安裝入口：

```bash
curl -fsSL https://ollama.com/install.sh | sh
```

安裝前確認官方文件與腳本。安裝後：

```bash
ollama --version
systemctl status ollama --no-pager
```

安全要求：
- Ollama API 預設僅允許本機存取。
- 不得將 11434 直接暴露至 LAN / Internet。
- 不得在未評估前將 `OLLAMA_HOST` 設為 `0.0.0.0`。
- 跨主機使用須另設 VPN / SSH tunnel / 認證與防火牆規則，並先取得核准。

### 10.3 模型選擇與 Hermes 串接

- 優先評估 Qwen 系列通用、程式與工具呼叫能力。
- 模型名稱、版本或 tag 不得寫死；查閱當前 Ollama Library 與 Hermes Provider 支援狀況。
- 先選小型測試模型，測試繁體中文、工具呼叫與上下文長度。
- 完成小模型測試後，再提出較大模型選項。
- 模型下載前顯示名稱、大小、磁碟需求並取得核准。
- 查閱 Hermes 官方 Provider 文件，使用正式支援的 Ollama / OpenAI-compatible 本機端點設定。
- 先測試單一模型、單一 Agent，再測試多 Agent；記錄延遲、記憶體、GPU 使用量及錯誤。

---

## 11. Phase 6 — 電子設計與 CAD 軟體

### 11.1 EasyEDA Pro
- 目標為 Ubuntu x86_64 Linux Desktop。
- 使用 EasyEDA 官方下載頁的 Linux x64 Pro 套件。
- 不使用來源不明的第三方重新封裝版本。
- 依官方壓縮包內安裝說明安裝。
- 不得假設 Windows 專用 API / 自動化方式可直接在 Linux 使用。
- API、CLI 或 AI 整合必須先確認當前官方文件、版本、授權及 Linux 支援。
- 登入或啟用帳號由使用者本人完成。
- 不得在沒有備份的情況下批次修改既有 EDA 專案。

### 11.2 FreeCAD
- 優先使用 Ubuntu 官方套件或 FreeCAD 官方支援方式。
- 確認版本、Python Console / Macro / Python API。
- 建立獨立測試專案，驗證 STEP 匯入、草圖、拉伸、布林運算、STEP / STL 匯出。
- 自動化腳本保留原始檔，輸出至新版本資料夾。

### 11.3 OpenSCAD
- 安裝官方支援版本。
- 驗證 CLI render / export。
- 建立簡單參數化外殼測試並輸出 STL。
- 參數集中管理。

### 11.4 Blender
- 安裝 Ubuntu 官方或 Blender 官方支援版本。
- 驗證啟動、模型匯入、渲染及輸出。
- 需要外掛時先確認授權與來源。
- Blender 負責視覺化與模型修整，不取代機械尺寸驗證。

### 11.5 KiCad（選配）
- 不預設取代 EasyEDA Pro。
- 可作為 Gerber 檢視、網表、EDA 輔助或未來自動化候選工具。
- 安裝前提出用途與相容性理由，等待核准。

---

## 12. Phase 7 — MCP / Skills / 工具整合

### 原則
- 先使用 Hermes 內建工具與官方 Skills。
- 確有需要才新增 MCP Server。
- 記錄 MCP Server 來源、版本、權限、啟動方式、網路需求及可存取資料。
- 不將不可信 MCP Server 加入高權限環境。
- 每個 MCP 工具採最小權限。
- 不一次開放本機 Shell、檔案系統、網路或 EDA 專案完整存取權給所有 Agent。

### 建議整合順序
1. Hermes 內建工具及 Skills。
2. 限定專案目錄的本機檔案讀寫工具。
3. 限定工作目錄與命令白名單的 Python 腳本執行器。
4. FreeCAD / OpenSCAD 本機批次工作介面。
5. EasyEDA Pro 官方 API / CLI / Skill（確認版本支援後）。
6. 製造檔案檢查工具。
7. JLCPCB 資訊查詢；不啟用自動下單。

### MCP 安全
- 檢查 MCP server 原始碼或可信發布來源。
- 固定版本或 commit。
- 不在 MCP 設定檔放置明文憑證。
- 不開放任意 Shell 執行。
- 檔案工具限制在專案工作目錄。
- 網路工具限制目的地與動作。
- 覆寫、刪除、上傳、提交、下單或付款前必須人工核准。

---

## 13. Phase 8 — 專案目錄與版本管理

建立：

```text
~/ai-electronics/
├── README.md
├── PROJECT_RULES.md
├── agents/
│   ├── product-manager.md
│   ├── electronics-design.md
│   ├── pcb-design.md
│   ├── mechanical-cad.md
│   └── manufacturing-qa.md
├── skills/
├── mcp/
├── tools/
│   ├── python/
│   ├── node/
│   └── scripts/
├── templates/
│   ├── requirements/
│   ├── bom/
│   └── manufacturing/
├── projects/
│   └── PROJECT_TEMPLATE/
│       ├── 00_requirements/
│       ├── 01_research/
│       ├── 02_schematic/
│       ├── 03_pcb/
│       ├── 04_mechanical/
│       ├── 05_firmware/
│       ├── 06_test/
│       ├── 07_manufacturing/
│       ├── 08_release/
│       └── logs/
└── deployment/
    ├── 00-discovery-report.md
    ├── 01-install-plan.md
    ├── 02-install-log.md
    ├── 03-validation-report.md
    └── rollback.md
```

版本管理：
- 在 `~/ai-electronics/` 建立 Git repository。
- 不提交 API Key、Token、密碼、登入狀態或私人憑證。
- 建立 `.gitignore`。
- 大型 CAD / EDA / 模型檔案評估 Git LFS 或獨立備份，不把模型權重無條件加入 Git。
- 重要設計修改使用獨立 commit 或版本資料夾。
- 原始設計檔不得被自動化流程直接覆寫。

---

## 14. Phase 9 — 安全、備份與維護

### 系統安全
- 保留 Ubuntu 安全更新機制。
- 保留 UFW / AppArmor 現有狀態，不擅自關閉。
- Hermes、Ollama、MCP 預設僅本機監聽。
- 不建立公網入口。
- Hermes 不以 root 執行。
- 不將所有 Agent 放在同一個無限制 Shell 權限下。
- 不自動安裝或執行來源不明的 Skill。

### 憑證管理
- 使用者自行登入 Kiro / Hermes Provider / EasyEDA。
- 憑證使用官方支援的安全儲存方式。
- 設定檔若含憑證，權限嚴格限制。
- 不在終端截圖、日誌、README、Git 或錯誤報告中輸出憑證。
- 需要雲端 API 時，先說明用途、費用與資料流向。

### 備份與更新
- 備份 Hermes 設定、Profiles / Bots / Skills（依官方目錄）、專案文件、程式碼、EDA / CAD 原始檔及製造報告。
- 不將明文憑證備份到未加密位置。
- 更新前記錄版本並備份，閱讀 Release Notes / Migration Guide。
- 不在使用者工作中途自動更新。
- 更新後執行診斷與回歸測試，失敗時依紀錄回復。

---

## 15. Phase 10 — 驗收測試

### A. 系統與 CLI
- [ ] Ubuntu 24.04 LTS / x86_64 確認。
- [ ] `kiro-cli --version` 可正常執行。
- [ ] `hermes --help` 可正常執行。
- [ ] Hermes 以一般使用者執行。
- [ ] `hermes doctor` 或官方當前診斷命令通過。
- [ ] Shell 重開後命令仍可使用。

### B. Hermes 核心功能
- [ ] 可開始對話。
- [ ] Provider 狀態明確；未設定時有清楚提示。
- [ ] 可讀取指定測試目錄檔案。
- [ ] 可產生 Markdown 規格文件。
- [ ] 可呼叫已核准的測試工具。
- [ ] 主控 Agent 能依角色規劃任務。
- [ ] 專業 Agent / Bot / Subagent 實際建立與委派功能通過測試；若版本不支援預定形式，記錄替代方案，不得假稱完成。

### C. Local AI（若核准安裝）
- [ ] Ollama 服務正常。
- [ ] API 僅本機監聽。
- [ ] 小型測試模型成功載入。
- [ ] Hermes 可呼叫該模型。
- [ ] 記錄模型、量化、上下文、RAM / VRAM 使用量。
- [ ] 未啟用未經核准的雲端 Provider。

### D. EDA / CAD（若核准安裝）
- [ ] EasyEDA Pro Linux x64 可啟動。
- [ ] FreeCAD 完成 STEP 匯入 / 匯出測試。
- [ ] OpenSCAD CLI render 並輸出 STL。
- [ ] Blender 可啟動並開啟測試模型。
- [ ] 測試檔案位於獨立資料夾，不覆蓋正式專案。

### E. 安全
- [ ] 無 API Key / Token 外洩至 Git 或日誌。
- [ ] 無不必要的公網監聽服務。
- [ ] 未停用 UFW / AppArmor。
- [ ] Hermes 未以 root 執行。
- [ ] MCP 權限與來源有紀錄。
- [ ] 未啟用自動下單或付款能力。

---

## 16. 執行階段與使用者核准

| 階段 | 工作 | 核准要求 |
|---|---|---|
| Phase 0 | Discovery 唯讀盤點 | 不需 |
| Plan | 提交安裝計畫、磁碟與權限影響 | 必須 |
| Phase 1 | 安裝基礎套件 | 必須 |
| Phase 2 | 安裝 / 登入 Kiro CLI | 安裝需核准；登入由使用者操作 |
| Phase 3 | 安裝 Hermes Agent | 必須 |
| Phase 4 | 建立 Agent 角色與設定 | 必須 |
| Phase 5 | 安裝 Ollama、下載模型 | 每階段均需 |
| Phase 6 | 安裝 EDA / CAD 軟體 | 必須 |
| Phase 7 | MCP / Skills 整合 | 每個 Server / Skill 需審核與核准 |
| Phase 8 | 建立專案目錄與 Git | 必須 |
| Phase 9 | 備份與常駐服務 | 必須 |
| Phase 10 | 驗收與交接 | 使用者確認 |

若軟體已安裝且版本合適，不重複安裝；先檢查版本及功能，再決定是否更新。

---

## 17. 最終交付文件

完成後交付：

1. `deployment/00-discovery-report.md` — 主機盤點。
2. `deployment/01-install-plan.md` — 實際安裝計畫與核准紀錄。
3. `deployment/02-install-log.md` — 安裝命令、版本、結果及錯誤。
4. `deployment/03-validation-report.md` — 驗收測試結果。
5. `deployment/rollback.md` — 回復方式。
6. `README.md` — 系統啟動、日常使用與維護方式。
7. `PROJECT_RULES.md` — 專案安全與人工審核規則。
8. Agent 角色設定檔及已啟用 Skills / MCP 清單。
9. 尚未完成事項、已知限制、費用風險與下一階段建議。

### 最終成功定義

- Kiro CLI 可在 Ubuntu 24.04 LTS 正常使用。
- Hermes Agent 已安裝、可診斷、可啟動，並以一般使用者身分運作。
- Agent 角色與委派功能依當前 Hermes 官方支援方式建立並實測。
- 本機模型整合狀態清楚；未經核准不啟用付費雲端服務。
- EDA / CAD 軟體按核准範圍安裝並通過基本測試。
- 專案目錄、版本管理、備份與安全規則已建立。
- 所有重要功能均有驗收結果與操作文件。

**安裝 Hermes 不代表整個 AI 電子產品研發自動化已完成。** EasyEDA Pro、FreeCAD、MCP / Skills、模型與製造流程仍需分階段整合及人工驗證。

---

## 18. Kiro CLI 第一次啟動時的工作指令

請先讀取本文件，然後只執行 **Phase 0 Discovery**。

不要安裝、更新、移除或修改任何軟體與系統設定。請建立 `deployment/00-discovery-report.md`，並在終端摘要：

1. 主機硬體與作業系統資訊。
2. 已安裝軟體及版本。
3. 可用磁碟空間與 GPU / RAM 狀態。
4. 安裝 Hermes、Ollama、EasyEDA Pro、FreeCAD、OpenSCAD、Blender 的可行性。
5. 風險、依賴、需使用者決定的事項。
6. 分階段安裝計畫與預估磁碟需求。

完成後停止，等待使用者明確批准下一階段。不得自行繼續安裝。

---

## 附錄 A — 官方安裝命令參考（執行前仍須重新核對官方文件）

Kiro CLI 官方 Linux 安裝入口：

```bash
curl -fsSL https://cli.kiro.dev/install | bash
```

Hermes Agent 官方 Linux 安裝入口：

```bash
curl -fsSL https://hermes-agent.nousresearch.com/install.sh | bash
```

Ollama 官方 Linux 安裝入口（需硬體評估及使用者核准）：

```bash
curl -fsSL https://ollama.com/install.sh | sh
```

EasyEDA Pro Linux x64：從官方下載頁取得當前版本，依官方壓縮檔內說明安裝：

https://easyeda.com/page/download

**附錄命令不是授權 Kiro CLI 立即執行的指令。** 必須遵循 Phase 0、安裝計畫與使用者核准流程。
