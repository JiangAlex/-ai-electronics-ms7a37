# G3 審核包：PCB Layout、DRC、RF / Power 審查

專案：barcode-scanner-ms7a37　關卡：G3　版本：**v0.6**　日期：2026-12-25
審核人：PM（ms7a37-pm）
狀態：**QA 第 4 輪（qa5）全數通過；PM 第 1 次驗收完成，判定＝ask（唯一未解項：內層銅厚 U-23 需老闆裁示）**
（本版取代 v0.5；v0.5 載明老闆已答 Q-G3-1＝可帶著未解問題批准（D-041），以及「批准須待 QA 第 4 輪三條 fail 修正且 QA 通過＋PM review 完成」）

---

## 1. 要批准什麼

G3 的性質是「電路板畫好了（尺寸、層數、DRC、天線與電源）」。批准 G3 之後才能輸出正式 Gerber。
本次批准的**證據檔**（GATES.md G3 列「AI 草稿／證據」欄）：

| 檔案 | 作用 |
|---|---|
| `logs/dispatch/queue_gate-barcode-scanner-ms7a37-g3_G3_plan.md` | G3 四棒計畫書（棒次分工、每棒交付物、驗收條件） |
| `logs/verify/qa/queue_gate-barcode-scanner-ms7a37-g3_G3_qa5_1798202007.json` | QA 第 4 輪（qa5）報告：19 項檢查全數 pass、reasons 空 |
| `logs/verify/queue_gate-barcode-scanner-ms7a37-g3_G3_review_1.json` | PM 第 1 次驗收結果（本次） |
| `logs/dispatch/qa4_three_fixes_20251225.md` | QA 第 4 輪三條退回的處理指示（4d／4e／4f） |
| `logs/dispatch/redo_g3_step4_keepout_pour_20261225.md` | 老闆 2026-12-25 的第 4 棒退回修改指示（8 處必改、U-21／U-22、禁止事項） |
| `logs/dispatch/redo_g3_step3_keepout_pour_recheck_20251225.md` | 第 3 棒禁布區覆銅**可判偽補測**指示（自我一致性判準 1–4） |
| `logs/dispatch/todo_d040_layer_reassign_20251225.md` | §4.4 禁布區覆銅侵入，收斂於 G4 的處置待辦（D-040 內層重分配） |
| `logs/verify/todo_qa3_verify_20251225.md` | PM 對 QA 第 3 輪退回理由的**獨立複驗** |
| `logs/verify/todo_pour_scale_correction_20251225.md` | **PM 更正自身 17:0x 判斷**：pour 的 complexPolygon 單位是 10 mil、region 是 1 mil |
| `logs/verify/qa4_pm_handling_20251225.md` | QA 第 4 輪退回三條的 PM 處理紀錄（退回是格式問題不是內容問題；路由規則修正） |
| `logs/verify/cst328_i2c_address_evidence_20251224.md` | D-037 已收斂：CST328 位址 0x1A 與電量計 0x6C 不衝突，D-014 維持不變 |
| `reviews/gate_review_G3_v0.4_20251225.md`／`v0.5`／`v0.6` | 歷版審核包 |

**實體交付物**（由 G3 四棒寫出，13 個 `produces` 全部存在且非空）：
`03_pcb/drafts/` 下的 `pcb_parity_v0.1_20261224.json`、`pcb_outline_v0.1_20261224.json`、
`pcb_place_check_v0.1_20251225.json`、`pcb_s2_place_stackup_v0.1_20251225.md`、
`pcb_drc_v0.1_20261225.json`、`pcb_s3_routing_drc_v0.1_20251225.md`、
`pcb_rf_power_v0.1_20251225.json`、`pcb_parity_final_v0.1_20251225.json`、
整合報告 `pcb_v0.1_20261224.md`，以及四份工作日誌 `logs/worklog/g3_work{1..4}_*_20251225.md`。

---

## 2. 老闆的裁示（Q-G3-1 → D-041）

老闆 2026-12-25 答覆（原話）：**「可帶著未解問題批准」**

| 項目 | 內容 |
|---|---|
| 裁示 | G3 得以帶著「禁布區殘餘未解項」（U-22）批准 |
| 未解項的實質 | 引擎 NO_POURS 對內層 poured 覆銅是否逐條生效**無法由 API 確認**；量得 0.00 mm² 只代表「API 讀回的 poured fill 多邊形裡禁布區無覆銅」，不等於 GUI 所見內層銅必被挖空 |
| 收斂安排 | 依老闆 2026-12-25 指示，**於 G4 與 D-040 內層重分配同批收斂**（先重鋪 Inner2 覆銅再重量；若仍 >0 則另設禁布區或對覆銅挖空） |
| 被否決的選項 | （2）不可，等殘餘未解項釐清再批准 |
| 不屬本題範圍 | 覆銅侵入面積數值（已定案 Inner1 0.00 mm²／Inner2 0.00 mm²） |
| 落檔 | `DECISIONS.md` D-041；`logs/owner_rulings.jsonl`（append-only，2026-12-25 ruling） |

