# G2 分棒 1a｜Z1_Power 原理圖草稿報告 v0.2（單電感修正版，D-028 落地）

自我檢查：料號 OK（BOM 17 顆，C316358 ×1）／拓撲已修正（單電感接 L1 腳 8,9 ↔ L2 腳 6,7）／讀回 OK（**51 腳**，非派工單所載 60 腳，見 §3.3）／**未做 ERC**／未做 DRC

專案：barcode-scanner-ms7a37　關卡：G2（Schematic、Datasheet、ERC；**本棒未做 ERC**）　日期：2026-12-23
執行：ms7a37-rd（electronics-agent）　棒次：ms7a37-g2-z1-1a-fix2（queue 第 1/1 棒）

- EasyEDA 專案路徑：`/home/alex_chiang/Documents/EasyEDA-Pro/projects/barcode-scanner-ms7a37-g2-draft`
- 原理圖頁：Z1_Power　pageUuid：`c1677f317d802079`
- session：`657f7ca9-e50c-4337-923a-ea0ad51e76e8`
- 設計網表：`/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/design_netlist_g2_v0.1_20261223.json`（本棒**未修改**）
- 前一版報告（雙電感）：`/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_z1_power_report_v0.1_20261223.md`
- 本棒目的：**只補兩個文字檔**（讀回＋報告）。**不重畫、不改網表、不動 EasyEDA 元件或接線。**

---

## 0. 本棒產出檔案（絕對路徑）

| 檔案 | 內容 |
|---|---|
| `/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_readback_all_pins_v0.2_20261223.md` | Z1_Power 全部腳位讀回原文（逐元件逐腳，未摘要未改寫）＋ 逐腳對照表（本棒新寫） |
| `/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_z1_power_report_v0.2_20261223.md` | 本報告（本棒新寫） |

本棒引用的既有產出（**未修改**）：

| 檔案 | 內容 |
|---|---|
| `/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_z1_power_spec_v0.2_20261223.result.json` | 修正後 sch_draw.py 結果（ok/consistent/persist/problems/parts/bom/netlist 全在內） |
| `/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_z1_power_spec_v0.2_20261223.json` | Z1_Power 頁 layout spec v0.2 |
| `/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_u3_datasheet_pin_check_v0.1_20261223.md` | U3 逐腳 datasheet 核對（TI SLVS916I） |
| `/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_z1_power_spec_v0.2_20261223.png` | 圖面（sch_export_png 原廠匯出） |
| `/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/hd/20261223/Z1_Power.png` 及 `Z1_Power_r{1,2}c{1,2}.png` | 原廠高解析度匯出圖與切圖 |

### 0.1 INTERFACES.md 需更新（依 `00_requirements/INTERFACES.md` L8，由 PM 執行更新）

`/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/00_requirements/INTERFACES.md` 現況（**實查，該檔 L12–L22**）：

| 交接物 | 目前版本路徑（**現況**） | 產出者 | 使用者 | 狀態 | 更新日期 |
|---|---|---|---|---|---|
| 腳位表（Pinmux） | （尚未產生） | electronics-agent | firmware、pcb-agent | （空） | （空） |
| **網表（Netlist）** | **（尚未產生）** | electronics-agent | pcb-agent、firmware | （空） | （空） |
| **EasyEDA 專案** | **（尚未產生）** | electronics-agent | pcb-agent | （空） | （空） |
| **BOM 草稿** | **（尚未產生）** | electronics-agent | pcb-agent、manufacturing-agent | （空） | （空） |
| 板框（Board outline） | （尚未產生） | mechanical-agent | pcb-agent | （空） | （空） |
| PCB 3D（STEP） | （尚未產生） | pcb-agent | mechanical-agent | （空） | （空） |
| 機構干涉檢查報告 | （尚未產生） | mechanical-agent | pcb-agent、PM | （空） | （空） |
| 韌體腳位標頭（board_pins.h） | （尚未產生） | firmware | electronics-agent（核對） | （空） | （空） |

→ **需 PM 更新的是上述三列（皆為「（尚未產生）」）：**

