# PCB Layout 草稿 v0.1（G3 審查用）

> 本文件為草稿，非正式版；本關（G3）未批准前不可輸出正式 Gerber。
> 對應關卡：G3（PCB Layout、DRC、RF / Power 審查）
> 版本：v0.1　日期：2026-12-24　撰寫角色：ms7a37-product（pcb-agent 職能）
> 前置關卡：G2 已批准（2026-12-24，PM ms7a37-pm）
> 本文件所有數值帶 Tier 標示：A＝datasheet／元件庫規格或 EasyEDA 讀回實測、B＝既有實測或韌體實作、C＝推算、X＝未驗證。
> 本文件為 G3 逐棒整合檔；目前已收錄 §0～§3（第 1～2 棒），§4～§6 待第 3～4 棒補入。

---

## §0 文件資訊

| 欄位 | 內容 |
|---|---|
| 對應關卡 | G3（PCB Layout、DRC、RF / Power 審查） |
| 目前已完成棒次 | 第 1/4 棒（parity）、第 2/4 棒（擺件、板框、keep-out、層堆疊） |
| 尚未完成棒次 | 第 3/4 棒（佈線與 DRC）、第 4/4 棒（RF / Power 審查） |
| 專案 | barcode-scanner-ms7a37 |
| EasyEDA 專案路徑 | `/home/alex_chiang/Documents/EasyEDA-Pro/projects/barcode-scanner-ms7a37-g2-draft` |
| PCB uuid | `780a73dc2883f659`（Board2，父原理圖 Schematic2） |
| session | `bca739a5-d0cc-44d1-9f58-f062f46ac297` |
| 權威網表 | `02_schematic/drafts/design_netlist_g2_v0.4_20261224.json`（D-029） |
| 分棒明細文件 | `03_pcb/drafts/pcb_s2_place_stackup_v0.1_20261225.md`（第 2 棒完整紀錄） |
| 板框 spec | `03_pcb/drafts/pcb_outline_v0.1_20261224.json` |
| place_check 證據 | `03_pcb/drafts/pcb_place_check_v0.1_20261225.json` |
| parity 證據 | `03_pcb/drafts/pcb_parity_v0.1_20261224.json` |
| 狀態 | **草稿，G3 未批准**；未輸出 Gerber／BOM／CPL；未動 GATES.md 欄 3／4／5；未執行 gate_approve.py |

---

## §1 板框與層堆疊

### 1.1 板框（暫定）

| 項目 | 值 | Tier | 來源 |
|---|---|---|---|
| W × H | 49.9 mm × 69.0 mm | B | G1 暫定板框；D-027 電芯 105080 幾何未定案，收斂關卡＝G4 |
| 座標系 | 原點左下、Y 向上、單位 mm | B | `pcb_setup.py outline` spec 格式 |
| 定位孔 | 無（`holes: []`） | A | 機構未產出孔位 |
| 天線禁布區 ANT_KEEPOUT | x 16.0–34.0 mm、y 48.0–69.0 mm | B | 權威站 D-255 暫定值（G1 §11 第 19 項） |

實測讀回：板框 polyline bbox = [-0.127, -0.127, 50.027, 69.127] mm（超出標稱 0.127 mm＝板框線寬 10 mil 之半，屬預期）；禁布區 region bbox = [16.0, 48.0, 34.0, 69.0] mm，layer 12（Multi-Layer），rule types [2,6,5,7] = NO_COMPONENTS／NO_WIRES／NO_POURS／NO_FILLS。Tier A。

### 1.2 層堆疊（D-021）

