# G2 U1 模組腳位核對（ESP32-S3-WROOM-1-N16R8）v0.1 草稿

專案：barcode-scanner-ms7a37　關卡：G2　日期：2026-12-23　棒次：ms7a37-g2-z2-1b
EasyEDA 專案：`/home/alex_chiang/Documents/EasyEDA-Pro/projects/barcode-scanner-ms7a37-g2-draft`
原理圖頁：Z2_MCU，pageUuid `6e23fe6e0cc2f803`

## 0. 為什麼要特別核對

ESP32-S3-WROOM-1 是**模組**，不是裸晶。模組的腳位表與 ESP32-S3 晶片的腳位表編號不同（晶片用 GPIO0/GPIO45…，模組用 IO0/IO45… 且編號不連續、兩側交錯）。若直接把晶片腳號當模組腳號使用，會整批錯位。本文件逐支確認網表使用的 41 支模組腳號。

## 1. 資料來源

| 項目 | 檔案／出處 | 行號 |
|---|---|---|
| WROOM-1 datasheet 全文轉文字 | `01_research/drafts/esp32s3_wroom1_full.txt` | 全文 7712 行 |
| Table 3-1 Pin Definitions（前頁） | `01_research/drafts/esp32s3_wroom1_pin10.txt` | L210–L485 |
| Table 3-1 Pin Definitions（續頁） | `01_research/drafts/esp32s3_wroom1_pin.txt` | L1–L99 |
| Figure 3-1 Pin Layout (Top View) | `01_research/drafts/esp32s3_wroom1_pin10.txt` | L85–L200 |
| datasheet PDF 原檔 | `01_research/drafts/esp32s3_wroom1_ds.pdf` | — |

datasheet 版本：Espressif《ESP32-S3-WROOM-1 & WROOM-1U Datasheet v1.8》（頁尾 `esp32s3_wroom1_pin10.txt` L206、L482）。

## 2. 模組腳位表（Table 3-1 摘錄）與網表對照

EasyEDA 符號腳名由 `sch_draw.py --pins C2913202` 於本頁實測量得，與 datasheet Table 3-1 逐支相同。

