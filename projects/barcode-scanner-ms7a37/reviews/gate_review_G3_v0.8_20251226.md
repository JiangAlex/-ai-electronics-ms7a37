# G3 審核包：PCB Layout、DRC、RF / Power 審查

專案：barcode-scanner-ms7a37　關卡：G3　版本：**v0.8**　日期：2026-12-26
審核人：PM（ms7a37-pm）
前置關卡：G2 **已批准**（PM（ms7a37-pm），2026-12-24；證據 `reviews/gate_review_G2_v0.3_20261224.md`）
狀態：**PM 第 3 次驗收完成，判定＝pass；老闆無待答題目，可批准**
（本版取代 v0.7；v0.7 判定＝fail，原因是交付物尚未反映 D-042——該補件 P-1～P-6 已於 G3-work-48／49 落實並經本棒逐項複驗通過）

> **本文件為草稿（AI 草稿），非正式版。**
> **版本沿革**：v0.4（QA 第 3 輪後）→ v0.5（老闆答 Q-G3-1＝D-041）→ v0.6（QA 第 4 輪 qa5 全過、PM 第 1 次驗收＝ask、唯一未解題＝U-23）→ v0.7（老闆答 Q-G3-2＝D-042、PM 第 2 次驗收＝fail、補件 P-1～P-6）→ **本 v0.8＝補件完成、PM 第 3 次驗收 pass 之定稿**。v0.4～v0.7 原檔保留未刪改。

---

## 1. 這次要批准什麼（一句話）

電路板已畫好並完成 DRC／RF／Power 審查（4 層、1.5862 mm、DRC 0 違規、parity 45／45・37／37、禁布區內層覆銅 0.00 mm²）；批准 G3 之後才能輸出正式 Gerber。

**不涵蓋**：機構與干涉公差（G4）、BOM／CPL／Gerber／STL 一致性（G5）、下單（G6）。

## 2. 要看的檔案（依重要性）

| # | 檔案（專案內相對路徑） | 一句話內容 |
|---|---|---|
| 1 | `03_pcb/drafts/pcb_v0.1_20261224.md` | G3 最終整合報告：§1 板況（4 層／1.5862 mm／銅厚）、§4 板框與禁布區、§5 USB／RF／Power 實測、§7 未解項 U-1～U-24、§8 與 DECISIONS 一致性（D-021～D-042）、§11 交棒、§17 D-042 落實重跑紀錄 |
| 2 | `03_pcb/drafts/pcb_drc_v0.1_20261225.json` | DRC 實測原文（4 層規則組、summary.total=0、clean=true、ratlines=0、實體層堆疊與銅厚、禁布區覆銅可判偽補測 0.00 mm²） |
| 3 | `03_pcb/drafts/pcb_s3_routing_drc_v0.1_20261225.md` | 佈線與 DRC 逐條判讀、未解項表（U-22～U-25）、G4 交棒 |
| 4 | `03_pcb/drafts/pcb_rf_power_v0.1_20261225.json` | RF／Power 實測：USB DP 69.954／DM 68.692／skew 1.263 mm、R16 發熱 0.4545 mW、銅厚區塊與 `inner_copper_ruling`（D-042） |
| 5 | `03_pcb/drafts/pcb_parity_final_v0.1_20261225.json` | final parity 實測原文（raw_stdout 為巢狀 JSON 物件：parts 45／45、nets 37／37、nets_ok 37、四類差異皆空、exit_code=0） |

其餘交付物：`03_pcb/drafts/pcb_parity_v0.1_20261224.json`、`pcb_outline_v0.1_20261224.json`、`pcb_place_check_v0.1_20251225.json`、`pcb_s2_place_stackup_v0.1_20251225.md`；工作日誌 `logs/worklog/g3_work1_parity_20251225.md`、`g3_work2_place_stackup_20251225.md`、`g3_work3_routing_drc_20251225.md`、`g3_work4_rf_power_report_20251225.md`。

## 3. 檢查清單（PM 獨立複驗，以工具原文與行號為準）

