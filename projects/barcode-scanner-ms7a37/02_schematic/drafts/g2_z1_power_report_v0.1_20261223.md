# G2 分棒 1a｜Z1_Power 原理圖草稿報告 v0.1（QA 第 1 次退回修改版）

自我檢查：料號 OK／極性 OK（此頁無極性元件）／圖面 OK（部分細節見 §8.2 之限制）

專案：barcode-scanner-ms7a37　關卡：G2（Schematic、Datasheet、ERC；**未做 ERC**）　日期：2026-12-23
執行：ms7a37-rd（electronics-agent）　棒次：ms7a37-g2-z1-1a 第 2 輪（QA 第 1 次退回修改）

- EasyEDA 專案路徑：`/home/alex_chiang/Documents/EasyEDA-Pro/projects/barcode-scanner-ms7a37-g2-draft`
- 原理圖頁：Z1_Power　pageUuid：`c1677f317d802079`
- session：`657f7ca9-e50c-4337-923a-ea0ad51e76e8`
- 設計網表（未修改）：`/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/design_netlist_g2_v0.1_20261223.json`
- 本棒目的：探針棒，證明「查料號 → 寫 spec → sch_draw.py 畫圖 → 讀回網表 → 存檔 → 落盤」整條流程走得通。**不代表 G2 通過，本棒不做 ERC。**

## 0. 本棒產出檔案（絕對路徑）

| 檔案 | 內容 |
|---|---|
| `/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_z1_power_spec_v0.1_20261223.json` | layout spec（本棒重寫，內容與 16:37 版逐字相同） |
| `/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_z1_power_spec_v0.1_20261223.result.json` | sch_draw.py 結果（ok / consistent / bom / netlist） |
| `/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_z1_power_spec_v0.1_20261223.png` | 圖面（EasyEDA 原廠匯出圖，2400×4906，見 §8.1） |
| `/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_readback_all_pins_v0.1_20261223.md` | 全部腳位讀回原文 + 逐腳對照 |
| `/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/part_lookup_z1_output.txt` | part_lookup.py 查詢輸出（本棒追加第 7 次查詢） |
| `/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_z1_power_report_v0.1_20261223.md` | 本報告 |

輔助證據（非必需產出，保留供 QA 查證）：
`/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_z1_draw_stdout.txt`（sch_draw.py stdout 原文，第 2 次執行）、
`.../g2_z1_pins_probe.txt` / `...2.txt` / `...3.txt` / `...4.txt`（U3/L1/L2/R1/R2/C10/C11/C15/C16/SW1/J5 候選等腳位幾何）、
`.../hd/20261223/Z1_Power.png` 與 `Z1_Power_r{1,2}c{1,2}.png`（原廠匯出圖與切圖）、
`/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/logs/worklog/g2_z1_power_work_20261223.md`（本棒執行紀錄）、
`/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/logs/bak/`（本棒改版前的 6 個產出檔備份）。

## 0.1 INTERFACES.md 需更新（依 00_requirements/INTERFACES.md L8，由 PM 執行更新）

- **INTERFACES.md 需更新：網表（Netlist）-> 02_schematic/drafts/design_netlist_g2_v0.1_20261223.json（附 02_schematic/drafts/g2_z1_power_spec_v0.1_20261223.json 之 Z1_Power 頁 layout spec）**
- **INTERFACES.md 需更新：EasyEDA 專案 -> /home/alex_chiang/Documents/EasyEDA-Pro/projects/barcode-scanner-ms7a37-g2-draft（Z1_Power 頁 pageUuid c1677f317d802079）**

（該檔僅 PM 可改，electronics-agent 只在此指名列次。）

## 1. Session 唯讀確認（本棒開工，2026-12-23 約 17:05）

MCP `invoke`（session `657f7ca9-e50c-4337-923a-ea0ad51e76e8`），程式碼：

