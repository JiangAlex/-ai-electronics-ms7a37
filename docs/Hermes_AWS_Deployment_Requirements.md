# Hermes Agent 建置需求規格書
版本：1.0  
用途：提供執行代理 Kiro CLI（kiro-cli，以下稱「執行代理」），依本文件建立 Hermes Agent 執行環境  
專案：AI Electronics R&D Workstation（AI 電子產品研發工作站）

---

## 1. 專案目標

建立一個可供後續整合 EasyEDA Pro、FreeCAD、OpenSCAD、JLCPCB 製造流程的 Hermes Agent 中央控制服務。

Hermes 是本專案的主要 Agent 與任務協調中心，負責：

1. 接收使用者以自然語言提出的電子產品設計需求。
2. 將任務分派給不同的專業 Agent / Skill。
3. 管理專案規格、設計決策、檔案位置與版本。
4. 在電路圖、PCB、機構設計及製造資料各階段要求人工審核。
5. 呼叫本地或雲端模型完成推理、程式生成與文件分析。
6. 保留完整操作紀錄，避免 AI 未經批准直接發布製造檔或下單。

**本階段只建立 Hermes 基礎環境與可擴充整合架構。不要在本階段自動設計真實 PCB、產生製造檔或向 JLCPCB 下單。**

## 2. 重要架構前提

### 2.1 執行代理與 AWS 的角色

本文件由 Kiro CLI（kiro-cli）擔任 DevOps 執行代理。執行代理用 AWS 命令列工具（`aws` 指令）建立 EC2、IAM、安全群組及必要儲存資源，再到主機上安裝 Hermes。Kiro CLI 負責部署，Hermes 是被部署的服務，兩者是不同的系統。

### 2.2 混合式架構

預期採用以下架構：

- **AWS EC2：** Hermes 主控服務、任務協調、Agent / Skill、專案索引與日誌。
- **模型：** 初期允許接雲端 LLM API；後續可加入本地 Ollama / vLLM。模型供應商與 API Key 必須可替換，不可寫死在程式碼。
- **使用者工作站：** Windows 11 Pro，執行 EasyEDA Pro、FreeCAD、OpenSCAD、Blender 及切片軟體。
- **本地 Bridge：** 未來在使用者工作站安裝受控的 Local Bridge，讓 AWS 上的 Hermes 經過安全通道呼叫 EasyEDA Pro API Gateway、FreeCAD Python/Macro 與本地 CLI。
- **JLCPCB：** 先產生製造文件與檢查報告，由使用者登入網站人工審核及下單。

**重要：AWS EC2 不應假設能直接操作使用者 Windows 桌面上的 EasyEDA Pro 或 FreeCAD。兩者必須透過後續建立的本地 Bridge / API Gateway 整合。此 Bridge 不在本次基礎部署範圍內。**

## 3. 第一階段部署範圍

### 必須完成

1. 執行代理檢查 AWS 命令列工具（`aws`）是否已安裝、登入及設定 Region。
2. 檢查 AWS 身分與權限；只使用 IAM Role / IAM Identity Center / AWS CLI Profile 等安全方式。
3. 建立一台可執行 Hermes 的 EC2 Linux 主機。
4. 安裝必要系統套件、Python、Node.js（若 Hermes 版本或相關整合需要）。
5. 依 Hermes 官方最新文件安裝 Hermes Agent。
6. 建立專用非 root Linux 使用者執行 Hermes。
7. 設定 Hermes 為 systemd service（若官方部署方式支援且適合）。
8. 設定安全的管理入口；預設不得將管理介面或 Agent Gateway 裸露於公網。
9. 建立持久化資料目錄與日誌目錄。
10. 設定基本備份與還原方式。
11. 完成 Hermes 健康檢查、版本檢查、重啟測試及最小功能測試。
12. 交付部署紀錄、資源清單、操作指令及回復 / 刪除方式。

### 本階段不做

- 不自動建立或修改真實 AWS 生產環境以外的資源，除非先列出計畫並取得使用者確認。
- 不將 AWS Access Key、Secret Key、LLM API Key 寫入 shell history、Git、明文設定檔或 User Data。
- 不開放 SSH 22、Hermes 管理埠或任意 WebSocket 埠給 `0.0.0.0/0`。
- 不將 Hermes Gateway 直接暴露到公網。
- 不自動呼叫 EasyEDA 修改設計。
- 不自動執行 FreeCAD / OpenSCAD 修改正式設計。
- 不自動輸出或發布正式 Gerber、BOM、CPL、STL 製造版本。
- 不自動登入 JLCPCB、付款或下單。
- 不安裝未經確認的第三方 Hermes Skill / MCP Server。

