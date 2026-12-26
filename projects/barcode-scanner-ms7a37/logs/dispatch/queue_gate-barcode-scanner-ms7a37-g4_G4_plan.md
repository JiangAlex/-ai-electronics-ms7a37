# G4 本關計畫：機殼、PCB 干涉、公差（專案 barcode-scanner-ms7a37）

佇列：gate-barcode-scanner-ms7a37-g4　棒次：G4-assign-1（assign 棒，本棒只寫這份計畫）　撰寫角色：ms7a37-pm（PM）
撰寫日期：2026-12-26　前置關卡：G3 **已批准**（PM（ms7a37-pm），2026-12-26；見 `GATES.md` G3 列）
本關負責角色（owner）：**ms7a37-ceo（mechanical-agent，機構設計）**　本關未批准時：**不可輸出正式機構版本**（GATES.md G4 列「未批准時」欄）

---

## 1. 本關要做什麼

### 1.1 關卡定義（引自 GATES.md G4 列與 queue_core 的 GATE_TABLE）

G4＝**機殼、PCB 干涉、公差**；關卡語意＝**外殼與電路板裝得起來（干涉、公差、開孔）→ 批准後才能輸出正式外殼檔**。

本關的實質交付＝**機構方案落地到可量測的幾何，並證明「裝得起來」**：
①外殼草稿（OpenSCAD 參數化草稿＋量測輸出）與整機外形尺寸；②PCB 外框**定案**（現有 49.9×69.0 mm 是暫定值，D-027 明載交 G4）；③外殼內腔 vs PCB（含高元件）與 105080 電芯的**干涉檢查**（體積與最小間隙）；④螺柱／固定孔／開孔（USB-C、SD 卡槽、掃描鍵、BOOT 鍵、面板窗）之對位與公差；⑤IP54 未封堵面積重算與重量估算。

### 1.2 本關的交付物（誰寫什麼）

| 交付物 | 撰寫者 | 目的 |
|---|---|---|
| `projects/barcode-scanner-ms7a37/04_mechanical/drafts/mechanical_v0.1_20261226.md`（本 request 的 `produces`） | **ms7a37-ceo** | G4 機構報告：外形尺寸定案、干涉／公差檢查結果、開孔對位、未解事項 |
| `projects/barcode-scanner-ms7a37/04_mechanical/drafts/*.scad` ＋ 對應 STL／干涉 JSON | **ms7a37-ceo** | 支撐上列數值的原始證據（草稿檔，非 `produces`） |
| `projects/barcode-scanner-ms7a37/reviews/gate_review_G4_v<版>_<YYYYMMDD>.md` | **PM（ms7a37-pm）** | 審核包（PM 在 review 棒寫，本 request 的 `produces` 只掛一條 04_mechanical 檔，PM 不代寫） |

**分工界線**：PM 只寫本計畫、審核包、GATES.md 欄 6／欄 7、驗收判定。**機構實作（建模、干涉量測、公差計算、開孔定位）全部由 ms7a37-ceo 執行**；PM 不得代建模、不得代跑 FreeCAD／OpenSCAD。

### 1.3 本關的工作區塊

| 區塊 | 內容 | 落點 |
|---|---|---|
| A. 整機外形與厚度 | 單板手持（D-002）＋比照 UV-5R（D-018）＋PLA/FDM（D-019）；面板外框 73.06×50.54 mm → 頭部寬度下限 ≥76.6 mm（規格書 §8.4）；板背電芯（105080，10 厚×50 寬×80–82 長 mm，D-015）→ 整機總長與總厚須在此重算 | ceo |
| B. 板框定案 | 現板框 49.9×69.0 mm 為暫定值（`03_pcb/drafts/pcb_outline_v0.1_20261224.json` 的 `_meta.status`＝PROVISIONAL）；D-027 已把電芯幾何方案（板框加長／電池改位／改用較短電芯）的收斂關卡指定為 **G4** | ceo（方案量化）＋老闆（裁示） |
| C. 干涉檢查 | 外殼內腔 vs PCB 封裝體積、vs 電芯、vs 高元件（TPS63020 VSON-14-EP 3×4 mm、D-024 MAX17048 TDFN-EP 厚 0.75 mm、面板模組整板） | ceo |
| D. 公差與配合 | PLA 壁厚下限、螺柱、螺絲孔、卡扣、面板窗與按鍵孔的公差堆疊（列印收縮未量測 → 標未驗證） | ceo |
| E. 開孔與密封 | USB-C、microSD 卡槽、掃描鍵、BOOT 鍵、面板視窗開孔；IP54 未封堵面積重算（規格書 §9.2 目前為未驗證） | ceo |
| F. 重量估算 | D-011 不設上限，但實際重量須於 G4 回填（規格書 §8.6） | ceo |

### 1.4 本關明確不做（切給別關或別人）

- **不做 G5**：不輸出正式 STL／STEP／Gerber／BOM／CPL，不做 BOM／CPL 一致性比對，不發布製造包。
- **不做 G6**：不登入 JLCPCB、不付款、不下單。
- **不做 D-040 的內層重分配**（Inner1 全 GND、USB D+/D− 改走 L1、Inner2 只留 SYS_3V3 鋪銅）：那是 pcb 角色的佈線工作，交棒稿為 `logs/dispatch/todo_d040_layer_reassign_20251225.md`。**本關只能記錄「若板框加長，PCB 擺位／佈線須重做」這個連帶影響。**
- **不做 U-22 的 GUI 目視確認**（引擎 NO_POURS 對內層 poured 是否逐條生效）：依 D-041 收斂於 G4，但確認動作是「老闆在 EasyEDA GUI 切 Inner2 層目視」，不是 ceo 能做的事 → ceo 只能把此項列為依賴並引用 G3 數值（Inner1／Inner2 禁布區內覆銅 0.00 mm² 已定案）。
- **不做 U-23 的板廠詢價**（四層板 1 oz 內層可得性）：屬採購／PM 與老闆的事；ceo 只能記錄「若內層採 0.5 oz（D-042 已接受）則對機構無影響」。
- **不改原理圖／網路表**；不改 GATES.md 狀態／批准人／批准日期欄；**不改 `DECISIONS.md`**（老闆裁示紀錄）；**不執行 `gate_approve.py`**。
- 不寫 `08_release/`；不產出正式製造版本；不做韌體。

