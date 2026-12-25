# G3 第 4 輪 QA（qa4）退回的三條：PM 處理紀錄

日期：2026-12-25 19:5x–20:0x　作者：PM（ms7a37-pm）

## 1. 這一輪實際發生了什麼

老闆 2026-12-25 18:15 啟動 G3。四棒跑到 `G3-work-28`（第 4 棒）完成，
接著 QA 跑了兩次：

| baton | 報告 | 結果 |
|---|---|---|
| G3-qa-5 | `logs/verify/qa/queue_gate-barcode-scanner-ms7a37-g3_G3_qa4_1798198172.json` | 格式不合規定，被退回 |
| G3-qa-6 | `logs/verify/qa/queue_gate-barcode-scanner-ms7a37-g3_G3_qa4_1798198495_r2.json` | 格式不合規定，被退回 |

state 的 `stage.note` 原文：

> QA 報告兩次都不符合證據規定：「1a. 任務要求的 13 個產出檔全部存在且非空」判 pass，
> 但 evidence 沒有寫讀過的檔案絕對路徑與行號

佇列因此停下（`status: failed`），**G3 沒有進入 PM review，也沒有被批准**。
GATES.md 的 G3 列仍是「待批准」。

## 2. 這不是 QA 的內容錯誤，是格式錯誤

PM 用 runner 自己的規則（`relay_queue.py` 的 `qa_report_problems()`）
重驗兩份 qa4 報告：

- qa4 第一份：2 個問題
- qa4 第二份（r2）：1 個問題
- 問題都是同一個：`「1a. ...」判 pass，但 evidence 沒有寫讀過的檔案絕對路徑與行號`

PM 用 runner 自己的 regex（`EVIDENCE_PATH_RX` / `EVIDENCE_LINE_RX`）
逐項比對後找到根因：

qa4 的 evidence 寫成

> `find + wc -lc 實測（行數／位元組）：/home/.../pcb_parity_v0.1_20261224.json 53 行 5193B`

「53 行」是**行數**，不是**行號**。runner 的行號標記只認
`第 N 行`、`第 N-M 行`、`:N`、`LN`、`line N`。所以路徑有、行號沒有 → 判定不合格。

把同一條 evidence 改成

> `read_file 實測：/home/.../pcb_parity_v0.1_20261224.json 第 1 行（標題行）、第 53 行（末行）；共 53 行 5193B`

再用 runner 自己的函式驗：**problems 從 1 變成 0**。
也就是說 qa4 r2 的**內容其實是好的**（17 項檢查、14 pass／3 fail），
被退回純粹是引用格式不合 runner 的規則。

## 3. PM 的處理

runner 是 protected（不可改），所以修在 PM 管的
`projects/esp32s3-barcode-scanner/06_test/queue_core.py`：

- **QA 證據格式提示**：在 G3 的 `work_prompt`（QA baton 會收到的那段）
  加一段【QA 報告的證據寫法】，寫清楚被退回的原文、哪裡錯、
  哪幾種行號寫法會被接受、哪幾種不算，並給兩個完整範例。
  明確寫「其餘檢查規則照原樣，不要為了通過而放寬判準」。
- **PM 覆寫語氣更正**：`_pm_override_qa_reason()` 原本的覆寫是
  「PM 更正自己 17:0x 的判斷，照 QA 修法執行」——19:1x 已改好。

校準：`logs/verify/calibrate_qa_evidence_format.py`
好版 11 項全過，3 個壞版（整段拿掉／教錯格式／拿掉可接受格式清單）
全被擋。

## 4. qa4 的三條 fail 本身是什麼

qa4 r2 有 17 項檢查、14 pass／3 fail。三條 fail：

### 4d 內層銅厚未如實揭露（→ 第 4 棒）
最終報告 `pcb_v0.1_20261224.md` 第 55 行的銅厚對照欄把
「外層 1.37795 mil（1 oz）、內層 0.59843 mil（0.5 oz）」寫成「符合 1 oz」，
第 372 行 D-021 判定也寫「1 oz 符合」；但第 2、3 棒的三份交付物都把
內層 0.5 oz 列為待老闆裁示，且最終報告 §7 沒有內層銅厚這一行。

