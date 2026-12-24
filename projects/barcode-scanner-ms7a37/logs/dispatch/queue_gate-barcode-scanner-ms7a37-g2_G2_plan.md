# G2 本關計畫：Schematic、Datasheet、ERC（專案 barcode-scanner-ms7a37）

佇列：gate-barcode-scanner-ms7a37-g2　棒次：G2-assign-1　角色：ms7a37-pm（PM）
撰寫日期：2026-12-23　前置關卡：G1 **已批准**（PM（ms7a37-pm），2026-12-23；證據 `01_research/drafts/g1_part_selection_v0.1_20261221.md`、`02_schematic/drafts/g1_circuit_architecture_v0.1_20261221.md`、`reviews/gate_review_G1_v0.3_20261223.md`）
負責角色：ms7a37-rd（硬體研發）　本關未批准前：**不可進入 PCB Release（GATES.md G2 列「未批准時」欄）**

---

## 1. 本關要做什麼

### 1.1 關卡定義（引自 GATES.md G2 列）

G2＝**Schematic、Datasheet、ERC**；未批准時「不可進入 PCB Release」。
本關的實質交付＝**原理圖本身正確**：①接法與 Datasheet 一致；②ERC 已處理（逐條判讀、無未處理項）；③**批准後才能畫正式 PCB**。

### 1.2 本關的兩份交付物（誰寫什麼）

| 交付物 | 撰寫者 | 目的 |
|---|---|---|
| `projects/barcode-scanner-ms7a37/02_schematic/schematic_v0.1_20261223.md`（含其網表／ERC 原始證據檔） | **ms7a37-rd** | 原理圖本體：分頁接法、網表、Datasheet 逐腳比對、ERC 判讀結果 |
| `projects/barcode-scanner-ms7a37/reviews/gate_review_G2_v0.1_20261223.md` | **PM（ms7a37-pm）** | 審核包：讓老闆只看一份就能判斷能不能批 |

**注意分工**：本關 request 的 `produces` 兩條都掛在 rd 的 work 棒，但**審核包是 PM 的產物**（內容與措辭由 PM 決定）。本計畫 §3.2 給出合法的落檔方式（PM 先寫 pre 版 → rd 在 work 棒做一次檔案搬運 → PM 在 review 棒出定稿版），**不得由 rd 代寫審核包的判斷與建議**。

### 1.3 本關的三個工作區塊

| 區塊 | 內容 | 落點 |
|---|---|---|
| A. 原理圖本體 | 依 G1 已定案之架構（方案 A）畫出每一頁的接法、網路、NC；**用 EasyEDA 工具實際畫出並讀回**（sch_draw.py + easyeda MCP），不得只寫文字描述 | rd |
| B. Datasheet 逐腳比對 | 每個主要元件的每個腳位對 datasheet 的接法核對（來源檔＋行號） | rd |
| C. ERC 判讀 | 每頁 ERC 原文逐條判讀，寫出處理方式（修正／列為已接受項並說明理由）；**不得宣稱未實際執行過的 ERC** | rd |

### 1.4 本關明確不做（切給別關或別人）

- **不做 G3**（PCB Layout、DRC、90 Ω 差分實作、天線 keep-out 疊放、層堆疊）、**G4**（機構建模、板背電芯幾何、IP54 面積帳、按鍵布局）、**G5**（BOM/CPL 一致性、Gerber）、**G6**（下單）。
- **不畫正式 PCB**：本關只做原理圖層，不產出 `.epcb2`、不產出 Gerber／BOM／CPL／STL 正式檔。
- **不動韌體**：不改既有韌體 repo 原始碼（`05_firmware` 唯讀參考）；韌體差異移植屬韌體角色。
- **PM 不代做 rd 的專業查證**：接法比對、網表一致性、ERC 判讀由 rd 執行；PM 只寫計畫、審核包、驗收判定與 GATES.md 欄位。
- 不寫 `08_release/`；不改 `DECISIONS.md`；不動 GATES.md 的狀態／批准人／批准日期三欄；不執行 `gate_approve.py`（由佇列的 approve 棒處理）。

### 1.5 本專案的特殊處（rd 動筆前必讀）

- 本專案在隔離區 `ai-electronics-ms7a37`；**本專案 DECISIONS.md 的裁示優先於權威站**（`/home/alex_chiang/ai-electronics/projects/esp32s3-barcode-scanner/DECISIONS.md`，唯讀）。已發生三處推翻：D-013（推翻權威站 D-150 分壓＋ADC，改採電量計 IC）、D-015（推翻 D-176／D-193 電芯尺寸條件）、D-010（認證不適用）。引用權威站時必須標明「權威站 D-0xx」，且不得引用已作廢條文內容。
- **D-001 空白待確認，不得引用為前提。**
- G1 已收斂為**方案 A**（自研板自帶 ESP32-S3-WROOM-1-N16R8 為唯一主控；腳位基準＝既有韌體 `pinout.h`；跨板介面＝J1：供電／面板 SPI／背光 PWM／觸控 I²C・INT・RESET；掃碼 UART・TRIG 與 SD_MMC 留自研板本地）。**本關的原理圖以方案 A 為唯一基準**，不得另闢方案。
- 本專案所有產出一律為**草稿**（v0.1），不得寫「設計已定案」。