## 4. AWS 佈署要求

### 4.1 先盤點，後佈建

執行任何建立或修改 AWS 資源的命令前，先輸出：

- AWS 命令列工具（`aws`）版本
- 目前 AWS Profile 名稱（不得輸出憑證）
- `aws sts get-caller-identity` 的 Account、Arn（可遮蔽非必要識別資訊）
- Region
- 目前 VPC / Subnet / Security Group 可用情況
- 預計建立的資源、規格、費用風險及是否會產生持續費用

若 AWS Profile、Region、帳號或權限不明確，先停止並詢問，不可猜測。

### 4.2 EC2 初始建議

以低成本、可升級為原則，先部署 Hermes 控制平面，不在 EC2 上執行大型本地 LLM 或 3D 生成模型。

建議初始規格：

- OS：Ubuntu Server 24.04 LTS（以 Hermes 官方支援情況為準）
- Instance：先評估 2–4 vCPU、8–16 GiB RAM 的一般用途型 EC2
- Disk：gp3 EBS，初始 50–100 GiB，依實際需要調整
- GPU：第一階段不需要 GPU
- Region：使用者確認後選擇，優先考量延遲、服務可用性與成本
- IP：優先使用 AWS Systems Manager Session Manager；若需要固定入口，再評估 Elastic IP / Load Balancer
- 不要預設使用昂貴 GPU EC2

上述為初始評估規格，不是固定型號。執行前需查詢該 Region 實際可用的 instance type、配額及價格，並提出月費估算。

### 4.3 網路與存取安全

優先採用：

- AWS Systems Manager Session Manager 管理 EC2，避免公開 SSH。
- EC2 使用 Instance Profile / IAM Role。
- Security Group 僅開放必要來源與必要埠。
- Hermes Web UI / Gateway 僅透過 VPN、Tailscale、SSM Port Forwarding 或其他經使用者批准的安全通道存取。
- 若使用 HTTPS 反向代理，需有認證與 TLS。
- 不可將管理 API、MCP、WebSocket 或內部 Bridge 直接公開至全網。

如果需要建立 Tailscale，先提出方案與所需權限，不可自行使用未授權的帳號或 Auth Key。

### 4.4 IAM 最小權限

- 建立或使用專用 EC2 Instance Role。
- 不使用 root access key。
- 不將長期 AWS Access Key 寫入 EC2。
- 只授予 SSM、必要 CloudWatch Logs、必要 S3 備份等權限。
- 若需建立 IAM Role / Policy，先列出 JSON 與權限用途，取得批准後再建立。
- 不授予 `AdministratorAccess` 作為常態執行權限。

### 4.5 成本管理

- 先估算 EC2、EBS、快照、資料傳輸、CloudWatch Logs、Elastic IP 等成本。
- 不自動建立 NAT Gateway、Load Balancer、GPU EC2 或多可用區架構，除非說明成本並取得批准。
- 設定 AWS Budget / Billing Alert（若帳號權限允許）；建立前先顯示預計設定。
- 優先使用可停止的 EC2，並說明停止後仍會計費的資源。
- 完成後提供停止、啟動及刪除資源的指令。

## 5. Hermes 安裝與設定要求

### 5.1 安裝原則

- 以 Hermes 官方最新文件與官方安裝來源為準。
- 安裝前確認官方支援的 OS、Python / Node.js 版本、依賴與服務啟動方式。
- 記錄 Hermes 版本、安裝來源、安裝日期及更新方式。
- 不使用來源不明的安裝腳本。
- 若官方文件與本規格衝突，先停止並回報差異，不可自行猜測。

官方參考入口：
- Hermes Agent 文件：https://hermes-agent.nousresearch.com/docs
- Hermes 官方網站 / 專案入口：以官方文件提供的最新連結為準。

### 5.2 執行帳號與目錄

建立專用使用者，例如 `hermes`，不得以 root 長期執行 Agent。

建議目錄（可依官方預設調整）：

```text
/opt/hermes/                 # 程式或部署檔（依官方安裝方式）
/var/lib/hermes/             # 持久化狀態（如官方支援）
/var/log/hermes/             # 日誌（或 journald）
/srv/ai-electronics/         # 未來專案資料根目錄
/srv/ai-electronics/projects/
/srv/ai-electronics/datasheets/
/srv/ai-electronics/releases/
/srv/ai-electronics/backups/
```

必須確認 Hermes 實際使用的設定、記憶、工作目錄及資料目錄，不可只建立空目錄後宣稱已完成持久化。

### 5.3 模型供應商

初期採用可替換的 Provider 設計：

