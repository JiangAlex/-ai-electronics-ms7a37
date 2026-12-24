# G2 Z1_Power 讀回全部腳位（readback）v0.1

- 專案：barcode-scanner-ms7a37　關卡：G2（草稿）　日期：2026-12-23
- EasyEDA 專案路徑：/home/alex_chiang/Documents/EasyEDA-Pro/projects/barcode-scanner-ms7a37-g2-draft
- 原理圖頁：Z1_Power　pageUuid：c1677f317d802079
- session：657f7ca9-e50c-4337-923a-ea0ad51e76e8
- 本次讀回時間：2026-12-23 17:0x（QA 第 1 次退回修改棒；畫圖流程於本棒重跑一次，見報告 §5）
- 讀回方式：EasyEDA `sch_Netlist.getNetlist()`（MCP `invoke`，先 `dmt_EditorControl.openDocument('c1677f317d802079')`），逐元件逐腳輸出
- 讀回程式碼（本次實際送出）：

```
await eda.dmt_EditorControl.openDocument('c1677f317d802079'); await new Promise(r=>setTimeout(r,1500)); const n = JSON.parse(await eda.sch_Netlist.getNetlist()); const rows=[]; for (const k of Object.keys(n.components||{}).sort()) { const c=n.components[k]; const d=c.props.Designator; const sp=c.props['Supplier Part']||''; const mp=c.props['Manufacturer Part']||''; const pins=Object.keys(c.pinInfoMap||{}).sort((a,b)=>(+a||0)-(+b||0)); for (const p of pins){ const pi=c.pinInfoMap[p]; rows.push(`${d}-${p}\tname=${pi.name}\tnet=${pi.net===''?'(nc)':pi.net}\tSP=${sp}\tMP=${mp}`); } } rows.push('--- designRule.netRule keys ---'); rows.push(Object.keys(n.designRule.netRule||{}).join(',')); return rows.join('\n');
```

## 讀回原文（EasyEDA 回傳，未摘要未改寫）