| 項目 | 值 | Tier | 來源 |
|---|---|---|---|
| 銅層數 | 4（Top／Bottom／Inner1／Inner2） | A | `pcb_Layer.getTheNumberOfCopperLayers()` → 4；`getAllLayers()` 顯示 Inner1／Inner2 status=1、Inner3～Inner32 status=0 |
| 總板厚 | 1.600 mm（62.993112 mil） | A | `pcb_Layer.getStackup().totalThickness` |
| 銅厚 | Top 1.3789 mil／Bottom 1.3780 mil（≈1 oz） | A | getStackup 逐層 thickness |
| 介質 | Dielectric1，FR4，εr 4.5，59.4488 mil（1.510 mm） | A | getStackup；**尚未細分為 4 層 core／prepreg** |
| 阻焊 | Top／Bottom 各 0.3937 mil | A | getStackup |
| 過孔 | 53 顆，53/53 皆為貫通孔（viaType=0，盲埋規則名皆空） | A | `pcb_PrimitiveVia.getAll()`；Ø24 mil 焊盤／Ø12 mil 鑽孔 |
| 各層走線數 | Top 440／Bottom 2／Inner1 81／Inner2 46 | A | `pcb_PrimitiveLine.getAll()` 依 layer 分統計 |
| 製程規則集 | **仍為 JLCPCB Capability(Two Layers Board)** | A | `pcb_Drc.getCurrentRuleConfigurationName()`；Multiple Layers Board 未能套用（見 §7） |

層用途規劃（D-021）：L1 Top＝元件面／天線、L2 Inner1＝GND 平面、L3 Inner2＝電源平面、L4 Bottom＝訊號。**Inner1／Inner2 的 copper pour 尚未鋪設**（屬第 3 棒）。

---

## §2 匯入與一致性比對（parity）

| 項目 | 值 | Tier |
|---|---|---|
| 原理圖 → PCB 匯入 | 完成（force 匯入） | A |
| parts 比對 | 45／45 相符，refs_only_in_netlist = []、refs_only_in_pcb = [] | A |
| nets 比對 | 37／37 相符，net_problems = []、pcb_nets_not_in_netlist = [] | A |
| 結論 | **parity: ok** | A |

原始證據：`03_pcb/drafts/pcb_parity_v0.1_20261224.json`（第 1 棒產出，本棒未覆蓋）。

---

## §3 元件擺放（place_check）

最終 `place_check`（edge 0.75 mm、`--exempt J3`）：

```
{"ok": true, "off_board": [], "edge": [], "keepout": [], "hole": [], "overlap": [], "no_bbox": [], "counts": {"parts": 45, "on_board": 45, "off_board": 0, "edge": 0, "keepout": 0, "hole": 0, "overlap": 0, "no_bbox": 0}, "result": "ok", "placed_all": true}
```

| 檢查項 | 結果 | 說明 |
|---|---|---|
| parts／on_board | 45／45 | 全部元件在板上，無 off_board |
| edge | 0 | 不加 `--exempt` 時唯一違規為 J3（左 0.17 mm），已說明理由 |
| keepout | 0 | 初測 9 顆落入 ANT_KEEPOUT，經 3 輪搬移後清零 |
| hole | 0 | 本板無定位孔，無檢查對象 |
| overlap | 0 | 同層 bbox 重疊已清零 |
| no_bbox | 0 | 無 |
| **result** | **ok** | Tier A |

`--exempt J3` 理由：microSD 卡座為板緣型連接器，插拔機構要求貼齊板緣；J3 已移至 bbox 右緣 15.88 mm，不侵入禁布區 x16.0 mm 起界。J6 原為 edge 違規，已於第 3 輪修正，現四邊皆 ≥0.75 mm，不再需要 exempt。

分區（天線／MCU、電源樹、USB-C、掃碼、SD、I²C）、每區元件清單、3 輪擺件過程與逐輪 place_check 原文，見 `03_pcb/drafts/pcb_s2_place_stackup_v0.1_20261225.md` §3、§4。全部 45 顆元件之 ref／x／y／rot／layer 已由 `pcb_PrimitiveComponent.getAll()` 逐一讀回比對，與該文件 §3 座標表一致（Tier A）。

---

## §4 佈線與 DRC

**尚未執行（本棒範圍不含）。** 屬 G3 第 3/4 棒。

預定項目：全板佈線、Inner1 GND 平面、Inner2 電源平面鋪設、DRC（嚴格模式）與違規逐條判讀。

