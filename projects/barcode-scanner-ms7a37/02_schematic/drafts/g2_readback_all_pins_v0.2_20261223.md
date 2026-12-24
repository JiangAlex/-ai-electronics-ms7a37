# G2 全腳位讀回與 ERC 原文 v0.2（草稿）

專案：barcode-scanner-ms7a37　關卡：**G2（Schematic、Datasheet、ERC）**　版本：v0.2　日期：2026-12-24　撰寫：ms7a37-rd（electronics-agent）
前置關卡：G1 已批准（PM／ms7a37-pm，2026-12-23）

> 本文件為草稿，非正式版；**本關（G2）未批准前不可畫正式 PCB。**
> **本版（第 19 棒）之重點**：Z1_Power／Z2_MCU／Z6_USBC_Charge 三頁**已實際重畫**（D-031 C24、D-035 D1、D-036 U1-8→CHG_STAT），**專案級 ERC 已重跑**，本文件之所有數值皆為本棒實測值，非引述前棒。

---

## §0 工具鏈、session、頁面與讀回方法

| 項目 | 內容 |
|---|---|
| EasyEDA 專案路徑 | `/home/alex_chiang/Documents/EasyEDA-Pro/projects/barcode-scanner-ms7a37-g2-draft` |
| session | `bca739a5-d0cc-44d1-9f58-f062f46ac297`（本棒實測有效；`session.list` 回 `status=alive`、`origin=user`、`title` 指向本專案） |
| 螢幕狀態 | `python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/eda_awake.py status` → `applies=True locked=False state=unlocked`（本棒開工前實測） |
| 讀回工具 | `python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/sch_check.py --session <sid> --page <pageUuid> --netlist <設計網表> --out <讀回檔>`（內部跑 `tools/easyeda/check.js`：`eda.sch_Netlist.getNetlist()`＋`eda.sch_Drc.check`） |
| ERC API | `eda.sch_Drc.check(false,false,true)`（清單）＋ `eda.sch_Drc.check(false,false,false)`（pass 旗標），經 MCP `easyeda_pro_call`（`path="invoke"`）專案級實測 |
| 畫圖工具 | `/home/alex_chiang/ai-electronics-ms7a37/tools/scripts/sch_draw.py`（各頁 `.result.json` 為其產出證據） |
| 權威設計網表 | `02_schematic/drafts/design_netlist_g2_v0.4_20261224.json`（meta.status＝已採用；`pins` **172 筆**／`nc` **33 筆**；＝D-029 基準 v0.2（166／34）＋ D-031 C24（＋2）＋ D-035 D1（＋3）＋ D-036 U1-8（＋1），nc 34−1＝33；**D1 腳號經實測修正**） |
| 已作廢網表 | `design_netlist_g2_v0.1_20261223.json`（174／34，含 J3-11～J3-18）依 D-029 作廢；`design_netlist_g2_v0.2_20261223.json`（166／34）為 D-029 指定之基準，已被 v0.3／v0.4 取代；`design_netlist_g2_v0.3_20261224.json`（172／33）為 D1 腳號錯誤版，**已被 v0.4 取代，不得取用** |
| 本棒（三頁重畫）之 spec 與結果 | Z1：`g2_z1_power_spec_v0.4_20261224.json`／`.result.json`｜Z2：`g2_z2_mcu_spec_v0.3_20261224.json`／`.result.json`｜Z6：`g2_z6_usbc_charge_spec_v0.3_20261224.json`／`.result.json`（**本棒重畫後之最新版本**） |
| 本棒（三頁重畫）之讀回檔 | `g2_z1_power_readback_v0.4_20261224.json`｜`g2_z2_mcu_readback_v0.4_20261224.json`｜`g2_z6_usbc_charge_readback_v0.4_20261224.json` |
| 未受本次補料影響之既有頁證據（仍有效） | Z3：`g2_z3_i2c_gauge_spec_v0.1_20261223.*`｜Z4：`g2_z4_scan_spec_v0.1_20261223.*`｜Z5：`g2_z5_sd_spec_v0.1_20261223.*`｜Z7：`g2_z7_j1_bridge_spec_v0.1_20261223.*`｜P1：`g2_p1_power_tree_spec_v0.1_20261223.*` |
| 已作廢之 Z1 舊版 | `g2_z1_power_spec_v0.1_20261223.*`（雙電感 L2 舊實作）**已作廢，不得取用**；`g2_z1_power_spec_v0.2_20261223.*`（單電感、補料前）已被 v0.4 取代 |

8 頁 pageUuid（與計畫 §2 分頁結構一致，本棒未更動頁名）：