```
const p = await eda.dmt_Schematic.getCurrentSchematicAllSchematicPagesInfo(); return p.map(x=>({name:x.name,uuid:x.uuid}));
```

EasyEDA 回傳原文（data 欄位原文）：

```json
[{"name":"Z1_Power","uuid":"c1677f317d802079"},
 {"name":"Z2_MCU","uuid":"6e23fe6e0cc2f803"},
 {"name":"Z3_I2C_Gauge","uuid":"89f74db323637c89"},
 {"name":"Z4_Scan","uuid":"f2abb3e1fe2df8f9"},
 {"name":"Z5_SD","uuid":"60ac0ad7f39f5316"},
 {"name":"Z6_USBC_Charge","uuid":"404619a237ad8c67"},
 {"name":"Z7_J1_Bridge","uuid":"01f318a5db098846"},
 {"name":"P1","uuid":"09dcdfe0e697660a"}]
```

結論：Z1_Power 的 uuid 仍是 `c1677f317d802079`，與派工單一致，**沒有變更**；session 有效。

> 過程紀錄：本棒 MCP 前 3 次呼叫因參數形狀錯誤被拒，原文依序為
> `VALIDATION_ERROR: (root): must have required property 'session'`、
> `INVALID_ARGS: --args is not valid JSON`，
> 第 4 次（`input.args` 改為 `{}`）成功。**沒有重啟 EasyEDA。**

## 2. 元件料號與來源（逐顆）

G1 選型表：`/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/01_research/drafts/g1_part_selection_v0.1_20261221.md`

| ref | 料號 | 型號／值 | 來源（絕對路徑 + 行號） |
|---|---|---|---|
| U3 | C15483 | TPS63020DSJR（3 A） | g1_part_selection_v0.1_20261221.md L75、L314；DECISIONS.md L31（D-025） |
| L1 | C316358 | SWPA4030S1R5MT 1.5 µH | 同上 L77、L315 |
| L2 | C316358 | SWPA4030S1R5MT 1.5 µH | 同上 L77、L315（網表為雙電感拓撲，兩顆同料號） |
| R1 | C105578 | RC0603FR-071ML 1 MΩ | 同上 L78、L316 |
| R2 | C123419 | RC0603FR-07180KL 180 kΩ | 同上 L79、L316 |
| C10 | C77073 | GRM21BR61A106KE19L 10 µF 0805 | 同上 L80、L317 |
| C11 | C77073 | GRM21BR61A106KE19L 10 µF 0805 | 同上 L80、L317 |
| C12 | C19704 | 22 µF ±20 % 10 V 0805 | 同上 L81、L318 |
| C13 | C19704 | 22 µF ±20 % 10 V 0805 | 同上 L81、L318 |
| C15 | C1591 | CL10B104KB8NNNC 0.1 µF 50 V X7R 0603 | 同上 L82、L318 |
| C16 | C1591 | CL10B104KB8NNNC 0.1 µF 50 V X7R 0603 | 同上 L82、L318（網表有兩顆，同料號） |
| C18 | C1591 | CL10B104KB8NNNC 0.1 µF 50 V X7R 0603 | **G1 選型表無此元件**（g1_part_selection_v0.1_20261221.md L82／L318 只列 C1591 一顆）；本棒沿用同款，見待確認事項 #4 |
| C19 | C1591 | CL10B104KB8NNNC 0.1 µF 50 V X7R 0603 | 同上（L82／L318），見待確認事項 #4 |
| C20 | C1591 | CL10B104KB8NNNC 0.1 µF 50 V X7R 0603 | 同上（L82／L318），見待確認事項 #4 |
| C21 | C1591 | CL10B104KB8NNNC 0.1 µF 50 V X7R 0603 | 同上（L82／L318），見待確認事項 #4 |
| C14 | **C54916820** | CC0805X5R10V106MN 10 µF ±20 % 10 V X5R 0805 | part_lookup_z1_output.txt **L4**（`search "10uF 10V X5R 0805"`，`pseudo_code: false`）、**L7**（`lcsc C1591 C19704 C77073 C54916820 C2842697`） |
| SW1 | C55200589 | HX 3×4×2.5-PA-4N 按鍵開關（SPST） | g1_part_selection_v0.1_20261221.md L85、L335 |
| J5 | **C2842697** | PH2.0 臥貼連接器 2P（SMD-2_8.65X10.0X2.0P） | part_lookup_z1_output.txt **L5**、**L6**（兩次 search，`pseudo_code: false`）、**L7**（lcsc 查證） |

