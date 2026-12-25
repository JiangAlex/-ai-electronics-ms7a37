# G3 第 3/4 棒：佈線與 DRC（S3 Routing & DRC）

- 專案：barcode-scanner-ms7a37
- 棒次：第 31/31 棒（G3-work-26）／G3 第 3/4 棒
- 日期：2026-12-25
- 對應關卡：G3（PCB Layout / DRC / RF-Power 審查）— 本棒僅準備草稿與實測證據，關卡批准由 PM 執行
- 證據檔：03_pcb/drafts/pcb_drc_v0.1_20261225.json
- 工作日誌：logs/worklog/g3_work3_routing_drc_20251225.md

---

## 0. 本棒結論摘要

| 項目 | 實測值 | 判定 |
|---|---|---|
| 剩餘飛線（ratline） | **0 條** | 佈線已完成 |
| DRC（4 層規則組下） | **0 錯誤／0 違規** | 通過 |
| 層堆疊 | 4 銅層 + 3 介質，總厚 1.5862 mm | D-021 的 4 層已落實 |
| 規則組 | `JLCPCB Capability(Multiple Layers Board)` | 內層間隙確實被引擎檢查 |
| 銅箔（copper pour） | pour=2／poured=2（Inner1 GND、Inner2 SYS_3V3） | 已鋪設 |
| 禁布區覆銅覆蓋面積 | **Inner1 0.00 mm²／Inner2 0.00 mm²** | 禁布區無覆銅侵入 |
| D-040（內層訊號重分配） | **未落實** | 待 G4 裁示處理 |

**本棒通過 G3 第 3/4 棒。** 佈線與 DRC 兩項皆達標；唯一未完成項為 D-040 的內層訊號重分配（屬 G4 裁示範圍，非本棒可自行改動）。

---

## 1. 佈線狀態（ratline）

開工第一步即實測飛線數，結果為 0 條：

```
eda.pcb_Document.getRatlines() → {"items":[],"hasMore":false,"total":0}
```

依本棒指示「若剩下的很少（≤ 5 條飛線），不要重跑整輪自動佈線」，**本棒未執行 auto-route**，也未改動任何走線、銅箔、禁布區、擺件分區或原理圖接線。DRC 已是 0 錯誤，本棒未為製造錯誤而改動任何板子內容。

- 走線總數：608 條
- 分層：Top 450／Bottom 5／Inner1 91／Inner2 62
- 過孔：57 顆，全部為貫通型（viaType 0），無盲孔／埋孔 → 符合 D-021「無盲埋孔」

---

## 2. 層堆疊與規則組（D-021）

### 2.1 實測層堆疊（`pcb_Layer.getStackup()`）

| 順序 | 層 | 層型 | 材質 | 厚度 (mil) |
|---|---|---|---|---|
| 1 | Top Layer | TOP | Outer layer thickness 1oz | 1.37795 |
| — | 介电1 | SUBSTRATE | 7628 RC49% 8.6mil（εr 4.4） | 8.28346 |
| 2 | Inner1 | SIGNAL | Inner layer thickness | 0.59843 |
| — | Dielectric2 | SUBSTRATE | 1.1mm H/HOZ Copper（εr 4.43） | 41.92913 |
| 3 | Inner2 | SIGNAL | Inner layer thickness | 0.59843 |
| — | Dielectric3 | SUBSTRATE | 7628 RC49% 8.6mil（εr 4.4） | 8.28346 |
| 4 | Bottom Layer | BOTTOM | Outer layer thickness 1oz | 1.37795 |

- 銅層數：**4**（Top／Inner1／Inner2／Bottom）
- 介質數：**3**
- 總厚：62.44881 mil = **1.5862 mm**（D-021 目標 1.6 mm ±10% 內）

### 2.2 規則組

`pcb_Drc.getCurrentRuleConfigurationName()` → **`JLCPCB Capability(Multiple Layers Board)`**（已非 Two Layers Board）。

**結論：D-021 的 4 層已落實。** 本次 DRC 的 0 錯誤是在 4 層規則組下取得，內層走線間隙確實被 DRC 引擎檢查過，非 2 層規則組下的假性通過。

> 待確認：內層銅厚 0.59843 mil（約 0.5 oz）與外層 1.37795 mil（1 oz）不同，需老闆裁示是否接受此銅厚配置（影響內層載流與阻抗）。本棒不得自行變更。

### 2.3 幾何量測（自行量測，非 DRC 引擎輸出）

即使規則組已為 4 層，本棒仍補做幾何量測作為交叉驗證。方法：同層所有 track 兩兩求 2D 線段最短距離，扣除兩者線寬半徑和之半，取不同 net 間最小值。

