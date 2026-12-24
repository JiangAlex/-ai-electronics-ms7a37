# G2 原理圖文件 v0.1（草稿）

專案：barcode-scanner-ms7a37　關卡：**G2（Schematic、Datasheet、ERC）**　版本：v0.1　日期：2026-12-24　撰寫：ms7a37-rd（electronics-agent）
前置關卡：G1 **已批准**（PM／ms7a37-pm，2026-12-23；證據 `01_research/drafts/g1_part_selection_v0.1_20261221.md`、`02_schematic/drafts/g1_circuit_architecture_v0.1_20261221.md`、`reviews/gate_review_G1_v0.3_20261223.md`）

> **本文件為草稿，非正式版；本關（G2）未批准前不可畫正式 PCB。**
> 本文件內所有數值皆附 Tier 標記：**A**＝原廠 datasheet／元件庫規格；**B**＝韌體實作或既有實測；**C**＝推算或慣例值；**X**＝未驗證。

## §0 文件資訊與配套檔案

| 項目 | 內容 |
|---|---|
| 對應關卡 | G2（Schematic、Datasheet、ERC） |
| 版本／日期 | v0.1／2026-12-24 |
| 撰寫角色 | ms7a37-rd（electronics-agent） |
| 前置關卡狀態 | G1 已批准（2026-12-23） |
| 本關狀態 | **草稿，未批准**；未執行 `gate_approve.py`；未動 GATES.md 狀態／批准人／批准日期欄 |
| 本版修訂紀錄（第 3 次退回修正，2026-12-24，**第 19 棒**） | ①**三頁已實際重畫並重跑 ERC**：Z1_Power（＋C24，D-031）、Z2_MCU（U1-8→CHG_STAT，D-036）、Z6_USBC_Charge（＋D1 TPD2E2U06DCKR，D-035）三頁以 `sch_draw.py` 重畫完成（spec v0.4／v0.3／v0.3），`.result.json` 皆 `ok=true`／`persist=ok`／`consistent=ok`／`problems=[]`。②**權威網表改採 `design_netlist_g2_v0.4_20261224.json`**：`pins` **172 筆**／`nc` **33 筆**；**D1 腳號經 EasyEDA 符號實測修正**（1=IO1／2=IO2／3=GND），v0.3 之 D1-2=GND／D1-3=USB_DP 為錯誤版，**已作廢**（該版會造成 USB 資料線接地短路）。③**專案級 ERC 已重跑**：實測 `ercTotal` **41**、`ercPass` true、error **0**、`shorted` **0**、規則僅 `warn:OBJECTOUTSIDESHEET`（前棒 144 → 本棒 41，因 Z1／Z2 重畫後元件移入圖框）。④**讀回統計更新為補料後實測值**：元件 **45**、腳位 **207**、已接 **172**、nc **35**、網路 **37**。⑤§6.1／§6.2 之 ERC 數值與逐條判讀改為本棒實測值。⑥§2 表、§4.1、§9.2、§10.2 之 spec 檔名與統計全部改指本棒實際使用版本。<br>**本棒之未完成項（誠實記錄）**：41 筆 `OBJECTOUTSIDESHEET` warning 未消除（Z3 21、Z4 15、P1 5），屬版面座標問題，已逐條判讀並列為已接受；EasyEDA session 本棒未關閉（`origin=user`，agent 不可強制關閉），交棒 pcb-agent 前由下一棒或 PM 統一處理。 |
| 前一版修訂紀錄（第 2 次退回修正，2026-12-24，**第 18 棒**） | ①**權威網表改採 `design_netlist_g2_v0.3_20261224.json`**（D-029 指示以 v0.2 為基準，再併入 D-031／D-035／D-036 之補料）：`pins` **172 筆**／`nc` **33 筆**；v0.2（`pins` 166／`nc` 34）為 D-029 指定之基準版，v0.1（`pins` 174／`nc` 34，含 `J3-11`～`J3-18`）依 D-029 **作廢**。②§3.1／§3.2／§3.6 補入新元件 C24（22 µF 0805，D-031）、D1（TPD2E2U06DCKR ESD 陣列，D-035），U1-8（IO15）由 nc 改接 CHG_STAT（D-036）。③§10.2 全部「需老闆裁示」欄改為「**已裁示（2026-12-24，見 D-029～D-038）**」。④§11 一致性表補列 D-029～D-038。⑤§10.4 INTERFACES 需更新列改指 v0.3。<br>**本棒之未完成項（誠實記錄）**：本棒工作站螢幕鎖定（`eda_awake.py status`：`applies=True locked=True`），MCP `easyeda_pro_call` 之 `session.list` 與 `invoke` 皆回 `REQUEST_TIMEOUT`（60 s），故**補料後之 Z1／Z2／Z6 重畫與專案級 ERC 重跑（`sch_Drc.check`）未能執行**；已備妥三頁 spec 備重畫（§2 表）。**本文件內之網表統計與接法為設計網表 v0.3 之內容（可逐支腳覆核），但「EasyEDA 實體圖面」與「補料後 ERC」仍為未驗證**，見 §10.2 U-24。 |
| 前一版修訂紀錄（第 1 次退回修正，2026-12-24） | ①§4.1 網表統計改為：設計網表 v0.2（PROPOSED）`pins` **166 筆**／`nc` **34 筆**；權威網表 v0.1 `pins` **174 筆**／`nc` **34 筆**（差額 8 筆＝`J3-11`～`J3-18`）。②§0 與 §1.3 之配套檔案表改列**實際使用之 spec 檔名版本**（Z1_Power 為 `g2_z1_power_spec_v0.2_20261223.*`；同目錄 v0.1 舊版已加註 `superseded: true`）。③§6.1 補「計畫 V5 對應說明」，並已將同一份**專案級** ERC 實測值（144／`["warn:OBJECTOUTSIDESHEET"]`／error 0／shorted 0）與 `erc.scope`＝`project-level` 補入 **8 頁** `.result.json` 之 `erc`／`ercPass` 欄位。 |

配套檔案（全部在 `projects/barcode-scanner-ms7a37/`）：

| 類別 | 路徑 |
|---|---|
| 本關交付物 2（讀回＋ERC 原文） | `02_schematic/drafts/g2_readback_all_pins_v0.2_20261223.md` |
| 權威設計網表（**本棒權威**） | `02_schematic/drafts/design_netlist_g2_v0.4_20261224.json`（meta.status＝已採用；`pins` **172 筆**／`nc` **33 筆**；＝D-029 指定之基準版 v0.2 ＋ D-031／D-035／D-036 補料，且 **D1 腳號經 EasyEDA 符號實測修正**） |
| 已作廢網表 v0.1 | `02_schematic/drafts/design_netlist_g2_v0.1_20261223.json`（`pins` **174 筆**／`nc` **34 筆**；含 `J3-11`～`J3-18` 八支實體不存在之接地腳）→ **依 D-029 作廢，不得取用** |
| 已作廢網表 v0.3 | `02_schematic/drafts/design_netlist_g2_v0.3_20261224.json`（`pins` 172／`nc` 33）→ **D1 腳號錯誤**（D1-2=GND／D1-3=USB_DP，會造成 USB 資料線接地短路）→ **已作廢，不得取用**；正確版為 v0.4（D1-1=IO1／D1-2=IO2／D1-3=GND） |
| D-029 指定之基準版網表 v0.2 | `02_schematic/drafts/design_netlist_g2_v0.2_20261223.json`（`pins` **166 筆**／`nc` **34 筆**）→ 已被 v0.4 取代 |
| 各頁 spec ＋ 結果（**本棒實際使用之檔名版本**） | **本棒已重畫完成（2026-12-24 第 19 棒）**：Z1_Power：`g2_z1_power_spec_v0.4_20261224.json` ＋ 同名 `.result.json`（＋C24，D-031）｜Z2_MCU：`g2_z2_mcu_spec_v0.3_20261224.json` ＋ 同名 `.result.json`（U1-8→CHG_STAT，D-036）｜Z6_USBC_Charge：`g2_z6_usbc_charge_spec_v0.3_20261224.json` ＋ 同名 `.result.json`（＋D1，D-035）<br>**既有已畫頁之證據（未受本次補料影響，仍為有效）**：Z3_I2C_Gauge：`g2_z3_i2c_gauge_spec_v0.1_20261223.json` ＋ 同名 `.result.json`｜Z4_Scan：`g2_z4_scan_spec_v0.1_20261223.json` ＋ 同名 `.result.json`｜Z5_SD：`g2_z5_sd_spec_v0.1_20261223.json` ＋ 同名 `.result.json`｜Z7_J1_Bridge：`g2_z7_j1_bridge_spec_v0.1_20261223.json` ＋ 同名 `.result.json`｜P1：`g2_p1_power_tree_spec_v0.1_20261223.json` ＋ 同名 `.result.json`<br>**已作廢**：Z1_Power `g2_z1_power_spec_v0.1_20261223.*`（雙電感）｜Z1_Power `g2_z1_power_spec_v0.2_20261223.*`（單電感、補料前）｜Z1_Power `g2_z1_power_spec_v0.3_20261224.*`（待重畫版，已由 v0.4 取代）｜Z2_MCU `g2_z2_mcu_spec_v0.1_20261223.*`、`g2_z2_mcu_spec_v0.2_20261224.*`（待重畫版，已由 v0.3 取代）｜Z6_USBC_Charge `g2_z6_usbc_charge_spec_v0.1_20261223.*`、`g2_z6_usbc_charge_spec_v0.2_20261224.*`（待重畫版，已由 v0.3 取代） |
| 本棒三頁讀回檔 | `g2_z1_power_readback_v0.4_20261224.json`｜`g2_z2_mcu_readback_v0.4_20261224.json`｜`g2_z6_usbc_charge_readback_v0.4_20261224.json` |
| 分頁讀回 | `02_schematic/drafts/g2_readback_all_pins_{z2,z3,z4,z5,z6,z7,p1}_v0.1_20261223.md` |
| 逐腳 datasheet 比對 | `02_schematic/drafts/g2_u1_module_pin_check_v0.1_20261223.md`、`g2_u3_datasheet_pin_check_v0.1_20261223.md`、`g2_u4_datasheet_pin_check_v0.1_20261223.md`、`g2_u2_j4_datasheet_pin_check_v0.1_20261223.md` |
| 分頁報告 | `02_schematic/drafts/g2_z1_power_report_v0.2_20261223.md`、`g2_z2_mcu_report_v0.1_20261223.md`、`g2_z3_i2c_gauge_report_v0.1_20261223.md`、`g2_z4_scan_report_v0.1_20261223.md`、`g2_z5_sd_report_v0.1_20261223.md`、`g2_z6_usbc_charge_report_v0.1_20261223.md`、`g2_z7_j1_bridge_report_v0.1_20261223.md`、`g2_p1_power_tree_report_v0.1_20261223.md` |

---

## §1 畫圖前提

### §1.1 方案收斂

本關唯一基準＝**G1 收斂之方案 A**（D-026）：自研板自帶 ESP32-S3-WROOM-1-N16R8 為唯一主控；跨板介面＝J6（自研板側之跨板連接器）承載供電／面板 SPI／背光 PWM／觸控 I²C・INT・RESET；掃碼 UART・TRIG 與 SD_MMC 留自研板本地。**本關未另闢方案、未修改任何已確認決策。**

### §1.2 腳位基準

腳位基準＝G1 §7.1 逐腳表（41 腳），已於 `g2_u1_module_pin_check_v0.1_20261223.md` §2（L27–L75）逐支核對 Espressif《ESP32-S3-WROOM-1 & WROOM-1U Datasheet v1.8》Table 3-1，並與韌體 `src/config/pinout.h`（BOARD_LCD28 段）比對（該檔 §7 L158–L179，16 條全部相符）。**Tier B（韌體實作）＋A（datasheet Table 3-1）**。

### §1.3 EasyEDA 工具鏈實際執行紀錄

| 項目 | 內容 |
|---|---|
| EasyEDA 專案路徑 | `/home/alex_chiang/Documents/EasyEDA-Pro/projects/barcode-scanner-ms7a37-g2-draft` |
| session | `bca739a5-d0cc-44d1-9f58-f062f46ac297`（本棒實測有效；`session.list` 回 `status=alive`、`origin=user`） |
| 畫圖指令（每頁一次） | `python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/sch_draw.py --session bca739a5-d0cc-44d1-9f58-f062f46ac297 --netlist <設計網表路徑> projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_<頁>_spec_<版本>.json` |
| 腳位實查指令 | `python3 .../sch_draw.py --session bca739a5-d0cc-44d1-9f58-f062f46ac297 --page <pageUuid> --pins C12345 C67890` |
| 讀回 API | `eda.sch_Netlist.getNetlist()`（MCP `easyeda_pro_call`，`path="invoke"`） |
| ERC API | `eda.sch_Drc.check(false,false,true)`（清單）＋ `eda.sch_Drc.check(false,false,false)`（pass 旗標） |
| 畫圖輸出證據 | 各頁 `g2_<頁>_spec_*.result.json`（**本棒重畫三頁為 v0.4／v0.3／v0.3**，其餘 5 頁為 v0.1；含 `ok`／`persist`／`consistent`／`problems`／`pins_not_in_spec`／`bom`／`png`／`erc`／`ercPass` 欄位） |
| 本棒是否重畫 | **是（本棒第 19 棒）。** Z1_Power／Z2_MCU／Z6_USBC_Charge 三頁**已實際重畫**（`clear_region.js` 全頁清除 → `sch_draw.py` 重新放置、繞線、畫電源／接地符號、存檔、截圖），三份 `.result.json` 皆 `ok=true`／`persist=ok`／`consistent=ok`／`problems=[]`／`pins_not_in_spec=[]`。其餘 5 頁（Z3／Z4／Z5／Z7／P1）內容完整，**未受補料影響，未重畫**（`sch_draw.py` 非 idempotent，重畫會產生重複圖元）。 |
| 本棒是否關閉 session | **否**（`origin=user`，agent 不可強制關閉；交棒 pcb-agent 前由下一棒或 PM 統一處理） |

