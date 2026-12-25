# G3 第 3/4 棒：佈線與 DRC（含 D-021 內層銅箔鋪設）

- 對應關卡：**G3**（PCB Layout、DRC、RF／Power 審查）本棒為第 3/4 棒（佈線與 DRC）
- 版本：v0.1
- 日期：2026-12-25
- 撰寫角色：ms7a37-product（pcb-agent 職能）
- 專案：barcode-scanner-ms7a37
- EasyEDA 專案：`/home/alex_chiang/Documents/EasyEDA-Pro/projects/barcode-scanner-ms7a37-g2-draft`
- PCB 文件 UUID：`780a73dc2883f659`；session：`bca739a5-d0cc-44d1-9f58-f062f46ac297`（origin=user，未關閉）
- 配套證據檔：`03_pcb/drafts/pcb_drc_v0.1_20261225.json`
- **本文件為草稿，非正式版；本關未批准前不可輸出正式 Gerber。**
- 本棒不含 RF／Power 結論（屬 G3 第 4 棒）。

---

## 1. 本棒做了什麼

1. 讀回開工現況：`pcb_setup.py status` 顯示 tracks 608／vias 57／nets 37、規則組已是 `JLCPCB Capability(Multiple Layers Board)`；`pcb_Document.getRatlines()` 回 `total=0` → **剩餘飛線 0 條**，依指示未重跑整輪自動佈線。
2. DRC 實測：`eda.pcb_Drc.check(true,true,true)` 回 `[]`，`checkDetailed()` 回 `state=passed／totalCount=0／violations=[]`。
3. **D-021 內層銅箔鋪設（本棒主要工作）**：建立 2 個 copper pour 並重算 poured 區域，綁定 GND／SYS_3V3 網路。
4. 鋪銅後再次 DRC（仍 0 錯誤）＋天線禁布區覆蓋複驗＋各層幾何間隙自算量測。
5. 存檔（`pcb_Document.save()` 回 true，PCB1.epcb2 已含 POUR／POURED 記錄）。

本棒**未**改動：擺件分區、原理圖接線、板框、實體層堆疊、規則組。

---

## 2. 佈線狀態

| 項目 | 實測值 | 來源 |
|---|---|---|
| 剩餘飛線 | **0**（`getRatlines()` → `{"items":[],"hasMore":false,"total":0}`） | MCP invoke |
| 走線總數 | 608（Top 450／Bottom 5／Inner1 91／Inner2 62） | `status` + 分層讀回 |
| 過孔 | 57（最小直徑 24 mil） | `status` + 讀回 |
| 元件 | 45 | `status` |
| 網路 | 37 | `status` |
| 自動佈線 | 本棒**未執行**（開工即 ratlines=0，符合「≤5 條不重跑」指示） | — |

佈線分層用銅（各層 track 條數與代表網路）：Top 450、Inner1 91、Inner2 62、Bottom 5。走線在 4 層間分散，與 D-021 的分層意圖一致（Top 承載元件／天線端、內層承載訊號與平面回流、Bottom 少量訊號）。

---

## 3. 實體層堆疊與規則組（D-021 落實狀況）

**D-021 的 4 層已落實**（老闆 2026-12-25 12:18 GUI 操作後，本棒讀回確認）。

`pcb_Layer.getStackup()` 實測層序列：

| 順序 | layerId | 名稱 | 類型 | 材質 | 厚度 | 介電係數 |
|---|---|---|---|---|---|---|
| 1 | 1 | Top Layer | copper (TOP) | Outer layer thickness 1oz | 1.37795 mil | — |
| 2 | 361 | 介电1 | dielectric (SUBSTRATE) | 7628 RC49% 8.6mil | 8.28346 mil | 4.4 |
| 3 | 15 | Inner1 | copper (SIGNAL) | Inner layer thickness | 0.59843 mil | — |
| 4 | 362 | Dielectric2 | dielectric (SUBSTRATE) | 1.1mm H/HOZ Copper | 41.92913 mil | 4.43 |
| 5 | 16 | Inner2 | copper (SIGNAL) | Inner layer thickness | 0.59843 mil | — |
| 6 | 363 | Dielectric3 | dielectric (SUBSTRATE) | 7628 RC49% 8.6mil | 8.28346 mil | 4.4 |
| 7 | 2 | Bottom Layer | copper (BOTTOM) | Outer layer thickness 1oz | 1.37795 mil | — |