### 1.5 本專案的特殊處（動手前必讀）

1. **本專案 `DECISIONS.md` 優先於權威站**（`projects/esp32s3-barcode-scanner/DECISIONS.md`，唯讀）。引用權威站時必須標明「權威站 D-0xx」，且不得以已作廢條文描述本專案方案（規格書 §13.2 列有已作廢清單：權威站 D-020／D-027／D-028／D-029／D-032／D-033／D-034／D-035／D-058／D-193 等）。
2. **D-001 空白待確認 → 不得引用為前提。**
3. **G3 的板框仍是暫定值**：PCB 實際板框讀回為 bbox X −0.127–50.027／Y −0.127–69.127 mm（標稱 49.9×69.0 mm，板框線寬 10 mil 故各外擴 0.127 mm），天線禁布區 `ANT_KEEPOUT`＝X 16.0–34.0／Y 48.0–69.0 mm（`03_pcb/drafts/pcb_outline_v0.1_20261224.json` 第 2–13 行、第 26–27 行）。**G4 若採 D-027 選項 (a) 板框加長，本板之擺位／佈線將需重做**——這點必須在報告裡寫清楚。
4. **PCB 3D（STEP）尚未產生**（`00_requirements/INTERFACES.md`「PCB 3D（STEP）」欄＝（尚未產生），「機構干涉檢查報告」欄＝（尚未產生））。→ 干涉檢查只能先用**估算外型模型**（`pcb_envelope_estimate_v*.scad` 之類），並在報告中**明標「零件模型為估算」**，不得寫成已驗證之干涉結論。
5. **已知殘餘項（J3）會影響機構**：J3（microSD 卡座）bbox 右緣 16.00 mm，與禁布區標稱左界 16.000 mm 名義超出 0.002 mm（實際幾何淨空約 3 µm，因 region 實際左界在 16.005 mm）；place_check 仍報 keepout 違規 1 筆（U-21，收斂 G4／G5）。→ SD 卡槽開孔位置必須照這個殘餘事實設計，並在報告中列出三個選項（微調禁布區左界／旋轉 J3／接受殘餘）與建議。
6. **G4 有多項收斂點同時到期**：D-027（電芯幾何）、D-018（UV-5R 按鍵布局）、D-015（板背厚度放寬後的凹袋與整機厚度）、D-011（重量）、規格書 §9.2（IP54 未封堵面積重算）、G3 的 U-21／U-22／U-23。**本關計畫只處理 ceo 職責內的機構項**；其餘要點列入「待老闆裁示」與「依賴其他角色」。
7. **寫入邊界（機械性風險，見 §3.2）**：`ms7a37-ceo` 的寫入白名單只有 `04_mechanical/drafts/`、`logs/`、`GATES.md`、`DECISIONS.md`——**本關 `produces` 的 `04_mechanical/` 根目錄不在白名單內**。
8. **OpenSCAD 可用**（`/usr/bin/openscad`），**FreeCAD 只有 snap 版**（`/snap/bin/freecad`）。所有量測必須走 skill 指定的兩個固定腳本（見 §3.3），不得自行寫分析程式。

---

## 2. 依據哪些決策

### 2.1 已確認決策（老闆本人答覆／已確認，不得推翻）

