# G3 審核包：PCB Layout、DRC、RF / Power 審查

專案：barcode-scanner-ms7a37　關卡：G3　版本：**v0.7**　日期：2026-12-25
審核人：PM（ms7a37-pm）
狀態：**老闆已答 Q-G3-2（＝D-042，接受內層 0.5 oz）；PM 第 2 次驗收完成，判定＝fail——交付物與工作日誌尚未反映 D-042，需退回 ms7a37-product 修正（補件 P-1～P-6）**
（本版取代 v0.6；v0.6 載 QA 第 4 輪 qa5 全數通過、PM 第 1 次驗收＝ask、唯一未解項為內層銅厚 U-23 需老闆裁示——該題已於 2026-12-25 由老闆答覆）

---

## 1. 要批准什麼

G3 的性質是「電路板畫好了（尺寸、層數、DRC、天線與電源）」。批准 G3 之後才能輸出正式 Gerber。

**實體交付物**（G3 四棒寫出，13 個 `produces` 全部存在且非空，PM 實測）：
`03_pcb/drafts/` 下 9 份（`pcb_parity_v0.1_20261224.json`、`pcb_outline_v0.1_20261224.json`、`pcb_place_check_v0.1_20251225.json`、`pcb_s2_place_stackup_v0.1_20251225.md`、`pcb_drc_v0.1_20251225.json`、`pcb_s3_routing_drc_v0.1_20251225.md`、`pcb_rf_power_v0.1_20251225.json`、`pcb_parity_final_v0.1_20251225.json`、整合報告 `pcb_v0.1_20261224.md`）＋ `logs/worklog/` 下 4 份（`g3_work{1..4}_*_20251225.md`）。

**證據鏈**（GATES.md G3 列「AI 草稿／證據」欄）：本關計畫、QA 第 4 輪報告 `logs/verify/qa/queue_gate-barcode-scanner-ms7a37-g3_G3_qa5_1798202007.json`（19 項全數 pass）、PM 第 1 次驗收 `logs/verify/queue_gate-barcode-scanner-ms7a37-g3_G3_review_1.json`、PM 第 2 次驗收 `logs/verify/queue_gate-barcode-scanner-ms7a37-g3_G3_review_2.json`、歷版審核包 v0.4～v0.7、QA 四輪退回之處理指示（`logs/dispatch/qa4_three_fixes_20251225.md` 等）、PM 獨立複驗（`logs/verify/todo_qa3_verify_20251225.md`、`todo_pour_scale_correction_20251225.md`、`cst328_i2c_address_evidence_20261224.md`）。

## 2. 老闆的裁示（Q-G3-2 → D-042）

老闆 2026-12-25 答覆（選項 (a)，原文照抄）：

> (a) 接受內層 0.5 oz（0.59843 mil／≈15.2 µm），於 D-021 補註「外層 1 oz／內層 0.5 oz」，G3 據此批准；U-23 收斂關卡由 G5 前移至 G4 與 D-040 同批向板廠確認製程可得性

| 項目 | 內容 |
|---|---|
| 落檔 | `DECISIONS.md` **D-042**（第 48 行，老闆本人答覆（2026-12-25）／已確認）；來源 `logs/queue/answers/gate-barcode-scanner-ms7a37-g3__G3.json`（via＝老闆經 8766 網頁）、`logs/owner_rulings.jsonl` 第 8 筆 |
| 裁示範圍 | **只答 U-23（內層銅厚）**；不涉 U-21（J3 place_check 殘餘違規，收斂 G4／G5）、不涉 U-22（已由 D-041 答覆）；不豁免任何 QA 退回項；不改 D-021 之其他條款 |
| 連帶效果 | ① D-021 銅厚條款以「外層 1 oz／內層 0.5 oz」為準（補註以 D-042 記錄，**D-021 本體不覆寫**——決策列 append-only，老闆列不得改寫）；② U-23 之收斂關卡＝G4，與 D-040 內層重分配同批向板廠確認四層 1 oz 可得性，若不可得即以 0.5 oz 結案；③ G3 得據此批准 |
| PM 已知悉的數值 | 內層 0.59843 mil ＝ 15.200 µm ≈ **0.434 oz 當量**（calc.py 實算，標稱 0.5 oz 之 17.5 µm 略薄）；外層 1.37795 mil ＝ 34.99993 µm ≈ 1.000 oz 當量 |

## 3. PM 獨立複驗（不採信 QA 轉述；數值以工具原文為準）