| 模組腳號 | datasheet Name | datasheet 腳號欄 | datasheet Function | EasyEDA 符號腳名 | 網表用途 |
|---|---|---|---|---|---|
| 1 | GND (P) | 1 | — | GND | GND |
| 2 | 3V3 (P) | 2 | Power supply | 3V3 | SYS_3V3 |
| 3 | EN (I) | 3 | High: on / Low: off；**Do not leave the EN pin floating** | EN | EN_MCU |
| 4 | IO4 | 4 | RTC_GPIO4, GPIO4, TOUCH4, ADC1_CH3 | IO4 | TOUCH_INT |
| 5 | IO5 | 5 | RTC_GPIO5, GPIO5, TOUCH5, ADC1_CH4 | IO5 | BL_PWM |
| 6 | IO6 | 6 | RTC_GPIO6, GPIO6, TOUCH6, ADC1_CH5 | IO6 | TOUCH_RST |
| 7 | IO7 | 7 | RTC_GPIO7, GPIO7, TOUCH7, ADC1_CH6 | IO7 | ALRT |
| 8 | IO15 | 8 | RTC_GPIO15, GPIO15, TOUCH15, ADC2_CH3 | IO15 | nc |
| 9 | IO16 | 9 | — | IO16 | SD_D0 |
| 10 | IO17 | 10 | — | IO17 | SD_CMD |
| 11 | IO18 | 11 | — | IO18 | SCAN_TRIG_ESP |
| 12 | IO8 | 12 | — | IO8 | nc |
| 13 | IO19 | 13 | USB_D- | IO19 | USB_DM |
| 14 | IO20 | 14 | USB_D+ | IO20 | USB_DP |
| 15 | IO3 | 15 | strapping: JTAG signal source | IO3 | nc |
| 16 | IO46 | 16 | strapping: boot mode / ROM print | IO46 | nc |
| 17 | IO9 | 17 | — | IO9 | nc |
| 18 | IO10 | 18 | — | IO10 | I2C_SCL |
| 19 | IO11 | 19 | — | IO11 | I2C_SDA |
| 20 | IO12 | 20 | — | IO12 | nc |
| 21 | IO13 | 21 | — | IO13 | nc |
| 22 | IO14 | 22 | — | IO14 | SD_CLK |
| 23 | IO21 | 23 | RTC_GPIO21, GPIO21 | IO21 | SD_D3 |
| 24 | IO47 c | 24 | SPICLK_P_DIFF, GPIO47, SUBSPICLK_P_DIFF | IO47 | nc |
| 25 | IO48 c | 25 | SPICLK_N_DIFF, GPIO48, SUBSPICLK_N_DIFF | IO48 | nc |
| 26 | IO45 | 26 | GPIO45（strapping: VDD_SPI voltage） | IO45 | PANEL_MOSI |
| 27 | IO0 | 27 | RTC_GPIO0, GPIO0（strapping: boot mode） | IO0 | BOOT |
| 28 | IO35 b | 28 | SPIIO6, GPIO35, FSPID, SUBSPID | IO35 | nc |
| 29 | IO36 b | 29 | SPIIO7, GPIO36, FSPICLK, SUBSPICLK | IO36 | nc |
| 30 | IO37 b | 30 | SPIDQS, GPIO37, FSPIQ, SUBSPIQ | IO37 | nc |
| 31 | IO38 | 31 | GPIO38, FSPIWP, SUBSPIWP | IO38 | nc |
| 32 | IO39 | 32 | MTCK, GPIO39, CLK_OUT3, SUBSPICS1 | IO39 | PANEL_RST |
| 33 | IO40 | 33 | MTDO, GPIO40, CLK_OUT2 | IO40 | PANEL_SCLK |
| 34 | IO41 | 34 | MTDI, GPIO41, CLK_OUT1 | IO41 | PANEL_DC |
| 35 | IO42 | 35 | MTMS, GPIO42 | IO42 | PANEL_CS |
| 36 | RXD0 | 36 | U0RXD, GPIO44, CLK_OUT2 | RXD0 | SCAN_TX_DIV |
| 37 | TXD0 | 37 | U0TXD, GPIO43, CLK_OUT1 | TXD0 | SCAN_TX_ESP |
| 38 | IO2 | 38 | RTC_GPIO2, GPIO2, TOUCH2, ADC1_CH1 | IO2 | nc |
| 39 | IO1 | 39 | RTC_GPIO1, GPIO1, TOUCH1, ADC1_CH0 | IO1 | nc |
| 40 | GND (P) | 40 | — | GND | GND |
| 41 | GND (EPAD) | 41 | — | GND | GND |

註腳原文（`esp32s3_wroom1_pin.txt` L94–99）：
> "b For modules with Octal SPI PSRAM, i.e., modules embedded with ESP32-S3R8 or ESP32-S3R16V, pins IO35, IO36, and IO37 are connected to the Octal SPI PSRAM and are not available for other uses."
> "c For modules embedded with ESP32-S3R16V, as the VDD_SPI voltage of the ESP32-S3R16V chip is set to 1.8 V, the working voltage for GPIO47 and GPIO48 is also 1.8 V, which is different from other GPIOs."

**結論：41 支全部對得上，無錯位、無衝突。26 支接線腳 + 15 支 nc 腳與 Table 3-1 完全一致。**

## 3. Figure 3-1 Pin Layout 交叉驗證

`esp32s3_wroom1_pin10.txt` L85–L195 為 Top View 腳位圖的文字抽取。圖上左右兩側交錯排列，抽取順序為右列由下往上（腳 26 GND、27 IO0、28 IO35、…、41 GND EPAD）與左列（腳 1 GND、2 3V3、3 EN、…、25 IO48）。逐支核對圖上編號與 Table 3-1 一致（例：圖 L97「IO0」對應編號 27、L119「IO47」對應編號 24、L161「EN」對應編號 3、L191「IO3」對應編號 15、L183「IO46」對應編號 16）。→ **Table 3-1 與 Pin Layout 互相一致，網表的腳號映射可信。**

## 4. 型號變體差異（N16R8 專屬確認）

`esp32s3_wroom1_full.txt` L236–240 的 Ordering Information：
> "ESP32-S3-WROOM-1-N16R8 / 16 MB (Quad SPI) / 8 MB (Octal SPI) / –40 ~ 65"