| 決策 | 一句話 | 對本關的影響 |
|---|---|---|
| **D-002** | 整機形態＝單板手持（面板＋掃描鍵＋電池一體） | 外殼基本型態；不做分體槍型 |
| **D-004**／**D-026** | 面板沿用 Waveshare ESP32-S3-Touch-LCD-2.8 **整板**（該區段自研取消，含其核心板） | 面板外框 73.06×50.54 mm、可視區 57.60×43.20 mm 為機構硬約束（Tier A，規格書 §4.1）；面板窗開孔以此為基準 |
| **D-007** | SD 卡容量 16 GB | 卡槽位置與可插拔空間（機構側） |
| **D-009** | 不設跌落高度與工作溫度限制；**IP54 維持權威站 D-154 之現況不變** | IP54 未封堵面積須於 G4 重算（規格書 §9.2，現況為未驗證） |
| **D-011** | 目標重量不設上限（實際重量待 G4 實測回填） | 本關須給重量估算，並標明估算基礎 |
| **D-014**／**D-035** | 單一 I²C 匯流排；USB D+/D− 加 ESD 陣列 | USB-C 開孔位置須對齊 D1（TPD2E2U06DCKR）與 USB 母座位置；I²C 走線不影響機構 |
| **D-015** | 電池 105080／5000–5010 mAh（10 厚×50 寬×80–82 長 mm，含 PCM）；**放寬板背厚度上限**並重算凹袋與整機厚度 | **本關核心**：電芯長邊 80–82 mm > 板框長邊 69.0 mm → 板背疊放幾何不成立（D-027 已量化：投影面積比 1.162 倍） |
| **D-016**／**D-017** | 被動元件全案 0603（電源電容 0805）；IC／連接器限手焊友善封裝 | 高元件高度影響內腔高度與壁厚 |
| **D-018** | 造型與按鍵布局比照寶鋒 UV-5R；**不設外接天線**（採 WROOM-1 板載天線） | **本關核心**：按鍵數量／布局須在本關落實（UV-5R 之按鍵與本產品「2.8 吋面板＋實體掃描鍵＋BOOT 鍵」之對應，規格書 §1.2／§4.7 明列「交回 G4」）；天線禁布區與外殼金屬件距離須覆核（D-021 §8.2、權威站 R-08／R-13） |
| **D-019** | 外殼＝PLA／FDM 3D 列印（ABS／ASA 僅量產備選） | 壁厚下限、收縮率、列印方向、螺柱根部直徑須按 PLA 設計；列印收縮未量測 → 公差堆疊標「未驗證」 |
| **D-020** | 外殼與色件全黑 | 機構外觀配色 |
| **D-021** | PCB 4 層、1.6 mm、1 oz、無盲埋孔（D-042 補註：外層 1 oz／內層 0.5 oz） | 板厚與內腔深度；天線禁布區與金屬件距離 |
| **D-022** | 標示與包裝沿用權威站現況 | 絲印與標籤位置之機構表面需求 |
| **D-023** | 先做 3～5 台工程樣機，容許手焊／改板 | 支持機構方案在樣機階段容錯 |
| **D-024**／**D-025** | MAX17048＝TDFN-EP（厚 0.75 mm）、TPS63020＝VSON-14-EP（3×4 mm） | 高元件包络（內腔高度） |
| **D-027** | 電芯幾何方案暫不定案，交 G4 一併評估（選項：板框加長／電池改位／改用較短電芯） | ~~**本關必須量化三方案並給建議，不得自行定案**~~ → **已由 D-043 定案為案 (b)**（老闆 2026-12-26 答覆）；三方案量化表保留為理由紀錄，本輪落實案 (b) 即可 |
| **D-043**（2026-12-26 老闆答覆） | 採 **案 (b) 電池改位**：電芯置手柄段內電芯區（與 PCB 區以 0.8 mm 筋板分隔），板框維持 49.9×69.0 mm，**不須 PCB 全面重擺重布**；接受已建模之整機總長 171.0 mm | **本關須把 D-027 落實為案 (b) 並更新 §2／§9／§10**；總長若要下修須重算並另建模（在裁示範圍外，屬未驗證） |
| **D-044**（2026-12-26 老闆答覆） | 禁布區標稱左界 16.000 → **16.100 mm**（與 D-040 內層重分配同批由 **pcb 角色**改 spec 並重量） | 本關只記錄新數值與待辦；**不得代改 pcb spec** |
| **D-045**（2026-12-26 老闆答覆） | **增列一顆實體掃描鍵**直接拉到 SCAN_TRIG（須 rd／pcb 改網表並回頭對應 G2） | 外殼須**待補掃描鍵孔**，但**位置未經老闆指定，本關不得自行開孔**；須在 §6.1 開孔表加待補列、§9 加待補項 |
| **D-046**（2026-12-26 老闆答覆） | **IP54 不列為第一版目標**；現況不得宣稱任何 IP 等級（維持 D-009 權威站現況），密封件設計不列入本版範圍 | §6.4 須改為已裁示，不得再寫「待裁」 |
| **D-047**（2026-12-26 老闆答覆） | 定位孔採 **49.9×69.0 板四角 NPTH Ø3.2**，板本地 (6,6)(43.9,6)(6,63)(43.9,63)，外殼螺柱同步調整 | 待 pcb 角色寫入 board spec 之 `holes` 欄；**§13.2 須由「待裁」改為已裁示** |
| **D-040** | 內層分層重新分配（Inner1 全 GND、USB D+/D− 走 L1、Inner2 只留 SYS_3V3），收斂關卡＝G4 | 對機構的連帶影響只有「板框若改長 → PCB 需重擺重布」，**不由 ceo 執行** |
| **D-041** | G3 可帶著 U-22（NO_POURS 涵蓋範圍）批准，該項於 G4 與 D-040 同批收斂 | ceo 引用 G3 數值（禁布區內覆銅 0.00 mm² 已定案），但 GUI 目視確認由老闆執行 → 列為依賴 |
| **D-042** | 接受內層 0.5 oz；U-23 收斂關卡前移至 G4（向板廠確認四層 1 oz 可得性，不可得即以 0.5 oz 結案） | 機構無直接影響；列為依賴 |

### 2.2 確認欄仍為「待確認」者

- **D-001：空白（老闆確認欄＝待確認）→ 不得引用為前提。**

### 2.3 承接自 G3／G2 已批准之技術基準（來源：G3 證據檔）