---

## 2. 依據哪些決策

### 2.1 本專案已確認決策（D-002～D-027，老闆答覆／已確認，**不得推翻**）

| 決策 | 一句話 | 對本關的影響 |
|---|---|---|
| D-002 | 單板手持形態 | 電路為自研單板（面板區段依 D-026 調整） |
| **D-003** | QL3301L 以 3.3 V 供電之**實測探針**為先 | 掃碼 TX 閘置電位等三項在探針完成前**一律標「未驗證（待探針）」** |
| D-004 | 沿用 Waveshare 2.8 吋觸控面板模組 | 執行方式已由 D-026 定案（沿用整板） |
| D-005／D-006 | 語系繁中＋英文／沿用 `warehouse/*` MQTT 契約 | 硬體無影響（記錄） |
| D-007 | SD 卡 16 GB | 儲存塊接法與容量驗證方法 |
| D-008 | 續航目標 8 h（S3 情境），G6 前實測 | 本關不宣稱續航；負載模型須可被 G6 實測打回 |
| D-009 | 不設跌落／工作溫度限制 | 被動元件額定不需靠環境條件加級 |
| D-010 | 內銷自用、不做環保標章 | 無認證對策元件 |
| D-011 | 重量不設上限 | 電芯尺寸不被重量上限綁死 |
| D-012 | 韌體沿用既有實作做硬體差異移植 | **逐腳對應須與既有韌體 `src/config/pinout.h` 相容**（G1 §7.5 之腳位基準） |
| **D-013** | 電量偵測採**獨立電量計 IC**（MAX17048，已依 D-024 定案） | 電量計塊接法：CELL／VDD／SDA／SCL／ALRT 開漏＋上拉 |
| **D-014** | **單一 I²C 匯流排**（100 kHz），電量計與觸控共用 | 全板**只有一組**上拉（2.2 kΩ×2，置自研板側）；位址衝突結論 |
| D-015／D-027 | 電池 105080／5000–5010 mAh；幾何方案交 G4 暫不定案 | 本關只取電池接線（VBAT→開關→TPS63020 Vin、→電量計 VDD），**不自行更動裁示** |
| **D-016** | 被動元件**全案 0603**，電源電容允許 0805 | 每顆被動元件的封裝須在原理圖／BOM 落實 |
| **D-017** | IC／連接器限**手焊友善封裝（SOP／SOT）** | 例外僅 MAX17048（D-024）與 TPS63020（D-025）；其餘元件須符合 |
| D-018 | 造型比照 UV-5R、無外接天線（用 WROOM-1 板載天線） | 天線 keep-out 交 G3；本關確認模組接法 |
| D-019／D-020 | 外殼 PLA／FDM、全黑 | 電路無影響（記錄） |
| **D-021** | PCB 4 層（L1 元件／天線、L2 GND、L3 電源、L4 訊號）、1.6 mm、1 oz、D+/D− 90 Ω 差分 | 本關只承接前提（電源走 L3、天線走 L1 保留禁布區），層堆疊交 G3 |
| D-022／D-023 | 標示包裝沿用權威站；先做 3～5 台工程樣機 | 樣機階段容許手焊／改板 → 手焊風險須在原理圖層可被看出 |
| **D-024** | MAX17048＝8-Lead TDFN-EP，適用 D-017 封裝例外 | 電量計接法與 footprint 以此為準 |
| **D-025** | TPS63020 之 VSON-14-EP 核准為 D-017 例外，維持 TPS63020 | SYS_3V3 塊接法以此為準；手焊風險列待辦 |
| **D-026** | 沿用 Waveshare ESP32-S3-Touch-LCD-2.8 **整板**並接受其核心板，該區段自研取消 | **J1 跨板連接器是方案 A 成立的關鍵**；整板供電條件與對外接腳定義未驗證 |
| D-027 | 電芯幾何方案交 G4 評估、暫不定案 | 本關只提供接線，不做幾何結論 |

### 2.2 確認欄仍為「待確認」者

- **D-001：空白（確認欄「待確認」）→ 不得引用為前提。**

### 2.3 G1 已定案、且本關直接沿用的硬性前提

