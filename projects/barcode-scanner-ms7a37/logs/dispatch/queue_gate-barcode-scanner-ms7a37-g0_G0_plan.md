# G0 本關計畫：產品需求與規格（專案 barcode-scanner-ms7a37）

佇列：gate-barcode-scanner-ms7a37-g0　棒次：G0-assign-1　角色：ms7a37-pm（PM）
撰寫日期：2026-12-21　前置關卡：無（G0 為第一關）

---

## 1. 本關要做什麼

### 1.1 關卡定義（引自 GATES.md 該列）

G0＝產品需求與規格；內容＝「產品要做成什麼樣子（功能、規格、尺寸、電源、環境、成本）」；未批准時「不可開始正式電路設計」。
GATES.md 對這一列的說明：產品需求與規格。

本關的實質交付＝**一份可被批准的產品規格書**（`product_spec_v0.1_20261221.md`）＋**一份讓老闆一眼能判斷能不能批的審核包**（`gate_review_G0_v0.1_20261221.md`）。

### 1.2 規格書必須涵蓋的 11 個面向（逐面向都要有內容，不准空殼）

| # | 面向 | 這一面向要回答的問題 |
|---|---|---|
| 1 | 產品形態與用途 | 手持／分體？使用情境（倉管查詢、盤點、輸入）？誰在用？ |
| 2 | 掃描功能與碼制 | 支援哪些 1D/2D 碼制？解碼發生在哪（模組內解 vs 韌體解）？單次讀碼逾時？ |
| 3 | 運算平台 | SoC 型號、Flash、PSRAM、CPU 頻率、任務與記憶體限制 |
| 4 | 顯示與人機操作 | 面板尺寸/解析度/驅動、輸入裝置（鍵盤/觸控）、語系、亮度控制 |
| 5 | 連線與後端契約 | WiFi、BLE（功能與角色）、MQTT topic 清單、HTTP 端點、離線行為 |
| 6 | 儲存 | SD 卡用途（工作日誌／離線暫存／資源）、目錄結構、容量需求 |
| 7 | 電源與續航 | 供電架構（電池／USB）、電量偵測方式、續航目標與其標定狀態 |
| 8 | 尺寸與重量 | 整機外形尺寸、板框、重量上限、握持／隨身攜帶情境 |
| 9 | 環境條件 | 工作溫度、濕氣、跌落、防水防塵等級、ESD/EMC 需求 |
| 10 | 成本與法規 | 目標單價、BOM 量級估算、認證與法規需求（無單價來源就寫「無法估算」） |
| 11 | 已知限制與不在範圍 | 既有實作中已知的缺陷與取捨，必須明列，不得當成已解決 |

### 1.3 本關明確不做（切給別關或別人）

- 不做 G1 元件選型與電路架構；不做 G2 原理圖／Datasheet／ERC；不做 G3 PCB Layout；不做 G4 機構建模與干涉；不做 G5 製造包一致性。
- **不新增料號、不做元件搜尋、不做 DC-bias 等專業查證** —— 這是 `ms7a37-rd`（hw-rd）的專業產物，PM 不得代做（代做會毀掉獨立驗收）。
- 不畫任何 EDA／機構設計檔；不改韌體原始碼（既有韌體是「既有實作」的證據，不是本關產物）。
- 不動 `01_research`～`08_release` 任何目錄；不寫 `08_release/`。
- 不改 `DECISIONS.md`；不動 `GATES.md` 的狀態／批准人／批准日期三欄；不執行 `gate_approve.py`。

### 1.4 這個專案的特殊處（務必先讀懂再動筆）

`projects/barcode-scanner-ms7a37/` 是 2026-12-21 在隔離區（`ai-electronics-ms7a37`）新建的專案，**內容是空的**：

- `GATES.md`：G0～G6 全部「待批准」，每列的「AI 草稿／證據」欄與「待確認事項」欄**都是空的**。
- `DECISIONS.md`：只有一列空白 `D-001`，確認欄為「待確認」。→ **本專案目前沒有任何「已確認」決策可引用**，規格書不得拿本專案的決策編號當前提。
- `00_requirements/INTERFACES.md`：八項交接物全為「（尚未產生）」。

所以 G0 這個專案的需求基準要**從外部既有事實重建**，而不是承接本專案的決策紀錄。可用的外部來源只有兩類（皆為唯讀，見 §2）。