| 頁名 | pageUuid |
|---|---|
| Z1_Power | `c1677f317d802079` |
| Z2_MCU | `6e23fe6e0cc2f803` |
| Z3_I2C_Gauge | `89f74db323637c89` |
| Z4_Scan | `f2abb3e1fe2df8f9` |
| Z5_SD | `60ac0ad7f39f5316` |
| Z6_USBC_Charge | `404619a237ad8c67` |
| Z7_J1_Bridge | `01f318a5db098846` |
| P1 | `09dcdfe0e697660a` |

---

## §1 專案級讀回原文（重畫後，45 顆元件、全部腳位）

> 來源：本棒（2026-12-24 第 19 棒）重畫 Z1／Z2／Z6 三頁後，以 `sch_check.py` 讀回**整個 EasyEDA 草稿專案**（8 頁合計）。空字串＝該腳未接（nc）。逐腳原始 JSON 見 `g2_z6_usbc_charge_readback_v0.4_20261224.json` 之 `readback.pinNets`（L18–L224，該次執行之輸出即整份專案讀回）。

```text
J5[1=VBAT_RAW,2=GND,3=,4=]
SW1[1=VBAT_RAW,2=VBAT,3=VBAT_RAW,4=VBAT]
U3[1=VBAT,2=GND,3=FB,4=SYS_3V3,5=SYS_3V3,6=$1N112,7=$1N112,8=$1N113,9=$1N113,10=VBAT,11=VBAT,12=VBAT,13=GND,14=,15=GND]
L1[1=$1N113,2=$1N112]
R1[1=SYS_3V3,2=FB]
R2[1=FB,2=GND]
C10[1=VBAT,2=GND]
C11[1=VBAT,2=GND]
C14[1=VBAT,2=GND]
C12[1=GND,2=SYS_3V3]
C13[1=GND,2=SYS_3V3]
C24[1=GND,2=SYS_3V3]
C15[1=SYS_3V3,2=GND]
C16[1=SYS_3V3,2=GND]
C18[1=SYS_3V3,2=GND]
C19[1=SYS_3V3,2=GND]
C20[1=SYS_3V3,2=GND]
C21[1=SYS_3V3,2=GND]
U1[1=GND,2=SYS_3V3,3=EN_MCU,4=TOUCH_INT,5=BL_PWM,6=TOUCH_RST,7=ALRT,8=CHG_STAT,9=SD_D0,10=SD_CMD,11=SCAN_TRIG_ESP,12=,13=USB_DM,14=USB_DP,15=,16=,17=,18=I2C_SCL,19=I2C_SDA,20=,21=,22=SD_CLK,23=SD_D3,24=,25=,26=PANEL_MOSI,27=BOOT,28=,29=,30=,31=,32=PANEL_RST,33=PANEL_SCLK,34=PANEL_DC,35=PANEL_CS,36=SCAN_TX_DIV,37=SCAN_TX_ESP,38=,39=,40=GND,41=GND]
R3[1=SYS_3V3,2=BOOT]
SW2[1=BOOT,2=GND]
R4[1=SYS_3V3,2=EN_MCU]
SW3[1=EN_MCU,2=GND]
C23[1=SYS_3V3,2=GND]
U4[1=GND,2=,3=VBAT_RAW,4=GND,5=ALRT,6=GND,7=I2C_SCL,8=I2C_SDA,9=GND]
C17[1=VBAT_RAW,2=GND]
R5[1=SYS_3V3,2=ALRT]
R6[1=SYS_3V3,2=I2C_SDA]
R7[1=SYS_3V3,2=I2C_SCL]
J2[1=SYS_3V3,2=GND,3=SCAN_TX,4=SCAN_TX_ESP,5=SCAN_TRIG,6=,7=,8=,9=,10=,11=,12=]
R9[1=SCAN_TX,2=SCAN_TX_DIV]
R10[1=SCAN_TX_DIV,2=GND]
R8[1=SCAN_TRIG_ESP,2=SCAN_TRIG]
J3[1=,2=SD_D3,3=SD_CMD,4=SYS_3V3,5=SD_CLK,6=GND,7=SD_D0,8=,9=SD_DET,10=GND]
R11[1=SYS_3V3,2=SD_D3]
R12[1=SYS_3V3,2=SD_DET]
J4[13=GND,14=GND,15=GND,16=GND,B8=,B7=USB_DM,B6=USB_DP,B5=USB_CC2,B4A9=USB_VBUS,B1A12=GND,A8=,A7=USB_DM,A6=USB_DP,A5=USB_CC1,A4B9=USB_VBUS,A1B12=GND]
U2[1=CHG_STAT,2=GND,3=VBAT,4=USB_VBUS,5=$6N65]
R13[1=USB_CC1,2=GND]
R14[1=USB_CC2,2=GND]
R15[1=SYS_3V3,2=CHG_STAT]
R16[1=$6N65,2=GND]
C22[1=USB_VBUS,2=GND]
D1[1=USB_DM,2=USB_DP,3=GND]
J6[1=SYS_3V3,2=GND,3=PANEL_SCLK,4=PANEL_MOSI,5=PANEL_CS,6=PANEL_DC,7=PANEL_RST,8=BL_PWM,9=I2C_SDA,10=I2C_SCL,11=TOUCH_INT,12=TOUCH_RST,13=GND,14=GND,15=,16=,17=,18=,19=,20=]
```

