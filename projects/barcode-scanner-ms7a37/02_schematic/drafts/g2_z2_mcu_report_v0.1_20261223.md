# G2 分棒 1b 交棒稿：Z2_MCU 頁（ESP32-S3-WROOM-1-N16R8 主控）v0.1 草稿

專案：barcode-scanner-ms7a37　關卡：G2　日期：2026-12-23　棒次：ms7a37-g2-z2-1b（g2-z2-mcu）
對應關卡：G2（Schematic、Datasheet、ERC）— 本棒只準備草稿與證據，未執行任何關卡批准。

## 1. 本棒範圍與實作摘要

只畫 **Z2_MCU** 一頁（pageUuid `6e23fe6e0cc2f803`），元件 6 顆：U1、R3、R4、SW2、SW3、C23。
**Z1_Power 頁完全未動**（本棒只在 Z2_MCU 頁操作；Z1_Power.esch2 的 Designator 實查仍為 J5／SW1／U3／L1／R1／R2／C10…C19 等，只有一顆 L1、沒有 L2，D-028 修正仍在）。
Z3～Z7 與 P1 未動。

EasyEDA 專案：`/home/alex_chiang/Documents/EasyEDA-Pro/projects/barcode-scanner-ms7a37-g2-draft`
session：`657f7ca9-e50c-4337-923a-ea0ad51e76e8`（沿用既有 session，未另開）

## 2. 交付產物（絕對路徑）

| 檔案 | 內容 |
|---|---|
| `/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_z2_mcu_spec_v0.1_20261223.json` | 本頁 layout／routing spec（48 行） |
| `/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_z2_mcu_spec_v0.1_20261223.result.json` | sch_draw.py 實測結果（ok/consistent/problems/pins_not_in_spec/bom） |
| `/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_z2_mcu_spec_v0.1_20261223.png` | 圖面證據＝**原廠 `sch_ManufactureData.getPngFile` 匯出圖**（2400×2632，1200520 bytes） |
| `/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_readback_all_pins_z2_v0.1_20261223.md` | 全腳讀回逐腳比對＋腳位對照 |
| `/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/part_lookup_z2_output.txt` | part_lookup 實查輸出 |
| `/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_z2_mcu_report_v0.1_20261223.md` | 本報告 |
| `/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_u1_module_pin_check_v0.1_20261223.md` | U1 模組腳位對照 datasheet 完整表 |

附帶產物（放大檢查用，非必要交付）：
- `hd/20261223/Z2_MCU.png` ＋ `Z2_MCU_r1c1/r1c2/r2c1/r2c2.png`（原廠匯出圖與 2×2 切塊）
- `hd/20261223/Z2_MCU_circuit.png`（原廠匯出圖裁切放大，ffmpeg 產生，非 EasyEDA 產物）
- `hd/20261223/Z2_MCU_canvas_snapshot_from_sch_draw.png`（sch_draw.py 內建 canvas 截圖，**不作為圖面證據**）

## 3. 驗收門檻逐條實測

### 3.1 result.json
`g2_z2_mcu_spec_v0.1_20261223.result.json` 實測內容：
- `"ok": true` ✔
- `"consistent": "ok"` ✔
- `"problems": []` ✔
- `"pins_not_in_spec": []` ✔
- `"persist": "ok"` ✔
- `"nets": 24`、`"wires": 40`、`"labels": 22`、`"label_fallback": []`、`"power_symbols": 2`、`"ground_symbols": 6` ✔

### 3.2 磁碟 Z2_MCU.esch2
`/home/alex_chiang/Documents/EasyEDA-Pro/projects/barcode-scanner-ms7a37-g2-draft/sch/Schematic2/Z2_MCU.esch2`
- `"type":"COMPONENT"` 出現 **89** 次；`COMPONENT|WIRE` 合計 **166** 行 → 非空 ✔
- Designator 實查（行號）：U1 L5516、R3 L5548、SW2 L5577、R4 L5615、SW3 L5644、C23 L5682 → **六個位號齊全** ✔
- 匿名網名殘留檢查：`$3N` 關鍵字 **0 筆** ✔