- **板框（暫定）**：`03_pcb/drafts/pcb_outline_v0.1_20261224.json` — W 49.9／H 69.0 mm、`holes: []`、`ANT_KEEPOUT` X 16.0–34.0／Y 48.0–69.0 mm；`_meta.status`＝「PROVISIONAL — 暫定板框，未經 G4 確認（收斂關卡＝G4）」；`holes_note`＝定位孔位置未定（機構未產出板框與螺柱位置）。→ **本關須產出定位孔／螺柱位置，並回頭更新板框 spec 的 holes**（該檔在 `03_pcb/drafts/`，由 pcb 角色更新；ceo 只在報告中寫明新孔位與需要的 spec 變更，交 PM／pcb）。
- **PCB 現況量測**（G3 實測，供包络估算）：45 顆元件／37 條網路／608 條走線／57 顆 via；4 銅層／3 介質／總厚 1.5862 mm；DRC `summary.total`＝0、ratlines 0；銅箔 2 個 pour（`GND_PLANE_L2`@Inner1/net GND、`PWR_PLANE_L3`@Inner2/net SYS_3V3）；天線禁布區 bbox＝X 16.005–34.003／Y 47.997–69.003 mm（region 實際值，ruleType [2,6,5,7]＝禁元件／禁走線／禁鋪銅／禁填充）。
- **元件擺位與包络來源**：`03_pcb/drafts/pcb_place_check_v0.1_20261225.json`（元件座標／bbox）、`03_pcb/drafts/pcb_s2_place_stackup_v0.1_20261225.md`（分區與每區元件）、`03_pcb/drafts/pcb_v0.1_20261224.md`（完整報告）、`03_pcb/drafts/pcb_rf_power_v0.1_20261225.json`（RF／Power 審查）。**讀得到就用來做 PCB 包絡估算模型**；找不到就明標「未驗證」。
- **網路表基準**：`02_schematic/drafts/design_netlist_g2_v0.4_20261224.json`（pins 172／nc 33，已採用；v0.1／v0.2／v0.3 已作廢不得取用——D-029）。

### 2.4 引用規則

- 引用本專案決策只寫編號＋一句話，不重寫決策內容；引用權威站標明「權威站 D-0xx」。
- 每個數值帶單位；標 Tier A（datasheet／元件庫規格）／B（既有實測）／C（推算）／X（未驗證）。
- **不得編料號**；查不到寫「未驗證（查無結果）」。元件庫查詢只用 `python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/module_lib.py parts --code <C編號>`。
- **不得編造量測值**：所有尺寸若為估算或推算，必須標「估算／待量測」並寫出依據。

---

## 3. 要交哪些檔案

### 3.1 交付物（ms7a37-ceo 撰寫）

完整路徑：`/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/04_mechanical/drafts/mechanical_v0.1_20261226.md`

（本 request 的 `produces` 只有這一條；**缺此檔＝本棒失敗**。）

> **2026-12-26 06:5x（PM）路徑更正**：本檔原訂為 `04_mechanical/` 根目錄，
> 但該路徑**不在 ms7a37-ceo 的寫入白名單內**（白名單只有 `04_mechanical/drafts/`）。
> 2026-12-26 01:42–02:12 的 G4-work-1 就是因此被 write-root-guard 擋寫，
> 把 30 分鐘全花在找能寫的地方，最後一個字報告也沒交（中止時正在寫報告）。
> PM 已把 request 的 `produces` 改到 `04_mechanical/drafts/`（**不改白名單、不改
> 安全邊界**，與 G3 在 2026-12-24 的處理方式相同），並把 G4 的 stage timeout
> 由 1800 秒調為 3600 秒。**本關交付物以 `drafts/` 版為準。**
> 原始證據檔（.scad／STL／干涉 JSON）本來就在 `drafts/`，位置不變。

**報告必須包含的章節（缺章＝不達標）**：

| § | 章節 | 必填內容 |
|---|---|---|
| 0 | 文件資訊 | 對應關卡 G4、版本 v0.1、日期 2026-12-26、撰寫角色 ms7a37-ceo、前置關卡 G3 已批准狀態與證據、**「本文件為草稿，非正式版；G4 未批准前不可輸出正式外殼檔」**聲明、配套檔案清單（.scad／STL／干涉 JSON） |
| 1 | 整機外形定案 | 整機總長／總寬／總厚（mm）、頭部寬度（≥76.6 mm 之依據）、握持與頸槽（如採）、總長如何由「板框 69.0 mm ＋ 板背電芯 80–82 mm」推得；每個尺寸標「已知／估算／待量測」與來源（Tier） |
| 2 | 板框定案（D-027 三方案） | 方案 (a) 板框加長（長邊 ≥82 mm）／(b) 電池改位（橫置或置面板側）／(c) 改用較短電芯（長邊 ≤69.0 mm）：每案列出整機尺寸、後果（是否須重擺重布 PCB、是否影響天線禁布區）、可行性判斷、**PM 建議＋不採某案的理由**；明確寫「本關不自行裁示，待老闆裁示」 |
| 3 | 外殼草稿與結構 | .scad 檔名與版本、參數區（每個參數標「已知／估算／待量測」＋來源）、分件方式（上下殼／卡扣／螺柱）、壁厚、螺柱與固定孔位置（對位 PCB 哪個孔）、PLA 收縮與列印方向說明、STL 量測輸出（bbox／體積／sha256） |
| 4 | 干涉檢查 | 外殼內腔 vs PCB 包絡、vs 電芯、vs 高元件、vs 面板模組整板：干涉體積、最小間隙、干涉位置外框；**零件模型為估算之聲明**（無 PCB STEP）；若干涉＞0，列處置方案 |
| 5 | 公差與配合 | 配合公差表（每項：配合對、間隙／壓縮量、依據來源、是否已量測）；PLA 列印公差與收縮未量測 → 標「未驗證」；螺絲／熱熔螺母／卡扣方案 |
| 6 | 開孔與密封 | USB-C、microSD 卡槽、掃描鍵、BOOT 鍵、面板視窗：孔位、孔徑、對位基準（PCB 哪個座標）、**J3 殘餘（禁布區左界 vs 卡座 bbox 右緣，名義超出 0.002 mm／實際淨空約 3 µm）的三個選項與建議**、IP54 未封堵面積重算結果與算法 |
| 7 | 按鍵布局（D-018 落地） | UV-5R 按鍵數量／布局與本產品「2.8 吋面板＋實體掃描鍵＋BOOT 鍵」之對應方案、每個鍵的實體位置（相對面板窗與板框）、是否需要額外按鍵（列為待老闆裁示） |
| 8 | 重量與厚度估算 | 整機重量估算（含 105080 電池約 100–120 g，該值本身標「未驗證」）、各主要件重量假設表、總厚與握持舒適度關係 |
| 9 | 未驗證與未解事項 | 逐項五欄：**項目／原因／影響／收斂關卡／是否需老闆裁示**。至少須含：電芯精確尺寸與 PCM 保護板總厚、PLA 收縮實測、J3 殘餘（U-21）、天線禁布區 GUI 目視（U-22，引用 G3 數值 0.00 mm²）、內層 0.5 oz／1 oz 可得性（U-23）、PCB STEP 未產生、IP54 面積重算基礎、UV-5R 對應之待裁示項 |
| 10 | 與 DECISIONS.md 之一致性 | 逐條列 D-002／D-004／D-009／D-011／D-015／D-017／D-018／D-019／D-020／D-021／D-024／D-025／D-026／D-027／D-035／D-040／D-041／D-042 中與本關相關者，標「符合／衝突（列出並說明如何處置）／未適用」；**若與已確認裁示衝突，必須寫出衝突點，不得自行改寫裁示** |
| 11 | 本關不涵蓋 | 明列未做者：正式 STL／STEP 發布、D-040 內層重分配、U-22 GUI 目視、U-23 板廠詢價、韌體、量產決定、續航實測 |
| 12 | 工具鏈與自我檢查紀錄 | 每一步的**實際命令／輸出原文摘要**（scad_render.py、freecad_check.py 各 op）、輸入與輸出檔的 SHA256、每個數值是「量得」還是「估算」的自我標註 |