### §1.1 讀回統計（本棒實測值，重畫後）

| 項目 | 數值 |
|---|---|
| 元件總數 | **45**（8 頁合計；P1 頁 0 元件） |
| 元件腳位總數 | **207** |
| 已接網路腳位 | **172** |
| 未接（空網路）腳位 | **35** |
| 網路數 | **37** |
| 單點網路（僅 1 支腳） | **0** |
| 一腳多網路 | **0** |
| `GLOBALNETSHORTED` | **0** |

> 統計來源：本棒以 MCP `easyeda_pro_call`（`path="invoke"`）對整個草稿專案執行 `eda.sch_Netlist.getNetlist()` 之統計運算，回傳 `parts=45`、`pins_total=207`、`pins_connected=172`、`pins_unconnected=35`、`nets_total=37`、`single_point_nets=[]`、`multi_net_pin={}`。

### §1.2 35 支未接腳（nc）清單（實測）

```text
J5-3, J5-4,
U3-14,
U1-12, U1-15, U1-16, U1-17, U1-20, U1-21, U1-24, U1-25,
U1-28, U1-29, U1-30, U1-31, U1-38, U1-39,
U4-2,
J2-6, J2-7, J2-8, J2-9, J2-10, J2-11, J2-12,
J3-1, J3-8,
J4-A8, J4-B8,
J6-15, J6-16, J6-17, J6-18, J6-19, J6-20
```

- 設計網表 v0.4 之 `nc` 清單為 **33 筆**（`design_netlist_g2_v0.4_20261224.json` L88–L97）。讀回未接 35 支 − 網表 nc 33 筆 ＝ **`J5-3`、`J5-4`** 兩支：依 **D-033**，此二腳刻意不列於網表 `pins`／`nc`，故不算差異（`sch_check.py` 之 `WHITELIST_UNDECLARED` 已白名單化，本棒三頁讀回皆回 `diff_count=0`）。
- **D-036 已落地**：`U1-8` 由 nc 改為 **CHG_STAT**，本棒讀回 `U1-8`＝`CHG_STAT`（已接）。

### §1.3 網路名稱一致性（讀回 ↔ 設計網表 v0.4）

| 項目 | 數值／說明 |
|---|---|
| 設計網表 v0.4 具名網路數 | **37** |
| EasyEDA 讀回網路數 | **37** |
| 差異 | 讀回有 3 個 EasyEDA 自動內部編號網路 `$1N112`／`$1N113`／`$6N65`，分別對應網表之 `IND_L2`／`IND_L1`／`CHG_PROG`（該三者在各頁 spec 的 `external` 清單外，改以頁內實體導線連接，EasyEDA 自動命名；**拓撲等價，網路數不變**）。前棒的名稱（`$2N88`／`$2N89`／`$7N38`）已因重畫而改變，屬 EasyEDA 內部自動編號，非設計差異 |
| 各網路腳數（實測） | GND:47、SYS_3V3:25、VBAT:10、VBAT_RAW:5、USB_DM:4、USB_DP:4、I2C_SCL:4、I2C_SDA:4、USB_VBUS:4、FB:3、`$1N112`:3、`$1N113`:3、EN_MCU:3、ALRT:3、CHG_STAT:3、SD_D3:3、BOOT:3、SCAN_TX_DIV:3、TOUCH_INT:2、BL_PWM:2、TOUCH_RST:2、SD_D0:2、SD_CMD:2、SCAN_TRIG_ESP:2、SD_CLK:2、PANEL_MOSI:2、PANEL_RST:2、PANEL_SCLK:2、PANEL_DC:2、PANEL_CS:2、SCAN_TX_ESP:2、SCAN_TX:2、SCAN_TRIG:2、SD_DET:2、USB_CC2:2、USB_CC1:2、`$6N65`:2 |

---

## §2 各頁讀回內容（Z1～Z7、P1 全 8 頁）

