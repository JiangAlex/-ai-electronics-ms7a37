# G3 第 2/4 棒：擺件、板框、keep-out 與層堆疊（v0.1）

| 項目 | 內容 |
|---|---|
| 專案 | barcode-scanner-ms7a37 |
| 關卡 | G3（PCB Layout、DRC、RF / Power 審查）第 2/4 棒 |
| 棒次 | G3-work-46（queue gate-barcode-scanner-ms7a37-g3，第 46/46 棒；G3 第 2/4 棒，**第 2 次退回修改**；前一棒 G3-work-39 為第 1 次退回修改） |
| 日期 | 2026-12-25 |
| 角色 | ms7a37-product（pcb-agent 職能） |
| session | `bca739a5-d0cc-44d1-9f58-f062f46ac297`（origin=user；未使用 session.abort、未重開 EasyEDA、未改連線模式） |
| PCB uuid | `780a73dc2883f659` |
| 對應決策 | D-021（4 層／1.6 mm／1 oz／無盲埋孔）、D-018（板載天線不設外接天線）、D-007（16 GB SD 卡）、D-016（被動元件 0603）、D-024／D-025（封裝例外）、D-027（電芯幾何交 G4 暫不定案）、D-039（GUI 重建 4 層實體層堆疊）、D-040（內層重新分配）、D-041（G3 得以帶著 U-22 批准、U-22 於 G4 與 D-040 同批收斂）、**D-042（老闆 2026-12-25 答覆 Q-G3-2：接受內層銅厚 0.5 oz；D-021 銅厚條款補註為「外層 1 oz／內層 0.5 oz」；U-23 收斂關卡由 G5 前移至 G4，與 D-040 同批向板廠確認四層 1 oz 可得性，不可得即以 0.5 oz 結案）** |
| 前置關卡 | G2 已批准（本棒不動 G2 網表，接線基準＝`02_schematic/drafts/design_netlist_g2_v0.4_20261224.json`，D-029） |
| 聲明 | **本文件為草稿，非正式版；G3 未批准前不可輸出正式 Gerber／BOM／CPL。** 本棒未執行 gate_approve.py、未改 GATES.md 欄 3／4／5、未改 DECISIONS.md、未寫 `08_release/`。 |
| 本棒範圍 | 擺件、板框、keep-out、層堆疊。**本棒不佈線、不跑 DRC、不修改 `pcb_v0.1_20261224.md`、不產 PNG、不算 R16 發熱功率、不新增 §11。** |
| 配套檔案 | `03_pcb/drafts/pcb_outline_v0.1_20261224.json`（板框 spec）、`03_pcb/drafts/pcb_place_check_v0.1_20261225.json`（place_check 原文）、`logs/worklog/g3_work2_place_stackup_20251225.md`（工作日誌） |

