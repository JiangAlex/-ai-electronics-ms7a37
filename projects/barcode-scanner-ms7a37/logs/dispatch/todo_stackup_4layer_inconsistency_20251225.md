# G3 層堆疊不一致：D-039 已裁示（方案 1）

- 日期：2026-12-25
- 裁示：老闆本人（2026-12-25）／已登錄為 **D-039**
- 本文件狀態：**已裁示（方案 1）**；下方保留原始分析與 PM 對老闆兩問的答覆，供對照。

---

## 一、老闆兩個問題的答覆（PM 實測）

### 問題 1：web 沒有 show 出問題？

**答：有 show 出「有問題」，但 show 出的是「少了一個檔」，不是「層堆疊錯了」。**

web 面板的實際檢查邏輯（`projects/esp32s3-barcode-scanner/06_test/queue_core.py` 的 `real_progress()`）：

1. `relay_queue.output_is_real(p)` — 檔案存在且有內容
2. `is_skeleton_file(p)` — 額外檢查：每一節都是骨架就判失敗
3. `_is_expected_short_output(p, req)` — 短輸出例外

**web 只檢查「9 個 declares 的檔案在不在、有沒有內容」。它不讀 EasyEDA 板的任何屬性。**

所以 web 顯示的是：

- 第 3 棒：`pcb_drc_v0.1_20261225.json` ✅（已落盤 6,272 bytes）
- 第 3 棒：`pcb_s3_routing_drc_v0.1_20261225.md` ❌（缺）→ web 顯示少一個檔

**web 沒有、也不可能顯示「4 層走線但物理只有 2 層」**——因為：

- 佇列 request 的 `checks` 只驗 JSON 欄位與佔位字串（`json_eq`／`json_num`／`json_nonempty`／`absent`），**沒有任何一條檢查層數或層堆疊**
- 層堆疊是**實體 PCB 檔的屬性**，只有讀 `PCB1.epcb2` 或呼叫 EasyEDA API 才看得到

### 問題 2：不是都照 G2 的電路圖嗎？

**答：G2 網表完全沒有層堆疊資訊，所以這跟 G2 電路圖無關。**

G2 權威網表 `02_schematic/drafts/design_netlist_g2_v0.4_20261224.json` 的結構只有：

```
meta / components[] / nets[] / pins[]
```

實測：**全文搜尋 `layer`／`stack`／`copper`／`board` 四個關鍵字 → 0 命中。**

原因在流程上：**原理圖網表本來就不描述層數**。層數是 PCB 端的製程決策（D-021），由 G3 建立 PCB 時決定。G2 網表給的是「哪些腳接到哪個 net」，這部分完全正確（第 1 棒 parity 45/45、37/37 通過）。

**真正出錯的是 PCB 端**，證據在 `PCB1.epcb2` 本身（PM 於 2026-12-25 讀檔查證）：

| 事實 | 證據 | 位置 |
|---|---|---|
| 物理層堆疊只有 2 層銅 | `LAYER_PHYS` 只 9 筆，索引為 3,7,5,1,**361**,2,6,8,4 —— **361＝唯一介質 Dielectric1**（FR4 59.449 mil）；**沒有 15／16** | PCB1.epcb2:2451–2459 |
| 銅層只有 Top/Bottom 有物理厚度 | `LAYER_PHYS` 1＝Top 1.379 mil、2＝Bottom 1.378 mil；361＝介質 59.449 mil | PCB1.epcb2:2454–2456 |
| Inner1/Inner2 被「開啟」但無物理層 | `LAYER,15` Inner1 `use:true,show:true`；`LAYER,16` Inner2 `use:true,show:true`；但**沒有對應的 LAYER_PHYS** | PCB1.epcb2:2405–2406 |
| 規則組仍是 2 層 | `{"type":"RULE_TEMPLATE",...,"name":"JLCPCB Capability(Two Layers Board)"}` | PCB1.epcb2:2461 |
| 總板厚 1.6 mm 符合 D-021 | Top 1.379 + 介質 59.449 + Bottom 1.378 mil ＝ 62.993 mil ＝ 1.600 mm | PCB1.epcb2:2454–2456 |

**根源**：EasyEDA 的「銅層數」與「實體層堆疊」是**兩個獨立的設定**。當初 PCB 是從 G2 專案匯入的（該 .epcb2 檔名即 `barcode-scanner-ms7a37-g2-draft`），匯入時帶進了 Dielectric1 單一介質；後來某個 agent 只把「銅層數」設成 4（`setTheNumberOfCopperLayers`／`layers --copper 4`，會同時開 `use:true`），**卻沒有重建物理疊層**。

後果量化（PM 2026-12-25 實測 `pcb_PrimitiveLine.getAll()` 依層統計）：

```
Top Layer 450、Inner1 91、Inner2 62、Bottom 5（共 608 條）
```

**153 條走線掛在沒有物理銅層的 Inner1／Inner2 上。** 製造端會把它做成 2 層板 → 這 153 條走線全部短路。