---

## §2 分頁結構

| 頁名 | pageUuid | 該頁元件 | 該頁涵蓋的電路塊 | 該頁 result.json（`02_schematic/drafts/`） | 該頁 ERC 結果 |
|---|---|---|---|---|---|
| Z1_Power | `c1677f317d802079` | J5, SW1, U3, L1, R1, R2, C10, C11, C12, C13, C14, C15, C16, C18, C19, C20, C21, **C24**（18） | 電池輸入、主開關、TPS63020 buck-boost（單電感，D-028）、SYS_3V3 輸出電容群（**3×22 µF**，D-031） | **本棒已重畫**：`g2_z1_power_spec_v0.4_20261224.result.json`（ok=true／persist=ok／consistent=ok／problems=[]／pins_not_in_spec=[]；bom 18 筆；nets 7／wires 55／power 3／ground 17／labels 2／region [435,2710,1580,3240]） | 本棒重畫後頁別 **0 筆** OBJECTOUTSIDESHEET（重畫前 59 筆）；error 0、shorted 0 |
| Z2_MCU | `6e23fe6e0cc2f803` | U1, R3, SW2, R4, SW3, C23（6） | ESP32-S3-WROOM-1-N16R8、EN／BOOT 上拉與按鍵、面板 SPI／背光／觸控／SD_MMC／USB／掃碼腳位、**U1-8(IO15)＝CHG_STAT**（D-036） | **本棒已重畫**：`g2_z2_mcu_spec_v0.3_20261224.result.json`（ok=true／persist=ok／consistent=ok／problems=[]／pins_not_in_spec=[]；nets 25／wires 41／power 2／ground 6／labels 23／region [2390,2850,2950,3275]） | 本棒重畫後頁別 **0 筆**（重畫前 44 筆）；error 0、shorted 0 |
| Z3_I2C_Gauge | `89f74db323637c89` | U4, C17, R5, R6, R7（5） | MAX17048 電量計、ALRT 上拉、I²C 上拉組 | `g2_z3_i2c_gauge_spec_v0.1_20261223.result.json`（ok=true／persist=ok／consistent=ok／problems=[]；nets 6／wires 21／labels 4） | 本棒專案級 41 筆中，本頁佔 **21 筆**（與前棒相同）；error 0、shorted 0 |
| Z4_Scan | `f2abb3e1fe2df8f9` | J2, R9, R10, R8（4） | QL3301L 掃碼模組介面排針、TX 閘位分壓預留、TRIG 串 1 kΩ | `g2_z4_scan_spec_v0.1_20261223.result.json`（ok=true／persist=ok／consistent=ok／problems=[]；nets 7／wires 15／labels 5） | 本頁佔 **15 筆**；error 0、shorted 0 |
| Z5_SD | `60ac0ad7f39f5316` | J3, R11, R12（3） | microSD 卡座、SD_MMC 1-bit 上拉與卡片偵測 | `g2_z5_sd_spec_v0.1_20261223.result.json`（ok=true／persist=ok／consistent=ok／problems=[]；nets 7／wires 16／labels 5） | 本頁 **0 筆** warning；error 0、shorted 0 |
| Z6_USBC_Charge | `404619a237ad8c67` | J4, U2, R13, R14, R15, R16, C22, **D1**（8） | USB-C 母座、CC 下拉、MCP73831 充電 IC、Rs 程式電阻、**USB D+/D− ESD 保護陣列**（D-035） | **本棒已重畫**：`g2_z6_usbc_charge_spec_v0.3_20261224.result.json`（ok=true／persist=ok／consistent=ok／problems=[]／pins_not_in_spec=[]；nets 10／wires 40／power 3／ground 12／labels 6／region [390,2620,1445,3580]；polarity=[D1: IO1=USB_DM, IO2=USB_DP, GND=GND]） | 本頁 **0 筆** warning；error 0、shorted 0 |
| Z7_J1_Bridge | `01f318a5db098846` | J6（1） | 跨板連接器：SYS_3V3 供電、面板 SPI×4、背光 PWM、觸控 I²C・INT・RESET | `g2_z7_j1_bridge_spec_v0.1_20261223.result.json`（ok=true／persist=ok／consistent=ok／problems=[]；nets 12／wires 15／labels 10） | 本頁 **0 筆** warning；error 0、shorted 0 |
| P1 | `09dcdfe0e697660a` | 無（0） | 電源樹說明頁（5 個網路旗標：VBAT_RAW／USB_VBUS／SYS_3V3／VBAT／GND） | `g2_p1_power_tree_spec_v0.1_20261223.result.json`（ok=true／consistent.ok=true／problems=[]；wireCount=0） | 本頁佔 **5 筆**；error 0、shorted 0 |

> 全 8 頁合計（**本棒第 19 棒補料後讀回實測**）：**45 顆元件**、**207 支腳**、**172 支已接網路**、**35 支未接（nc）**、**37 條網路**（讀回實測值，見交付物 2 §1.1）。三項補料皆已落地並經實體讀回證實：**C24**（Z1）、**U1-8＝CHG_STAT**（Z2）、**D1**（Z6）。
> P1 頁為 0 元件頁，`sch_draw.py` 的 `check_spec()` 要求 1–60 個元件且 nets 非空，故該頁改以 `easyeda_pro_call` 手動放置網路旗標與說明文字，其 `.result.json` 內已載明此事實（L3）。

---

## §3 逐頁接法

> 接法欄＝EasyEDA 讀回實測值（交付物 2 §1 原文）；「NC 腳清單」＝該元件讀回為空字串的腳。datasheet 對應條號見 §5。

### §3.1 Z1_Power（U3 TPS63020 ＋ 單電感 L1，D-028 落地）

| ref | 料號（C 編號） | 接法描述 | 連到哪個網路 | NC 腳 | datasheet 對應 |
|---|---|---|---|---|---|
| J5 | C2842697（PH2.0 臥貼連接器 2P） | 電池接點 | 1=VBAT_RAW、2=GND | 3、4 | —（無原廠文件，未驗證） |
| SW1 | C55200589（4 腳按鍵） | 主電源開關（單極雙投接法） | 1=VBAT_RAW、2=VBAT、3=VBAT_RAW、4=VBAT | — | — |
| U3 | C15483（TPS63020DSJR） | buck-boost 轉換器 | 1=VBAT、2=GND、3=FB、4=SYS_3V3、5=SYS_3V3、6/7=IND_L2、8/9=IND_L1、10/11=VBAT、12=VBAT、13=GND、15=GND | 14 | §5.2 |
| L1 | C316358（SWPA4030S1R5MT 1.5 µH） | **單顆**電感跨接 U3 的 L1 腳↔L2 腳 | 1=IND_L1（U3-8/9）、2=IND_L2（U3-6/7） | — | §5.2 |
| R1 | C105578（1 MΩ） | FB 分壓高側 | 1=SYS_3V3、2=FB | — | §5.2 |
| R2 | C123419（180 kΩ） | FB 分壓低側 | 1=FB、2=GND | — | §5.2 |
| C10/C11 | C77073（10 µF 0805） | 輸入電容 | 1=VBAT、2=GND | — | §5.2 |
| C14 | C54916820（10 µF 0805） | 輸入電容（第三顆） | 1=VBAT、2=GND | — | §5.2 |
| C12/C13/C24 | C19704（22 µF 0805） | 輸出電容（**3 顆**，D-031） | 1=GND、2=SYS_3V3 | — | §5.2 |
| C15/C16/C18/C19/C20/C21 | C1591（0.1 µF 0603） | 高頻去耦 | 1=SYS_3V3、2=GND | — | §5.2 |

**D-028 落地驗證**：讀回 `U3-8`=`U3-9`=IND_L1、`U3-6`=`U3-7`=IND_L2、`L1-1`=IND_L1、`L1-2`=IND_L2；**全專案查無 L2 元件** → 符合 D-028 與 TI SLVS916I 典型電路（`g2_z1_power_report_v0.2_20261223.md` §1.1–§1.3）。

### §3.2 Z2_MCU（U1 ESP32-S3-WROOM-1-N16R8）

| ref | 料號 | 接法描述 | 讀回網路（41 腳全列） | NC 腳 |
|---|---|---|---|---|
| U1 | C2913202 | 模組唯一主控 | 1=GND、2=SYS_3V3、3=EN_MCU、4=TOUCH_INT、5=BL_PWM、6=TOUCH_RST、7=ALRT、**8=CHG_STAT（D-036）**、9=SD_D0、10=SD_CMD、11=SCAN_TRIG_ESP、13=USB_DM、14=USB_DP、18=I2C_SCL、19=I2C_SDA、22=SD_CLK、23=SD_D3、26=PANEL_MOSI、27=BOOT、32=PANEL_RST、33=PANEL_SCLK、34=PANEL_DC、35=PANEL_CS、36=SCAN_TX_DIV、37=SCAN_TX_ESP、40=GND、41=GND | 12、15、16、17、20、21、24、25、28、29、30、31、38、39（共 **14**） |
| R3 | C98220（10 kΩ） | BOOT 上拉 | 1=SYS_3V3、2=BOOT | — |
| SW2 | C49234125 | BOOT／下載鍵 | 1=BOOT、2=GND | — |
| R4 | C98220（10 kΩ） | EN 上拉 | 1=SYS_3V3、2=EN_MCU | — |
| SW3 | C49234125 | RESET／關機鍵 | 1=EN_MCU、2=GND | — |
| C23 | C77073（10 µF 0805） | 3V3 去耦 | 1=SYS_3V3、2=GND | — |

> **本棒補料（D-036）狀態：已落地並實體驗證。** U1-8 由 nc 改接 CHG_STAT 已寫入權威網表 v0.4 與 `g2_z2_mcu_spec_v0.3_20261224.json`；**本棒已重畫 Z2_MCU 並讀回實測：`U1-8`＝`CHG_STAT`**（交付物 2 §2.1 Z2_MCU 段；讀回檔 `g2_z2_mcu_readback_v0.4_20261224.json`）。CHG_STAT 網路腳數由 2 增為 3（U2-1、R15-2、U1-8）。

### §3.3 Z3_I2C_Gauge（U4 MAX17048G+T10）

| ref | 料號 | 接法描述 | 讀回網路 | NC 腳 |
|---|---|---|---|---|
| U4 | C2682616（8-Lead TDFN-EP） | 電量計 IC（單節） | 1=GND（CTG）、3=VBAT_RAW（VDD）、4=GND、5=ALRT、6=GND（QSTRT）、7=I2C_SCL、8=I2C_SDA、9=GND（EP） | 2（CELL） |
| C17 | C1591（0.1 µF） | VDD 旁路 | 1=VBAT_RAW、2=GND | — |
| R5 | C98220（10 kΩ） | ALRT 開漏上拉 | 1=SYS_3V3、2=ALRT | — |
| R6 | C114662（2.2 kΩ） | I²C SDA 上拉 | 1=SYS_3V3、2=I2C_SDA | — |
| R7 | C114662（2.2 kΩ） | I²C SCL 上拉 | 1=SYS_3V3、2=I2C_SCL | — |

### §3.4 Z4_Scan（J2 掃碼模組介面 ＋ 分壓預留）

| ref | 料號 | 接法描述 | 讀回網路 | NC 腳 |
|---|---|---|---|---|
| J2 | C55020531（2.54 mm 單排 12P 母座） | QL3301L 模組介面排針 | 1=SYS_3V3、2=GND、3=SCAN_TX、4=SCAN_TX_ESP、5=SCAN_TRIG | 6、7、8、9、10、11、12（共 7） |
| R8 | C22548（1 kΩ） | TRIG 串聯（ESP32 側→模組側） | 1=SCAN_TRIG_ESP、2=SCAN_TRIG | — |
| R9 | C98220（10 kΩ，預留暫定值） | TX 分壓高側 | 1=SCAN_TX、2=SCAN_TX_DIV | — |
| R10 | C98220（10 kΩ，預留暫定值） | TX 分壓低側 | 1=SCAN_TX_DIV、2=GND | — |

### §3.5 Z5_SD（J3 microSD 卡座）

| ref | 料號 | 接法描述 | 讀回網路 | NC 腳 |
|---|---|---|---|---|
| J3 | C2680620（Würth 693071010811） | microSD 卡座（SD_MMC 1-bit） | 2=SD_D3、3=SD_CMD、4=SYS_3V3、5=SD_CLK、6=GND、7=SD_D0、9=SD_DET、10=GND | 1、8（共 2） |
| R11 | C98220（10 kΩ） | SD_D3 上拉 | 1=SYS_3V3、2=SD_D3 | — |
| R12 | C98220（10 kΩ） | SD_DET 上拉 | 1=SYS_3V3、2=SD_DET | — |

### §3.6 Z6_USBC_Charge（J4 USB-C 母座 ＋ U2 MCP73831）

| ref | 料號 | 接法描述 | 讀回網路 | NC 腳 |
|---|---|---|---|---|
| J4 | C7469031（USB616FC-C2014208，16 pin） | USB-C 母座（sink，5 V/500 mA） | A1B12=GND、B1A12=GND、A4B9=USB_VBUS、B4A9=USB_VBUS、A5=USB_CC1、B5=USB_CC2、A6=USB_DP、B6=USB_DP、A7=USB_DM、B7=USB_DM、13/14/15/16=GND | A8、B8（SBU） |
| U2 | C14879（SOT-23-5） | 單節 Li-ion 充電 IC | 1=CHG_STAT、2=GND、3=VBAT、4=USB_VBUS、5=CHG_PROG（讀回顯示為 EasyEDA 頁內私有網路 `$7N38`，與 R16-1 同網路） | — |
| R13 | C105580（5.1 kΩ） | CC1 Rd 下拉（sink 端） | 1=USB_CC1、2=GND | — |
| R14 | C105580（5.1 kΩ） | CC2 Rd 下拉（sink 端） | 1=USB_CC2、2=GND | — |
| R15 | C98220（10 kΩ） | CHG_STAT 上拉 | 1=SYS_3V3、2=CHG_STAT | — |
| R16 | C114662（2.2 kΩ） | RPROG 程式電阻 → 454.5 mA | 1=CHG_PROG、2=GND | — |
| C22 | C162418（4.7 µF 0805） | USB_VBUS 旁路 | 1=USB_VBUS、2=GND | — |
| D1 | C1855726（TPD2E2U06DCKR，SC-70-3，雙通道雙向 ESD 保護陣列，**D-035 新增**） | USB D+/D− 之 shunt 保護（並接，不改變既有 USB_DP／USB_DM 網路名稱） | 1=USB_DM、2=USB_DP、3=GND（**本棒實查 C1855726 之符號腳號後確認**） | — |

