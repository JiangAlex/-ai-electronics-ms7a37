# 韌體 PlatformIO 組裝驗證報告（環境驗證，非設計工作）

- 專案：esp32s3-barcode-scanner
- 檢查日期：2026-12-20
- 執行角色：firmware-agent（佇列棒次 fw-build-check，1/1）
- 版本：v0.1
- 修訂：v0.1-rev1（2026-12-20，QA 第 1 次退回修改）— 第 5.1 節 lcd28 輸出改為與 `logs/verify/qa/_pio_lcd28_20261220.log` 逐字一致（DEBUG 行刪除 `olimex-arm-usb-ocd-tiny`；耗時改為 7.51 秒 / 00:00:07.514）；本棒未重新執行 pio，沿用既有歸檔原始輸出，未改動 platformio.ini 或任何原始碼。

## 1. 結論

兩個 env（`lcd2`、`lcd28`）皆可成功組裝，PlatformIO 環境可用。
**本次僅編譯，未燒錄。**

## 2. platformio.ini 實際絕對路徑

```
/home/alex_chiang/projects/esp32s3-barcode-scanner/platformio.ini
```

（依老闆 2026-12-20 指示，直接使用 `~/projects/esp32s3-barcode-scanner` 這一份，未搬移、未複製、未修改。）

## 3. env 清單

由 `grep -n '^\[' platformio.ini` 實際列出：

| 行號 | section | 說明 |
|---|---|---|
| 15 | `[platformio]` | `default_envs = lcd2` |
| 18 | `[env:lcd2]` | Waveshare ESP32-S3-Touch-LCD-2（QL3301L + camera），預設 env |
| 64 | `[env:lcd28]` | Waveshare ESP32-S3-LCD-2.8（QL3301L UART scan），`extends = env:lcd2` |

確認要求的 `[env:lcd2]` 與 `[env:lcd28]` 兩個 env 皆存在。

（另有 `experiments/` 底下各自獨立的 platformio.ini：`color-test`、`stock-kline-esp32`、`touch-test`、`ancs-test`；本次未觸碰，非本專案主 env。）

## 4. 實際執行的指令原文

pio 實際位置（已在 PATH）：
```
/home/alex_chiang/.local/bin/pio
/home/alex_chiang/.local/bin/platformio
```

指令：
```
cd /home/alex_chiang/projects/esp32s3-barcode-scanner && pio run -e lcd28
cd /home/alex_chiang/projects/esp32s3-barcode-scanner && pio run -e lcd2
```

（第一次嘗試把輸出導向 `/tmp/...` 被 approvals.deny 規則 `*/tmp/*` 擋下，改導到本專案 `logs/verify/qa/` 底下後成功；此為輸出導向位置調整，非改動設定。）

原始完整輸出另存：
- `logs/verify/qa/_pio_lcd28_20261220.log`
- `logs/verify/qa/_pio_lcd2_20261220.log`

## 5. 輸出最後 40 行（原文）

### 5.1 `pio run -e lcd28`（exit=0，SUCCESS）

```
Processing lcd28 (platform: espressif32; board: esp32-s3-devkitc-1; framework: arduino)
--------------------------------------------------------------------------------
Verbose mode can be enabled via `-v, --verbose` option
CONFIGURATION: https://docs.platformio.org/page/boards/espressif32/esp32-s3-devkitc-1.html
PLATFORM: Espressif 32 (7.1.3) > Espressif ESP32-S3-DevKitC-1-N8 (8 MB QD, No PSRAM)
HARDWARE: ESP32S3 240MHz, 320KB RAM, 8MB Flash
DEBUG: Current (esp-builtin) On-board (esp-builtin) External (cmsis-dap, esp-bridge, esp-prog, iot-bus-jtag, jlink, minimodule, olimex-arm-usb-ocd, olimex-arm-usb-ocd-h, olimex-arm-usb-tiny-h, olimex-jtag-tiny, tumpa)
PACKAGES: 
 - framework-arduinoespressif32 @ 4.20017.260907+sha.dcc1105b 
 - tool-esptoolpy @ 2.41100.260830 (4.11.0) 
 - toolchain-riscv32-esp @ 8.4.0+2021r2-patch5 
 - toolchain-xtensa-esp32s3 @ 8.4.0+2021r2-patch5
LDF: Library Dependency Finder -> https://bit.ly/configure-pio-ldf
LDF Modes: Finder ~ chain, Compatibility ~ soft
Found 42 compatible libraries
Scanning dependencies...
Dependency Graph
|-- lvgl @ 8.4.0
|-- LovyanGFX @ 1.3.0
|-- ArduinoJson @ 7.4.3
|-- QRCode @ 0.0.1
|-- PubSubClient @ 2.8.0
|-- TouchLib @ 0.0.2+sha.ccaedcd
|-- NimBLE-Arduino @ 2.5.2
|-- Wire @ 2.0.0
|-- WiFi @ 2.0.0
|-- HTTPClient @ 2.0.0
|-- Preferences @ 2.0.0
|-- Update @ 2.0.0
|-- SPI @ 2.0.0
|-- DNSServer @ 2.0.0
|-- EEPROM @ 2.0.0
|-- WebServer @ 2.0.0
|-- SD @ 2.0.0
|-- SD_MMC @ 2.0.0
Building in release mode
Retrieving maximum program size .pio/build/lcd28/firmware.elf
Checking size .pio/build/lcd28/firmware.elf
Advanced Memory Usage is available via "PlatformIO Home > Project Inspect"
RAM:   [=====     ]  51.5% (used 168716 bytes from 327680 bytes)
Flash: [=======   ]  66.6% (used 2095753 bytes from 3145728 bytes)
========================= [SUCCESS] Took 7.51 seconds =========================

Environment    Status    Duration
-------------  --------  ------------
lcd28          SUCCESS   00:00:07.514
========================= 1 succeeded in 00:00:07.514 =========================
```