### 裁示範圍的界限（PM 記錄，不得擴大）

D-041 豁免的是**「可否帶著未解工程問題批准」**這一個問題（U-22）。
它**不豁免** QA 第 4 輪的三條 QA fail（4d／4e／4f）——那三條是交付物**敘述自相矛盾**，不是工程未解問題。

**本次驗收已確認三條全部修正完成**（見 §3），故 D-041 的這道前置條件已滿足。

---

## 3. QA 第 4 輪三條 fail 的修正落實（PM 獨立複核，非採信 QA 轉述）

| 條目 | QA 原退回理由 | 修正後現況（PM 實測行號） | 判定 |
|---|---|---|---|
| **4d** | 內層銅厚 0.59843 mil（0.5 oz）被寫成「符合 1 oz」；D-021 判定與 §7 未如實揭露 | `pcb_v0.1_20261224.md` 第 55 行銅厚列已改為「外層 1.37795 mil（1 oz）符合；內層 0.59843 mil（0.5 oz）待確認（老闆裁示，見 §7 U-23）」；第 373 行 D-021 判定改為「部分符合…1 oz 僅外層符合，內層 0.5 oz 待老闆裁示」；第 365 行新增 **U-23**（五欄齊全、需老闆裁示＝是）；第 478 行 §11.1b 交棒第 4 列；`pcb_rf_power_v0.1_20251225.json` 第 141／145 行新增 `stackup_copper_thickness`（outer 1.37795 mil／1 oz、inner 0.59843 mil／0.5 oz）；`pcb_s3_routing_drc_v0.1_20251225.md` 第 22／68／72／217／253 行同口徑 | 已修正 |
| **4e** | 殘餘未解項口徑互相矛盾（第 2 棒寫「殘餘疑點已消除／無需 GUI 確認」vs 最終報告仍列 U-22 待裁示） | 五份檔案口徑一致：`pcb_s2_place_stackup_v0.1_20251225.md` 第 152／263／275–285 行；`pcb_place_check_v0.1_20251225.json` 第 183 行；`pcb_outline_v0.1_20261224.json` 第 106／112 行；`pcb_s3_routing_drc_v0.1_20251225.md` 第 108／176／215／252 行；`pcb_v0.1_20261224.md` 第 364 行（U-22）。共同口徑＝「覆銅面積 0.00 mm² 已定案（該數值不再需要確認）＋ NO_POURS 對內層 poured 是否逐條生效仍無法由 API 確認 ＋ 仍待老闆 GUI 切 Inner2 層目視 X 16.5–33.5／Y 48.0–69.0 mm 佐證 ＋ 交棒項保留、收斂 G4」 | 已修正 |
| **4f** | 七處引用行號漂移（仍寫「第 141-158 行」，實際位於 `pcb_drc` 第 152-304 行） | 對 `03_pcb/drafts/` 全目錄以三種寫法（半形 `141-158`、全形 `141–158`、`第 141`）搜尋 → **命中 0**；以「152-304／152–304」搜尋 → 命中 25（`pcb_v0.1` 第 208／364／476／553／572／597 行、`pcb_s3_routing_drc` 第 110／241 行、`pcb_s2_place_stackup` 第 18／22／136／137 行、`pcb_place_check` 第 182 行、`pcb_outline` 第 20／89／104 行、`pcb_drc` 第 356／359 行、`pcb_rf_power` 第 98／161 行） | 已修正 |

---

## 4. 檢查清單（老闆看這幾項就夠）

- [x] **禁布區覆銅侵入面積**：已定案 **0.00 mm²**（Inner1_GND 0.00／Inner2_SYS_3V3 0.00），報告如實揭露並列入 §7 U-22，未寫成已解決／可接受／不影響。
- [x] **禁布區殘餘未解項**（NO_POURS 涵蓋範圍）：老闆已答可帶著批准（D-041），收斂於 G4。
- [ ] **內層銅厚**：內層 0.59843 mil（約 0.5 oz）與 D-021 之「1 oz」不同 → **需老闆裁示（Q-G3-2）**。D-021 的 1 oz 只對外層成立。
- [x] **place_check 殘餘違規**：J3 名義超出禁布區 0.002 mm（實測幾何淨空約 3 µm）；`result` 為 `VIOLATIONS`；報告未出現「x=8.15」「15.88」「0.17 mm」。
- [x] **引用行號**：禁布區量測區塊引用已為「第 152-304 行」。
- [x] **D-037** 已收斂（CST328 0x1A 與電量計 0x6C 不衝突）→ 不阻擋。
- [x] 前置關卡 G0–G2 已批准。