> **D-035 補料狀態：已落地並實體驗證。** D1 已寫入權威網表 v0.4 與 `g2_z6_usbc_charge_spec_v0.3_20261224.json`；**本棒已實際重畫 Z6_USBC_Charge 並讀回實測：D1-1＝USB_DM、D1-2＝USB_DP、D1-3＝GND**（D1 之 EasyEDA 符號腳號已於本棒實查 C1855726 確認：1=IO1／2=IO2／3=GND）。**前棒（v0.3）所載之 D1-1＝USB_DM／D1-2＝GND／D1-3＝USB_DP 為推得值且 D1-2=GND 會造成 USB 資料線接地短路，已作廢**（網表 v0.3 已標為作廢，不得取用）。

### §3.7 Z7_J1_Bridge（J6 跨板連接器）

| ref | 料號 | 接法描述 | 讀回網路（20 腳） | NC 腳 |
|---|---|---|---|---|
| J6 | C7497835（SBH11-PBPC-D10-RA-BK，2×10P 2.54 mm 直插） | 跨板連接器：SYS_3V3 供電、面板 SPI×4、背光 PWM、觸控 I²C・INT・RESET | 1=SYS_3V3、2=GND、3=PANEL_SCLK、4=PANEL_MOSI、5=PANEL_CS、6=PANEL_DC、7=PANEL_RST、8=BL_PWM、9=I2C_SDA、10=I2C_SCL、11=TOUCH_INT、12=TOUCH_RST、13=GND、14=GND | 15、16、17、18、19、20（共 6） |

### §3.8 P1（電源樹說明頁）

| ref | 接法描述 | 內容 |
|---|---|---|
| （無元件） | 電源鏈說明文字 ＋ 5 個網路旗標 | VBAT_RAW、USB_VBUS、SYS_3V3、VBAT、GND；wireCount=0；**未新增／改名／刪除任何網路**（`g2_p1_power_tree_spec_v0.1_20261223.result.json` L30） |

---

## §4 網表（設計基準）與三項自檢

### §4.1 網表檔與統計

| 項目 | 內容 |
|---|---|
| 權威網表檔（**本棒**） | `02_schematic/drafts/design_netlist_g2_v0.4_20261224.json`（meta.status＝已採用；`pins` **172 筆**／`nc` **33 筆**；＝D-029 指定之基準版 v0.2 ＋ D-031／D-035／D-036 之補料，且 **D1 腳號經 EasyEDA 符號實測修正**） |
| **本棒補料後實體讀回（EasyEDA 實測，45 顆元件）** | 元件 **45**、腳位總數 **207**、已接網路腳 **172**、未接（nc）腳 **35**、網路數 **37**、有線網路最小腳數 **2**（讀回原文見交付物 2 §1；統計由 MCP `easyeda_pro_call` 實算） |
| 設計網表 v0.4（本棒權威）統計 | `pins` **172 筆**、`nc` **33 筆**、具名網路 **37 條**（`design_netlist_g2_v0.4_20261224.json`）。推算：v0.2 之 166 ＋ C24（2 腳）＋ D1（3 腳）＋ U1-8（1 腳，原為 nc）＝ **172**；nc 34 − U1-8（1）＝ **33**（`J5-3`／`J5-4` 依 D-033 **不補入** nc，故不計入）。**實體讀回 nc 35 筆 ＝ 網表 nc 33 筆 ＋ D-033 未宣告之 J5-3／J5-4，兩集合不相交** |
| D-029 指定之基準版 v0.2 統計 | `pins` **166 筆**、`nc` **34 筆**（`design_netlist_g2_v0.2_20261223.json`） |
| 已作廢之 v0.1 統計 | `pins` **174 筆**、`nc` **34 筆**；其多出的 8 筆＝`J3-11`～`J3-18`（EasyEDA 官方元件庫 C2680620 之符號不存在，實測回報 `(no-such-pin)`）→ **依 D-029 作廢** |
| 已作廢之 v0.3 統計 | `pins` **172 筆**、`nc` **33 筆**；但 **D1 腳號錯誤**（D1-2=GND／D1-3=USB_DP → USB 資料線接地短路）→ **已作廢**，正確版為 v0.4（D1-1=IO1／D1-2=IO2／D1-3=GND，經 `lib_Device.getByLcscIds` 實查 C1855726） |
| v0.1 ↔ v0.2 差額 | **8 筆**＝`J3-11`～`J3-18`（166 ＋ 8 ＝ 174） |
| 網路名稱跨頁一致性 | 讀回 37 條 ↔ 網表 37 條具名網路；差異為 EasyEDA 自動內部編號 `$1N112`／`$1N113`／`$6N65`，分別對應網表之 `IND_L2`／`IND_L1`／`CHG_PROG`（該三者在各頁 spec 的 `external` 清單外，改以頁內實體導線連接，**拓撲等價、網路數不變**；前棒之 `$2N88`／`$2N89`／`$7N38` 因重畫而自動改號） |

### §4.2 三項自檢（期望皆為 0）

> **本表為本棒（第 19 棒）補料後之實測值**（45 顆元件／172 支已接腳／35 支 nc）。三頁（Z1／Z2／Z6）讀回檔之 `diffs` 皆為 `[]`、`diff_count` 皆為 **0**。

| 自檢項目 | 判準 | 實測 | 結果 |
|---|---|---|---|
| **一腳多網路** | 同一支腳同時出現在 2 條以上網路 | **0**（172 支已接腳 ↔ 172 個唯一 `ref-pin` 鍵，一對一；`multi_net_pin={}`） | **0 ✔** |
| **單點網路** | 只有 1 支腳的網路 | **0**（最小網路腳數 = 2；`single_point_nets=[]`） | **0 ✔** |
| **NC ∩ 已接腳** | 同一支腳同時列於 `nc` 與已接網路 | **0**（網表 `nc` 33 筆 ＋ 依 D-033 未宣告之 `J5-3`／`J5-4` ＝ 讀回未接 35 筆，兩集合不相交；`nc_connected=[]`） | **0 ✔** |

> **唯一資料缺漏（非自檢違規）**：網表 `pins`／`nc` 皆未列 `J5-3`、`J5-4`，而 EasyEDA 之 J5（C2842697）實體符號為 **4 腳**（讀回 `J5-3`、`J5-4` 為空）。此二腳在實體上是「未接」但未在網表宣告 → **依 D-033 裁示維持現狀，不補入網表**（見 §10.2 U-7）。

---

## §5 Datasheet 逐腳比對

> Tier：**A**＝原廠 datasheet／元件庫規格；**B**＝韌體實作；**C**＝推算／慣例值；**X**＝未驗證。
> 依據檔案欄位格式：`檔名 ＋ 行號`。

### §5.1 U1 ESP32-S3-WROOM-1-N16R8（41 腳）

依據：`01_research/drafts/esp32s3_wroom1_pin.txt`（Table 3-1 續頁 L1–L99）、`esp32s3_wroom1_pin10.txt`（Table 3-1 前頁 L210–L485、Figure 3-1 L85–L200）、`esp32s3_wroom1_full.txt`；逐腳完整對照表見 `g2_u1_module_pin_check_v0.1_20261223.md` §2（L27–L75）。

| 模組腳 | 本板接法 | datasheet 建議 | 依據 | 判定 | Tier |
|---|---|---|---|---|---|
| 1 GND(P) | GND | 接地 | `esp32s3_wroom1_pin.txt` L74–L88 | 一致 | A |
| 2 3V3(P) | SYS_3V3 | 供電 3.0–3.6 V | 同上；庫參數 Voltage-Supply 3V~3.6V | 一致 | A |
| 3 EN | EN_MCU（R4 10 kΩ 上拉 ＋ SW3 拉低） | "High: on, Low: off；**Do not leave the EN pin floating**" | `esp32s3_wroom1_pin10.txt` L244–L252 | 一致（EN 不懸空） | A |
| 4 IO4 | TOUCH_INT | RTC_GPIO4/GPIO4/TOUCH4/ADC1_CH3 | `esp32s3_wroom1_pin.txt` L1–L99 | 一致 | A |
| 5 IO5 | BL_PWM | RTC_GPIO5/GPIO5/TOUCH5/ADC1_CH4 | 同上 | 一致 | A |
| 6 IO6 | TOUCH_RST | RTC_GPIO6/GPIO6/TOUCH6/ADC1_CH5 | 同上 | 一致 | A |
| 7 IO7 | ALRT | RTC_GPIO7/GPIO7/TOUCH7/ADC1_CH6 | 同上 | 一致（ALRT 接 ESP32 中斷腳，G2 定案） | A |
| 8 IO15 | **CHG_STAT**（R15 10 kΩ 上拉至 SYS_3V3；U2 STATUS 推挽輸出） | 一般 GPIO（非 strapping） | 同上 | **一致**（D-036 指派；原為 nc，經裁示改接 CHG_STAT，使韌體可讀充電狀態） | A |
| 9 IO16 | SD_D0 | GPIO16 | 同上 | 一致 | A |
| 10 IO17 | SD_CMD | GPIO17 | 同上 | 一致 | A |
| 11 IO18 | SCAN_TRIG_ESP | GPIO18 | 同上 | 一致 | A |
| 12 IO8 | nc | GPIO8（舊 BAT_ADC 路徑已廢） | 同上 | 一致 | A |
| 13 IO19 | USB_DM | USB_D− | 同上 | 一致 | A |
| 14 IO20 | USB_DP | USB_D+ | 同上 | 一致 | A |
| 15 IO3 | nc | strapping：JTAG signal source | 同上 | 一致（未接任何外部上下拉） | A |
| 16 IO46 | nc | strapping：boot mode / ROM print | 同上 | 一致 | A |
| 17 IO9 | nc | GPIO9 | 同上 | 一致 | A |
| 18 IO10 | I2C_SCL | GPIO10 | 同上 | 一致 | A |
| 19 IO11 | I2C_SDA | GPIO11 | 同上 | 一致 | A |
| 20 IO12 | nc | GPIO12 | 同上 | 一致 | A |
| 21 IO13 | nc | GPIO13 | 同上 | 一致 | A |
| 22 IO14 | SD_CLK | GPIO14 | 同上 | 一致 | A |
| 23 IO21 | SD_D3 | RTC_GPIO21/GPIO21 | 同上 | 一致 | A |
| 24 IO47 | nc | SPICLK_P_DIFF/GPIO47 | 同上；註腳 c（僅 R16V 為 1.8 V 域） | 一致（本型號為 Quad flash，IO47/48 功能可用，保留 nc） | A |
| 25 IO48 | nc | SPICLK_N_DIFF/GPIO48 | 同上 | 一致（同上） | A |
| 26 IO45 | PANEL_MOSI | strapping：VDD_SPI voltage | 同上 | **一致（特別限制：不得加任何外部上拉／下拉，見 §8）** | A |
| 27 IO0 | BOOT（R3 10 kΩ 上拉 ＋ SW2 拉低） | strapping：boot mode | `esp32s3_wroom1_pin.txt` L116–L129、L143–L147、L226–L246 | 一致（開機 GPIO0=1 → SPI Boot；下載時 0 → Joint Download Boot） | A |
| 28 IO35 | nc | 註腳 b：Octal PSRAM 佔用，不可用 | `esp32s3_wroom1_pin.txt` L94–L99 | 一致 | A |
| 29 IO36 | nc | 同上 | 同上 | 一致 | A |
| 30 IO37 | nc | 同上 | 同上 | 一致 | A |
| 31 IO38 | nc | GPIO38/FSPIWP | 同上 | 一致 | A |
| 32 IO39 | PANEL_RST | MTCK/GPIO39/CLK_OUT3 | 同上 | 一致 | A |
| 33 IO40 | PANEL_SCLK | MTDO/GPIO40/CLK_OUT2 | 同上 | 一致 | A |
| 34 IO41 | PANEL_DC | MTDI/GPIO41/CLK_OUT1 | 同上 | 一致 | A |
| 35 IO42 | PANEL_CS | MTMS/GPIO42 | 同上 | 一致 | A |
| 36 RXD0 | SCAN_TX_DIV | U0RXD/GPIO44 | 同上 | 一致 | A |
| 37 TXD0 | SCAN_TX_ESP | U0TXD/GPIO43 | 同上 | 一致 | A |
| 38 IO2 | nc | RTC_GPIO2/GPIO2 | 同上 | 一致 | A |
| 39 IO1 | nc | RTC_GPIO1/GPIO1 | 同上 | 一致 | A |
| 40 GND(P) | GND | 接地 | `esp32s3_wroom1_pin.txt` L74–L88 | 一致 | A |
| 41 GND(EPAD) | GND | 裸露熱焊墊接底板地 | `esp32s3_wroom1_full.txt` L6857–L6860 | 一致（焊膏量與散熱鋪銅屬 G3） | A |

**結論：41 支全部對得上，無錯位。** 另經 `g2_u1_module_pin_check_v0.1_20261223.md` §3（L77–L79）以 Figure 3-1 腳位圖交叉驗證，與 Table 3-1 一致。

### §5.2 U3 TPS63020DSJR（15 腳）

依據：`01_research/drafts/tps63020_ds.txt`（TI **SLVS916I**，JULY 2010 – REVISED OCTOBER 2019）；完整對照表見 `g2_u3_datasheet_pin_check_v0.1_20261223.md` §2（L70–L151）。