> **退回修改說明（第 0 次退回）**：QA 報告 `logs/verify/qa/queue_gate-barcode-scanner-ms7a37-g3_G3_qa3_1798189155.json` 列兩條 fail。其中第一條（禁布區覆銅面積數值互斥：舊量測值與 0.00 mm² 兩種結論）與第二條（D-039 加註未落實）所引用之檔案包含本棒交付物 `03_pcb/drafts/pcb_outline_v0.1_20261224.json` 與本檔，故本棒就這兩點實作修正：① 禁布區覆銅數值全面統一為 **0.00 mm²**（依第 3 棒 `pcb_drc_v0.1_20251225.json` 第 152-304 行實測原文，並經本棒獨立 read-only 量測交叉驗證）；② 實際補上 D-039 之 GUI 四層實體堆疊加註於 §1.1／§1.4 與 §5（第 4 棒交付物 `pcb_v0.1_20261224.md`、`pcb_rf_power_v0.1_20251225.json`、`logs/worklog/g3_work4_rf_power_report_20251225.md` 屬第 4 棒，本棒未觸碰）。
>
> **退回修改說明（第 1 次退回，2026-12-25 G3-work-39）**：QA 報告 `logs/verify/qa/queue_gate-barcode-scanner-ms7a37-g3_G3_qa4_1798200437_r2.json`（17 項檢查：14 pass／3 fail）列 4d／4e／4f／4g 四條理由。**屬本棒者為 4e（禁布區殘餘未解項口徑矛盾）、4f（引用行號漂移）、4g（D-041 未反映）**；4d（內層銅厚未如實揭露）所引用之檔案為 `pcb_v0.1_20261224.md`（最終報告）與 `pcb_s3_routing_drc_v0.1_20251225.md`，屬第 4 棒，本棒未觸碰（當時本棒既有口徑「內層 0.59843 mil／0.5 oz 待老闆裁示」尚未被裁示推翻；該口徑已於第 2 次退回（G3-work-46）依 D-042 更新，詳見本檔第 2 次退回說明）。本棒本版修正：
> ① **4e**：禁布區殘餘未解項之敘述已由舊版口徑（把覆銅殘餘項寫成「已無待辦」的三種語句：疑點清除、免 GUI 目視佐證、交棒項撤回）改為：「覆銅面積數值 0.00 mm² 已定案（該數值不再需要確認），但 NO_POURS 對內層 poured 是否逐條生效仍無法由 API 確認，仍待老闆於 GUI 切 Inner2 層目視 X 16.5-33.5／Y 48.0-69.0 mm 佐證，收斂 G4（依 D-041，與 D-040 同批處理）」；交棒項**保留**。
> ② **4f**：引用第 3 棒 `pcb_drc_v0.1_20261225.json` 原文之行號更正為「**第 152-304 行**」（`ko_area_mm2` 實際位於第 268／281 行）；舊行號（QA 報告 4f 所指之錯誤區段）已全部移除，本檔內不再出現該舊行號寫法。
> ③ **4g**：補入 D-041 裁示狀態（見本檔標頭「對應決策」列、§3.1、§5 第 5 點、§6.3）——G3 得以帶著 U-22 批准、U-22 於 G4 與 D-040 同批收斂。本棒交付物不設獨立之一致性表（該表屬最終報告 §8，第 4 棒範圍）。
> 依 `logs/dispatch/qa4_three_fixes_20251225.md` 禁止事項第 1 條，本棒**未改板子**（未重鋪覆銅、未動 keep-out、未移 J3）、**未重跑** place_check／DRC／parity，**未回填或反轉任何實測數值**；本棒交付物所載之實測值全部沿用前版（G3-work-25，2026-12-25T18:2x）之實測原文。
>
> **退回修改說明（第 2 次退回，2026-12-25 G3-work-46）**：PM 第 2 次驗收（`logs/verify/queue_gate-barcode-scanner-ms7a37-g3_G3_review_2.json`，result＝fail）列補件 P-1～P-6；**屬本棒者為 P-5（本檔與 `pcb_outline_v0.1_20261224.json`）與 P-6（本工作日誌）**。本棒本版**只改敘述、只改敘述內之裁示狀態，未重跑任何量測、未改動任何實測數值**：
> ① **內層銅厚（U-23）改為已由 D-042 答覆**：老闆 2026-12-25 答覆 Q-G3-2＝(a) 接受內層 0.5 oz，落檔 `DECISIONS.md` D-042（第 48 行；狀態「老闆本人答覆（2026-12-25）／已確認（老闆 2026-12-25 答覆（經 relay_queue），via＝老闆經 8766 網頁）」；來源 `logs/queue/answers/gate-barcode-scanner-ms7a37-g3__G3.json` 第 9 行、`logs/owner_rulings.jsonl` 第 8 筆）。本檔 §1.4 層堆疊表內層備註、§1.5 銅厚列、§5 結論第 1 點、§6 待老闆裁示第 2 項均改為「**已由 D-042 答覆（接受內層 0.5 oz；D-021 銅厚條款補註為外層 1 oz／內層 0.5 oz）；U-23 收斂關卡由 G5 前移至 G4，與 D-040 同批向板廠確認四層 1 oz 可得性，不可得即以 0.5 oz 結案**」。**D-021 整體判定仍為「部分符合」**（skew 1.263 mm／FS 69.954 mm 未達標，U-4／U-5 不受本裁示影響）。
> ② **U-21 口徑統一（同一處口徑不一致）**：本檔 §6 原將「J3 殘餘違規之處置」列為待老闆裁示，與最終報告 `pcb_v0.1_20261224.md` §7 U-21（需老闆裁示＝否，除非 G4 需移動禁布區或 J3）不一致；**以最終報告為準**統一為「否（除非 G4 需移動禁布區或 J3）」，並載明 **D-042 不涉 U-21（U-21 收斂 G4／G5）**。
> ③ **U-22 口徑不動**：覆銅面積 0.00 mm² 已定案、NO_POURS 對內層 poured 是否逐條生效仍無法由 API 確認、待老闆 GUI 目視佐證、交棒項保留、收斂 G4（依 D-041）——本版未動此口徑（依 PM 硬性約束）。
> 依 PM 硬性約束：本棒**未改動任何實測數值**（層堆疊 4 銅層／3 介質／1.5862 mm、外層 1.37795 mil、內層 0.59843 mil、place_check keepout 1／edge 0-1、禁布區覆銅 Inner1／Inner2 皆 0.00 mm²、板框 49.9 × 69.0 mm、keepout x 16.0-34.0／y 48.0-69.0 mm）、**未動 PCB、未重鋪覆銅、未改禁布區、未移 J3、未重跑 place_check／DRC／parity**、未改 DECISIONS.md、未動 GATES.md 欄 3／4／5、未執行 gate_approve.py、未寫 `08_release/`。

---

## 1. 層堆疊

### 1.1 實測銅層（Tier A，工具原文）

`python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/pcb_setup.py --session bca739a5-d0cc-44d1-9f58-f062f46ac297 --pcb 780a73dc2883f659 status`

```
{"ok": true, "op": "status", "parts": 45, "nets": 37, "copper": ["Top Layer", "Bottom Layer", "Inner1", "Inner2"], "tracks": 608, "vias": 57, "outline": 1, "rules": "JLCPCB Capability(Multiple Layers Board)", "dfm": {"available": false, "reason": "NOT_PRIVATE", "buildType": "unknown"}}
```

exit_code=0、error=null。→ **銅層 4 層已落實**（D-021），規則組已為 `JLCPCB Capability(Multiple Layers Board)`。

### 1.2 `pcb_setup.py layers --copper 4` 執行結果（未回傳 JSON）