- **INTERFACES.md 需更新：網表（Netlist）→ `02_schematic/drafts/design_netlist_g2_v0.1_20261223.json`**（該檔 meta.version 已是 `v0.2`、L9 已載明 D-028 修正，pins 174 筆／nc 34 筆；本棒**未修改**此檔）
- **INTERFACES.md 需更新：EasyEDA 專案 → `/home/alex_chiang/Documents/EasyEDA-Pro/projects/barcode-scanner-ms7a37-g2-draft`**（Z1_Power 頁 pageUuid `c1677f317d802079`；Z2_MCU 頁 pageUuid `6e23fe6e0cc2f803`）
- **INTERFACES.md 需更新：BOM 草稿 → `02_schematic/drafts/g2_z1_power_spec_v0.2_20261223.result.json`**（該檔 `bom` 欄 L92–L195 為 Z1_Power 頁之元件清單；**全板 BOM 尚未產生**，建議該列先註明「Z1_Power 頁草稿」並附本路徑，待其餘頁完成後再換全板 BOM 路徑）

（該檔依 `00_requirements/INTERFACES.md` L8 規則**只有 PM 可以修改**，electronics-agent 只在此指名列次與應填路徑。）

---

## 1. 電感修正對照（D-028）

**決策依據**：`/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/DECISIONS.md` **L34（ID：2026-12-23，老闆本人答覆／已確認）**
原文要點：「**TPS63020（U3）之電感接法：1.5 µH 電感接在 IC 的 L1 腳與 L2 腳之間才是對的**（老闆原話）。故 Z1_Power 只保留一顆 L1（C316358）：L1-1＝IND_L1、L1-2＝IND_L2，IND_L1 接 U3 的 L1 腳（8、9）、IND_L2 接 U3 的 L2 腳（6、7）；**刪除 L2**，VBAT 與 SYS_3V3 不再經過電感」。

**修正單**：`/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/logs/dispatch/g2_z1_fix_inductor_v0.1_20261223.md`（§2「正確的接法」L23–L27；§3 第 5 點 L44 要求更新 BOM 與本報告）

### 1.1 拓撲對照

| 項目 | 修正前（v0.1，雙電感） | 修正後（v0.2，單電感） |
|---|---|---|
| 電感顆數 | **2 顆**（L1、L2，皆 C316358 / SWPA4030S1R5MT 1.5 µH） | **1 顆**（L1，C316358） |
| L1-1 | `VBAT` | **`IND_L1`**（= U3 腳 8、9 之 L1 腳） |
| L1-2 | `IND_L1` | **`IND_L2`**（= U3 腳 6、7 之 L2 腳） |
| L2-1 | `IND_L2` | —（**L2 元件已刪除**） |
| L2-2 | `SYS_3V3` | —（**L2 元件已刪除**） |
| U3-8 / U3-9（L1 腳） | `IND_L1`（經 L1 接 VBAT） | **`IND_L1`（經 L1-1 接電感另一端 L1-2 → IND_L2 → U3 腳 6、7）** |
| U3-6 / U3-7（L2 腳） | `IND_L2`（經 L2 接 SYS_3V3） | **`IND_L2`（同網路，電感另一端）** |
| VBAT 路徑 | VBAT → L1 → IND_L1 → U3 L1 腳（**電感串在輸入側**） | **VBAT 直接接 U3-1(VINA)、U3-10/11(VIN)、U3-12(EN) 與輸入電容，不經電感** |
| SYS_3V3 路徑 | U3 L2 腳 → IND_L2 → L2 → SYS_3V3（**電感串在輸出側**） | **SYS_3V3 直接接 U3-4/5(VOUT)、R1-1 與輸出電容，不經電感** |
| 電感實際位置 | 分裂在 IC 兩側（輸入側一顆、輸出側一顆） | **單顆電感跨接在 IC 的 L1 腳與 L2 腳之間（IC 正下方）** |

### 1.2 與 datasheet 的一致性

