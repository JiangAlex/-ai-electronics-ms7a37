# G3 審核包：PCB Layout、DRC、RF / Power 審查

專案：barcode-scanner-ms7a37　關卡：G3　版本：**v0.4**　日期：2026-12-25
審核人：PM（ms7a37-pm）　狀態：**待老闆裁示 Q-G3-1 後批准**
（本版取代 v0.3；v0.3 寫於 QA 第 3 輪之後，其中的「QA 理由①前提不成立」是 PM 已被證明錯誤的判斷，見 §4）

---

## 1. 要批准什麼

G3 的性質是「電路板畫好了（尺寸、層數、DRC、天線與電源）」。批准 G3 之後才能輸出正式 Gerber。
本次批准的**證據檔**（GATES.md G3 列「AI 草稿／證據」欄）：

| 檔案 | 作用 |
|---|---|
| `logs/dispatch/queue_gate-barcode-scanner-ms7a37-g3_G3_plan.md` | G3 四棒計畫書（棒次分工、每棒交付物、驗收條件） |
| `logs/dispatch/redo_g3_step4_keepout_pour_20261225.md` | 老闆 2026-12-25 的第 4 棒退回修改指示（8 處必改、U-21／U-22、禁止事項） |
| `logs/dispatch/redo_g3_step3_keepout_pour_recheck_20251225.md` | 第 3 棒禁布區覆銅**可判偽補測**指示（自我一致性判準 1–4） |
| `logs/dispatch/qa4_three_fixes_20261225.md` | QA 第 4 輪三條退回的處理指示（4d／4e／4f） |
| `logs/dispatch/todo_d040_layer_reassign_20251225.md` | §4.4 禁布區覆銅侵入，收斂於 G4 的處置待辦（D-040 內層重分配） |
| `logs/verify/todo_qa3_verify_20251225.md` | PM 對 QA 第 3 輪退回理由的**獨立複驗** |
| `logs/verify/todo_pour_scale_correction_20261225.md` | **PM 更正自身 17:0x 判斷**：pour 的 complexPolygon 單位是 10 mil、region 是 1 mil，兩者混用尺度才是 16.06／0.00 互斥結論的來源 |
| `logs/verify/qa4_pm_handling_20251225.md` | QA 第 4 輪退回三條的 PM 處理紀錄（退回是格式問題不是內容問題；路由規則修正） |
| `logs/verify/cst328_i2c_address_evidence_20261224.md` | D-037 已收斂：CST328 位址 0x1A 與電量計 0x6C 不衝突，D-014 維持不變 |

**實體交付物**（由 G3 四棒寫出）：`03_pcb/drafts/` 下的
`pcb_outline_v0.1_20261224.json`、`pcb_place_check_v0.1_20251225.json`、
`pcb_s2_place_stackup_v0.1_20251225.md`、`pcb_drc_v0.1_20261225.json`、
`pcb_s3_routing_drc_v0.1_20251225.md`、`pcb_rf_power_v0.1_20261225.json`、
`pcb_parity_final_v0.1_20251225.json`、整合報告 `pcb_v0.1_20261224.md`，
以及四份工作日誌 `logs/worklog/g3_work{1..4}_*_20251225.md`。

---

## 2. 本輪狀態（PM 獨立複核，非轉述 QA）

**G3 尚未通過，G3 尚未進入 PM review。**
老闆 2026-12-25 18:15 啟動；四棒跑完（最後一棒 `G3-work-28` 完成），
QA 跑了兩次（`G3-qa-5`、`G3-qa-6`），**兩次都被 runner 以格式問題退回**。

state 的 `stage.note` 原文：

> QA 報告兩次都不符合證據規定：「1a. 任務要求的 13 個產出檔全部存在且非空」判 pass，
> 但 evidence 沒有寫讀過的檔案絕對路徑與行號

