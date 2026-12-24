# G2 Z2_MCU 全腳讀回比對 v0.1（草稿）

專案：barcode-scanner-ms7a37　關卡：G2　日期：2026-12-23　棒次：ms7a37-g2-z2-1b
EasyEDA 專案：`/home/alex_chiang/Documents/EasyEDA-Pro/projects/barcode-scanner-ms7a37-g2-draft`
原理圖頁：Z2_MCU，pageUuid `6e23fe6e0cc2f803`
session：`657f7ca9-e50c-4337-923a-ea0ad51e76e8`
設計網表：`projects/barcode-scanner-ms7a37/02_schematic/drafts/design_netlist_g2_v0.1_20261223.json`（v0.2，2026-12-23）
讀回來源：`g2_z2_mcu_spec_v0.1_20261223.result.json` 的 `netlist` 區段（sch_draw.py 讀回 EasyEDA `sch_Netlist.getNetlist()` 的實測結果）

## 1. U1 = ESP32-S3-WROOM-1-N16R8（EasyEDA C2913202）腳位對照

模組腳位定義來源：Espressif《ESP32-S3-WROOM-1 & WROOM-1U Datasheet v1.8》
- 腳位圖（Pin Layout, Top View）：`01_research/drafts/esp32s3_wroom1_pin10.txt` L3–L195（Figure 3-1）
- 腳位表（Table 3-1 Pin Definitions）：`01_research/drafts/esp32s3_wroom1_pin10.txt` L219–L476，續頁 `01_research/drafts/esp32s3_wroom1_pin.txt` L4–L88

| 網表位號 | EasyEDA 腳號 | 模組腳名 | datasheet 腳號 | 網路 | 對照結果 |
|---|---|---|---|---|---|
| U1-1 | 1 | GND | 1 (GND) | GND | 一致 |
| U1-2 | 2 | 3V3 | 2 (3V3, Power supply) | SYS_3V3 | 一致 |
| U1-3 | 3 | EN | 3 (EN) | EN_MCU | 一致 |
| U1-4 | 4 | IO4 | 4 (IO4) | TOUCH_INT | 一致 |
| U1-5 | 5 | IO5 | 5 (IO5) | BL_PWM | 一致 |
| U1-6 | 6 | IO6 | 6 (IO6) | TOUCH_RST | 一致 |
| U1-7 | 7 | IO7 | 7 (IO7) | ALRT | 一致 |
| U1-8 | 8 | IO15 | 8 (IO15) | nc | 一致 |
| U1-9 | 9 | IO16 | 9 (IO16) | SD_D0 | 一致 |
| U1-10 | 10 | IO17 | 10 (IO17) | SD_CMD | 一致 |
| U1-11 | 11 | IO18 | 11 (IO18) | SCAN_TRIG_ESP | 一致 |
| U1-12 | 12 | IO8 | 12 (IO8) | nc | 一致 |
| U1-13 | 13 | IO19 (USB_D-) | 13 (IO19 … USB_D-) | USB_DM | 一致 |
| U1-14 | 14 | IO20 (USB_D+) | 14 (IO20 … USB_D+) | USB_DP | 一致 |
| U1-15 | 15 | IO3 | 15 (IO3) | nc | 一致（strapping：JTAG source，見 datasheet L128–129、L332–335） |
| U1-16 | 16 | IO46 | 16 (IO46) | nc | 一致（strapping：boot mode / ROM print，見 L119、L124、L226、L241–246） |
| U1-17 | 17 | IO9 | 17 (IO9) | nc | 一致 |
| U1-18 | 18 | IO10 | 18 (IO10) | I2C_SCL | 一致 |
| U1-19 | 19 | IO11 | 19 (IO11) | I2C_SDA | 一致 |
| U1-20 | 20 | IO12 | 20 (IO12) | nc | 一致 |
| U1-21 | 21 | IO13 | 21 (IO13) | nc | 一致 |
| U1-22 | 22 | IO14 | 22 (IO14) | SD_CLK | 一致 |
| U1-23 | 23 | IO21 | 23 (IO21) | SD_D3 | 一致 |
| U1-24 | 24 | IO47 | 24 (IO47 c) | nc | 一致（一般 GPIO，見下方 1.1 註） |
| U1-25 | 25 | IO48 | 25 (IO48 c) | nc | 一致（一般 GPIO，見下方 1.1 註） |
| U1-26 | 26 | IO45 | 26 (IO45) | PANEL_MOSI | 一致（strapping：VDD_SPI voltage，見 L120–122） |
| U1-27 | 27 | IO0 | 27 (IO0) | BOOT | 一致（strapping：boot mode，見 L119、L143–147、L228–246） |
| U1-28 | 28 | IO35 | 28 (IO35) | nc | 一致（Octal PSRAM 佔用，見 L94–96） |
| U1-29 | 29 | IO36 | 29 (IO36) | nc | 一致（同上） |
| U1-30 | 30 | IO37 | 30 (IO37) | nc | 一致（同上） |
| U1-31 | 31 | IO38 | 31 (IO38) | nc | 一致 |
| U1-32 | 32 | IO39 | 32 (IO39) | PANEL_RST | 一致 |
| U1-33 | 33 | IO40 | 33 (IO40) | PANEL_SCLK | 一致 |
| U1-34 | 34 | IO41 | 34 (IO41) | PANEL_DC | 一致 |
| U1-35 | 35 | IO42 | 35 (IO42) | PANEL_CS | 一致 |
| U1-36 | 36 | RXD0 (GPIO44) | 36 (RXD0) | SCAN_TX_DIV | 一致 |
| U1-37 | 37 | TXD0 (GPIO43) | 37 (TXD0) | SCAN_TX_ESP | 一致 |
| U1-38 | 38 | IO2 | 38 (IO2) | nc | 一致 |
| U1-39 | 39 | IO1 | 39 (IO1) | nc | 一致 |
| U1-40 | 40 | GND | 40 (GND) | GND | 一致 |
| U1-41 | 41 | GND (EPAD) | 41 (GND, EPAD) | GND | 一致 |