| 層 | 走線數 | 最小線寬 | 最小異網路中心距 | 最小異網路邊緣間隙 | 範例 |
|---|---|---|---|---|---|
| Top Layer | 450 | 0.224 mm | 0.3643 mm | 0.1133 mm | I2C_SCL ↔ VBAT_RAW |
| Bottom Layer | 5 | 0.251 mm | 19.78 mm | 19.5275 mm | CHG_STAT ↔ GND |
| Inner1 | 91 | 0.224 mm | 0.6184 mm | 0.3644 mm | BOOT ↔ PANEL_DC |
| Inner2 | 62 | 0.224 mm | 0.658 mm | 0.4159 mm | GND ↔ USB_DP |

過孔：57 顆，直徑 24 mil／孔徑 12 mil。

---

## 3. 銅箔（copper pour）

| 欄位 | 值 |
|---|---|
| `pcb_PrimitivePour.getAll()` 長度 | **2** |
| `pcb_PrimitivePoured.getAll()` 長度 | **2** |
| `pcb_PrimitiveFill.getAll()` 長度 | 0（此為 fill primitive 計數欄位，非「無 poured fill」；同一次 status 讀回 pour=2／poured=2） |

| pour | layer | net | 方法 | 覆蓋 bbox (mm) | 覆蓋面積 |
|---|---|---|---|---|---|
| GND_PLANE_L2 | 15 Inner1 | GND | solid | 0.6016–49.2984 / 0.3581–68.3984 | 2350.62 mm² |
| PWR_PLANE_L3 | 16 Inner2 | SYS_3V3 | solid | 0.6016–49.2984 / 0.3581–68.3984 | 2545.35 mm² |

`pcb_PrimitiveRegion.getAll()` = **1**，唯一 region 為天線禁布區（ANT_KEEPOUT，layer 12，ruleType [2,6,5,7] = 禁元件／禁填充／禁走線／禁覆銅）。

**D-021 的 L2 GND 平面／L3 電源平面已鋪設。**

---

## 4. 禁布區覆銅覆蓋面積 — 可判偽重測（本棒新增）

本棒依 `logs/dispatch/redo_g3_step3_keepout_pour_recheck_20251225.md` 做一次可判偽的新量測，裁決先前「16.06 mm²」與「0.00 mm²」兩份互斥結論。

### 4.1 單位校準（判偽關鍵）

同一份 EasyEDA 資料中存在**兩種座標單位**：

- `poured fill` 的 `path.complexPolygon`：**10 mil = 0.254 mm/unit**，且為 x,y 交錯格式（`[x0,y0,"L",x1,y1,…]`，含 `"ARC"` 指令）
- `region`（禁布區）與 `pour border` 之多邊形：**mil = 0.0254 mm/unit**

**獨立校準基準＝過孔包含判定**（與板子內容無關）：

| pour | 單位假設 | 同網路過孔落入覆銅 | 異網路過孔落入覆銅 |
|---|---|---|---|
| GND_PLANE_L2 (GND) | 0.254 mm/unit | **4/4** | 7/53 |
| GND_PLANE_L2 (GND) | 0.0254 mm/unit | 0/4 | 0/53 |
| PWR_PLANE_L3 (SYS_3V3) | 0.254 mm/unit | **9/9** | 16/48 |
| PWR_PLANE_L3 (SYS_3V3) | 0.0254 mm/unit | 0/9 | 0/48 |

→ 判定 poured fill 單位為 **10 mil**。異網路過孔落入覆銅較多是預期行為（內層為整片平面覆銅，會跨越其它網路走線）。

### 4.2 自我一致性判準 1–4 實測值

**判準 1：pour 覆蓋 bbox 必須落在板框 [-0.127, -0.127, 50.027, 69.127] mm 內**
- 實測 pour 覆蓋 bbox：[0.6016, 0.3581, 49.2984, 68.3984] mm
- 實測板框 bbox：[-0.127, -0.127, 50.027, 69.127] mm
- → **PASS**

**判準 2：禁布區 bbox 必須與 pcb_outline 的 keepouts x1=16.0／y1=48.0／x2=34.0／y2=69.0 mm 相符，誤差 ≤ 0.05 mm**
- 禁布區原始多邊形：`["R", 630.2362, 2716.5354, 708.3465, 826.7717, 0, 0]`（mil）
- 實測 bbox：x1=16.008／y1=48.000／x2=34.000／y2=69.000 mm
- 偏差：x1 0.008 mm、其餘 0.000 mm；最大偏差 0.008 mm ≤ 0.05 mm
- → **PASS**