| 腳 | 本板接法 | datasheet 建議 | 依據 | 判定 | Tier |
|---|---|---|---|---|---|
| 1 VINA | VBAT | "Supply voltage for control stage"；VINA↔GND 加 0.1 µF 旁路 | `tps63020_ds.txt` L254、L878–L881 | 一致 | A |
| 2 GND | GND | 控制／邏輯地 | L246、L442–L445 | 一致 | A |
| 3 FB | FB（R1 1 MΩ／R2 180 kΩ） | 可調壓版必須接分壓，VFB 500 mV，R2≥200 kΩ；Table 3：3.3 V → 1 MΩ／180 kΩ | L244、L342、L884–L898 | 一致（依 Table 3 官方組合；R2 措辭疑義記於 §10） | A |
| 4 VOUT | SYS_3V3 | 轉換器輸出 | L255 | 一致 | A |
| 5 VOUT | SYS_3V3 | 同上 | L255 | 一致 | A |
| 6 L2 | IND_L2（L1-2 端） | "Connection for inductor"；1.5 µH 接於 L1 腳與 L2 腳之間 | L248、L52–L60、L726–L752 | 一致（D-028 一致） | A |
| 7 L2 | IND_L2 | 同上 | L248 | 一致 | A |
| 8 L1 | IND_L1（L1-1 端） | "Connection for inductor" | L247、L726–L752 | 一致 | A |
| 9 L1 | IND_L1 | 同上 | L247 | 一致 | A |
| 10 VIN | VBAT | 功率級供電 | L253、L870–L876 | 一致 | A |
| 11 VIN | VBAT | 同上 | L253 | 一致 | A |
| 12 EN | VBAT | "Enable input (1 enabled, 0 disabled), **must not be left open**" | L243、L366–L368、L548 | 一致（不懸空；VBAT 3.0–4.2 V 遠高於 VIH 1.2 V） | A |
| 13 PS/SYNC | GND | "Enable/disable power save mode (1 disabled, 0 enabled), **must not be left open**" | L251–L252、L665–L666、L679 | **接法合法（低＝power-save）；datasheet Figure 7 未指定此腳接法 → 本設計之選擇，列 §10 待裁示** | A／X |
| 14 PG | nc | "open-drain, **can be left open**" | L249、L561–L564 | 一致 | A |
| 15 PGND ＋ EP | GND | 熱焊墊接 PGND；兩地僅於 PCB 單點連接 | L250–L258、L442–L445 | 一致（單點連接屬 G3） | A |

**電感 L1**：1.5 µH 符合 L787–L790（≥1 µH，推薦 1 µH 或 1.5 µH）與 Table 1 L770。**電感飽和電流／DCR 未查原廠 datasheet → §10 未驗證**。

### §5.3 U4 MAX17048G+T10（9 腳，8-Lead TDFN-EP）

依據：`01_research/drafts/MAX17048_datasheet.txt`（Maxim/ADI 19-6171 Rev 7）；完整對照表見 `g2_u4_datasheet_pin_check_v0.1_20261223.md` §2（L29–L41）。

| 腳 | 本板接法 | datasheet 建議 | 依據 | 判定 | Tier |
|---|---|---|---|---|---|
| 1 CTG | GND | "Connect to Ground" | `MAX17048_datasheet.txt` L417 | 一致 | A |
| 2 CELL | nc | "MAX17048: **Not internally connected**" | L419–L420、L111–L113、L677–L681 | 一致（可 nc；量測在 VDD–GND 間） | A |
| 3 VDD | VBAT_RAW | "Power-Supply Input. Bypass with 0.1 µF to GND"；"Voltage sense input, connect to positive battery terminal" | L421–L423、L975 | 一致（1S pack-side；量測 PACK+ 側） | A |
| 4 GND | GND | "Connect to negative battery terminal" | L424 | 一致 | A |
| 5 ALRT | ALRT（R5 10 kΩ 上拉 → U1-7） | "Open-Drain, Active-Low Alert Output"；系統必須提供 pullup | L425–L427、L909–L910 | 一致 | A |
| 6 QSTRT | GND | "Connect to GND if not used"；Table 3 1S pack-side → QSTRT 接 GND | L428、L975 | 一致 | A |
| 7 SCL | I2C_SCL | I²C Clock Input（內建弱下拉 IPD） | L429、L123–L125 | 一致 | A |
| 8 SDA | I2C_SDA | Open-Drain I²C Data I/O（內建弱下拉 IPD） | L430–L432 | 一致 | A |
| 9 EP | GND | "Exposed Pad. Connect to GND" | L433 | 一致 | A |

**ALRT 上拉結論**：開漏低電有效 → 10 kΩ 上拉至 SYS_3V3 正確（邏輯高 3.3 V < 5.5 V 絕對最大額，L73）。**R5／R6／R7 阻值為 G1 設計提案（Tier C），非原廠規範值。**

### §5.4 U2 MCP73831T-2ATI/OT（5 腳，SOT-23-5）

依據：`01_research/drafts/mcp73831_ds_adafruit.txt`（Microchip **DS21984A**）；完整對照表見 `g2_u2_j4_datasheet_pin_check_v0.1_20261223.md` §1.2（L20–L28）。

| 腳 | 符號腳名 | 本板接法 | datasheet 建議 | 依據 | 判定 | Tier |
|---|---|---|---|---|---|---|
| 1 | STAT | CHG_STAT | STATUS（Charge Status Output） | DS21984A 第 1 頁 pinout、第 12 頁 Figure 6-1 | 一致 | A |
| 2 | VSS | GND | Battery Management 0 V Reference | 同上 | 一致 | A |
| 3 | VBAT | VBAT | Battery Charge Control Output（接電池正極） | 同上 | 一致 | A |
| 4 | VDD | USB_VBUS | Battery Management Input Supply | 同上 | 一致 | A |
| 5 | PROG | CHG_PROG（R16 2.2 kΩ → GND） | "IREG = 1000V/RPROG"；RPROG 範圍 2–20 kΩ | 同上 §5.1.2 | 一致（2.2 kΩ → 454.5 mA ≤ 500 mA 上限；接近 2 kΩ 下限，記於 §10） | A／C |

**VOUT/VBAT 旁路**：DS21984A §3.1 要求 VDD 至少 4.7 µF → C22 為 4.7 µF ✔；§3.2 要求 VBAT 至少 4.7 µF → Z1 之 C10／C11／C14（10 µF）✔。
**STAT 性質**：三態推挽輸出（ISOURCE max 35 mA、VOH＝VDD−0.4～VDD−1 V），非開漏 → R15 上拉非電氣必需但安全（Hi-Z 時定義電位）。

### §5.5 J4 USB616FC-C2014208（16 pin，USB-C 母座）

依據：`g2_u2_j4_datasheet_pin_check_v0.1_20261223.md` §2（L94–L128）。

| 符號腳 | 本板接法 | USB Type-C 標準接腳 | 判定 | Tier |
|---|---|---|---|---|
| A1B12 / B1A12 | GND | GND（A1、B12、A12、B1） | 正確 | A |
| A4B9 / B4A9 | USB_VBUS | VBUS（A4、A9、B4、B9） | 正確 | A |
| A5 | USB_CC1 | CC1 | 正確 | A |
| B5 | USB_CC2 | CC2 | 正確 | A |
| A6 / B6 | USB_DP（兩腳並接） | DP1／DP2（D+） | 正確（USB 2.0 單一匯流排需並接） | A |
| A7 / B7 | USB_DM（兩腳並接） | DN1／DN2（D−） | 正確 | A |
| A8 / B8 | nc | SBU1／SBU2（本裝置不使用） | 正確 | A |
| 13 / 14 / 15 / 16 | GND | 外殼／接地焊盤 | 正確 | A |
| R13／R14 | 5.1 kΩ → GND | sink 端需 Rd＝5.1 kΩ 下拉（±5 %） | 正確 | **C**（USB-IF 規格原文未取得；5.1 kΩ 為通用慣例值） |

**原廠接腳定義文件未取得**（元件庫 Datasheet 欄位為空）→ **未驗證（X）**，見 §10。

### §5.6 J1／J6 跨板連接器 與 J3 microSD 卡座 與 J2 掃碼介面

| 元件 | 對照對象 | 判定 | 依據 | Tier |
|---|---|---|---|---|
| J6（20 腳 2×10P） | Waveshare ESP32-S3-Touch-LCD-2.8 整板之對外接腳定義 | **未驗證**：整板 datasheet／接腳表未取得（G2-4），腳數與訊號方向待確認 | `g1_circuit_architecture_v0.1_20261221.md` §5、`g2_z7_j1_bridge_report_v0.1_20261223.md` | X |
| J3（10 腳 microSD） | microSD 標準接腳 | **未驗證（推定）**：C2680620 原廠 datasheet 取用回 Access Denied；10 腳對應係依 EasyEDA 官方符號腳名與 microSD 標準接腳之推定 | `g2_readback_all_pins_z5_v0.1_20261223.md` L112–L113 | X |
| J2（12P 排針座） | QL3301L 實體腳序 | **未驗證**：QL3301L 原廠手冊未取得（G2-1） | `g2_z4_scan_report_v0.1_20261223.md` §7 第 1 項 | X |

### §5.7 被動元件之數值與 datasheet 依據

| ref | 值 | datasheet／元件庫依據 | Tier |
|---|---|---|---|
| R1／R2 | 1 MΩ／180 kΩ | TI SLVS916I Table 3（L896–L898）3.3 V → 1 MΩ／180 kΩ | A |
| L1 | 1.5 µH | TI SLVS916I L787–L790、Table 1 L770 | A（電氣額定未驗證） |
| C12／C13／C24 | 22 µF ×**3** | TI 建議 3×22 µF（L860–L865）→ **已補第 3 顆（C24，D-031）** | A |
| C10／C11／C14 | 10 µF ×3 | TI L870–L876（建議 10 µF，置 VIN／PGND 近端） | A |
| C15/C16/C18/C19/C20/C21 | 0.1 µF ×6 | TI L878–L881（VINA↔GND 需 0.1 µF）→ **VINA 側未配置**，依 **D-030**（2026-12-24 裁示）維持現狀、不補料 | A／X（裁示已接受） |
| C17 | 0.1 µF | MAX17048 L421–L423（VDD bypass 0.1 µF） | A |
| C22 | 4.7 µF | DS21984A §3.1（VDD 最小 4.7 µF） | A |
| C23 | 10 µF | 通用去耦 | C |
| R5 | 10 kΩ | MAX17048 L909–L910（ALRT 需 pullup）；阻值為 G1 提案 | C |
| R6／R7 | 2.2 kΩ | G1 §4.3 提案；G1 §3 表列 SDA 1.5 mA／SCL 1.5 mA | C |
| R8 | 1 kΩ | TRIG 串聯阻值（G1 §7.1 基準） | C |
| R9／R10 | 10 kΩ ×2 | **分壓比未定義**（D-003 探針未完成）→ 預留暫定值 | C／X |
| R11／R12 | 10 kΩ ×2 | SD 匯流排上拉，無原廠計算依據 | C |
| R13／R14 | 5.1 kΩ | USB-C sink Rd 慣例值（規格原文未取得） | C |
| R15 | 10 kΩ | CHG_STAT 上拉（STAT 為推挽，非必需） | C |
| R16 | 2.2 kΩ | DS21984A §5.1.2（IREG = 1000/RPROG → 454.5 mA） | A／C |

---

## §6 ERC 逐條判讀

### §6.1 ERC 實際執行證據

- **API**：`eda.sch_Drc.check(false,false,true)`（清單）＋ `eda.sch_Drc.check(false,false,false)`（pass 旗標），經 MCP `easyeda_pro_call`（`path="invoke"`、`input.session`＝`bca739a5-d0cc-44d1-9f58-f062f46ac297`）。
- **執行時點**：**2026-12-24 第 19 棒，補料後重畫三頁之後重跑（本棒實測）**。下列數值對應的是**補料後**之 45 顆元件／207 支腳／172 接腳／35 nc 狀態。
- **原文（專案級）**：

```json
{ "ercTotal": 41, "erc_error_count": 0, "erc_warn_count": 41, "shorted": 0,
  "byRule": { "OBJECTOUTSIDESHEET": 41 }, "ercPass": true, "scope": "project-level" }
```

- **同欄位之各頁 `.result.json` 佐證**：**本棒重畫之三頁**（Z1 `g2_z1_power_spec_v0.4_20261224.result.json` 末段、Z2 `g2_z2_mcu_spec_v0.3_20261224.result.json` 末段、Z6 `g2_z6_usbc_charge_spec_v0.3_20261224.result.json` 末段）均已補入 `erc`（scope＝project-level／ercTotal 41／ercRules `["warn:OBJECTOUTSIDESHEET"]`／erc_error_count 0／erc_warn_count 41／shorted 0／bySheet_for_this_page 0）與 `ercPass`＝true，以及 `readback` 指向本棒三份讀回檔。**未重畫之五頁**（Z3 L79–L88、Z4 L73–L82、Z5 L62–L71、Z7 L54–L63、P1 L32–L47）載的仍是**前棒（重畫前）之專案級實測值 144**；該值因 Z1／Z2 重畫而過期（重跑 `sch_Drc.check` 一次即回全專案結果，不存在「只測某頁」之參數，故重跑結果同為 41），Z3／Z4 之頁別筆數 21／15 於本棒實測仍為 21／15，未受影響。
- **重要限定**：`sch_Drc.check` 回傳的是**整個專案**層級的檢查結果，**不是頁級 API**；下列 bySheet 分布係依 `primitives[].sheet` 欄位切分，非 EasyEDA 提供的頁級結果。
- **計畫 V5 之對應說明（頁級欄位不適用之依據）**：計畫 V5 原文要求「每頁 ERC **實際執行過**：有對應 `result.json` 且含 `erc`／`ercPass`／`problems` 欄位」。本關 8 頁之 `.result.json` **全部存在**，全部含 `problems` 欄位（8 頁皆為 `[]`）、含 `ok`／`persist`／`consistent`／`bom`／`polarity` 欄位；`erc`／`ercPass` 欄位已補入全部 8 頁。
  - **適用性判定**：EasyEDA Pro 之 `sch_Drc.check` **不提供頁級檢查 API**（可經 MCP `easyeda_pro_call` 之 API 清單確認，無任何「僅檢查某一 pageUuid」之參數），「每頁各自量測」在工具層**不可得**；故以「一次專案級實測 ＋ 依 `primitives[].sheet` 切分頁別歸屬 ＋ 各頁 result.json 補記同值並標明 scope」之方式滿足 V5 之實質要求（ERC 確實執行過、有原始欄位與判讀、逐條判讀後未處理項為 0），而非以未執行宣稱通過。
  - **各頁頁別筆數（`bySheet_for_this_page`，本棒實測）**：Z1_Power **0**、Z2_MCU **0**、Z3_I2C_Gauge 21、Z4_Scan 15、Z5_SD 0、Z6_USBC_Charge 0、Z7_J1_Bridge 0、P1 5；合計 **41**，與專案級總數 41 一致。