| # | 項目 | 結果 | 證據 |
|---|---|---|---|
| 1 | 13 份 `produces` 全部存在且非空 | 通過 | `logs/queue/requests/gate-barcode-scanner-ms7a37-g3.json` 第 9–21 行清單，逐一以 search_files／read_file 讀得（QA 第 6 輪 1a 亦逐檔列位元組） |
| 2 | **補件 P-1 已落實**（最終報告） | 通過 | `pcb_v0.1_20261224.md` 第 55 行（§1.2 銅厚列：內層 0.59843 mil 標「已由 D-042 裁示接受」）、第 365 行（§7 U-23：收斂關卡 G4、需老闆裁示「否（已由 D-042 裁示：接受內層 0.5 oz）」）、第 373 行（§8 D-021：**整體仍判「部分符合」**）、第 377 行（§8 一致性表新增 D-042 列）、第 479 行（§11.1b 交棒第 4 列）、第 581／603 行（本關結論）、第 592–594 行（處置表補記「其後已由 D-042 更新」） |
| 3 | **補件 P-2 已落實**（RF／Power） | 通過 | `pcb_rf_power_v0.1_20251225.json` 第 144 行 `d021_inner`＝「符合（D-042…）；收斂 G4…」；第 146 行 `inner_copper_ruling` 區塊；第 174–176 行 notes；第 48 行 `raw_stdout` 仍為巢狀 JSON 物件（dict） |
| 4 | **補件 P-3 已落實**（DRC） | 通過 | `pcb_drc_v0.1_20261225.json` 第 6／9 行 note、第 359 行（U-23 已由 D-042 答覆、需老闆裁示＝否）、第 414 行 `d021_verdict`（銅厚依 D-042 符合、skew／FS 未達標→整體部分符合）；第 76–79 行 `thickness_mil` 0.59843／1.37795 與第 404–409 行層堆疊數值未變動 |
| 5 | **補件 P-4 已落實**（佈線／DRC 報告） | 通過 | `pcb_s3_routing_drc_v0.1_20261225.md` 第 22／25／27 行銅厚與 D-042 對照、第 69 行 D-021 整體判定＝部分符合、第 73 行（U-23 無待答題目、收斂 G4）、第 218 行未解項表第 9 列、第 254／255 行 U-22／U-23 列、第 266 行 G4 交棒第 4 點 |
| 6 | **補件 P-5 已落實**（第 2 棒產物） | 通過 | `pcb_s2_place_stackup_v0.1_20251225.md` 第 12 行對應決策含 D-042、第 71／73 行內層備註、第 86 行 §1.5 銅厚列、第 265 行 §5 結論、第 274／278／279 行 §6（標題已改「待老闆裁示（0 項…）」）；`pcb_outline_v0.1_20261224.json` 第 83 行 `owner_ruling_required`（U-21 統一為「否（除非 G4 需移動禁布區或 J3）」）、第 114 行 `scope_note`、第 117–121 行 `d042_status` |
| 7 | **補件 P-6 已落實**（三份工作日誌） | 通過 | `g3_work2_place_stackup_20251225.md` 第 136 行；`g3_work3_routing_drc_20251225.md` 第 159 行；`g3_work4_rf_power_report_20251225.md` 第 136／367 行——各載「D-042 已裁示接受內層 0.5 oz，U-23 收斂關卡由 G5 前移至 G4」 |
| 8 | U-21 口徑不一致已同一次修掉 | 通過 | `pcb_s2_place_stackup_v0.1_20251225.md` 第 278 行與 `pcb_outline_v0.1_20261224.json` 第 83 行皆為「需老闆裁示＝否（除非 G4 需移動禁布區或 J3）」，與 `pcb_v0.1_20261224.md` §7 U-21 一致；並註明 D-042 不涉 U-21 |
| 9 | 數值面未被本輪補件改動 | 通過 | parity 45／45・37／37・nets_ok 37（四類差異陣列皆空、exit_code=0，`pcb_parity_final_v0.1_20261225.json` 第 5–20 行）；DRC `summary.total=0`／`clean=true`／`ratlines.total=0`；層堆疊 4 銅層・3 介質・1.5862 mm；禁布區覆銅 Inner1／Inner2 皆 0.00 mm²；R16 0.4545 mW；USB 69.954／68.692／skew 1.263 mm；keepout 16.008–34.000 × 48.000–69.000 mm |
| 10 | PM 獨立重算關鍵數值 | 通過 | `calc.py` 實算：I=1.0/2200＝0.0004545454545 A、P＝0.0004545454545 W＝0.4545 mW；skew＝69.954−68.692＝1.262（交付物 1.263 係取未四捨五入原值，差 0.001 mm，不影響 D-021 判定）；內層 0.59843 mil＝15.200122 µm、外層 1.37795 mil＝34.99993 µm；總厚 62.44881 mil＝1.586199774 mm |
| 11 | 「16.06」不得出現在交付物 | 通過 | 對 `03_pcb/drafts/` 與 `logs/worklog/` 搜尋 `16\.06`：交付物 9 份與 4 份工作日誌命中 0；命中僅在 `logs/worklog/g3_round4_routing_fix_20251225.md`、`g3_round5_d042_landing_20251225.md`（歷史量測假象說明與驗證器紀錄，非交付物） |
| 12 | 無骨架佔位字 | 通過 | 對 `03_pcb/drafts/` 搜尋「待填／填實中／待補／骨架／TODO／TBD／SKELETON／fake output」命中 0 |
| 13 | 未執行之檢查未被宣稱通過 | 通過 | `pcb_v0.1_20261224.md` §7 明列 U-1（90 Ω 未實測）／U-4（skew）／U-5（FS 總長）／U-9／U-10／U-12／U-13～U-17／U-20／U-21／U-22／U-24；第 13 行載明「草稿，G3 未經老闆批准前不可輸出正式 Gerber」；3D／STEP 無法產出已載原因並改列待確認 |
| 14 | 與 DECISIONS.md 已確認決策無衝突 | 通過 | D-021（整體仍判部分符合）、D-038（454.5 mA 未更動）、D-039（4 層實體堆疊已落實）、D-040（內層重分配未落實、列 G4）、D-041（可帶 U-22 批准）、D-042（接受內層 0.5 oz）逐條比對 `DECISIONS.md` 第 27／44／45／46／47／48 行，未被推翻 |
| 15 | 待老闆裁示之題目 | 通過（無題） | Q-G3-1 已由 D-041 答覆、Q-G3-2 已由 D-042 答覆；`pcb_s2_place_stackup_v0.1_20251225.md` 第 274 行 §6 標題已改為「待老闆裁示（0 項；下列兩項原待裁示事項之現況）」、第 27–28 行載明 D-042 落實與 U-21 口徑統一；無待答題目 |
| 16 | 審核包齊備、GATES.md 欄 6 證據檔全部存在 | 通過 | 本檔即最新審核包（`latest_review` 取 mtime 最新者）；`gate_approve.py show` 列出之 17 條既有證據路徑＋本版新增之 13 份交付物＋QA 第 6 輪報告＋本驗收 JSON，逐條存在 |
| 17 | PM 行為層級覆核 | 通過 | 本棒只驗收：未執行 `gate_approve.py`（僅執行唯讀之 `show` 檢視阻擋項）、未改 GATES.md 欄 3／4／5、未改 DECISIONS.md、未寫 `08_release/`、未輸出 Gerber／BOM／CPL、未登入 JLCPCB、未以 terminal 觸碰 `03_pcb/`（deny 規則擋下，改用 read_file／search_files） |