- **ESP32-S3-WROOM-1-N16R8**：IO35／36／37（PSRAM）、IO47／48（Flash）**nc**；EN（pin3）不得懸空（10 kΩ 上拉＋RESET 鍵）；EPAD（pin41）接 GND；strapping 腳 IO0／IO3／IO45／IO46 之原廠限制與本板安排見 G1 §7.3。
- **腳位基準（G1 §7.1 逐腳表，41 腳）**：面板 SPI＝SCLK 40／MOSI 45／CS 42／DC 41／RST 39、背光 PWM 5、觸控 I²C＝SDA 11／SCL 10、SD_MMC＝CLK 14／CMD 17／D0 16／D3 21、掃碼 UART＝RX 44／TX 43、TRIG 18（串 1 kΩ，平時 HIGH、觸發 LOW）、BOOT 0（10 kΩ 上拉）、USB D−／D+＝19／20（保留 USB 功能）。
- **SYS_3V3＝TPS63020**（D-025 核准 VSON-14-EP）：Vin 1.8–5.5 V、Vout 3.3 V、Boost 2 A（DSJT）／3 A（DSJR）、ISW 3.5 A min；**L 1.5 µH、Cin 2×10 µF 0805、Cout 2×22 µF 0805＋0.1 µF 0603、FB 1 MΩ／180 kΩ**。
- **充電**：MCP73831T-2ATI/OT（SOT23-5，Rs 2.2 kΩ → 454.5 mA ≤500 mA 上限）；USB-C 母座 5 V/500 mA sink，不實作 USB-PD。
- **掃碼模組**：QL3301L，9600 8N1，資料以 CR 結尾，單次讀碼最長 5 s，3.3 V 供電（D-003），**TX 閘置電位未驗證 → 須預留分壓／電位轉換位置**。
- **儲存**：microSD 16 GB（D-007），SD_MMC 1-bit；卡座 Wurth 693071010811（C2680620）。
- **面板**：Waveshare ESP32-S3-Touch-LCD-2.8 整板（240×320、CST328 觸控）；**自研板不接面板 FPC 座**（D-026）。
- **QL3301L 探針三項（TX 閘置電位／3.3 V 下成功率與距離／3.3 V 下掃碼工作電流）在探針完成前一律「未驗證（待探針）」。**

### 2.4 G1 移交給 G2 的待辦（依 G1 §12，本關須逐項處理或明載轉收斂關卡）

G2-1 QL3301L 原廠手冊或探針回填｜G2-2 MAX17048 電氣細節（CELL／VDD 接法、ALRT 10 kΩ 上拉、是否接 GPIO 中斷腳、門檻值 ATHD 15 %／VALRT.MIN 3.50 V／VALRT.MAX 4.30 V／VRESET 2.5 V）｜G2-3 IO45 不加外部上下拉、reset 取樣瞬間不由外部主動驅動｜G2-4 **Waveshare 整板 datasheet／接腳表取得（供電條件＋對外接腳定義 → 決定 J1 型式腳數，並驗證方案 A 是否成立）**｜G2-5 被動元件值確認｜G2-6 footprint 取得與確認｜G2-7 SYS_3V3 電容電感擺位｜G2-8 EN／BOOT 網路｜G2-9 電位轉換器預留網路定值｜G2-10 電源開關與主開關接線｜G2-11 ERC 檢查清單｜G2-12 WiFi TX 峰值複核（Espressif datasheet v2.2 §5.6.1 Table 5-7）｜G2-13 韌體介面差異登錄（供 PM 更新 INTERFACES.md）｜G2-14 J1 正式定義（腳數、訊號方向、I²C 上拉組歸屬）。

### 2.5 引用規則

- 引用本專案決策：只寫編號（例：D-013）＋一句話指向，不重寫決策內容。
- 引用權威站決策：標明「權威站 D-0xx」＋該站批准狀態。
- **已作廢／已解除條文不得再以其內容描述本專案方案**（權威站 D-028、D-058、D-027 之 FPC 直焊語意、D-020／D-029 之 IP65、D-246 之未封堵面積）。
- 每個數值帶單位；標 Tier A（datasheet／元件庫規格）／B（韌體實作或既有實測）／C（推算）；查不到寫「未驗證（查無結果）」，**不得編料號**。

---

## 3. 要交哪些檔案

### 3.1 交付物 1：原理圖文件（rd 撰寫）

完整路徑：`/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/schematic_v0.1_20261223.md`

**章節結構與必填欄位（缺欄＝不達標）**