```
{"ok": false, "error": "EasyEDA 沒有回傳 JSON：invoke"}   exit_code = 1
```

本棒於 2026-12-25T18:20 與 18:21 各執行一次，兩次輸出相同後停止（未做第 3 次）。內部錯誤原文取不到，**不臆造**。→ 該 op 本次無可引用之成功輸出，列為「未驗證（指令未回傳）」。銅層數以 `status.copper` 與 `getStackup()` 雙來源實測確認（見 §1.4），D-021 之 4 層結論仍成立。

### 1.3 `pcb_setup.py rules --name "JLCPCB Capability(Multiple Layers Board)"` 執行結果

```
{"ok": true, "op": "rules", "before": "JLCPCB Capability(Multiple Layers Board)", "after": "JLCPCB Capability(Multiple Layers Board)", "verified": false}
```

exit_code=0、error=null。`verified: false` 為工具設計（`tools/easyeda/pcb_ops.js` 第 63–64 行註解：讀回之當前規則組與儲存形狀不同、名稱標籤不變，無法在此證明 equality，故一律回 false），非失敗。判定改用 `status.rules` 讀回 → 已確認為 Multiple Layers Board。

### 1.4 實體層堆疊表（`pcb_Layer.getStackup()` 實測，單位 mil，Tier A）

> **D-039 加註**：D-039（老闆 2026-12-25 裁示）＝選方案 1，在 EasyEDA GUI 重建 4 層實體層堆疊；方案 2（改 2 層板）與方案 3（以 2 層規則組驗收）已被否決。**D-039 已由老闆於 2026-12-25 於 EasyEDA GUI 完成四層實體堆疊（物理疊層 4 層 → 規則組切 Multiple Layers Board → 存檔），PM 已實測驗收**（存檔 `PCB1.epcb2` mtime 2026-12-25T12:18:24）。本棒於 2026-12-25T18:2x 以 `pcb_setup.py status`（`copper` = Top/Bottom/Inner1/Inner2、`rules` = Multiple Layers Board）與 `pcb_Layer.getStackup()`（下表，4 銅層＋3 介質、總厚 62.44881 mil）**再次實測確認四層實體堆疊仍然生效**。agent 端未自行改動物理疊層或規則組。

| 順序 | 層 | layerId | 層型 | 材質 | 厚度 (mil) | 厚度 (mm) | 備註 |
|---|---|---|---|---|---|---|---|
| 1 | Top Solder Mask Layer | 5 | TOP_SOLDER_MASK | — | 0 | 0 | — |
| 2 | Top Layer | 1 | TOP | Outer layer thickness 1oz | 1.37795 | 0.035 | 外層 1 oz（D-021） |
| 3 | 介电1 | 361 | SUBSTRATE | 7628 RC49% 8.6mil | 8.28346 | 0.210 | εr 4.4 |
| 4 | **Inner1** | 15 | SIGNAL | Inner layer thickness | 0.59843 | 0.0152 | 內層 0.5 oz（**已由 D-042 裁示接受**，見 §1.5） |
| 5 | Dielectric2 | 362 | SUBSTRATE | 1.1mm H/HOZ Copper | 41.92913 | 1.065 | εr 4.43 |
| 6 | **Inner2** | 16 | SIGNAL | Inner layer thickness | 0.59843 | 0.0152 | 內層 0.5 oz（**已由 D-042 裁示接受**，見 §1.5） |
| 7 | Dielectric3 | 363 | SUBSTRATE | 7628 RC49% 8.6mil | 8.28346 | 0.210 | εr 4.4 |
| 8 | Bottom Layer | 2 | BOTTOM | Outer layer thickness 1oz | 1.37795 | 0.035 | 外層 1 oz（D-021） |
| 9 | Bottom Solder Mask Layer | 6 | BOT_SOLDER_MASK | — | 0 | 0 | — |

**總厚：62.44881 mil = 1.5862 mm**（D-021 目標 1.6 mm，差 −0.0138 mm，落在 1.6 mm ±10% 內；D-021 未指定容差，此判定依 JLCPCB 常見 ±10%，**待確認**）。

**內層鋪銅實測（Tier A）**：`pcb_PrimitivePour.getAll()` → 2 個（layer 15 net GND；layer 16 net SYS_3V3）、`pcb_PrimitivePoured.getAll()` → 2 個。

### 1.5 層堆疊之未驗證／待確認

| 項目 | 狀態 | 說明 |
|---|---|---|
| 內層銅厚 0.59843 mil（0.5 oz） | **已由 D-042 答覆（接受 0.5 oz）** | D-021 原條文只寫「1 oz」未區分內外層；**老闆 2026-12-25 答覆 Q-G3-2＝(a) 接受內層 0.5 oz**（`DECISIONS.md` D-042），D-021 銅厚條款補註為「外層 1 oz／內層 0.5 oz」。**U-23 收斂關卡由 G5 前移至 G4**，與 D-040 內層重分配同批向板廠確認四層 1 oz 製程可得性；若板廠不提供四層 1 oz，本項即以 0.5 oz 結案。 |
| `getAllPhysicalStackingConfigurations()` | 未驗證（未用於判定） | 前次 PM 實測回 []、`getCurrentPhysicalStackingConfigurationName()` 回 None，且與 `getStackup()`／存檔 LAYER_PHYS 並存不一致 → 不以此 API 判斷層數。 |
| 無盲埋孔 | 符合（D-021） | 實測過孔 57 顆全部為貫通型（`pcb_PrimitiveVia`），無盲孔／埋孔實例；`status.vias` = 57。 |
| `pcb_setup.py layers --copper 4` | 未驗證（指令未回傳 JSON） | 見 §1.2；層數以 `status.copper` 與 `getStackup()` 雙來源實測確認。 |
| D-040 三項（Inner1 恢復整塊 GND、USB D+/D− 改走 L1、Inner2 只留 SYS_3V3） | **未落實，屬第 3 棒** | 本棒不佈線、不動內層；差距交第 3 棒處理，本棒僅記錄。 |

