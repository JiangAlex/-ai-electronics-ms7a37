# G2 全腳讀回證據 — 頁面 Z7_J1_Bridge（uuid 01f318a5db098846）

- 專案路徑：/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37
- EasyEDA 專案：/home/alex_chiang/Documents/EasyEDA-Pro/projects/barcode-scanner-ms7a37-g2-draft
- session：657f7ca9-e50c-4337-923a-ea0ad51e76e8
- 頁面 UUID：01f318a5db098846（頁名 Z7_J1_Bridge）
- 讀回方式：easyeda_pro_call，path="invoke"，codeFile=02_schematic/drafts/readback_pins.js，
  args={"page":"01f318a5db098846"}。腳本先 dmt_EditorControl.openDocument(page)，
  再 sch_Document.waitForAllDocsConsistent({timeoutMs:60000})，然後
  `JSON.parse(await eda.sch_Netlist.getNetlist())`，逐元件列出 Designator／Supplier Part／
  LCSC Part Name／Footprint／Symbol／Device／每一腳的 pin name 與 net，
  並呼叫 `sch_Drc.check(false,false,true)` 取 ERC 清單。
- 本批次（g2-z7p1-batch4）讀回日期：2026-12-24

---

## 1. 本批次讀回摘要（原文節錄）

```json
{
  "page": "01f318a5db098846",
  "netlistVersion": "2.0.0",
  "componentCount": 43,
  "ercTotal": 144,
  "ercRules": ["warn:OBJECTOUTSIDESHEET"]
}
```

- `componentCount: 43` 為**整份專案**（8 頁）之元件總數；本頁 Z7_J1_Bridge 的實體元件只有 **J6**。
- `ercTotal: 144`，規則僅 `warn:OBJECTOUTSIDESHEET`（物件落在 sheet 框外，版面座標警告），
  **error 級 0 筆**；無 `GLOBALNETSHORTED`（shorted = 0）。

## 2. 本批次 J6 逐腳讀回原文（`sch_Netlist.getNetlist()` 原文節錄）

```json
{
  "designator": "J6",
  "supplierPart": "C7497835",
  "partName": "SBH11-PBPC-D10-RA-BK",
  "footprint": "TH-2X10P,P=2.54mm",
  "symbol": "ef707e1c27806872",
  "device": "08086c6641d9b8e6",
  "pinCount": 20,
  "pins": [
    {"pin": "1",  "net": "SYS_3V3"},
    {"pin": "2",  "net": "GND"},
    {"pin": "3",  "net": "PANEL_SCLK"},
    {"pin": "4",  "net": "PANEL_MOSI"},
    {"pin": "5",  "net": "PANEL_CS"},
    {"pin": "6",  "net": "PANEL_DC"},
    {"pin": "7",  "net": "PANEL_RST"},
    {"pin": "8",  "net": "BL_PWM"},
    {"pin": "9",  "net": "I2C_SDA"},
    {"pin": "10", "net": "I2C_SCL"},
    {"pin": "11", "net": "TOUCH_INT"},
    {"pin": "12", "net": "TOUCH_RST"},
    {"pin": "13", "net": "GND"},
    {"pin": "14", "net": "GND"},
    {"pin": "15", "net": ""},
    {"pin": "16", "net": ""},
    {"pin": "17", "net": ""},
    {"pin": "18", "net": ""},
    {"pin": "19", "net": ""},
    {"pin": "20", "net": ""}
  ]
}
```

## 3. 與設計網表逐腳比對

設計網表：`/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/design_netlist_g2_v0.1_20261223.json`