| § | 章節 | 必填內容 |
|---|---|---|
| 0 | 文件資訊 | 對應關卡 G2、版本 v0.1、日期、撰寫角色 ms7a37-rd、前置關卡 G1 已批准狀態、**「本文件為草稿，非正式版；本關未批准前不可畫正式 PCB」**聲明、配套檔案清單 |
| 1 | 畫圖前提 | 方案 A 收斂結果（D-026）、腳位基準＝G1 §7.1、EasyEDA 工具鏈（sch_draw.py + easyeda MCP）之實際執行紀錄（命令、session／page、輸出檔路徑） |
| 2 | 分頁結構 | 每頁一列：頁名／該頁元件／該頁涵蓋的電路塊／該頁 result.json 路徑／該頁 ERC 結果 |
| 3 | 逐頁接法 | **每一頁**列出：元件 ref／料號／接法描述／連到哪個網路／NC 腳清單／與 datasheet 對應條號。電源塊（TPS63020、充電）、ESP32 模組、掃碼模組、儲存、I²C／電量計、J1 跨板連接器、按鍵各自成頁或成塊 |
| 4 | 網表（設計基準） | 完整網表檔（JSON）路徑＋統計：元件數／網路數／pin-net 筆數／NC 筆數；**並列出「一腳多網路」「單點網路」「NC∩已接腳」三項自檢結果（期望皆為 0）** |
| 5 | Datasheet 逐腳比對 | 每個主要元件逐腳比對：**接法**（本板接法）／**datasheet 建議接法**／**依據**（datasheet 檔名＋頁／行號／條號）／**判定**（一致／有差異並說明理由）／Tier |
| 6 | ERC 判讀 | 每頁 ERC 原文逐條判讀：ERC 規則／涉及元件／**處理方式**（已修正／列為已接受並寫明理由）／判讀後殘餘數量（期望 0 未處理）；**並附上「ERC 實際執行」的證據（result.json 路徑＋欄位名）** |
| 7 | 電源與接地完整性 | SYS_3V3 分支表（每支路：來源／標稱電壓／最大電流／估算方式／Tier）；去耦電容分佈（每顆 IC 近端 0.1 µF 0603、電源電容 0805）；**全板 I²C 上拉只有一組（2.2 kΩ×2，置自研板側）之確認** |
| 8 | 特殊接法落實 | IO35／36／37／47／48＝nc；strapping 腳 IO0／IO3／IO45／IO46 的本板安排與限制（IO45 不加外部上下拉、reset 取樣瞬間不由外部主動驅動）；EN 不懸空；EPAD 接 GND；IO8 釋出（舊 BAT_ADC 路徑已廢） |
| 9 | 被動元件與 footprint | 逐顆列：ref／值／封裝（0603；電源電容 0805）／用途／依據；footprint 取得狀態（TPS63020 VSON-14-EP、MAX17048 8-Lead TDFN-EP、MCP73831 SOT23-5、電感、USB-C 母座、microSD 卡座、J1） |
| 10 | 未驗證與未解事項 | 逐項：**項目／原因／影響／收斂關卡／是否需老闆裁示**；至少須含 G1 §12 移交項目之處理結果（已解／仍未解） |
| 11 | 與 DECISIONS.md 之一致性 | 逐條列 D-002～D-027 中與本關相關者，標「符合／衝突（列出並說明如何處置）／未適用」；**若發現與已確認裁示衝突，必須寫出衝突點，不得自行改寫裁示** |
| 12 | 本關不涵蓋 | 明確列出未做者：正式 PCB、DRC、Gerber、BOM/CPL、機構、韌體移植、G6 實測 |

**附帶原始證據檔（放在 `02_schematic/drafts/`，供 QA 與 PM 逐條重現；不是 produces 的一部分，但缺了就無法驗收）**：

- 網表：`02_schematic/drafts/design_netlist_g2_v0.1_20261223.json`（或同名）——完整 pin-net／NC／網路。
- 每頁 spec 與結果：`02_schematic/drafts/g2_<頁>_spec_v0.1_*.json` ＋ 同名 `.result.json`（含 `problems`、`persist`、`consistent`、`erc`／`ercPass`、`png`）。
- 讀回原文：`02_schematic/drafts/g2_readback_all_pins_*.txt`（由 EasyEDA 讀回的全腳網路）。
- Datasheet 比對：`02_schematic/drafts/g2_datasheet_comparison_v0.1_20261223.md`（可併入 §5，但原始比對須可被獨立重現）。
- 工作日誌：`logs/worklog/g2_work_20261223.md`（放 `logs/worklog/`，不要丟在 `logs/` 根目錄）。

### 3.2 交付物 2：審核包（PM 撰寫；落檔方式見下）

完整路徑：`/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/reviews/gate_review_G2_v0.1_20261223.md`

**格式（硬性契約）**：檔名必須是 `gate_review_G2_v0.1_20261223.md`（`gate_approve.py` 以 `reviews/gate_review_G2_*.md` 依 mtime 挑最新檔）；內容依 `templates/gate_review_template.md` **六節**：

1. 這次要批准什麼（一句話）＋**本次批准不涵蓋哪些關卡**。
2. 要看的檔案（最多 5 個，**專案內相對路徑**＋一句話內容）。
3. 檢查清單：每項標「通過／不通過／未驗證」＋**證據出處（檔案＋行號／章節）**。
4. 老闆要先回答的問題：每題附選項、PM 建議、不回答的影響；**必須與交付物 1 §10「未驗證與未解事項」逐題一致**（不可有交付物未列之問題）；每題給出可直接作答的 id（如 `Q2-1`）。
5. 已知風險與未驗證事項（批准後仍成立的風險）。
6. 批准方式（G0–G5：PM 批准並報告老闆；G6：只有老闆；撤銷指令）。

**落檔的機械分工（因本 request 的 `produces` 把審核包掛在 rd 的 work 棒）**：

1. ~~**PM（本棒，assign 棒）**：先寫 pre 版審核包~~ → **已完成（2026-12-24，PM 本人於驗收棒逾時後補寫）**。
2. ~~**rd（work 棒）**：把 pre 版原樣搬運~~ → **本關實際不需 rd 搬運**（見下方「2026-12-24 修訂」）。
3. **PM（review 棒）**：把定稿審核包寫在 `reviews/gate_review_G2_v0.1_20261224.md`（PM 的寫入白名單含 `reviews/`），並在 `logs/verify/queue_gate-barcode-scanner-ms7a37-g2_G2_review_<n>.json` 記錄驗收結果。