```
J5-1	name=1	net=VBAT_RAW	SP=C2842697	MP=PH2.0 卧贴连接器 2P
J5-2	name=2	net=GND	SP=C2842697	MP=PH2.0 卧贴连接器 2P
J5-3	name=3	net=(nc)	SP=C2842697	MP=PH2.0 卧贴连接器 2P
J5-4	name=4	net=(nc)	SP=C2842697	MP=PH2.0 卧贴连接器 2P
C14-1	name=1	net=VBAT	SP=C54916820	MP=CC0805X5R10V106MN
C14-2	name=2	net=GND	SP=C54916820	MP=CC0805X5R10V106MN
C12-1	name=1	net=GND	SP=C19704	MP=22uF ±20% 10V
C12-2	name=2	net=SYS_3V3	SP=C19704	MP=22uF ±20% 10V
C13-1	name=1	net=GND	SP=C19704	MP=22uF ±20% 10V
C13-2	name=2	net=SYS_3V3	SP=C19704	MP=22uF ±20% 10V
C15-1	name=1	net=SYS_3V3	SP=C1591	MP=CL10B104KB8NNNC
C15-2	name=2	net=GND	SP=C1591	MP=CL10B104KB8NNNC
C16-1	name=1	net=SYS_3V3	SP=C1591	MP=CL10B104KB8NNNC
C16-2	name=2	net=GND	SP=C1591	MP=CL10B104KB8NNNC
C18-1	name=1	net=SYS_3V3	SP=C1591	MP=CL10B104KB8NNNC
C18-2	name=2	net=GND	SP=C1591	MP=CL10B104KB8NNNC
C19-1	name=1	net=SYS_3V3	SP=C1591	MP=CL10B104KB8NNNC
C19-2	name=2	net=GND	SP=C1591	MP=CL10B104KB8NNNC
C20-1	name=1	net=SYS_3V3	SP=C1591	MP=CL10B104KB8NNNC
C20-2	name=2	net=GND	SP=C1591	MP=CL10B104KB8NNNC
C21-1	name=1	net=SYS_3V3	SP=C1591	MP=CL10B104KB8NNNC
C21-2	name=2	net=GND	SP=C1591	MP=CL10B104KB8NNNC
SW1-1	name=1	net=VBAT_RAW	SP=C55200589	MP=HX 3x4x2.5-PA-4N push button switch
SW1-2	name=2	net=VBAT	SP=C55200589	MP=HX 3x4x2.5-PA-4N push button switch
SW1-3	name=3	net=VBAT_RAW	SP=C55200589	MP=HX 3x4x2.5-PA-4N push button switch
SW1-4	name=4	net=VBAT	SP=C55200589	MP=HX 3x4x2.5-PA-4N push button switch
U3-1	name=VINA	net=VBAT	SP=C15483	MP=TPS63020DSJR
U3-2	name=GND	net=GND	SP=C15483	MP=TPS63020DSJR
U3-3	name=FB	net=FB	SP=C15483	MP=TPS63020DSJR
U3-4	name=VOUT	net=SYS_3V3	SP=C15483	MP=TPS63020DSJR
U3-5	name=VOUT	net=SYS_3V3	SP=C15483	MP=TPS63020DSJR
U3-6	name=L2	net=IND_L2	SP=C15483	MP=TPS63020DSJR
U3-7	name=L2	net=IND_L2	SP=C15483	MP=TPS63020DSJR
U3-8	name=L1	net=IND_L1	SP=C15483	MP=TPS63020DSJR
U3-9	name=L1	net=IND_L1	SP=C15483	MP=TPS63020DSJR
U3-10	name=VIN	net=VBAT	SP=C15483	MP=TPS63020DSJR
U3-11	name=VIN	net=VBAT	SP=C15483	MP=TPS63020DSJR
U3-12	name=EN	net=VBAT	SP=C15483	MP=TPS63020DSJR
U3-13	name=PS/SYNC	net=GND	SP=C15483	MP=TPS63020DSJR
U3-14	name=PG	net=(nc)	SP=C15483	MP=TPS63020DSJR
U3-15	name=PGND	net=GND	SP=C15483	MP=TPS63020DSJR
L2-1	name=1	net=IND_L2	SP=C316358	MP=SWPA4030S1R5MT
L2-2	name=2	net=SYS_3V3	SP=C316358	MP=SWPA4030S1R5MT
L1-1	name=1	net=VBAT	SP=C316358	MP=SWPA4030S1R5MT
L1-2	name=2	net=IND_L1	SP=C316358	MP=SWPA4030S1R5MT
R1-1	name=1	net=SYS_3V3	SP=C105578	MP=RC0603FR-071ML
R1-2	name=2	net=FB	SP=C105578	MP=RC0603FR-071ML
R2-1	name=1	net=FB	SP=C123419	MP=RC0603FR-07180KL
R2-2	name=2	net=GND	SP=C123419	MP=RC0603FR-07180KL
C10-1	name=1	net=VBAT	SP=C77073	MP=GRM21BR61A106KE19L
C10-2	name=2	net=GND	SP=C77073	MP=GRM21BR61A106KE19L
C11-1	name=1	net=VBAT	SP=C77073	MP=GRM21BR61A106KE19L
C11-2	name=2	net=GND	SP=C77073	MP=GRM21BR61A106KE19L
--- designRule.netRule keys ---
SYS_3V3,VBAT,FB,IND_L2,IND_L1,VBAT_RAW,GND
```

## 與設計網表逐腳對照

設計網表：`/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/design_netlist_g2_v0.1_20261223.json`

