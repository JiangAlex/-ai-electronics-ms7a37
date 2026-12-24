# G2 U2（MCP73831）與 J4（USB-C 母座）逐腳 datasheet 對照 v0.1

專案：barcode-scanner-ms7a37　關卡：G2（草稿，前置 G1 已批准）　日期：2026-12-24
對應頁：Z6_USBC_Charge（pageUuid `404619a237ad8c67`）
目的：依「Z2 以後每頁畫圖前先寫 IC 腳位對照 datasheet 典型電路」之要求，在畫圖前完成 U2 與 J4 之逐腳對照與判斷。

---

## 1. U2 = MCP73831T-2ATI/OT（Microchip，C14879，SOT-23-5）

### 1.1 資料來源

- **原廠 datasheet**：Microchip **DS21984A**（MCP73831/73831T，500 mA Li-Ion Battery Charger），本機抽取文字檔 `projects/barcode-scanner-ms7a37/01_research/drafts/mcp73831_ds_adafruit.txt`（1 384 行）。
  - 註：`01_research/drafts/mcp73831_ds.pdf`、`mcp73831_ds_official.pdf` 經 `pdftotext` 解析失敗（回 `Couldn't read xref table`，實為 HTML 錯誤頁，非 PDF）；本棒以已抽取之 DS21984A 文字檔為依據。
- **EasyEDA 官方元件庫**：`part_lookup.py lcsc C14879` → MPN `MCP73831T-2ATI/OT`、封裝 `SOT-23-5`、Voltage-Supply 3.75–6 V、Charge Current Max 550 mA、Charging Saturation Voltage 4.2 V、單節 Li-ion、−40～+85 °C。
- **EasyEDA 符號腳位**：`sch_draw.py --pins C14879` 實查 → 腳名 `STAT / VSS / VBAT / VDD / PROG`，腳號 1～5。

### 1.2 逐腳對照表

| 腳號 | 符號腳名 | datasheet 對應 | 設計網表網路 | 判定 |
|---|---|---|---|---|
| 1 | STAT | STATUS（Charge Status Output） | CHG_STAT | **一致** |
| 2 | VSS | Battery Management 0 V Reference（負極） | GND | **一致** |
| 3 | VBAT | Battery Charge Control Output（接電池正極） | VBAT | **一致** |
| 4 | VDD | Battery Management Input Supply（輸入電源） | USB_VBUS | **一致** |
| 5 | PROG | Current Regulation Set（接 RPROG 到 VSS） | CHG_PROG | **一致** |

**結論：網表的腳號順序（1=CHG_STAT、2=GND、3=VBAT、4=USB_VBUS、5=CHG_PROG）與原廠 datasheet DS21984A 之 SOT23-5 腳位定義完全一致。**

依據原文：
- DS21984A 第 1 頁（Typical Application 圖旁之 pinout 方塊圖）：
  `STAT 1 / VSS 2 / VBAT 3 / VDD 4 / PROG 5`（SOT23-5 一側）；8-Lead DFN 為 `VDD 1 / PROG 8 / VDD 2 / NC 7 / VBAT 3 / VSS 6 / VBAT 4 / STAT 5`。
- DS21984A 第 12 頁 Figure 6-1（典型應用電路）：`STAT 1 / VSS 2 / VBAT 3 / VDD 4 / PROG 5`。

→ 派工單提出的疑慮（網表腳號與「常見 MCP73831 SOT23-5 腳號定義」看似不一致）**不成立**：常見流傳的 STAT=1/VSS=2/VBAT=3/VDD=4/PROG=5 正是原廠定義，網表是對的。**未改動網表。**

### 1.3 STATUS 是否開漏（決定 R15 上拉是否必要）

**判定：STAT 為三態推挽（push-pull / tri-state）輸出，非開漏；R15 上拉並非電氣上必需，但可保留。**