| 腳 | 讀回 net | 設計網表 | 一致 |
|---|---|---|---|
| J6-1 | SYS_3V3 | SYS_3V3 | 是 |
| J6-2 | GND | GND | 是 |
| J6-3 | PANEL_SCLK | PANEL_SCLK | 是 |
| J6-4 | PANEL_MOSI | PANEL_MOSI | 是 |
| J6-5 | PANEL_CS | PANEL_CS | 是 |
| J6-6 | PANEL_DC | PANEL_DC | 是 |
| J6-7 | PANEL_RST | PANEL_RST | 是 |
| J6-8 | BL_PWM | BL_PWM | 是 |
| J6-9 | I2C_SDA | I2C_SDA | 是 |
| J6-10 | I2C_SCL | I2C_SCL | 是 |
| J6-11 | TOUCH_INT | TOUCH_INT | 是 |
| J6-12 | TOUCH_RST | TOUCH_RST | 是 |
| J6-13 | GND | GND | 是 |
| J6-14 | GND | GND | 是 |
| J6-15～J6-20 | （空） | nc | 是（6 腳皆無網路） |

**結論：J6 全部 20 腳逐腳與設計網表一致；無多腳、無缺腳。**
符號腳位實查（`sch_draw.py --page 01f318a5db098846 --pins C7497835`，2026-12-24 實跑）：
C7497835 之符號實有 20 腳（1～20），rot 0 時奇數腳 1/3/5/…/19 在左（leaves=left）、
偶數腳 2/4/…/20 在右（leaves=right），與網表腳號一一對應。
（腳位實查輸出存檔：`/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/z7_j6_pins_20261224.json`）

## 4. 同次讀回之全專案元件逐腳清單（跨頁對照用）