**結論：41 支腳全部對得上，網表的 26 支接線腳與 15 支 nc 腳沒有任何一支與 datasheet 模組腳位衝突。**

EasyEDA 符號腳名（`--pins C2913202` 實測，sch_draw.py 於 Z2_MCU 頁量測）與 datasheet 逐支一致：
腳 1=GND、2=3V3、3=EN、4=IO4、5=IO5、6=IO6、7=IO7、8=IO15、9=IO16、10=IO17、11=IO18、12=IO8、
13=IO19、14=IO20、15=IO3、16=IO46、17=IO9、18=IO10、19=IO11、20=IO12、21=IO13、22=IO14、23=IO21、
24=IO47、25=IO48、26=IO45、27=IO0、28=IO35、29=IO36、30=IO37、31=IO38、32=IO39、33=IO40、34=IO41、
35=IO42、36=RXD0、37=TXD0、38=IO2、39=IO1、40=GND、41=GND。

### 1.1 nc 腳的合理性逐條判讀

- U1-28/29/30（IO35/36/37）：datasheet `esp32s3_wroom1_pin.txt` L94–96 明文「For modules with Octal SPI PSRAM, i.e., modules embedded with ESP32-S3R8 or ESP32-S3R16V, pins IO35, IO36, and IO37 are connected to the Octal SPI PSRAM and are not available for other uses.」→ N16R8 內含 ESP32-S3R8，**這三腳本來就不能用，nc 正確**。
- U1-24/25（IO47/IO48）：**一般可用 GPIO，非 Flash 佔用**。datasheet Table 3-1 L404–418 列為 I/O/T，註腳 c 只針對 **ESP32-S3R16V** 變種（VDD_SPI 1.8 V 電壓域，`esp32s3_wroom1_pin.txt` L97–99）。本型號 ESP32-S3-WROOM-1-N16R8 為 **16 MB Quad SPI flash ＋ 8 MB Octal SPI PSRAM**（`esp32s3_wroom1_full.txt` L236–240），Quad flash 只用 SPICS0/SPICLK/SPID/SPIQ/SPIWP/SPIHD，不佔用 GPIO47/48；Octal PSRAM 才佔用 IO35/36/37。→ 網表把 IO47/48 設為 nc **功能上可行**（本專案也沒有多出來的腳需求），但要注意：**若未來需要擴充 IO 可考慮這兩腳**；另 IO47/48 在 R16V 變種不可用，**本型號與 R16V 不可互換**（→ 待確認事項 #4：確認是否需鎖定 N16R8 不可換 R16V）。
- U1-15（IO3）、U1-16（IO46）、U1-26（IO45）、U1-27（IO0）：strapping 腳。IO0 本專案用作 BOOT 按鍵（見 §2）；IO3/IO45/IO46 本專案沒有其他功能，nc 可接受（IO45 為 VDD_SPI strapping，N16R8 之 VDD_SPI 由內部 Flash 決定，外部不需控制 → nc 合理；IO46 為 ROM 訊息列印 strapping，nc 合理；IO3 為 JTAG source strapping，nc 合理）。
- 其餘 IO1/IO2/IO8/IO12/IO13/IO15/IO17…IO21/IO38/IO39/IO40/IO41/IO42：一般 GPIO，nc 合理。