---

## 2. 板框

### 2.1 板框來源與暫定狀態

| 項目 | 值 | 來源／狀態 |
|---|---|---|
| 寬 W | 49.9 mm | G1 暫定板框（**暫定、未經 G4 確認**） |
| 高 H | 69.0 mm | G1 暫定板框（**暫定、未經 G4 確認**） |
| 定位孔 holes | `[]`（無） | 機構未產出板框與螺柱位置 → 本棒不臆造孔位 |
| 座標系 | mm，原點左下、Y 向上 | 全案一致 |

**狀態聲明：本板框為暫定值，收斂關卡＝G4。D-027 明載電芯幾何方案（105080，長邊 80–82 mm）交 G4 暫不定案，長邊超出現板框 69.0 mm 達 11–13 mm。本棒不自行裁示 D-027。** 若 G4 採 D-027 選項 (a) 板框加長，本板之擺位與佈線須重做。

### 2.2 板框與禁布區之實測回讀（Tier A，2026-12-25T18:2x）

| 物件 | 實測 | 標稱 | 差異原因 |
|---|---|---|---|
| 板框 polyline（layer 11，1 條） | bbox [−0.127, −0.127, 50.027, 69.127] mm | 0,0 → 49.9,69.0 | 板框線寬 10 mil，向外各多 0.127 mm |
| 禁布區 region（layer 12，1 個） | bbox [16.005, 47.997, 34.003, 69.003] mm | x 16.0–34.0／y 48.0–69.0 | region 實際左界 16.005 mm（多 0.005 mm）→ **此 0.005 mm 差異是 §4.4 殘餘違規「實際幾何有 3 µm 淨空、place_check 仍判違規」的成因** |
| region ruleType | [2, 6, 5, 7] | — | 2=NO_COMPONENTS、6=NO_WIRES、5=NO_POURS、7=NO_FILLS（禁元件／禁走線／禁鋪銅／禁填充） |

`pcb_setup.py outline --spec …` 執行結果（2026-12-25T18:22）：

```
{"ok": false, "error": "pcb_ops.js 失敗", "detail": {"code": "EXECUTION_ERROR", "message": "outline failed (rolled back: true): Error: outline / regions / free pads already exist; run outline_clear first", "cause": {"name": "Error"}}}   exit_code = 1
```

板框與禁布區早已存在於 PCB，op 依防護回退（rolled back: true，板面未變更）。本棒**不執行 `outline_clear` 再重建**（清除會同時刪掉板框線與禁布區 region，重建失敗將使板面失去板框），改以 read-only 回讀確認與 spec 一致。

---

## 3. 天線 keep-out

| 項目 | 值 | 來源 |
|---|---|---|
| 名稱 | ANT_KEEPOUT | 本棒 spec |
| 範圍 | X 16.0–34.0 mm／Y 48.0–69.0 mm | 權威站 D-255 暫定值（G1 §11 第 19 項，列給 G3／G4 處理） |
| 規則 | 禁元件／禁走線／禁鋪銅／禁填充（ruleType [2,6,5,7]） | PCB region 實測 |
| 實作 | region 1 個 @layer 12，bbox [16.005, 47.997, 34.003, 69.003] | 實測回讀 |

**與舊版中間產物之差異（取捨理由）**：舊版中間產物曾用 x 15.3–34.3／y 62.0–69.0（僅覆蓋板頂 7 mm，無法涵蓋 WROOM-1 天線所需淨空）。本版改採權威站 D-255 暫定值。**此變更即造成 J3 殘餘違規**（J3 bbox 右緣 16.00 mm 越過標稱左界 16.000 mm）——保留 D-255 值是為了不自行裁示權威站暫定值，殘餘違規改以本棒 §4.4 記錄並交 G4。

**U1（ESP32-S3-WROOM-1 模組本體）實測 bbox = [16.90, 21.80, 35.90, 47.96] mm**，禁布區 y 起界 48.0 mm → 模組本體不侵入禁布區，天線朝板上方伸出，方向符合 D-018（板載天線、不設外接天線）。

### 3.1 禁布區覆銅侵入量測：**0.00 mm²**（已量測確認）