| 位號 | 料號 | 名稱 | 封裝 | 腳數 | 每腳 net |
|---|---|---|---|---|---|
| C10 | C77073 | 10uF ±10% 10V | 0805 | 2 | 1→VBAT；2→GND |
| C11 | C77073 | 10uF ±10% 10V | 0805 | 2 | 1→VBAT；2→GND |
| C12 | C19704 | 22uF ±20% 10V | 0805 | 2 | 1→GND；2→SYS_3V3 |
| C13 | C19704 | 22uF ±20% 10V | 0805 | 2 | 1→GND；2→SYS_3V3 |
| C14 | C54916820 | 10uF ±20% 10V | 0805 | 2 | 1→VBAT；2→GND |
| C15 | C1591 | 100nF ±10% 50V | 0603 | 2 | 1→SYS_3V3；2→GND |
| C16 | C1591 | 100nF ±10% 50V | 0603 | 2 | 1→SYS_3V3；2→GND |
| C17 | C1591 | 100nF ±10% 50V | 0603 | 2 | 1→VBAT_RAW；2→GND |
| C18 | C1591 | 100nF ±10% 50V | 0603 | 2 | 1→SYS_3V3；2→GND |
| C19 | C1591 | 100nF ±10% 50V | 0603 | 2 | 1→SYS_3V3；2→GND |
| C20 | C1591 | 100nF ±10% 50V | 0603 | 2 | 1→SYS_3V3；2→GND |
| C21 | C1591 | 100nF ±10% 50V | 0603 | 2 | 1→SYS_3V3；2→GND |
| C22 | C162418 | 4.7uF ±20% 25V | 0805 | 2 | 1→USB_VBUS；2→GND |
| C23 | C77073 | 10uF ±10% 10V | 0805 | 2 | 1→SYS_3V3；2→GND |
| J2 | C55020531 | 1x12P 间距:2.54mm 直插 | 插件,P=2.54mm | 12 | 1→SYS_3V3；2→GND；3→SCAN_TX；4→SCAN_TX_ESP；5→SCAN_TRIG；6～12→(空) |
| J3 | C2680620 | 拔插式 MicroSD卡(TF卡) | SMD | 10 | 1→(空)；2→SD_D3；3→SD_CMD；4→SYS_3V3；5→SD_CLK；6→GND；7→SD_D0；8→(空)；9→SD_DET；10→GND |
| J4 | C7469031 | USB616FC-C2014208 | USB-SMD_16Pin | 16 | 13=GND→GND；14=GND→GND；15=GND→GND；16=GND→GND；A1B12=GND→GND；A4B9=VBUS→USB_VBUS；A5=CC1→USB_CC1；A6=DP1→USB_DP；A7=DN1→USB_DM；A8=SBU1→(空)；B1A12=GND→GND；B4A9=VBUS→USB_VBUS；B5=CC2→USB_CC2；B6=DP2→USB_DP；B7=DN2→USB_DM；B8=SBU2→(空) |
| J5 | C2842697 | PH2.0 卧贴连接器 2P | SMD-2_8.65X10.0X2.0P | 4 | 1→VBAT_RAW；2→GND；3→(空)；4→(空) |
| **J6（本頁）** | **C7497835** | **SBH11-PBPC-D10-RA-BK** | **TH-2X10P,P=2.54mm** | **20** | **見 §2** |
| L1 | C316358 | 1.5uH ±20% | SMD,4x4mm | 2 | 1→$2N51；2→$2N50 |
| R1 | C105578 | 厚膜电阻 1MΩ ±1% 100mW | 0603 | 2 | 1→SYS_3V3；2→FB |
| R2 | C123419 | 厚膜电阻 180kΩ ±1% 100mW | 0603 | 2 | 1→FB；2→GND |
| R3 | C98220 | 厚膜电阻 10kΩ ±1% 100mW | 0603 | 2 | 1→SYS_3V3；2→BOOT |
| R4 | C98220 | 厚膜电阻 10kΩ ±1% 100mW | 0603 | 2 | 1→SYS_3V3；2→EN_MCU |
| R5 | C98220 | 厚膜电阻 10kΩ ±1% 100mW | 0603 | 2 | 1→SYS_3V3；2→ALRT |
| R6 | C114662 | 厚膜电阻 2.2kΩ ±1% 100mW | 0603 | 2 | 1→SYS_3V3；2→I2C_SDA |
| R7 | C114662 | 厚膜电阻 2.2kΩ ±1% 100mW | 0603 | 2 | 1→SYS_3V3；2→I2C_SCL |
| R8 | C22548 | 厚膜电阻 1kΩ ±1% | 0603 | 2 | 1→SCAN_TRIG_ESP；2→SCAN_TRIG |
| R9 | C98220 | 厚膜电阻 10kΩ ±1% 100mW | 0603 | 2 | 1→SCAN_TX；2→SCAN_TX_DIV |
| R10 | C98220 | 厚膜电阻 10kΩ ±1% 100mW | 0603 | 2 | 1→SCAN_TX_DIV；2→GND |
| R11 | C98220 | 厚膜电阻 10kΩ ±1% 100mW | 0603 | 2 | 1→SYS_3V3；2→SD_D3 |
| R12 | C98220 | 厚膜电阻 10kΩ ±1% 100mW | 0603 | 2 | 1→SYS_3V3；2→SD_DET |
| R13 | C105580 | 厚膜电阻 5.1kΩ ±1% 100mW | 0603 | 2 | 1→USB_CC1；2→GND |
| R14 | C105580 | 厚膜电阻 5.1kΩ ±1% 100mW | 0603 | 2 | 1→USB_CC2；2→GND |
| R15 | C98220 | 厚膜电阻 10kΩ ±1% 100mW | 0603 | 2 | 1→SYS_3V3；2→CHG_STAT |
| R16 | C114662 | 厚膜电阻 2.2kΩ ±1% 100mW | 0603 | 2 | 1→$7N38；2→GND |
| SW1 | C55200589 | 4.2*3.2*2.5mm 立贴平脚 4N | SMD-4P,4.2x3.4mm | 4 | 1→VBAT_RAW；2→VBAT；3→VBAT_RAW；4→VBAT |
| SW2 | C49234125 | 6*3.5*2.5mm 立贴 轻触开关 | SMD,6x3.5mm | 2 | 1→BOOT；2→GND |
| SW3 | C49234125 | 6*3.5*2.5mm 立贴 轻触开关 | SMD,6x3.5mm | 2 | 1→EN_MCU；2→GND |
| U1 | C2913202 | 不带固件 通用型Wi-Fi+低功耗蓝牙MCU模组 | SMD,25.5x18mm | 41 | 1=GND→GND；2=3V3→SYS_3V3；3=EN→EN_MCU；4=IO4→TOUCH_INT；5=IO5→BL_PWM；6=IO6→TOUCH_RST；7=IO7→ALRT；8=IO15→(空)；9=IO16→SD_D0；10=IO17→SD_CMD；11=IO18→SCAN_TRIG_ESP；12=IO8→(空)；13=IO19→USB_DM；14=IO20→USB_DP；15=IO3→(空)；16=IO46→(空)；17=IO9→(空)；18=IO10→I2C_SCL；19=IO11→I2C_SDA；20=IO12→(空)；21=IO13→(空)；22=IO14→SD_CLK；23=IO21→SD_D3；24=IO47→(空)；25=IO48→(空)；26=IO45→PANEL_MOSI；27=IO0→BOOT；28=IO35→(空)；29=IO36→(空)；30=IO37→(空)；31=IO38→(空)；32=IO39→PANEL_RST；33=IO40→PANEL_SCLK；34=IO41→PANEL_DC；35=IO42→PANEL_CS；36=RXD0→SCAN_TX_DIV；37=TXD0→SCAN_TX_ESP；38=IO2→(空)；39=IO1→(空)；40=GND→GND；41=GND→GND |
| U2 | C14879 | 单节锂离子/锂聚合物充电管理控制器 | SOT-23-5 | 5 | 1=STAT→CHG_STAT；2=VSS→GND；3=VBAT→VBAT；4=VDD→USB_VBUS；5=PROG→$7N38 |
| U3 | C15483 | 升降压型 3A 1.8V~5.5V | VSON-14-EP(3x4) | 15 | 1=VINA→VBAT；2=GND→GND；3=FB→FB；4=VOUT→SYS_3V3；5=VOUT→SYS_3V3；6=L2→$2N50；7=L2→$2N50；8=L1→$2N51；9=L1→$2N51；10=VIN→VBAT；11=VIN→VBAT；12=EN→VBAT；13=PS/SYNC→GND；14=PG→(空)；15=PGND→GND |
| U4 | C2682616 | 3uA单节/双节电池电量计，带ModelGauge算法 | DFN-8-EP(2x2) | 9 | 1=CTG→GND；2=CELL→(空)；3=VDD→VBAT_RAW；4=GND→GND；5=ALRT#→ALRT；6=QSTRT→GND；7=SCL→I2C_SCL；8=SDA→I2C_SDA；9=EP→GND |

