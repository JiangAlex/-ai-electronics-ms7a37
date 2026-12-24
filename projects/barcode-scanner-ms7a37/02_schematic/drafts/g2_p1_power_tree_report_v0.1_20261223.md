# G2 P1 Power Tree（電源樹總覽）原理圖報告 v0.1（草稿）

專案：barcode-scanner-ms7a37　對應關卡：G2（Schematic、Datasheet、ERC）
撰寫角色：ms7a37-rd（electronics-agent）　日期：2026-12-24（佇列批次 g2-z7p1-batch4，第 1/1 棒）
EasyEDA 專案（草稿）：`/home/alex_chiang/Documents/EasyEDA-Pro/projects/barcode-scanner-ms7a37-g2-draft`
頁面 UUID：P1 = `09dcdfe0e697660a`（@Page Name=P1、@Page No=8、@Page Count=8、Page Size=A4、@Schematic Name=Schematic2）
session：`657f7ca9-e50c-4337-923a-ea0ad51e76e8`

自我檢查：料號 不適用（本頁 0 元件）／極性 不適用／圖面 OK（原廠匯出 PNG，5 個網路旗標＋8 行說明文字）

---

## 1. 本頁範圍與採用做法

- 內容：**電源樹總覽／文件頁**（G1 §2 電源樹）。設計網表 `design_netlist_g2_v0.1_20261223.json` 中 **P1 頁沒有任何元件（位號）**。
- 前置關卡：G1 已批准（2026-12-23）；G2 審核中。本頁為草稿，非正式 Schematic。

### 1.1 採用做法：做法二（只放 net label 與說明文字）＋ 做法四（easyeda_pro_call 手動放置）

| 做法 | 是否採用 | 理由 |
|---|---|---|
| 做法一：放 0 Ω 電阻／測試點式的連接點 | **否** | 會產生**網表外的位號**，可能誤入 BOM，違反本棒「不得產生會進 BOM 的元件」與「不得改設計網表」的限制。 |
| 做法二：只放 net label 與說明文字，不放假元件 | **採用（內容面）** | 不產生任何位號、不進 BOM、不改網表；同時能把 G1 §2 電源樹完整呈現供 G2 審查與 G3 佈局參考。 |
| 做法三：P1 留白 | 否 | 留白等同無內容，無法呈現電源樹，對 G2 審查與 G3 佈局無幫助。 |
| 做法四：以 easyeda_pro_call 手動放置 | **採用（執行面）** | `sch_draw.py` 的 `check_spec()` 要求 `spec.parts` 有 1–60 個元件且 `spec.nets` 非空，無法用於 0 元件頁；故本頁**跳過 sch_draw.py**，改以 MCP `easyeda_pro_call`（path=`invoke`）放置網路旗標與說明文字。 |

### 1.2 BOM 與網表影響（合規確認）

- **BOM**：本頁 `parts` 為空陣列 → 不產生任何位號、**不進 BOM**（BOM 草稿 P1 列為「電源樹總覽頁，無 BOM 項目」）。
- **網表**：本頁只使用設計網表 v0.1 **已存在**的 5 個網路名：`USB_VBUS`、`VBAT_RAW`、`VBAT`、`SYS_3V3`、`GND`。繪製時未新增、未改名、未刪除任何網路；**設計網表未被修改**。
- 本頁文字中出現的料號（U1／U2／U3／U4／J2／J3／J4／J5／J6／SW1／L1／R1／R2）**僅供對照，不重複計入 BOM**；其元件實體分別畫在 Z1_Power、Z6_USBC_Charge 等頁。

## 2. 料號（本頁不放元件，故本頁無新料號）

本頁不放任何元件，**故本頁無料號、無 Tier 標記**。文字中引用之料號全部引自 G1 選型表 `g1_part_selection_v0.1_20261221.md` §2／§9.1／§9.2，Tier 標記見該表；本棒**未重新查證**那些料號（沿用 G1 已查證結果）。

## 3. 產出檔案

- spec：`/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_p1_power_tree_spec_v0.1_20261223.json`
- result：`/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_p1_power_tree_spec_v0.1_20261223.result.json`
- 圖面證據（原廠匯出 PNG）：`/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_p1_power_tree_spec_v0.1_20261223.png`
  - 匯出命令：`python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/sch_export_png.py --session 657f7ca9-e50c-4337-923a-ea0ad51e76e8 --project barcode-scanner-ms7a37 --page P1 --width 1200`（2026-12-24，exit 0），輸出 `drafts/hd/20261224/P1.png` 後 `cp` 覆蓋指定檔名。
- 全腳讀回：`/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_readback_all_pins_p1_v0.1_20261223.md`
- 讀回腳本：`/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/readback_p1_items_v2.js`
- 報告（本檔）：`/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_p1_power_tree_report_v0.1_20261223.md`