G1 既有料號另經 part_lookup.py 實查確認（part_lookup_z1_output.txt **L2** 與 **L7**）：C1591 = CL10B104KB8NNNC 100nF 50V X7R 0603；C19704 = 22uF ±20 % 10V 0805；C77073 = GRM21BR61A106KE19L 10uF 10V X5R 0805。

**待選定清單（無現貨可選，不編造料號）**：無。C14 與 J5 都已由 part_lookup.py 實際回傳可用 C 編號。

## 3. part_lookup.py 查詢紀錄

輸出檔：`/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/part_lookup_z1_output.txt`（每次查詢一行 JSON）

| 行號 | 指令 | 用途 |
|---|---|---|
| L1 | `part_lookup.py search "0603 0.1uF 10V X7R"` | 派工單指定的第一個查詢；回傳多為 pseudo 編號，未採用 |
| L2 | `part_lookup.py lcsc C1591 C19704 C77073` | 查證 G1 既有三顆電容料號 |
| L3 | `part_lookup.py search "0.1uF 50V X7R 0603"` | 找 0603 高頻去耦；回傳皆 pseudo，未採用 |
| L4 | `part_lookup.py search "10uF 10V X5R 0805"` | **採用 C54916820（C14）** |
| L5 | `part_lookup.py search "JST PH 2P 卧贴 电池连接器"` | J5 候選（含 C2842697、C47647、C968533） |
| L6 | `part_lookup.py search "2P 2.0mm 卧贴 2Pin 连接器"` | J5 候選，確認 C2842697 為真料號非 pseudo |
| L7 | `part_lookup.py lcsc C1591 C19704 C77073 C54916820 C2842697` | **本棒追加**：一次查證全部 5 個非 G1 既有料號（C54916820、C2842697） |

> 註：`pseudo_code: true` 的 C99xxxxxxx 是 LCSC 社群假編號，一律不採用。

## 4. 腳位幾何（畫圖前實查，本棒重跑）

本棒重跑 `sch_draw.py --pins`（畫圖前必做），指令與輸出：

```
python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/sch_draw.py --session 657f7ca9-e50c-4337-923a-ea0ad51e76e8 --page c1677f317d802079 --pins C15483 C316358 C105578 C123419
```

stdout 原文節錄關鍵結果（完整輸出見本回合 terminal 紀錄；U3 = C15483，rot 0）：

```
U3(C15483) rot0: pin1 VINA dx-60 dy40 leaves left / pin2 GND dx-60 dy30 left / pin3 FB dx-60 dy20 left /
                pin4 VOUT dx-60 dy10 left / pin5 VOUT dx-60 dy0 left / pin6 L2 dx-60 dy-10 left /
                pin7 L2 dx-60 dy-20 left / pin8 L1 dx60 dy-20 right / pin9 L1 dx60 dy-10 right /
                pin10 VIN dx60 dy0 right / pin11 VIN dx60 dy10 right / pin12 EN dx60 dy20 right /
                pin13 PS/SYNC dx60 dy30 right / pin14 PG dx60 dy40 right / pin15 PGND dx0 dy-50 down
C316358 rot90: pin1 dx0 dy20 up / pin2 dx0 dy-20 down
C105578 rot90: pin1 dx0 dy20 up / pin2 dx0 dy-20 down
C123419 rot90: pin1 dx0 dy20 up / pin2 dx0 dy-20 down
```