- **本棒與前棒數值差異（誠實記錄）**：前棒（第 18 棒）專案級 `ercTotal` ＝ 144；本棒重畫三頁後為 **41**。差額 103 筆來自 Z1（59→0）、Z2（44→0）兩頁重畫後元件與網路旗標已移入圖框內，`OBJECTOUTSIDESHEET` 相應減少。**屬版面改善，非接線變動；error 級兩次皆為 0、shorted 皆為 0。**

### §6.2 逐條判讀（全部 41 筆，規則僅一種）

| 規則 | 級別 | 筆數 | 涉及物件（bySheet 切分，本棒實測） | 處理方式 | 殘餘 |
|---|---|---|---|---|---|
| `OBJECTOUTSIDESHEET` | warn | **41**（error 0） | **Z3_I2C_Gauge（21）**：元件名 C17、R5、R6、R7、U4（5 個）＋ 網路名 SYS_3V3、GND×5、`$3N1`、VBAT_RAW、ALRT、I2C_SCL、I2C_SDA、`$3N9`～`$3N13`（16 個）<br>**Z4_Scan（15）**：元件名 R9、R10、R8、J2（4 個）＋ 網路名 SYS_3V3、GND×2、SCAN_TX、SCAN_TRIG、SCAN_TX_DIV、`$4N5`、SCAN_TX_ESP、SCAN_TRIG_ESP、`$4N8`、`$4N9`（11 個）<br>**P1（5）**：網路名 VBAT_RAW、USB_VBUS、SYS_3V3、VBAT、GND | **列為已接受（未修正）**，理由見下方 | **0 筆未處理** |

**處理理由（逐條適用）**：

1. **`OBJECTOUTSIDESHEET` 的性質**：該規則只報「元件或網路圖元落在 sheet 圖框之外」，屬**版面座標**問題，**不是接線錯誤**。同一元件的接線關係已在 §3 與交付物 2 §1 逐腳驗證正確（45 顆元件 207 支腳全部讀回，與網表 v0.4 一致，三頁 `diff_count`＝0）。
2. **為何本關不修**：修正此警告需重排各頁元件座標（超出圖框之元件移入框內，或放大圖框），會改動 8 頁的頁面版面與所有元件座標；而**接線正確性與之無關**。且重排屬版面工作，**本關為原理圖正確性關卡**，圖框設定與版面美觀非 G2 驗收項。
3. **本關已做的替代驗證**：不以「ERC 全綠」宣稱通過，而是以**逐腳讀回比對**（172 支已接腳全部一致、35 支 nc 全部一致）＋**三項網表自檢皆 0** ＋**`GLOBALNETSHORTED` = 0** 作為接法正確性之實質證據。ERC 之 error 級筆數亦為 **0**，`ercPass`＝**true**。
4. **Z1_Power／Z2_MCU 本棒重畫後已由 59／44 筆降為 0／0 筆**，佐證本警告**純屬座標**而非接線；Z5_SD／Z6_USBC_Charge／Z7_J1_Bridge 三頁自始為 0 筆。
5. **殘餘未處理項＝0**（全部 41 筆已逐條歸類並說明理由，符合計畫 §3.1 §6「判讀後殘餘數量（期望 0 未處理）」之要求）。

### §6.3 歷史數值差異（誠實記錄）

Z5／Z6 兩份分頁讀回檔記錄的當時值為 `ercCount`＝**147**、規則含 `OBJECTOUTSIDESHEET` ＋ `SHOWDANDHANDLING`（10 筆）（`g2_readback_all_pins_z5_v0.1_20261223.md` L62、L70–L73；`g2_readback_all_pins_z6_v0.1_20261223.md` L106、L114–L117）。第 18 棒實測為 **144** 筆、僅 `OBJECTOUTSIDESHEET`；**本棒（第 19 棒）重畫三頁後實測為 41 筆、僅 `OBJECTOUTSIDESHEET`**。**本文件採用本棒實測值 41 為準**；歷史數值 144／147 保留於各 `.result.json` 與分頁讀回檔，未刪改。

### §6.4 ERC 檢查清單（G2-11 之對應，自檢逐項）

| # | 檢查項 | 方法 | 結果 |
|---|---|---|---|
| 1 | 未接腳（nc）允許標記 | 讀回 35 支空字串 ↔ 網表 nc 33 筆 ＋ D-033 未宣告之 J5-3／J5-4 | ✔ 一致（見 §4.2） |
| 2 | 電源腳完整性 | U3-2／U3-13／U3-15=GND、U3-4/5=SYS_3V3；U1-1/40/41=GND、U1-2=SYS_3V3；U4-1/4/9=GND；U2-2=GND | ✔ |
| 3 | I²C 上拉唯一性 | 全專案搜尋 `2.2 kΩ` 上拉：僅 R6（SDA）、R7（SCL）兩顆，皆置 Z3_I2C_Gauge 頁 | ✔ 唯一一組 |
| 4 | SD_MMC 腳位對應 | CLK 14／CMD 17／D0 16／D3 21 → U1-22／U1-10／U1-9／U1-23 | ✔ |
| 5 | strapping 腳外部電路限制 | IO0（U1-27）僅接 R3 10 kΩ 上拉與 SW2；IO3（U1-15）、IO46（U1-16）nc；IO45（U1-26）僅接 PANEL_MOSI，**無任何外部上下拉** | ✔ |
| 6 | 網路互短 | `GLOBALNETSHORTED` = 0 | ✔ |
| 7 | 一腳多網路／單點網路／NC∩已接腳 | §4.2 | ✔ 皆 0 |
| 8 | **USB D+/D− 之 ESD 陣列未造成接地短路**（D-035 補料後特有檢查） | 讀回 `D1-1`＝USB_DM、`D1-2`＝USB_DP、`D1-3`＝GND；USB_DM 網路 4 腳、USB_DP 網路 4 腳，兩網路皆**不含 GND** | ✔（v0.3 網表之 D1-2=GND 錯誤已作廢） |

---

## §7 電源與接地完整性

### §7.1 SYS_3V3 分支表

| # | 支路 | 來源 | 標稱電壓 | 最大電流 | 估算方式 | Tier |
|---|---|---|---|---|---|---|
| 1 | **SYS_3V3 主母線** | TPS63020（VBAT →） | 3.3 V | **857.0 mA（情境）／927.0 mA（保守）**（WiFi TX 取保守包絡 500 mA） | G1 §2 負載加總 | C |
| 2 | 面板邏輯（ST7789／240×320） | SYS_3V3（經 J6） | 3.3 V | 未單列（併入背光列保守值） | 韌體既有量測未取得 | X |
| 3 | 面板背光 | SYS_3V3（經 J6，背光 PWM 由 U1-5 驅動） | 3.3 V | 80 mA（情境）／150 mA（保守） | 假設值 | C（未驗證） |
| 4 | QL3301L 掃碼模組 | SYS_3V3 | 3.3 V | 174 mA | 規格書標稱值 | C（**未驗證，待 D-003 探針**） |
| 5 | microSD 卡 | SYS_3V3 | 3.3 V | 100 mA | 規格書標稱值 | C（未驗證） |
| 6 | ESP32-S3（含 WiFi TX 峰值） | SYS_3V3 | 3.3 V | 500 mA（保守假設）／對照 Tier B 340 mA | 假設值 vs Espressif v2.2 §5.6.1 Table 5-7 | C／B（**G2-12 未完成**） |
| 7 | 電量計 IC | 電池正極（VBAT_RAW）／SYS_3V3 | VBAT | 0.003 mA（3 µA） | 元件庫 C2682616 Iq ＝ 3 µA；原廠標題「3 µA Fuel Gauge」 | A |
| 8 | I²C 上拉支路 | SYS_3V3 | 3.3 V | 約 3.0 mA（SDA 1.5 ＋ SCL 1.5） | 3.3 V／2.2 kΩ ×2 | C |
| 9 | 充電 IC 與 USB 輸入 | USB-C 5 V | 5 V | 454.5 mA | IREG ＝ 1000／Rs | A＋C |
| 10 | 跨板連接器 J6 | SYS_3V3 | 3.3 V | 隨所接功能 | 依所接支路合計 | C／X |

**裕度**：SYS_3V3 峰值 857.0／927.0 mA，對 TPS63020 Boost 2 A（DSJT）／3 A（DSJR）裕度 1.1430／1.0730 A；對 ISW 3.5 A min 裕度 2.5730／2.6430 A。**不確定度集中於掃碼電流、背光電流、WiFi TX 取值三項。**

### §7.2 去耦電容分佈

| 位置／IC | 電容 | 值／封裝 | 依據 | 判定 |
|---|---|---|---|---|
| U3 TPS63020 輸入 | C10、C11、C14 | 10 µF ×3，0805 | TI L870–L876（建議 10 µF，置 VIN／PGND 近端） | ✔ 數量優於下限 |
| U3 TPS63020 輸出 | C12、C13、**C24** | 22 µF ×**3**，0805 | TI L860–L865（建議 3×22 µF） | ✔ **已補第 3 顆並實體重畫落地（D-031，2026-12-24 裁示）；本棒讀回實測 C12-1／C13-1／C24-1＝GND、C12-2／C13-2／C24-2＝SYS_3V3** |
| U3 TPS63020 高頻 | C15、C16、C18、C19、C20、C21 | 0.1 µF ×6，0603 | TI L878–L881（VINA↔GND 需 0.1 µF ≤0.22 µF） | ⚠ **VINA 側未配置**；依 **D-030**（2026-12-24 裁示）**維持現狀、不補料**，PM 疑慮（控制迴路供電雜音）另開待辦交回 RD |
| U1 ESP32-S3 | C23 | 10 µF，0805 | 通用去耦 | ✔ |
| U4 MAX17048 | C17 | 0.1 µF，0603 | MAX17048 L421–L423（VDD bypass 0.1 µF） | ✔ 近端旁路 |
| U2 MCP73831 VDD | C22 | 4.7 µF，0805 | DS21984A §3.1（最小 4.7 µF） | ✔ |
| U2 MCP73831 VBAT | C10／C11／C14（Z1 頁） | 10 µF ×3 | DS21984A §3.2（最小 4.7 µF） | ✔（不重複放置） |

### §7.3 接地完整性

- **GND 網路**：讀回共 **47 支腳**接入 GND（全專案最粗網路），含 U1-1／U1-40／U1-41（EPAD）、U3-2／U3-13／U3-15（PGND）、U4-1／U4-4／U4-9（EP）、U2-2、J5-2、J3-6／J3-10、J4-A1B12／B1A12／13–16、**D1-3（ESD 陣列接地端）**、J6-2／13／14 及所有被動元件接地端。
- **單點接地**：TI 要求 GND 與 PGND 在 PCB 上僅於一點連接（L442–L445）→ **原理圖層面兩者同一網路 ✔；PCB 單點連接屬 G3（pcb-agent）職責，本關未驗證**。
- **電源鏈閉環**：P1 頁讀回（`g2_readback_all_pins_p1_v0.1_20261223.md` §7）確認 VBAT_RAW →（SW1）→ VBAT →（U3）→ SYS_3V3 閉環，且 USB_VBUS →（U2）→ VBAT 支線存在；**未新增／改名／刪除任何網路**。

### §7.4 I²C 上拉唯一性確認

> **全板 I²C 上拉只有一組（2.2 kΩ ×2：R6 拉 SDA、R7 拉 SCL，0603 ±1 %，置自研板側 Z3_I2C_Gauge 頁）。全專案 45 顆元件中僅此兩顆為 I²C 上拉用途，未在任何其他頁重複設置上拉電阻；跨板接腳 J6-9（J6-10）通往 Waveshare 整板，本板側不另設上拉。**

佐證：EasyEDA 讀回中 `I2C_SDA` 網路腳數＝4（U1-19、R6-2、J6-9、U4-8）、`I2C_SCL` 網路腳數＝4（U1-18、R7-2、J6-10、U4-7）；全專案電阻清單中阻值 2.2 kΩ 者共 **3 顆**：R6、R7（I²C 上拉）與 R16（USB-C 充電 Rs，非 I²C）。→ **唯一一組 ✔**（符合 D-014）。

---

## §8 特殊接法落實