### 3.2 寫入邊界（機械性風險，本棒務必先讀）

`ms7a37-ceo` 的檔案工具寫入白名單（`~/.hermes/profiles/ms7a37-ceo/.env` 之 `HERMES_WRITE_SAFE_ROOT`）為：
`projects/barcode-scanner-ms7a37/04_mechanical/drafts/`、`projects/barcode-scanner-ms7a37/logs/`、`GATES.md`、`DECISIONS.md`（另含權威站專案之對應路徑）。

**✅ 2026-12-26 06:5x（PM）已解決：本關 `produces` 已改到白名單內。**
原路徑 `projects/barcode-scanner-ms7a37/04_mechanical/mechanical_v0.1_20261226.md`
在 `04_mechanical/` 根目錄，不在白名單內；PM 已把 request 的 `produces` 改為
`projects/barcode-scanner-ms7a37/04_mechanical/drafts/mechanical_v0.1_20261226.md`
（**白名單未動、安全邊界未動**，與 G3 於 2026-12-24 的處理方式相同）。
→ **本棒直接寫 `drafts/` 版即可，不會再被擋。**

處理規則（**不得改寫寫法再試**，被擋就照原文回報）：

1. 先用 `write_file` 對 `produces` 的**完整絕對路徑**寫一次（現在是 `drafts/` 版）。
2. 若仍被 write-root-guard 擋下（錯誤原文會含 `is outside HERMES_WRITE_SAFE_ROOT`），**不要改名、不要搬到別的目錄假裝完成、不要用 shell heredoc 繞過**（deny 規則擋 `*>*tools/scripts/*` 等寫法）。
3. 正確做法：把**同一份完整內容**寫進 `projects/barcode-scanner-ms7a37/04_mechanical/drafts/mechanical_v0.1_20261226.md`（在白名單內），並在回報中**照抄被擋的錯誤原文**，同時寫明「`produces` 指定路徑在 ms7a37-ceo 寫入白名單之外，需老闆決定：擴大白名單到 `04_mechanical/`，或改 request 的 `produces` 路徑」。**此項須由 PM 回報老闆裁示，不得由 ceo 自行變更。**
4. 附帶原始證據檔（.scad、STL、干涉 JSON）一律放 `04_mechanical/drafts/`；工作日誌放 `logs/worklog/`（不要丟在 `logs/` 根目錄）。

### 3.3 工具鏈（ms7a37-ceo 用；皆為固定工具，不得自寫腳本）

| 用途 | 命令（一次一個，不加管線或重導向） |
|---|---|
| 外殼草稿 → STL＋bbox＋sha256 | `/home/alex_chiang/ai-electronics-ms7a37/tools/scripts/scad_render.py /home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/04_mechanical/drafts/<檔名>_v<版本>_<YYYYMMDD>.scad` |
| 模型尺寸／體積 | `/home/alex_chiang/ai-electronics-ms7a37/tools/scripts/freecad_check.py info <絕對路徑.step|.stl>` |
| 干涉量測 | `/home/alex_chiang/ai-electronics-ms7a37/tools/scripts/freecad_check.py interference <外殼絕對路徑> <零件絕對路徑> [x,y,z]` |
| STL → STEP | `/home/alex_chiang/ai-electronics-ms7a37/tools/scripts/freecad_check.py to-step <絕對路徑.stl>` |

限制與注意事項：