- TI **SLVS916I**（`/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/01_research/drafts/tps63020_ds.txt`）封面簡圖 L52–L60、§8.2 典型電路 L726–L752、Pin Functions L247–L248 均為「**1 個 1.5 µH 電感接在 L1 腳（8、9）與 L2 腳（6、7）之間**」。
- 逐腳核對表已於上一棒完成：`/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_u3_datasheet_pin_check_v0.1_20261223.md` L77–L80（U3-6/7＝IND_L2、L1-2 端；U3-8/9＝IND_L1、L1-1 端）、§2.1 L88–L94（判定「符合」，含電感值 1.5 µH 符合 §8.2.2 行 787–790 與 Table 1 行 770）。
- **D-028 的裁示與 datasheet 一致**，本棒讀回確認圖面已落地（見 §1.3）。

### 1.3 讀回實證（電感部分）

讀回原文見 `/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_readback_all_pins_v0.2_20261223.md`：

- §1「讀回原文」區塊：`U3-8 name=L1 net=$2N51`、`U3-9 name=L1 net=$2N51`、`U3-6 name=L2 net=$2N50`、`U3-7 name=L2 net=$2N50`、`L1-1 name=1 net=$2N51`、`L1-2 name=2 net=$2N50`；**全檔無 L2-1／L2-2 兩列**。
- §3「電感接法的讀回驗證（D-028 落地確認）」逐項列出路徑與判定。
- §4 磁碟佐證：位號 ATTR **L1 → L19270**，**查無 `"value":"L2"`**；`"key":"Supplier Part","value":"C316358"` 全頁僅 **1 筆（L19278，parentId 對應 L1）**。
- 名稱差異說明（`$2N51`／`$2N50` vs 網表的 `IND_L1`／`IND_L2`）：見讀回檔 §1.2 —— 因 IND_L1／IND_L2 改為頁內實體導線（`g2_z1_power_spec_v0.2_20261223.json` L46 的 `external` 已不含此二者），EasyEDA 自動產生內部網路編號，**拓撲完全相符**；佐證為 `labels` 由 4 降為 2（`g2_z1_power_spec_v0.1_20261223.result.json` `labels: 4` → `g2_z1_power_spec_v0.2_20261223.result.json` L81 `labels: 2`）。

---

## 2. BOM 同步修正（C316358 由 2 顆改為 1 顆）

### 2.1 元件總數

| 項目 | 修正前 | 修正後 | 依據 |
|---|---|---|---|
| Z1_Power 頁正式元件數 | **18** | **17** | `g2_z1_power_spec_v0.1_20261223.result.json` `parts` 18 個 → `g2_z1_power_spec_v0.2_20261223.result.json` **L59–L76（17 個：L59 C10、L60 C11、L61 C12、L62 C13、L63 C14、L64 C15、L65 C16、L66 C18、L67 C19、L68 C20、L69 C21、L70 J5、L71 L1、L72 R1、L73 R2、L74 SW1、L75 U3）** |
| C316358（SWPA4030S1R5MT 1.5 µH） | **2 顆**（L1、L2） | **1 顆**（僅 L1） | `g2_z1_power_spec_v0.2_20261223.result.json` `bom` 欄 **L112–L116**（單筆 L1 / C316358 / SWPA4030S1R5MT），修正前 `g2_z1_power_spec_v0.1_20261223.result.json` `bom` 含 L2 與 L1 兩筆 |
| `bom` 總筆數 | 18 | **17** | 同上 |
| `nets`（網路數） | 7 | **7** | `g2_z1_power_spec_v0.2_20261223.result.json` **L77** |
| `wires` | 57 | **53** | `g2_z1_power_spec_v0.1_20261223.result.json` `wires: 57` → `g2_z1_power_spec_v0.2_20261223.result.json` **L78** |
| `power_symbols` / `ground_symbols` / `labels` | 3 / 16 / 4 | **3 / 16 / 2** | `g2_z1_power_spec_v0.2_20261223.result.json` **L79–L81** |
| `ok` / `consistent` / `persist` / `problems` | ok / ok / ok / [] | **ok / ok / ok / []** | `g2_z1_power_spec_v0.2_20261223.result.json` **L2、L56、L57、L83** |
| `pins_not_in_spec` / `label_fallback` | [] / [] | **[] / []** | 同上 **L82、L84** |