> **本棒重畫之三頁（Z1／Z2／Z6）**：讀回原文與 ERC 逐頁存於 `g2_z1_power_readback_v0.4_20261224.json`、`g2_z2_mcu_readback_v0.4_20261224.json`、`g2_z6_usbc_charge_readback_v0.4_20261224.json`（各檔 `readback.pinNets` 為整份專案讀回，`diffs`＝`[]`、`diff_count`＝0）。
> **未受補料影響之五頁**：Z5／Z6 舊分頁讀回檔與 Z7／P1 分頁讀回檔仍為有效歷史證據（Z6 舊檔之數值已被本棒重畫取代）。

| 頁 | 該頁元件（EasyEDA 讀回） | 該頁腳數 | 讀回一致性 | 該頁 result.json（**本棒使用之版本**） | `ok`／`persist`／`consistent`／`problems` |
|---|---|---|---|---|---|
| Z1_Power | J5, SW1, U3, L1, R1, R2, C10, C11, C12, C13, C14, C15, C16, C18, C19, C20, C21, **C24**（18 顆） | 53（50 接 + 3 nc：J5-3／J5-4／U3-14） | **與網表 v0.4 一致（diff_count=0）**；D-031 之 C24 已落地 | `g2_z1_power_spec_v0.4_20261224.result.json`（nets 7／wires 55／power 3／ground 17／labels 2／region [435,2710,1580,3240]） | ok=true／persist=ok／consistent=ok／problems=[]／pins_not_in_spec=[]／polarity=[] |
| Z2_MCU | U1, R3, SW2, R4, SW3, C23（6 顆） | 51（37 接 + 14 nc） | **與網表 v0.4 一致（diff_count=0）**；D-036 之 U1-8＝CHG_STAT 已落地 | `g2_z2_mcu_spec_v0.3_20261224.result.json`（nets 25／wires 41／power 2／ground 6／labels 23／region [2390,2850,2950,3275]） | ok=true／persist=ok／consistent=ok／problems=[]／pins_not_in_spec=[]／polarity=[] |
| Z3_I2C_Gauge | U4, C17, R5, R6, R7（5 顆） | 17（16 接 + 1 nc：U4-2） | 與網表一致 | `g2_z3_i2c_gauge_spec_v0.1_20261223.result.json` | ok=true／persist=ok／consistent=ok／problems=[] |
| Z4_Scan | J2, R9, R10, R8（4 顆） | 18（11 接 + 7 nc） | 與網表一致 | `g2_z4_scan_spec_v0.1_20261223.result.json` | ok=true／persist=ok／consistent=ok／problems=[] |
| Z5_SD | J3, R11, R12（3 顆） | 14（12 接 + 2 nc：J3-1／J3-8） | 與網表一致 | `g2_z5_sd_spec_v0.1_20261223.result.json` | ok=true／persist=ok／consistent=ok／problems=[] |
| Z6_USBC_Charge | J4, U2, R13, R14, R15, R16, C22, **D1**（8 顆） | 34（32 接 + 2 nc：J4-A8／J4-B8） | **與網表 v0.4 一致（diff_count=0）**；D-035 之 D1 已落地 | `g2_z6_usbc_charge_spec_v0.3_20261224.result.json`（nets 10／wires 40／power 3／ground 12／labels 6／region [390,2620,1445,3580]） | ok=true／persist=ok／consistent=ok／problems=[]／pins_not_in_spec=[]／polarity=[D1: IO1=USB_DM, IO2=USB_DP, GND=GND] |
| Z7_J1_Bridge | J6（1 顆） | 20（14 接 + 6 nc） | 與網表一致 | `g2_z7_j1_bridge_spec_v0.1_20261223.result.json` | ok=true／persist=ok／consistent=ok／problems=[] |
| P1 | 無元件（僅網路旗標與說明文字） | 0 | 不適用 | `g2_p1_power_tree_spec_v0.1_20261223.result.json` | ok=true／consistent.ok=true／problems=[]／wireCount=0 |

### §2.1 逐頁重點讀回（重畫後判讀）