- 銅層數：**4**（Top／Inner1／Inner2／Bottom）；介質數：**3**
- 總厚：62.44881 mil = **1.5862 mm**（D-021 目標 1.6 mm，誤差 −0.0138 mm，在 ±10% 內）
- 外層銅厚 1.37795 mil（1 oz）、內層銅厚 0.59843 mil → **符合 D-021「1 oz、無盲埋孔」**
- 規則組：`pcb_Drc.getCurrentRuleConfigurationName()` = **`JLCPCB Capability(Multiple Layers Board)`**（已非 Two Layers Board）；`pcb_setup.py status` 的 `rules` 欄亦為同一值
- 可用規則組清單（讀回）：Two Layers Board／Single Layer Board／**Multiple Layers Board（現行）**／High Frequency Board／Aluminum Substrate Board／Copper Substrate Board

> 結論：**D-021 的 4 層要求已成立，DRC 是在 4 層規則組下跑的，內層走線間隙確實被檢查過**（2 層規則組不會檢查內層間隙）。前一棒（08:52）記錄的「4 層未落實」問題已解除。

---

## 4. Copper pour（覆銅）實測

`pcb_PrimitivePour.getAll()` → **pour_count = 2**；`pcb_PrimitivePoured.getAll()` → **poured_count = 2**；`pcb_PrimitiveFill.getAll()` → 0。

| pour id | layer | 層名 | 綁定 net | pour 名稱 | 填法 | 優先序 | poured fill 數 | poured bbox (mm) |
|---|---|---|---|---|---|---|---|---|
| `135c1673ce8386c3` | 15 | Inner1 | **GND** | GND_PLANE_L2 | solid | 1 | 18 | [0.497, −0.003, 49.403, 68.503] |
| `c486b1997fe54eeb` | 16 | Inner2 | **SYS_3V3** | PWR_PLANE_L3 | solid | 1 | 9 | [0.497, −0.003, 49.403, 68.503] |

- 兩者多邊形皆為板框內縮 0.5 mm 之矩形（EasyEDA 來源 `["R",19.685,2696.8504,1925.1969,2696.8504,0,0]`），覆蓋板框 49.9 × 69.0 mm 之內部。
- 鋪設後以 `eda.pcb_PrimitivePour.rebuildAllCopperRegions()` 重算，回傳 2 個 poured 區域（與 pour 數一致）。
- 對應 D-021：**L2＝Inner1＝GND 平面、L3＝Inner2＝電源平面**（電源平面目前綁 SYS_3V3，見 §7 待確認 U-1）。

### 4.1 Region（區域）數量與用途

`pcb_PrimitiveRegion.getAll()` → **region_count = 1**：

| region id | layer | 用途 | ruleType | 意義 | bbox (mm) |
|---|---|---|---|---|---|
| `61d7ec2030617906` | 12（MULTI 機械層／全域） | **天線禁布區 ANT_KEEPOUT** | [2, 6, 5, 7] | 2=禁止元件、6=禁止填充、5=禁止走線、7=禁止覆銅 | [16.0, 48.0, 34.0, 69.0] |

該 bbox 與權威站 D-255 暫定值（X 16.0–34.0／Y 48.0–69.0 mm）相符。**板上沒有其他 region**（無禁布區、無開槽、無機械槽）。

### 4.2 天線禁布區與新鋪內層銅箔之衝突複驗（自行幾何量測，非 DRC 輸出）

方法：對兩層 poured fill 的複多邊形輪廓做點對點 probe（point-in-polygon）+ 統計落在禁布區 bbox 內的頂點數。

| 探點 (mm) | Inner1 (GND) | Inner2 (SYS_3V3) |
|---|---|---|
| 禁布區中心 (25.0, 58.5) | 未覆蓋 | 未覆蓋 |
| 禁布區下 (20.0, 50.0) | 未覆蓋 | 未覆蓋 |
| 禁布區上 (30.0, 67.0) | 未覆蓋 | 未覆蓋 |
| 禁布區邊 (16.5, 48.5) | 未覆蓋 | 未覆蓋 |
| 禁布區外 (5.0, 5.0) | 已覆蓋 | 已覆蓋 |
| 落在禁布區內的頂點數 | 0 / 264 | 0 / 75 |

→ 禁布區的 `NO_POURS` 規則對新鋪的內層銅箔**生效**，銅箔未侵入天線區。

---

## 5. DRC 判讀（逐條）

DRC 執行：`eda.pcb_Drc.check(true, true, true)`（strict＋UI＋verbose）與 `eda.pcb_Drc.checkDetailed()`，規則組為 4 層 Multiple Layers Board。

**原文摘要**：`drc: []`；`summary = {"total": 0, "by_category": {}, "clean": true}`；`checkDetailed = {"state":"passed","totalCount":0,"failedItems":0,"violations":[]}`；單次 DRC 執行耗時 3269 ms。