PM 用 runner 自己的 `qa_report_problems()` 重驗兩份 qa4 報告，確認
**內容其實是好的**（17 項檢查、14 pass／3 fail），被退回純粹是引用格式：
evidence 寫成「…json 53 行 5193B」——「53 行」是**行數**不是**行號**。
改寫成「第 1 行、第 53 行」後，用 runner 自己的函式驗 problems 從 1 變 0。

處理：runner 是 protected 不可改，所以修在 PM 管的 `queue_core.py`——
在 QA baton 會收到的 `work_prompt` 加【QA 報告的證據寫法】，
寫清楚被退回的原文、哪裡錯、哪幾種行號寫法會被接受，並明寫
「其餘檢查規則照原樣，不要為了通過而放寬判準」。

### 下一輪的安排（已模擬，`logs/verify/simulate_next_g3_round.py`）

state 現為 `phase=qa`、attempt=0、reviews 3 筆 → 下一輪是第 4 次 QA；
`MAX_RETURNS=2` 還有工作棒可跑。QA 這次若寫對格式，
它的三條理由就會進 reviews，退回工作棒並依新規則分派：

| qa4 理由 | 內容 | 交給 |
|---|---|---|
| 4d | 內層銅厚未如實揭露（內層 0.59843 mil＝0.5 oz 不得判成「符合 1 oz」，§7 要新增 U-23） | 第 4 棒 |
| 4e | 禁布區殘餘未解項狀態互相矛盾（第 2 棒寫「已消除／無需 GUI 確認」vs 最終報告仍要求裁示） | 第 2 棒 **＋** 第 4 棒 |
| 4f | 引用行號漂移（七處仍寫「第 141-158 行」，應為「第 152-304 行」） | 第 2 棒 |

路由規則也一併修了：原本「取第一個提到的檔案」會把 4e 只給一個棒、
把 4f 送到第 3 棒。新規則（`owners_of()`）會辨識「實際位於」是**證據**、
「可作為對照」是**對照**，取「修法」段落的目標檔，一條理由可同時屬於多棒。
校準：`calibrate_qa_reason_routing.py`（好版 11 項全過、4 個壞版全被擋）、
`calibrate_qa_evidence_format.py`（好版 11 項全過、3 個壞版全被擋）。

**PM 沒有修改任何 queue state 檔**（state 只能由 runner 寫）。

---

## 3. 檢查清單（老闆看這幾項就夠）

- [ ] **禁布區覆銅侵入面積**：已定案 **0.00 mm²**（Inner1_GND 0.00／Inner2_SYS_3V3 0.00）。
      報告必須如實揭露、列入 §7 未解項（U-22），**不得寫成已解決／可接受／不影響**。
- [ ] **禁布區殘餘未解項**（NO_POURS 涵蓋範圍）：仍待老闆於 GUI 切 Inner2 目視佐證，
      收斂於 G4。**這才是 Q-G3-1 問的那件事。**
- [ ] **內層銅厚**：內層 0.59843 mil（0.5 oz）待老闆裁示；D-021 的 1 oz 只對外層成立。
- [ ] **place_check 殘餘違規**：J3 名義超出禁布區 0.002 mm（實際淨空約 3 µm）；
      `result` 必須是 `VIOLATIONS` 不是 `ok`；報告不得出現「x=8.15」「15.88」「0.17 mm」。
- [ ] **Q-G3-1**（見 §5）：唯一待老闆裁示的問題。
- [ ] **D-037** 已收斂（CST328 0x1A 與電量計 0x6C 不衝突）→ 不阻擋。
- [ ] 前置關卡 G0–G2 已批准。

---

## 4. PM 對禁布區覆銅數值的獨立複驗（含對自身錯誤的更正）

PM 17:0x 曾判斷「QA 第 3 輪的理由①前提不成立（poured fill 座標單位是 mil 而非 10 mil）」，
並覆寫了該條 QA 理由。**那個判斷是錯的。**

第 3 棒的可判偽補測用**與板面內容無關**的校準基準裁定：
「同網路過孔是否落在自己的覆銅內」——
- `0.254 mm/unit`（10 mil）下 **13/13** 命中
- `0.0254 mm/unit`（1 mil）下 **0/13** 命中