| # | 特殊接法 | 本板實作（讀回實證） | 依據 | 判定 |
|---|---|---|---|---|
| 1 | **IO35／36／37 ＝ nc**（Octal PSRAM 佔用） | U1-28／U1-29／U1-30 讀回皆為空字串 | `esp32s3_wroom1_pin.txt` L94–L99（註腳 b） | ✔ |
| 2 | **IO47／48 ＝ nc** | U1-24／U1-25 讀回皆為空字串 | 同上；註腳 c 僅 R16V 適用，本型號為 Quad flash | ✔（保留未用，非不可用） |
| 3 | **IO45 不加任何外部上拉／下拉** | U1-26 只接 PANEL_MOSI；全專案無任何電阻接於 PANEL_MOSI 與地或電源之間 | `esp32s3_wroom1_pin.txt` L116–L129（strapping: VDD_SPI voltage） | ✔ |
| 4 | **reset 取樣瞬間不由外部主動驅動 IO45** | 原理圖層面 PANEL_MOSI 由 J6 通往 Waveshare 整板之面板控制器，本板未提供任何主動驅動 IO45 之電路 | 同上；G1 §7.3 | ✔（原理圖層面成立；韌體開機初期須保持面板 CS／DC／RST 靜態，屬韌體責任） |
| 5 | **IO0（BOOT）strapping 安排** | U1-27 接 BOOT；R3 10 kΩ 上拉至 SYS_3V3；SW2 拉低至 GND | `esp32s3_wroom1_pin.txt` L116–L129、L143–L147、L226–L246 | ✔（開機＝SPI Boot；按住 SW2＝Joint Download Boot；**未改變 strapping 位準**） |
| 6 | **IO3／IO46 ＝ nc** | U1-15、U1-16 讀回皆為空字串 | `esp32s3_wroom1_pin.txt` L116–L129 | ✔ |
| 7 | **EN 不懸空** | U1-3＝EN_MCU；R4 10 kΩ 上拉；SW3 拉低 | `esp32s3_wroom1_pin10.txt` L244–L252（"Do not leave the EN pin floating"） | ✔ |
| 8 | **EPAD 接 GND** | U1-41 ＝ GND；U4-9 ＝ GND；U3-15（PGND ＋ EP）＝ GND | `esp32s3_wroom1_full.txt` L6857–L6860；`MAX17048_datasheet.txt` L433；`tps63020_ds.txt` L250–L258 | ✔ |
| 9 | **IO8 釋出**（舊 BAT_ADC 路徑已廢） | U1-12 讀回為空字串（nc） | D-013（改採獨立電量計 IC）；G1 §7.1 | ✔ |
| 10 | **U3 單電感接法** | U3-6/7＝U3-8/9 之間僅 L1 一顆電感；無 L2 元件 | D-028；`tps63020_ds.txt` L52–L60、L726–L752 | ✔ |
| 11 | **U3 EN 不懸空** | U3-12 ＝ VBAT | `tps63020_ds.txt` L243 | ✔ |
| 12 | **U3 PG 可懸空** | U3-14 讀回為空字串 | `tps63020_ds.txt` L249、L561–L564 | ✔ |
| 13 | **U4 ALRT 開漏需上拉** | R5 10 kΩ 上拉至 SYS_3V3；ALRT 接 U1-7 | `MAX17048_datasheet.txt` L425–L427、L909–L910 | ✔ |
| 14 | **U4 CELL 可 nc** | U4-2 讀回為空字串 | `MAX17048_datasheet.txt` L419–L420 | ✔ |
| 15 | **USB-C 為 sink，CC 需 Rd 下拉** | R13／R14 5.1 kΩ → GND | USB Type-C 通則 | ✔（規格原文未取得 → Tier C） |
| 16 | **SW2／SW3 為單端按鍵** | SW2-1=BOOT／SW2-2=GND；SW3-1=EN_MCU／SW3-2=GND | 韌體／開關庫規格 | ✔ |
| 17 | **USB D+/D− 之 ESD 保護（D-035 新增）** | D1（TPD2E2U06DCKR，C1855726，SC-70-3）並接於 USB_DM／GND／USB_DP，**不改變既有 USB_DP／USB_DM 網路名稱**；TI TPD2E2U06 為雙通道雙向（bidirectional）低電容 ESD 保護陣列 | TI TPD2E2U06 datasheet（元件庫參數 2026-12-20 存證：`projects/esp32s3-barcode-scanner/logs/verify/qa/raw_rd/q47.json`）；D-035 | ✔ **已落地並實體驗證**：本棒 Z6 重畫後讀回 `D1-1`＝USB_DM、`D1-2`＝USB_DP、`D1-3`＝GND（符號腳號經實查 C1855726 確認：1=IO1／2=IO2／3=GND）；USB_DM／USB_DP 各 4 腳，**未接地短路** |
| 18 | **CHG_STAT 已指派至 U1-8(IO15)（D-036）** | U1-8 由 nc 改接 CHG_STAT；來源為 U2-1（STATUS 推挽三態輸出），R15 10 kΩ 上拉至 SYS_3V3；IO15 為一般 GPIO、非 strapping，無額外腳位限制 | `esp32s3_wroom1_pin.txt` L1–L99（IO15 一般 GPIO）；DS21984A 第 1 頁 pinout；D-036 | ✔ **已落地並實體驗證**：本棒 Z2 重畫後讀回 `U1-8`＝`CHG_STAT`，CHG_STAT 網路腳數 2→3 |
| 19 | **U3 輸出電容 3×22 µF（D-031）** | C12、C13、C24 均為 C19704（22 µF 0805），接 SYS_3V3–GND | TI SLVS916I L860–L865（建議 3×22 µF）；D-031 | ✔ **已落地並實體驗證**：本棒 Z1 重畫後讀回 `C24-1`＝GND、`C24-2`＝SYS_3V3，Z1 頁共 18 顆元件 |

---

## §9 被動元件與 footprint

### §9.1 被動元件逐顆（值／封裝／用途／依據）

| ref | 值 | 封裝 | 用途 | 依據 | Tier |
|---|---|---|---|---|---|
| R1 | 1 MΩ | 0603 | FB 分壓高側 | TI SLVS916I Table 3（L896–L898） | A |
| R2 | 180 kΩ | 0603 | FB 分壓低側 | 同上 | A |
| R3 | 10 kΩ | 0603 | BOOT 上拉 | Espressif strapping 說明 | C |
| R4 | 10 kΩ | 0603 | EN 上拉 | Espressif L244–L252 | C |
| R5 | 10 kΩ | 0603 | ALRT 上拉 | MAX17048 L909–L910 | C |
| R6 | 2.2 kΩ | 0603 | I²C SDA 上拉 | G1 §4.3 | C |
| R7 | 2.2 kΩ | 0603 | I²C SCL 上拉 | G1 §4.3 | C |
| R8 | 1 kΩ | 0603 | 掃碼 TRIG 串聯 | G1 §7.1 基準 | C |
| R9 | 10 kΩ | 0603 | TX 分壓高側（預留暫定值） | D-003 探針未完成 | C／X |
| R10 | 10 kΩ | 0603 | TX 分壓低側（預留暫定值） | 同上 | C／X |
| R11 | 10 kΩ | 0603 | SD_D3 上拉 | 無原廠依據 | C |
| R12 | 10 kΩ | 0603 | SD_DET 上拉 | 無原廠依據 | C |
| R13 | 5.1 kΩ | 0603 | USB-C CC1 Rd | USB Type-C 通則（原文未取得） | C |
| R14 | 5.1 kΩ | 0603 | USB-C CC2 Rd | 同上 | C |
| R15 | 10 kΩ | 0603 | CHG_STAT 上拉 | DS21984A §3.3 | C |
| R16 | 2.2 kΩ | 0603 | 充電 Rs → 454.5 mA | DS21984A §5.1.2 | A／C |
| C10、C11、C14 | 10 µF | **0805** | U3 輸入電容 | TI L870–L876 | A |
| C12、C13、C24 | 22 µF | **0805** | U3 輸出電容 | TI L860–L865（建議 3 顆，**現 3 顆**，D-031） | A |
| C15、C16、C18、C19、C20、C21 | 0.1 µF | 0603 | 高頻去耦 | TI L878–L881 | A |
| C17 | 0.1 µF | 0603 | U4 VDD 旁路 | MAX17048 L421–L423 | A |
| C22 | 4.7 µF | **0805** | USB_VBUS 旁路 | DS21984A §3.1 | A |
| C23 | 10 µF | **0805** | 3V3 去耦 | 通用 | C |

**D-016 符合性**：全部被動元件為 0603；**電源電容為 0805**（C10、C11、C14、C12、C13、C24、C22、C23）→ **符合 D-016（全案 0603、電源電容允許 0805）**。

### §9.2 Footprint 取得狀態（EasyEDA 讀回實測之 `Supplier Footprint`／`Footprint`）

| 元件 | 料號 | Footprint | 狀態 |
|---|---|---|---|
| U3 TPS63020DSJR | C15483 | `VSON-14-EP(3x4)` | ✔ 已取得；**D-025 已核准為 D-017 之封裝例外** |
| U4 MAX17048G+T10 | C2682616 | `DFN-8-EP(2x2)` | ✔ 已取得；**D-024 定案 8-Lead TDFN-EP（2.0×2.0×0.75 mm、腳距 0.5 mm），為 D-017 例外** |
| U2 MCP73831T-2ATI/OT | C14879 | `SOT-23-5` | ✔ 已取得；符合 D-017（手焊友善） |
| U1 ESP32-S3-WROOM-1-N16R8 | C2913202 | `SMD,25.5x18mm` | ✔ 已取得（模組本身，非裸晶） |
| L1 SWPA4030S1R5MT | C316358 | `SMD,4x4mm` | ✔ 已取得 |
| J4 USB-C 母座 | C7469031 | `USB-SMD_16Pin` | ✔ 已取得；原廠 datasheet **未取得**（庫欄位空） |
| J3 microSD 卡座 | C2680620 | `SMD` | ⚠ 已取得但**庫參數無腳數／腳位定義**，原廠 datasheet Access Denied → 10 腳對應為推定 |
| J6 跨板連接器 | C7497835 | `TH-2X10P,P=2.54mm` | ✔ 已取得；**腳數與訊號方向待 G2-4 確認** |
| J2 掃碼介面排針 | C55020531 | `插件,P=2.54mm` | ✔ 已取得（2.54 mm 單排 12P 直插母座）；最終型式待選定 |
| J5 電池連接器 | C2842697 | `SMD-2_8.65X10.0X2.0P` | ✔ 已取得 |
| SW1 主開關 | C55200589 | `SMD-4P,4.2x3.4mm` | ✔ 已取得 |
| SW2、SW3 按鍵 | C49234125 | `SMD,6x3.5mm` | ✔ 已取得 |
| 電阻 R1–R16 | 全部 | `0603` | ✔ 一致 |
| 電容 C15–C21、C17 | 全部 | `0603` | ✔ 一致 |
| 電源電容 C10–C14、C22、C23 | 全部 | `0805` | ✔ 一致 |
| **D1（TPD2E2U06DCKR，D-035 新增）** | C1855726 | `SC-70-3`（TI 標準包裝） | ⚠ **部分驗證**：D1 之 **符號腳號已實查並經本棒實體讀回證實**（1=IO1／2=IO2／3=GND，讀回 `D1-1`＝USB_DM、`D1-2`＝USB_DP、`D1-3`＝GND）；EasyEDA 庫之 `Supplier Footprint`／`Footprint` 欄位**本棒未重查**（前棒螢幕鎖定期間不可用）→ 封裝欄留 SC-70-3 為元件庫存證值，欄位來源待補 |

**D-017 符合性**：IC 封裝僅 U3（VSON-14-EP，D-025 核准）與 U4（TDFN-8-EP，D-024 定案）為例外；U2 SOT-23-5、連接器 J2／J5／J6 皆為手焊友善（排針／插座／SMD）→ **符合 D-017**。

---

## §10 未驗證與未解事項

### §10.1 G1 §12 移交項目（G2-1～G2-14）逐項處理結果