### 2.2 修正後 Z1_Power BOM（照抄 `g2_z1_power_spec_v0.2_20261223.result.json` `bom` 欄 L92–L195，未改寫）

| ref | 料號 (SP) | 名稱 (MP) | 值 |
|---|---|---|---|
| J5 | C2842697 | PH2.0 卧贴连接器 2P | — |
| SW1 | C55200589 | HX 3x4x2.5-PA-4N push button switch | Color:Black |
| U3 | C15483 | TPS63020DSJR | — |
| **L1** | **C316358** | **SWPA4030S1R5MT** | — |
| R1 | C105578 | RC0603FR-071ML | Resistance:1MΩ |
| R2 | C123419 | RC0603FR-07180KL | — |
| C10 | C77073 | GRM21BR61A106KE19L | Capacitance:10uF |
| C11 | C77073 | GRM21BR61A106KE19L | Capacitance:10uF |
| C14 | C54916820 | CC0805X5R10V106MN | Capacitance:10uF |
| C12 | C19704 | 22uF ±20% 10V | — |
| C13 | C19704 | 22uF ±20% 10V | — |
| C15 | C1591 | CL10B104KB8NNNC | Capacitance:100nF |
| C16 | C1591 | CL10B104KB8NNNC | Capacitance:100nF |
| C18 | C1591 | CL10B104KB8NNNC | Capacitance:100nF |
| C19 | C1591 | CL10B104KB8NNNC | Capacitance:100nF |
| C20 | C1591 | CL10B104KB8NNNC | Capacitance:100nF |
| C21 | C1591 | CL10B104KB8NNNC | Capacitance:100nF |

**C316358 = 1 顆；元件總數 = 17。**

### 2.3 BOM 料號來源（未變）

- G1 選型表：`/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/01_research/drafts/g1_part_selection_v0.1_20261221.md` L75–L85、L314–L318（L1 = C316358，L75／L77／L315）。
- 本棒新增選型（C14、J5）：`/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/part_lookup_z1_output.txt` L4–L7。
- `DECISIONS.md` L31（D-025，核准 TPS63020 VSON-14-EP 為 D-017 封裝例外，維持 TPS63020）。

---

## 3. 讀回腳數與逐腳對照結果

### 3.1 數字

| 項目 | 修正前（v0.1） | 修正後（v0.2） | 差異 |
|---|---|---|---|
| 元件數 | 18 | **17** | −1 |
| 腳數 | 53 | **51** | −2 |
| nc 腳 | 3 | **3** | 0 |
| 網路數 | 7 | **7** | 0 |

### 3.2 逐腳對照

完整讀回原文＋對照表見 **`/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_readback_all_pins_v0.2_20261223.md`**：

- §1「讀回原文（EasyEDA 回傳，未摘要未改寫）」：Z1_Power 頁 17 個元件、51 腳逐腳列出（`name=` / `net=` / `SP=` / `MP=` 原文照抄），含 `designRule.netRule` 鍵與元件／腳數統計行。
- §1.1：透明揭露 `getNetlist()` 回傳多頁（23 元件／102 腳），已按 Designator 白名單篩出 Z1 頁；C23、R3、R4、SW2、SW3、U1 屬 Z2_MCU 頁，不在本棒範圍。
- §2「逐腳對照表」：**51 列全部對照** `design_netlist_g2_v0.1_20261223.json`（`pins` L12–L79 ＋ `nc` L81–L90）與 `g2_z1_power_spec_v0.2_20261223.json`（`nets` L23–L41 ＋ `nc` L43），**無任何不對應項目**。
- §2.1 nc 腳清單：**U3-14（PG）、J5-3、J5-4**（3 腳，與修正前相同）。
- §3：電感接法讀回驗證（D-028 落地）。
- §4：磁碟落檔佐證（位號 ATTR 行號、查無 L2、WIRE 計數、META 料號）。