- U3 符號腳號與設計網表完全一致（pin1–15）。
- 兩腳元件在 rot 90 時 pin1 朝上、pin2 朝下 → 電源腳朝上、地腳朝下（故 spec 內所有兩腳電阻／電容用 rot 90 或 180）。
- SW1 (C55200589) 實為 **4 腳**符號（Library 屬性 `Circuit: SPST`），J5 (C2842697) 符號有 4 腳（pin3／pin4 為固定腳）→ 見待確認事項 #1、#2。

前一轮（16:37 版）另以 `--pins` 實測過 C77073 / C19704 / C1591 / C55200589 / C47647 / C2830182，輸出存於 `g2_z1_pins_probe{,2,3,4}.txt`。

## 5. sch_draw.py 執行：完整 stdout 原文（第 2 次執行即畫成）

本棒在清除 Z1 頁本棒自畫區塊後重跑整條畫圖流程（理由見 §5.1），指令：

```
python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/sch_draw.py --session 657f7ca9-e50c-4337-923a-ea0ad51e76e8 --netlist /home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/design_netlist_g2_v0.1_20261223.json /home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_z1_power_spec_v0.1_20261223.json
```

stdout 原文（逐字，exit code 0）：

```
{"ok": true, "netlist": "/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/design_netlist_g2_v0.1_20261223.json", "persist": "ok", "consistent": "ok", "parts": ["C10", "C11", "C12", "C13", "C14", "C15", "C16", "C18", "C19", "C20", "C21", "J5", "L1", "L2", "R1", "R2", "SW1", "U3"], "nets": 7, "wires": 57, "power_symbols": 3, "ground_symbols": 16, "labels": 4, "label_fallback": [], "problems": [], "pins_not_in_spec": [], "region": [435, 2780, 1580, 3240], "png": "/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_z1_power_spec_v0.1_20261223.png", "bom": [{"ref": "J5", "code": "C2842697", "name": "PH2.0 卧贴连接器 2P", "value": ""}, {"ref": "SW1", "code": "C55200589", "name": "HX 3x4x2.5-PA-4N push button switch", "value": "Color:Black"}, {"ref": "U3", "code": "C15483", "name": "TPS63020DSJR", "value": ""}, {"ref": "L2", "code": "C316358", "name": "SWPA4030S1R5MT", "value": ""}, {"ref": "L1", "code": "C316358", "name": "SWPA4030S1R5MT", "value": ""}, {"ref": "R1", "code": "C105578", "name": "RC0603FR-071ML", "value": "Resistance:1MΩ"}, {"ref": "R2", "code": "C123419", "name": "RC0603FR-07180KL", "value": ""}, {"ref": "C10", "code": "C77073", "name": "GRM21BR61A106KE19L", "value": "Capacitance:10uF"}, {"ref": "C11", "code": "C77073", "name": "GRM21BR61A106KE19L", "value": "Capacitance:10uF"}, {"ref": "C14", "code": "C54916820", "name": "CC0805X5R10V106MN", "value": "Capacitance:10uF"}, {"ref": "C12", "code": "C19704", "name": "22uF ±20% 10V", "value": ""}, {"ref": "C13", "code": "C19704", "name": "22uF ±20% 10V", "value": ""}, {"ref": "C15", "code": "C1591", "name": "CL10B104KB8NNNC", "value": "Capacitance:100nF"}, {"ref": "C16", "code": "C1591", "name": "CL10B104KB8NNNC", "value": "Capacitance:100nF"}, {"ref": "C18", "code": "C1591", "name": "CL10B104KB8NNNC", "value": "Capacitance:100nF"}, {"ref": "C19", "code": "C1591", "name": "CL10B104KB8NNNC", "value": "Capacitance:100nF"}, {"ref": "C20", "code": "C1591", "name": "CL10B104KB8NNNC", "value": "Capacitance:100nF"}, {"ref": "C21", "code": "C1591", "name": "CL10B104KB8NNNC", "value": "Capacitance:100nF"}], "polarity": []}
```