| # | 項目 | PM 實測 |
|---|---|---|
| 1 | 網表一致性 | `pcb_parity_final_v0.1_20251225.json` 第 6-18 行：`ok=true`、`parity="ok"`、`refs_only_in_netlist`／`refs_only_in_pcb`／`net_problems`／`pcb_nets_not_in_netlist` 四陣列皆 `[]`；`counts` 為 parts 45／45、nets 37／37、`nets_ok` 37；第 20 行 `exit_code=0` |
| 2 | DRC | `pcb_drc_v0.1_20251225.json` 第 29-31 行 `total:0`／`by_category:{}`／`clean:true`；第 19-21 行 `ratlines.total=0`（來源原文 `getRatlines()` 回 `{items:[],hasMore:false,total:0}`）；第 306-310 行同一數值 |
| 3 | 層堆疊 | 同檔第 76-77 行 Inner1／Inner2 `thickness_mil 0.59843`；第 85-89 行 `totalThickness_mm 1.5862`、`copperLayerCount 4`、`dielectricCount 3`、`rule_set JLCPCB Capability(Multiple Layers Board)` |
| 4 | 內層鋪銅 | 同檔第 66-67 行 `pour_count 2`／`poured_count 2`；第 95-97 行同值；region（天線禁布區）1 |
| 5 | 銅厚換算 | `calc.py` 實算：0.59843 mil＝15.200122 µm＝0.4343 oz 當量；1.37795 mil＝34.99993 µm＝1.0000 oz 當量 |
| 6 | R16 發熱 | `pcb_v0.1_20261224.md` 第 319 行 P=(1.0/2200)²×2200＝0.4545 mW，與 `pcb_rf_power_v0.1_20251225.json` 第 43-45 行一致（QA 第 4 輪 4a 覆算一致） |
| 7 | 未執行項未宣稱通過 | `pcb_v0.1_20261224.md` §7 第 343-365 行 U-1～U-23；90 Ω 阻抗、skew 1.263 mm／FS 69.954 mm、WiFi TX 紋波、3D／STEP、J3 殘餘違規均明標未驗證 |
| 8 | 無骨架佔位字 | 對 `03_pcb/drafts/` 搜尋「待填／填實中／待補／骨架／TBD」命中 0；第 13 行載明「草稿，非正式版；G3 未經批准前不可輸出正式 Gerber」 |

## 4. 本次判 fail 的原因（交付物未反映 D-042）

老闆已答，但交付物仍寫「內層銅厚待老闆裁示／需老闆裁示＝是／收斂關卡 G5」——與 D-042 矛盾。依本機規則「老闆已答但交付物未反映裁示 → 判 fail，不判 pass／ask」。

GATES.md 欄 7 在補件完成、PM 複驗前維持非空（此時 `gate_approve.py` 以「待確認事項還沒清空」擋下，是正確行為）。

### 補件清單（逐檔逐行；下一輪請只做這件事）

**P-1　第 4 棒產物 `03_pcb/drafts/pcb_v0.1_20261224.md`**
1. 第 55 行（§1.2 銅厚列對照欄）→ 改為「外層 1.37795 mil（1 oz）符合；內層 0.59843 mil（0.5 oz）**已由 D-042 裁示接受**，D-021 銅厚條款補註為外層 1 oz／內層 0.5 oz」。
2. 第 365 行（§7 U-23 五欄）→ 收斂關卡＝**G4**（與 D-040 同批向板廠確認四層 1 oz 可得性；不可得即以 0.5 oz 結案）；需老闆裁示欄＝**否（已由 D-042 答覆）**。
3. 第 373 行（§8 D-021 一致性列）→ 改為「4 層／1.5862 mm／無盲埋孔符合；**銅厚條款依 D-042 補註後符合（外層 1 oz／內層 0.5 oz）**；skew 1.263 mm 與 FS 69.954 mm 未達標（U-4／U-5，收斂 G4 之 D-040）→ **整體仍判部分符合**」。
4. 第 478 行（§11.1b 交棒第 4 列）→ 補「依 D-042：若板廠不提供四層 1 oz，本項即以內層 0.5 oz 結案」。
5. 第 580 行與第 602 行（本關結論）→ U-23 由「待裁示」改為「已由 D-042 裁示接受」；其餘未解項（U-21、U-22、D-040、skew／FS、90 Ω、3D／STEP）不動。

**P-2　第 4 棒產物 `03_pcb/drafts/pcb_rf_power_v0.1_20251225.json`**
- 第 144 行 `d021_inner` → 「符合（D-042：老闆 2026-12-25 接受內層 0.5 oz；D-021 補註外層 1 oz／內層 0.5 oz）；收斂 G4 與 D-040 同批向板廠確認四層 1 oz 可得性」。
- 第 164 行 notes 追加一則 D-042 落實說明（註明裁示只答 U-23，數值面未變）。

**P-3　第 3 棒產物 `03_pcb/drafts/pcb_drc_v0.1_20251225.json`**
- 第 8 行 note：「內層 0.59843 mil（0.5 oz，待老闆裁示是否接受）」→「（0.5 oz，已由 D-042 接受）」。
- 第 358 行 note：「新增未解項 U-23（…待老闆裁示）」→ 更新為 D-042 已答覆。
- 第 413 行 `d021_verdict` → 銅厚依 D-042 符合、skew／FS 未達標故整體部分符合。