修法（PM 已寫進第 4 棒指示）：
- 第 55 行改為「外層 1 oz 符合；內層 0.59843 mil（0.5 oz）待確認（老闆裁示）」
- 第 372 行改為「部分符合：4 層／1.5862 mm／無盲埋孔符合；1 oz 僅外層，內層 0.5 oz 待老闆裁示」
- §7 新增一列（項目／原因／影響／收斂關卡 G5／需老闆裁示＝是）
- §11.1b 交棒未解項同步新增

### 4e 禁布區殘餘未解項狀態互相矛盾（→ 第 2 棒 + 第 4 棒）
最終報告三處仍要求老闆裁示（U-22 須 GUI 切 Inner2 層目視佐證、
D-018 判「待確認」、本關結論列 U-22 未解），
但第 2 棒的 `pcb_s2_place_stackup` 第 146／257 行、`pcb_outline` 第 106-107 行、
`g3_work2` 工作日誌第 136 行寫「殘餘疑點已消除／無需 GUI 目視確認／交棒項已撤銷」。

這一條同時涉及第 2 棒與第 4 棒的檔案，PM 的指示是兩邊都要改，
敘述統一為：

> 覆銅面積數值 0.00 mm² 已定案（此一數值不再需要確認），
> 但 NO_POURS 對內層 poured 是否逐條生效仍無法由 API 確認、
> 仍待老闆於 GUI 切 Inner2 層目視 X 16.5-33.5／Y 48.0-69.0 mm 佐證，
> 收斂關卡 G4、需老闆裁示

不得寫成「殘餘疑點已消除／已撤銷／無需 GUI 確認」。

### 4f 引用行號漂移（→ 第 2 棒）
被引用區塊實際位於 `pcb_drc_v0.1_20261225.json` 第 152-304 行
（`antenna_keepout_pour_check`，`ko_area_mm2=0.0` 在第 268／281 行），
但七處仍寫「第 141-158 行」：

- `pcb_outline_v0.1_20261224.json` 第 20、89、104 行
- `pcb_s2_place_stackup_v0.1_20251225.md` 第 18、130 行
- `pcb_place_check_v0.1_20251225.json` 第 181 行

修法：一律更正為「第 152-304 行」。

## 5. 路由規則也修了

qa4 顯示原本的路由規則（「取第一個提到的檔案」）不適用：

- 4e 同時提到第 2 棒與第 4 棒的檔案 → 只給一個棒，另一半沒人改
- 4f 第一個提到的是 `pcb_drc`（但那是**證據**，不是要改的檔案）→ 送錯棒

新規則（`queue_core.py` 的 `owners_of()`）：

1. 「實際位於／實際在」introduced 的檔名是**證據**，不是目標
2. 「已是正確寫法／可作為對照」附近的檔名是**對照**，不是目標
3. 主要目標取「修法」段落提到的檔案
4. 修法段落只回指（"上述七處"）時，退回取**缺陷子句**（仍寫／仍引用／
   不一致／互相矛盾／漂移／未如實）裡的檔案
5. 一條理由可以同時屬於多棒

校準：`logs/verify/calibrate_qa_reason_routing.py`
好版 11 項全過，4 個壞版全被擋。

## 6. 下一輪會發生什麼（已模擬）

`logs/verify/simulate_next_g3_round.py` 用 runner 自己的程式路徑模擬：

- state 現在 `phase=qa`、attempt=0、reviews 3 筆 → 下一輪是第 4 次 QA
- `MAX_RETURNS=2`，attempt 未滿 → 還有工作棒可跑
- qa4 r2 的**唯一**問題就是證據格式；QA baton 這次會拿到格式提示
- 假設 QA 這次報告格式正確 → 它的 3 條理由會被寫成 reviews n=4 →
  退回 phase=work、step=0 → 三條理由依新路由分給第 2 棒與第 4 棒

**PM 沒有修改任何 queue state 檔**（state 只能由 runner 寫）。