### 1.2 與 G1 腳位基準（韌體 pinout.h）之對照

韌體基準 `src/config/pinout.h`（BOARD_LCD28 段，L47–L87）：
- TFT SCLK 40 → 網表 PANEL_SCLK = U1-33 (IO40) ✔
- TFT MOSI 45 → 網表 PANEL_MOSI = U1-26 (IO45) ✔
- TFT CS 42 → 網表 PANEL_CS = U1-35 (IO42) ✔
- TFT DC 41 → 網表 PANEL_DC = U1-34 (IO41) ✔
- TFT RST 39 → 網表 PANEL_RST = U1-32 (IO39) ✔
- TFT BL 5 → 網表 BL_PWM = U1-5 (IO5) ✔
- SD CLK 14 → 網表 SD_CLK = U1-22 (IO14) ✔
- SD CMD 17 → 網表 SD_CMD = U1-10 (IO17) ✔
- SD D0 16 → 網表 SD_D0 = U1-9 (IO16) ✔
- SD D3 21 → 網表 SD_D3 = U1-23 (IO21) ✔
- I2C SDA 11 → 網表 I2C_SDA = U1-19 (IO11) ✔
- I2C SCL 10 → 網表 I2C_SCL = U1-18 (IO10) ✔
- QR TRIG 18 → 網表 SCAN_TRIG_ESP = U1-11 (IO18) ✔
- QR UART TX 43 (TXD0) → 網表 SCAN_TX_ESP = U1-37 (TXD0) ✔
- QR UART RX 44 (RXD0) → 網表 SCAN_TX_DIV = U1-36 (RXD0) ✔
- BOOT btn 0 → 網表 BOOT = U1-27 (IO0) ✔

**網表腳位與韌體基準完全對應，無需改網表。**

## 2. EN／BOOT 接法查證

### 2.1 EN 不可懸空
datasheet `esp32s3_wroom1_pin.txt` L244–252（Table 3-1 腳 3）：
> "EN 3 I　High: on, enables the chip.　Low: off, the chip powers off.　**Note: Do not leave the EN pin floating.**"

→ 本設計 **R4（10 kΩ，C98220）由 SYS_3V3 上拉至 EN_MCU**，EN 不懸空 ✔；SW3 按鍵將 EN_MCU 拉至 GND（低電位 = 關機，符合 L251「Low: off, the chip powers off」）。

### 2.2 BOOT 開機／下載模式
datasheet `esp32s3_wroom1_pin.txt` L119（strapping）、L143–147（Table 4-1 GPIO0 預設 Weak pull-up，bit value 1）、L228–246（Table 4-3 Chip Boot Mode Control）：