---

## 2. 依據哪些決策／事實

### 2.1 本專案的決策（據實說明）

| 編號 | 狀態 | 用法 |
|---|---|---|
| D-001 | 空白，確認欄「待確認」 | 不可引用為前提 |

### 2.2 權威站既有決策（外部唯讀，引用時須標明出處）

來源檔：`/home/alex_chiang/ai-electronics/projects/esp32s3-barcode-scanner/DECISIONS.md`（272 行，D-001…D-256）與同目錄 `GATES.md`。
該站 G0 列狀態＝「已批准」、批准人「Alex Chiang」、日期 2026-12-08，其證據欄列有 `00_requirements/requirements_draft_v0.5_20261208.md`。

引用規則（寫進規格書時照辦）：

- 只寫**決策編號＋一句話指向**，不重寫決策內容，不把決策內容當成自己的結論。
- 每條都要標明「（權威站 D-0xx；該站 G0 已於 2026-12-08 批准）」，避免讀者誤以為是本專案已核准的決策。
- 已裁示事實（可直接寫成需求前提）舉例：自研 PCB 路線（D-014）、QL3301L 供電 3.3 V（D-015）、1S 3.7 V 電池（D-016）、外殼材料 PLA（D-018）、IP65（D-020）、電池 105080（D-024）、2.8" 240×320 面板（D-026）、FPC 直焊（D-027）、MAX17048（D-028）、無跌落／工作溫度限制（D-029）、WiFi 必備＋BLE 時間同步（D-030）、機構全面重算（D-032）、機構重算留待 G4（D-034）、觸控納入第一版（D-035）、SYS_3V3 用 TPS63020（D-056）、雙 I²C 物理分離（D-058）、TP VA 禁銅區不得開孔（D-064）、整機總長 195 mm（D-046）。
- **本專案的新裁示一律留待老闆回答**：規格書不得自行把「PM 建議」寫成答案，不得寫「未回覆視為採納」。

### 2.3 既有韌體實作（外部唯讀，是「產品現在真的長什麼樣」的第一手證據）

權威位置（本機實測有效，帶 `.git`、`.pio`，為活的工作區）：
`/home/alex_chiang/projects/esp32s3-barcode-scanner/`
隔離區鏡像（唯讀，本棒用此份）：`/home/alex_chiang/ai-electronics-ms7a37/projects/esp32s3-barcode-scanner/05_firmware/repo/`

可引用的事實（已逐一讀過檔案，附出處）：

| 事實 | 出處 |
|---|---|
| 掃描＝外接 QL3301L 模組，TTL-232 UART、9600 8N1、資料以 CR 結尾；TRIG 低電平觸發、單次讀碼最長 5 s；出廠為 USB-HID 輸出需改設定碼 | `05_firmware/repo/README.md` L7、L36–44；`src/config/pinout.h` L77–88 |
| 四種掃描模式：查詢／輸入(BLE HID)／輸入(MQTT)／盤點 | `README.md` L10–13、L65–72 |
| MQTT topic：warehouse/query、warehouse/scan-input/{device_id}、warehouse/inventory/{device_id}、warehouse/response/{device_id}；HTTP POST /api/photo-recognize | `README.md` L229–241 |
| 平台：ESP32-S3R8、16 MB Flash、8 MB Octal PSRAM、240 MHz；兩個 board env（lcd2 / lcd28），預設 lcd2 | `platformio.ini` L4–34；`README.md` L23–34 |
| 面板 240×320、TFT SPI 40 MHz、背光 PWM；lcd2 與 SD 共用 SPI，lcd28 走 SD_MMC 1-bit | `src/config/pinout.h` L47–67 |
| I2C 100 kHz（共用匯流排，400 kHz 不可靠） | `src/config/pinout.h` L73、L207 |
| 韌體有 OTA 與 NVS 設定持久化 | `src/network/fw_update.cpp`、`src/network/ota_update.cpp`、`src/storage/nvs_settings.cpp` |
| 既有實作的已知缺陷（**必須列入「已知限制」，不得寫成已解決**） | 見 §2.4 |

### 2.4 既有實作已知缺陷（G0 必須明列為限制或待確認）

