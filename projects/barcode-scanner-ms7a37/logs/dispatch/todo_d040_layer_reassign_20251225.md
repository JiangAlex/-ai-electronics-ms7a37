# R-040 待辦：內層分層重新分配（D-040 裁示之執行交棒稿）

- **決策來源**：D-040（老闆本人答覆 2026-12-25）
- **落檔日期**：2026-12-25
- **收斂關卡**：**G4**（老闆指定「在 G4 裁示時處理」）
- **執行角色**：pcb（`orgarch-pcb`）負責佈線與銅箔；PM 只派工與驗收
- **本檔性質**：交棒稿＋PM 實測基線數據。**不是**交付物，不進 GATES.md 證據欄。

---

## 1. 老闆裁示原文（照抄，不加保守限縮）

> 1. 在 G4 裁示時處理
> 2.
>    - 把 Inner1 上的訊號線全部移到 Bottom 或 L1，讓 Inner1 恢復成整塊 GND。
>    - USB D+/D− 改走 L1，以 L2 GND 當參考面。
>    - Inner2 只留 SYS_3V3 鋪銅。

（1 為「在 G4 裁示時處理」＝本待辦所屬關卡；2 為分層調整內容。）

---

## 2. PM 實測基線（2026-12-25，讀回 `PCB1.epcb2` session `bca739a5-d0cc-44d1-9f58-f062f46ac297`）

### 2.1 現況各層走線量與網路分佈

| 層 | 走線數 | 網路數 | 總長 (mm) | 內容摘要 |
|---|---|---|---|---|
| **L1 Top** | 450 | 37 | 728.6 | GND 160 條／280.8 mm；SYS_3V3 47 條；VBAT 24；VBAT_RAW 24；其餘 33 網 |
| **L2 Bottom** | 5 | 2 | 43.3 | CHG_STAT 3 條／35.9 mm；GND 2 條／7.4 mm |
| **L15 Inner1** | **91** | **19** | **490.8** | SYS_3V3 19；SD_CLK 8；PANEL_RST 7；PANEL_MOSI 7；I2C_SCL 6；BOOT 5；TOUCH_INT 4；VBAT 4；I2C_SDA 4；SD_D0 4；USB_VBUS 3；PANEL_DC 3；GND 3；PANEL_CS 3；USB_CC2 3；PANEL_SCLK 2；SCAN_TRIG_ESP 2；SD_D3 2；ALRT 2 |
| **L16 Inner2** | **62** | **11** | **353.3** | SYS_3V3 12；**USB_DP 11／64.2 mm**；GND 8；**USB_DM 7／56.6 mm**；SD_CMD 6；PANEL_CS 4；PANEL_DC 4；BL_PWM 3；PANEL_SCLK 3；VBAT 2；CHG_STAT 2 |

- 全板：608 條走線、57 顆 via、45 顆元件、37 條網路、`getRatlines().total = 0`。
- 銅箔：2 個 pour（`GND_PLANE_L2`@Inner1/net GND、`PWR_PLANE_L3`@Inner2/net SYS_3V3），poured 2 個。
- 禁布區：`ANT_KEEPOUT`，layer 12（MULTI 全域），ruleType [2,6,5,7]（禁元件／禁填充／禁走線／禁覆銅），
  bbox = **X 16.0–34.0 / Y 48.0–69.0 mm**。
- 板框 bbox = **X −0.127–50.027 / Y −0.127–69.127 mm**（約 50.15 × 69.25 mm）。
- 層堆疊：4 銅層／3 介質／總厚 1.5862 mm；規則組 = `JLCPCB Capability(Multiple Layers Board)`。

### 2.2 D-040 三項動作對應之現況差距