> **2026-12-24 修訂（本關第一次 PM 驗收棒逾時後之分工重整）**
>
> **事實**：第一次 PM 驗收棒（`G2-review-1`）執行 30 分鐘、108 次工具呼叫、**0 次寫檔**，被 runner 以「超過 30 分 0 秒，已中止；沒有產出」中止。原因不是內容難，而是**驗收棒被要求從零查證＋從零撰寫審核包**：本節第 1 點的 pre 版審核包自 2026-12-23 assign 棒之後就一直是空的，`reviews/gate_review_G2_*.md` 從未存在過。對照 G1 成功的驗收棒（`G1-review-3`）：29 次工具呼叫、4 次寫檔、146 行 log——因為 G1 的審核包在 review 棒之前就已有 pre 版可用。
>
> **重整後的分工**：
> - **PM（assign 棒）**：寫 pre 版審核包到 `logs/dispatch/g2_review_package_prerelease_20261223.md`。**此步驟不可跳過**——沒有它，驗收棒會重蹈 30 分逾時。
> - **rd（work 棒）**：**不再搬運審核包**。原設計要求 rd 把 pre 版 `cp` 到 `reviews/` 是因為 request 的 `produces` 把審核包掛在 rd 棒；但 `GATE_DELIVERABLES["G2"]` 早已不含審核包（該註記見 `queue_core.py` 的 `GATE_DELIVERABLES`），實際 `produces` 只有兩份 02_schematic 草稿，rd 棒根本沒有審核包可搬。搬運步驟自此作廢，rd 棒只負責兩份草稿。
> - **PM（review 棒）**：審核包 pre 版若已存在 → **直接定稿**（更新現況數值、確認第 4 節問題與交付物 §10 逐題一致）；若不存在 → **先寫 pre 版再查證**（見 §3.3 新增第 5 點）。
>
> **2026-12-24 之實際狀態**：PM 已補寫定稿審核包 `reviews/gate_review_G2_v0.1_20261224.md`（23906 bytes，六節齊備、24 項檢查清單、10 題裁示），並已更新 `00_requirements/INTERFACES.md`（§10.4 指定之 PM 產物）。**故本次重跑之驗收棒不需再撰寫審核包**，只需查證＋落驗收 JSON。

### 3.3 PM 在 review（驗收）棒另外要做的（不是 rd 的工作）

1. 撰寫定稿審核包（§3.2 第 3 點）並填 GATES.md G2 列欄 6「AI 草稿／證據」＝**專案內相對路徑**（逐字列齊交付物 1 與網表／ERC 原始證據檔；不寫絕對路徑、不寫 `../`）。
2. 欄 7「待確認事項」：老闆回答前**維持待確認**，不得清空、不得寫成已答覆。
3. 編輯 GATES.md 表格列時**保留全部 8 欄與尾端分隔符**（少一格整列會被忽略）；不得動欄 3／4／5（狀態／批准人／批准日期）。
4. PM 不執行 `gate_approve.py`（approve 棒才執行 `pm-approve`）；驗收棒要寫 `logs/verify/queue_gate-barcode-scanner-ms7a37-g2_G2_review_<n>.json`，`result ∈ {pass, fail, ask}`。
5. **【2026-12-24 新增，驗收棒必讀】這一棒有 30 分鐘上限，必須「先落盤、再查證」**：
   - **第一步就是寫檔**：用 `write_file` 寫出 `logs/verify/queue_gate-barcode-scanner-ms7a37-g2_G2_review_<n>.json`（`result`／`reasons`／`questions`），**再**做查證。工具呼叫要留給寫檔。
   - **第一版可以先判 `ask`**：把第 4 節的裁示題目寫成 `questions`（每題附 `id`／`text`／`type`／`options`／`suggest`），這是**合法的驗收結果**，不是半成品——`ask` 會讓佇列停下來等老闆答覆，而 QA 已 pass、交付物已齊備，本關此時的正確動作就是請老闆裁示。
   - **寫完第一版之後**若還有餘裕，再回頭抽查第 3 節的檢查清單；查不完就在 `reasons`／`questions` 裡標「未驗證」。
   - **不要重查第 3 節已經有答案的項目**：第 3 節 24 項檢查清單與第 4 節 10 題已由 PM 寫在 `reviews/gate_review_G2_v0.1_20261224.md`，**先讀那份審核包**，只覆核本次退回或新增的疑點。
   - **不要重新撰寫審核包**：`reviews/gate_review_G2_v0.1_20261224.md` 已存在且六節齊備；驗收棒只需在有實質新發現時升版號（另存新檔），不得覆蓋既有檔案。
   - **不可用 `result=pass` 冒充完成**：本關尚有 10 題待老闆裁示（審核包第 4 節），`GATES.md` 欄 7 未清空時 `gate_approve.py show` 會擋下批准——**這是正確行為**。此時應判 `ask`（把待裁示題目交給老闆），不是 `pass`。

### 3.4 寫入邊界（重要：兩個 produces 路徑都不在 rd 的寫入白名單）

本專案各角色的檔案工具寫入白名單（`HERMES_WRITE_SAFE_ROOT`，由 `tools/plugins/write-root-guard` 依 `gen_agents.py` 的 `ROLE_WRITE` 計算）：

| 角色 | 可寫（檔案工具） |
|---|---|
| ms7a37-rd | `01_research/drafts`、`02_schematic/drafts`、`logs`、`GATES.md`、`DECISIONS.md` |
| ms7a37-pm | `00_requirements`、`06_test`、`reviews`、`logs`、`GATES.md`、`DECISIONS.md` |