| # | 缺陷 | 出處 |
|---|---|---|
| L1 | QL3301L 供電矛盾：韌體接 5V，原廠手冊寫 VCC +3.3 V；ESP32-S3 GPIO 不耐 5 V，接 RX 前必須量模組 TX 電位 | `README.md` L42；`src/config/pinout.h` L82–83 |
| L2 | 觸控 CST816D 硬體不通（I2C 0x15/0x7E 全無回應，同匯流排 QMI8658 正常），目前以 BOOT 單鍵操作 | `docs/TODO.md` L86–90；`README.md` L9、L29 |
| L3 | SD 卡 `SD.mkdir` 全失敗，工作日誌改扁平根目錄檔；SD 讀寫有故障／山寨卡風險（size 恆 0），靠開機寫入健檢偵測停用 | `docs/memory.md` L101；`README.md` L267 |
| L4 | 單一 2.4 GHz radio：BLE 槍模式會暫停 WiFi/MQTT（設計取捨，非缺陷但為產品限制） | `README.md` L11、L268 |
| L5 | 蜂鳴器／音量未接（板上有 PCM5101 但韌體未使用），掃描無聲音回饋 | `docs/TODO.md` L215；`README.md` L31 |
| L6 | 電池電壓 ADC 在韌體「未讀取」；BMS／電量計未使用 | `README.md` L33 |
| L7 | 1D 條碼相機解碼受光學限制解不出（已改用 QL3301L 模組解碼）；拍照 AI 辨識頁面 UI 未完成 | `docs/TODO.md` L216–218、L225 |
| L8 | 韌體與文件有落差（例：`docs/TODO.md` 的 Phase 9 段落自述「先前標 ✅ 不實」），需求書引用韌體功能前須回頭核對程式碼 | `docs/TODO.md` L158–159 |

---

## 3. 要交哪些檔案

### 3.1 必交（G0 關卡的 `produces`，缺一就算失敗）

| # | 完整絕對路徑 | 內容 | 寫者 |
|---|---|---|---|
| 1 | `/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/00_requirements/product_spec_v0.1_20261221.md` | 產品規格書 v0.1（§1.2 的 11 個面向） | PM（本棒之後的 G0-work 棒） |
| 2 | `/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/reviews/gate_review_G0_v0.1_20261221.md` | G0 審核包（依 `templates/gate_review_template.md` 六節） | PM |

審核包檔名是硬性契約：`gate_approve.py` 以 `reviews/gate_review_G0_*.md` 依 mtime 挑最新檔，檔名寫錯＝等於沒有審核包。

### 3.2 附帶更新（GATES.md 的 G0 列）

- 欄 6「AI 草稿／證據」：填**專案內相對路徑**，只列白名單：
  `00_requirements/product_spec_v0.1_20261221.md`；`reviews/gate_review_G0_v0.1_20261221.md`
  （寫絕對路徑或含 `../` 都不行；被批准的就是這個清單裡的檔案。）
- 欄 7「待確認事項」：老闆回答前**維持「待確認」**，不得清空、不得寫成已答覆。PM 建議只能標「PM 建議」。
- 編輯表格列時保留全部分隔符（含尾端分隔符）：儲存格數少於 8 會讓整列被忽略（`show` 會報「找不到這一列」）。

### 3.3 附帶紀錄

- `projects/barcode-scanner-ms7a37/logs/worklog/g0_plan_20261221.md`：本關工作日誌（放 `logs/worklog/`，不要丟在 `logs/` 根目錄）。

### 3.4 明確不做

- 不改 `DECISIONS.md`（那是老闆的裁示紀錄）。
- 不動 `GATES.md` 的狀態／批准人／批准日期三欄。
- 不執行 `gate_approve.py`（PM 的 pm-approve 由佇列的 approve 階段處理；本棒與 work 棒都不執行）。
- 不動 `01_research`／`02_schematic`／`03_pcb`／`04_mechanical`／`05_firmware`／`06_test`／`07_manufacturing`／`08_release`。

---

## 4. 驗收標準（客觀可勾稽，不用「品質良好」這類無法檢查的敘述）

### 4.1 交付物層級