### 3.3 ★ 與派工單「60 腳」的差異（重要，誠實揭露）

派工單（queue `ms7a37-g2-z1-1a-fix2`）記載：「修正後 Z1 的腳數是 **60 腳**（修正前 62 腳，少了 L2 的 2 腳）」。

**實測是 51 腳，不是 60 腳；修正前是 53 腳，不是 62 腳。** 本棒以四個互相獨立的來源交叉驗證：

1. 即時讀回（EasyEDA `getNetlist()`，session `657f7ca9…`）：Z1 頁 17 元件、**51 腳**。
2. 修正後 sch_draw 結果檔 `g2_z1_power_spec_v0.2_20261223.result.json`：`netlist` 欄 **51 條**（L4–L54）、`parts` 欄 **17 個**（L59–L76）。
3. 修正前 sch_draw 結果檔 `g2_z1_power_spec_v0.1_20261223.result.json`：`netlist` 欄 **53 條**、`parts` 欄 **18 個**。
4. 磁碟元件檔 `Z1_Power.esch2`：位號 ATTR **17 條**、**查無 L2**。

算式覆算：`J5 4 + SW1 4 + U3 15 + L1 2 + R1 2 + R2 2 + 14 顆電容 × 2 = 28` → 4+4+15+2+2+2+28 = **51**；加回 L2 的 2 腳即 **53**（與 v0.1 讀回檔結尾「共 53 支腳（18 元件）」完全一致）。

**判定：「62 → 60」是派工單的誤植，正確數字是「53 → 51」。刪除 L2 只減少 2 腳、1 顆元件 —— 修正本身正確，差異只在基數記載。** 本報告與讀回檔一律以 **51 腳** 為準，並列入待確認事項（§8 之 V1）。

### 3.4 只動 Z1 的佐證

`/home/alex_chiang/Documents/EasyEDA-Pro/projects/barcode-scanner-ms7a37-g2-draft/sch/Schematic2/` 下各頁 `"type":"WIRE"` 計數：Z1_Power = **68**；Z2_MCU = 62（分棒 1b 的成果，非本棒造成）；Z3_I2C_Gauge / Z4_Scan / Z5_SD / Z6_USBC_Charge / Z7_J1_Bridge / P1 = **各 0** → **本棒未觸碰 Z2～Z7 與 P1**。本棒對 EasyEDA 只做唯讀 `getNetlist()`，未執行 sch_draw.py、未清區域、未改任何元件或接線。

---

## 4. 存檔與落盤狀態

- `g2_z1_power_spec_v0.2_20261223.result.json` L56 `persist: "ok"` → 修正後畫圖當時 EasyEDA 已落檔。
- 磁碟檔：`/home/alex_chiang/Documents/EasyEDA-Pro/projects/barcode-scanner-ms7a37-g2-draft/sch/Schematic2/Z1_Power.esch2`
  - 位號 ATTR 行號：J5 L19176、SW1 L19199、U3 L19236、**L1 L19270**、R1 L19296、R2 L19325、C10 L19354、C11 L19380、C14 L19407、C12 L19432、C13 L19458、C15 L19484、C16 L19510、C18 L19536、C19 L19562、C20 L19588、C21 L19614。
  - META 料號記錄：`C316358` = SWPA4030S1R5MT（1.5uH ±20%，Sunlord(顺络)，SMD 4×4 mm）於 **L836**；實際元件 SP ATTR 於 **L19278**（parentId 對應 L19270 的 L1）→ **全頁僅 1 顆 C316358**。
  - `"value":"L2"` 於同檔命中 **0 筆** → L2 已確實刪除。
- 本棒**未再呼叫 `sch_Document.save()`**（無修改，無需存檔）。

---

## 5. 元件料號與來源（沿用上一棒，本棒未重新查詢）