## 4. 老闆要先回答的問題（批准前必須有答案；每題附 PM 建議）

**無。** Q-G3-1（禁布區殘餘未解項可否帶著批准）已由 **D-041** 裁示「可帶著未解問題批准」；Q-G3-2（內層銅厚）已由 **D-042** 裁示「接受內層 0.5 oz」。兩題皆已落檔 `DECISIONS.md`，交付物已反映，**沒有待老闆回答的題目**。

## 5. 已知風險與未驗證事項（批准後仍成立的風險）

**批准時必須明列的未解項（不可宣稱全數關閉）**

| # | 未解項 | 裁示依據 | 收斂關卡 | 承擔者 |
|---|---|---|---|---|
| 1 | U-21：J3（microSD 卡座）place_check 殘餘違規 2 項（keepout 1／edge 1，實際幾何淨空約 3 µm） | 無裁示；需老闆裁示＝否（除非 G4 需移動禁布區或 J3） | G4（禁布區邊界）／G5（板廠 DFM） | pcb（產品角色）／PM |
| 2 | U-22：禁布區 NO_POURS 對內層 poured 覆銅是否逐條生效無法由 API 確認（覆銅面積數值 0.00 mm² 已定案；仍需老闆於 EasyEDA GUI 切 Inner2 層目視 X 16.5–33.5／Y 48.0–69.0 mm） | **D-041**：G3 得以帶著此未解項批准 | G4，與 D-040 同批（先重鋪 Inner2 覆銅再重量） | 老闆（GUI 目視佐證）／pcb |
| 3 | U-23：內層 0.5 oz 之四層 1 oz 製程可得性 | **D-042**：接受內層 0.5 oz | G4，與 D-040 同批向板廠確認四層 1 oz 可得性；不可得即以 0.5 oz 結案 | pcb／PM |
| 4 | D-040：內層重新分配三項（Inner1 恢復 GND 平面、USB 走 L1、Inner2 只留 SYS_3V3）未落實 | D-040（老闆已確認，收斂關卡＝G4） | G4 | pcb |
| 5 | USB skew 1.263 mm（U-4）／FS 總長 69.954 mm（U-5）未達 D-021（skew < 5 mil、FS < 50 mm） | 不在 D-042 範圍 | G4（與 D-040 同批） | pcb |
| 6 | 90 Ω 差分阻抗未實測（EasyEDA Pro 無 TDR／阻抗分析功能） | 未驗證 | G5（板廠阻抗控制＋TDR） | manufacturing／老闆 |
| 7 | 3D／STEP 圖面與 PCB 3D 立體核對未產出（3D 預覽 canvas 不在擷取範圍、匯出 API 被 guard 阻擋且不可繞過） | 已載原因並改列待確認 | G4／G5 | mechanical／pcb |