| # | 條件 | 檢查方式 |
|---|---|---|
| V1 | §3.1 兩個檔案都存在，且非空殼（檔案大小 > 0、內容不是佔位字串如 `fake output`／`OK`） | 讀檔確認行數與內容 |
| V2 | 規格書涵蓋 §1.2 的 11 個面向，11 個章節都存在且都有實質內容（不是「待補」三字帶過） | 逐章比對 |
| V3 | 每個數值都帶單位；每個數值有來源標註（韌體檔案＋行號／權威站決策編號／供應商資料並標 Tier A/B/C） | 逐值抽查 |
| V4 | 查不到或沒把握的項目一律寫「待確認（Qn）」或「未驗證」，**不得編答案**；成本無單價來源就寫「無法估算」，不得臆造區間 | 逐項抽查 |
| V5 | §2.4 的 L1～L8 八項已知限制全部列入規格書「已知限制」章節，每項有出處 | 逐項比對 |
| V6 | 規格書引用權威站決策時只寫編號＋出處標記（標明「權威站」），不重寫決策內容 | 抽查引用段 |
| V7 | 審核包符合 `templates/gate_review_template.md` 六節；第 2 節檔案清單＝規格書＋本計畫（相對路徑） | 章節比對 |
| V8 | 審核包第 4 節的問題與規格書的待確認清單**逐題一致**（不可有規格書未列之問題），每題附選項、PM 建議、不回答的影響 | 逐題比對 |
| V9 | 審核包第 3 節檢查清單每項標「通過／不通過／未驗證」並附證據出處（檔案＋行號） | 逐項比對 |
| V10 | GATES.md G0 列欄 6 的相對路徑與 §3.1 實際檔名逐字一致（gate_approve.py 會逐檔解析存在） | 字串比對 |
| V11 | GATES.md G0 列欄 7 仍為「待確認」且非空（老闆未回答前不得清空） | 讀列 |
| V12 | 規格書不含任何未實際執行的檢查之「已通過」宣稱（ERC／DRC／IP／跌落／續航／成本報價皆未執行） | 關鍵字抽查 |

### 4.2 行為層級（禁止事項）

| # | 條件 |
|---|---|
| V13 | 未執行 `gate_approve.py`；未手動把 G0 標成「已批准」或代填批准人／批准日期 |
| V14 | 未改 `DECISIONS.md`；未新增料號；未代做 hw-rd 的元件搜尋或 DC-bias 查證 |
| V15 | 未動 `01_research`～`08_release` 任何目錄；未寫 `08_release/` |
| V16 | 未覆蓋任何既有檔案（本專案目前無同名既有檔，但 GATES.md 為就地編輯欄位、其餘檔案皆新建） |

### 4.3 給下一棒（G0-work-1）的提醒

- 規格書是**本專案的第一份需求基準**，不引用外部專案的路徑當成本專案產物；引用權威站決策時要寫明出處。
- 本關最可能的卡點是「尺寸／重量／環境／成本」四面向沒有本專案的確認資料 → **寫成待確認問題交老闆裁示，不要自行假設**（這正是 G0 要收斂的東西）。
- 審核包第 4 節的問題要同時寫進規格書的待確認清單，兩邊逐題對得上（V8）。

---

## 5. 本棒（assign）自檢紀錄

- 開工前已讀：`skills/shared/ai-electronics-workflow/SKILL.md`、`skills/gate-review-package-authoring/SKILL.md`、`skills/electronics-pm-operations/SKILL.md`、`templates/gate_review_template.md`。
- 已實查（本專案）：`GATES.md`（G0～G6 全待批准、證據欄與待確認欄皆空）、`DECISIONS.md`（僅空白 D-001）、`00_requirements/INTERFACES.md`（八項皆尚未產生）、`README.md`、`logs/README.md`。
- 已實查（外部唯讀）：權威站 `DECISIONS.md`（272 行，D-001…D-256）與 `GATES.md`（該站 G0 已批准、批准人 Alex Chiang、2026-12-08）；韌體 `README.md`、`platformio.ini`、`src/config/pinout.h`、`docs/TODO.md`、`docs/memory.md`（前 120 行）。
- 已知限制：`05_firmware` 路徑字面被 deny 規則擋，命令列不可用；本棒一律用 `read_file`／`search_files` 讀取，已足夠支撐 §2.3／§2.4 的引用。
- 本棒產出：僅本計畫檔。未寫規格書與審核包（那是 G0-work 棒的工作），未動任何其他檔案。