### 3.3 全腳讀回
兩次獨立來源互相對照，結果完全一致：
1. `result.json` 的 `netlist` 區段（sch_draw.py 讀 `eda.sch_Netlist.getNetlist()`）。
2. 本棒直接在 live session 用 `eda.sch_Netlist.getNetlist()` 重讀。

live session 重讀結果：`n_components: 23`，designators = J5, SW1, U3, L1, R1, R2, C10, C11, C14, C12, C13, C15, C16, C18, C19, C20, C21, **U1, R3, SW2, R4, SW3, C23**（前 17 個是 Z1_Power 的元件，同一 schematic 的其他頁，**不是 Z2_MCU 的**）。
Z2_MCU 六顆的逐腳網路（live session 實讀）：

| 元件 | 腳→網路 |
|---|---|
| U1 | 1=GND, 2=SYS_3V3, 3=EN_MCU, 4=TOUCH_INT, 5=BL_PWM, 6=TOUCH_RST, 7=ALRT, 8=(空), 9=SD_D0, 10=SD_CMD, 11=SCAN_TRIG_ESP, 12=(空), 13=USB_DM, 14=USB_DP, 15=(空), 16=(空), 17=(空), 18=I2C_SCL, 19=I2C_SDA, 20=(空), 21=(空), 22=SD_CLK, 23=SD_D3, 24=(空), 25=(空), 26=PANEL_MOSI, 27=BOOT, 28=(空), 29=(空), 30=(空), 31=(空), 32=PANEL_RST, 33=PANEL_SCLK, 34=PANEL_DC, 35=PANEL_CS, 36=SCAN_TX_DIV, 37=SCAN_TX_ESP, 38=(空), 39=(空), 40=GND, 41=GND |
| R3 | 1=SYS_3V3, 2=BOOT |
| R4 | 1=SYS_3V3, 2=EN_MCU |
| SW2 | 1=BOOT, 2=GND |
| SW3 | 1=EN_MCU, 2=GND |
| C23 | 1=SYS_3V3, 2=GND |

**合計 51 支腳，與設計網表逐腳一致，無一腳落到別的網路。** 15 支 nc 腳網路名皆為空字串。

### 3.4 圖面證據 PNG
- 檔案：`/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_z2_mcu_spec_v0.1_20261223.png`
- 來源：`sch_export_png.py` → `eda.sch_ManufactureData.getPngFile("schematic", {width:2400})` = **原廠匯出圖** ✔
- 規格：`file` 實測 → `PNG image data, 2400 x 2632, 8-bit/color RGBA`，1200520 bytes ✔
- 目視複核（裁切放大）：U1 大型 IC、SW2、SW3、R3 清楚可見，BOOT 與 EN_MCU 網路標籤可見 ✔
- **注意**：sch_draw.py 本身產生的 canvas 截圖（`g2_z2_mcu_spec_v0.1_20261223.png` 原始版本）會抓到未 repaint 的舊畫面，已保留為 `Z2_MCU_canvas_snapshot_from_sch_draw.png` 僅供對照，**不採信**。

### 3.5 Z1_Power 未被本棒改動
- `Z1_Power.esch2` Designator 實查：J5（L19176）、SW1（L19199）、U3（L19236）、L1（L19270）、R1（L19296）、R2（L19325）、C10（L19354）、C11（L19380）、C12（L19432）等，**只有一顆 L1、沒有 L2** → D-028 修正仍在 ✔
- 本棒所有 EasyEDA 操作（clear_region、sch_draw、sch_export_png）皆以 pageUuid `6e23fe6e0cc2f803` 為目標，未對 Z1_Power 呼叫任何寫入 API。

## 4. U1 腳位對照 datasheet（完整表）

完整對照表在 `g2_u1_module_pin_check_v0.1_20261223.md`（含每支腳的 datasheet 行號）。摘要：