| 項目 | 值 | 來源／方法 |
|---|---|---|
| Inner1（GND）覆銅在禁布區內面積 | **0.00 mm²** | 第 3 棒 `03_pcb/drafts/pcb_drc_v0.1_20261225.json` 第 152-304 行實測原文（`ko_area_mm2` 實際位於第 268 行）：`Inner1_GND.ko_area_mm2 = 0.0`、`ko_cells_covered = 0`（共 6048 格） |
| Inner2（SYS_3V3）覆銅在禁布區內面積 | **0.00 mm²** | 同上（第 152-304 行；`ko_area_mm2` 實際位於第 281 行）：`Inner2_SYS_3V3.ko_area_mm2 = 0.0`、`ko_cells_covered = 0` |
| 禁布區內其他物件 | 走線 0 條、過孔 0 顆、元件 0 顆、焊盤 0 個 | 同上 `other_objects_in_keepout`；本棒 read-only 複量 `pads_bbox_in_keepout = 0`、`components_bbox_in_keepout = 0` |
| 禁布區 bbox（實測） | X 16.005–34.003 mm／Y 47.997–69.003 mm | 本棒 read-only 量測 |

**本棒獨立交叉驗證（2026-12-25T18:2x，MCP read-only 重解析 `pcb_PrimitivePoured.getAll()`）**：以兩種座標單位假設各做一次偶奇 point-in-polygon 覆蓋判定（0.25 mm 網格、禁布區內 6048 格），結果如下。

| 單位假設 | Inner1 fill bbox / 面積 | Inner2 fill bbox / 面積 | 禁布區覆蓋 |
|---|---|---|---|
| 0.254 mm/原始單位（＝10 mil） | [0.602, 0.358, 51.275, 68.398] mm／2488.36 mm² | [0.602, 0.358, 50.293, 68.398] mm／3020.02 mm² | 0 格 → **0.00 mm²** |
| 0.0254 mm/原始單位（＝1 mil） | [0.06, 0.036, 5.128, 6.84] mm／24.88 mm² | [0.06, 0.036, 5.029, 6.84] mm／30.20 mm² | 0 格 → 0.00 mm² |

**單位判定**：採用 0.254 mm/原始單位（10 mil）。此假設下覆銅 fill bbox 涵蓋整片 49.9 × 69.0 mm 板框（與 poured fill 應覆蓋全板之物理事實相符）；0.0254 mm 假設下 fill bbox 僅 5.1 × 6.8 mm，遠小於板框，物理上不可能。

**因此：前版記載之「Inner2（SYS_3V3）覆銅侵入禁布區」之另一個互斥數值係 poured fill 座標單位被解讀為 mil（實際為 10 mil）所致的量測假象，已更正為 0.00 mm²。** 本棒未修改 PCB、未重鋪覆銅、未改禁布區。

**殘餘未解項（保留，不得寫成已無待辦）**：覆銅面積數值 **0.00 mm² 已定案**（該數值不再需要確認）；但「引擎 NO_POURS 對內層 poured 覆銅是否逐條生效」**無法由 API 確認**——API 讀回之 poured fill 多邊形在禁布區內無覆銅，不等於 GUI 所見內層銅必被挖空。故仍需老闆在 EasyEDA GUI 切 **Inner2 層**目視 **X 16.5-33.5／Y 48.0-69.0 mm** 佐證。**收斂關卡 G4（依 D-041，與 D-040 內層重分配同批處理）；需老闆裁示：否（可否帶著批准已由 D-041 裁示）**，但 GUI 目視佐證之要求仍保留。DRC 於 4 層規則組下回 0 錯誤，**DRC 0 不作為禁布區已挖空之依據**。此口徑與最終報告 `pcb_v0.1_20261224.md` §7 U-22、§8 D-018 一致。

**本交叉校準之已知限制（如實揭露）**：以 57 顆過孔位置對同網路 poured 覆銅做包含判定之自我一致性校準，38/57 顆過孔落在任一層覆銅內；「同層覆銅」命中 0 顆，因 poured primitive 之 layer 屬性（15／16）與 via 層屬性之比對在本量測程式內無法對應（via API 的 layer 欄位語意不同）。故本交叉校準**不作為 0.00 mm² 結論之唯一依據**；結論主要依據為上述 fill bbox 物理合理性、禁布區內其他物件計數全為 0，以及第 3 棒原始量測檔之原文。

---

## 4. 擺位

### 4.1 place_check 實測原文（Tier A，本棒重新執行，2026-12-25T18:21）

命令：
```
python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/pcb_setup.py --session bca739a5-d0cc-44d1-9f58-f062f46ac297 --pcb 780a73dc2883f659 place_check --spec /home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/03_pcb/drafts/pcb_outline_v0.1_20261224.json --edge 0.75 --exempt J3
```

輸出（完整原文見 `pcb_place_check_v0.1_20251225.json` 第 5–30 行）：
```
{"ok": true, "off_board": [], "edge": [], "keepout": [{"ref": "J3", "keepout": "ANT_KEEPOUT"}], "hole": [], "overlap": [], "no_bbox": [], "counts": {"parts": 45, "on_board": 45, "off_board": 0, "edge": 0, "keepout": 1, "hole": 0, "overlap": 0, "no_bbox": 0}, "result": "VIOLATIONS", "placed_all": true}
```

不加 `--exempt` 的對照組（完整原文見同檔第 36–67 行）：
```
{"ok": true, "off_board": [], "edge": [{"ref": "J3", "margins_mm(left,bottom,right,top)": [0.3, 47.29, 33.9, 7.15], "need": 0.75}], "keepout": [{"ref": "J3", "keepout": "ANT_KEEPOUT"}], "hole": [], "overlap": [], "no_bbox": [], "counts": {"parts": 45, "on_board": 45, "off_board": 0, "edge": 1, "keepout": 1, "hole": 0, "overlap": 0, "no_bbox": 0}, "result": "VIOLATIONS", "placed_all": true}
```

