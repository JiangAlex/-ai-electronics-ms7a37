# 待老闆裁示：G3 發現「4 層走線但物理只有 2 層」的層堆疊不一致

- 日期：2026-12-25
- 提出：PM（orgarch-pm）
- 對應專案：`barcode-scanner-ms7a37` G3
- 嚴重度：**高（阻塞 G3，且第 4 棒 RF／Power 不能在此之前開始）**

## 一、結論先講

D-021 要求做 **4 層板**。板上現在的狀態是：

- **走線是 4 層的**：Top 450 條、Inner1 91 條、Inner2 62 條、Bottom 5 條（合計 608 條）
- **物理層堆疊只有 2 層**：`getStackup()` 回的序列是
  `TOP_SILK → TOP_PASTE_MASK → TOP_SOLDER_MASK → TOP → SUBSTRATE(Dielectric1, FR4) → BOTTOM → BOT_SOLDER_MASK → BOT_PASTE_MASK`
  → 中間**只有一層介質**，沒有 core／prepreg 拆分，**沒有內層銅**
- `getTheNumberOfCopperLayers()` 回 **4**，Inner1／Inner2 的 `layerStatus=1`，但這只是「層被啟用」，
  **對應的實體銅層與介質層不存在**
- `setTheNumberOfCopperLayers(4)` 回 true，但**層堆疊沒有重建**

**後果**：這塊板做不出來就是 4 層板。內層那 153 條走線沒有介質隔離、沒有參考平面，
製造端會把它做成 2 層板 → 內層走線全部短路。

## 二、連帶的規則組問題

DRC 引擎現在跑的是 **「JLCPCB Capability(Two Layers Board)」**（2 層規則組），
不是 D-021 要求的「JLCPCB Capability(Multiple Layers Board)」。

- `pcb_setup.py rules --name "JLCPCB Capability(Multiple Layers Board)"` → `verified: false`，切不過去
- `overwriteCurrentRuleConfiguration` / `saveRuleConfiguration` 四種參數形狀全部回 false
- `setAsDefaultRuleConfiguration` 回 true，`getDefaultRuleConfigurationName` 確實變成 4 層組，
  但 `getCurrentRuleConfigurationName` 仍是 Two Layers Board，重開文件也一樣

**所以目前 DRC 回的「total=0、clean=true」是在 2 層規則組下算的**，
**內層走線之間的間隙從未被 DRC 檢查過**。

第 3 棒自行做的幾何量測（非 DRC 引擎輸出）：

| 項目 | 值 |
|---|---|
| 最小線寬 | 0.224 mm |
| 過孔 | 57 顆，全部 Ø24 mil |
| 最小線對線邊距 Top | 0.1133 mm |
| 最小線對線邊距 Bottom | 10.3696 mm |
| 最小線對線邊距 **Inner1** | **0.1684 mm** |
| 最小線對線邊距 **Inner2** | **0.3574 mm** |

## 三、目前板上其他狀態（都已經收斂）

- 殘餘飛線 **0**（`getRatlines().total = 0`）
- DRC（2 層規則組）**total = 0、clean = true**，`checkDetailed` state=passed
- 網表 parity **ok**：PCB 與 netlist 都是 45 parts／37 nets，四類差異陣列全空
- 擺件：**parts 45、off_board 0、edge 0、keepout 0、hole 0、overlap 0、no_bbox 0**
- 天線禁布區實測 bbox x 16.005–34.003／y 47.997–69.003 mm，與 D-255 暫定值誤差 ≤0.005 mm，
  區內無走線／過孔／焊盤／元件侵入
- J4 的 A6／B6 皆為 USB_DP（EasyEDA 讀回與 D-029 網表雙向確認），兩接點之間已有走線

**這些都不用重做。** 問題只出在層堆疊與規則組。

## 四、請老闆裁示（三選一）

1. **在 EasyEDA GUI 重建 4 層實體層堆疊**（把 Dielectric1 拆成 core／prepreg、補上內層銅），
   設成 4 層規則組，再重跑一次 DRC。→ **PM 建議選這個。**
2. **把 D-021 改成 2 層板**：153 條內層走線要全部搬到 Top／Bottom，
   4 層的 RF／電源分層設計失效，天線禁布區的前提也要重估。
3. **維持現狀，G3 只以 2 層規則組驗收**，並在交付物與 GATES.md 明寫「D-021 的 4 層未落實」。

### PM 建議選 1 的理由

- D-021 的 4 層分配（L1 元件／天線、L2 GND 平面、L3 電源平面、L4 訊號）
  與天線禁布區的設計前提**都是 4 層**
- 選 2 要重做 153 條內層走線，工作量遠大於重建層堆疊
- 選 3 等於放棄一個已寫進決策紀錄的電源／RF 分層設計，之後 G4 機構與 G5 製造都要跟著改

## 五、選 1 的話，誰來做、怎麼做

PM 只能用 API（`setTheNumberOfCopperLayers` 回 true 但層堆疊沒重建，API 這條路走不通）。
**需要在 EasyEDA GUI 裡手動重建層堆疊。**

- 這是 design 檔的改動，依規則由 pcb 角色（`ms7a37-product`）執行，不是 PM 代做
- 但必須先由老闆決定「誰在 GUI 裡點」——因為 PM 沒有 EasyEDA MCP，
  `orgarch-product` 走 MCP 也會被 easyeda-guard 擋（見 `e410958` 的待裁示文件）
- 重建後**必須重跑一次 DRC**（用 4 層規則組），因為現在的 0 錯誤不涵蓋內層間隙

## 六、相關檔案

- 第 3 棒 JSON 證據（已落盤、已驗證無佔位字）：
  `projects/barcode-scanner-ms7a37/03_pcb/drafts/pcb_drc_v0.1_20261225.json`
- 第 3 棒日誌（含完整幾何量測與規則組切換的四種失敗參數形狀）：
  `logs/queue/gate-barcode-scanner-ms7a37-g3/10_G3-work-9.log`
- 04:43 那棒日誌（把 DRC 從 3 個錯誤修到 0 的過程）：
  `logs/queue/gate-barcode-scanner-ms7a37-g3/09_G3-work-8.log`
- G3 計畫（已寫入上述現況與裁示選項）：
  `projects/barcode-scanner-ms7a37/logs/dispatch/queue_gate-barcode-scanner-ms7a37-g3_G3_plan.md`

## 七、目前這輪的失敗狀態（要說明清楚）

08:31 那輪第 3 棒**失敗**，不是因為 DRC 或佈線失敗：

- 第 1 次嘗試：模型把工具呼叫寫成文字（沒有實際執行）→ 佇列自動重跑一次
- 第 2 次嘗試：正常跑完，但**工具呼叫次數用完（150 turns）**，
  在寫出 `pcb_s3_routing_drc_v0.1_20261225.md` 之前就結束了
- 已經落盤的 `pcb_drc_v0.1_20261225.json`（6,272 bytes）是**完整且真實**的，
  含 ratlines／status／parity／checkDetailed／規則組切換嘗試／實體層堆疊／幾何量測七段原始輸出
- **缺的只有那份 .md 判讀報告**

→ 下一輪第 3 棒只需要**寫出那份 .md**（內容全部有了，不用再量），
   外加處理裁示後的層堆疊問題。
