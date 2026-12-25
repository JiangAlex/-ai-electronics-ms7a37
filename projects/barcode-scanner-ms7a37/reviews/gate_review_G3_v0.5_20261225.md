# G3 審核包：PCB Layout、DRC、RF / Power 審查

專案：barcode-scanner-ms7a37　關卡：G3　版本：**v0.5**　日期：2026-12-25
審核人：PM（ms7a37-pm）
狀態：**老闆已答 Q-G3-1（D-041）；待 QA 第 4 輪三條 fail 修正並經 QA 通過＋PM review 完成後批准**
（本版取代 v0.4；v0.4 載明 QA 第 4 輪退回三條的 PM 處理，v0.3 已於 19:5x 被 v0.4 取代）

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
`pcb_parity_final_v0.1_20261225.json`、整合報告 `pcb_v0.1_20261224.md`，
以及四份工作日誌 `logs/worklog/g3_work{1..4}_*_20251225.md`。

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

D-041 豁免的是**「可否帶著未解工程問題批准」**這一個問題。
它**不豁免** QA 第 4 輪的三條 QA fail——那三條是交付物**敘述自相矛盾**，
不是工程未解問題，帶著矛盾敘述批准的交付物等於批准一份內部打架的文件：

| 理由 | 問題 | 交給 |
|---|---|---|
| 4d | 內層銅厚 0.59843 mil（0.5 oz）被寫成「符合 1 oz」；D-021 判定與 §7 未如實揭露 | 第 4 棒 |
| 4e | 殘餘未解項口徑互相矛盾：第 2 棒寫「殘餘疑點已消除／無需 GUI 確認」vs 最終報告仍列 U-22 待裁示 | 第 2 棒 ＋ 第 4 棒 |
| 4f | 七處引用行號漂移：仍寫「第 141-158 行」，實際位於 `pcb_drc` 第 152-304 行 | 第 2 棒 |

→ 三條修正並經 QA 通過、PM review 完成後，才執行 `pm-approve`。

---

## 3. 覆銅數值的定案（PM 獨立複驗，含對自身錯誤的更正）

PM 17:0x 曾判斷「QA 第 3 輪的理由①前提不成立（poured fill 座標單位是 mil 而非 10 mil）」，
並覆寫該條 QA 理由。**那個判斷是錯的**，已於 19:2x 公開更正並 append 到裁示紀錄。

第 3 棒的可判偽補測用**與板面內容無關**的校準基準裁定
（「同網路過孔是否落在自己的覆銅內」）：

- `0.254 mm/unit`（10 mil）下 **13/13** 命中
- `0.0254 mm/unit`（1 mil）下 **0/13** 命中

→ poured fill 的 `complexPolygon` 單位是 **10 mil**、禁布區 `region` 單位是 **1 mil**。
歷史上的 16.06 mm² 與 0.00 mm² 兩種互斥結論，來源就是把這兩種 primitive 的座標尺度**混用**
（16.06 是量測假象，不是真實缺陷）。

因此 Q-G3-1 問的從來不是數值，而是**殘餘未解項**（NO_POURS 涵蓋範圍）。

---

## 4. 檢查清單（老闆看這幾項就夠）

- [ ] **禁布區覆銅侵入面積**：已定案 **0.00 mm²**（Inner1_GND 0.00／Inner2_SYS_3V3 0.00）。
      報告必須如實揭露、列入 §7 未解項（U-22），**不得寫成已解決／可接受／不影響**。
- [ ] **禁布區殘餘未解項**（NO_POURS 涵蓋範圍）：老闆已答可帶著批准（D-041），收斂於 G4。
- [ ] **內層銅厚**：內層 0.59843 mil（0.5 oz）待老闆裁示；D-021 的 1 oz 只對外層成立。→ 4d
- [ ] **place_check 殘餘違規**：J3 名義超出禁布區 0.002 mm（實際淨空約 3 µm）；
      `result` 必須是 `VIOLATIONS` 不是 `ok`；報告不得出現「x=8.15」「15.88」「0.17 mm」。
- [ ] **引用行號**：禁布區量測區塊引用須為「第 152-304 行」。→ 4f
- [ ] **D-037** 已收斂（CST328 0x1A 與電量計 0x6C 不衝突）→ 不阻擋。
- [ ] 前置關卡 G0–G2 已批准。

---

## 5. 批准的前置條件（本版為何還不能批）

G3 尚未進入 PM review。四棒的工作（2026-12-25 18:15 啟動）已完成，
QA 跑了兩次都被 runner 以**引用格式**問題退回（evidence 寫「53 行」是行數不是行號）。
PM 已修正（`queue_core.py` 的 work_prompt 加證據格式提示）、request 已重建、8766 已重啟。

下一次 QA 通過後才會走 PM review；PM review 通過才批准。
**PM 不得在 QA 尚未通過、且交付物仍帶三條矛盾敘述時批准 G3。**

---

## 6. 已知風險

| 風險 | 影響 | 處置 |
|---|---|---|
| NO_POURS 對內層 poured 覆銅是否逐條生效未經 GUI 確認 | 天線效率（不影響功能正確性） | 老闆已答可帶著批准（D-041）；G4 + D-040 收斂 |
| 內層分層待重分配（D-040） | Inner1 全 GND／Inner2 僅 SYS_3V3、USB 走 L1 | G4 |
| USB 走線總長 69.954／68.693 mm > D-021 的 50 mm | USB 訊號完整性 | 待 G4 裁示 |
| 內層銅厚 0.5 oz 與 D-021「1 oz」的字面落差 | 載流與阻抗 | §7 U-23，待老闆裁示 |
| J3 淨空約 3 µm（名稱超出 0.002 mm） | 名義違規 | 不阻擋；G4 一併處理 |
| `pcb_s2_place_stackup` §12 殘留過期數值 | 非阻擋性文字過期 | RD-owned，PM 不代改，已開待辦 |

---

## 7. PM 的批准動作（前置條件滿足後）

```text
python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/gate_approve.py show barcode-scanner-ms7a37 G3
# 確認顯示「✓ 可以批准」後：
python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/gate_approve.py pm-approve barcode-scanner-ms7a37 G3
```

PM 不使用 `--force`；若被擋下（無審核包、證據缺檔、待確認事項未清空、前一關未批准），
PM 會把擋下原因回報老闆，不繞過。