| # | 老闆要求 | 現況 | 差距 |
|---|---|---|---|
| ① | Inner1 全部訊號移出 → Inner1 整塊 GND | Inner1 上有 **91 條走線／19 條網路**（含 SYS_3V3 19 條、USB_VBUS 3 條、VBAT 4 條等），**僅 3 條 GND** | 需搬遷 **88 條非 GND 走線**至 L1 或 L4 |
| ② | USB D+/D− 改走 L1，以 L2 GND 為參考面 | USB_DM 目前 **L16 走 5 段共 53.7 mm**、USB_DP **L16 走 8 段共 63.1 mm**；兩網在 L1 各只有零星短段（接腳處） | D+/D− 主要段須整條搬到 L1 |
| ③ | Inner2 只留 SYS_3V3 鋪銅 | Inner2 除 SYS_3V3 12 條外，還有 **USB_DP／USB_DM／GND／SD_CMD／PANEL_CS／PANEL_DC／BL_PWM／PANEL_SCLK／VBAT／CHG_STAT 共 50 條** | 需搬遷 **50 條非 SYS_3V3 走線** |

---

## 3. PM 疑慮（P1～P4）——另開待辦交回 G3／G4，不寫入 D-040

### **P1（最關鍵）**：D+/D− 目前走 L16／Inner2，且單網總長遠超 D-021 的 <50 mm

PM 實測（逐段加總 `getState_StartX/EndX/StartY/EndY` 之歐氏距離）：

| 網 | L1 長度 | L16 長度 | **單網總長** | D-021 要求 |
|---|---|---|---|---|
| USB_DP | 5.729 mm（8 段） | 64.225 mm（11 段） | **69.954 mm**（19 段） | FS 總長 <50 mm |
| USB_DM | 12.094 mm（11 段） | 56.599 mm（7 段） | **68.693 mm**（18 段） | FS 總長 <50 mm |

（數字由 `logs/verify/verify_usb_lengths.py` 對 37 段原始座標逐段加總重算，非人工估算。）

- **問題**：即使把 D+/D− 全部搬到 L1（若幾何上可行），單網總長仍為 69.954／68.693 mm，**超過 D-021 的 50 mm 上限**（分別超出 19.95／18.69 mm）。
- **成因**：D+/D− 之兩端元件離得遠——
  - `D1`（ESD 陣列）@ (22.95, 3.20) mm，pin1=USB_DM (23.60, 4.15)、pin2=USB_DP (22.30, 4.15)
  - `U1`（WROOM-1 模組本體）@ (26.40, 31.44) mm，pin13=USB_DM (17.65, 25.10)、pin14=USB_DP (17.65, 23.83)
  - 兩者**直線距離** = USB_DM **21.78 mm**、USB_DP **20.22 mm**
  - → 即使走最短直線，仍遠小於 50 mm；**超標原因是繞路，不是端點距離**
  - → 註：現況走線繞經 x≈35 / y≈55 一帶（USB 連接器側），這是搬遷到 L1 後可重新规划的空間
- **待解**：D-021 之「FS 總長 <50 mm」若以「走線實長」計，本板現況即不符；若以「FS 到達距離（electrical length）」計，則須在 L1 以 L2 GND 參考面重新計算實長並記錄。
- **交回**：G4 裁示時一併確認「FS 總長 <50 mm」之**計算基準**（走線實長 vs 到達距離），並依基準重新量測 D+/D−。

### **P2**：USB D+/D− 搬到 L1 與天線禁布區之關係

- `ANT_KEEPOUT` bbox = X 16.0–34.0 / Y 48.0–69.0 mm。
- D+/D− 之兩個端點（U1 pin13/14 @ y≈23.8–25.1；D1 pin1/2 @ y≈4.15）**皆在禁布區之外**（y < 48），
  直接路徑不進禁布區。→ **P2 初步無衝突**，但搬遷後之實際走線仍須逐段複驗禁布區覆蓋情形。
- ⚠ 另註：D+/D− 走線若往 y 方向延伸超過 48 mm 進入禁布區，會違反 NO_WIRES 規則。

### **P3**：L4（Bottom）目前近乎空白，往 L4 搬遷的空間與散熱考量