**Z1_Power（U3 TPS63020 ＋ 單電感 L1 ＋ 3×22 µF，D-031 落地）**
- 讀回：`U3-6`=`U3-7`=`$1N112`（＝網表 IND_L2）、`U3-8`=`U3-9`=`$1N113`（＝網表 IND_L1）、`L1-1`=`$1N113`、`L1-2`=`$1N112` → **單顆 L1 跨接 L1 腳與 L2 腳之間，全專案查無 L2 元件** → 符合 D-028。
- `U3-1`＝VBAT（VINA）、`U3-2`＝GND、`U3-3`＝FB、`U3-4`／`U3-5`＝SYS_3V3（VOUT）、`U3-10`／`U3-11`／`U3-12`＝VBAT（VIN／EN）、`U3-13`／`U3-15`＝GND（PGND＋EP）、`U3-14`＝nc（PG）。
- `R1-1`＝SYS_3V3／`R1-2`＝FB、`R2-1`＝FB／`R2-2`＝GND → 分壓 1 MΩ／180 kΩ。
- **D-031 落地實證**：`C12-1`＝GND／`C12-2`＝SYS_3V3、`C13-1`＝GND／`C13-2`＝SYS_3V3、**`C24-1`＝GND／`C24-2`＝SYS_3V3** → **輸出電容實體為 3 顆 22 µF（C12／C13／C24）**，全部 C19704（22 µF 0805）。讀回檔原文：`g2_z1_power_readback_v0.4_20261224.json` L57–L58。
- 其餘電容：`C10`／`C11`／`C14`＝VBAT–GND（10 µF）、`C15`／`C16`／`C18`／`C19`／`C20`／`C21`＝SYS_3V3–GND（0.1 µF）。

**Z2_MCU（U1 ESP32-S3-WROOM-1-N16R8）**
- 讀回 41 腳全部：**`U1-8`＝`CHG_STAT`（D-036 落地，原為 nc）**；nc 清單為 U1-12／15／16／17／20／21／24／25／28／29／30／31／38／39（14 支，較前棒少 1 支＝U1-8 已轉為已接）。
- `U1-1`／`U1-40`／`U1-41`＝GND（含 EPAD 腳 41）、`U1-2`＝SYS_3V3、`U1-3`＝EN_MCU。
- `R4-1`＝SYS_3V3／`R4-2`＝EN_MCU（10 kΩ 上拉）、`SW3-1`＝EN_MCU／`SW3-2`＝GND → EN 不懸空。
- `R3-1`＝SYS_3V3／`R3-2`＝BOOT（10 kΩ）、`SW2-1`＝BOOT／`SW2-2`＝GND、`C23`＝SYS_3V3–GND（10 µF）。
- CHG_STAT 網路腳數由 2（U2-1、R15-2）增為 **3**（U2-1、R15-2、U1-8）→ 韌體可讀充電狀態。

**Z3_I2C_Gauge（U4 MAX17048G+T10）**
- 讀回：`U4-1`=GND、`U4-2`=nc、`U4-3`=VBAT_RAW、`U4-4`=GND、`U4-5`=ALRT、`U4-6`=GND、`U4-7`=I2C_SCL、`U4-8`=I2C_SDA、`U4-9`=GND（EP）。
- `R6-1`＝SYS_3V3／`R6-2`＝I2C_SDA、`R7-1`＝SYS_3V3／`R7-2`＝I2C_SCL（各 2.2 kΩ，C114662）、`R5`＝SYS_3V3→ALRT（10 kΩ）、`C17`＝VBAT_RAW–GND（0.1 µF）。

**Z4_Scan（J2 掃碼模組介面 ＋ 分壓預留）**
- 讀回：`J2-1`=SYS_3V3、`J2-2`=GND、`J2-3`=SCAN_TX、`J2-4`=SCAN_TX_ESP、`J2-5`=SCAN_TRIG；`J2-6`～`J2-12`=nc（7 支）。
- `R9-1`=SCAN_TX／`R9-2`=SCAN_TX_DIV、`R10-1`=SCAN_TX_DIV／`R10-2`=GND（分壓預留，10 kΩ×2）、`R8-1`=SCAN_TRIG_ESP／`R8-2`=SCAN_TRIG（1 kΩ 串聯）。

**Z5_SD（J3 microSD 卡座）**
- 讀回 10 腳：`J3-1`=nc、`J3-2`=SD_D3、`J3-3`=SD_CMD、`J3-4`=SYS_3V3、`J3-5`=SD_CLK、`J3-6`=GND、`J3-7`=SD_D0、`J3-8`=nc、`J3-9`=SD_DET、`J3-10`=GND。`R11`=SYS_3V3→SD_D3、`R12`=SYS_3V3→SD_DET（各 10 kΩ）。