| Boot Mode | GPIO0 | GPIO46 |
|---|---|---|
| SPI Boot | 1 | Any value |
| Joint Download Boot | 0 | 0 |

→ GPIO0（= U1-27 BOOT）**預設內建弱上拉**（開機為 SPI Boot 正常開機），本設計再以 **R3（10 kΩ，C98220）外部上拉至 SYS_3V3** 強化 ✔；**SW2 按鍵把 BOOT 拉低至 GND** → 進 Joint Download Boot（下載模式）✔。

### 2.3 EN 的 RC 延遲電容
datasheet `esp32s3_wroom1_full.txt` L6861–6865（Figure 9-1 Peripheral Schematics 附註）：
> "To ensure that the power supply to the ESP32-S3 chip is stable during power-up, it is advised to add an RC delay circuit at the EN pin. The recommended setting for the RC delay circuit is usually R = 10 kΩ and C = 1 µF."

另 Figure 9-1 的參考電路本身在 EN 節點畫了 R（10 kΩ）＋ **0.1 µF** 對地電容（`esp32s3_wroom1_full.txt` L6846–6852 抽取片段：「R7 / 0 / EN / 0.1uF / GND」）。
→ 本設計 **R4 = 10 kΩ 與原廠建議的 R 值一致**，但 **網表沒有 EN 對地的 RC 延遲電容**（網表 C23 是 SYS_3V3 去耦，不是 EN 對地）。這是**原廠建議但非強制**（原文 "is advised to"，非 must）→ 列入待確認事項 #2，不自行改網表。

### 2.4 開機與重置時序
datasheet `esp32s3_wroom1_pin.txt` L410–453（§4.5 Chip Power-up and Reset，Table 4-6）：tSTBL（電源穩定）最小 **50 µs**、tRST（EN 低於 VIL_nRST 的時間）最小 **16 µs**（同表另列 50 µs 一欄）。→ SW3 為手按瞬時按鍵（無自動復位），**不影響開機**；若需自動復位或 Brownout 復位，需另加看門狗／POR 電路（本版未納入，列入待確認事項 #3）。

## 3. GND 與 EPAD 處理

- U1-40（GND）與 U1-41（GND / EPAD）**都接到 GND 網路** ✔。datasheet `esp32s3_wroom1_pin.txt` L74–88：腳 40 = GND（P）、腳 41 = GND（EPAD）（P）。
- EPAD 焊接要求：datasheet `esp32s3_wroom1_full.txt` L6857–6860：
  > "Soldering the EPAD to the ground of the base board is not a must, however, it can optimize thermal performance. If you choose to solder it, please apply the correct amount of soldering paste. Too much soldering paste may increase the gap between the module and the baseboard."
  → 原理圖層面把 EPAD 接 GND 正確；**PCB 層面（焊膏量、散熱鋪銅）由 pcb-agent 於 G3 處理**（本棒不做 PCB）。
- 天線 keep-out：datasheet `esp32s3_wroom1_pin10.txt` L195–200（Figure 3-1 註記）與 `esp32s3_wroom1_full.txt` L7307；本棒只畫原理圖，天線區由 G3 處理。

## 4. 全腳讀回（EasyEDA 實測）逐腳比對

讀回自 `g2_z2_mcu_spec_v0.1_20261223.result.json` L3–L55。

### 4.1 U1（41 支）