- Bottom 僅 5 條走線（CHG_STAT 3 條／35.9 mm、GND 2 條／7.4 mm），空閒面積大。
- 但 L4 承接 Inner1 的 88 條走線後，L4 會從「近乎空白」變成主要訊號層，
  **D-021 之 L4＝訊號層分工會被貫徹，但散熱路徑變差**（原本 D-021 未指定 L4 用途細節）。
- 待解：搬遷後 L4 之電流路徑（尤其大電流 VBAT／USB_VBUS 路徑）是否有散熱或壓降顧慮。
  交回 G4（若 G4 有熱相關判斷）或 G3 RF/Power 審閱。

### **P4**：Inner2 只留 SYS_3V3 鋪銅後，VBAT／VBAT_RAW／USB_VBUS 之回流路徑

- Inner2 目前綁 SYS_3V3 平面，其餘電源網（VBAT／VBAT_RAW／USB_VBUS）走線在 L1／L15／L16。
- 依 D-040 ③，Inner2 不納入這些網 → 這些電源之回流需走 L1 或 L4（與訊號共層）。
- 待解：多電源（L1 之 VBAT／VBAT_RAW／USB_VBUS 與 L3 之 SYS_3V3）在 4 層板上之
  分層與回流策略，交回 G4。

---

## 4. 執行方式（PM 派工時的規格要求）

**負責角色**：`orgarch-pcb`（PCB Layout）。**PM 不代做專業產物之實作。**

### 4.1 順序（不可顛倒）

```
1. 先刪除／搬遷 Inner1（L15）上之 88 條非 GND 走線 → 移到 L1 或 L4
2. 再刪除／搬遷 Inner2（L16）上之 50 條非 SYS_3V3 走線 → 移到 L1 或 L4
3. USB D+/D− 整條改走 L1（D1 ↔ U1 之間全程 L1，不經 L2/L3）
4. 刪除舊的 PWR_PLANE_L3（SYS_3V3）與 GND_PLANE_L2 之 pour，重建：
   - Inner1（L15）：GND 平面，覆蓋板框內縮 0.5 mm，扣掉天線禁布區
   - Inner2（L16）：SYS_3V3 平面，同上
5. rebuildAllCopperRegions()，讀回 poured 區域
6. 重跑 4 層規則組下 DRC（必須 0 錯誤）
7. 重跑 getRatlines()（必須 0）
8. 重跑 parity（parts 45／45、nets 37／37）
9. 量測並寫交付物
```

### 4.2 必交付量測值（缺一項即判 fail）

| 欄位 | 內容 |
|---|---|
| `raw_stdout_physical_stackup` | 4 銅層 3 介質、totalThickness_mm、rule_set |
| `raw_stdout_copper_pour` | pour_count / poured_count / 各 pour 之 net 與 layer / rebuild 回值 |
| `raw_stdout_status` | parts 45、nets 37、tracks、vias、**rules** |
| `raw_stdout_geometry_measurements` | **各層 trackCountByLayer**（Inner1 必須只剩 GND 相關） |
| `raw_stdout_usb_diff` | **D+/D− 之逐層長度與單網總長、skew**（供 D-021 之 90 Ω／<50 mm 判讀） |
| `raw_stdout`（DRC） | 4 層規則組下 total=0、clean=true |
| ratlines | total=0 |

### 4.3 交付物

- `projects/barcode-scanner-ms7a37/03_pcb/drafts/pcb_drc_v0.2_<YYYYMMDD>.json`
- `projects/barcode-scanner-ms7a37/03_pcb/drafts/pcb_s4_layer_reassign_v0.1_<YYYYMMDD>.md`
  （含搬遷前後對照表、各網之新層別、DRC/入線/銅箔實測值、未解事項）

### 4.4 禁布區覆銅侵入（U-22，2026-12-25 老闆指定與本待辦同批處理）