- Cloud LLM：由使用者日後選定供應商與模型。
- Local LLM：後續可接 Ollama 或 vLLM。
- 不將模型名稱、API Endpoint、API Key 寫死在 Agent Skill。
- API Key 優先使用 AWS Secrets Manager 或安全的環境注入方式；如使用 Secrets Manager，先估算費用及設計 IAM 權限。
- 不在日誌輸出 API Key、Authorization Header、完整 Secret 或敏感 prompt。

**本階段可以先完成 Hermes 安裝與模型 Provider 設定介面，但在使用者提供供應商與憑證前，不得假設已有可用模型，也不可自行建立付費 API。**

### 5.4 Context 與模型相容性

- 依 Hermes 官方目前版本的要求選擇模型。
- 若官方文件要求特定 context window、tool calling 或模型能力，必須逐項驗證。
- 不可只因模型能載入，就判定適合 Hermes。
- 安裝後做一次 tool calling / function calling 測試。
- 對模型能力不足的情況明確標記，不得偽稱成功。

## 6. Agent / Skill 初始架構

第一階段先建立主 Agent 與空白的專業角色規格，不要在沒有 EDA / CAD 整合工具時假裝能完成設計。

### 6.1 主 Agent：Electronics Project Manager

職責：

- 接收需求。
- 建立專案規格與任務清單。
- 管理四個專業 Agent。
- 管理人工審核關卡。
- 維護設計決策紀錄。
- 產生每階段摘要與待確認事項。

### 6.2 專業 Agent

1. `electronics-agent`
   - 電子架構、元件選型、Datasheet 分析、電路圖規劃。
2. `pcb-agent`
   - 元件封裝、Netlist、PCB Layout、ERC / DRC、Gerber / BOM / CPL。
3. `mechanical-agent`
   - PCB STEP、FreeCAD、OpenSCAD、機殼、裝配公差、STL / STEP。
4. `manufacturing-agent`
   - JLCPCB 製造資料、料號、BOM / CPL 對應、DFM 文件檢查。

### 6.3 Agent 權限

初始全部採用唯讀或草稿模式：

- 可以讀取使用者明確提供的文件。
- 可以建立工作區草稿與報告。
- 不得修改正式設計版本。
- 不得發布製造版本。
- 不得下單、付款或對外提交。

之後每個 Agent 的寫入權限必須逐項授權。

## 7. 未來整合介面（本階段只預留設計）

### 7.1 EasyEDA Pro

預計使用 EasyEDA Pro 官方 API / API Gateway / 官方 Skill（以當時最新官方文件為準）。

參考：
- https://prodocs.easyeda.com/en/api/
- https://github.com/easyeda/easyeda-api-skill

未來資料流：

`Hermes -> authenticated connector -> Local Bridge -> EasyEDA Pro API Gateway -> EasyEDA Pro Desktop`

注意：
- EasyEDA Pro 桌面端預期在使用者 Windows 工作站執行。
- AWS Hermes 不可直接假設能操作該桌面端。
- Local Bridge 必須採用出站連線或安全 VPN，不可開放未認證公網 API。
- 實際 API 方法、授權方式及版本相容性需在第二階段依官方文件驗證。

### 7.2 FreeCAD / OpenSCAD

預計在 Windows 工作站建立 Local CAD Worker：

- FreeCAD Python Console / Macro / Python API。
- OpenSCAD CLI。
- STEP / STL 匯入匯出。
- 模型尺寸、干涉與網格檢查。
- 所有寫入先產生新版本，不覆蓋原始設計。

資料流：

`Hermes -> authenticated connector -> Local Bridge -> CAD Worker -> FreeCAD / OpenSCAD`

### 7.3 JLCPCB

- 產生 Gerber、Drill、BOM、CPL、Assembly Drawing、PCB STEP、STL / STEP。
- 執行檔案完整性與版本一致性檢查。
- 產生製造交付 ZIP 與檢查報告。
- 最終上傳、報價確認、付款及下單由使用者人工執行。
- 不可假設有公開 API 可自動完成所有下單流程。

## 8. 人工審核關卡（強制）

所有設計任務都必須遵循以下流程：

| 關卡 | 內容 | 未批准時 |
|---|---|---|
| G0 | 產品需求與規格 | 不可開始正式電路設計 |
| G1 | 元件選型與電路架構 | 不可建立正式 Schematic |
| G2 | Schematic、Datasheet、ERC | 不可進入 PCB Release |
| G3 | PCB Layout、DRC、RF / Power 審查 | 不可輸出正式 Gerber |
| G4 | 機殼、PCB 干涉、公差 | 不可輸出正式機構版本 |
| G5 | BOM / CPL / Gerber / STL 一致性 | 不可發布製造包 |
| G6 | 使用者最終批准 | 不可送交製造 |