`esp32s3_wroom1_full.txt` L61：
> "• Up to 16 MB Quad SPI flash"

EasyEDA 庫參數（`part_lookup.py lcsc C2913202`）亦確認：
- Manufacturer Part: ESP32-S3-WROOM-1-N16R8
- Utilized IC / Part: **ESP32-S3R8**
- Voltage - Supply: 3V~3.6V
- Antenna Type: On-board PCB Antenna

推論：
1. Flash 為 **Quad SPI** → 只用到 SPICS0 / SPICLK / SPID / SPIQ / SPIWP / SPIHD，**不佔用 GPIO47 / GPIO48** → U1-24 / U1-25 設 nc 在功能上是可用的（保留）。
2. PSRAM 為 **Octal SPI**（ESP32-S3R8）→ **IO35 / IO36 / IO37 被 PSRAM 佔用，不可使用** → U1-28/29/30 設 nc 正確。
3. 本型號 **不是 R16V** → IO47/48 為 3.3 V 電壓域（註腳 c 不適用）。→ **不可用 N16R16V 取代**（其 IO47/48 為 1.8 V 域，見 `esp32s3_wroom1_full.txt` L6854、L387）。

## 5. EN / BOOT 接法查證

### 5.1 EN 不可懸空
`esp32s3_wroom1_pin10.txt` L244–252（Table 3-1 腳 3 EN 欄）：
> "High: on, enables the chip."
> "Low: off, the chip powers off."
> "Note: **Do not leave the EN pin floating.**"

本設計：R4（10 kΩ ±1%，C98220）SYS_3V3 → EN_MCU；SW3 按鍵 EN_MCU → GND。
→ EN 有上拉、不懸空 ✔；按 SW3 拉低 = 關機（與 "Low: off" 一致）✔。

### 5.2 BOOT（IO0）開機／下載模式
`esp32s3_wroom1_pin.txt` L116–129（strapping 腳清單）：
> "• Chip boot mode – Strapping pin: GPIO0 and GPIO46"
> "• VDD_SPI voltage – Strapping pin: GPIO45"
> "• ROM message printing – Strapping pin: GPIO46"
> "• JTAG signal source – Strapping pin: GPIO3"

`esp32s3_wroom1_pin.txt` L133–135：
> "The default values of the strapping pins, namely the logic levels, are determined by pins' internal weak pull-up/pull-down resistors at reset if the pins are not connected to any circuit, or connected to an external high-impedance circuit."

`esp32s3_wroom1_pin.txt` L143–147（Table 4-1）：GPIO0 預設 **Weak pull-up，Bit Value 1**。

`esp32s3_wroom1_pin.txt` L226–246（Table 4-3 Chip Boot Mode Control）：
| Boot Mode | GPIO0 | GPIO46 |
|---|---|---|
| SPI Boot | 1 | Any value |
| Joint Download Boot | 0 | 0 |

本設計：R3（10 kΩ，C98220）SYS_3V3 → BOOT（外部上拉，強化內建弱上拉）；SW2 按鍵 BOOT → GND。
→ 開機（BOOT 拉高）→ SPI Boot 正常開機 ✔；開機時按住 SW2（BOOT 拉低，且 GPIO46 為 nc 保持預設 0）→ Joint Download Boot 下載模式 ✔。

### 5.3 EN 的 RC 延遲
`esp32s3_wroom1_full.txt` L6861–6865：
> "To ensure that the power supply to the ESP32-S3 chip is stable during power-up, it is advised to add an RC delay circuit at the EN pin. The recommended setting for the RC delay circuit is usually R = 10 kΩ and C = 1 µF."

R 值與 R4 一致 ✔；**RC 延遲電容未納入網表** → 待確認事項 #2（非強制建議，不自行改網表）。

### 5.4 上電／重置時序
`esp32s3_wroom1_pin.txt` L410–413：
> "Once the power is supplied to the chip, its power rails need a short time to stabilize. After that, EN – the pin used for power-up and reset – is pulled high to activate the chip."

Table 4-6（L429–453）：tSTBL 最小 50 µs、tRST 最小 16 µs。→ 手按瞬時 SW3 足以符合，不需額外電容（本棒不改網表）。