- exit code 0；`ok: true`、`consistent: ok`、`problems: []`、`label_fallback: []`（無網路退化成標籤）、`pins_not_in_spec: []`（符號上沒有多餘的腳）。
- `nets: 7`＝VBAT、SYS_3V3、GND、FB、IND_L1、IND_L2、VBAT_RAW，與設計網表本頁涉及的網路集合相同。
- `persist: ok`（EasyEDA 已落檔）。
- 同一次輸出一併存檔於 `/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_z1_draw_stdout.txt`（L1，與上述逐字相同）。

### 5.1 為什麼本棒重畫而不是沿用前一輪結果

QA 第 1 次退回的唯一原因是缺 INTERFACES.md 指示行，畫圖本身已被 QA 判定通過。為了讓本棒 6 個產出檔全部帶「本回合實測」的證據（避免沿用舊 mtime 與舊證據），本棒：

1. 先把 6 個舊產出檔備份到 `/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/logs/bak/`。
2. 用 MCP invoke 內嵌的 clear_region 邏輯，只刪除 x 400–1650 / y 2700–3300 內的元件、導線與網路標籤（Z1 頁本棒自畫區；圖框與格線在 (0,0)，不受影響）。刪除前後實測：`before {comps:37, wires:21, labels:0, allComps:38, allWires:21}` → `after {comps:1, wires:0}`（剩下 1 個是圖框物件）。
3. 以**完全相同**的 spec 重跑 `sch_draw.py --netlist`，一次畫成（stdout 見 §5，與前一輪逐字相同）。
4. 重跑讀回與存檔（§6、§7）。

### 5.2 spec 與設計網表的比對

`sch_draw.py` 在畫圖前逐腳比對 spec 與設計網表，**不一致會整個拒絕畫**。本次一次通過（未出現 `mismatches`），代表 spec 的 **50 條 `nets` ＋ 3 條 `nc`（合計 53 腳）** 與設計網表本頁的 53 腳逐腳一致。

## 6. 讀回全部腳位

完整讀回原文見：`/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_readback_all_pins_v0.1_20261223.md`（該檔 §「讀回原文」逐腳列出，未摘要未改寫；另有逐腳對照表）。

讀回 API：`eda.sch_Netlist.getNetlist()`，逐元件逐腳列出 `pinInfoMap[p].net`。**53 支腳全部讀回，與設計網表逐腳一致**（nc 者 3 腳：U3-14、J5-3、J5-4）。

摘要（數字，非原文）：J5 4 腳、SW1 4 腳、U3 15 腳、L1 2、L2 2、R1 2、R2 2、C10/C11/C12/C13/C14/C15/C16/C18/C19/C20/C21 各 2 腳，合計 **53 腳**；`designRule.netRule` 鍵 7 個。

## 7. 存檔與磁碟落盤佐證