## 4. 電源樹內容（依 G1 §2／§9 對照，圖上 8 行文字實讀）

| 圖上文字（實讀原文） | 對應電源鏈段 | 引用料號 |
|---|---|---|
| `P1 POWER TREE (overview page, no components - see Z1_Power / Z6_USBC_Charge)` | 頁面標題 | — |
| `VBAT_RAW: Li-ion battery 105080, 1S 3.7 V nom, 5000-5010 mAh (J5)` | 電池 → VBAT_RAW | J5＝C2842697（2.0 mm 臥貼電池座）／電芯 105080 5000–5010 mAh 1S 3.7 V（D-015） |
| `SW1 main switch (C55200589) -> VBAT node` | VBAT_RAW → SW1 → VBAT | SW1＝C55200589 |
| `VBAT: battery node after switch; U2 MCP73831 (C14879) charge output; U3 TPS63020 (C15483) buck-boost input` | VBAT 節點（充電 IC 輸出／buck-boost 輸入） | U2＝C14879／U3＝C15483（D-025） |
| `U3 TPS63020DSJR buck-boost: L1 = 1.5 uH (C316358), FB divider R1 = 1 MOhm (C105578) / R2 = 180 kOhm (C123419)` | buck-boost 拓撲細節 | L1＝C316358 1.5 µH ±20 %／R1＝C105578 1 MΩ ±1 %／R2＝C123419 180 kΩ ±1 % |
| `SYS_3V3: 3.3 V rail -> U1 ESP32-S3-WROOM-1 (C2913202), J6 Waveshare board (C7497835), J2 scanner, J3 microSD (C2680620)` | SYS_3V3 3 分支負載 | U1＝C2913202／J6＝C7497835／J2＝C55020531／J3＝C2680620 |
| `USB_VBUS: USB-C J4 (C7469031) 5 V -> U2 MCP73831 (C14879), Rs 2.2 kOhm = 454.5 mA` | USB 5 V → 充電 IC | J4＝C7469031／U2＝C14879／Rs＝R16＝C114662 2.2 kΩ ±1 % → 454.5 mA |
| `GND: single common ground for the whole board` | 單點共地 | — |

圖上网路旗標（5 個，實測 `Global Net Name` 屬性）：`VBAT_RAW`(300,3400)、`VBAT`(700,3400)、`SYS_3V3`(1100,3400)、`USB_VBUS`(1500,3400)、`GND`(900,2900)。

## 5. 未驗證清單

1. **Rs＝2.2 kΩ → 454.5 mA 之數值依據未於本棒重驗**：沿用 G1 §9 之計算（MCP73831 1 % 電阻Prog 基準 2.0 kΩ 對應 1000 mA → 2.2 kΩ ≈ 454.5 mA）。G1 §11 第 18 項已列「MCP73831 電壓檢測分壓值未查得」。
2. **SYS_3V3 峰值負載未實測**：背光 80／150 mA 與 ESP32-S3 Wi-Fi TX 峰值均為假設／保守包絡值（G1 §11 第 15／16 項），本頁不做容量宣稱。
3. **I²C 上拉 2.2 kΩ 之實板確認未做**（G1 §11 第 17 項）。
4. **電芯之精確總厚未驗證**（G1 §11 第 11 項，幾何方案 D-027 交 G4）。
5. **本頁文字所述之元件細節皆未在本頁以原理圖驗證**（元件電路在 Z1／Z6 等頁），本頁僅為總覽索引。
6. **ERC warning `OBJECTOUTSIDESHEET`（144 筆，專案級）未消除**（圖框大小問題，全專案）。
7. **未做 DRC／未做製造可達性／未做實機驗證**。

## 6. 實測讀回與核對（2026-12-24，本棒重跑）