---

## §5 RF 審查

**尚未執行。** 屬 G3 第 4/4 棒。

預定項目：天線禁布淨空複核、USB D+/D− 差分路徑與 ESD 陣列 D1 之距離、I²C 上拉與掃碼介面走線、層間過孔策略。

---

## §6 Power 審查

**尚未執行。** 屬 G3 第 4/4 棒。

預定項目：D-030（TPS63020 不補 VINA 旁路電容）、D-031（輸出電容 3×22 µF）、D-032（PS/SYNC 接 GND）、D-038（充電 Rs 2.2 kΩ → 454.5 mA）、VBAT／SYS_3V3 載流與壓降。

---

## §7 未驗證與未解事項

| # | 項目 | 狀態 | 需老闆裁示 |
|---|---|---|---|
| 1 | 製程規則集仍為 Two Layers Board，未切成 Multiple Layers Board | **未完成**：EasyEDA API 對系統規則集回 false（`overwriteCurrentRuleConfiguration`、`saveRuleConfiguration`），doc 明載「系統配置不允許修改和覆蓋」；需老闆於 GUI 手動切換 | **是** |
| 2 | 物理疊層編輯器仍為 2 層結構，無 Inner1／Inner2 介質條目 | **未完成**：`PCB_Layer.save/overwritePhysicalStackingConfiguration` 回 false，需老闆於 GUI 層管理器設定 4 層疊層（總板厚 1.6 mm 已正確） | **是** |
| 3 | 板框 49.9×69.0 mm 為暫定值 | **暫定**：D-027 電芯幾何未定案；G4 若加長板框，本棒全部座標須重做 | 否（需知悉） |
| 4 | D1（USB ESD）距 J4 USB-C 極遠（x22.95/y3.20 vs x37.43/y55.90） | **未優化**：本棒只處理禁布／板緣／重疊三條規則；D-035 要求靠近 USB D+/D−，待第 3 棒處置 | 否 |
| 5 | 天線禁布區與面板 VA 禁銅區重疊 | **待裁示**：G1 §11 第 19 項列為 G3／G4 收斂項 | **是** |
| 6 | 定位孔未設（機構未產出） | 待 G4 | 否 |
| 7 | J3 板緣淨空僅 0.17 mm | 已列 `--exempt`；板廠最小邊距待 G5 DFM 複核 | 否 |
| 8 | 擺位僅依三條量測規則，未做去耦距離與訊號流向最佳化 | 待第 3／4 棒 | 否 |
| 9 | 磁碟檔 `PCB1.epcb2` 是否已寫入本輪擺位 | **未驗證**：`pcb_Document.save()` 回 true，但 agent 端 `ls` 路徑含 `easyeda-pro` 被 deny 規則擋下，無法檢查時戳；請老闆端開啟 PCB 目視複核 | 否 |
| 10 | J6 整板接腳表未取得（D-034）、J3 腳位為推定 | 承接自 G2，本棒未改 | 否 |

---

## §8 與 DECISIONS.md 之一致性

| 決策 | 狀態 | 備註 |
|---|---|---|
| D-021（4 層／1.6 mm／1 oz／無盲埋孔） | **部分符合** | 銅層數、板厚、銅厚、無盲埋孔皆符合；規則集名稱與物理疊層條目未完成（§7 #1／#2） |
| D-018（板載天線，不設外接天線） | 符合 | U1 已移出禁布區，天線朝板上方 |
| D-016（全案 0603，電源電容 0805） | 符合 | 本棒未更換封裝 |
| D-017（IC／連接器手焊友善封裝） | 符合 | 未變更 |
| D-024（MAX17048 為 8-Lead TDFN-EP，D-017 例外） | 符合 | U4 擺於 I²C 區，未變更封裝 |
| D-025（TPS63020 為 VSON-14-EP，D-017 例外） | 符合 | U3 擺於電源樹區 |
| D-013（獨立電量計 IC） | 符合 | U4 與 U1 分區擺放 |
| D-014（單一 I²C 匯流排） | 符合 | 未改接線 |
| D-007（SD 卡 16 GB） | 符合 | J3 卡座已擺位 |
| D-027（電池 105080，幾何交 G4） | 符合 | 用暫定板框並明標，未自行裁示 |
| D-029（網表採 v0.4） | 符合 | 未改網表 |
| D-035（USB D+/D− 加 ESD 陣列 D1） | **部分符合** | D1 已擺位但距 J4 遠，待第 3 棒 |
| D-030／D-031／D-032／D-036／D-038 | 未適用於本棒 | 分別屬第 4 棒（Power）與第 3 棒（走線） |
| D-037（CST328 I²C 位址 0x1A） | 已收斂 | 本棒不涉及 |