### 4.2 結果表

| 檢查項 | --exempt J3 | 不加 --exempt | 判定 |
|---|---|---|---|
| parts / on_board | 45 / 45 | 45 / 45 | 45 顆全部在板上 |
| off_board | 0 | 0 | 通過 |
| edge | 0 | **1**（J3，左邊距 0.30 mm < 0.75 mm） | 殘餘項 |
| keepout | **1**（J3 vs ANT_KEEPOUT） | **1** | 殘餘項 |
| hole | 0 | 0 | 通過 |
| overlap | 0 | 0 | 通過 |
| no_bbox | 0 | 0 | 通過 |
| **result** | **VIOLATIONS** | **VIOLATIONS** | **擺件尚未全數收斂，殘餘 1 項（keepout）＋1 項（edge，僅不加 --exempt 時呈現）** |

### 4.3 `--exempt` 之清單與理由

| exempt ref | 理由 | 豁免範圍 |
|---|---|---|
| J3 | microSD 卡座（D-007，16 GB SD 卡），屬板緣型連接器；卡座本體須貼板緣才有插拔高度與機構空間 | **僅豁免 edge 規則**。keepout 規則不因 `--exempt` 而豁免（實測：加 `--exempt J3` 後 keepout 仍為 1）→ 殘餘違規未被掩蓋。 |

### 4.4 殘餘違規逐條（擺件調整 0 輪，上限 3 輪）

**殘餘違規 1 — keepout：J3 對 ANT_KEEPOUT**

| 項目 | 內容 |
|---|---|
| 量測 | J3（microSD 卡座）實測讀回 x = 8.28 mm、y = 54.57 mm、rot = 0、bbox = [0.30, 47.29, 16.00, 61.85] mm |
| 比對 | bbox 右緣 16.00 mm 對禁布區**標稱**左界 16.000 mm → 名義超出 0.002 mm |
| 實際幾何 | PCB 上 region 左界實測 16.005 mm → 實際淨空 0.003 mm（3 µm），**並無重疊** |
| 為何 place_check 報違規 | place_check 以 spec 標稱值 16.000 mm 與元件 bbox 比對，未讀 region 實際邊界 |
| 影響 | 名義違規 1 項、實際幾何侵入 0。屬 RF 敏感區邊界，保守起見仍列為未收斂 |

**殘餘違規 2 — edge：J3 左邊距 0.30 mm < 0.75 mm**（不加 `--exempt` 時呈現）

| 項目 | 內容 |
|---|---|
| 量測 | margins(left,bottom,right,top) = [0.30, 47.29, 33.90, 7.15] mm，need 0.75 mm |
| 影響 | 板緣淨空不足，屬板緣型連接器之已知取捨 |

**本棒未搬移 J3 的理由**

1. **左移不可行**：J3 現況左緣 x ≈ 0.30 mm，距板框 11.89 mil；先前（第 3 棒）DRC 明細顯示 J3-9 焊盤對板框之規則要求為 ≥ 11.8 mil（0.300 mm），僅約 0.03 mil 餘裕 → 再左移即違反 DRC 間隙規則。
2. **右移更糟**：直接侵入禁布區（禁元件）。
3. **上下移位不可行**：會壓到 SW3（bbox x 8.60–12.45／y 35.49–44.99）、R3（x 12.95–14.42／y 35.91–38.83）、R4（x 14.92–16.40／y 35.91–38.83），並使已完成的 SD 網路佈線失效（改佈線屬第 3 棒範圍）。
4. 故擺件調整輪次 = 0，殘餘違規如實記錄（符合「3 輪後仍有違規就停下、把殘餘逐條寫出」規定）。

**交棒選項（U-21；需老闆裁示＝否，除非 G4 需移動禁布區或 J3）**

| 選項 | 內容 | 代價 |
|---|---|---|
| a | G4 定案板框後將禁布區左界由 16.000 微調至 16.100 mm（天線本體在 x ≥ 16.9 mm，餘裕仍在） | 偏離權威站 D-255 暫定值 0.1 mm，須老闆確認 |
| b | 旋轉 J3 90°（寬 14.55 mm）後重新擺位，同時滿足 0.75 mm 板緣淨空與禁布區 | 已布之 SD 網路需重布，須第 3 棒配合 |
| c | 接受 3 µm 幾何淨空殘餘，於 G4 一併裁示 | 名義違規仍在 place_check 上存在 |

收斂關卡：G4（板框定案）＋ 第 3 棒（佈線）。

### 4.5 分區與各區元件（依實測座標推得之功能群集）

> 本棒擺位為**規則式擺位**（依禁布區、板緣、bbox 重疊三條量測規則），非人工訊號流向最佳化佈局。以下分區由實測座標反推，**僅供第 3 棒走線參考，不作為佈局品質的宣稱**。