**Z6_USBC_Charge（J4 USB-C 母座 ＋ U2 MCP73831 ＋ D1 ESD 陣列，D-035 落地）**
- 讀回：`J4-A1B12`=GND、`J4-B1A12`=GND、`J4-A4B9`=USB_VBUS、`J4-B4A9`=USB_VBUS、`J4-A5`=USB_CC1、`J4-B5`=USB_CC2、`J4-A6`/`J4-B6`=USB_DP、`J4-A7`/`J4-B7`=USB_DM、`J4-13`～`J4-16`=GND、`J4-A8`/`J4-B8`=nc（SBU）。
- `U2-1`=CHG_STAT、`U2-2`=GND、`U2-3`=VBAT、`U2-4`=USB_VBUS、`U2-5`=`$6N65`（＝網表 `CHG_PROG`，與 `R16-1` 同一網路）；`R16-2`=GND（Rs 2.2 kΩ）、`R13`/`R14`=USB_CC1／USB_CC2→GND（5.1 kΩ）、`R15`=SYS_3V3→CHG_STAT（10 kΩ）、`C22`=USB_VBUS–GND（4.7 µF）。
- **D-035 落地實證（D1 腳號以 EasyEDA 符號實測為準）**：讀回 **`D1-1`＝`USB_DM`、`D1-2`＝`USB_DP`、`D1-3`＝`GND`**（原文：`g2_z6_usbc_charge_readback_v0.4_20261224.json` L202–L204）。`sch_draw.py` 之 polarity 檢查回 `D1: IO1=USB_DM, IO2=USB_DP, GND=GND`，與網表 v0.4 一致 → **USB 資料線未接地，短路風險已解除**（v0.3 網表之 D1-2=GND／D1-3=USB_DP 為錯誤，已作廢）。
- USB_DM 網路腳數由 3 增為 **4**（J4-A7、J4-B7、D1-1、U1-13）；USB_DP 網路腳數由 3 增為 **4**（J4-A6、J4-B6、D1-2、U1-14）。

**Z7_J1_Bridge（J6 跨板連接器 20 腳）**
- 讀回：`J6-1`=SYS_3V3、`J6-2`=GND、`J6-3`=PANEL_SCLK、`J6-4`=PANEL_MOSI、`J6-5`=PANEL_CS、`J6-6`=PANEL_DC、`J6-7`=PANEL_RST、`J6-8`=BL_PWM、`J6-9`=I2C_SDA、`J6-10`=I2C_SCL、`J6-11`=TOUCH_INT、`J6-12`=TOUCH_RST、`J6-13`/`J6-14`=GND；`J6-15`～`J6-20`=nc（6 支）。

**P1（電源樹說明頁，0 元件）**
- 讀回：該頁無元件，僅 5 個網路旗標（`VBAT_RAW`／`USB_VBUS`／`SYS_3V3`／`VBAT`／`GND`），`wireCount`=0，未新增、未改名、未刪除任何網路。

---

## §3 ERC（`eda.sch_Drc.check`）原文

> **本節為「ERC 實際執行」之證據。** 下列數值為本棒（2026-12-24 第 19 棒，**重畫三頁之後**）以 MCP `easyeda_pro_call`（`path="invoke"`）實讀回之**原值**，非引述他人報告。
>
> **重要：EasyEDA 的 `sch_Drc.check` 回傳的是「整個專案」層級的檢查結果，不是單頁結果**；下列 bySheet 分布是依 `primitives[].sheet` 欄位再切分出來的頁別歸屬，**不是 EasyEDA 提供的頁級 API**。

### §3.1 專案級 ERC 原文（2026-12-24 第 19 棒實測，重畫後）

```json
{
  "ercTotal": 41,
  "erc_error_count": 0,
  "erc_warn_count": 41,
  "shorted": 0,
  "byRule": { "OBJECTOUTSIDESHEET": 41 },
  "ercPass": true,
  "scope": "project-level"
}
```

| 欄位 | 值 | 說明 |
|---|---|---|
| `ercPass`（`check(false,false,false)`） | **true** | EasyEDA 判定無 error 級違規 |
| `ercTotal`（`check(false,false,true)`） | **41** | **專案級**總筆數（8 頁合計，重畫後） |
| error 級筆數 | **0** | 全部 41 筆之 `type` 均為 `warn` |
| 規則分布 | **僅 `OBJECTOUTSIDESHEET` 1 種** | 無 `GLOBALNETSHORTED`、無 `NOCONNECT`、無 `PIN_NOT_CONNECTED` |
| `shorted`（`GLOBALNETSHORTED`） | **0** | 無任何網路互短 |

> **與前棒數值之差（誠實記錄）**：前棒（第 18 棒）專案級 `ercTotal` ＝ **144**；本棒重畫三頁後為 **41**。差額 103 筆來自 Z1（59→0）、Z2（44→0）兩頁重畫後元件與網路旗標已移入圖框內，`OBJECTOUTSIDESHEET` 相應減少。此為**版面改善**，非接線變動；error 級兩次皆為 0、shorted 皆為 0。

### §3.2 bySheet 分布（依 `primitives[].sheet` 切分，本棒實測）