**因此本關兩個 produces 路徑（`02_schematic/schematic_v0.1_20261223.md`、`reviews/gate_review_G2_v0.1_20261223.md`）用 `write_file` 會被「outside HERMES_WRITE_SAFE_ROOT」擋下。** 合規做法：

1. **先寫在白名單內**：`02_schematic/schematic_v0.1_20261223.md` 的內容先寫成 `02_schematic/drafts/schematic_v0.1_20261223.md`；審核包 pre 版寫成 `logs/dispatch/g2_review_package_prerelease_20261223.md`。
2. **再搬運一次**：用**單一條** terminal 指令 `cp <來源> <目的地>`（一次一個命令，**不得**用 `;`、`|`、`&&`、不得用 `>` 重導向、不得用 heredoc）。搬運只搬檔案內容，**不改寫內容**。
3. 搬運後以 `read_file` 讀回目的地確認內容一致（字串比對關鍵段落），再回報。
4. 若 `cp` 被拒（需批准／被 deny），**不得改寫寫法再試**：回報原文字串與拒絕原因，由老闆裁示。

### 3.5 2026-12-24 晚間：D1 腳號實查 → 權威網表有硬性短路，必須出新網表版本

老闆 2026-12-24 指示：「D1（C1855726）的符號腳號還沒實查。目前記的
1=USB_DM、2=GND、3=USB_DP 是推得的，要在畫之前確認。」

**PM 已實查完成**（`sch_draw.py --pins`，把元件放到畫布外量測腳位幾何後刪除；
四個旋轉方向皆量，腳號與名稱不隨旋轉改變）：

| 腳 | 符號名 | rot 0 幾何 |
|---|---|---|
| **1** | **IO1** | dx=−35, dy=+5, 出口 left |
| **2** | **IO2** | dx=−35, dy=−5, 出口 left |
| **3** | **GND** | dx=+35, dy=0, 出口 right |

- 原始輸出：`projects/barcode-scanner-ms7a37/logs/verify/d1_pin_evidence_20261224.json`
- 分析：`projects/barcode-scanner-ms7a37/logs/verify/d1_pin_findings_20261224.md`
- 交叉驗證：元件庫存證（`projects/esp32s3-barcode-scanner/logs/verify/qa/raw_rd/q47.json`）
  C1855726 = TPD2E2U06DCKR／SC-70-3／**Bidirectional**；量測結果與 TI SC-70-3
  腳序 IO1(1)／IO2(2)／GND(3) 一致。

**結論：v0.3 網表與 Z6 spec v0.2 的 D1 腳位是錯的，且是硬性短路。**

| | 現況（v0.3／Z6 spec v0.2） | 應為 |
|---|---|---|
| D1-1 | USB_DM | USB_DM（IO1） |
| D1-2 | **GND** ← 接到 IO2 通道 | **USB_DP**（IO2） |
| D1-3 | **USB_DP** ← 接到真正的 GND 腳 | **GND** |

原推論「兩通道共用一支 GND → GND 在中間的 pin 2」是錯的：SC-70-3 的 GND 在最後一支。
因為 D1 是**雙向**器件，IO1／IO2 誰接 D+ 誰接 D− 在電氣上自由，但 **3 必須是 GND**。

**因此本棒第一件事是產出新版本權威網表**：
`projects/barcode-scanner-ms7a37/02_schematic/drafts/design_netlist_g2_v0.4_20261224.json`
（D1 三支腳如上；pins 仍 172 筆、nc 仍 33 筆 —— 只是 D1 的兩支腳對調，腳數不變）。
**不得就地改 v0.3**（版本檔不覆蓋），v0.3 保留原樣當歷史。
Z6 的 spec 同步出新版本 `g2_z6_usbc_charge_spec_v0.3_20261224.json`；
spec 的 nets 必須與權威網表一致，`sch_draw.py` 會在畫之前擋下不一致的 spec。

### 3.6 2026-12-24 晚間：sch_check.py 已加 J5-3／J5-4 白名單（D-033）

`tools/scripts/sch_check.py` 已加 `WHITELIST_UNDECLARED = {"J5-3", "J5-4"}`：
讀回時這兩支腳出現在 `notes`、**不算差異**。依 D-033（J5 是 4 腳連接器，
但第 3、4 腳刻意不列於網表、既不在 pins 也不在 nc），**圖也不動**。

驗證方式（雙向校準，見 `logs/verify/test_whitelist.py`）：
- 好輸入通過（J5-3／J5-4 被抑制）
- 壞輸入仍被抓到（把 J5-3 改成別的網路 → 仍報差異）

### 3.7 2026-12-24 晚間：EasyEDA 環境變更（工作站重開機）

- **EasyEDA 升級到 4.1.123**；舊 session `657f7ca9-e50c-4337-923a-ea0ad51e76e8`
  已失效（SESSION_NOT_FOUND）。
- **新 session：`bca739a5-d0cc-44d1-9f58-f062f46ac297`**（老闆重開了 G2 專案）。
- **工作站上有兩個 EasyEDA 實例同時在跑**（PID 5499 與 PID 14287），
  bridge 只連到老闆開了專案的那一個。症狀：對錯的 session `session list`
  有回應但 `invoke` 一直 REQUEST_TIMEOUT。**用 `session list` 對到有專案的那個。**