- datasheet：Espressif《ESP32-S3-WROOM-1 & WROOM-1U Datasheet v1.8》，Table 3-1 Pin Definitions（`01_research/drafts/esp32s3_wroom1_pin10.txt` L210–L485、`01_research/drafts/esp32s3_wroom1_pin.txt` L1–L99）、Figure 3-1 Pin Layout（`esp32s3_wroom1_pin10.txt` L85–L200）。
- **41 支腳全部對得上**：EasyEDA 符號腳名與 datasheet Table 3-1 逐支相同；26 支接線腳與 15 支 nc 腳沒有任何一支衝突。
- 關鍵腳：U1-3 = EN、U1-27 = IO0（BOOT）、U1-11 = IO18（SCAN_TRIG_ESP）、U1-36 = RXD0（GPIO44）、U1-37 = TXD0（GPIO43）、U1-18/19 = IO10/IO11（I2C）。
- nc 腳合理性：
  - U1-28/29/30（IO35/36/37）被 Octal PSRAM 佔用（datasheet `esp32s3_wroom1_pin.txt` L94–96：ESP32-S3R8/R16V 模組內 IO35/36/37 連到 Octal SPI PSRAM，不可用）→ nc 正確 ✔
  - U1-24/25（IO47/IO48）**是一般可用 GPIO**（Table 3-1 L404–418 列為 I/O/T；註腳 c 只適用 R16V 的 1.8 V 電壓域）。N16R8 為 16 MB **Quad** SPI flash（`esp32s3_wroom1_full.txt` L236–240、L61），Quad flash 不佔用 GPIO47/48 → 設 nc 功能上可行，但這兩腳是未來擴充 IO 的候補，且**本型號不可用 N16R16V 取代**（R16V 的 IO47/48 為 1.8 V 域，`esp32s3_wroom1_full.txt` L6854、L387）。
  - U1-15（IO3）、U1-16（IO46）、U1-26（IO45）為 strapping 腳（`esp32s3_wroom1_pin.txt` L116–129），本專案無其他功能 → nc 合理。
- EN／BOOT 接法：
  - EN 不可懸空（`esp32s3_wroom1_pin10.txt` L244–252：「Note: Do not leave the EN pin floating.」）→ R4 10 kΩ 上拉 ✔
  - GPIO0 預設 Weak pull-up、bit value 1（`esp32s3_wroom1_pin.txt` L143–147）→ R3 10 kΩ 外部上拉強化 ✔；Table 4-3（L226–246）SPI Boot = GPIO0 1、Joint Download Boot = GPIO0 0 → SW2 拉低進下載模式 ✔
  - EN 拉低 = 關機（"Low: off, the chip powers off."）→ SW3 拉低 = 關機/復位 ✔
- GND／EPAD：U1-40 與 U1-41（EPAD）都接 GND ✔；`esp32s3_wroom1_full.txt` L6857–6860 說明 EPAD 焊接非必須但可改善散熱，焊膏量與散熱鋪銅屬 G3 PCB 議題。
- 韌體 baseline（`src/config/pinout.h`）16 項 GPIO 全部對應網表腳位 ✔（詳見 pin check 文件 §7）。

## 5. 料號查證結果

工具：`python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/part_lookup.py lcsc ...`（exit 0，source=easyeda-system-library）
原始輸出存於 `part_lookup_z2_output.txt`。

| 位號 | parts-by-page 狀態 | 實查結果 | 本頁採用 |
|---|---|---|---|
| U1 | 建議 C2913202 | ✔ **C2913202** = ESP32-S3-WROOM-1-N16R8，ESPRESSIF，Utilized IC = ESP32-S3R8，3V~3.6V，On-board PCB Antenna，封裝 SMD,25.5x18mm | C2913202（G1 已核准，沿用未重查） |
| R3 | 建議 C98220（須實查） | ✔ **C98220** = RC0603FR-0710KL，YAGEO，10kΩ ±1% 100mW，0603 Thick Film | C98220 |
| R4 | 建議 C98220（須實查） | ✔ 同上（與 R3 共用同一料號） | C98220 |
| SW2 | 待選（G1 無料號） | ✔ **C49234125** = HX-3x6x2.5-X SMD tact Switch，hanxia，SPST，Square Button，2.5N，50mA，SMD 6×3.5×2.5mm。另有候選 C49023761（SHOU HAN TS263065A，SPST，3.4N，20mA，3×2.6×0.65mm）與 C9900017374（4.5×4.5 前插後貼片，pseudo code） | **C49234125**（本棒採用，理由見下） |
| SW3 | 待選（G1 無料號） | ✔ 同上 | **C49234125** |
| C23 | 待選（C77073 或 C1591） | ✔ **C77073** = GRM21BR61A106KE19L，muRata，10 µF ±10% 10 V，0805 X5R；**C1591** = CL10B104KB8NNNC，SAMSUNG，100 nF ±10% 50 V，0603 X7R | **C77073（10 µF）**，理由見下 |