| ref | 料號 | 型號／值 | 來源（絕對路徑 + 行號） |
|---|---|---|---|
| U3 | C15483 | TPS63020DSJR（3 A，VSON-14-EP） | `g1_part_selection_v0.1_20261221.md` L75、L314；`DECISIONS.md` L31（D-025） |
| L1 | C316358 | SWPA4030S1R5MT 1.5 µH | `g1_part_selection_v0.1_20261221.md` L77、L315 |
| R1 | C105578 | RC0603FR-071ML 1 MΩ | `g1_part_selection_v0.1_20261221.md` L78、L316 |
| R2 | C123419 | RC0603FR-07180KL 180 kΩ | `g1_part_selection_v0.1_20261221.md` L79、L316 |
| C10 / C11 | C77073 | GRM21BR61A106KE19L 10 µF 0805 | `g1_part_selection_v0.1_20261221.md` L80、L317 |
| C14 | C54916820 | CC0805X5R10V106MN 10 µF 0805 | `part_lookup_z1_output.txt` L4、L7 |
| C12 / C13 | C19704 | 22 µF ±20 % 10 V 0805 | `g1_part_selection_v0.1_20261221.md` L81、L318 |
| C15 / C16 / C18～C21 | C1591 | CL10B104KB8NNNC 0.1 µF 50 V X7R 0603 | `g1_part_selection_v0.1_20261221.md` L82、L318；本棒 BOM 見 §2.2 |
| SW1 | C55200589 | HX 3×4×2.5-PA-4N 按鍵開關（SPST） | `g1_part_selection_v0.1_20261221.md` L85、L335 |
| J5 | C2842697 | PH2.0 臥貼連接器 2P | `part_lookup_z1_output.txt` L5、L6、L7 |

**待選定清單：無**（所有料號皆為實查所得，無 pseudo 編號）。

---

## 6. U3 逐腳 datasheet 核對（引用上一棒結論）

完整逐腳表見 `/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_u3_datasheet_pin_check_v0.1_20261223.md` §2（L66–L87）。摘要：

| 腳 | 脚名 | 本棒接法 | 判定 |
|---|---|---|---|
| 1 | VINA | VBAT | ✔ 正確（datasheet 行 254、878–881） |
| 2 | GND | GND | ✔ 正確（行 246、442–444） |
| 3 | FB | FB（R1 1 MΩ → SYS_3V3、R2 180 kΩ → GND） | ✔ 正確，與 TI Table 3（行 896–898）逐字相符 |
| 4 / 5 | VOUT | SYS_3V3 | ✔ 正確 |
| 6 / 7 | L2 | IND_L2（= L1-2） | ✔ 正確（行 248、726–732） |
| 8 / 9 | L1 | IND_L1（= L1-1） | ✔ 正確（行 247、726–732） |
| 10 / 11 | VIN | VBAT | ✔ 正確 |
| 12 | EN | VBAT | ✔ 正確（行 243、548、366–367） |
| 13 | PS/SYNC | GND | ⚠️ 接法合法（啟用 power-save mode），datasheet Figure 7 未指定 → 待確認項 Q1 |
| 14 | PG | nc | ✔ 正確（開漏，可懸空，行 249、561–564） |
| 15 | PGND | GND | ✔ 正確（行 250、256–258） |

分壓估算（該檔 §2.4 L111–L112）：`R1 = R2 × (VOUT/VFB − 1) = 180 kΩ × (3.3/0.5 − 1) = 1008 kΩ ≈ 1.0 MΩ`；反推 `VOUT = 0.5 × (1 + 1000/180) = 3.278 V ≈ 3.28 V`。

---

## 7. 圖面自檢

- 圖面證據：`/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_z1_power_spec_v0.2_20261223.png`（sch_export_png 原廠匯出）與 `/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/hd/20261223/Z1_Power_r{1,2}c{1,2}.png`。
- **本棒未重新做 vision 核對**（本棒只補文字檔；且依上一棒 §8.2 的教訓，vision 對位號／數值有錯讀，料號正值不以此為證據）。
- 極性：本頁無二極體／電解電容／電晶體／LED → `g2_z1_power_spec_v0.2_20261223.result.json` **L196 `polarity: []`** 與實查一致，極性不適用。
- 上一棒對修正前圖面的 vision 核對結果見 `g2_z1_power_report_v0.1_20261223.md` §8.2（L208–L213）；其中對 L1／L2 數值的錯讀已被 §1.3 的讀回實證取代。