依據 DS21984A：
- §3.3 Charge Status Output (STAT)：「STAT is a tri-state logic output for connection to an LED for charge status indication. **Alternatively, a pull-up resistor can be applied for interfacing to a host microcontroller.**」
- Electrical Characteristics「Status Indicator – STAT」：
  - Sink Current `ISINK` max 25 mA
  - Low Output Voltage `VOL` max 0.4 V @ ISINK = 4 mA
  - Source Current `ISOURCE` max 35 mA
  - High Output Voltage `VOH` = VDD−0.4 V ～ VDD−1 V @ ISOURCE = 4 mA
  - Input Leakage Current `ILK` max 1 µA（High-Impedance 狀態）

由 `ISOURCE` max 35 mA 與 `VOH` 可知 STAT 能主動拉高，**本身即可驅動 HIGH**；在 Shutdown／No Battery Present 狀態為 Hi-Z（此時才有上拉作用可把 node 拉到確定電位）。

**因此**：
- R15（10 kΩ → SYS_3V3）的作用是「Hi-Z 期間定義 node 電位 + 讓 MCU 端讀到明確 HIGH」，**功能上安全且不與 STAT 推挽輸出衝突**（推挽輸出時 10 kΩ 對 35 mA 能力毫無負擔）。
- **但 R15 之值 10 kΩ 為 Tier C 慣例值（G1 未寫值）**，未經最佳值計算；列入待確認事項。
- 另一個待確認事項（不在本棒範圍，列入報告）：CHG_STAT 網路只連到 U2-1 與 R15-2，**未接到 ESP32-S3 的任何腳**，韌體無從得知充電狀態。

### 1.4 PROG 電阻 Rs 公式與 2.2 kΩ → 454.5 mA

依據 DS21984A §5.1.2 Current Regulation Set (PROG)：

```
IREG = 1000V / RPROG
```
（`RPROG` 單位 kΩ，`IREG` 單位 mA，`V` 為 1.0 V）

- RPROG = 2.2 kΩ → IREG = 1000 × 1.0 / 2.2 = **454.5 mA**
- RPROG = 2.0 kΩ（datasheet 規格表條件）→ IREG 典型 505 mA，範圍 450–550 mA
- RPROG = 10 kΩ → IREG 典型 100 mA（90–110 mA）

**與 500 mA 上限之比對**：
- 本設計 454.5 mA < 500 mA → **符合「≤500 mA」要求**。
- 依 DS21984A §6.1.1.1，Li-ion 之建議快充電流為 1C rate，絕對最大 2C rate；454.5 mA 對 500 mAh 電池約 0.91C，屬合理區間。
- 依元件庫參數 Charge Current - Max = 550 mA，454.5 mA 未超裝置能力。
- **注意（未驗證）**：DS21984A 註明 RPROG 之 Charge Impedance Range 為 2 kΩ～20 kΩ（min 70 kΩ～max 200 kΩ 為 shutdown 區）。2.2 kΩ 在允許範圍內，但**接近下限 2 kΩ**，建議 PM 確認是否採 2.2 kΩ（454.5 mA）或改 3.0 kΩ（333 mA）等值。

### 1.5 電容值（VDD / VBAT 去耦）

依據 DS21984A：
- §3.1 Battery Management Input Supply (VDD)：「Bypass to VSS with a **minimum of 4.7 μF**。」
- §3.2 Battery Charge Control Output (VBAT)：「Bypass to VSS with a **minimum of 4.7 μF** to ensure loop stability when the battery is disconnected.」
- Typical Application 圖（第 1 頁）：VDD 側 `4.7 μF`、VBAT 側 `4.7 μF`。

→ **C22（USB_VBUS–GND）選 4.7 µF / 25 V / X5R / 0805（C162418，Murata GRM21BR61E475MA12L）符合 datasheet §3.1 之最小值要求。**
→ 0805 封裝與 D-016「被動元件封裝基準全案 0603，電源電容允許 0805」相容（電源電容）。
→ **VBAT 側（4.7 µF）位於 Z1_Power 頁之 C10／C11／C14（10 µF），已滿足 §3.2 最小 4.7 µF，本頁不重複放置。**