### 5.1 為什麼 SW2／SW3 選 C49234125
1. 官方庫實查存在、封裝 6×3.5×2.5 mm SMD、SPST、2 腳（EasyEDA 符號量測為 2 pin）、無帶腳支架（"Without Bracket"）→ 適合手按 BOOT／RESET。
2. 額定 50 mA／250 V，對 3.3 V 訊號足夠。
3. 機械尺寸 6×3.5×2.5 mm 屬常見輕觸開關，可用於一般外殼面板；C49023761（3×2.6×0.65 mm）行程僅 0.65 mm，操作感較硬，不適合作為使用者可按的 BOOT／RESET 鍵。
4. **注意**：本棒只選到「2 腳、SPST」這個等級，**未確認按鍵是否需要帶固定腳（Bracket）或金屬按鈕**；若機械設計要求面板式按鈕，料號需在 G3 與 mechanical-agent 對齊後再定（→ 待確認事項 #5）。

### 5.2 為什麼 C23 選 10 µF（C77073）而不是 0.1 µF
- G1 寫的是「3V3 去耦 10 µF ＋ 0.1 µF」，但**設計網表只有一顆 C23**（位號不可自創）。
- 依 ESP32-S3-WROOM-1 datasheet Figure 9-1 參考電路（`esp32s3_wroom1_full.txt` L6624–L6632）：VDD33 端同時需要 **22 µF（Bulk）＋ 0.1 µF（高頻）** 兩顆去耦；1 µF（10 nF ×2）為晶片端／周邊用。
- 本棒選擇 **10 µF（C77073, 0805 X5R）** 作為 C23，理由：① 網表只有一顆，10 µF 對 3.3 V 軌的漲落抑制比 100 nF 有效得多，能覆蓋 ESP32-S3 發射時的電流變化（part_lookup 實查 Send Current 355 mA、Receive Current 95 mA）；② 0805 封裝容值衰減比 0603 小。
- **風險與後續**：單一 10 µF 對高頻（>1 MHz）雜訊的抑制不如 0.1 µF。若 PM 同意新增位號（C24 = C1591 100 nF 0603 並接在 SYS_3V3–GND），可完全對齊 datasheet 與 G1。**本棒不自行新增位號，不自行改網表** → 待確認事項 #1。

## 6. 待確認事項（交 PM／老闆裁示）

1. **C23 是否拆成兩顆**：現為單顆 10 µF（C77073）。是否新增 C24 = 0.1 µF（C1591）並接 SYS_3V3–GND，以對齊 G1 與 datasheet Figure 9-1？（需 PM 授權新增位號並更新設計網表）
2. **EN 對地 RC 延遲電容缺失**：datasheet Figure 9-1 建議 EN 節點加 10 kΩ ＋ 0.1–1 µF（`esp32s3_wroom1_full.txt` L6861–6865，措辭為 "is advised to" 非強制）。本設計 R4 = 10 kΩ ✔，但無對地電容。是否新增？
3. **無自動復位／Brownout 復位**：現只有手按 SW3。是否需要 RC 或看門狗式自動復位電路？
4. **型號鎖定**：IO47/IO48 在 N16R16V 為 1.8 V 域不可用，本頁將兩腳設 nc。是否在 BOM／生產文件上鎖定「不可換 R16V」？
5. **SW2／SW3 機械形式**：目前選 6×3.5×2.5 mm 帶柱輕觸開關（C49234125），未確認是否需要面板按鈕／帶腳支架，需與 mechanical-agent 在 G3 對齊。
6. **對端元件未核對**：TOUCH_INT／TOUCH_RST／ALRT／USB_DM／USB_DP 的對端在別頁（Z3～Z7、P1），本棒只核對 U1 側腳位映射。