| 分區 | 座標範圍（mm） | 元件 | 備註 |
|---|---|---|---|
| 天線端（WROOM-1 模組 + 天線禁布區） | x 16.9–35.9／y 21.8–47.96；禁布區 x 16.0–34.0／y 48.0–69.0 | U1 | 天線朝板上方伸出，符合 D-018；禁布區內 0 元件 |
| 板頂左側（天線左側角） | x 2.8–5.7／y 62.3–65.8 | R11、R12 | 遠離禁布區 |
| USB-C 端 | x 34.6–42.7／y 50.0–61.8 | J4 | D+/D− 差分走線起點（skew／FS 總長由第 4 棒 RF 審查量測） |
| 掃碼模組 | x 20.3–27.2／y 16.1–21.6 | U4、C17、R5、R6、R7 | QL3301L 供電路徑電流能力仍屬待確認（QL3301L 探針） |
| 電源樹（buck-boost） | x 36.5–47.9／y 11.1–23.1 | U3（buck-boost）、L1（1.5 µH）、C10、C11、C12、C13、C14、C15、C16、C18、C19、C20、C21、C24、R1、R2 | 去耦電容與 U3 之距離待第 3 棒／第 4 棒複核（高環路面積） |
| 充電與電池端 | x 25.1–33.5／y 0.9–10.6；x 44.0–47.2／y 52.0–55.7；x 43.6–45.6／y 56.6–60.6 | J5（電池）、U2（charger）、C22、R13、R14、R15、R16 | R16 = Rs 2.2 kΩ（D-038，454.5 mA） |
| 板右側中段 | x 41.8–44.6／y 18.7–49.9；x 45.1–48.0／y 37.5–50.3 | J2（元件功能待確認）、R8、R9、R10、C23 | J2 之用途在網表 v0.4 未見明確定義 → 標「待確認」 |
| SD 卡（板緣型連接器） | x 0.3–16.0／y 47.3–61.9 | J3 | 貼板緣（見 §4.4） |
| 跨板連接器 J6（I²C 跨板匯流排） | x 0.8–15.1／y 0.8–34.1 | J6 | D-026／D-034：整板接腳表未獲原廠文件支持 → 未驗證 |
| 按鍵 | x 8.6–12.5／y 35.5–45.0；x 27.5–31.2／y 11.1–16.6；x 36.4–40.3／y 25.5–35.0 | SW1、SW2、SW3 | — |
| ESD 陣列 | x 21.7–24.6／y 1.8–4.7 | D1 | D-035；EasyEDA 庫欄位未重查（G5 前須補） |

### 4.6 去耦與距離（部分，待確認）

- C24（46.87, 15.99）與 U3（39.50, 13.85）bbox 間距約 4.0 mm（水平）／2.1 mm（垂直）；C18（40.08, 9.63）與 U3 垂直間距約 2.0 mm。**本棒未逐顆量測去耦距離**，完整去耦分佈審查屬第 4 棒 Power 審查（§6 Power 審查）範圍 → 本項列「待確認」。
- 高環路面積、PS/SYNC 走線長度同樣待第 4 棒。

---

## 5. 本棒結論

1. **層堆疊**：4 銅層＋3 介質已落實（Tier A 實測 `getStackup()`），總厚 1.5862 mm，外層 1 oz、**內層 0.5 oz（已由 D-042 裁示接受；D-021 銅厚條款補註為外層 1 oz／內層 0.5 oz）**，規則組已是 Multiple Layers Board，2 個內層鋪銅存在（GND_PLANE_L2 @Inner1／PWR_PLANE_L3 @Inner2）。D-021 之「4 層／1.6 mm／1 oz（外層）／無盲埋孔」就本棒可驗證部分均符合；**內層銅厚已由 D-042（老闆 2026-12-25 答覆 Q-G3-2）裁示接受，U-23 收斂關卡由 G5 前移至 G4，與 D-040 同批向板廠確認四層 1 oz 可得性（不可得即以 0.5 oz 結案）**。**D-021 整體判定仍為「部分符合」**（skew 1.263 mm／FS 總長 69.954 mm 未達標，U-4／U-5 不受 D-042 影響，收斂於 G4 之 D-040）。**D-039 已由老闆於 2026-12-25 於 EasyEDA GUI 完成四層實體堆疊，PM 已實測驗收（存檔 mtime 2026-12-25T12:18:24）；本棒於 2026-12-25T18:2x 再次實測確認四層實體層堆疊與 Multiple Layers Board 規則組仍然生效（詳見 §1.1／§1.4 之 D-039 加註）。**
2. **板框**：49.9 × 69.0 mm，**暫定、未經 G4 確認**（D-027），無定位孔。
3. **keep-out**：ANT_KEEPOUT x 16.0–34.0／y 48.0–69.0 mm（權威站 D-255 暫定值），禁元件／禁走線／禁鋪銅／禁填充，已實作於 PCB（layer 12 region）。
4. **擺件**：45/45 在板上；off_board 0、edge 0（--exempt J3）／1（不加 --exempt）、**keepout 1**、hole 0、overlap 0、no_bbox 0 → **place_check result = VIOLATIONS**。殘餘違規 2 項已於 §4.4 逐條列明，擺件調整 0 輪（上限 3）。
5. **禁布區覆銅侵入（數值已定案；殘餘未解項保留）**：**0.00 mm²**（Inner1 與 Inner2 皆為 0.00 mm²），禁布區內走線 0 條、過孔 0 顆、元件 0 顆、焊盤 0 個 → API 讀回之禁布區內無覆銅。前版記載之另一個互斥數值係座標單位解讀錯誤（poured fill 實為 10 mil＝0.254 mm/單位）所致的量測假象，已更正（PM 2026-12-25 19:2x 更正定案，紀錄見 `logs/verify/todo_pour_scale_correction_20261225.md`）。**但「引擎 NO_POURS 對內層 poured 覆銅是否逐條生效」無法由 API 確認，仍待老闆於 EasyEDA GUI 切 Inner2 層目視 X 16.5-33.5／Y 48.0-69.0 mm 佐證；交棒項保留、不得撤銷，收斂 G4（依 D-041，與 D-040 同批處理）**（詳見 §3.1）。
6. **本棒未收斂之處**：J3 對禁布區的名義違規（實際 3 µm 淨空）與板緣淨空 0.30 mm。此二者列待確認，未自行裁示，交 G4（板框定案）＋第 3 棒（佈線）。