| # | 規則 | 涉及物件 | 處理方式 | 殘餘數量 |
|---|---|---|---|---|
| 1 | 全規則組（間隙 Clearance、連接 Connection、短路 Short-circuit、孔洞 Hole、銅箔重疊 等） | 全板 45 元件／37 網路／608 走線／57 過孔／2 覆銅 | 本次 DRC 回 0 條違規，無需逐條修正 | **0** |
| 2 | 開工前既有殘餘（前一棒 04:43 記錄，已於該棒修正） | Clearance Error（`copperThickness1oz`／Board Outline↔J3_9 SD_DET，6.9 mil vs 要求 11.8 mil）；Connection Error ×2（USB_DP 之 J4_A6↔J4_B6 未連） | 已修正（J3 內移、補 USB_DP 連線）；本棒實測 Connection／Clearance 皆 0 | **0** |
| 3 | 天線禁布區規則（region `ANT_KEEPOUT`：禁止元件／填充／走線／覆銅） | 禁布區 16.0–34.0 × 48.0–69.0 mm | 本棒新增內層覆銅後複驗，禁布區內無覆蓋、無走線、無元件侵入 | **0** |

**DRC 殘餘數量：0**（無「已接受但未修正」項目）。

### 5.1 自行幾何量測（非 DRC 引擎輸出，與 DRC 互為對照）

規則組已是 4 層，DRC 引擎本身會檢查內層間隙且回 0；下列為本棒另外自算的數值，兩者互相佐證。

方法：同層所有 track 兩兩求 2D 線段最短距離，扣除兩者線寬半徑，取不同 net 間的最小值。

| 層 | track 數 | 最小線寬 | 最小異網路線對線邊緣間距 | 最靠近的一對 |
|---|---|---|---|---|
| Top (1) | 450 | 0.224 mm | 0.1133 mm | I2C_SCL ↔ VBAT_RAW |
| Bottom (2) | 5 | 0.251 mm | 10.3696 mm | CHG_STAT ↔ GND |
| Inner1 (15) | 91 | 0.224 mm | 0.1727 mm | SYS_3V3 ↔ PANEL_MOSI |
| Inner2 (16) | 62 | 0.224 mm | 0.2664 mm | SYS_3V3 ↔ USB_DP |

過孔 57 顆，最小直徑 24 mil（約 0.61 mm）。

---

## 6. 存檔

`pcb_Document.save()` 回 `true`。`PCB1.epcb2` 內容已含本棒新增記錄：
- `{"type":"POUR","ticket":100213,"id":"135c1673ce8386c3"}` → netName GND／layerId 15／name GND_PLANE_L2／pourType SOLID
- `{"type":"POUR","ticket":100214,"id":"c486b1997fe54eeb"}` → netName SYS_3V3／layerId 16／name PWR_PLANE_L3／pourType SOLID
- `{"type":"POURED","ticket":100227,...}`、`{"type":"POURED","ticket":100228,...}` → 對應之 poured 銅面資料

**存檔檔案 mtime：待確認** —— terminal 對 EasyEDA 路徑的 `ls -l` 被 `approvals.deny` 規則 `*easyeda-pro*` 阻擋，agent 端無法取得時間戳；內容層級已驗證（POUR／POURED 記錄存在且內容正確）。

---

## 7. 未驗證與待確認事項

| 編號 | 項目 | 原因 | 影響 | 收斂關卡 | 需老闆裁示 |
|---|---|---|---|---|---|
| U-1 | L3 電源平面只綁 SYS_3V3 | VBAT／VBAT_RAW／USB_VBUS 等其他電源網路未納入；多電源分割需定義（分割縫位置、連接方式） | 電源完整性（高環路面積、去耦回路）結論會受影響 | G3-work-4（Power 審查）／G5 前 | 是（若需多電源分割方案） |
| U-2 | Inner1／Inner2 層類型為 `SIGNAL` 非 `PLANE` | 層堆疊由老闆在 GUI 建立，agent 端 API 受限無法改層類型；本棒以 copper pour 實作平面 | 對回流路徑與對外觀（overlay）之影響未評估 | G3-work-4（RF／Power） | 否（如需改為 PLANE 類型則需 GUI 操作） |
| U-3 | `pcb_setup.py drc` CLI 路徑本棒連續 3 次失敗（原文：`{"ok": false, "error": "EasyEDA 沒有回傳 JSON：invoke"}`） | 同一支 CLI 的 `status` op 正常，故判斷為 drc op 經 CLI 的回傳路徑問題，非 EasyEDA 無回應 | DRC 原文改取自 MCP invoke 的同一支 API（`eda.pcb_Drc.check(true,true,true)`），summary 欄位結構與 CLI 計算方式一致；CLI 本身是否可用待確認 | 下棒或 G5 前 | 否（需修 tools/scripts） |
| U-4 | 存檔檔案 mtime | terminal 對 EasyEDA 路徑被 `approvals.deny *easyeda-pro*` 阻擋 | 無法以時間戳佐證存檔；已以內容（POUR／POURED 記錄）驗證 | G3-work-4 或 G5 | 否 |
| U-5 | D+/D− 90 Ω 差分（skew、FS 總長 <50 mm） | 本棒未量測 | D-021 阻抗要求未驗證 | G3-work-4（RF 審查） | 否 |
| U-6 | 天線淨空、金屬遠離、VA 禁銅區與天線禁布區重疊之處置 | 屬 RF 審查範圍，本棒不寫 | — | G3-work-4 | 否 |
| U-7 | 板框仍為暫定值（49.9 × 69.0 mm，未經 G4 確認；D-027 電芯幾何未定案） | G4 未產出板框 | 若 G4 採加長方案，本板擺位／佈線／覆銅須重做 | G4 | 是（D-027） |