老闆於 2026-12-25 的退回指示（`logs/dispatch/redo_g3_step4_keepout_pour_20261225.md` §4）
指定：G3 只如實揭露、收斂於 G4。**此步驟與 §4.1 的內層重分配同批執行。**

現況基線（PM 實測，來源 `03_pcb/drafts/pcb_drc_v0.1_20261225.json` →
`raw_stdout_copper_pour.antenna_keepout_pour_check`）：禁布區
`ANT_KEEPOUT`（X 16.0–34.0／Y 48.0–69.0 mm）內，Inner1(GND) 覆蓋 **0 mm²**；
**Inner2(SYS_3V3) 覆蓋約 16.06 mm²**（257／6048 網格，bbox X 29.88–33.88／
Y 48.13–54.88 mm，ARC 以弦近似之**估算值**）。DRC 引擎於 4 層規則組回 0 錯誤、
未報禁布區覆銅 → **NO_POURS 對內層覆銅可能未生效**（未確認）。

執行順序（不可顛倒）：

```
1. 在 Inner2（L16）**重鋪覆銅**（rebuild poured region），再用同一網格法重量
   禁布區覆蓋面積（網格 6048 點、ARC 以弦近似）。
2. 重量結果 = 0  → 原因是舊 fill 未更新；記錄後此項結案（仍須在交付物寫明
   「重鋪後為 0」與量測時間，不可只寫「無覆蓋」）。
3. 重量結果 > 0 → NO_POURS 對內層未生效：於 Inner2 另設禁布區（keep-out），
   或對 SYS_3V3 覆銅設挖空（cutout），再重量、再重跑 DRC。
4. 與 §4.1 同批完成後，重跑 parity（須仍為 45／45、37／37）。
```

**報告與量測要求**：交付物必須載明「重鋪前 16.06 mm² → 重鋪後 X mm²」的
對照、X 是 0 還是大於 0、以及採了哪一種處置（舊 fill／另設禁布區／覆銅挖空）。
**不得只寫「0 頂點」或引用 DRC 0 錯誤**——多邊形邊可斜切過禁布區角落而所有
頂點都在區外，此法無法偵測該類侵入（同一份專案量測已示範此失效模式）。

### 4.5 禁止事項

- 不得修改層堆疊（D-039 已完成並驗收；`savePhysicalStackingConfiguration` 回 false，本就不可行）。
- 不得改動元件擺位（除非某元件因走線無法收斂而必須移位；須在交付物記錄原／新座標）。
- 不得改動原理圖接線、不得改網路名稱。
- 不得為了讓 DRC 過而製造錯誤或任意加寬／減細走線（寬度須維持 D-021 之 1 oz 對應值）。
- 不得刪除 `ANT_KEEPOUT` 區域。
- 不得修改 `DECISIONS.md`、`GATES.md`。

---

## 5. 與既有決策之關係（不衝突，供查核）

- **D-021**（4 層、L1 元件／天線、L2 GND、L3 電源、L4 訊號、1.6 mm、1 oz、D+/D− 90 Ω 差分 skew<5 mil、FS 總長 <50 mm）：**維持不變**，D-040 落實其分層分工。P1 為 D-021 之 FS 總長基準待確認，非推翻 D-021。
- **D-039**（4 層實體層堆疊已建成）：**維持不變**，D-040 只重新分配各層用途。
- **D-023**（樣機階段容許手焊／改板）：支持本次改板重佈線之成本承擔。

---

## 6. 交接給老闆的問題（G4 裁示時一併處理）

1. **P1**：D-021 之「FS 總長 <50 mm」以「走線實長」還是「FS 到達距離」計？（實測現況 68.1／65.4 mm）
2. **P3**：Inner1／Inner2 走線搬到 L4 後，L4 之散熱與大電流路徑是否有額外要求？
3. **P4**：VBAT／VBAT_RAW／USB_VBUS 不納入 L3 電源平面後，其回流路徑是否接受與訊號共層？