---

## 8. 待確認事項（交老闆／PM；本棒不自行改網表、不改圖）

### 8.1 本棒新增

| 編號 | 事項 | 影響 |
|---|---|---|
| **V1** | **派工單所載腳數「62 → 60」與實測「53 → 51」不符。** 本棒以四來源交叉驗證（見 §3.3），確認實測為 51 腳／17 元件，判定派工單基數為誤植。**請 PM／老闆確認以 51 腳為準**，並據此更新 QA 驗收基準（前一棒 `g2_u3_datasheet_pin_check_v0.1_20261223.md` L163 提到「pins 174 筆、nc 34 筆」的驗收基準**不影響**，因為那個數字屬全板網表，不是頁腳數）。 | 驗收基準數字；修正本身無誤 |
| **V2** | **IND_L1／IND_L2 已無穩定網路名**（讀回為 `$2N51`／`$2N50`）。若後續頁需引用這兩個網路，或電感需移到別頁，必須重新指定名稱或改用網路標籤。 | 跨頁可讀性 / 後續分棒 |

### 8.2 沿用上一棒（`g2_z1_power_report_v0.1_20261223.md` §9）並更新狀態

| 編號 | 事項 | 修正後狀態 |
|---|---|---|
| 1 | **SW1 是否實為 4 腳 SPST**：網表 SW1-1/3＝VBAT_RAW、SW1-2/4＝VBAT；EasyEDA 符號 C55200589 確為 4 腳 SPST（Library 屬性 `Circuit: SPST`），接法合理。G1 選型表 L85 未說明腳數。**若實體只有 2 腳，SW1-3/4 需另案修正。** | **仍未解**（本棒未動） |
| 2 | **J5 料號 C2842697 為本棒系列新做的決定**，未經 G1 核准；其 pin3/pin4 為固定腳已放 nc。 | **仍未解**（老闆未回覆） |
| 3 | **C14 料號 C54916820 亦為新做**（G1 選型表未列 VBAT 側去耦料號）。 | **仍未解**（老闆未回覆） |
| 4 | **C18～C21 沿用 C1591（0.1 µF 0603）**：G1 選型表 L82／L318 只列「Cout 高頻 ×1」一顆，網表卻有 C15/C16 兩顆，C18～C21 在 G1 與派工單中皆無對應條目。請確認必要性與數值。 | **仍未解** |
| 5 | **SYS_3V3／VBAT 畫成電源符號而非網路標籤**：spec 同時把 SYS_3V3、VBAT 列入 `power` 與 `external`，`sch_route.py` 判斷順序 `ground`→`power`→`external` 讓兩者优先畫成電源符號。跨頁同名網路仍會接通，但**跨頁時 SYS_3V3 沒有文字標籤**。建議各頁統一跨頁網路一律只放 `external`（或接受電源符號連接），由老闆／PM 決定。 | **仍未解**（本頁 `power_symbols: 3`、`labels: 2`） |
| 6 | **G1 與設計網表位號不一致**：`g1_circuit_architecture_v0.1_20261221.md` L235／L259 用 R9（R EN 上拉）／R8（R BOOT 上拉），網表 `design_netlist_g2_v0.1_20261223.json` L34–L35 為 R3（BOOT 上拉）／R4（EN 上拉），L39 為 R8＝掃碼 TRIG 串阻。Z1 頁不含 R3/R4/R8，**Z2_MCU 棒務必以網表為準**。 | **仍須記錄**（Z2 棒已依網表處理） |
| 7 | **J5 是「電池接點」還是「電池座」**？本棒按網路名 VBAT_RAW 畫成 2 腳接頭；若實際需電池拔除方向／機構固定，封裝選擇可能需調整。 | **仍未解** |
| 8 | **J5-3／J5-4 判定為 nc**：網表只列 J5-1／J5-2（L71），EasyEDA 符號 C2842697 有 4 腳。**若實體為 2 腳接頭，封裝腳位需重選。** | **仍未解**（讀回確認 J5-3／J5-4 確為 nc，見讀回檔 §2.1） |
| 9 | **C17／C22／C23 的頁面歸屬**：網表另有 C17（VBAT_RAW–GND，L56）、C22（USB_VBUS–GND，L61）、C23（SYS_3V3–GND，L62）。C23 已由分棒 1b 放在 Z2_MCU 頁（`g2_z2_mcu_spec_v0.1_20261223.json` L10）。**C17 與 C22 仍待確認歸屬**。 | **部分解決**（C23 已歸 Z2；C17、C22 仍未解） |
| 10 | **元件數量缺口**（datasheet 建議 vs 本頁實作，見 `g2_u3_datasheet_pin_check_v0.1_20261223.md` §3）：VINA↔GND 0.1 µF 旁路電容未配置；輸出 22 µF 只有 C12、C13 兩顆（datasheet 建議 3×22 µF）。**上一棒刻意不改，因會動到 pins 174 筆的驗收基準 → 仍需 PM／老闆裁示。** | **仍未解** |
| 11 | **PS/SYNC（腳 13）接 GND＝power save mode**，datasheet Figure 7 未指定此腳接法（該檔 §2.8、待確認項 Q1）。維持（省電、輕載紋波 comp 2.5 %/3.5 %）或改接 VIN＝高（固定 PWM）？ | **仍未解** |
| 12 | **R2 = 180 kΩ 與 datasheet 行 886「must be kept in the range of 200 kΩ」的字面下限抵觸**，但與 TI Table 3 官方 3.3 V 組合一致（該檔 Q4）。 | **仍未解**（文件解讀） |
| 13 | **電感 C316358 的飽和電流與 DCR 未查 datasheet**；TI Table 2 要求 1.5 µH 飽和電流 ≈ 5.1～5.4 A。需負載上限才能核對（該檔 Q2）。 | **仍未解** |
| 14 | **本棒未執行 ERC**、未做 DRC、未確認庫存／價格（`part_lookup.py` 回傳 `stock_price: "not included"`）。 | **仍未解**（見 §9） |