| # | 項目 | 本關處理結果 | 收斂關卡 | 需老闆裁示 |
|---|---|---|---|---|
| G2-1 | 取得 QL3301L 原廠手冊或完成 D-003 探針 | **未解**。QL3301L 原廠手冊未取得；D-003 三項探針（TX 閘置電位／3.3 V 下成功率與距離／3.3 V 下掃碼工作電流）本關未執行。J2 腳序與 R9／R10 分壓比維持「預留暫定值」，圖面未臆造任何 QL3301L 功能描述 | 探針（實測）／G2 收斂 | 否（D-003 已定案走探針路線） |
| G2-2 | MAX17048 電氣細節定案 | **已解（部分）**。CELL＝nc ✔、VDD 接 VBAT_RAW ✔、ALRT 開漏＋10 kΩ 上拉 ✔、ALRT **已定接 U1-7** ✔。**門檻值（ATHD 15 %／VALRT.MIN 3.50 V／VALRT.MAX 4.30 V／VRESET 2.5 V）為韌體設定，本關硬體不涉及，留韌體階段** | 韌體 | 否（門檻值留韌體） |
| G2-3 | IO45 板級約束落實 | **已解**。U1-26 僅接 PANEL_MOSI，無任何外部上下拉；已在 §8 第 3、4 項落實並記錄「韌體開機初期須保持面板 CS／DC／RST 靜態」 | G2 完成 | 否 |
| G2-4 | **Waveshare 整板 datasheet／接腳表取得** | **已裁示（2026-12-24，見 D-034）**：整板接腳表未取得，**授權 PM 依 20 腳（2×10P 2.54 mm）暫定先行**；本關 J6 之腳數、訊號方向與 I²C 上拉組歸屬依該暫定值定案，並在 §10.2 U-11 標明影響為裁示接受 | G2 收斂（需供應商文件） | 否（已裁示 D-034） |
| G2-5 | 被動元件值確認 | **部分解**。I²C 上拉 2.2 kΩ×2 ✔（唯一一組）、ALRT 10 kΩ ✔、FB 1 MΩ／180 kΩ ✔（TI Table 3）、Rs 2.2 kΩ ✔（DS21984A 公式）、去耦 0.1 µF 0603＋10 µF 0805 ✔。**未確認者**：R9／R10 分壓比（D-003）、R11／R12 10 kΩ（無依據）、R15 10 kΩ（Tier C）、背光限流電阻（**本板無背光限流電阻**，背光 PWM 供電經 J6 由 Waveshare 整板負責）、按鍵 debounce 電容（**本板無 debounce 電容**，軟體 debounce）、RSENSE（不需，已選 MAX17048） | G2／韌體 | 部分（分壓比待 D-003 探針） |
| G2-6 | footprint 取得與確認 | **已解**。U3 `VSON-14-EP(3x4)`、U4 `DFN-8-EP(2x2)`、U2 `SOT-23-5`、L1 `SMD,4x4mm`、J4 `USB-SMD_16Pin`、J3 `SMD`、J6 `TH-2X10P` 均已由 EasyEDA 讀回實測取得。**J3 之腳位定義、J6 之腳數仍待 G2-4／原廠文件** | G2 | 否（footprint 已取得） |
| G2-7 | SYS_3V3 電容電感擺位 | **已解（補料已落網表並實體重畫完成）**。Cin 3×10 µF 0805 ✔、**Cout 3×22 µF 0805 ✔（D-031 已補 C24，本棒 Z1 重畫後讀回 C24-1＝GND／C24-2＝SYS_3V3）**、0.1 µF ×6 ✔、單電感 L1 ✔。**VINA↔GND 之 0.1 µF 旁路電容依 D-030 裁示維持缺料、不補**。**實際擺位（近端距離）屬 G3 佈線，本關只能確認元件存在於同一頁** | G2 完成／G3（擺位） | 否（已裁示 D-030／D-031） |
| G2-8 | EN／BOOT 網路 | **已解**。R4 10 kΩ 上拉 EN ＋ SW3 拉低；R3 10 kΩ 上拉 BOOT ＋ SW2 拉低；**未改變 strapping 位準**。**註**：Espressif 建議之 EN RC 延遲（R 10 kΩ ＋ C 1 µF，`esp32s3_wroom1_full.txt` L6861–L6865）之 **C 未納入網表** → §10.2 U-4 | G2（可選補件） | 否（可選） |
| G2-9 | 電位轉換器預留網路定值 | **部分解**。R9／R10 分壓節點 SCAN_TX_DIV 已於原理圖落地（10 kΩ×2 預留暫定值），**分壓比未定**（D-003 探針前無法計算）；未加裝電位轉換器 IC | D-003 探針後 | 否 |
| G2-10 | VRP/SYS 電源開關與主開關接線 | **已解**。J5（電池）→ SW1（主開關）→ VBAT → U3 VIN/VINA/EN；USB_VBUS → U2-4 → U2-3（VBAT）→ 電池。讀回 `SW1-1/3`＝VBAT_RAW、`SW1-2/4`＝VBAT 確認開關接法 | G2 完成 | 否 |
| G2-11 | ERC 檢查清單 | **已解**。見 §6.4 七項清單，全部通過（nc 一致、電源腳完整、I²C 上拉唯一、SD_MMC 腳位、strapping 限制、無網路互短、三項網表自檢） | G2 完成 | 否 |
| G2-12 | **WiFi TX 峰值複核**（Espressif v2.2 §5.6.1 Table 5-7） | **未解**。本關未複核該表；SYS_3V3 負載仍沿用 G1 之 500 mA 保守假設（Tier C）與對照值 340 mA（Tier B）。裕度即使採 927 mA 仍足夠，但數值來源未複核 | G2／韌體 | 否（不影響裕度結論） |
| G2-13 | 韌體介面差異登錄（供 PM 更新 INTERFACES.md） | **已解**。已於 §10.4 列出需更新之交接物列；腳位基準、I²C 上拉組歸屬、ALRT 腳位、GPIO8 釋出等差異已在本文件與各頁草稿登錄；**本棒新增差異**：CHG_STAT 已指派 U1-8(IO15)（D-036）、U3 輸出電容補 C24（D-031）、USB D+/D− 增 D1 ESD 陣列（D-035） | G2 完成 | 否 |
| G2-14 | 跨板連接器 J1 正式定義 | **部分解**。供電位準 SYS_3V3 ✔、腳數暫定 20 腳（2×10P 2.54 mm）✔、訊號方向已定（面板 SPI×4 輸出、背光 PWM 輸出、觸控 I²C 雙向、INT／RESET 輸出）✔、**I²C 上拉組歸屬＝自研板側（唯一一組 R6／R7）✔**。**J1 之正式型式與腳數待 G2-4 整板接腳表**；已裁示（2026-12-24，見 D-034）授權依 20 腳暫定先行 | G2 收斂（需 G2-4） | 否（已裁示 D-034） |

### §10.2 未驗證／未解事項清單（五欄格式）

| 編號 | 項目 | 原因 | 影響 | 收斂關卡 | 需老闆裁示 |
|---|---|---|---|---|---|
| U-1 | ~~權威網表 v0.1 仍含 J3-11～J3-18（8 支接地腳），與 EasyEDA 實體元件矛盾~~ | **已裁示（2026-12-24，見 D-029）**：權威網表採 v0.2 為基準、**v0.1 之 J3-11～J3-18 作廢**；本棒已將基準與三項補料整合為 `design_netlist_g2_v0.4_20261224.json`（`pins` 172／`nc` 33），並經三頁重畫後讀回實測證實。原 8 支臆設腳之實測證據見 `g2_readback_all_pins_z5_v0.1_20261223.md` L102–L103（`(no-such-pin)`） | 已解除 | **G2 完成** | 否（已裁示 D-029） |
| U-2 | **U3 VINA↔GND 之 0.1 µF 旁路電容未配置** | `tps63020_ds.txt` L878–L881 要求 0.1 µF（≤0.22 µF）；現 Z1 頁 6 顆 0.1 µF 全在 SYS_3V3 側 | 控制迴路供電雜音（PM 疑慮，已另開待辦交回 RD 自評） | **已裁示（2026-12-24，見 D-030）**：維持現狀、不補料 | 否（已裁示 D-030，風險另開待辦） |
| U-3 | ~~U3 輸出電容只有 2×22 µF，datasheet 建議 3×22 µF~~ | **已裁示（2026-12-24，見 D-031）並已完全執行**：C24（C19704，22 µF 0805）已加入權威網表 v0.4 與 `g2_z1_power_spec_v0.4_20261224.json`；**本棒 Z1 已實際重畫並讀回實測：`C24-1`＝GND、`C24-2`＝SYS_3V3，Z1 頁 18 顆元件** | 輸出紋波與負載瞬態餘裕已改善（實體已驗證） | **G2 完成** | 否（已裁示 D-031） |
| U-4 | **U3 EN 之 RC 延遲電容（C 1 µF）未納入網表** | Espressif 建議 R 10 kΩ ＋ C 1 µF（`esp32s3_wroom1_full.txt` L6861–L6865）；R 已符合，C 未加 | 上電時序餘裕；datasheet 為建議非強制 | G2（可選補件） | 否（可選） |
| U-5 | ~~U3 PS/SYNC（腳 13）接 GND＝power-save mode~~ | `tps63020_ds.txt` L251–L252 要求「must not be left open」（GND 合法）；L665–L666 低電位＝啟用 PS；datasheet Figure 7 未指定此腳接法，屬本設計之選擇 | 輕載輸出紋波（comp 2.5 %／3.5 %）vs 省電 | **已裁示（2026-12-24，見 D-032）**：維持接 GND（power-save），不改接 VIN | 否（已裁示 D-032） |
| U-6 | **TI L886「R2 must be kept in the range of 200 kΩ」與 Table 3 之 180 kΩ 併存** | `tps63020_ds.txt` L884–L898；本板採 Table 3 官方 3.3 V 組合（R2 180 kΩ） | 文件解讀，實質為 TI 官方組合 | G2（措辭澄清） | 否 |
| U-7 | ~~網表缺 `J5-3`、`J5-4` 之宣告~~ | J5（C2842697）實體符號為 4 腳，網表 `pins`／`nc` 皆未列第 3、4 腳 | 網表與實體不完全對應（實體為未接） | **已裁示（2026-12-24，見 D-033）**：**不補入 nc**、維持 nc 現狀；G5 一致性比對以該裁示為準 | 否（已裁示 D-033） |
| U-8 | **J3（microSD）10 腳對應為推定** | 原廠 datasheet（we-online／mouser／microchip）取用回 Access Denied／Cloudflare；庫參數無腳數／腳位定義 | SD_MMC 實際腳序可能錯位 | G2 收斂（需供應商文件） | 否（技術取得） |
| U-9 | **J3 是否實具卡片偵測腳未確認** | 替代料 C7498123 庫參數 `Additional Card Detection Pins: No` 與其符號 SWITCH 腳矛盾 | SD_DET 是否有效未確認 | G2 收斂 | 否 |
| U-10 | **R11／R12 之 10 kΩ 值無 datasheet 計算依據** | Tier C 慣例值 | SD 匯流排上拉值未最佳化 | G2 | 否 |
| U-11 | ~~Waveshare 整板供電條件與對外接腳定義未驗證~~ | G2-4，整板 datasheet／接腳表未取得 | J6 腳數與訊號方向待確認；方案 A 跨板介面成立性未獲原廠文件支持 | **已裁示（2026-12-24，見 D-034）**：授權 PM 依 20 腳（2×10P 2.54 mm，J6＝`TH-2X10P`）暫定先行，取得原廠文件後再修正；**已知影響為裁示接受** | 否（已裁示 D-034） |
| U-12 | **QL3301L 探針三項未實測**（TX 閘置電位／3.3 V 下成功率與距離／3.3 V 下掃碼工作電流） | D-003 規定探針完成前不定案 | R9／R10 分壓比無法定案；掃碼路徑僅預留 | 探針（實測）／G6 前 | 否 |
| U-13 | **J2-1～J2-5 與 QL3301L 實體腳序對應未驗證** | 原廠手冊未取得 | 掃碼介面腳序為暫定 | G2-1 | 否 |
| U-14 | **U1-13／U1-14 與晶片 GPIO19／GPIO20 之對應未經原廠逐腳驗證** | 沿用 G1 §7.1 基準；`g2_u2_j4_datasheet_pin_check_v0.1_20261223.md` L144 明載未驗證 | USB 原生腳位依賴 G1 基準 | G2 | 否 |
| U-15 | ~~USB D+/D− 無 ESD 保護元件~~ | G1 未選件 | 外露接腳之靜電風險 | **已裁示（2026-12-24，見 D-035）並已完全執行**：D1＝TPD2E2U06DCKR（C1855726，SC-70-3，雙通道雙向低電容 ESD 保護陣列）並接於 USB_DM／GND／USB_DP，已入權威網表 v0.4 與 `g2_z6_usbc_charge_spec_v0.3_20261224.json`；**本棒 Z6 已實際重畫並讀回實測：D1-1＝USB_DM、D1-2＝USB_DP、D1-3＝GND（符號腳號經實查 C1855726 確認）**，USB_DM／USB_DP 各 4 腳、未接地短路 | 否（已裁示 D-035） |
| U-16 | **USB-C 未實作 PD 交涉，取電流由 source 預設值決定** | 本裝置為 sink 且無 CC 控制器 | 實際可得電流依 source 端 | G2／G6 實測 | 否 |
| U-17 | ~~CHG_STAT 未接 ESP32-S3 任何腳~~ | 補料前讀回顯示 CHG_STAT 網路僅 U2-1 與 R15-2（2 腳） | 韌體無從得知充電狀態 | **已裁示（2026-12-24，見 D-036）並已完全執行**：CHG_STAT 指派至 **U1-8（IO15）**，已入權威網表 v0.4 與 `g2_z2_mcu_spec_v0.3_20261224.json`；**本棒 Z2 已實際重畫並讀回實測：`U1-8`＝CHG_STAT，CHG_STAT 網路腳數 2→3** | 否（已裁示 D-036） |
| U-18 | **C316358 電感之飽和電流／DCR 未查原廠 datasheet** | TI Table 2（L855–L856）要求 1.5 µH 飽和電流 ≈ 5.1–5.4 A | 電感是否降額 | G2 | 否 |
| U-19 | **SYS_3V3 負載之 WiFi TX 峰值未複核** | G2-12 未完成；沿用 G1 之 500 mA 假設／340 mA 對照值 | 裕度仍足夠（1.07 A 以上），但來源未複核 | G2 | 否 |
| U-20 | **觸控 CST328 之 I²C 位址未驗證** | 原廠資料未取得；若＝0x6C 將與電量計 0x6C 衝突 | 需回本專案重裁 D-014 | **已裁示（2026-12-24，見 D-037）**：確認前視為可能衝突，單一匯流排架構維持 D-014 現狀，取得 CST328 位址證據後最遲 G3 佈線前回本專案重裁 | 否（已裁示 D-037） |
| U-21 | **專案級 41 筆 OBJECTOUTSIDESHEET warning 未消除**（本棒重畫後由 144 降至 41；Z1 59→0、Z2 44→0；剩 Z3 21、Z4 15、P1 5） | 圖框／座標版面問題，非接線錯誤（§6.2 已逐條判讀，殘餘未處理 0 筆） | 視覺雜訊；不影響接法 | G3（版面）／G2 收斂 | 否（已接受） |
| U-22 | **PCB 層面之單點接地（GND／PGND）、天線 keep-out、焊膏量未驗證** | 屬 G3 職責 | — | G3 | 否 |
| U-23 | ~~R16 ＝ 2.2 kΩ 接近 DS21984A 之 RPROG 下限 2 kΩ~~ | DS21984A §5.1.2（2–20 kΩ）；1000／2.2 ＝ 454.5454545 mA（`calc.py` 重算） | 454.5 mA 接近 USB-C 500 mA 上限，**裁示已知並接受此影響** | **已裁示（2026-12-24，見 D-038）**：維持 2.2 kΩ（454.5 mA） | 否（已裁示 D-038） |
| U-24 | ~~補料後之 EasyEDA 實體圖面與專案級 ERC 尚未重跑~~ | **本棒（第 19 棒）已完成**：螢幕鎖定已解除（`eda_awake.py status`：`applies=True locked=False`），Z1／Z2／Z6 三頁已實際重畫（`sch_draw.py`，`.result.json` 皆 `ok=true`／`persist=ok`／`consistent=ok`／`problems=[]`），專案級 `sch_Drc.check` 已重跑（`ercTotal` 41／`ercPass` true／error 0／shorted 0），三份讀回檔 `diff_count` 皆 0 | 已解除 | **G2 完成** | 否（技術性待辦，已完成） |
| U-25 | **EasyEDA session 未關閉**（本棒新增） | 本棒 session `bca739a5-d0cc-44d1-9f58-f062f46ac297` 之 `origin=user`，agent 無權強制關閉（`session.list` 實測回 `origin=user`） | 交棒 pcb-agent 前需由下一棒或 PM 統一關閉，避免與下游同時操作同一專案 | G2 交棒前 | 否（程序性） |