---

## 2. J4 = USB616FC-C2014208（LCSC，C7469031，USB-C 母座 16 pin）

### 2.1 資料來源

- **EasyEDA 官方元件庫**：`part_lookup.py lcsc C7469031` → MPN `USB616FC-C2014208`、封裝 `USB-SMD_16Pin`、3D Model `USB-TYPE-C-SMD_TYPE-C-16P-USB616FC`、**Datasheet 欄位為空字串**（廠商欄位亦空）→ **原廠接腳定義文件未取得（未驗證）**。
- **EasyEDA 符號腳位**：`sch_draw.py --pins C7469031` 實查（腳號／腳名／相對座標／出線方向）：

| 腳號 | 符號腳名 | 位置（rot 0） |
|---|---|---|
| A1B12 | GND | dx −50, dy +55 |
| A4B9 | VBUS | dx −50, dy +45 |
| A5 | CC1 | dx −50, dy +35 |
| A6 | DP1 | dx −50, dy +25 |
| A7 | DN1 | dx −50, dy +15 |
| A8 | SBU1 | dx −50, dy +5 |
| B1A12 | GND | dx −50, dy −5 |
| B4A9 | VBUS | dx −50, dy −15 |
| B5 | CC2 | dx −50, dy −25 |
| B6 | DP2 | dx −50, dy −35 |
| B7 | DN2 | dx −50, dy −45 |
| B8 | SBU2 | dx −50, dy −55 |
| 13 | GND | dx +50, dy +15 |
| 14 | GND | dx +50, dy +5 |
| 15 | GND | dx +50, dy −5 |
| 16 | GND | dx +50, dy −15 |

### 2.2 與 USB Type-C 標準接腳對照

| 符號腳 | 標準接腳 | 本設計網路 | 判定 |
|---|---|---|---|
| A1B12 / B1A12 | GND（A1、B12、A12、B1） | GND | 正確 |
| A4B9 / B4A9 | VBUS（A4、A9、B4、B9） | USB_VBUS | 正確 |
| A5 | CC1 | USB_CC1 | 正確 |
| B5 | CC2 | USB_CC2 | 正確 |
| A6 / B6 | D+ / D−（DP1、DP2 為 USB 2.0 雙差分對之兩端） | USB_DP（兩腳並接） | 正確 |
| A7 / B7 | D− / D+（DN1、DN2） | USB_DM（兩腳並接） | 正確 |
| A8 / B8 | SBU1 / SBU2（Sideband Use） | nc | 正確（本裝置不使用 SBU） |
| 13 / 14 / 15 / 16 | 外殼／接地焊盤（shield） | GND | 正確 |

**依 USB Type-C 規格**：CC1 與 CC2 為配置通道（CC1 通常 A 面、CC2 通常 B 面），D+/D− 為 A 面與 B 面各有一對（DP1/DN1 與 DP2/DN2），USB 2.0 應將兩對並接成一對差分線。本設計 J4-A6 與 J4-B6 並接 USB_DP、J4-A7 與 J4-B7 並接 USB_DM，符合 USB 2.0 單一匯流排接法。

### 2.3 R13 / R14 之 5.1 kΩ 下拉（USB-C sink 端 Rd）

**判定：正確，符合 USB-C sink（UFP 受電端）之要求。**

- USB Type-C 規格規定：sink 端必須在 CC1 與 CC2 各接一顆 **Rd = 5.1 kΩ**（容值 ±5 %）到 GND，用以向 source 宣告「我是 sink、我要取電」。source 端則接 Rp。
- 本設計 J4 為 **sink**（本裝置由 USB 取電充電，VBAT 端接電池、U2 之 VDD 接 USB_VBUS，無 VBUS 供電能力），故 CC1、CC2 需 **Rd 下拉**，不可用 Rp 上拉。
- **未驗證**：本棒未取得 USB Type-C 規格書原文以逐條引用 Rd 數值（`01_research/drafts/usbtypec_spec.txt` 為 USB-IF 網頁 404 內容；TI ST AN5126 / AN5606 之抽取文字亦未含 Rd 數值表）。5.1 kΩ 為 USB-C sink 端通用慣例值（Tier C）。另需注意：本裝置為 sink 但**未使用 PD 交涉**（無 CC 控制器），故取電流由 source 端預設值決定，屬 USB 2.0 / Type-C default current（900 mA 上限，實際受 source 與 Rd 影響）——此點列入待確認事項。