| 腳 | 設計網表 | 讀回 | 結果 |
|---|---|---|---|
| U1-1 | GND | GND | ✔ |
| U1-2 | SYS_3V3 | SYS_3V3 | ✔ |
| U1-3 | EN_MCU | EN_MCU | ✔ |
| U1-4 | TOUCH_INT | TOUCH_INT | ✔ |
| U1-5 | BL_PWM | BL_PWM | ✔ |
| U1-6 | TOUCH_RST | TOUCH_RST | ✔ |
| U1-7 | ALRT | ALRT | ✔ |
| U1-8 | nc | （空，無網路名）＋已下 no-connect 標記 | ✔ |
| U1-9 | SD_D0 | SD_D0 | ✔ |
| U1-10 | SD_CMD | SD_CMD | ✔ |
| U1-11 | SCAN_TRIG_ESP | SCAN_TRIG_ESP | ✔ |
| U1-12 | nc | （空） | ✔ |
| U1-13 | USB_DM | USB_DM | ✔ |
| U1-14 | USB_DP | USB_DP | ✔ |
| U1-15 | nc | （空） | ✔ |
| U1-16 | nc | （空） | ✔ |
| U1-17 | nc | （空） | ✔ |
| U1-18 | I2C_SCL | I2C_SCL | ✔ |
| U1-19 | I2C_SDA | I2C_SDA | ✔ |
| U1-20 | nc | （空） | ✔ |
| U1-21 | nc | （空） | ✔ |
| U1-22 | SD_CLK | SD_CLK | ✔ |
| U1-23 | SD_D3 | SD_D3 | ✔ |
| U1-24 | nc | （空） | ✔ |
| U1-25 | nc | （空） | ✔ |
| U1-26 | PANEL_MOSI | PANEL_MOSI | ✔ |
| U1-27 | BOOT | BOOT | ✔ |
| U1-28 | nc | （空） | ✔ |
| U1-29 | nc | （空） | ✔ |
| U1-30 | nc | （空） | ✔ |
| U1-31 | nc | （空） | ✔ |
| U1-32 | PANEL_RST | PANEL_RST | ✔ |
| U1-33 | PANEL_SCLK | PANEL_SCLK | ✔ |
| U1-34 | PANEL_DC | PANEL_DC | ✔ |
| U1-35 | PANEL_CS | PANEL_CS | ✔ |
| U1-36 | SCAN_TX_DIV | SCAN_TX_DIV | ✔ |
| U1-37 | SCAN_TX_ESP | SCAN_TX_ESP | ✔ |
| U1-38 | nc | （空） | ✔ |
| U1-39 | nc | （空） | ✔ |
| U1-40 | GND | GND | ✔ |
| U1-41 | GND | GND | ✔ |

26 支接線腳全部命名正確；15 支 nc 腳讀回皆無網路名。

### 4.2 其餘元件

| 腳 | 設計網表 | 讀回 | 結果 |
|---|---|---|---|
| R3-1 | SYS_3V3 | SYS_3V3 | ✔ |
| R3-2 | BOOT | BOOT | ✔ |
| R4-1 | SYS_3V3 | SYS_3V3 | ✔ |
| R4-2 | EN_MCU | EN_MCU | ✔ |
| SW2-1 | BOOT | BOOT | ✔ |
| SW2-2 | GND | GND | ✔ |
| SW3-1 | EN_MCU | EN_MCU | ✔ |
| SW3-2 | GND | GND | ✔ |
| C23-1 | SYS_3V3 | SYS_3V3 | ✔ |
| C23-2 | GND | GND | ✔ |

**合計 51 支腳，全部與設計網表一致；無任何一支落到別的網路。**

## 5. 磁碟檔證據

`/home/alex_chiang/Documents/EasyEDA-Pro/projects/barcode-scanner-ms7a37-g2-draft/sch/Schematic2/Z2_MCU.esch2`
- Designator 屬性實查：U1（L5516）、R3（L5548）、SW2（L5577）、R4（L5615）、SW3（L5644）、C23（L5682）→ 六個位號齊全。
- COMPONENT／WIRE 關鍵字行數：121（非空）。
- 料號 META 實查：ESP32-S3-WROOM-1-N16R8 / C2913202（L666）、RC0603FR-0710KL / C98220（L668）、GRM21BR61A106KE19L / C77073（L664）、HX-3x6x2.5-X SMD tact Switch / C49234125（L674）。

Z1_Power 頁未受本棒影響（實查 Designator：J5、SW1、U3、L1、R1、R2、C10、C11、C12…；**只有一顆 L1、沒有 L2**，D-028 修正仍在）。