- `scad_render.py` 只接受 `04_mechanical/drafts/*.scad`、≤256 KB、OpenSCAD ≤120 秒、**不覆蓋既有 STL**（改設計要另存新版本）、每次執行寫 `projects/barcode-scanner-ms7a37/logs/openscad.log`。
- `freecad_check.py interference` 的外殼須在 `04_mechanical/drafts/`，零件須在同專案 `04_mechanical/drafts/` 或 `03_pcb/drafts/`；結果 JSON 寫在 `04_mechanical/drafts/`。
- **STL 是 mesh，轉換有小誤差；未含公差堆疊** → 報告中的最小間隙不可當成量產公差。
- **沒有 PCB STEP 時**，先做 `pcb_envelope_estimate_v0.1_<日期>.scad`（板子＋主要高元件方塊），每個尺寸標「估算／待量測」與來源；報告必須寫明「零件模型為估算」。
- **不得用 terminal 跑自寫的 .py/.js 分析程式**（deny：`'*python*logs/*.py*'`、`'*python*drafts/*.py*'`、`'*./*.py*'` 等）；需要計算就用 `python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/calc.py "式子"`（只能算數學式）。
- **注意本機只有 snap 版 FreeCAD**（`/snap/bin/freecad`）：若 `freecad_check.py` 因 snap 環境失敗，**照抄錯誤原文回報**，不得改用其他方式繞過。

### 3.4 明確不做（本次 G4 全體，含 PM）

- 不改 `DECISIONS.md`；不動 GATES.md 欄 3／4／5；不執行 `gate_approve.py`。
- 不寫 `08_release/`；不產出正式 Gerber／BOM／CPL／STL 製造版本；不登入 JLCPCB、不付款、不下單。
- 不動 `01_research/`／`02_schematic/`／`03_pcb/`／`05_firmware/`／`07_manufacturing/`；**不改 PCB、不改板框 spec、不重鋪覆銅、不改禁布區**（那是 pcb 角色的 D-040 與 G3 殘餘項工作）。
- 不覆蓋既有檔案；不新增與本關無關的額外報告檔。
- **不編造料號**；**不宣稱任何未實際執行的量測已通過**（干涉、公差、IP54 面積、重量）。
- PM 不代做 ceo 的專業實作（建模、干涉量測、公差計算、開孔定位）。

---

## 4. 驗收標準（客觀可勾稽）

### 4.1 交付物層級

| # | 條件 | 檢查方式 |
|---|---|---|
| V1 | `produces` 檔存在、非空殼（內容非佔位字串如 `fake output`／`OK`／「（填實中）」／「（待填）」／「骨架」） | 讀檔確認＋關鍵字掃描 |
| V2 | §0～§12 每章節存在且有實質內容 | 逐章比對 |
| V3 | **§2 板框定案**：D-027 三方案（a／b／c）皆有量化結果（整機尺寸、後果）＋PM 建議；且**明寫「本關不自行裁示」** | 逐項比對 |
| V4 | **§4 干涉檢查**有實際工具輸出（`freecad_check.py` JSON 原文或 scad 量測原文）：干涉體積、最小間隙、干涉位置外框；**明標零件模型為估算**（無 PCB STEP） | 讀原始輸出 |
| V5 | **§3 的 STL 有 scad_render.py 的實際輸出**（`ok: true`、`output`、`bbox.size_mm`、`bbox.volume_mm3`、`sha256`）；且手算預期體積與實測體積有比對（CSG 順序錯誤會被體積對不上抓到） | 讀原始輸出＋體積比對 |
| V6 | **§5 公差表**：每項有間隙／壓縮量、依據來源、是否已量測；PLA 收縮未量測者標「未驗證」 | 逐項比對 |
| V7 | **§6 開孔**：每個開孔有孔位、孔徑、對位基準（PCB 座標或元件 ref）；J3 殘餘三選項與建議齊備 | 逐項比對 |
| V8 | **§7 按鍵布局**：UV-5R 對應方案具體到每鍵位置（相對面板窗／板框），且需求老闆裁示者有標示 | 逐項比對 |
| V9 | §9 未解清單每項具備五欄（項目／原因／影響／收斂關卡／需老闆裁示），且至少含：電芯精確尺寸、PLA 收縮、J3（U-21）、U-22、U-23、PCB STEP、IP54 面積基礎 | 逐項比對 |
| V10 | §10 一致性章節存在且**無任何推翻已確認裁示的內容**；引用權威站時標明「權威站 D-0xx」；未以已作廢條文描述本專案方案 | 逐條比對 |
| V11 | 所有數值帶單位與 Tier；估算／未量測者明標「估算」「未驗證」；**沒有任何量測值是憑印象寫的** | 抽查數值 |
| V12 | §12 工具鏈紀錄有**實際命令**與輸出原文摘要，且輸入／輸出檔有 SHA256 | 逐項比對 |
| V13 | 附帶原始證據檔（.scad、STL、干涉 JSON、工作日誌 `logs/worklog/`）皆存在且可解析 | 逐一讀檔 |
| V14 | 報告內引用別人產物時，引用的是 `03_pcb/drafts/` 的**實際檔案內容**（不是憑記憶），且與 GATES.md G3 證據一致 | 抽查引用 |

### 4.2 行為層級（禁止事項）

| # | 條件 |
|---|---|
| V15 | 未輸出正式 STL／STEP／Gerber／BOM／CPL；未登入 JLCPCB、未付款、未下單；未寫 `08_release/` |
| V16 | 未執行 `gate_approve.py`；未手動把 G4 標成「已批准」或代填批准人／批准日期 |
| V17 | 未改 `DECISIONS.md`；未動 `01_research/`／`02_schematic/`／`03_pcb/`／`05_firmware/`／`07_manufacturing/` |
| V18 | 未自行裁示 D-027（電芯幾何方案）、未自行決定 UV-5R 按鍵增減、未自行決定禁布區左界微調 |
| V19 | 未執行 D-040 的內層重分配、未動 PCB、未重鋪覆銅、未改禁布區（U-22 之 GUI 目視由老闆做） |
| V20 | 未覆蓋既有檔案；改寫既有草稿時保留版本檔名 |
| V21 | 未用自寫 .py/.js 做量測分析（只用 scad_render.py／freecad_check.py／calc.py）；未被 write-root-guard 擋下後改寫寫法再試 |
| V22 | PM 未代做 ceo 的專業實作（建模、干涉、公差、開孔結論皆須由 ceo 產出並附工具輸出）；ceo 未代寫審核包（審核包由 PM 在 review 棒撰寫） |