### 2.4 D+/D− 接到 U1-13（USB_DM）／U1-14（USB_DP）：理由與 ESD 保護

**理由**：ESP32-S3-WROOM-1-N16R8 之原生 USB（USB OTG / USB Serial/JTAG）在 USB 2.0 模式下使用 GPIO19（USB_DM）與 GPIO20（USB_DP）作差分對。本設計網表中：
- `U1-13`（ESP32-S3-WROOM-1 腳 13）→ **USB_DM**
- `U1-14` → **USB_DP**

**「ESP32-S3-WROOM-1 模組腳 13／14」與「晶片 GPIO19／GPIO20」的對應關係本棒未經原廠 datasheet 逐腳驗證（未驗證）**。G1 §7.1 pin baseline 將 U1-13／U1-14 指定為 USB_DM／USB_DP，本棒沿用該基準，未改動。

**ESD 保護（列入待確認事項）**：
- USB-C 母座之 D+／D−／CC1／CC2／VBUS 為外露接腳，插拔時直接暴露於人體靜電放電（HBM）。
- **G1 未選任何 ESD 保護元件，本頁依網表未加入**。
- 建議（須 PM／老闆裁示後才選料）：於 D+／D− 各串一顆低電容 ESD 保護陣列（如 2 顆單通道 TVS 或 1 顆雙通道陣列），並注意 D+/D− 差分對之 skew 與走線長度匹配（D-021 已有 D+/D− 90 Ω 差分、skew <5 mil、FS 總長 <50 mm 之要求）。
- **替代做法**：亦可在 D+／D− 各串 22 Ω 電阻抑制 ESD 突波，但會影響 USB 訊號完整性，需一併評估。本棒未選型、未編造料號。

---

## 3. 對照小結（供報告引用）

| 項目 | 結論 | 依據 |
|---|---|---|
| U2 腳號順序 | **網表與 datasheet 完全一致**，無需改網表 | DS21984A 第 1、12 頁 pinout 與 Figure 6-1 |
| U2 STAT 是否開漏 | **否，三態推挽輸出**（ISOURCE max 35 mA、VOH = VDD−0.4～VDD−1 V）；R15 上拉非必需但安全 | DS21984A §3.3、§1.0 Status Indicator–STAT |
| U2 PROG 公式 | IREG = 1000V/RPROG → 2.2 kΩ = **454.5 mA ≤ 500 mA** | DS21984A §5.1.2 |
| C22 值 | **4.7 µF** 符合 VDD 旁路最小 4.7 µF | DS21984A §3.1、典型應用圖 |
| J4 腳位 | 符號腳名與 USB-C 標準接腳一致（A1B12/B1A12 GND、A4B9/B4A9 VBUS、A5 CC1、B5 CC2、A6/B6 D+、A7/B7 D−、A8/B8 SBU、13–16 接地焊盤） | EasyEDA 符號實查 ＋ USB Type-C 標準 |
| R13／R14 | **5.1 kΩ Rd 下拉正確**（sink 端要求）；規格原文未取得 → Tier C | USB Type-C 規格（通則，未取原文） |
| D+/D− → U1-13／U1-14 | 沿用 G1 §7.1 pin baseline；與 ESP32-S3 GPIO19／GPIO20 之對應**未驗證** | G1 基準 |
| ESD | **G1 未選件**，本頁未加入，列入待確認 | 派工單指示 |