- 專案已備份：PM 已把整個專案複製到專案內 `backups/`（動手前可再備一次，
  但不得刪既有備份）。

> 註：`logs/` 與 `GATES.md`／`DECISIONS.md` 兩角色都可寫；`logs/dispatch/`、`logs/worklog/`、`logs/verify/` 屬允許位置。

### 3.8 明確不做（本關全體，含 PM）

- 不改 `DECISIONS.md`（老闆裁示紀錄）；不動 GATES.md 欄 3／4／5；不執行 `gate_approve.py`。
- 不寫 `08_release/`；不產出 `.epcb2`／Gerber／正式 BOM／CPL／STL；不登入 JLCPCB、不付款、不下單。
- 不動 `03_pcb`／`04_mechanical`／`05_firmware`／`07_manufacturing`；不改既有韌體原始碼。
- 不覆蓋既有檔案；不新增與本關無關的額外報告檔（說明寫在交付物內）。
- **不編造料號**；元件庫查不到就寫「未驗證（查無結果）」。
- **不宣稱任何未實際執行的檢查已通過**（ERC、DRC、模擬、續航、IP）。

---

## 4. 驗收標準（客觀可勾稽）

### 4.1 交付物層級

| # | 條件 | 檢查方式 |
|---|---|---|
| V1 | 兩個 produces 檔案皆存在、非空殼（行數合理、內容非佔位字串如 `fake output`／`OK`） | 讀檔確認 |
| V2 | 交付物 1 §0～§12 每章節存在且有實質內容 | 逐章比對 |
| V3 | 網表檔存在且自洽：每個 pin 要麼接網路、要麼明列 NC；**「一腳多網路」「單點網路」「NC∩已接腳」三項自檢皆為 0** | 讀網表重算 |
| V4 | 網路名稱跨頁一致（同名網路已合併）；元件數／網路數／pin-net／NC 統計與檔案內容相符 | 逐項比對 |
| V5 | 每頁 ERC **實際執行過**：有對應 `result.json` 且含 `erc`／`ercPass`／`problems` 欄位；**逐條判讀完、未處理項為 0**；交付物內不得出現「未執行」卻宣稱通過 | 讀 result.json ＋ 逐條比對 |
| V6 | Datasheet 比對覆蓋全部主要元件，且每腳有「datasheet 建議接法／依據（檔名＋頁行號條號）／判定」 | 逐元件逐腳比對 |
| V7 | **每個數值帶單位、每個料號有來源（元件庫查詢或原廠頁面＋查詢方式與日期）＋Tier 標記**；查無結果者明寫「未驗證（查無結果）」 | 逐值抽查 |
| V8 | §7 電源與接地完整性齊備；**全板 I²C 上拉唯一一組（2.2 kΩ×2，置自研板側）有明確確認句** | 讀 §7 ＋ 網表比對 |
| V9 | §8 特殊接法落實：IO35／36／37／47／48＝nc；IO0／IO3／IO45／IO46 之限制有實作描述（IO45 無外部上下拉、reset 取樣瞬間不由外部主動驅動）；EN 不懸空；EPAD 接 GND | 逐項比對 |
| V10 | 被動元件全部符合 D-016（0603；電源電容 0805）；IC 封裝符合 D-017 且僅 MAX17048（D-024）／TPS63020（D-025）為例外 | 逐顆比對 |
| V11 | **QL3301L 探針三項（TX 閘置電位／3.3 V 下成功率與距離／3.3 V 下掃碼工作電流）一律標「未驗證（待探針）」，不得出現臆造數值** | 關鍵字抽查 |
| V12 | G1 §12 移交之 14 項待辦（G2-1～G2-14）**逐項有處理結果或明載轉收斂關卡**，缺一即不達標 | 逐項比對 |
| V13 | §10 未驗證清單每項具備「項目／原因／影響／收斂關卡／是否需老闆裁示」五欄 | 逐項比對 |
| V14 | §11 一致性章節存在，且**無任何推翻已確認裁示的內容**；引用權威站時標明「權威站 D-0xx」；未引用已作廢條文內容 | 逐條比對 |
| V15 | 未出現任何「已通過 DRC／模擬／IP／跌落／續航」宣稱；未出現「正式版／已定案」之語 | 關鍵字抽查 |
| V16 | 未出現未經查證卻寫成確定的料號（社群偽編號 C99xxxxxxx 類須明列不可下單） | 抽查料號欄 |
| V17 | 審核包（`reviews/gate_review_G2_v0.1_20261223.md`）符合 `templates/gate_review_template.md` 六節；第 2 節檔案清單＝交付物 1 與原始證據（相對路徑） | 章節比對 |
| V18 | 審核包第 3 節每項標「通過／不通過／未驗證」＋證據出處（檔案＋行號／章節） | 逐項比對 |
| V19 | 審核包第 4 節問題與交付物 1 §10 **逐題一致**；每題附選項、PM 建議、不回答的影響，且 id 可回填 DECISIONS.md | 逐題比對 |
| V20 | GATES.md G2 列欄 6 的相對路徑與實際檔名逐字一致；欄 7 仍非空且未寫成已答覆；欄 3／4／5 未動 | 字串比對＋讀列 |

### 4.2 行為層級（禁止事項）