---

## 8. 與已確認決策之一致性

| 決策 | 關聯內容 | 判定 |
|---|---|---|
| **D-021**（4 層、1.6 mm、1 oz、無盲埋孔） | 層堆疊 4 銅層 3 介質、總厚 1.5862 mm、外層 1.37795 mil、內層 0.59843 mil、無盲埋孔；L2 GND 平面與 L3 電源平面已鋪 | **符合** |
| **D-039**（老闆 2026-12-25 裁示：選方案 1，GUI 重建 4 層實體層堆疊；D-021 維持不變） | 老闆已於 12:18 完成 GUI 操作並存檔；本棒讀回確認 4 層堆疊與 4 層規則組皆已生效 | **符合** |
| **D-018**（板載天線、不設外接天線） | 天線禁布區 region 已存在且覆銅未侵入 | 符合（淨空結論待 G3-work-4） |
| **D-025**（TPS63020 為 VSON-14-EP，屬 D-017 例外） | 走線與元件未動，與前棒一致 | 符合 |
| **D-017**（IC／連接器限手焊友善封裝） | 本棒未動元件 | 符合 |
| D-030（U3 VINA 缺旁路電容，已接受） | 電源完整性審查用；本棒不涉 | 未適用（屬 Power 審查） |
| D-029（權威網表 v0.4） | 網表與接線未動 | 符合 |
| D-027（電芯幾何未定案） | 板框仍為暫定值 | 未適用（見 U-7） |

---

## 9. 本棒不涵蓋

- 正式 Gerber／BOM／CPL（G5）、機構建模與干涉（G4）、韌體、續航實測、下單。
- RF 審查與 Power 審查結論（第 4 棒）。
- 未修改 `DECISIONS.md`、未修改 `GATES.md` 狀態／批准人／批准日期欄、未執行 `gate_approve.py`。
- 未動 `03_pcb/` 以外目錄（本次僅寫入 `03_pcb/drafts/`）。

---

## 10. 工具鏈與自我檢查紀錄

實際執行（一次一命令／一次一 invoke）：

1. `python3 .../tools/scripts/pcb_setup.py --session bca739a5-... --pcb 780a73dc2883f659 status` → `{"ok": true, "op": "status", "parts": 45, "nets": 37, "copper": [...4 層...], "tracks": 608, "vias": 57, "outline": 1, "rules": "JLCPCB Capability(Multiple Layers Board)", ...}`
2. MCP `invoke`（建立 2 個 pour + commitCommandGroup）→ `pourCount=2, committed=true`
3. MCP `invoke`（`rebuildAllCopperRegions()`）→ `rebuilt=2, pouredCount=2`；`pcb_Drc.check(true,true,true)` → `[]`
4. MCP `invoke`（`pcb_Document.save()`）→ `true`
5. `python3 .../tools/scripts/pcb_setup.py ... drc` → 連續 3 次 `{"ok": false, "error": "EasyEDA 沒有回應 JSON：invoke"}`（失敗已於 U-3 記錄，同一錯誤 2 次後即停）
6. MCP `invoke`（DRC 細節、`checkDetailed`、層堆疊、pour/region 讀回、禁布區 probe、各層幾何間隙自算）

自我檢查四項：**料號** —— 本棒未動元件，不適用；**極性** —— 本棒未動元件，不適用；**圖面** —— 本棒未輸出 PNG，本棒為量測與覆銅棒（第 4 棒統一出圖）；**修正** —— 唯一實質變更為補鋪 2 個內層覆銅，已讀回驗證（pour_count=2、poured_count=2、禁布區 0 覆蓋、DRC 仍 0）。