---

## §9 本關不涵蓋

- 不做 RF／Power 審查結論、不做阻抗量測（§5／§6，第 4 棒）。
- 不做機構建模、PCB 干涉、面積帳（G4）。
- 不輸出 Gerber／BOM／CPL／STEP（G5，且 G3 未批准）。
- 不改 G2 原理圖與網表；不動 DECISIONS.md；不動 GATES.md 欄 3／4／5；未執行 gate_approve.py。
- 不寫入 `03_pcb/` 與 `08_release/` 以外之目錄。

---

## §10 工具鏈與自我檢查紀錄

| 步驟 | 實際命令／路徑 | 結果 |
|---|---|---|
| 層數 | `pcb_setup.py … layers --copper 4` | 失敗兩次：`{"ok": false, "error": "EasyEDA 沒有回傳 JSON：invoke"}`；改以 MCP `invoke` 執行 `pcb_Layer.setTheNumberOfCopperLayers(4)` → 讀回 4 層 ✔ |
| 製程規則 | `pcb_setup.py … rules --name "JLCPCB Capability(Multiple Layers Board)"` | `{"ok": true, "before":"…(Two Layers Board)","after":"…(Two Layers Board)","verified": false}` → 未生效，見 §7 #1 |
| 板框 | `pcb_setup.py … outline_clear` → `pcb_setup.py … outline --spec …` | outline_clear：before {outline:1,regions:1} → after 全 0；outline：ok，bbox [-0.127,-0.127,50.027,69.127]、regions 1、keepouts 1 ✔ |
| 擺件 | MCP `invoke`：`pcb_PrimitiveComponent.modify(id, {x, y})`，3 輪 + 1 次收尾 | 每輪以 `beginCommandGroup`／`commitCommandGroup` 包住，失敗 rollback；每輪後 `place_check` 實測 |
| 擺件檢查 | `pcb_setup.py … place_check --spec … --edge 0.75 [--exempt J3]` | 最終 `result: ok` |
| 存檔 | MCP `invoke`：`pcb_Document.save()` | 回 true；磁碟時戳未驗證（deny 規則） |
| 讀回 | `pcb_Layer.getStackup()`／`getTheNumberOfCopperLayers()`／`getAllLayers()`、`pcb_Drc.getCurrentRuleConfigurationName()`／`getAllRuleConfigurations()`、`pcb_PrimitiveLine/Via/Region/Component.getAll()` | 見 §1、§2、§3 |

自我檢查（依 skill `easyeda-design-recipe`）：
- 料號對數值：45 顆元件與 G2 網表 parity ok，未更換任何料號 → OK。
- 極性：本棒未動接線與元件方向（僅平移），極性不受影響 → OK（走線極性由第 3 棒覆核）。
- 圖面：本棒未產出 PCB 擺位 PNG（`sch_export_png.py` 為原理圖工具）→ **未驗證**，待第 3 棒或 G4 一併產出。
- 修正：3 輪後 place_check 全綠；唯一帶條件項為 J3 板緣淨空（已列 `--exempt` 並說明理由）。

未改動文件：`DECISIONS.md`、`GATES.md`（欄 3／4／5）、`pcb_parity_v0.1_20261224.json`。