→ poured fill 的 `complexPolygon` 單位是 **10 mil**、禁布區 `region` 單位是 **1 mil**。
歷史上的 16.06 mm² 與 0.00 mm² 兩種互斥結論，來源就是把這兩種 primitive 的
座標尺度**混用**（16.06 是量測假象，不是真實缺陷）。

因此：
- QA 第 3 輪理由①「把 16.06 全部改為 0.00」**是成立的，照做**；
- 真正的殘餘未解項不是數值，而是 **引擎 NO_POURS 對內層 poured 覆銅是否逐條生效**
  無法由 API 確認（量得 0.00 只代表「API 讀回的 poured fill 多邊形裡禁布區無覆銅」，
  不等於 GUI 所見內層銅必被挖空）。佐證：兩層覆銅在禁布區 x 範圍內最高 y 僅
  47.05／47.85 mm，低於禁布區下緣 48.000 mm。
- 紀錄：`logs/verify/todo_pour_scale_correction_20251225.md`；
  更正也已 append 到 `logs/owner_rulings.jsonl`（append-only，不覆寫）。

---

## 5. 待老闆裁示：Q-G3-1（**唯一會擋住批准的問題**）

> **Q-G3-1**：G3 能否帶著「禁布區殘餘未解項（NO_POURS 對內層 poured 是否逐條生效，
> 需老闆在 EasyEDA 切 Inner2 層目視確認）」批准？

- 問的是**可否帶著未解問題批准**，不是覆銅面積數值（數值已定案 0.00 mm²）。
- 該項依老闆 2026-12-25 指示，**於 G4 與 D-040 內層重分配同批收斂**
  （重鋪 Inner2 覆銅後重量；若仍 >0 則另設禁布區或覆銅挖空）。
- **PM 建議：可帶此未解項批准** —— 禁布區侵入只影響天線效率，且處置路徑已明確；
  但**必須在 G4 之前把該項列為待辦，不得遺忘**。

老闆可回覆方式：
- `1：可帶著未解問題批准` → PM 清空 Q-G3-1、寫 DECISIONS.md、執行 `pm-approve`。
- `2：不可，等殘餘未解項釐清再批准` → G3 不批准，該項升級為阻擋性缺陷。

**注意時序**：老闆回答 Q-G3-1 的時機，PM 建議等**下一輪 QA 通過後**再答，
因為 qa4 的三條（內層銅厚敘述、殘餘未解項口徑、引用行號）還在第 2、4 棒手上沒改完。

---

## 6. 已知風險

| 風險 | 影響 | 處置 |
|---|---|---|
| NO_POURS 對內層 poured 覆銅是否逐條生效未經 GUI 確認 | 天線效率（不影響功能正確性） | G4 + D-040 收斂 |
| 內層分層待重分配（D-040） | Inner1 全 GND／Inner2 僅 SYS_3V3、USB 走 L1 | G4 |
| USB 走線總長 69.954／68.693 mm > D-021 的 50 mm | USB 訊號完整性 | 待 G4 裁示 |
| 內層銅厚 0.5 oz 與 D-021「1 oz」的字面落差 | 載流與阻抗 | §7 U-23，待老闆裁示 |
| J3 淨空約 3 µm（名稱超出 0.002 mm） | 名義違規 | 不阻擋；G4 一併處理 |
| `pcb_s2_place_stackup` §12 殘留過期數值 | 非阻擋性文字過期 | RD-owned，PM 不代改，已開待辦 |

---

## 7. PM 的批准動作（老闆回答後）

```text
python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/gate_approve.py show barcode-scanner-ms7a37 G3
# 確認顯示「✓ 可以批准」後：
python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/gate_approve.py pm-approve barcode-scanner-ms7a37 G3
```

PM 不使用 `--force`；若被擋下（無審核包、證據缺檔、待確認事項未清空、前一關未批准），
PM 會把擋下原因回報老闆，不繞過。