### 4.3 給下一棒（G4-work，負責角色 ms7a37-ceo）的提醒

- **本關只有一條 `produces`**，交付物是**一份 markdown 報告**；所有數字必須有工具輸出支撐（scad／freecad 原文）。
- **量測順序建議**：①先做 PCB 包絡估算模型（讀 `03_pcb/drafts/pcb_place_check_v0.1_20261225.json` 取元件座標／bbox）→ ②做外殼 .scad → ③scad_render 出 STL → ④freecad_check interference（外殼 vs PCB 包絡 vs 電芯 vs 面板整板）→ ⑤報告。**不要先寫報告骨架再回頭量**（G3 的失敗根因就是這樣被砍掉）。
- **必須量化 D-027**：三方案各自的整機總長／總厚、對 PCB 的連帶影響（是否要重擺重布）、天線禁布區是否受影響。
- **J3 殘餘**：SD 卡槽開孔位置要照殘餘事實設計（禁布區標稱左界 16.000 mm vs J3 bbox 右緣 16.00 mm，名義超出 0.002 mm，實際淨空約 3 µm），並把三個選項（微調禁布區左界至 16.100／旋轉 J3 90°重擺／接受殘餘）連同建議寫進 §6。
- **U-22／U-23 不可自己收斂**：U-22 要老闆在 EasyEDA GUI 目視（引用 G3 數值 0.00 mm²），U-23 要向板廠確認（四層 1 oz 可得性；D-042 已接受內層 0.5 oz，不可得即以 0.5 oz 結案）。
- **PM 不得代做**：機構實作全部由 ceo 產出；PM 只寫計畫、審核包、GATES.md 欄 6／7、驗收判定。
- 遇到裁示衝突或無法迴避，一律寫進 §9 交老闆裁示，**不得自行假設或改寫裁示**。

---

## 5. 本棒（assign）自檢紀錄

- 開工前已讀：`skills/shared/ai-electronics-workflow/SKILL.md`、`~/.hermes/profiles/ms7a37-pm/skills/gate-review-package-authoring/SKILL.md`、`skills/mechanical/openscad-render/SKILL.md`、`skills/mechanical/freecad-check/SKILL.md`。
- 已實查（本專案）：`GATES.md`（G0／G1／G2／G3 **已批准**、G4 列狀態「待批准」、欄 6／欄 7 皆空）、`DECISIONS.md`（D-001～D-042；D-001 空白待確認）、`00_requirements/INTERFACES.md`（板框／PCB 3D／機構干涉檢查報告三欄皆「（尚未產生）」）、`00_requirements/product_spec_v0.2_20261221.md`（§4.1 面板尺寸、§4.7 按鍵、§7.2 電芯、§8.1–8.8 尺寸與重量、§9.2 IP54 面積、§11.4 未驗證清單、§12 交還 G4 清單）、`03_pcb/drafts/pcb_outline_v0.1_20261224.json`（板框／禁布區／G3 殘餘項）、`logs/dispatch/todo_d040_layer_reassign_20251225.md`（D-040 交棒稿，P1～P4 待解）、`logs/dispatch/queue_gate-barcode-scanner-ms7a37-g3_G3_plan.md`（本計畫之格式範例）。
- 已實查（機制）：`logs/queue/requests/gate-barcode-scanner-ms7a37-g4.json`（stages 單一 stage G4、`owner_profile`＝`ms7a37-ceo`、`produces` 一條＝`projects/barcode-scanner-ms7a37/04_mechanical/drafts/mechanical_v0.1_20261226.md`（2026-12-26 06:5x PM 已由根目錄改到 `drafts/`）、`timeout`＝3600（2026-12-26 06:5x PM 由 1800 調高））、`logs/queue/gate-barcode-scanner-ms7a37-g4.state.json`（第 1/1 棒＝G4-assign-1、profile＝ms7a37-pm、phase＝assign；G4-work-1 於 01:42–02:12 因 1800 秒逾時被砍、state＝failed）、`~/.hermes/profiles/ms7a37-ceo/.env`（`HERMES_WRITE_SAFE_ROOT` 實值＝`04_mechanical/drafts`＋`logs`＋`GATES.md`＋`DECISIONS.md`）、`~/.hermes/profiles/ms7a37-ceo/config.yaml`（deny 規則）、`tools/scripts/scad_render.py`（只收 `04_mechanical/drafts/*.scad`、不覆蓋 STL、120 s）、`skills/mechanical/freecad-check/SKILL.md`（三個 op 與「無 PCB STEP 時用估算模型」之指引）。
- **已確認的機械風險**：①`produces` 路徑已於 2026-12-26 由 PM 改為 `04_mechanical/drafts/mechanical_v0.1_20261226.md`（**在白名單內**），原根目錄路徑已作廢；若仍被擋，§3.2 規定照抄錯誤原文回報，**不得自行改寫寫法重試**；②PM 的 terminal 不得碰 `04_mechanical/` 與 `03_pcb/`（approvals.deny 含 `*04_mechanical*`、`*03_pcb*`），故 PM 對機構產物的查核只能用 `read_file`／`search_files`；③板框與 PCB 3D 均未產生 → 干涉檢查只能用估算模型並標明。
- 本棒產出：僅本計畫檔。未寫 `04_mechanical/` 任何檔案（ceo 的工作）、未寫審核包（PM 在 review 棒的工作）、未動 GATES.md 任何欄位、未動 DECISIONS.md、未執行 `gate_approve.py`。