- `eda.sch_Document.save()` 回傳 `{"save":true}`（MCP invoke，session `657f7ca9-e50c-4337-923a-ea0ad51e76e8`）；同次回傳 `comps:38, designators:18, wires:21`。
- 磁碟檔：`/home/alex_chiang/Documents/EasyEDA-Pro/projects/barcode-scanner-ms7a37-g2-draft/sch/Schematic2/Z1_Power.esch2`
  - `search_files` 計數：`"type":"WIRE"` 命中 **44** 次、`"type":"COMPONENT"` 命中 **387** 次（Z1）。
  - 對照組同目錄 `Z2_MCU.esch2` 的 `"type":"WIRE"` 命中 **0** 次 → **確認只動了 Z1 頁**，Z2~Z7、P1 未被觸碰。
  - 位號 ATTR 行號（本棒重畫後）：J5 L17581、SW1 L17604、U3 L17641、L2 L17675、L1 L17701、R1 L17727、R2 L17756、C10 L17785、C11 L17811、C14 L17838、C12 L17863、C13 L17889、C15 L17915、C16 L17941、C18 L17967、C19 L17993、C20 L18019、C21 L18045。
  - META 記錄（料號存檔佐證，同檔 L834–L852）：TPS63020DSJR C15483、SWPA4030S1R5MT C316358、HX 3x4x2.5-PA-4N C55200589、RC0603FR-071ML C105578、RC0603FR-07180KL C123419、GRM21BR61A106KE19L C77073、22uF±20% 10V C19704、CL10B104KB8NNNC C1591、PH2.0 卧贴连接器 2P C2842697、CC0805X5R10V106MN C54916820。

## 8. 圖面自檢（vision_analyze）

### 8.1 sch_draw.py 產出的 PNG 失效，改用 EasyEDA 原廠匯出圖（重要）

`sch_draw.py` 內 `snap.js`（canvas 截圖）在畫完後抓到**舊畫面／未 repaint** 的內容（前輪實測看到 TP3509、16 腳晶片等與本頁無關的元件）。本棒重畫後同樣**不採用** sch_draw 的 PNG，改用 EasyEDA 原廠 PNG 匯出覆蓋：

```
python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/sch_export_png.py --session 657f7ca9-e50c-4337-923a-ea0ad51e76e8 --project barcode-scanner-ms7a37 --page Z1 --width 2400 --tiles 2
```

stdout 原文：

```
{"ok": true, "width": 2400, "files": ["projects/barcode-scanner-ms7a37/02_schematic/drafts/hd/20261223/Z1_Power.png", "projects/barcode-scanner-ms7a37/02_schematic/drafts/hd/20261223/Z1_Power_r1c1.png", "projects/barcode-scanner-ms7a37/02_schematic/drafts/hd/20261223/Z1_Power_r1c2.png", "projects/barcode-scanner-ms7a37/02_schematic/drafts/hd/20261223/Z1_Power_r2c1.png", "projects/barcode-scanner-ms7a37/02_schematic/drafts/hd/20261223/Z1_Power_r2c2.png"], "skipped_empty": [], "note": "用 vision_analyze 逐張核對位號／料號／阻值；--tiles 2 或 3 可再放大"}
```

覆蓋後 `/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_z1_power_spec_v0.1_20261223.png` 實測為 `PNG image data, 2400 x 4906, 8-bit/color RGBA`（1,671,719 bytes）。

> 建議（給老闆／PM）：`sch_draw.py` 的 `snap.js` 截圖不可作為圖面證據，**圖面自檢請以 `sch_export_png.py` 的原廠匯出圖為準**。本棒不修改 `tools/scripts/`（SOUL 禁止寫入 tools/）。

### 8.2 原廠匯出圖的核對結果（本棒重新 vision_analyze）

- `hd/20261223/Z1_Power_r1c2.png`（右上 1/4）讀到：**U3 TPS63020DSJR**（腳名 VINA/GND/FB/VOUT/L2/L1/VIN/EN/PS/SYNC/PG/PGND）、**R1 1MΩ**、**R2 180kΩ**、**L1／L2 電感**、**C10／C11／C14 10uF**、**C12／C13 22uF**、**C15／C16／C18~C21 100nF**、**SW1 按鍵開關**，網路標籤 **VBAT / VBAT_RAW / SYS_3V3 / FB / IND_L1 / IND_L2 / GND** 皆可見。
- `hd/20261223/Z1_Power_r1c1.png`（左上 1/4）讀到 **C18 100nF** 與 **VBAT_RAW** 標籤。