---

## 9. 未驗證項目（誠實列出）

1. **未執行 ERC**：本棒未呼叫任何原理圖 ERC API（`sch_Drc.check` 系列）。**不對 ERC 結果做任何宣稱**，G2 的 ERC 步驟仍為空白。
2. **未執行 DRC**：原理圖階段無 DRC；PCB 階段屬 pcb-agent 職責。
3. **未確認供應商庫存與價格**：`part_lookup.py` 回傳 `stock_price: "not included"`，本棒未另行查價。
4. **料號正值不以此為證據**：料號正值的權威依據是 `g2_z1_power_spec_v0.2_20261223.result.json` 的 `bom` 欄（L92–L195）、讀回檔 §1 的 `SP=`／`MP=` 欄、以及磁碟 META／ATTR 記錄（`Z1_Power.esch2` L836、L19278 等）；**不以圖面文字辨識（vision）為準**，因上一棒實測 vision 對 L1／L2 數值有錯讀（`g2_z1_power_report_v0.1_20261223.md` L213）。
5. **電感 C316358 之飽和電流／DCR 未查原廠 datasheet**；U3 之 EN／PS/SYNC 之外，本棒未對 C10／C11／C12／C13／C14／C15／C16／C18～C21 的電氣額定值（容值電壓、DC Bias）做 datasheet 級查證。
6. **本棒未重新做圖面 vision 核對**（只補文字檔）。
7. **本棒未修改**設計網表、spec v0.2、EasyEDA 圖面；對 EasyEDA 只做唯讀 `getNetlist()` 與檔案讀取，未執行 sch_draw.py、未清區域、未存檔。
8. **本棒未執行 gate_approve.py、未標記任何關卡狀態、未代填批准人／日期。**
9. **GND／PGND 單點接地**屬 G3 佈線階段，原理圖層面無法驗證（該檔 §2.3 L105）。
10. **派工單腳數基數誤植**（V1）尚未經 PM／老闆回覆確認，本報告以實測 51 腳為準。