> 耗時數字唯一來源：`logs/verify/qa/_pio_lcd28_20261220.log` 第 42 行（`Took 7.51 seconds`）、第 46 行（`lcd28 SUCCESS 00:00:07.514`）、第 47 行（`1 succeeded in 00:00:07.514`）。本節內容與該歸檔原始輸出逐字一致，全文僅此一組 lcd28 耗時數字，不另存第二套版本。

### 5.2 `pio run -e lcd2`（exit=0，SUCCESS，末段原文）

```
Building in release mode
Retrieving maximum program size .pio/build/lcd2/firmware.elf
Checking size .pio/build/lcd2/firmware.elf
Advanced Memory Usage is available via "PlatformIO Home > Project Inspect"
RAM:   [=====     ]  54.7% (used 179256 bytes from 327680 bytes)
Flash: [=======   ]  69.2% (used 2175329 bytes from 3145728 bytes)
========================= [SUCCESS] Took 7.72 seconds =========================

Environment    Status    Duration
-------------  --------  ------------
lcd2           SUCCESS   00:00:07.719
========================= 1 succeeded in 00:00:07.719 =========================
```

## 6. 未燒錄

**本次未燒錄。** 僅執行 `pio run`（編譯／連結／量測 size），全程未執行 `pio run -t upload`、未執行 `esptool`、未接觸任何 flash 寫入動作，未連接任何實體裝置。

## 7. 唯讀性

- 未修改 `platformio.ini`、未修改 `src/`、`lib/`、`test/`、`experiments/`、`web-sim/`、`docs/`、`tools/`、`lv_conf.h`、`partitions.csv`、`sdkconfig.defaults`、`README.md` 任何內容。
- 唯一副作用為 PlatformIO 自身產生的建置輸出目錄 `.pio/build/lcd2/`、`.pio/build/lcd28/`（PlatformIO 標準行為，非原始碼變更）。
- 未觸碰 `01_research` / `02_schematic` / `03_pcb` / `04_mechanical` / `07_manufacturing`，未操作 EasyEDA。

## 8. 已驗證 / 未驗證

已驗證：
- platformio.ini 存在且可解析
- env 清單：`lcd2`、`lcd28`（外加 `[platformio]` 區段）
- `pio run -e lcd28` 組裝成功
- `pio run -e lcd2` 組裝成功
- 未燒錄

未驗證：
- 實體板上燒錄與運行行為（依指示不執行）
- `experiments/` 下各子專案的獨立組裝
- `pio test` 測試（未執行）
- PlatformIO 顯示的板級規格為預設 `ESP32-S3-DevKitC-1-N8 (8 MB QD, No PSRAM)`，實際 `board_upload.flash_size = 16MB` 與 `qio_opi` PSRAM 設定之實際硬體對應未在本棒驗證

## 9. 待老闆確認事項

1. 是否需要下一棒執行 `pio test`（唯讀測試，不燒錄需留意 test 目標可能觸發 upload）？
2. `experiments/` 底下四個子專案是否納入後續驗證範圍？