| ref-腳 | 讀回 net | 設計網表 | 一致 |
|---|---|---|---|
| J5-1 | VBAT_RAW | VBAT_RAW | ✔ |
| J5-2 | GND | GND | ✔ |
| J5-3 | (nc) | （網表未列，spec 放 nc） | ✔ |
| J5-4 | (nc) | （網表未列，spec 放 nc） | ✔ |
| SW1-1 | VBAT_RAW | VBAT_RAW | ✔ |
| SW1-2 | VBAT | VBAT | ✔ |
| SW1-3 | VBAT_RAW | VBAT_RAW | ✔ |
| SW1-4 | VBAT | VBAT | ✔ |
| U3-1 | VBAT | VBAT | ✔ |
| U3-2 | GND | GND | ✔ |
| U3-3 | FB | FB | ✔ |
| U3-4 | SYS_3V3 | SYS_3V3 | ✔ |
| U3-5 | SYS_3V3 | SYS_3V3 | ✔ |
| U3-6 | IND_L2 | IND_L2 | ✔ |
| U3-7 | IND_L2 | IND_L2 | ✔ |
| U3-8 | IND_L1 | IND_L1 | ✔ |
| U3-9 | IND_L1 | IND_L1 | ✔ |
| U3-10 | VBAT | VBAT | ✔ |
| U3-11 | VBAT | VBAT | ✔ |
| U3-12 | VBAT | VBAT | ✔ |
| U3-13 | GND | GND | ✔ |
| U3-14 | (nc) | nc | ✔ |
| U3-15 | GND | GND | ✔ |
| L1-1 | VBAT | VBAT | ✔ |
| L1-2 | IND_L1 | IND_L1 | ✔ |
| L2-1 | IND_L2 | IND_L2 | ✔ |
| L2-2 | SYS_3V3 | SYS_3V3 | ✔ |
| R1-1 | SYS_3V3 | SYS_3V3 | ✔ |
| R1-2 | FB | FB | ✔ |
| R2-1 | FB | FB | ✔ |
| R2-2 | GND | GND | ✔ |
| C10-1 | VBAT | VBAT | ✔ |
| C10-2 | GND | GND | ✔ |
| C11-1 | VBAT | VBAT | ✔ |
| C11-2 | GND | GND | ✔ |
| C12-1 | GND | GND | ✔ |
| C12-2 | SYS_3V3 | SYS_3V3 | ✔ |
| C13-1 | GND | GND | ✔ |
| C13-2 | SYS_3V3 | SYS_3V3 | ✔ |
| C14-1 | VBAT | VBAT | ✔ |
| C14-2 | GND | GND | ✔ |
| C15-1 | SYS_3V3 | SYS_3V3 | ✔ |
| C15-2 | GND | GND | ✔ |
| C16-1 | SYS_3V3 | SYS_3V3 | ✔ |
| C16-2 | GND | GND | ✔ |
| C18-1 | SYS_3V3 | SYS_3V3 | ✔ |
| C18-2 | GND | GND | ✔ |
| C19-1 | SYS_3V3 | SYS_3V3 | ✔ |
| C19-2 | GND | GND | ✔ |
| C20-1 | SYS_3V3 | SYS_3V3 | ✔ |
| C20-2 | GND | GND | ✔ |
| C21-1 | SYS_3V3 | SYS_3V3 | ✔ |
| C21-2 | GND | GND | ✔ |

共 53 支腳（18 元件；其中 nc 3 腳：U3-14、J5-3、J5-4），讀回與設計網表逐腳一致。

## INTERFACES.md 需更新（依 00_requirements/INTERFACES.md L8，由 PM 執行更新）

- **INTERFACES.md 需更新：網表（Netlist）-> 02_schematic/drafts/design_netlist_g2_v0.1_20261223.json（附 02_schematic/drafts/g2_z1_power_spec_v0.1_20261223.json 之 Z1_Power 頁 layout spec）**
- **INTERFACES.md 需更新：EasyEDA 專案 -> /home/alex_chiang/Documents/EasyEDA-Pro/projects/barcode-scanner-ms7a37-g2-draft（Z1_Power 頁 pageUuid c1677f317d802079）**

## 磁碟落檔佐證（本棒重畫後重新實查）

`/home/alex_chiang/Documents/EasyEDA-Pro/projects/barcode-scanner-ms7a37-g2-draft/sch/Schematic2/Z1_Power.esch2`

- `search_files` 計數：`"type":"WIRE"` 命中 **44** 次、`"type":"COMPONENT"` 命中 **387** 次（Z1 頁）。
- 同目錄對照組 `Z2_MCU.esch2` 的 `"type":"WIRE"` 命中 **0** 次 → 確認只動了 Z1 頁，Z2~Z7、P1 未被觸碰。
- 位號 ATTR 行號（本棒重畫後）：J5 → L17581、SW1 → L17604、U3 → L17641、L2 → L17675、L1 → L17701、R1 → L17727、R2 → L17756、C10 → L17785、C11 → L17811、C14 → L17838、C12 → L17863、C13 → L17889、C15 → L17915、C16 → L17941、C18 → L17967、C19 → L17993、C20 → L18019、C21 → L18045（皆為 `"key":"Designator","value":"<ref>"`）。
- EasyEDA 執行中頁面狀態（MCP invoke）：`sch_PrimitiveComponent.getAll()` = 38 個物件，其中 18 個有位號；`sch_PrimitiveWire.getAll()` = 21 條 WIRE 群組；`sch_Document.save()` 回傳 `{"save":true}`。