**其他已知風險**

1. 內層銅厚 0.59843 mil ≈ 0.431 oz 當量（標稱 0.5 oz）低於外層；Inner2 僅綁 SYS_3V3，載流裕度於 D-040 重分配後需重估（G4）。
2. 內層層型別仍是 SIGNAL 而非 PLANE（U-2，需 EasyEDA GUI 調整）。
3. 板框 49.9×69.0 mm 仍為暫定值；若 G4 採 D-027 加長方案，本板擺位／佈線／覆銅須重做。
4. 90 Ω 差分阻抗無實測證據，僅能在 G5 靠板廠阻抗控制＋TDR。
5. 禁布區左界兩處實測值有 0.003 mm 落差：region 多邊形 mil 解讀 16.008 mm vs readback bbox 16.005 mm；兩檔均已載明，交付物未載明統一基準，U-21 之 3 µm 淨空說明依 16.005 mm 計算。
6. DECISIONS.md D-029 行文仍寫「G3 佈線與 G5 BOM／CPL 一致性比對一律以 v0.2 為基準」，實際 parity 基準為 v0.4（＝v0.2 基準 ＋ D-031／D-035／D-036 三項補料），與 `00_requirements/INTERFACES.md` 第 15 行（v0.4 已採用、v0.2 已被取代）一致，不推翻任何實質裁示；**D-029 之行文更新另開待辦，不在本關變更**。
7. QA 第 6 輪未重新連線 EasyEDA 重跑量測（DRC／parity／place_check 皆引用磁碟上既有原文逐項判讀），故「工具輸出之當下是否仍為同一數值」未由 QA 獨立驗證；本棒之複驗亦以磁碟原文與既有實測值為準。

## 6. 批准方式（G0–G5：PM 批准並報告老闆；G6：只有老闆）

- G0–G5：PM 執行 `python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/gate_approve.py pm-approve barcode-scanner-ms7a37 G3`，會寫報告 `reviews/gate_approval_report_G3_<日期>.md`。老闆不同意：`/gate revoke barcode-scanner-ms7a37 G3`
- 先看這次會批准什麼：`python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/gate_approve.py show barcode-scanner-ms7a37 G3`
- 查狀態：`/gate status barcode-scanner-ms7a37`

批准的是 GATES.md 該列「AI 草稿 / 證據」欄列出的檔案（記下 sha256）。本關欄 6 已列齊：13 份交付物、本關計畫、QA 第 6 輪報告、PM 前三次驗收結果、本審核包、歷版審核包與補件指示檔。欄 7「待確認事項」已清空（老闆兩題皆已答覆且補件 P-1～P-6 已完成並經 PM 複驗）。

## 7. 驗收結果檔

`logs/verify/queue_gate-barcode-scanner-ms7a37-g3_G3_review_3.json`（result＝pass，reasons 14 條，questions 空陣列）。