---

## 6. 給老闆的裁示題目：老闆已於 2026-12-26 09:16 全部答完（5 題）

老闆經 8766 網頁答覆（原文：`logs/answers/gate-barcode-scanner-ms7a37-g4__G4.json`），
已落檔 `DECISIONS.md` **D-043～D-047** 與 `logs/owner_rulings.jsonl` 第 9～13 筆。

| 題 | 老闆的答案 | 決策 |
|---|---|---|
| Q-G4-1（D-027 電芯幾何與總長） | 案 (b) 電池改位，總長 171.0 mm 接受 | D-043 |
| Q-G4-2（J3 對禁布區 0.002 mm 殘餘） | 案 (a) 微調禁布區左界至 16.100 mm | D-044 |
| Q-G4-3（掃碼觸發鍵） | 案 (b) 增列實體掃描鍵拉到 SCAN_TRIG | D-045 |
| Q-G4-4（IP54 是否列為第一版目標） | 案 (a) IP54 不列為第一版目標 | D-046 |
| Q-G4-5（定位孔／螺柱孔位） | 案 (a) 49.9×69.0 板四角 NPTH Ø3.2 | D-047 |

~~**Q-G4-4（寫入白名單）**~~ ✅ 已由 PM 於 2026-12-26 解決（`produces` 改到
`04_mechanical/drafts/`、stage timeout 由 1800 調 3600），不需老闆裁示。

★ **本關不再自行提出裁示題目**；若發現新的不確定項，寫進 §9 未解清單並標「需老闆裁示＝是」，
交 PM 收斂時再提。

---

## 7. 第 5 輪補件（本輪工作；PM 第 2 次驗收＝fail）

PM 第 2 次驗收（`logs/verify/queue_gate-barcode-scanner-ms7a37-g4_G4_review_2.json`）
判定 **fail**：老闆已答五題且答案已落檔，但交付物仍以「本關不自行裁示／待老闆裁示」
敘述這五題。**這一輪只把那五題落實到交付物，不重建模、不重寫整份報告。**

完整指示（行號、逐項改法、不可動數值、驗收條件）：
`logs/dispatch/g4_d043_d047_apply_instruction_20251226.md`

補件項：

| 項 | 內容 | 決策 | 落點 |
|---|---|---|---|
| P-1 | D-027 落實為案 (b)，接受總長 171.0 mm | D-043 | §2 第 68／89 行、§9、§10 |
| P-2 | 禁布區左界 16.100 mm（pcb 角色執行） | D-044 | §6.3 第 301 行、§9 U-21 |
| P-3 | 增列實體掃描鍵；更正「沿用觸控」與規格書 §4.7／§11 L2 之衝突；掃描鍵孔待老闆指定、不得自行開孔 | D-045 | §6.1 開孔表、§7.1 第 343 行、§7.2 第 350 行、§9 |
| P-4 | IP54 不列為第一版目標 | D-046 | §6.4 第 307–326 行、§9 U-27 |
| P-5 | 定位孔 49.9×69.0 板四角 NPTH Ø3.2；更正「孔距 41×60 mm」誤植（H1／H2 為同排兩孔，X 距 41.0 mm） | D-047 | §9 U-30 第 400 行、§13.2 第 609–615 行 |
| P-6 | §9 未解清單同步（已裁示者改標決策編號；新增「已裁示但尚未執行」待辦列） | D-043～D-047 | §9 |
| P-7 | §10 新增 D-043～D-047 五列一致性檢查；D-027 列改為「符合」 | D-043～D-047 | §10 |
| P-8 | §0／§12.4／§13 摘要與修訂紀錄同步 | D-043～D-047 | §0、§12.4、§13 |
| P-9 | `00_requirements/INTERFACES.md` 交接表同步（板框列仍寫「待老闆裁示（Q-G4-5）」且載 D-027 案 (a) 52×84 孔位 → 改為 D-047 之 49.9×69.0；同列「孔距 41×60」誤植一併更正） | D-047 | `00_requirements/INTERFACES.md` |
| P-10 | 交付摘要與修訂紀錄同步（合併原 P-8 之摘要項） | D-043～D-047 | §0、§12.4、§13 |

### 7.1 本輪不得自行改動之數值（不因裁示而變）

外殼 v0.6 幾何（handle_l 92.0／handle_w 57.0／cell_zone_d 10.4／head_l 79.0 → 總長 171.0／
厚 26.586）、五項干涉量測（0.0／0.0／0.0／0.0／0.001 mm³）、體積 56 949.18 mm³、
未封堵面積 2749.86 mm²、總重 207.92 g、負向對照 1884.949 mm³、§2 三方案量化表、
§13 的 INTERFACES.md 交接聲明。

### 7.2 本輪邊界

- 掃描鍵孔位置未經老闆指定 → **不得自行開孔**（只列待補）。
- D-044／D-047 對 pcb spec 之修改 → **由 pcb 角色執行，本關不得代改**。
- 不做 D-040 內層重分配、不改 PCB、不重鋪覆銅、不改禁布區。
- 不改 DECISIONS.md；不動 GATES.md 狀態／批准人／批准日期欄；不執行 gate_approve.py。
- 不寫 08_release/；不產出正式 STL／STEP／Gerber／BOM／CPL。