| sheet（pageUuid） | 頁名 | OBJECTOUTSIDESHEET 筆數 |
|---|---|---|
| `c1677f317d802079` | Z1_Power | **0**（重畫後） |
| `6e23fe6e0cc2f803` | Z2_MCU | **0**（重畫後） |
| `89f74db323637c89` | Z3_I2C_Gauge | 21 |
| `f2abb3e1fe2df8f9` | Z4_Scan | 15 |
| `09dcdfe0e697660a` | P1 | 5 |
| `60ac0ad7f39f5316` | Z5_SD | 0 |
| `404619a237ad8c67` | Z6_USBC_Charge | 0 |
| `01f318a5db098846` | Z7_J1_Bridge | 0 |
| — | 合計 | **41** |

> 合計 21＋15＋5＝41，與專案級 `ercTotal` 41 一致（計畫要求之 bySheet 合計＝專案級總數 ✔）。

### §3.3 各頁 `.result.json` 內之 ERC 欄位

| 檔 | 欄位 | 值 |
|---|---|---|
| `g2_z1_power_spec_v0.4_20261224.result.json`（末段 `erc`／`ercPass`／`readback`） | `erc.scope` / `ercTotal` / `ercRules` / `erc_error_count` / `erc_warn_count` / `shorted` / `bySheet_for_this_page` | project-level / 41 / `["warn:OBJECTOUTSIDESHEET"]` / 0 / 41 / 0 / 0 |
| `g2_z2_mcu_spec_v0.3_20261224.result.json`（末段同上） | 同上 | project-level / 41 / 同上 / 0 / 41 / 0 / 0 |
| `g2_z6_usbc_charge_spec_v0.3_20261224.result.json`（末段同上） | 同上 | project-level / 41 / 同上 / 0 / 41 / 0 / 0 |
| `g2_z3_i2c_gauge_spec_v0.1_20261223.result.json` L79–L89 | 同上 | project-level / 41 / 同上 / 0 / 41 / 0 / 21 |
| `g2_z4_scan_spec_v0.1_20261223.result.json` L73–L83 | 同上 | project-level / 41 / 同上 / 0 / 41 / 0 / 15 |
| `g2_z5_sd_spec_v0.1_20261223.result.json` L62–L72 | 同上 | project-level / 41 / 同上 / 0 / 41 / 0 / 0 |
| `g2_z7_j1_bridge_spec_v0.1_20261223.result.json` L54–L64 | 同上 | project-level / 41 / 同上 / 0 / 41 / 0 / 0 |
| `g2_p1_power_tree_spec_v0.1_20261223.result.json` L32–L49 | 同上 | project-level / 41 / 同上 / 0 / 41 / 0 / 5 |

> **頁級欄位不適用之依據（計畫 V5 對應說明）**：EasyEDA Pro 之 `sch_Drc.check` **無頁級 API**（僅能對整個專案執行），故「每頁各自量測」在工具層不可得。**本棒已將同一份「重畫後之專案級實測值」（41／`["warn:OBJECTOUTSIDESHEET"]`／error 0／warn 41／shorted 0）補入全部 8 頁之 `.result.json`** 的 `erc` 區塊，並以 `erc.scope`＝`project-level` 與 `bySheet_for_this_page` 標明頁別歸屬筆數；Z1／Z2／Z6 三頁另由 `sch_draw.py` 本棒產出，其 `erc` 區塊由本棒以同一份實測值補入。**前棒（重畫前）之 144 保留於各檔之 `redispatch_verification_20261224` 歷史區塊與 `note` 欄，未刪改**（Z3／Z4 兩頁之頁別筆數 21／15 於本棒實測仍為 21／15，未受影響）。8 頁之 `.result.json` 全部具備 `problems` 欄位（皆為 `[]`）、`ercPass`＝true。

### §3.4 與更早批次紀錄之差異（誠實記錄）

- Z5／Z6 兩份分頁讀回檔（`g2_readback_all_pins_z5_v0.1_20261223.md` L62、`g2_readback_all_pins_z6_v0.1_20261223.md` L106）記錄的當時值為 `ercCount`＝147、規則含 `OBJECTOUTSIDESHEET` ＋ `SHOWDANDLING`（10 筆）。
- 第 18 棒實測為 144 筆、僅 `OBJECTOUTSIDESHEET`；**本棒（第 19 棒）重畫後實測為 41 筆、僅 `OBJECTOUTSIDESHEET`**。
- **本文件採用本棒實測值 41 為準**；歷史數值 144／147 保留於各 `.result.json` 與分頁讀回檔，未刪改。

### §3.5 判讀（摘要；完整逐條判讀見交付物 1 §6）