## 6. GND 與 EPAD

- 腳 40（GND, P）與腳 41（GND, EPAD）皆接 GND 網路 ✔（`esp32s3_wroom1_pin.txt` L74–88）。
- `esp32s3_wroom1_full.txt` L6857–6860：
  > "Soldering the EPAD to the ground of the base board is not a must, however, it can optimize thermal performance. If you choose to solder it, please apply the correct amount of soldering paste. Too much soldering paste may increase the gap between the module and the baseboard."
  → 原理圖接 GND 正確；焊膏量與散熱鋪銅屬 PCB 層面，**由 pcb-agent 於 G3 處理，本棒不碰**。
- 天線 keep-out（`esp32s3_wroom1_pin10.txt` L197–200）：
  > "The pin diagram is applicable to ESP32-S3-WROOM-1 and ESP32-S3-WROOM-1U, but the latter has no antenna keepout zone. To learn more about the keepout zone for module's antenna on the base board, please refer to ESP32-S3 Hardware Design Guidelines > Section General Principles of PCB Layout for Modules."
  → WROOM-1 有天線 keep-out，屬 G3 PCB 議題，本棒僅記錄。

## 7. 與韌體 pin baseline 對照

韌體：`src/config/pinout.h`（BOARD_LCD28 段）。

| 韌體常數 | GPIO | 網路 | 網表腳 | 一致 |
|---|---|---|---|---|
| TFT SCLK | 40 | PANEL_SCLK | U1-33 (IO40) | ✔ |
| TFT MOSI | 45 | PANEL_MOSI | U1-26 (IO45) | ✔ |
| TFT CS | 42 | PANEL_CS | U1-35 (IO42) | ✔ |
| TFT DC | 41 | PANEL_DC | U1-34 (IO41) | ✔ |
| TFT RST | 39 | PANEL_RST | U1-32 (IO39) | ✔ |
| TFT BL | 5 | BL_PWM | U1-5 (IO5) | ✔ |
| SD CLK | 14 | SD_CLK | U1-22 (IO14) | ✔ |
| SD CMD | 17 | SD_CMD | U1-10 (IO17) | ✔ |
| SD D0 | 16 | SD_D0 | U1-9 (IO16) | ✔ |
| SD D3 | 21 | SD_D3 | U1-23 (IO21) | ✔ |
| I2C SDA | 11 | I2C_SDA | U1-19 (IO11) | ✔ |
| I2C SCL | 10 | I2C_SCL | U1-18 (IO10) | ✔ |
| QR TRIG | 18 | SCAN_TRIG_ESP | U1-11 (IO18) | ✔ |
| QR UART TX | 43 (TXD0) | SCAN_TX_ESP | U1-37 (TXD0) | ✔ |
| QR UART RX | 44 (RXD0) | SCAN_TX_DIV | U1-36 (RXD0) | ✔ |
| BOOT btn | 0 | BOOT | U1-27 (IO0) | ✔ |

（UART TX/RX 相對 UART0 為 TXD0=GPIO43、RXD0=GPIO44，與 `esp32s3_wroom1_pin.txt` L42–56 一致。）

**網表腳位與韌體 baseline 完全對應，本棒不需要改網表。**

## 8. 未驗證項目

- TOUCH_INT（U1-4, IO4）、TOUCH_RST（U1-6, IO6）、ALRT（U1-7, IO7）：網路上接的元件在別頁（Z3~Z7），本棒只核對腳位映射，**未核對對端元件**。
- USB_DM/USB_DP（U1-13/14）：本棒只畫到 U1 腳；USB 連接器與 ESD 在別頁，**未核對對端**。註：IO19/IO20 在本型號是原生 USB 腳，無需外接 USB-UART 橋接器。
- 模組層面 IO4/IO6/IO7 的 touch 功能（IO4=TOUCH4、IO6=TOUCH6、IO7=TOUCH7）是否被韌體用為一般 GPIO：**未驗證**（韌體 repo 內 TOUCH 相關定義未在本棒範圍內查證）。
- 天線 keep-out 尺寸、EPAD 焊膏量：屬 G3，**本棒未驗證**。