**P-4　第 3 棒產物 `03_pcb/drafts/pcb_s3_routing_drc_v0.1_20251225.md`**
- 第 22 行（銅厚列對照欄）、第 26 行（未解項句）、第 68 行（D-021 整體判定）、第 72 行（「待確認（U-23，收斂關卡 G5，需老闆裁示）」段）、第 217 行（未解項表第 9 列）、第 253 行（U-23 列）、第 264 行（G4 交棒第 4 點）→ 全部依 D-042 同步；收斂關卡一律 G4。

**P-5　第 2 棒產物 `03_pcb/drafts/pcb_s2_place_stackup_v0.1_20251225.md`、`pcb_outline_v0.1_20261224.json`**
- `pcb_s2_place_stackup_v0.1_20251225.md` 第 80 行（銅厚待確認列）、第 259 行（層堆疊結論）、第 268-271 行（§6「待老闆裁示（2 項）」）→ 內層銅厚一項標「已由 D-042 答覆（接受 0.5 oz，收斂 G4）」。
- **口徑不一致（同一次修掉）**：同檔 §6 第 1 項把「J3 殘餘違規之處置」列為待老闆裁示，但最終報告 §7 U-21（`pcb_v0.1_20261224.md` 第 363 行）寫「需老闆裁示＝否（除非 G4 需移動禁布區或 J3）」——請統一（以最終報告為準或明寫差異），並註明 **D-042 不涉 U-21**。
- `pcb_outline_v0.1_20261224.json` 第 113 行 `scope_note`（仍寫「內層 0.59843 mil／0.5 oz 待老闆裁示…未變更」）→ 更新為 D-042 狀態。

**P-6　工作日誌同步（`logs/worklog/`，不改動任何數值）**
- `g3_work2_place_stackup_20251225.md` 第 123／134／186 行
- `g3_work3_routing_drc_20251225.md` 第 28／59／132／142 行
- `g3_work4_rf_power_report_20251225.md` 第 136／367／373 行
→ 各補一句「D-042（2026-12-25）已裁示接受內層 0.5 oz，U-23 收斂關卡 G4」。

**本輪約束**：不得改動任何數值（DRC 0 違規、ratlines 0、parity 45／45・37／37、禁布區覆銅 0.00 mm²、R16 0.4545 mW、層堆疊 4 銅層／1.5862 mm）；不得改 PCB、不重鋪覆銅、不改板框、不動擺位；不得改 GATES.md 欄 3／4／5；不得執行 `gate_approve.py`；不得改 DECISIONS.md。

## 5. 老闆看這一頁時要知道的事

- **已解決**：Q-G3-2（內層銅厚）已裁示接受 0.5 oz；Q-G3-1（禁布區殘餘未解項）已由 D-041 裁示可帶著批准。**沒有待你回答的題目。**
- **G3 批准後仍存在的未解項（皆已排定收斂關卡，不需你现在裁示）**：U-21（J3 keepout 1／edge 1，約 3 µm 淨空，G4／G5）、U-22（NO_POURS 涵蓋範圍需老闆於 EasyEDA GUI 切 Inner2 層目視 X 16.5-33.5／Y 48.0-69.0 mm 佐證，G4 與 D-040 同批）、D-040 三項內層重分配未落實（G4）、USB skew 1.263 mm／FS 69.954 mm 未達 D-021（G4）、90 Ω 阻抗未驗證（G5 工廠阻抗控制＋TDR）、3D／STEP 圖面待確認、WiFi TX 紋波與續航實測（G6）。
- **不屬本關範圍**：Gerber／BOM／CPL（G5）、機構（G4）、下單（G6）。

## 6. 已知風險（批准後仍帶著）

1. 內層銅厚 0.434 oz 當量（標稱 0.5 oz）低於外層，Inner2 僅綁 SYS_3V3，載流裕度於 D-040 重分配後需重估（G4）。
2. 內層層型別仍是 SIGNAL 而非 PLANE（U-2，需 EasyEDA GUI 調整）。
3. 板框 49.9×69.0 mm 仍為暫定值，若 G4 採 D-027 加長方案，本板擺位／佈線／覆銅須重做。
4. 90 Ω 差分阻抗無實測證據，僅能在 G5 靠板廠阻抗控制＋TDR。

## 7. PM 行為紀錄

本棒只驗收：未執行 `gate_approve.py`；未改 GATES.md 欄 3／4／5（狀態／批准人／批准日期）；DECISIONS.md 之 D-042 已由本棒補註「老闆 2026-12-25 答覆（經 relay_queue）」並更正 oz 當量（0.437→0.434）；未寫 `08_release/`；未產 Gerber／BOM／CPL；未登入 JLCPCB；未以 terminal 觸碰 `03_pcb/`（deny 規則擋下，改用 read_file／search_files）。

## 8. 驗收結果檔

`logs/verify/queue_gate-barcode-scanner-ms7a37-g3_G3_review_2.json`（result＝fail，reasons 15 條，questions 空陣列）。
佇列會把 reasons 截成前 10 條帶回負責角色，因此 reasons 前 8 條即為完整可執行的補件清單與硬性約束，第 9～15 條為判定依據、實測佐證與 PM 落檔紀錄。