1. **頁面屬性**：`sch_PrimitiveComponent.getAll()` 之圖框圖元讀回 `@Page Name=P1`、`@Page No=8`、`@Page Count=8`、`Page Size=A4`、`@Schematic Name=Schematic2`、`@Project Name=barcode-scanner-ms7a37-g2-draft`、`@Create Date=2026-12-23`、`@Update Date=2026-12-24`。
2. **元件數**：`componentCount = 6` = 圖框 1 筆 ＋ 網路旗標 5 筆；**每一筆的 `props.Designator` 與 `props['Supplier Part']` 皆為空字串 → 0 個實體元件、0 個位號**。
3. **說明文字**：`sch_PrimitiveText.getAll()` → 8 筆，以 `getState_Content()` 讀出內容（原文見 §4 表；前次讀回用錯 getter 導致空字串，本棒已修正為 `getState_Content()`）。
4. **導線**：`sch_PrimitiveWire.getAll()` → 0 條（純文件頁）。
5. **網路旗標**：`sch_PrimitiveAttribute.getAll()` 全域掃描 `Global Net Name` → `["VBAT_RAW","USB_VBUS","SYS_3V3","VBAT","GND"]`，與逐圖元屬性讀回一致。**5 個網路名全部來自設計網表 v0.1，未新增／未改名／未刪除。**
6. **ERC**：`sch_Drc.check(false,false,true)` → `ercTotal: 144`、`ercRules: ["warn:OBJECTOUTSIDESHEET"]`，**error 級 0 筆**，shorted = 0。144 為整份草稿專案（8 頁）計數。
7. **跨頁電源鏈閉環核對**（由 Z7 頁同次讀回佐證）：`U2` VDD→USB_VBUS、`U3` VOUT→SYS_3V3、`U3` VIN→VBAT、`U4` VDD→VBAT_RAW、`J5-1`→VBAT_RAW、`SW1` 2/4→VBAT、`J6-1`→SYS_3V3、`C22-1`/`J4` VBUS→USB_VBUS → **USB_VBUS → VBAT → SYS_3V3 → 負載 之電源鏈在網表層面閉環成立**，與本頁旗標一致。逐腳證據見 `g2_readback_all_pins_z7_v0.1_20261223.md` §4、§5。
8. **圖面觀察（vision_analyze，僅看版面）**：無文字被裁切或越出頁面邊界；旗標與文字無明顯互相覆蓋；**中部約半頁為空白，內容集中於頁面上半部**（版面利用率偏低，非錯誤）。本棒不宣稱「版面已最佳」。

## 7. Z2 以後每頁畫圖前先寫 IC 腳位對照 datasheet 典型電路（要求回填）

- 本頁**無 IC**（0 元件頁），故該要求在本頁**不適用**。
- 本頁之等效替代證據：**§6.7 跨頁電源鏈閉環核對**（每個電源節點皆以 Z7 頁 API 讀回之實際腳位連接佐證：U2 VDD→USB_VBUS、U3 VOUT→SYS_3V3、U3 VIN/AINA→VBAT、U4 VDD→VBAT_RAW、J5-1→VBAT_RAW、SW1→VBAT、J6-1→SYS_3V3）＋ **§4 電源樹內容表**（每段對應之料號全部引自 G1 §2／§9，含電感 1.5 µH、FB 分壓 1 MΩ／180 kΩ 等數值）。
- 此要求自 Z2 起每頁適用，本頁記錄「不適用 ＋ 等效替代證據（已列）」。

## 8. 待確認事項（交老闆裁示）

1. **P1 頁之定位**：本棒採「純文件／總覽頁（0 元件）」。請裁示是否接受此定位，或改以「做法一（放 0 Ω／測試點，產生網表外位號並須自 BOM 排除）」呈現電源鏈；後者將新增網表外位號，需 PM／BOM 流程配合標記排除。
2. **版面**：P1 頁中部約半頁空白、內容集中上半部。請裁示是否於正式 G2 審查前重排（與全專案 144 筆 `OBJECTOUTSIDESHEET` warning 一併處理）。
3. **Rs 2.2 kΩ 對應 454.5 mA 與 MCP73831 電壓檢測分壓值**（G1 §11 第 18 項）仍待原廠 datasheet 確認；本頁文字沿用 G1 數值，**未自行更正**。
4. **Z7 頁之架構前提（方案 A）裁示會影響本頁**：若老闆裁示改採方案 B（自研板自行驅動面板），則 SYS_3V3 分支中的「J6 Waveshare board」項目將變更或移除，P1 頁文字須同步更新。**本棒未自行預改。**

## 9. 本棒未做的事（合規聲明）

未改 DECISIONS.md、未改 GATES.md、未執行 gate_approve.py、未動 Z1～Z6 頁、未寫 08_release/、未產出 Gerber／正式 BOM／CPL、未編造料號、未修改設計網表、未動元件庫、未自行裁定方案 A 成立與否、未宣稱任何未實際執行過的檢查已通過。本棒未重畫 Z7／P1 頁（內容與前次一致），改以獨立 API 讀回＋重新匯出 PNG 做驗證。

## 10. 交棒稿（逐字）

INTERFACES.md 需更新：網表 -> /home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/design_netlist_g2_v0.1_20261223.json（Z7_J1_Bridge 頁：J6；P1 頁：無元件）；EasyEDA 專案 -> /home/alex_chiang/Documents/EasyEDA-Pro/projects/barcode-scanner-ms7a37-g2-draft（Z7_J1_Bridge 頁 uuid 01f318a5db098846；P1 頁 uuid 09dcdfe0e697660a）；BOM 草稿 -> /home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/schematic_v0.1_20261223.md（Z7：J6＝跨板連接器 20 腳（料號待選定）；P1：電源樹總覽頁，無 BOM 項目）。