AI 可以提出建議與草稿，但不得自行將任何關卡標記為「使用者已批准」。

## 9. 專案資料與版本管理

預計建立以下專案目錄：

```text
/srv/ai-electronics/
├── projects/
│   └── <project-name>/
│       ├── 00_requirements/
│       ├── 01_datasheets/
│       ├── 02_schematic/
│       ├── 03_pcb/
│       ├── 04_mechanical/
│       ├── 05_firmware/
│       ├── 06_manufacturing/
│       ├── 07_testing/
│       └── releases/
├── shared_skills/
├── templates/
├── logs/
└── backups/
```

版本管理原則：

- Git 管理規格、程式碼、設定、OpenSCAD、FreeCAD Macro。
- 大型 CAD / STEP / STL / PDF 可依需求使用 Git LFS 或物件儲存。
- EasyEDA 原生專案需定期匯出備份。
- Release 版本不可由 Agent 靜默覆寫。
- 每個製造包必須綁定唯一版號與檔案雜湊值。

## 10. 監控、備份與維護

必須提供：

- Hermes 服務狀態與重啟指令。
- 系統資源使用狀況。
- 磁碟使用量警示。
- 日誌輪替與保留政策。
- 每日或每週備份策略（先提出成本與保留天數供確認）。
- EBS Snapshot 或 S3 備份方案（須確認成本與權限）。
- Hermes 更新前備份。
- 更新後健康檢查。
- 災難復原步驟。

## 11. 驗收標準

只有完成以下測試才算第一階段部署完成：

1. AWS 身分、Region、資源規格及成本估算已確認。
2. EC2 可正常啟動及停止。
3. 可透過 SSM 或核准的安全通道管理 EC2。
4. Hermes 已依官方方式安裝，並能顯示版本。
5. Hermes 可作為非 root 使用者執行。
6. Hermes 服務可重啟，重啟後必要設定與狀態仍存在。
7. 管理入口沒有未授權公網暴露。
8. 日誌沒有洩漏 Secret。
9. 至少完成一個基本對話及工具呼叫測試。
10. 專案目錄可建立、讀寫及備份。
11. 提供資源清單、部署步驟、成本估算、更新與刪除方式。
12. 清楚列出尚未完成的 Local Bridge、EasyEDA、FreeCAD、JLCPCB 整合工作。

## 12. 執行代理（Kiro CLI）的工作方式

請依照以下順序執行：

### Step A：Discovery（只讀盤點）

執行代理先檢查 `aws` 指令、AWS Profile、Account、Region、權限、可用 VPC / Subnet、SSM 狀態及成本資訊。

此步驟不得建立或修改任何 AWS 資源。

### Step B：Deployment Plan（提出計畫）

輸出：

- 預計建立的 AWS 資源。
- EC2 型號與理由。
- OS 與磁碟規格。
- IAM Role / Policy 草案。
- Security Group 規則。
- 管理連線方式。
- 預估月費。
- 安裝 Hermes 的官方依據。
- 可能風險與回復方式。

等待使用者批准後才執行。

### Step C：Provision（佈建）

只建立已批准的資源。每個重要變更前說明將執行的命令與影響。

### Step D：Install（安裝）

依 Hermes 官方文件安裝，記錄版本與設定。不要猜測官方 CLI 指令；若文件不明確，先查官方文件或停止回報。

### Step E：Secure（安全設定）

完成非 root 執行、IAM 最小權限、私有管理入口、Secret 保護、日誌與備份。

### Step F：Test（驗收）

逐項執行第 11 節驗收測試，提供實際結果。不得把未測試項目標記為通過。

### Step G：Handover（交付）

交付：

- AWS 資源清單與識別資訊。
- Hermes 版本與安裝來源。
- 服務管理指令。
- 安全連線方式。
- 模型 Provider 待設定項目。
- 成本估算。
- 備份與還原方法。
- 刪除資源 / 停止計費指引。
- 第二階段 Local Bridge、EasyEDA Pro、FreeCAD 整合計畫。

---

## 13. 最終成功定義

第一階段完成時，應有一個安全、可維護、可擴充的 Hermes Agent 中央控制服務。

它能接收任務、使用已設定的模型、管理 Agent / Skill、保存專案資訊，並準備好在第二階段連接 Windows 工作站上的 EasyEDA Pro 與 FreeCAD。

**不要把「Hermes 已安裝」誤認為「AI 電子產品設計自動化已完成」。本階段只完成 Hermes 基礎平台。**