---

## 5. PM 獨立複驗（不採信 QA 轉述；2026-12-25 實測）

| # | 複驗項 | 手段 | 結果 |
|---|---|---|---|
| 1 | 13 個 `produces` 全部存在且非空 | 逐檔讀取 | 全數存在（`pcb_parity_v0.1_20261224.json` 5,316 B 等） |
| 2 | parity 兩份皆為巢狀 JSON 物件、四類差異皆空、45／45・37／37・nets_ok 37 | 讀 `pcb_parity_v0.1_20261224.json` 第 5–18 行、`pcb_parity_final_v0.1_20251225.json` 第 5–17 行 | 一致 |
| 3 | DRC 於 4 層規則組下 0 錯誤、飛線 0、pour 2／poured 2、總厚 1.5862 mm、銅層 4 | 讀 `pcb_drc_v0.1_20261225.json` 第 19–31／66／73／86／88／95／306–310 行 | 一致 |
| 4 | R16 發熱功率量級 | `calc.py` 實算 `P=(1.0/2200)*(1.0/2200)*2200*1000 = 0.4545454545 mW` | 與 `pcb_v0.1_20261224.md` 第 319 行「0.4545 mW」一致（原草稿 0.454 W 已修正） |
| 5 | 充電電流 454.5 mA | `calc.py` 實算 `1000*1.0/2200 = 0.4545454545 A` | 與 D-038 一致 |
| 6 | 銅厚 oz 換算 | `calc.py` 實算 `0.59843*25.4 = 15.200 µm`、`1.37795*25.4 = 34.99993 µm`（≈1 oz） | 外層 1 oz 成立；**內層 15.20 µm 實為 0.437 oz 當量，比 0.5 oz 標稱（17.5 µm）略薄**，交付物以「約 0.5 oz」表述，屬可接受之近似，但裁示時應一併知悉 |
| 7 | GATES.md G3 列「AI 草稿／證據」欄 11 條相對路徑 | 逐條 `os.path.exists` | 全數存在 |
| 8 | GATES.md G3 列待確認欄 | 解析列（10 cells、末兩格空） | 本次因 Q-G3-2 新題目而填回；欄 3／4／5 未動 |
| 9 | 交付物無骨架／佔位字（待填／填實中／待補／骨架／TBD） | 對 `03_pcb/drafts/` 搜尋 | 命中 0 |
| 10 | 未宣稱未執行之檢查已通過（阻抗 90 Ω、續航、3D／STEP、WiFi TX 紋波） | 讀 §7 U-1～U-23 | 皆明標未驗證／未實測 |

---

## 6. 已知風險

| 風險 | 影響 | 處置 |
|---|---|---|
| **內層銅厚 0.5 oz 與 D-021「1 oz」的字面落差（U-23）** | 內層載流與散熱能力；L3 電源平面（僅 SYS_3V3）載流裕度 | **需老闆裁示（Q-G3-2）**；G4 與 D-040 同批向板廠確認四層 1 oz 可得性 |
| NO_POURS 對內層 poured 覆銅是否逐條生效未經 GUI 確認 | 天線效率（不影響功能正確性） | 老闆已答可帶著批准（D-041）；G4 + D-040 收斂 |
| 內層分層待重分配（D-040） | Inner1 全 GND／Inner2 僅 SYS_3V3、USB 走 L1 | G4 |
| USB 走線總長 69.954／skew 1.263 mm > D-021 的 50 mm／5 mil | USB 訊號完整性 | 待 G4 裁示 |
| J3 淨空約 3 µm（名義超出 0.002 mm） | 名義違規 | 不阻擋；G4 一併處理（U-21） |
| 板框 49.9 × 69.0 mm 為暫定值（D-027 交 G4） | 若 G4 加長，本板座標全部作廢 | G4；交付物已明標暫定 |
| `pcb_setup.py drc`／`outline` 之 CLI 路徑無法回傳 JSON | DRC 原文改以 MCP invoke 取得 | U-17，G5 前修 tools/scripts |

---

## 7. PM 的批准動作（前置條件滿足後）

```text
python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/gate_approve.py show barcode-scanner-ms7a37 G3
# 確認顯示「✓ 可以批准」後：
python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/gate_approve.py pm-approve barcode-scanner-ms7a37 G3
```

PM 不使用 `--force`；若被擋下（無審核包、證據缺檔、待確認事項未清空、前一關未批准），
PM 會把擋下原因回報老闆，不繞過。