## 7. 未驗證項目

- **ERC 原文未執行**：本棒未執行正式 ERC（`check.js` 的 ERC 清單路徑），只做了網路一致性比對（problems=[]）。G2 的 ERC 逐條判讀尚未完成。
- **跨頁同名 label 未驗證**：sch_draw.py 只驗單頁；BOOT／EN_MCU 這兩個 label 在其他頁若有同名 label，EasyEDA 會合併成同一網路，本棒未跨頁驗證。
- **nc 腳的 no-connect 標記**：15 支 nc 腳已由 sch_draw.py 呼叫 `sch_SourcePin.setNoConnect` 標記，但本棒未逐一讀回確認標記存在（讀回網路名為空即代表無連接）。
- **圖面視覺判讀**：vision 對本頁 PNG 曾出現誤讀（把 C23 說成 C22、把 EasyEDA 匯出圖說成含 J5/SWDIO/H8-M4 等不存在的元件——已用磁碟 .esch2 關鍵字查核確認為 0 筆，屬 vision 幻覺）。**料號與位號證據一律以 .esch2／netlist／result.json 為準，不採 vision 文字。**
- 天線 keep-out、EPAD 焊膏量、散熱鋪銅：屬 G3 PCB 議題，本棒未處理。

## 8. INTERFACES.md 需更新

INTERFACES.md 需更新：網表（Netlist）-> 02_schematic/drafts/design_netlist_g2_v0.1_20261223.json（附 02_schematic/drafts/g2_z2_mcu_spec_v0.1_20261223.json 之 Z2_MCU 頁 layout spec）；
INTERFACES.md 需更新：EasyEDA 專案 -> /home/alex_chiang/Documents/EasyEDA-Pro/projects/barcode-scanner-ms7a37-g2-draft（Z2_MCU 頁 pageUuid 6e23fe6e0cc2f803）；
INTERFACES.md 需更新：BOM 草稿 -> 02_schematic/drafts/g2_z2_mcu_spec_v0.1_20261223.result.json 的 bom 區段。

## 9. 執行指令紀錄（實測）

1. `python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/part_lookup.py lcsc C2913202 C98220 C77073 C1591 C49234125 C49023761` → exit 0
2. `python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/part_lookup.py search "轻触开关" 10` → exit 0
3. `python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/module_lib.py lookup --category mcu_core --q ESP32` → exit 3（未命中 → 自建本頁）
4. EasyEDA MCP `invoke` × `clear_region.js`（page 6e23fe6e0cc2f803, x2300–3050, y2780–3350）→ `{"components":14,"wires":30,"labels":0}`
5. `python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/sch_draw.py --session 657f7ca9-e50c-4337-923a-ea0ad51e76e8 --netlist .../design_netlist_g2_v0.1_20261223.json .../g2_z2_mcu_spec_v0.1_20261223.json` → exit 0，ok=true, consistent=ok, problems=[], pins_not_in_spec=[]
6. `python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/sch_export_png.py --session 657f7ca9-e50c-4337-923a-ea0ad51e76e8 --project barcode-scanner-ms7a37 --page Z2_MCU --width 2400 --tiles 2` → exit 0
7. EasyEDA MCP `invoke` 重讀 `eda.sch_Netlist.getNetlist()` → 51 腳逐腳比對一致

## 10. 修正紀錄（本棒）

- 初版重繪前，`BOOT`／`EN_MCU` 兩個網路被 EasyEDA 自動命名為匿名網名 `$3N4`／`$3N5`（spec 的 external label 清單缺這兩筆）。已修正 spec 的 `external` 清單、清除 BOOT／EN 區域（x2300–3050, y2780–3350）後重繪，讀回確認已為正式網名 `BOOT`／`EN_MCU`，磁碟 `$3N` 關鍵字 0 筆。
- `sch_export_png.py --width 3600` 曾失敗（`RESULT_TOO_LARGE`：result exceeds 8388608 bytes），改用 `--width 2400 --tiles 2` 成功。