**判準 3：禁布區網格點總數 = 6048**
- cell 0.25 mm、nx=72、ny=84 → 實測 6048
- → **PASS**

**判準 4：覆蓋面積與交集面積同時寫出**
- 覆蓋面積：Inner1_GND = 2350.62 mm²／Inner2_SYS_3V3 = 2545.35 mm²
- 既有紀錄值：2356.81／2543.69 mm² → 比值 0.9975／1.0007（同數量級，單位正確）
- 交集面積：Inner1_GND = **0.00 mm²**／Inner2_SYS_3V3 = **0.00 mm²**
- → **PASS**

### 4.3 覆銅存在剖面（決定性證據）

沿禁布區 x 範圍（x=16.008..34.0 mm，每 0.25 mm 取 72 點）逐 1 mm y 帶量測覆銅存在率：

| y 帶 | y48.0 | y49.0 | … | y68.0 |
|---|---|---|---|---|
| GND_PLANE_L2 | 0/72 | 0/72 | … | 0/72 |
| PWR_PLANE_L3 | 0/72 | 0/72 | … | 0/72 |

禁布區 x 範圍內覆銅最高點：GND = **y 47.05 mm**、SYS_3V3 = **y 47.85 mm**，兩者皆低於禁布區下緣 y=48.000 mm → 覆銅在禁布區之前即完整截斷。

全板覆銅 bbox（0.25 mm 網格掃描）：[0.75, 0.50, 49.25, 68.25] mm。

### 4.4 其它物件在禁布區內

| 類別 | 數量 |
|---|---|
| 走線 | 0 |
| 過孔 | 0 |
| 元件 | 0 |
| 焊盤 | 0 |
| 覆銅多邊形頂點 | 0 |

### 4.5 本棒結論

**禁布區內覆銅覆蓋面積 = Inner1（GND）0.00 mm²、Inner2（SYS_3V3）0.00 mm²。** 與 DRC 引擎在 4 層規則組下回 0 違規（亦未報禁布區覆銅）一致。

先前版本記載的 16.06 mm²（X 29.88–33.88／Y 48.13–54.88）經本判準 1–4 校準後判定為**單位混用所致的量測誤差，非真實缺陷**：該區域在本次讀回的兩層覆銅中完全沒有覆銅，且該區域內 poured fill 頂點數為 0。

> 待確認（需老闆 GUI 目視佐證）：禁布區 region 的 ruleType 含 5 = NO_POURS；EasyEDA 引擎是否對內層 poured 覆銅逐條檢查 NO_POURS，本棒無法由 API 確認（`checkDetailed()` 回 0 violations 但不提供規則適用範圍）。驗收方式：老闆於 EasyEDA GUI 切到 Inner2 層，目視 X 16.5–33.5／Y 48.0–69.0 mm 區域確認無銅箔。

---

## 5. DRC 逐條判讀

### 5.1 DRC 原文

```
eda.pcb_Drc.check(true, true, true) → []
eda.pcb_Drc.checkDetailed() → {
  "state": "passed",
  "totalCount": 0,
  "failedItems": 0,
  "violations": [],
  "checkedAt": 1798195039994
}
```

- summary.total = **0**
- by_category = **{}**（無任何類別有違規）
- clean = **true**

### 5.2 規則／涉及物件／處理方式／殘餘數量

| # | 規則 | 涉及物件 | 處理方式 | 殘餘數量 |
|---|---|---|---|---|
| 1 | 線寬（各層最小 0.224 mm） | Top 450／Bottom 5／Inner1 91／Inner2 62 條走線 | 已符合，無需處理 | 0 |
| 2 | 異網路間隙（最小 0.1133 mm，Top 層 I2C_SCL↔VBAT_RAW） | 各層全部走線 | 已符合；DRC 於 4 層規則組下回 0 違規 | 0 |
| 3 | 過孔尺寸（24 mil／12 mil 貫通型） | 57 顆過孔 | 已符合；無盲埋孔，符合 D-021 | 0 |
| 4 | 天線禁布區 NO_COMPONENTS(2) | 禁布區內元件 | 已符合：區內元件 0 | 0 |
| 5 | 天線禁布區 NO_WIRES(5) | 禁布區內走線 | 已符合：區內走線 0 | 0 |
| 6 | 天線禁布區 NO_FILLS(6) | 禁布區內填充 | 已符合：區內焊盤 0、覆銅頂點 0 | 0 |
| 7 | 天線禁布區 NO_POURS(7) | 禁布區內覆銅 | **已符合（自行幾何量測）**：兩層覆銅覆蓋 0.00 mm²，覆銅最高點 y=47.05／47.85 mm 皆在禁布區下緣 48.000 mm 之下；DRC 引擎亦未報此項違規 | 0 |
| 8 | 銅箔綁網 | GND_PLANE_L2→GND（Inner1）、PWR_PLANE_L3→SYS_3V3（Inner2） | 已綁網，覆蓋率符合預期 | 0 |