**限制（誠實揭露）**：vision 對這兩張切圖的**位號／數值辨識有錯讀**（例如把 L1/L2 讀成「15uH」、C15 讀成 22uF、把 J5 說成 PA0_0 連接器）。因此**圖面文字辨識不能當作料號正值的證據**；料號正值的權威證據是 §2 的 part_lookup 輸出、§5 stdout 的 `bom` 欄、§7 的 EasyEDA META 記錄與 §6 的讀回 SP/MP 欄（皆一致）。圖面只用來確認「元件與導線確實畫出、非空白、位號有標示」。

- 極性：本頁無二極體／電解電容／電晶體／LED，result.json `polarity: []` 與實查一致 → 極性不適用。
- 只動 Z1 頁：對照組 `Z2_MCU.esch2` WIRE = 0（§7）。

## 9. 待確認事項（交老闆／PM，本棒不自行改網表）

1. **SW1 腳數與拓撲**：設計網表給 SW1 4 腳（1/3=VBAT_RAW、2/4=VBAT），EasyEDA 符號 C55200589 確為 4 腳 SPST（Library 屬性 `Circuit: SPST`），接法合理（兩組並接的單刀單擲）。但 G1 選型表 L85 描述為「單刀單擲」未說明 4 腳；**需確認實體開關是否為 4 腳 SPST（HX 3×4×2.5-PA-4N）**，若實體只有 2 腳，則網表 SW1-3/4 需另案修正。
2. **J5 選型是本棒新做的決定**：G1 選型表**沒有** J5／電池接點的料號。本棒依派工單指示用 part_lookup.py 選定 C2842697（PH2.0 臥貼 2P）。此料號**未經 G1 核准**，請老闆確認是否接受（其 pin3/pin4 為支架／固定腳，已放 nc）。若老闆有指定接頭型號，本棒需改料號重畫。
3. **C14 料號亦為本棒新做**：G1 選型表未列 VBAT 側去耦料號，本棒依 part_lookup.py 選 C54916820（10 µF/10 V X5R 0805）。請確認是否接受（與 C10/C11 同為 10 µF 0805，電壓 ≥10 V，符合派工單規格）。
4. **C18~C21 沿用 C1591（0.1 µF 0603）**：G1 選型表 L82／L318 只列「Cout 高頻 ×1 CL10B104KB8NNNC（C1591）」一顆，網表卻有 C15/C16 兩顆；C18~C21 在 G1 與派工單中都沒有對應條目，屬 SYS_3V3 側額外去耦，本棒沿用同款 C1591。請確認這四顆的必要性與數值。
5. **SYS_3V3 / VBAT 畫成電源符號而非網路標籤**：spec 同時把 SYS_3V3、VBAT 列入 `power` 與 `external`，sch_route.py 的判斷順序是 `ground` → `power` → `external`，所以兩者優先畫成電源符號（結果 `power_symbols: 3`、`labels: 4`，4 個標籤是 FB / IND_L1 / IND_L2 / VBAT_RAW）。同名網路跨頁仍會接通，但**跨頁時 SYS_3V3 沒有文字標籤**。建議後續各頁統一：跨頁網路一律只放 `external`（或接受用電源符號連接），由老闆／PM 決定。
6. **G1 與設計網表位號不一致（沿用派工單已知問題，本頁未涉及但需記錄）**：
   - G1 架構文件 `/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/g1_circuit_architecture_v0.1_20261221.md` **L235**（pin3 EN：「SW2(RESET) 鍵 ＋ **R9 10 kΩ 上拉至 SYS_3V3**」）與 **L259**（pin27 IO0 BOOT：「SW1(BOOT) ＋ **R8 10 kΩ 上拉至 SYS_3V3**」）。
   - 設計網表 `design_netlist_g2_v0.1_20261223.json`：**L35** `R3-1: SYS_3V3, R3-2: BOOT`（BOOT 上拉＝R3）、**L36** `R4-1: SYS_3V3, R4-2: EN_MCU`（EN 上拉＝R4）、**L40** `R8-1: SCAN_TRIG_ESP, R8-2: SCAN_TRIG`（R8 實為掃碼 TRIG 串阻）。
   - 本棒以網表為準。Z1 頁不含 R3/R4/R8，無需處理；**Z2_MCU 棒務必以網表為準**（網表 SW1 是電池主開關、SW2 是 BOOT 鍵、SW3 是 EN 鍵，見網表 L78–L80）。