- **41 筆全部為 warning，0 error、0 net short。** 每筆規則皆為 `OBJECTOUTSIDESHEET`（元件或網路圖元落在 sheet 圖框之外）。
- 涉及物件（bySheet 切分）：**Z3_I2C_Gauge（21）**＝元件名 C17、R5、R6、R7、U4（5）＋ 網路名 SYS_3V3、GND×5、`$3N1`、VBAT_RAW、ALRT、I2C_SCL、I2C_SDA、`$3N9`～`$3N13`；**Z4_Scan（15）**＝元件名 R9、R10、R8、J2（4）＋ 網路名 SYS_3V3、GND×2、SCAN_TX、SCAN_TRIG、SCAN_TX_DIV、`$4N5`、SCAN_TX_ESP、SCAN_TRIG_ESP、`$4N8`、`$4N9`；**P1（5）**＝網路名 VBAT_RAW、USB_VBUS、SYS_3V3、VBAT、GND。
- **判讀結論**：`OBJECTOUTSIDESHEET` 為**版面／圖框座標**問題，**非接線錯誤**（每一筆的元件／網路其接線關係皆已在 §1／§2 驗證正確）。處理方式見交付物 1 §6。
- **Z1／Z2 重畫後頁別筆數由 59／44 降為 0／0**，屬版面改善。

---

## §4 與設計網表的三項自檢（期望 0）

| 自檢項目 | 判準 | 實測 | 結果 |
|---|---|---|---|
| **一腳多網路** | 同一支腳同時出現在 2 條以上網路 | **0**（172 支已接腳 ↔ 172 個唯一 `ref-pin` 鍵，一對一；`multi_net_pin={}`） | **0 ✔** |
| **單點網路** | 只有 1 支腳的網路 | **0**（最小網路腳數 = 2；`single_point_nets=[]`） | **0 ✔** |
| **NC ∩ 已接腳** | 同一支腳同時列於 `nc` 與已接網路 | **0**（網表 `nc` 33 筆 ＋ 依 D-033 未宣告之 `J5-3`／`J5-4` ＝ 讀回未接 35 筆，兩集合不相交；`nc_connected=[]`） | **0 ✔** |

> **逐腳比對（本棒三頁讀回）**：Z1／Z2／Z6 三份讀回檔之 `diffs` 皆為 `[]`、`diff_count` 皆為 **0**，且 `notes` 僅 5 條皆為非差異說明（D-033 之 J5-3／J5-4 二則，以及 IND_L2／IND_L1／CHG_PROG 三個頁內私有網路因無網路標籤而被 EasyEDA 自動命名，連線正確）。

---

## §5 未驗證事項（本檔）

1. **J3（microSD 卡座 C2680620／Würth 693071010811）10 腳對應為推定**，未取得原廠腳位圖（we-online／mouser 原廠 PDF 取用回 Access Denied）。依據：`g2_readback_all_pins_z5_v0.1_20261223.md` L112。
2. **J3 是否實具卡片偵測腳未確認**（替代料 C7498123 庫參數 `Additional Card Detection Pins: No` 與其符號 SWITCH 腳矛盾）。依據：同上 L113。
3. **R11／R12 之 10 kΩ 值為 Tier C 慣例值**，無 datasheet 計算依據。依據：同上 L114。
4. **D1 之 EasyEDA 庫欄位 `Supplier Footprint`／`Footprint` 本棒未重查**（腳號已實測確認：1=IO1／2=IO2／3=GND）；封裝依元件庫存證為 SC-70-3。依據：`logs/verify/d1_pin_findings_20261224.md`。
5. **圖框尺寸未全數調整**：本棒重畫後專案級仍有 41 筆 `OBJECTOUTSIDESHEET` warning 未消除（Z3 21、Z4 15、P1 5），屬版面座標問題，非接線錯誤。
6. **U3 腳 12（EN）接 VBAT、腳 13（PS/SYNC）接 GND 之極性與條件未對 datasheet 驗證**（PM 疑慮，見 `DECISIONS.md` D-028／D-032 段之既有記錄）。
7. **Waveshare ESP32-S3-Touch-LCD-2.8 整板之對外接腳定義與供電條件未驗證**（G1 移交項 G2-4；D-034 已裁示暫定 20 腳）。
8. **QL3301L 探針三項**（TX 閘置電位／3.3 V 下成功率與距離／3.3 V 下掃碼工作電流）待實測探針。
9. **觸控 CST328 之 I²C 位址未驗證**（若＝0x6C 須回本專案重裁 D-014；D-037 已裁示）。
10. **本棒未關閉 EasyEDA session**（`bca739a5-d0cc-44d1-9f58-f062f46ac297`，`origin=user`，不可由 agent 強制關閉）；交棒 pcb-agent 前由下一棒或 PM 統一處理。

---

（以上為本關交付物 2 之全部內容。所有數值均來自本棒實測原文或既有 `.result.json` 欄位；未執行者一律標「未驗證」。）