## 5. 跨頁關聯驗證（本頁 J6 之訊號來源端）

- `U1`（C2913202，41 腳）：IO4→TOUCH_INT、IO5→BL_PWM、IO6→TOUCH_RST、IO10→I2C_SCL、IO11→I2C_SDA、IO39→PANEL_RST、IO40→PANEL_SCLK、IO41→PANEL_DC、IO42→PANEL_CS、IO45→PANEL_MOSI、3V3→SYS_3V3。
  → 網表 J6 之 10 條訊號線在自研板側全部有對應來源，**電源鏈閉環成立**。
- `U3`（C15483）：VOUT(4,5)→SYS_3V3；VINA/VIN(1,10,11,12)→VBAT；FB(3)→FB；L1(8,9)→`$2N51`；L2(6,7)→`$2N50`。
- `L1`（C316358）：1→`$2N51`、2→`$2N50` → 電感確實跨接於 U3 的 L1 與 L2 腳之間（D-028 裁示後之單電感接法）。
- `R6`/`R7`（各 C114662 2.2 kΩ）：1→SYS_3V3、2→I2C_SDA／I2C_SCL → I²C 單一上拉組在自研板側（與 G1 §4.3 一致）。

## 6. 本批次結論

1. J6（C7497835，20 腳）逐腳網路與設計網表 `design_netlist_g2_v0.1_20261223.json` **完全一致**。
2. 專案級 ERC：`ercTotal` = 144，`ercRules` = `["warn:OBJECTOUTSIDESHEET"]`，**error 級 0 筆**，shorted = 0。
3. `ercTotal` 144 為整份專案（跨頁）計數，非僅本頁；本頁無 error。
4. 本檔 §1～§5 之數值皆為本批次（2026-12-24）實測讀回之原值。