---

## 6. 待老闆裁示（0 項；下列兩項原待裁示事項之現況）

**本棒無待老闆回答之題目。** 下列兩項原列於本節之事項，其裁示狀態已更新如下：

1. **J3 殘餘違規之處置（U-21）**：**需老闆裁示＝否（除非 G4 需移動禁布區或 J3）**——與最終報告 `pcb_v0.1_20261224.md` §7 U-21 之口徑一致（該列收斂關卡為 G4（禁布區邊界）／G5（板廠 DFM 邊距））。處置選項仍為：(a) 禁布區左界 16.000 → 16.100 mm；(b) 旋轉 J3 90° 後重擺（須第 3 棒重布 SD 網路）；(c) 接受 3 µm 幾何淨空殘餘。收斂關卡：G4（板框定案）＋第 3 棒（佈線）。**D-042 不涉 U-21**（D-042 只答內層銅厚 U-23）。
2. **內層銅厚 0.5 oz（0.59843 mil）是否接受**：**已由 D-042 答覆（老闆 2026-12-25 答覆 Q-G3-2＝(a) 接受內層 0.5 oz；D-021 銅厚條款補註為「外層 1 oz／內層 0.5 oz」）**。**U-23 收斂關卡由 G5 前移至 G4**，與 D-040 內層重分配同批向板廠確認四層 1 oz 製程可得性；若板廠不提供四層 1 oz，本項即以 0.5 oz 結案。

另需老闆知悉（不需裁示）：**D-040 三項（Inner1 清空走線恢復整塊 GND、USB D+/D− 改走 L1、Inner2 只留 SYS_3V3）尚未落實，屬第 3 棒（佈線）工作**，本棒不佈線、不動手。

### 6.3 禁布區殘餘未解項（U-22）之狀態：數值已定案，但 GUI 佐證要求保留

| 項目 | 狀態 |
|---|---|
| 覆銅侵入面積數值 | **0.00 mm²，已定案**（該數值不再需要確認；Inner1／Inner2 皆為 0.00 mm²） |
| NO_POURS 對內層 poured 是否逐條生效 | **無法由 API 確認 → 殘餘未解項保留**（最終報告 §7 U-22、§8 D-018） |
| 老闆須做之事 | 於 EasyEDA GUI 切 **Inner2 層**，目視 **X 16.5-33.5／Y 48.0-69.0 mm** 佐證禁布區內層銅已挖空 |
| 收斂關卡 | **G4**（依 D-041，與 D-040 內層重分配同批處理：先重鋪 Inner2 覆銅再重量，若仍 >0 則另設禁布區或對覆銅挖空） |
| 需老闆裁示 | **否**——可否「帶著未解項批准」已由 **D-041**（老闆 2026-12-25，已確認）裁示；D-041 不豁免本關 QA 退回項，且不免除 GUI 目視佐證之要求 |

**先前交棒之「Inner2 覆銅侵入禁布區（另一個互斥數值）請老闆 GUI 目視確認」一項**：其中「覆銅侵入面積」部分已因量測更正為 0.00 mm²（該數值已定案）；但「NO_POURS 涵蓋範圍需 GUI 目視確認」部分**保留**，不得以「已解決／免 GUI 確認」表述。

---

## 7. 本棒未做（依棒次範圍限制）

不佈線、不跑 DRC、不做 RF／Power 審查、不修改 `03_pcb/drafts/pcb_v0.1_20261224.md`、不新增該檔之 §11、不產 PNG、不算 R16 發熱功率、不改 DECISIONS.md、不動 GATES.md 欄 3／4／5、未執行 gate_approve.py、未寫 `08_release/`、未產正式 Gerber／BOM／CPL。未修改第 4 棒之交付物（`pcb_v0.1_20261224.md`、`pcb_rf_power_v0.1_20251225.json`、`logs/worklog/g3_work4_rf_power_report_20251225.md`）。

## 8. INTERFACES.md 需更新（僅通知，本棒不改）

`INTERFACES.md` 需更新：板框（Board outline）-> `projects/barcode-scanner-ms7a37/03_pcb/drafts/pcb_outline_v0.1_20261224.json`（暫定 49.9 × 69.0 mm，含 ANT_KEEPOUT，狀態欄須標「暫定、未經 G4 確認」）。該檔僅 PM 可改，本棒未自行修改。
