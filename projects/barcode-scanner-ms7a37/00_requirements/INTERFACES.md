# 交接物索引（INTERFACES）

專案：barcode-scanner-ms7a37

> **規則（2026-12-16 老闆定案）**
> - 這是各角色之間共用的「真相來源入口」：開工前先讀本檔，只使用「目前版本路徑」欄的檔案，不要憑檔名猜最新版。
> - 檔案本身維持版本檔名（`_vX.Y_YYYYMMDD`），**不覆蓋、另存新版**；本檔只指向最新版。
> - **只有 PM 可以修改本檔**（它在 `00_requirements/`）。負責角色交付新版時，在回報（`logs/dispatch/` 的交棒稿或產出檔）寫明「INTERFACES.md 需更新哪一列」，由 PM 更新。
> - 路徑相對於 `projects/<專案>/`。尚未產生的交接物，路徑欄寫「（尚未產生）」。
> - 「狀態」欄只寫事實（草稿 / 已被某關卡引用），批准與否以 `GATES.md` 為準。

| 交接物 | 目前版本路徑 | 產出者 | 使用者 | 狀態 | 更新日期 |
|---|---|---|---|---|---|
| 腳位表（Pinmux） | `02_schematic/drafts/g1_circuit_architecture_v0.1_20261221.md`（§7.1 41 腳逐腳表）＋`02_schematic/drafts/schematic_v0.1_20261223.md`（§5.1 datasheet 逐腳對照） | electronics-agent | firmware、pcb-agent | 草稿（G1 已批准、G2 草稿） | 2026-12-24 |
| 網路表（Netlist） | `02_schematic/drafts/design_netlist_g2_v0.4_20261224.json`（pins 172／nc 33，meta.status＝已採用） | electronics-agent | pcb-agent、firmware | 草稿（G2 驗收通過、待批准）＝D-029 基準 v0.2（166／34）＋ D-031 C24（＋2）＋ D-035 D1（＋3）＋ D-036 U1-8（＋1），D1 腳號經 EasyEDA 符號實測修正（1=IO1／2=IO2／3=GND）；**已作廢／不得取用**：`design_netlist_g2_v0.1_20261223.json`（174／34，含 J3-11～J3-18，依 D-029 作廢）、`design_netlist_g2_v0.2_20261223.json`（D-029 基準，已被取代）、`design_netlist_g2_v0.3_20261224.json`（172／33，D1 腳號錯誤致 USB 資料線接地短路） | 2026-12-24 |
| EasyEDA 專案 | `/home/alex_chiang/Documents/EasyEDA-Pro/projects/barcode-scanner-ms7a37-g2-draft`（8 頁 Z1～Z7＋P1） | electronics-agent | pcb-agent | 草稿（已讀回；session `bca739a5-d0cc-44d1-9f58-f062f46ac297`，Z1／Z2／Z6 三頁已於第 19 棒重畫） | 2026-12-24 |
| BOM 草稿 | `02_schematic/drafts/schematic_v0.1_20261223.md`（§9.1 被動元件逐顆＋§9.2 footprint；全板 45 顆元件） | electronics-agent | pcb-agent、manufacturing-agent | 草稿；**全板 BOM 尚未另產獨立檔** | 2026-12-24 |
| 板框（Board outline） | `03_pcb/drafts/pcb_outline_v0.1_20261224.json` | mechanical-agent | pcb-agent | 板框已由老闆 2026-12-26 裁示維持 **49.9 × 69.0 mm**（D-043，採 D-027 案 b 電芯改位；不須 PCB 全面重擺重布）；**定位孔已裁示**（D-047）：49.9×69.0 板四角 **NPTH Ø3.2**，板本地 **(6,6)/(43.9,6)/(6,63)/(43.9,63)**，外殼螺柱須依此同步調整；目前 `holes: []`（尚未寫入，**由 pcb 角色**寫入 board spec 之 `holes` 欄）。★ 機構交付物 v0.6 .scad 之螺柱座標 (8.5,10)/(48.5,10)/(8.5,82)/(48.5,82) 仍對應已被取代之 D-027 案 (a) 52×84 提案，屬待同步項。★ 規格書 §8.1 權威站暫定孔 H1 (4.45,4.50)／H2 (45.45,4.50) 為同排兩孔（X 距離 41.0 mm、Y 距離 0），已被 D-047 取代，待規格書同步更新 | 2026-12-26 |
| PCB 3D（STEP） | （尚未產生） | pcb-agent | mechanical-agent | 草稿待產（產出者 pcb-agent） | — |
| 機構干涉檢查報告 | `04_mechanical/drafts/mechanical_v0.1_20261226.md` | mechanical-agent | pcb-agent、PM | 草稿、待 G4 批准（G4 尚未批准，報告本身即聲明「草稿，非正式版；G4 未批准前不可輸出正式外殼檔」） | 2026-12-26 |
| 韌體腳位標頭（board_pins.h） | （尚未產生） | firmware | electronics-agent（核對） | | |
| 韌體介面差異登錄（G2-13） | `02_schematic/drafts/schematic_v0.1_20261223.md`（§10.4） | electronics-agent | firmware | 草稿（GPIO8 釋出、ALRT＝U1-7、I²C 上拉組歸屬自研板側、IO45 保留面板 MOSI、**CHG_STAT＝U1-8（IO15）**，D-036） | 2026-12-24 |
| ERC 結果 | `02_schematic/drafts/g2_readback_all_pins_v0.2_20261223.md`（§3） | electronics-agent | pcb-agent、firmware | 草稿（專案級 `ercTotal` 41／`ercPass` true／error 0／shorted 0，規則僅 `warn:OBJECTOUTSIDESHEET`；bySheet Z1 0、Z2 0、Z3 21、Z4 15、Z5 0、Z6 0、Z7 0、P1 5，合計 41） | 2026-12-24 |