而且規則組是 2 層的，所以 **DRC 那個「0 錯誤」從來沒檢查過內層走線間隙**。第 3 棒自己補了幾何量測（Inner1 最小線對線 0.1684 mm、Inner2 0.3574 mm），並誠實標註「自算幾何值，非 DRC 引擎輸出」。

**另外一個 PM 實測發現（比層堆疊更基礎）**：全板 `pcb_PrimitiveRegion.getAll()` 只回 **1 個 region**，即天線禁布區——**沒有任何 copper pour**。D-021 的 L2 GND 平面／L3 電源平面根本還沒鋪設（PM 09:12 實測確認）。

### 問題 3（PM 主動補充）：web 沒有 show 出問題的根本原因

`real_progress()` 只看「檔案在不在、有沒有內容」。這是**刻意設計**（2026-12-22 註解明載：骨架檔曾讓 web 顯示「2 / 2」）。但它造成一個盲區：**產物寫得「像模像樣」就會被算成通過，產物本身有沒有說謊，web 不查**。

第 3 棒的 `pcb_drc_v0.1_20261225.json` 恰好就是這種情況——它**自己誠實揭露了** D-021 未落實（`notes` 欄寫明規則組仍是 2 層、實體層堆疊只有 2 銅層），但那個揭露在 web 上只顯示為「一個有內容的檔」。

**這正是 PM 必須人工驗收、不能只看 web 綠燈的原因。**

---

## 二、裁示（已登錄 D-039）

**老闆 2026-12-25 裁示：選方案 1。**

> 1. 在 EasyEDA GUI 重建 4 層實體層堆疊（介質拆 core/prepreg、補內層銅），設 4 層規則組，重跑 DRC

已登錄 `DECISIONS.md` **D-039**（老闆本人答覆（2026-12-25）／已確認）。D-021 的 4 層要求**維持不變**。

### 為什麼 GUI 必須由人操作（agent 端 API 受限，PM 實測）

| 目標 | API | 實測結果 |
|---|---|---|
| 寫物理疊層 | `PCB_Layer.savePhysicalStackingConfiguration` | 四種參數組合皆回 **false** |
| 寫物理疊層 | `PCB_Layer.overwriteCurrentPhysicalStackingConfiguration` | 四種參數組合皆回 **false** |
| 讀物理疊層清單 | `PCB_Layer.getAllPhysicalStackingConfigurations()` | 回 **空陣列**（count 0） |
| 讀目前實體疊層 | `PCB_Layer.getCurrentPhysicalStackingConfiguration` | 回 `None` |
| 套用 4 層規則組 | `pcb_Drc.overwriteCurrentRuleConfiguration` | 對系統組回 **false**；`saveRuleConfiguration` 回 **false** |
| 讀規則組清單 | `pcb_Drc.getAllRuleConfigurations` | 回 6 組，Multiple Layers 組存在（index 2） |

（`doc.api --method-name overwriteCurrentRuleConfiguration` 的說明原文：**「只有自訂配置可以覆蓋儲存，系統配置不允許修改和覆蓋」**）

### PM 疑慮（另開待辦交回 G3，不寫入 D-039）

1. **153 條走線的層別歸屬**：Inner1／Inner2 在物理層重建後才真正存在，現有 153 條走線的層別對應 D-021 之 L2 GND／L3 電源分配須重新對照。
2. **無任何 copper pour**：D-021 的 L2 GND 平面／L3 電源平面尚未鋪設（PM 09:12 實測，全板僅 1 個 region＝天線禁布區）。這是第 3 棒原本要做的「平面鋪設」工作，尚未完成。
3. **D+/D− 90 Ω 差分**：內層銅層重建後須重新量測 skew 與 FS 總長（<50 mm）。

---

## 三、待老闆在 GUI 操作後告知的事項

老闆在 EasyEDA GUI 完成以下三步後告訴我一聲，我就能派下一棒收斂：

1. 物理疊層 → 設 4 層（介質拆 core／prepreg，補 Inner1／Inner2 銅厚 1 oz，總厚維持 1.6 mm）
2. 設計規則／製程能力 → 切換到 **JLCPCB Capability(Multiple Layers Board)**
3. 存檔

**我接著會做的驗證**（不需老闆再操作）：

- `getStackup()` 層序列須出現 Inner1／Inner2 的介質與銅層條目
- `getAllPhysicalStackingConfigurations()` 須非空
- `getCurrentRuleConfigurationName()` 須回 Multiple Layers Board
- 重跑 DRC（含內層走線間隙規則）
- 全板 copper pour 數量（region 數）須 > 1（天線禁布區 + GND 平面 + 電源平面）

**注意**：老闆操作 GUI 期間，agent 端請不要同時對同一個 session 動手（會搶同一個 EasyEDA 文件）。我會等您通知再動。

---

## 四、歷史記錄（保留供對照）

- 本文件初版：2026-12-25 09:20（PM 提出三方案，尚未裁示）
- 裁示登錄：2026-12-25，D-039
- 本版補充：老闆兩問的答覆（web 未 show 之原因、G2 網表無層堆疊資訊之實測）