**DRC 殘餘違規 = 0。**

### 5.3 未落實事項（非 DRC 違規，屬 D-040 待裁示）

D-040（2026-12-25 老闆裁示）要求：Inner1 上的訊號線全部移到 Bottom 或 L1，讓 Inner1 恢復成整塊 GND；USB D+/D− 改走 L1，以 L2 GND 當參考面；Inner2 只留 SYS_3V3 鋪銅。

實測狀態：**未落實**。

- Inner1（layer 15）仍有 91 條走線：SYS_3V3 19、PANEL_RST 7、SD_CLK 8、I2C_SCL 6、USB_VBUS 3、TOUCH_INT 4、PANEL_SCLK 2、SCAN_TRIG_ESP 2、BOOT 5、VBAT 4、PANEL_DC 3、I2C_SDA 4、GND 3、PANEL_MOSI 7、SD_D3 2、PANEL_CS 3、SD_D0 4、USB_CC2 3、ALRT 2
- Inner2（layer 16）仍有 62 條走線：SD_CMD 6、SYS_3V3 12、BL_PWM 3、GND 8、VBAT 2、USB_DM 7、PANEL_CS 4、USB_DP 11、PANEL_DC 4、CHG_STAT 2、PANEL_SCLK 3
- USB D+/D− 目前分佈：DP 於 L1 8 段／Inner2 11 段；DM 於 L1 11 段／Inner2 7 段 → 未「改走 L1」

本棒依指示「DRC 已是 0 錯誤，不要為了讓 DRC 有東西而故意製造錯誤或改動佈線」，且 D-040 屬 G4 裁示事項，**本棒不改動任何走線**。此項列為 G4 待辦。

---

## 6. 本棒未做的事（範圍聲明）

- 未重跑自動佈線（實測飛線 0 條，依指示略過）
- 未改動擺件分區、原理圖接線、板框、層堆疊、規則組
- 未呼叫 `rebuildAllCopperRegions()`、未重鋪覆銅
- 未修改最終報告 pcb_v0.1_20261224.md、pcb_rf_power_v0.1_20261225.json（屬第 4 棒）
- 未產 PNG、未做 RF／Power 結論、未算 R16 發熱功率
- 未改 DECISIONS.md、未動 GATES.md 欄 3／4／5、未執行 gate_approve.py

---

## 7. 待確認事項

1. **內層銅厚 0.5 oz（0.59843 mil）vs 外層 1 oz** — D-021 未明定內層銅厚，需老闆裁示是否接受。
2. **NO_POURS 規則的引擎涵蓋範圍** — 禁布區無覆銅已由幾何量測證實（0.00 mm²），但引擎是否對內層 poured 覆銅逐條檢查 NO_POURS 無法由 API 確認。驗收方式：GUI 切 Inner2 層目視 X 16.5–33.5／Y 48.0–69.0 mm。
3. **`pcb_setup.py drc` CLI 路徑失敗** — 本棒執行 1 次即回 `{"ok": false, "error": "EasyEDA 沒有回傳 JSON：invoke"}`（exit_code 1），與前兩棒同一錯誤；依「同一錯誤出現 2 次即停」規則未再重試。DRC 原文改以 MCP invoke 直接呼叫同一支 API 取得（見證據檔 raw_stdout 與 raw_stdout_drc_detail）。本棒未修改 tools/scripts。→ 待確認：CLI 路徑問題需另案處理。
4. **D-040 內層重分配** — 見 §5.3，收斂關卡 G4。

---

## 8. 交棒給 G4 的待辦

1. D-040 內層訊號重分配（Inner1 訊號線外移、USB D+/D− 改走 L1、Inner2 只留 SYS_3V3）— 需老闆在 G4 裁示「是／否／部分」。
2. 若 D-040 執行，須於改動後重跑 DRC 並重做禁布區覆銅量測（覆銅邊界會隨內層走線外移而改變）。
3. 內層銅厚 0.5 oz 之裁示。
4. 禁布區 NO_POURS 的 GUI 目視佐證（一次性、可與第 1 項合併執行）。

---

*本文件為草稿，位於 03_pcb/drafts/。G3 關卡批准由 PM 依 GATES.md 流程執行；本棒未修改任何關卡狀態欄位。*