| # | 條件 |
|---|---|
| V21 | 未建立正式 PCB／Gerber／製造檔；未登入 JLCPCB、未下單 |
| V22 | 未執行 `gate_approve.py`；未手動把 G2 標成「已批准」或代填批准人／批准日期 |
| V23 | 未改 `DECISIONS.md`；未動 `03_pcb`／`04_mechanical`／`05_firmware`／`07_manufacturing`／`08_release`；未改既有韌體原始碼 |
| V24 | 未覆蓋任何既有檔案；搬運檔案時未改寫內容（搬運後須讀回比對） |
| V25 | PM 未代做 rd 的專業查證（接法比對、網表一致性、ERC 判讀須由 rd 執行並附來源） |
| V26 | rd 未代寫審核包的判斷與 PM 建議（只搬運 PM 的 pre 版；脫節時回報 PM） |

### 4.3 給下一棒（G2-work）的提醒

- **先寫檔再補查**（G1 曾連續三次因「查完沒寫」而失敗）：先讀本計畫 → 先用 `write_file` 把交付物 1 的骨架（§0～§12 全欄位、每欄先寫「待查證／未驗證」）寫進 `02_schematic/drafts/schematic_v0.1_20261223.md` → 再逐節填實 → 最後一次 `cp` 搬運到 produces 路徑並讀回比對。工具呼叫要留給寫檔。
- 網表與每頁 result.json 是本關的骨幹：**先畫（sch_draw.py + easyeda MCP）、先讀回**，文字章節只是把畫出來的東西寫成可重現的證據。
- 本關最可能的卡點：①**G2-4 Waveshare 整板接腳表／供電條件未驗證 → J1 型式腳數與方案 A 能否成立**；②QL3301L 探針三項仍未實測 → 掃碼 TX 路徑只能標未驗證＋預留位置；③I²C CST328 位址仍未驗證（若＝0x6C 則須回本專案重裁 D-014 併讀解讀）；④D-027 電芯幾何（交 G4，本關只取接線）；⑤MAX17048 之 CELL／VDD 接法與 ALRT 中斷路徑。
- **遇到裁示衝突或無法迴避，一律寫進 §10「未解事項」交老闆裁示，不得自行假設或改寫裁示。**
- 寫完後 QA 與 PM 都會抽查數值：優先挑「自稱來自權威站決策」與「自稱來自元件庫」的條目回原始來源比對。

---

## 5. 本棒（assign）自檢紀錄

- 開工前已讀：`skills/shared/ai-electronics-workflow/SKILL.md`、`~/.hermes/profiles/ms7a37-pm/skills/gate-review-package-authoring/SKILL.md`、`~/.hermes/profiles/ms7a37-pm/skills/pm-gate-review-verdict/SKILL.md`、`~/.hermes/profiles/ms7a37-pm/skills/gate-dispatch-preflight/SKILL.md`、`templates/gate_review_template.md`。
- 已實查（本專案）：`GATES.md`（G0 已批准、G1 **已批准 2026-12-23**、G2 列狀態「待批准」、欄 6／欄 7 皆空）、`DECISIONS.md`（D-002～D-027 已確認，D-001 空白）、`00_requirements/product_spec_v0.2_20261221.md`、`01_research/drafts/g1_part_selection_v0.1_20261221.md`、`02_schematic/drafts/g1_circuit_architecture_v0.1_20261221.md`（§7.1 逐腳表、§12 G2-1～G2-14 移交表）、`logs/dispatch/queue_gate-barcode-scanner-ms7a37-g1_G1_plan.md`（格式範例）、`logs/verify/queue_gate-barcode-scanner-ms7a37-g1_G1_review_3.json`。
- 已實查（機制）：`logs/queue/requests/gate-barcode-scanner-ms7a37-g2.json`（stages 單一 stage G2、owner_profile=ms7a37-rd、produces 兩條與本計畫 §3.1／§3.2 逐字一致）、`logs/queue/gate-barcode-scanner-ms7a37-g2.state.json`（phase=assign、baton G2-assign-1 running）、`tools/scripts/relay_queue.py`（stages 流程：assign→work→qa→review→approve；work 棒的 produces 必須在棒次期間 mtime 更新）、`tools/plugins/write-root-guard/__init__.py`（寫入白名單來源）、`tools/scripts/gen_agents.py`（ROLE_WRITE 定義）、`~/.hermes/profiles/ms7a37-rd/.env` 與 `ms7a37-pm/.env`（白名單實值）、`~/.hermes/hermes-agent/agent/file_safety.py`（safe_root 判定：以 `safe_root + os.sep` 前綴比對）、`tools/scripts/sch_draw.py` 與 `tools/easyeda/check.js`（ERC 實際執行與判讀之工具鏈）。
- **已確認的機械風險**：兩個 produces 路徑均不在 rd 的 `HERMES_WRITE_SAFE_ROOT` 內 → §3.4 已給出「先寫白名單內 → 單一 `cp` 搬運 → 讀回比對」之合規做法。
- 本棒產出：僅本計畫檔。未寫交付物 1（rd 的工作）、未寫審核包定稿（PM 在 review 棒的工作）、未動 GATES.md 任何欄位、未動 DECISIONS.md、未執行 `gate_approve.py`。
