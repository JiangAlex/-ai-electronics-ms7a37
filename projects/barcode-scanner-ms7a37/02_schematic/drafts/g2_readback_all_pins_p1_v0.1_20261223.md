# G2 全腳讀回證據 — 頁面 P1（電源樹總覽，uuid 09dcdfe0e697660a）

- 專案路徑：/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37
- EasyEDA 專案：/home/alex_chiang/Documents/EasyEDA-Pro/projects/barcode-scanner-ms7a37-g2-draft
- session：657f7ca9-e50c-4337-923a-ea0ad51e76e8
- 頁面 UUID：09dcdfe0e697660a（頁名 P1，@Page No 8，@Page Count 8，@Schematic Name Schematic2，Page Size A4）
- 讀回方式：easyeda_pro_call，path="invoke"，
  codeFile=02_schematic/drafts/readback_p1_items_v2.js，args={"page":"09dcdfe0e697660a"}。
  腳本先 dmt_EditorControl.openDocument(page)，再 sch_Document.waitForAllDocsConsistent({timeoutMs:60000})，
  然後讀 `sch_PrimitiveComponent.getAll()`（含每個圖元的全部屬性）、
  `sch_PrimitiveText.getAll()`（用 getState_Content() 取文字內容）、
  `sch_PrimitiveWire.getAll()`、以及 `sch_Drc.check(false,false,true)` 取 ERC 清單。
- 本批次（g2-z7p1-batch4）讀回日期：2026-12-24

---

## 1. 讀回摘要（原文節錄）

```json
{
  "page": "09dcdfe0e697660a",
  "componentCount": 6,
  "textsCount": 8,
  "wireCount": 0,
  "globalNetNameAttributes": ["VBAT_RAW", "USB_VBUS", "SYS_3V3", "VBAT", "GND"],
  "ercTotal": 144,
  "ercRules": ["warn:OBJECTOUTSIDESHEET"]
}
```

## 2. 元件清單（`sch_PrimitiveComponent.getAll()`，逐圖元含全部屬性）

| # | primitiveId | designator | supplierPart | x | y | Symbol | 判定 |
|---|---|---|---|---|---|---|---|
| 1 | 64a7a1a47d6897d2 | （空） | （空） | 0 | 0 | 31029a6ac75dc3f5 | **圖框**（屬性含 @Page Name=P1、@Page No=8、@Page Count=8、Width=1170、Height=825、Page Size=A4、Title Block=1、@Project Name=barcode-scanner-ms7a37-g2-draft、@Create Date=2026-12-23、@Update Date=2026-12-24、@Update Time=00:55:40） |
| 2 | d568c105ffd6b963 | （空） | （空） | 300 | 3400 | 71d528786ecfb054 | 網路旗標 Power，Global Net Name＝**VBAT_RAW**，Device=c9c468419735b81e，Description=Power-5V |
| 3 | fb10e410fbcaf8f3 | （空） | （空） | 1500 | 3400 | 71d528786ecfb054 | 網路旗標 Power，Global Net Name＝**USB_VBUS**，Device=c9c468419735b81e |
| 4 | fc3e34a523c6834d | （空） | （空） | 1100 | 3400 | 71d528786ecfb054 | 網路旗標 Power，Global Net Name＝**SYS_3V3**，Device=c9c468419735b81e |
| 5 | a2fe9a0594ad9f92 | （空） | （空） | 700 | 3400 | 71d528786ecfb054 | 網路旗標 Power，Global Net Name＝**VBAT**，Device=c9c468419735b81e |
| 6 | 8ffa3d67db0b7dcd | （空） | （空） | 900 | 2900 | b02f04da5404f70d | 網路旗標 Ground，Global Net Name＝**GND**，Device=5b315da0525a6bec |

**結論：P1 頁 `componentCount` = 6，其中 1 筆為圖框、5 筆為網路旗標圖元；
所有圖元的 `Designator` 與 `Supplier Part` 皆為空字串 → 本頁 0 個實體元件、0 個位號、不進 BOM。**

## 3. 說明文字（`sch_PrimitiveText.getAll()`，getState_Content() 原文）

| # | x | y | 內容 |
|---|---|---|---|
| 1 | 300 | 3500 | `P1 POWER TREE (overview page, no components - see Z1_Power / Z6_USBC_Charge)` |
| 2 | 300 | 3350 | `VBAT_RAW: Li-ion battery 105080, 1S 3.7 V nom, 5000-5010 mAh (J5)` |
| 3 | 300 | 3250 | `SW1 main switch (C55200589) -> VBAT node` |
| 4 | 300 | 3150 | `VBAT: battery node after switch; U2 MCP73831 (C14879) charge output; U3 TPS63020 (C15483) buck-boost input` |
| 5 | 300 | 3050 | `U3 TPS63020DSJR buck-boost: L1 = 1.5 uH (C316358), FB divider R1 = 1 MOhm (C105578) / R2 = 180 kOhm (C123419)` |
| 6 | 300 | 2950 | `SYS_3V3: 3.3 V rail -> U1 ESP32-S3-WROOM-1 (C2913202), J6 Waveshare board (C7497835), J2 scanner, J3 microSD (C2680620)` |
| 7 | 300 | 2850 | `USB_VBUS: USB-C J4 (C7469031) 5 V -> U2 MCP73831 (C14879), Rs 2.2 kOhm = 454.5 mA` |
| 8 | 1500 | 2950 | `GND: single common ground for the whole board` |

## 4. 網路旗標（`Global Net Name` 屬性讀回）

讀回順序（`sch_PrimitiveAttribute.getAll()` 全域掃描）：

```
["VBAT_RAW", "USB_VBUS", "SYS_3V3", "VBAT", "GND"]
```

與 §2 的逐圖元屬性讀回完全一致。**5 個網路名全部來自設計網表 v0.1 已存在之網路，
未新增、未改名、未刪除。** 網路旗標是「元件型圖元 + Global Net Name 屬性」，
不是 `sch_PrimitiveNetLabel` 型別，故以屬性 API 讀回為準。

## 5. 導線

`wireCount` = 0 —— 本頁為純文件／總覽頁，不畫任何導線。

## 6. ERC

- `ercTotal` = 144，`ercRules` = `["warn:OBJECTOUTSIDESHEET"]`。
- **error 級 0 筆**，無 `GLOBALNETSHORTED`（shorted = 0）。
- `ercTotal` 144 為整份草稿專案（8 頁）計數，非僅本頁。

## 7. 跨頁電源鏈閉環核對（Z7 頁讀回）

- `U3`（C15483 TPS63020）VOUT(4,5)→**SYS_3V3**；VINA/VIN(1,10,11,12)→**VBAT**。
- `U2`（C14879 MCP73831）VDD(4)→**USB_VBUS**；VBAT(3)→**VBAT**。
- `U4`（C2682616 MAX17048）VDD(3)→VBAT_RAW。
- `J5`（C2842697 電池座）1→**VBAT_RAW**；`SW1`（C55200589）2,4→**VBAT**。
- `J6`（C7497835）1→**SYS_3V3**。
- `C22`（C162418）1→**USB_VBUS**；`J4`（C7469031 USB-C）A4B9/B4A9→**USB_VBUS**。

→ **USB_VBUS → VBAT → SYS_3V3 → 負載** 之電源鏈在網表層面閉環成立，與 P1 頁所畫之旗標一致。
完整逐腳讀回見 `g2_readback_all_pins_z7_v0.1_20261223.md` §4、§5。