### §10.3 未驗證聲明

本關**未執行**：DRC、PCB 佈線、天線 keep-out 驗證、機構干涉、續航實測、跌落、IP、模擬、實際量測、供應商庫存與價格確認。**本關未宣稱任何上述項目已通過。**

### §10.4 INTERFACES.md 需更新（由 PM 執行，本檔不修改 `00_requirements/`）

依 `00_requirements/INTERFACES.md` L8「只有 PM 可以修改本檔」。該檔 L14–L17 之「網路表（Netlist）」「EasyEDA 專案」「BOM 草稿」三列現況仍為「（尚未產生）」，需更新如下：

- **INTERFACES.md 需更新：網路表（Netlist）→ `02_schematic/drafts/design_netlist_g2_v0.4_20261224.json`**（meta.status＝已採用；`pins` **172 筆**／`nc` **33 筆**；＝D-029 指定之基準版 v0.2（166／34）＋ D-031 之 C24（＋2）、D-035 之 D1（＋3）、D-036 之 U1-8（＋1)，且 **D1 腳號經 EasyEDA 符號實測修正**（1=IO1／2=IO2／3=GND）。**已作廢**：`design_netlist_g2_v0.1_20261223.json`（174／34，含 J3-11～J3-18）依 D-029 作廢、`design_netlist_g2_v0.2_20261223.json`（D-029 基準，已被取代）、`design_netlist_g2_v0.3_20261224.json`（D1 腳號錯誤，會造成 USB 資料線接地短路）皆不得取用）
- **INTERFACES.md 需更新：EasyEDA 專案 → `/home/alex_chiang/Documents/EasyEDA-Pro/projects/barcode-scanner-ms7a37-g2-draft`**（8 頁：Z1_Power `c1677f317d802079`、Z2_MCU `6e23fe6e0cc2f803`、Z3_I2C_Gauge `89f74db323637c89`、Z4_Scan `f2abb3e1fe2df8f9`、Z5_SD `60ac0ad7f39f5316`、Z6_USBC_Charge `404619a237ad8c67`、Z7_J1_Bridge `01f318a5db098846`、P1 `09dcdfe0e697660a`；**本棒 Z1／Z2／Z6 三頁已重畫並存檔**）
- **INTERFACES.md 需更新：BOM 草稿 → `02_schematic/drafts/schematic_v0.1_20261223.md`**（全板 **45** 顆元件之 ref／C 編號／值／封裝見 §9.1＋§9.2；**全板 BOM 尚未另產獨立檔**，本欄暫指向本文件，全板 BOM 檔補齊後再換。**45 顆＝補料前 43 顆 ＋ C24（D-031）＋ D1（D-035）**；**EasyEDA 實體圖本棒已重畫並讀回實測為 45 顆／207 腳／172 接／35 nc，與網表 v0.4 一致**）
- **INTERFACES.md 需更新：腳位表（Pinmux）→ `02_schematic/drafts/g1_circuit_architecture_v0.1_20261221.md` §7.1 之 41 腳逐腳表 ＋ 本文件 §5.1 之 datasheet 逐腳對照**（方案 A 收斂後之腳位基準，G2-13；**差異**：IO15 由 nc 改接 CHG_STAT，D-036；**本棒已實體重畫並讀回證實 U1-8＝CHG_STAT**）
- **INTERFACES.md 需更新（新增列）：韌體介面差異登錄 → 本文件 §10.1 G2-13**（GPIO8 釋出、ALRT 腳位＝U1-7、I²C 上拉組歸屬自研板側、IO45 保留面板 MOSI、**IO15＝CHG_STAT 新指派（D-036，本棒已實體落地）**）
- **INTERFACES.md 需更新（新增列）：ERC 結果 → `02_schematic/drafts/g2_readback_all_pins_v0.2_20261223.md` §3**（專案級 `ercTotal` 41／`ercPass` true／error 0／shorted 0／規則僅 `warn:OBJECTOUTSIDESHEET`；Z1 0、Z2 0、Z3 21、Z4 15、Z5 0、Z6 0、Z7 0、P1 5，合計 41）

---

## §11 與 DECISIONS.md 之一致性

> 逐條列出 D-002～D-028 中與本關相關者。**本文件無任何推翻已確認裁示之內容。** 引用決策只寫編號＋一句話指向，不重寫決策內容。

| 決策 | 一句話指向 | 本關一致性 | 判定 |
|---|---|---|---|
| D-001 | （空白，待確認） | **未引用為前提** | 未適用 |
| D-002 | 單板手持形態 | 原理圖為自研單板；面板區段依 D-026 調整 | 符合 |
| D-003 | QL3301L 以 3.3 V 供電之實測探針為先 | 圖上未臆造 TX 電位／成功率／距離／工作電流；R9／R10 明標「預留暫定值」 | 符合 |
| D-004 | 沿用 Waveshare 2.8 吋觸控面板模組 | J6 承載面板 SPI／背光／觸控 | 符合 |
| D-005／D-006 | 語系與 MQTT 契約 | 硬體無影響（記錄） | 未適用 |
| D-007 | SD 卡 16 GB | J3 為 microSD 卡座，SD_MMC 1-bit | 符合 |
| D-008 | 續航目標 8 h，G6 前實測 | 本關未宣稱續航；§7.1 負載模型可被 G6 實測打回 | 符合 |
| D-009 | 不設跌落／工作溫度限制 | 被動元件額定未以環境條件加級 | 符合 |
| D-010 | 內銷自用、不做環保標章 | 無認證對策元件 | 符合 |
| D-011 | 重量不設上限 | 電芯尺寸不由重量綁死（本關只取接線） | 符合 |
| D-012 | 韌體沿用既有實作做硬體差異移植 | 腳位基準＝`pinout.h`，16 條比對全相符（Tier B） | 符合 |
| D-013 | 電量偵測採獨立電量計 IC（MAX17048） | U4 採用 MAX17048G+T10；IO8 釋出；無 RSENSE | 符合 |
| D-014 | 單一 I²C 匯流排（100 kHz），電量計與觸控共用 | 全板**唯一一組**上拉 R6／R7 2.2 kΩ×2（§7.4 確認句） | 符合 |
| D-015／D-027 | 電池 105080／5000–5010 mAh；幾何交 G4 | 圖上僅 VBAT_RAW→VBAT 取線，未更動任何裁示 | 符合 |
| D-016 | 被動元件全案 0603，電源電容允許 0805 | §9.1 全部電阻 0603、電源電容 0805 | 符合 |
| D-017 | IC／連接器限手焊友善封裝（SOP／SOT） | 僅 U3（D-025 核准）與 U4（D-024 定案）為例外 | 符合 |
| D-018 | 比照 UV-5R、無外接天線 | U1 採 WROOM-1 板載天線；keep-out 記於 §8／§10.2 U-22（交 G3） | 符合 |
| D-019／D-020 | 外殼 PLA／FDM、全黑 | 電路無影響（記錄） | 未適用 |
| D-021 | PCB 4 層、D+/D− 90 Ω 差分 | 本關只承接前提；差分/skew 屬 G3 | 符合 |
| D-022／D-023 | 標示包裝沿用權威站；先做 3～5 台工程樣機 | 樣機階段手焊風險已於 §10.2 U-2／§9.2 記錄（VSON-14-EP／TDFN-8-EP 非手焊友善） | 符合 |
| D-024 | MAX17048 ＝ 8-Lead TDFN-EP，適用 D-017 例外 | U4 footprint ＝ `DFN-8-EP(2x2)`（EasyEDA 讀回實測） | 符合 |
| D-025 | TPS63020 之 VSON-14-EP 核准為 D-017 例外 | U3 footprint ＝ `VSON-14-EP(3x4)`；C15483＝TPS63020DSJR | 符合 |
| D-026 | 沿用 Waveshare 整板並接受其核心板，面板區段自研取消 | 圖上**無面板 FPC 座**；跨板介面全走 J6；**惟整板接腳表未取得（G2-4），見 §10.2 U-11** | 符合（條件待驗證） |
| D-027 | 電芯幾何交 G4 | 本關只提供接線，不做幾何結論 | 符合 |
| D-028 | TPS63020 之 1.5 µH 電感接在 L1 腳與 L2 腳之間 | 讀回實證：U3-6/7＝IND_L2、U3-8/9＝IND_L1、L1 單顆跨接、**全專案無 L2 元件** | 符合 |
| D-029 | 權威設計網表採用 v0.2，v0.1 之 J3-11～J3-18 作廢 | 本棒權威網表＝`design_netlist_g2_v0.4_20261224.json`（＝v0.2 ＋ 三項補料，D1 腳號實測修正），v0.1 已於 §0 表標為作廢；**實體讀回 45 顆／207 腳／172 接／35 nc，與 v0.4 一致（三頁 diff_count＝0）** | 符合 |
| D-030 | U3 VINA↔GND 之 0.1 µF 旁路電容不補料，維持現狀 | §5.7／§7.2 載明 VINA 側 0.1 µF 未配置、依裁示維持；**未自行補料** | 符合 |
| D-031 | U3 輸出電容補第 3 顆 22 µF 0805（Cout 3×22 µF） | C24（C19704）已入權威網表 v0.4 與 Z1 spec v0.4；§3.1／§5.7／§7.2／§8／§9.1 同步更新；**本棒 Z1 已實際重畫並讀回實測 C24-1＝GND、C24-2＝SYS_3V3** | 符合 |
| D-032 | U3 腳 13（PS/SYNC）維持接 GND（power-save） | 網表 v0.4 之 `U3-13`＝GND，未改接 | 符合 |
| D-033 | 網表不補入 J5-3／J5-4 為 nc | v0.4 之 `nc` 清單無 J5-3／J5-4（nc 33 筆不含此二腳）；§4.1 明載此依據；**實體讀回未接 35 筆 ＝ 網表 33 ＋ 此二腳，兩集合不相交** | 符合 |
| D-034 | Waveshare 整板接腳表未取得，授權 PM 依 20 腳（2×10P 2.54 mm）暫定先行 | J6 維持 20 腳、C7497835、`TH-2X10P`；§10.2 U-11 標明影響為裁示接受 | 符合 |
| D-035 | USB D+/D− 加低電容 ESD 保護陣列 | D1＝TPD2E2U06DCKR（C1855726）已入權威網表 v0.4 與 Z6 spec v0.3（USB_DM／GND／USB_DP 並接，網路名不變）；§3.6／§8／§9.2 已載；**本棒 Z6 已實際重畫並讀回實測 D1-1＝USB_DM、D1-2＝USB_DP、D1-3＝GND（腳號經實查 C1855726 確認）** | 符合 |
| D-036 | CHG_STAT 指派至 U1-8（IO15） | v0.4 之 `U1-8`＝CHG_STAT（不再於 nc）；§3.2／§5.1（IO15 列）／§8 已更新；**本棒 Z2 已實際重畫並讀回實測 U1-8＝CHG_STAT，CHG_STAT 網路腳數 2→3** | 符合 |
| D-037 | 觸控 CST328 之 I²C 位址確認前視為可能與電量計 0x6C 衝突，預留重裁 D-014；單一匯流排架構維持現狀 | §7.4 唯一一組上拉維持；§10.2 U-20 標明須於 G3 佈線前回本專案重裁 | 符合 |
| D-038 | 充電 Rs（R16）維持 2.2 kΩ（約 454.5 mA），已知接近 500 mA 上限為裁示接受 | §5.4／§7.1／§9.1／§10.2 U-23 皆載 2.2 kΩ 與 454.5 mA；未自行改值 | 符合 |

**衝突檢查**：§11 逐條檢視後，**未發現本文件任何設計內容與 D-002～D-038 之已確認裁示相衝突**。§10.2 所列 U-1～U-25 中，U-1／U-2／U-3／U-5／U-7／U-11／U-15／U-17／U-20／U-23 已於 2026-12-24 裁示（D-029～D-038），且**三項補料（D-031／D-035／D-036）已於本棒全部實體落地並經讀回驗證**；**本文件未自行假設裁示結果、未改寫任何裁示內容**。本棒新增 **U-25**（EasyEDA session 未關閉，程序性待辦，非裁示需求），原 U-24 已於本棒解除（重畫＋ERC 重跑皆完成）。殘餘待收斂者皆屬 G3／G4／探針／供應商文件等既知項目，非本關裁示缺口。

---

## §12 本關不涵蓋

以下項目**明確不在 G2 範圍**，本關未做、亦未宣稱已完成：

1. **正式 PCB**：不產出 `.epcb2`、不匯入 PCB、不做 Layout／佈線／層堆疊、不產出 Gerber／CPL／STL 正式檔。
2. **DRC**：未執行任何 PCB 設計規則檢查。
3. **天線 keep-out、差分阻抗（90 Ω）、skew（<5 mil）、FS 總長（<50 mm）實作**：屬 G3。
4. **機構**：外殼建模、板背電芯幾何、IP54 面積帳、按鍵布局：屬 G4。
5. **正式 BOM／CPL 一致性**：本關只提供 §9 之草稿清單，正式 BOM 於 G5。
6. **韌體移植**：未改任何韌體原始碼；`05_firmware` 僅唯讀參考。
7. **實測**：續航、掃碼成功率／距離、WiFi TX 實測、跌落、工作溫度、IP 防護：皆未做（D-008／D-003 明定於 G6 前實測）。
8. **供應商下單**：未登入 JLCPCB、未付款、未下單；未確認庫存與價格。
9. **關卡動作**：未執行 `gate_approve.py`；未修改 GATES.md 之狀態／批准人／批准日期欄；未修改 DECISIONS.md。
10. **正式圖框／版面**：144 筆 `OBJECTOUTSIDESHEET` 已列為已接受（§6.2），版面重排不在本關。

---

（**本文件為草稿，非正式版；本關（G2）未批准前不可畫正式 PCB。** 所有數值皆附 Tier 標記；未實際執行者一律標「未驗證」。）