7. **J5 機械／連接器定義**：J5 是「電池接點」還是「電池座」？本棒按網路名 VBAT_RAW 畫成 2 腳接頭（pin1=VBAT_RAW、pin2=GND），若實際是電池座（需電池拔除方向、機構固定），封裝選擇可能需調整。
8. **J5-3／J5-4 是本棒自行判定為 nc**：設計網表只列 `J5-1`＝VBAT_RAW、`J5-2`＝GND（design_netlist_g2_v0.1_20261223.json **L72**），未列 J5-3／J5-4；EasyEDA 符號 C2842697 有 4 腳（pin3／pin4 為固定腳）。本棒依符號把 J5-3／J5-4 放 `nc`（`sch_draw.py` 接受，`consistent: ok`）。**若實體為 2 腳接頭，則封裝腳位需重選**，請老闆確認。
9. **本頁未畫但屬 VBAT／SYS_3V3 側的去耦電容，歸屬待確認**：設計網表另有 C17（VBAT_RAW–GND，L57）、C22（USB_VBUS–GND，L62）、C23（SYS_3V3–GND，L63），本棒依派工單給的 Z1 元件清單未納入。請確認 C17 是否應放在 Z1_Power，C23 應放哪一頁。
10. **未驗證項目**：(a) 本棒**未執行 ERC**，不對 ERC 結果做任何宣稱；(b) 未做 Datasheet 逐腳比對（U3 的 pin 對應已由 EasyEDA 符號腳名 VINA/GND/FB/VOUT/L2/L1/VIN/EN/PS/SYNC/PG/PGND 佐證，但未對 TI datasheet 逐頁確認）；(c) 未做元件供應商庫存／價格確認（part_lookup.py 回傳 `stock_price: "not included"`，見 part_lookup_z1_output.txt L1–L7）；(d) 圖面自檢僅用 2×2 切圖中的兩張做 vision_analyze，且 vision 對數值有錯讀（見 §8.2），**料號正值不以此為證據**，全頁未逐張掃描；(e) `sch_draw.py` 自己的 canvas 截圖功能失效（§8.1），本棒未驗證該功能可用；(f) 本棒重畫 Z1 頁（清掉本棒自畫區塊後重畫，見 §5.1），**未做過 ERC 與 DRC**，重畫後與前輪讀回逐腳相同。
11. **本棒未修改 `design_netlist_g2_v0.1_20261223.json`**；本棒也未標記任何關卡、未執行 gate_approve.py。

## 10. 下一棒（1b）建議

流程已證明可行：part_lookup → `--pins` 查腳位 → 寫 spec → `sch_draw.py --netlist` → 讀回 → 存檔 → 落盤。派 G2-batch-1b（Z2_MCU）時可直接沿用同一套步驟，並注意：Z2 頁的 R3／R4 上拉（以網表為準，不是 G1 的 R8／R9）、U1 的 ESP32-S3-WROOM-1-N16R8 腳位、以及 EN 腳不可懸空（須有 R4 10 kΩ 上拉與 SW3）。圖面自檢請用 `sch_export_png.py` 的原廠匯出圖，不要用 `sch_draw.py` 自己的 PNG（見 §8.1）；且**料號正值請以 part_lookup 輸出／sch_draw 的 `bom`／EasyEDA META／getNetlist 的 SP 欄為準**，vision 辨識會錯讀數值（見 §8.2）。
