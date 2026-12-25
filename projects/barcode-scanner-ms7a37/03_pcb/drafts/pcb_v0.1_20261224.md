# G3 PCB Layout 草稿報告：barcode-scanner-ms7a37

## 0. 文件資訊

| 欄位 | 內容 |
|---|---|
| 對應關卡 | **G3**（PCB Layout、DRC、RF／Power 審查）；本文件為 G3 關卡之整合報告（工作分解第 4/4 棒：RF／Power 審查及最終報告） |
| 版本 | v0.1 |
| 文件日期 | 2026-12-25 |
| 撰寫角色 | ms7a37-product（pcb-agent 職能） |
| 專案 | barcode-scanner-ms7a37 |
| 前置關卡 | **G2 已批准**（PM ms7a37-pm，2026-12-24）。證據：`02_schematic/drafts/schematic_v0.1_20261223.md`、`02_schematic/drafts/g2_readback_all_pins_v0.2_20261223.md`、`02_schematic/drafts/design_netlist_g2_v0.4_20261224.json`、`reviews/gate_review_G2_v0.3_20261224.md` |
| 聲明 | **本文件為草稿，非正式版；G3 未經老闆批准前不可輸出正式 Gerber。** 本次交付未輸出任何 Gerber／BOM／CPL，亦未執行 `gate_approve.py`、未改 `GATES.md` 狀態／批准人／批准日期欄、未改 `DECISIONS.md`。 |
| 配套證據檔 | `03_pcb/drafts/pcb_parity_v0.1_20261224.json`（第 1 棒 parity）、`03_pcb/drafts/pcb_outline_v0.1_20261224.json`（板框 spec ＋ outline 原文）、`03_pcb/drafts/pcb_place_check_v0.1_20261225.json`（擺件檢查原文）、`03_pcb/drafts/pcb_s2_place_stackup_v0.1_20261225.md`（第 2 棒報告）、`03_pcb/drafts/pcb_drc_v0.1_20261225.json`（第 3 棒 DRC 原文）、`03_pcb/drafts/pcb_s3_routing_drc_v0.1_20261225.md`（第 3 棒報告）、`03_pcb/drafts/pcb_rf_power_v0.1_20261225.json`（第 4 棒 RF／Power 實測）、`03_pcb/drafts/pcb_parity_final_v0.1_20261225.json`（第 4 棒 final parity）、`03_pcb/drafts/pcb_view_all_layers_v0.1_20261225.png`／`pcb_view_inner1_v0.1_20261225.png`／`pcb_view_inner2_v0.1_20261225.png`／`pcb_view_top_v0.1_20261225.png`（圖面證據，見 §11.2） |
| EasyEDA 專案路徑 | `/home/alex_chiang/Documents/EasyEDA-Pro/projects/barcode-scanner-ms7a37-g2-draft` |
| PCB 文件 UUID | `780a73dc2883f659`（Board2；父原理圖 Schematic2 uuid `2cd8cbdaae45bc86`） |
| session id | `bca739a5-d0cc-44d1-9f58-f062f46ac297`（origin=user；全程沿用，未 `session.abort`、未另開實例） |
| 操作時刻表 | 第 1 棒（匯入＋parity）2026-12-25 01:0x；第 2 棒（擺件／板框／keep-out／層堆疊）01:05–01:43；老闆 GUI 重建 4 層實體層堆疊並存檔 12:18；第 3 棒（佈線＋DRC＋內層鋪銅）12:2x–12:37；第 4 棒（RF／Power 實測＋final parity）14:52–15:04（QA 退回第 1 次修改，2026-12-25 15:0x 補 3D 預覽探測與 §11 交棒段）；G3-work-17 重跑（15:0x，僅修 parity 檔 raw_stdout 資料形狀並重寫 4 個交付檔以更新 mtime，未重新讀取 EasyEDA、未重新量測、未重產 PNG）；**G3-work-26 重跑（17:0x，QA qa2 第 2 次退回修改：§3.3／§10.1 place_check 敘述如實化為 result=VIOLATIONS／keepout 1／edge 1、§4.4／§5.1／§8 如實揭露禁布區覆銅侵入（當時引用之內層覆銅侵入估計值已被第 3 棒可判偽補測推翻，本棒已更正為 0.00 mm²）、§7 新增 U-21／U-22、§11.1b 新增交棒未解項；並重跑一次 parity 確認仍 45／45・37／37）**；**G3-work-32 重跑（2026-12-25 18:4x，QA qa3 第 3 次退回修改：禁布區覆銅數值改採第 3 棒可判偽補測結果 Inner1 0.00 mm²／Inner2 0.00 mm²、§5.2 與 §8 D-018 維持「待確認」、§7 U-22 重寫、§11.1b 第 2 列改寫、刪除工作日誌未落實之 D-039 加註宣稱；並重跑一次 parity 確認仍 45／45・37／37）**；**G3-work-33 重跑（2026-12-25 19:3x，第 4/4 棒收尾修正：依 PM 2026-12-25 19:2x 更正紀錄 `logs/verify/todo_pour_scale_correction_20251225.md`，禁布區覆銅數值定案為 Inner1 0.00 mm²／Inner2 0.00 mm²（先前有侵入之估計值係 poured fill 與 region 兩種 primitive 座標單位混用所致的量測假象，已作廢）；§5.2 與 §8 D-018 維持「待確認」、§7 U-22 維持未解、§11.1b 第 2 列維持交棒；同步更正 §12／§14 關於 D-039 加註之過時敘述（第 2 棒 G3-work-25 已實際將 D-039 加註寫入 `pcb_s2_place_stackup_v0.1_20251225.md` §1.4 與 §5 結論）；並重跑一次 parity 確認仍 45／45・37／37）**；**G3-work-41 重跑（2026-12-25 20:0x，QA qa4 第 4 次退回修改之 4d：§1.2 銅厚列與 §8 D-021 判定改為「外層 1 oz 符合／內層 0.5 oz 當時待裁示（其後已由 D-042 答覆為接受 0.5 oz）」、§7 新增 U-23、§11.1b 新增交棒第 4 列、`pcb_rf_power_v0.1_20261225.json` 新增 `stackup_copper_thickness` 區塊；並依 QA 要求補入 D-041 落實（U-22 可帶著批准、§8 新增 D-041 列、§15 結論補述）；QA 另兩條 4e／4f 屬第 2 棒三檔，本棒未修改；並重跑一次 parity 確認仍 45／45・37／37）**；**G3-work-48 重跑（2026-12-25 23:35，PM 第 2 次驗收 fail 之補件 P-1～P-6：全面落實老闆 D-042——U-23 內層銅厚由「待老闆裁示」改為「已由 D-042 裁示接受 0.5 oz」、收斂關卡由 G5 前移至 G4；§8 一致性表新增 D-042 列；第 2／3／4 棒 owned 之檔（pcb_s2_place_stackup、pcb_outline、pcb_drc、pcb_s3_routing_drc）與三份工作日誌同步 D-042 口徑；並重跑一次 parity 確認仍 45／45・37／37）**；**G3-work-49 重跑（2026-12-26 00:0x，本棒：依 PM 第 2 次驗收之同一補件清單複核交付物現況——P-1～P-6 已全數落實且敘述一致，本棒未重跑任何量測（RF／Power 數值沿用原實測原文），僅重跑一次 final parity 確認仍 45／45・37／37・nets_ok 37，並重寫本棒 4 個交付檔以更新 mtime、補記本棒紀錄）** |

---

## 1. 板框與層堆疊

### 1.1 板框（暫定值）

| 項目 | 值 | 來源／狀態 |
|---|---|---|
| W × H | **49.9 mm × 69.0 mm** | G1 暫定值；**PROVISIONAL，未經 G4 確認** |
| 板框讀回 bbox | [-0.127, -0.127, 50.027, 69.127] mm | `pcb_setup.py outline` 實測（超出標稱 0.127 mm 係板框線寬 10 mil 之半，屬預期） |
| 開槽 | 無 | 讀回 outline 僅 1 條 polyline |
| 定位孔 | `holes: []`（無） | 機構未定案（G4），本關不臆造孔位 |
| 天線禁布區 | `ANT_KEEPOUT`：x 16.008–34.000 mm／y 48.000–69.000 mm | region `61d7ec2030617906`（layer 12、ruleType [2,6,5,7]）實測 |

**板框來源與未確認狀態**：本板框為 G1 之暫定值，產出者為 mechanical-agent（G4），本關**未**自行定案。D-027 明載電芯幾何方案暫不定案（105080 長邊 80–82 mm > 現板框長邊 69.0 mm，長邊超出 11–13 mm）。**若 G4 採 D-027 選項 (a) 板框加長，本板之擺位／佈線／覆銅將需重做**，本文件之所有座標不可直接沿用。本關不自行裁示 D-027。

### 1.2 層堆疊（4 層，D-021 落實）

`pcb_Layer.getStackup()` 實測層序列（Tier A，2026-12-25 12:37 讀回）：

| 順序 | layerId | 名稱 | 類型 | 材質 | 厚度 |
|---|---|---|---|---|---|
| 1 | 1 | Top Layer | copper (TOP) | Outer layer thickness 1oz | 1.37795 mil |
| 2 | 361 | 介电1 | dielectric (SUBSTRATE) | 7628 RC49% 8.6mil | 8.28346 mil（εr 4.4） |
| 3 | 15 | Inner1 | copper (SIGNAL) | Inner layer thickness | 0.59843 mil |
| 4 | 362 | Dielectric2 | dielectric (SUBSTRATE) | 1.1mm H/HOZ Copper | 41.92913 mil（εr 4.43） |
| 5 | 16 | Inner2 | copper (SIGNAL) | Inner layer thickness | 0.59843 mil |
| 6 | 363 | Dielectric3 | dielectric (SUBSTRATE) | 7628 RC49% 8.6mil | 8.28346 mil（εr 4.4） |
| 7 | 2 | Bottom Layer | copper (BOTTOM) | Outer layer thickness 1oz | 1.37795 mil |

| 項目 | 實測值 | 對照 D-021 |
|---|---|---|
| 銅層數 | 4（Top／Inner1／Inner2／Bottom） | 符合 |
| 介質數 | 3 | 符合（core／prepreg 已拆分） |
| 總板厚 | 62.44881 mil = **1.5862 mm** | 1.6 mm ±10% 內，符合 |
| 銅厚 | 外層 1.37795 mil（1 oz）、內層 0.59843 mil（0.5 oz） | 外層 1.37795 mil（1 oz）符合；內層 0.59843 mil（0.5 oz）已由 D-042 裁示接受，D-021 銅厚條款補註為外層 1 oz／內層 0.5 oz |
| 盲埋孔 | 57 顆過孔 `viaType` 皆為 0（through）、`designRuleBlindViaName` 皆空 | 符合「無盲埋孔」 |
| 過孔尺寸 | 焊盤 Ø24 mil、鑽孔 Ø12 mil（全部 57 顆一致） | 1 oz 貫通孔標準值 |
| 製程規則組 | `pcb_Drc.getCurrentRuleConfigurationName()` = **JLCPCB Capability(Multiple Layers Board)**；`pcb_setup.py status` 之 `rules` 欄同值 | 符合（已非 Two Layers Board） |

**層用途（D-021 分配 vs 實作）**：

| 層 | D-021 規劃用途 | 實作狀態 |
|---|---|---|
| L1 Top Layer | 元件面／天線 | 全部 45 顆元件在 Top Layer；天線端走線 450 條 |
| L2 Inner1 | GND 平面 | 已鋪 `GND_PLANE_L2`（net=GND、solid、priority 1、18 個 poured fill）＋ 91 條走線 |
| L3 Inner2 | 電源平面 | 已鋪 `PWR_PLANE_L3`（net=SYS_3V3、solid、priority 1、9 個 poured fill）＋ 62 條走線（見 §7 U-1：其他電源網路未納入） |
| L4 Bottom Layer | 訊號 | 5 條走線 |

---

## 2. 匯入與一致性比對（parity）

### 2.1 第 1 棒 parity（匯入後）

`pcb_setup.py parity --netlist design_netlist_g2_v0.4_20261224.json` → `parity: ok`，四類差異皆空，parts 45／45、nets 37／37、nets_ok 37（記錄於 `pcb_parity_v0.1_20261224.json`）。

### 2.2 第 4 棒 final parity（鋪銅＋4 層層堆疊生效後重跑）

```
python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/pcb_setup.py --session bca739a5-d0cc-44d1-9f58-f062f46ac297 --pcb 780a73dc2883f659 parity --netlist /home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/design_netlist_g2_v0.4_20261224.json
```

原文（rc=0）：

```json
{"ok": true, "parity": "ok", "refs_only_in_netlist": [], "refs_only_in_pcb": [], "net_problems": [], "pcb_nets_not_in_netlist": [], "counts": {"parts_pcb": 45, "parts_netlist": 45, "nets_netlist": 37, "nets_pcb": 37, "nets_ok": 37}}
```

| 檢查項 | 結果 |
|---|---|
| `parts_pcb` / `parts_netlist` | 45 / 45 |
| `nets_pcb` / `nets_netlist` / `nets_ok` | 37 / 37 / 37 |
| `refs_only_in_netlist` | 空 |
| `refs_only_in_pcb` | 空 |
| `net_problems` | 空 |
| `pcb_nets_not_in_netlist` | 空 |

接線基準為 G2 已批准之權威網表 v0.4（D-029；v0.1／v0.2／v0.3 已作廢）。本關未修改原理圖或網表；D-033（J5-3／J5-4 不補入 nc）已由 `sch_check.py` 白名單處理，不計為差異。**結論：PCB 與 G2 網表完全一致，無回歸。**

---

## 3. 元件擺放

### 3.1 分區與元件

| 分區 | 位置（mm） | 元件 |
|---|---|---|
| 天線／MCU 主體（U1 區） | x16.9–35.9／y21.8–47.96 | U1 ESP32-S3-WROOM-1、SW2 RESET、SW3 EN、R3 BOOT、R4 EN 上拉 |
| 天線禁布區 | x16.008–34.000／y48.000–69.000 | 無元件（僅禁布規則） |
| 電源樹（buck-boost） | x33–48／y3–23 | U3 TPS63020、L1 1.5 µH、R1／R2 FB、C10／C11／C13／C14／C15／C16／C18／C19／C20／C21／C24、C23、SW1 |
| 電池輸入 | x25–34／y0.9–10.6 | J5、C17 VBAT_RAW、D1 USB ESD |
| USB-C 端 | x34.6–48.9／y40–61.8 | J4 USB-C 母座、C22 USB_VBUS、R13／R14 USB_CC、U2 MCP73831、R15 CHG_STAT 上拉、R16 Rs 2.2 kΩ |
| 掃碼模組端 | x41.8–48／y37–50 | J2、R8、R9、R10 |
| SD 卡 | x0.30–16.00／y47.29–61.85 | J3 microSD 卡座、R11、R12 |
| I²C 跨板（J6 端） | x0.78–15.1／y0.8–34.1 | J6 20 腳 2×10P、U4 MAX17048、R5 ALRT 上拉、R6／R7 I²C 上拉 |

### 3.2 擺位原則

1. **禁布優先**：任何元件不得進入 ANT_KEEPOUT；WROOM-1 天線朝板上方（y 方向）伸出。
2. **板緣淨空 0.75 mm**（G4 凍結值），板緣型連接器 J3 經評估列入 `--exempt`。
3. **bbox 不重疊**（同層）。
4. **功能成群**：電源樹／USB-C／掃碼／SD／I²C 各自成區。
5. 未做人工最佳化（去耦距離最佳化、環路面積最佳化）→ 由第 4 棒 RF／Power 審查以實測值複核（見 §6）。

### 3.3 place_check 實測原文（第 2 棒，最終）

**主 run（`--edge 0.75 --exempt J3`）原文**（`03_pcb/drafts/pcb_place_check_v0.1_20261225.json` 第 5–30 行）：

```
python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/pcb_setup.py --session bca739a5-d0cc-44d1-9f58-f062f46ac297 --pcb 780a73dc2883f659 place_check --spec .../pcb_outline_v0.1_20261224.json --edge 0.75 --exempt J3
```

```json
{"ok": true, "off_board": [], "edge": [], "keepout": [{"ref": "J3", "keepout": "ANT_KEEPOUT"}], "hole": [], "overlap": [], "no_bbox": [], "counts": {"parts": 45, "on_board": 45, "off_board": 0, "edge": 0, "keepout": 1, "hole": 0, "overlap": 0, "no_bbox": 0}, "result": "VIOLATIONS", "placed_all": true}
```

**對照 run（同一擺位，不加 `--exempt`）原文**（同檔第 36–67 行 `additional_runs[0].raw_stdout`）：

```json
{"ok": true, "off_board": [], "edge": [{"ref": "J3", "margins_mm(left,bottom,right,top)": [0.3, 47.29, 33.9, 7.15], "need": 0.75}], "keepout": [{"ref": "J3", "keepout": "ANT_KEEPOUT"}], "hole": [], "overlap": [], "no_bbox": [], "counts": {"parts": 45, "on_board": 45, "off_board": 0, "edge": 1, "keepout": 1, "hole": 0, "overlap": 0, "no_bbox": 0}, "result": "VIOLATIONS", "placed_all": true}
```

| 檢查項 | 主 run（`--exempt J3`） | 對照 run（不加 `--exempt`） |
|---|---|---|
| parts／on_board | 45／45 | 45／45 |
| off_board | 0 | 0 |
| edge（<0.75 mm） | **0** | **1**（J3，margins left/bottom/right/top = 0.30／47.29／33.90／7.15 mm；左邊距 0.30 mm < 0.75 mm 要求） |
| keepout | **1**（J3 對 ANT_KEEPOUT） | **1**（J3 對 ANT_KEEPOUT） |
| hole | 0（`holes: []`，本板無定位孔） | 0 |
| overlap | 0 | 0 |
| no_bbox | 0 | 0 |
| result | **VIOLATIONS** | **VIOLATIONS** |

**J3 讀回值與殘餘違規之實情**（`pcb_place_check_v0.1_20261225.json` 第 109 行、第 143 行、第 145 行）：J3（microSD 卡座，D-007 16 GB SD 卡）實測元件讀回 **x = 8.28 mm、y = 54.57 mm、rot = 0**，**bbox = [0.30, 47.29, 16.00, 61.85] mm**。

- **殘餘違規 1／keepout**：bbox 右緣 16.00 mm 對 spec 標稱禁布區左界 16.000 mm → **名義超出 0.002 mm**。PCB 上實際繪製之 region 左界實測為 16.005 mm，故**實際幾何淨空約 3 µm（無重疊）**；place_check 以 spec 標稱值比對故判違規（keepout ＝ 1）。**`--exempt` 只豁免 edge 規則，不豁免 keepout**，故加了 `--exempt J3` 後 keepout 仍為 1，殘餘違規未被掩蓋。
- **殘餘違規 2／edge**：J3 左邊距 0.30 mm < 0.75 mm 要求；以 `--exempt J3` 豁免，不加 `--exempt` 時 edge ＝ 1。

**`--exempt` 清單與理由**：僅 **J3**（microSD 卡座，D-007）。卡座為板緣型連接器，插拔機構要求本體貼齊板緣，故以 `--exempt J3` 豁免 edge 規則。**擺件調整輪次 = 0（本棒未搬移任何元件）**：J3 左緣現況 0.30 mm，再左移即違反 Board Outline 間隙 11.8 mil（0.300 mm）之 DRC 規則；右移則更侵入禁布區；上下移位會壓到 SW3／R3／R4 並使已完成之 SD 網路佈線失效（改佈線屬第 3 棒）。板廠最小邊距（一般 0.3–0.5 mm）須於 G5 DFM 複核。**本項列入 §7 U-21（待確認），交 G4／G5 收斂，不宣稱已無違規。**

---

## 4. 佈線與 DRC

### 4.1 佈線狀態

| 項目 | 實測值 | 來源 |
|---|---|---|
| 剩餘飛線 | **0**（`{"items":[],"hasMore":false,"total":0}`） | `pcb_Document.getRatlines()` |
| 走線總數 | 608（Top 450／Bottom 5／Inner1 91／Inner2 62） | `status` ＋分層讀回 |
| 過孔 | 57（最小 Ø24 mil） | `status` ＋讀回 |
| 元件／網路 | 45／37 | `status` |
| 自動佈線 | 第 3 棒開工即 ratlines=0，未重跑整輪自動佈線 | — |
| 內層覆銅 | pour 2 個、poured 2 個（Inner1 GND／Inner2 SYS_3V3） | `pcb_PrimitivePour/Poured.getAll()` |
| 區域（region） | 1 個＝天線禁布區（layer 12、ruleType [2,6,5,7]） | `pcb_PrimitiveRegion.getAll()` |

### 4.2 DRC 實測原文

規則組為 4 層 Multiple Layers Board（第 3 棒，2026-12-25 12:37 讀回）：

```json
{"ok": true, "op": "drc", "drc": [], "summary": {"total": 0, "by_category": {}, "clean": true}}
```

`checkDetailed()` → `{"state":"passed","totalCount":0,"failedItems":0,"violations":[]}`；單次 DRC 耗時 3269 ms。

### 4.3 DRC 逐條判讀

| # | 規則 | 涉及物件 | 處理方式 | 殘餘數量 |
|---|---|---|---|---|
| 1 | 全規則組（Clearance／Connection／Short-circuit／Hole／Copper overlap 等） | 全板 45 元件／37 網路／608 走線／57 過孔／2 覆銅 | 本次 DRC 回 0 條違規 | **0** |
| 2 | 開工前既有殘餘（前一棒 04:43 記錄，已於該棒修正）：Clearance Error（`copperThickness1oz`／Board Outline↔J3_9 SD_DET，6.9 mil vs 要求 11.8 mil）；Connection Error ×2（USB_DP 之 J4_A6↔J4_B6 未連） | J3、J4 | 已修正（J3 內移、USB_DP 補連線）；本棒實測 Connection／Clearance 皆 0 | **0** |
| 3 | 天線禁布區規則（禁止元件／填充／走線／覆銅） | 禁布區 16.008–34.000 × 48.000–69.000 mm | DRC 引擎回 0 錯誤、未報禁布區覆銅；**第 3 棒可判偽補測實測禁布區內 Inner1（GND）0.00 mm²、Inner2（SYS_3V3）0.00 mm²**（0.25 mm 網格 6048 點與 0.1 mm 細網格 37980 點皆全未覆蓋；覆銅最高點 Inner1 y=47.05／Inner2 y=47.85 mm 皆低於禁布區下緣 48.000 mm）。**但引擎 NO_POURS 對內層 poured 覆銅之涵蓋範圍無法由 API 確認（見 §4.4、§7 U-22）** | **1 項待確認（U-22）** |

**DRC 殘餘數量：1 項待確認**（U-22：禁布區 NO_POURS 規則對內層 poured 覆銅之涵蓋範圍無法由 API 確認；非 DRC 引擎輸出，係本專案自行幾何量測所得；無「已接受但未修正」之引擎違規）。

### 4.4 自行幾何量測（與 DRC 互為對照，非 DRC 引擎輸出）

同層所有 track 兩兩求 2D 線段最短距離、扣除兩者線寬半徑，取不同 net 間最小值：

| 層 | track 數 | 最小線寬 | 最小異網路線對線邊緣間距 | 最近的一對 |
|---|---|---|---|---|
| Top (1) | 450 | 0.224 mm | 0.1059 mm | USB_CC2 ↔ USB_VBUS |
| Bottom (2) | 5 | 0.251 mm | 10.3696 mm | CHG_STAT ↔ GND |
| Inner1 (15) | 91 | 0.224 mm | 0.1033 mm | PANEL_RST ↔ I2C_SCL |
| Inner2 (16) | 62 | 0.224 mm | 0.1171 mm | SYS_3V3 ↔ USB_DP |

**禁布區覆銅網格量測（自行幾何量測，非 DRC 引擎輸出；數值來源＝`03_pcb/drafts/pcb_drc_v0.1_20261225.json` 第 152–304 行 `antenna_keepout_pour_check`，第 3 棒可判偽補測，2026-12-25T18:39:30+08:00 讀回）**：

| 層／網路 | 禁布區內覆蓋面積 | 覆蓋網格數（0.25 mm／6048 點） | 細網格複驗（0.1 mm／37980 點） | 覆蓋範圍 bbox | 狀態 |
|---|---|---|---|---|---|
| Inner1（GND，`GND_PLANE_L2`） | **0.00 mm²** | 0／6048 | 0／37980 | 無 | 本次實測值；殘餘疑點見 §7 U-22 |
| Inner2（SYS_3V3，`PWR_PLANE_L3`） | **0.00 mm²** | 0／6048 | 0／37980 | 無 | 本次實測值；殘餘疑點見 §7 U-22 |

補充實測（同一補測檔）：禁布區 x 範圍（x=16.008–34.0 mm）內覆銅之最高點分別為 Inner1 **y=47.05 mm**、Inner2 **y=47.85 mm**，兩者皆低於禁布區下緣 y=48.000 mm（覆銅在禁布區之前即完整截斷）；全板覆銅 bbox [0.75, 0.50, 49.25, 68.25] mm；覆銅覆蓋面積 Inner1 2350.62 mm²／Inner2 2545.35 mm²。

方法與單位校準：禁布區矩形 X 16.008–34.000／Y 48.000–69.000 mm 內鋪 0.25 mm 網格（72×84＝6048 點），對 poured fill 多邊形做偶奇 point-in-polygon 判定並扣除孔洞環，ARC 以弦近似；另以 0.1 mm 細網格（37980 點）複驗。**單位校準（過孔包含判定，與板面內容無關）**：`poured fill` 之 `path.complexPolygon` 座標單位經判定為 10 mil（0.254 mm/unit），`region`／`pour border` 為 mil（0.0254 mm/unit）——以 0.254 mm/unit 解讀時同網路過孔 13/13（GND 4/4＋SYS_3V3 9/9）100% 落入同網路覆銅，以 0.0254 mm/unit 解讀時為 0/13。自我一致性判準 1–4（pour 覆蓋 bbox 落於板框內／禁布區 bbox 對 D-255 標稱誤差 ≤ 0.05 mm／網格點總數＝6048／覆蓋面積與交集面積同時寫出）**全部通過**。

**兩份互斥量測之處理**：本專案先後出現兩次禁布區覆銅量測——一次為 Inner2 有侵入之估計值（其數值係兩種 primitive 座標單位混用所致的量測假象，已作廢），一次為兩層皆 0.00 mm²。本關採**第 3 棒可判偽補測**之結果（Inner1 0.00 mm²／Inner2 0.00 mm²），因其載明原始座標、通過自我一致性判準 1–4、且附與板面內容無關之過孔包含校準基準；先前有侵入估計值那一版之座標單位解讀與網格判定方式不符上述校準，其對應區域於本次讀回之兩層覆銅中並無任何覆蓋。**但本關不將此視為「已解決／可接受／不影響」**：DRC 引擎在 4 層規則組下回 0 錯誤、未報禁布區覆銅，而**引擎是否逐條檢查內層 poured 之 NO_POURS 規則無法由 API 確認**（`checkDetailed()` 回 0 violations 但不提供規則適用範圍），亦不得以覆銅多邊形頂點數或 DRC 0 作為無侵入之依據。→ 列入 §7 U-22，收斂關卡 G4（與 D-040 內層重分配一併處理）。

---

## 5. RF 審查

### 5.1 天線禁布區實作

| 項目 | 實測值 |
|---|---|
| region primitiveId | `61d7ec2030617906`（layer 12、MULTI） |
| 範圍（mm，原點左下、Y 向上） | **x 16.008–34.000／y 48.000–69.000** |
| 原始 polygon（mil） | `["R", 630.2362, 2716.5354, 708.3465, 826.7717, 0, 0]` |
| 規則 | ruleType [2, 6, 5, 7] ＝ 禁止元件／禁止填充／禁止走線／禁止覆銅 |
| 與權威站 D-255 暫定值比對 | 權威站＝X 16.0–34.0／Y 48.0–69.0 mm；**板值相符**（x1 讀回 16.008 mm 為 mil→mm 換算誤差）。`03_pcb/drafts/pcb_outline_v0.1_20261224.json` 內舊值（x 15.3–34.3／y 62.0–69.0）已於第 2 棒改採 D-255 值 |
| 禁布區內物件 | 走線 **0** 條、過孔 **0** 顆、元件 **0** 顆、焊盤 **0** 個；**內層覆銅（第 3 棒可判偽補測實測）：Inner1（GND）0.00 mm²、Inner2（SYS_3V3）0.00 mm²**（0.25 mm 網格 6048 點與 0.1 mm 細網格 37980 點皆全未覆蓋；覆銅最高點 Inner1 y=47.05／Inner2 y=47.85 mm 皆低於禁布區下緣 48.000 mm）。**殘餘未解項：引擎 NO_POURS 對內層 poured 覆銅是否逐條生效無法由 API 確認 → 待確認，見 §4.4 與 §7 U-22** |

### 5.2 天線淨空與金屬遠離

- 禁布區內無走線、無過孔、無元件（見 §5.1）；**內層覆銅依第 3 棒可判偽補測實測為 Inner1 0.00 mm²、Inner2 0.00 mm²**（0.25 mm 與 0.1 mm 兩級網格皆全未覆蓋）；惟 **NO_POURS 規則對內層 poured 覆銅之涵蓋範圍無法由 API 確認**，且本關不得以頂點數或 DRC 0 作為依據 → **天線淨空結論為「待確認」而非「通過」**（見 §4.4、§7 U-22）。
- U1（ESP32-S3-WROOM-1）本體位於禁布區正下方（center 26.40／31.44 mm，bbox 16.90, 21.80–35.90, 47.96），天線朝板上方伸出，未侵入禁布區。
- 禁布區內無金屬件（無螺絲孔／無定位孔，`holes: []`）。
- **面板 VA 禁銅區與天線禁布區重疊之處置（G1 §11 第 19 項）**：面板 VA 禁銅區由機構（G4）定義，本關未取得其座標定義，**無法在本關判定重疊範圍**。目前之處理方式為：禁布區 ruleType 已含「禁止填充／禁止覆銅」，故即使面板 VA 禁銅區落在同一範圍，兩者皆為禁銅／禁覆銅性質，物理上不衝突、不需分割。**結論：就 PCB 層面無衝突；惟 VA 禁銅區與天線禁布區之完整比對須待 G4 給出 VA 區座標後於 G4／G5 補做（列 §7 U-6）。**

### 5.3 D+/D− 90 Ω 差分（幾何實測）

| 項目 | 實測值 | 來源 |
|---|---|---|
| USB_DP 走線總長 | **69.954 mm**（19 段） | `pcb_PrimitiveLine.getAll()` 之 USB_DP 線段長度加總 |
| USB_DM 走線總長 | **68.692 mm**（18 段） | 同上 |
| 長度差（skew） | **1.263 mm** | 兩網路總長之差 |
| D-021 要求 | skew < 5 mil（0.127 mm）、FS 總長 < 50 mm | 決策原文 |
| 判定 | **兩項皆未達標**（skew 超過約 10 倍；FS 總長超出約 20 mm） | — |
| 走線層 | DP 與 DM 皆分佈於 Top(1) 與 Inner2(16) | — |
| 線寬 | DP 0.233／0.254 mm；DM 0.233／0.254 mm | — |
| 耦合段長（中點距離 < 1.5 mm 視為耦合） | DP 6.295 mm／DM 3.945 mm，耦合段 skew 2.35 mm | 自行幾何量測（**本關未將此項量測原文另存證據檔，數值待確認**） |
| 90 Ω 阻抗本身 | **未驗證（未量測）** | EasyEDA Pro 無 TDR／阻抗分析功能，本關無法取得阻抗值 |

**未驗證項目之量測方法（交 G5／工廠）**：① 於 JLCPCB 下單時勾選「阻抗控制」並提供 D+/D− 差分對規則（W-7.5 mil／S-7.5 mil／L 9 mil 級）；② 交由工廠以 TDR 對板測量 D+/D− 差分阻抗與 skew，判定標準 90 Ω ± 10 %、skew < 5 mil；③ 製板前可在本板以腳本重新規劃 D+/D− 對，使兩者等長（本次長度差 1.263 mm 應可在佈線階段修正，但會牽動 USB-C 母座與 ESD 陣列位置，屬改板範圍）。

### 5.4 其他 RF 事項

- 依 D-010（內銷自用、不做環保標章），本關 RF 審查僅做天線性能與本板 EMC 風險，**不做 CE／FCC／NCC／SRRC 認證對策**。
- D1（USB ESD 陣列，D-035）距 J4 USB-C 母座極遠（位於 x=22.95／y=3.20，J4 在 x≈37.4／y≈55.9），USB 訊號走線因而拉長。列 §7 U-8。

---

## 6. Power 審查

### 6.1 SYS_3V3 電源樹與線寬

| 項目 | 實測值 | 來源 |
|---|---|---|
| SYS_3V3 最小線寬 | **0.224 mm**（另有 0.254 mm 段，共 78 段、總長 211.45 mm） | `pcb_PrimitiveLine.getAll()` |
| VBAT 最小線寬 | **0.224 mm** | 同上 |
| VBAT_RAW 最小線寬 | 0.251 mm | 同上 |
| USB_VBUS 最小線寬 | **0.254 mm** | 同上 |
| 拓撲 | U3 TPS63020（C15483）＋ L1 1.5 µH（D-028 接法：L1-1＝IND_L1→U3 腳 8／9、L1-2＝IND_L2→U3 腳 6／7） | G2 網表 v0.4 |

### 6.2 高環路面積（buck-boost）

| 項目 | 實測值 |
|---|---|
| U3 之 Cout 距離（C12／C13／C24） | 5.179／6.898／**7.670 mm**（最大 7.670 mm） |
| U3 之 Cin 距離（C10／C11／C14） | 3.289／4.687／**10.160 mm**（最大 10.160 mm） |
| U3 之 PS/SYNC（腳 13）接 GND 走線 | 距 U3 中心最近的 GND 線段：起點距離 0.000 mm、寬 0.254 mm、長 3.403 mm（另有兩段 0.089 mm／0.224 mm 於 0.089 mm 處）→ **PS/SYNC→GND 走線極短（< 1 mm）** |

判定：Cout 3 顆 0805（22 µF，D-031）距 U3 輸出端 5.2–7.7 mm，**符合一般 buck-boost 之輸出電容擺位要求**（TI 建議輸出電容緊貼 IC）。Cin 端 C14 距 U3 達 10.16 mm（最遠），C10／C11 為 3.3／4.7 mm；**10.16 mm 之 Cin 距離偏高，屬可改善項**（U3 輸入端僅 C10／C11 兩顆近端去耦，列 §7 U-9）。以上皆為元件中心點距離，未扣除封裝半尺寸，實際 pad-to-pad 距離更短。

### 6.3 去耦分佈

| 項目 | 實測值 |
|---|---|
| SYS_3V3 去耦電容（10 顆）至最近負載 IC 的距離最大值 | **16.002 mm** |
| 逐顆 | C12→U3 5.179、C13→U3 6.898、C15→U3 5.621、C16→U3 6.441、C18→U3 4.257、C19→U3 4.506、C20→U3 3.634、C21→U3 4.450、**C23→U1 16.002**、C24→U3 7.670 mm |

判定：C12～C24 九顆之最近負載皆為 U3（3.6–7.7 mm），良好。**C23（距 U1 16.002 mm）為唯一偏遠者**，U1 近端去耦仰賴 Inner2 之 SYS_3V3 平面與平面對地電容（實體上另加 0805 之去耦電容以平面電容補足高頻迴路，屬可接受做法，但高頻段之平面電容有限，列 §7 U-10）。

### 6.4 GND 平面與單點接地（GND／PGND）可行性

| 項目 | 實測值 |
|---|---|
| L2（Inner1）GND 平面 pour 數 | **1**（`GND_PLANE_L2`，net=GND、solid、priority 1、18 個 poured fill、覆蓋區 bbox [0.6016, 0.3581, 49.2984, 68.3984] mm、覆蓋面積 2350.62 mm²（第 3 棒可判偽補測實測值）） |
| L3（Inner2）電源平面 pour 數 | 1（`PWR_PLANE_L3`，net=SYS_3V3、solid、priority 1、9 個 poured fill、覆蓋區 bbox [0.6016, 0.3581, 49.2984, 68.3984] mm、覆蓋面積 2545.35 mm²（第 3 棒可判偽補測實測值）） |
| GND 網路走線總長 | 334.95 mm（各層均有；**本關未另存此項量測原文，數值待確認**） |
| 禁布區覆銅侵入 | **第 3 棒可判偽補測實測：Inner1（GND）0.00 mm²、Inner2（SYS_3V3）0.00 mm²**（0.25 mm 網格 6048 點／0.1 mm 細網格 37980 點皆全未覆蓋；覆銅最高點 Inner1 y=47.05／Inner2 y=47.85 mm 皆低於禁布區下緣 48.000 mm）。**殘餘未解項：NO_POURS 對內層 poured 是否逐條生效無法由 API 確認 → 待確認，不得以頂點數或 DRC 0 作為依據**（見 §4.4、§7 U-22） |

**單點接地（GND／PGND）可行性結論**：G2 網表 v0.4 之接腳定義中，**全板只有單一 GND 網路**，並無獨立的 PGND 網路（U3 腳 2／13／15 與所有電容接地端皆接 GND）。因此本板**不存在 GND／PGND 分離的單點接地需求**，單點接地（star ground）在網表層面即已成立——所有回流均以 Inner1 之 GND 平面為參考，不需再以單點連接方式處理。**結論：單點接地可行性＝成立（因網表已統一單一 GND，無需分割）；惟 Inner1／Inner2 之層類型為 SIGNAL 而非 PLANE（見 §7 U-2），回流路徑以 copper pour 方式實作而非實體平面層，此為 D-039 GUI 建層後之層型別設定所限，agent 端無法修改。**

### 6.5 VBAT／USB VBUS 回路與 Rs 載流

| 項目 | 實測值／結論 |
|---|---|
| USB_VBUS 最小線寬 | 0.254 mm |
| VBAT 最小線寬 | 0.224 mm |
| VBAT 網路總長 | 85.01 mm |
| USB_VBUS 網路總長 | 25.35 mm |
| 充電程式電阻 R16（RPROG） | 2.2 kΩ（D-038）→ IREG = 1000V/RPROG = 1000×1.0/2.2 = **454.5 mA**，接近 USB-C 500 mA 上限 |
| **R16 之實際位置（拓撲依據）** | R16 **不是**串接於 USB_VBUS→VBAT 充電電流路徑的限流電阻。依權威網表 v0.4（`02_schematic/drafts/design_netlist_g2_v0.4_20261224.json` 第 25、52 行）：`U2-5`（MCP73831 之 PROG 腳）= `CHG_PROG`，`R16-1` = `CHG_PROG`、`R16-2` = `GND`。故 R16 為 **MCP73831 PROG 腳之程式電阻（RPROG），自 PROG 腳接至 VSS／GND**（DS21984A §5.1.2：Placing a programming resistor (RPROG) from the PROG input to VSS）。充電電流 454.5 mA 係流經 U2 內部（VDD 腳 4 → 內部充電通路 → VBAT 腳 3）與 USB_VBUS 走線，**不流經 R16** |
| 流過 R16 之電流 | I(R16) = VPROG / R16 = 1.0 V / 2200 Ω = **0.4545 mA**（PROG 腳偏置電流，非充電電流）。VPROG = 1.0 V 之依據：DS21984A §5.1.2 公式 `IREG = 1000V / RPROG` 與同檔規格表互證——RPROG = 10 kΩ 時 IREG = 100 mA、RPROG = 2.0 kΩ 時 IREG = 450/505/550 mA，兩者皆滿足 V = 1.0 V（Tier A，DS21984A 第 171–174 行與第 751–753 行） |
| **R16 之發熱功率（本關修正後之正確算式）** | 流經 R16 者為 PROG 參考電流 I(R16) = 1.0 V / 2200 Ω = **0.000454545 A（0.4545 mA）**，非 454.5 mA 充電電流。故 P(R16) = I²R = (0.000454545 A)² × 2200 Ω = **0.000454545 W（0.4545 mW）**；等效算式 P = VPROG²/R16 = 1.0²/2200 = 0.000454545 W = 0.4545 mW（calc.py 實算：`P = (1.0/2200)*(1.0/2200)*2200 = 0.0004545454545`）。0603 封裝在此功率下溫升可忽略（0603 額定 ≈ 100 mW 量級），**原草稿「P = I²R = 0.4545² × 2200 ≈ 0.454 W」係把 454.5 mA 誤當作流經 R16 之電流，量級相差 1000 倍，已於本棒（QA 退回第 1 次修正）修正**；拓撲依據（U2-5 PROG ↔ R16-1、R16-2 ↔ GND）已由 MCP invoke 實測確認，非未驗證 |
| 載流結論（實際發熱所在） | 真正的發熱與載流熱點**不在 R16**，而在 **USB_VBUS 路徑**：J4 USB-C 母座 → USB_VBUS 走線 → U2 腳 4（VDD）。USB_VBUS 最小線寬 0.254 mm（10 mil）1 oz 外部走線在 454.5 mA 下溫升可接受（一般 1 oz 10 mil 銅箔可承載約 1 A 以上）；**VBAT 最小線寬 0.224 mm（8.8 mil）** 對電池放電路徑偏窄，**建議加寬**（列 §7 U-11） |
| 實際電壓降與溫升 | **未驗證（未實測）**，須於 G6 實機以 454.5 mA 充電實測（量測對象：R16 表面溫升、USB_VBUS 路徑壓降） |

### 6.6 WiFi TX 峰值複核（U-19／G2-12）

| 項目 | 狀態 |
|---|---|
| WiFi TX 峰值電流 | 採 G2 移交之保守包絡 **500 mA**（Tier C，保守假設） |
| 對 SYS_3V3 之供應能力 | U3 TPS63020 額定 3 A（Datasheet Tier A），500 mA 遠低於額定 → **供應能力充足** |
| 走線載流 | SYS_3V3 最小線寬 0.224 mm；500 mA 於 0.224 mm／1 oz 走線可承載（一般 8.8 mil 1 oz 約 1 A 級），**但為全板最小線寬且鄰近回波點，電阻壓降與紋波裕度未實測** |
| 紋波基準 | D-032：U3 腳 13 PS/SYNC 接 GND（power-save 模式），輕載紋波約 3.5 % |
| 結論 | **負載模型不構成容量不足問題；紋波與瞬態壓降未驗證（未量測），須於 G6 實機以 WiFi TX 滿載 + 掃碼 + 背光同開實測回填**（列 §7 U-12） |

### 6.7 VINA 缺旁路電容（D-030）

U3 之 VINA↔GND 0.1 µF 旁路電容**不補料**（D-030，老闆已知並接受）。TI SLVS916I 建議 VINA↔GND 需 0.1 µF（≤0.22 µF）；缺料將使控制迴路供電雜音上升、可能影響 SYS_3V3 紋波。**本關沿用 D-030，不自行推翻裁示**；此項列為已知風險，於 §7 U-3 追蹤。

---

## 7. 未驗證與未解事項

| # | 項目 | 原因 | 影響 | 收斂關卡 | 需老闆裁示 |
|---|---|---|---|---|---|
| U-1 | L3 電源平面僅綁 SYS_3V3；VBAT／VBAT_RAW／USB_VBUS 未納入，且無多電源分割縫定義 | 本關未自行設計分割縫（涉及層堆疊與走線重做） | 電源完整性結論（多電源回流、去耦回路）僅涵蓋 SYS_3V3 | G5 前 | **是**（若需多電源分割方案） |
| U-2 | Inner1／Inner2 層類型為 `SIGNAL` 而非 `PLANE` | D-039 之 GUI 建層由老闆執行，agent 端 API 受限（`savePhysicalStackingConfiguration` 皆回 false） | 本關以 copper pour 實作平面，回流路徑與對外觀之影響未評估 | G5（需 GUI 調整層型別）或接受現況 | 否（如需改 PLANE 則需 GUI 操作） |
| U-3 | U3 VINA↔GND 缺 0.1 µF 旁路電容 | **D-030 已裁示不補料**（老闆已知並接受） | 控制迴路供電雜音、SYS_3V3 紋波 | G6 實測 | 否（已裁示接受） |
| U-4 | D+/D− 90 Ω 差分阻抗 | EasyEDA Pro 無 TDR／阻抗分析功能，本關無阻抗量測工具 | D-021 之 90 Ω 要求未驗證 | G5（工廠阻抗控制＋TDR） | 否 |
| U-5 | D+/D− skew 1.263 mm（要求 < 5 mil）與 FS 總長 69.954 mm（要求 < 50 mm） | 本次佈線未做差分對等長規劃；FS 段長由 USB-C 母座（J4）位置決定 | 高速 USB 訊號完整性風險（眼圖裕度、EMI） | G5 前（可在 PCB 重佈等長） | 否（技術面可自行處置，但會改板） |
| U-6 | 面板 VA 禁銅區與天線禁布區重疊之完整比對 | VA 禁銅區座標未取得（機構側尚未定義） | 無法量化重疊範圍；目前判斷兩者皆為禁銅性質、PCB 層面不衝突 | G4（機構給座標） | **是**（若兩區性質衝突需重裁） |
| U-7 | 板框為暫定值 49.9 × 69.0 mm，未經 G4 確認；D-027 電芯幾何未定案（105080 長邊超出 11–13 mm） | G4 未產出板框 | 若 G4 採加長方案，本板擺位／佈線／覆銅須重做，本文件座標全部作廢 | G4 | **是**（D-027） |
| U-8 | D1（USB ESD 陣列，D-035）距 J4 USB-C 母座極遠（x 22.95／y 3.20 vs x≈37.4／y≈55.9） | 第 2 棒僅依三條量測規則優化擺位，未做保護元件就近最佳化；本關為量測棒，未改擺位 | USB 訊號走線拉長、ESD 保護效果落差 | G5 前（可改擺位） | 否 |
| U-9 | U3 輸入端去耦距離偏遠：Cin 最遠 C14 距 U3 10.160 mm（C10 3.289／C11 4.687） | 現有擺位結果（第 2 棒已收斂，規定不再重擺） | 輸入端高頻迴路面積偏大 | G5 前（可改擺位） | 否 |
| U-10 | C23 至 U1 之 SYS_3V3 去耦距離 16.002 mm（其餘九顆均 ≤ 7.67 mm） | 同上 | U1 近端高頻去耦仰賴 Inner2 平面電容 | G5 前（可改擺位） | 否 |
| U-11 | VBAT 最小線寬 0.224 mm（8.8 mil），電池放電／充電主路徑偏窄（**注意：VBAT 網路不含 R16；R16 僅接 U2-5 PROG 腳，見 §6.5**；R16 之發熱功率經實測拓撲修正後為 0.4545 mW，非 §6.5 原草稿之 0.454 W） | 佈線結果；D-038 之 454.5 mA 充電電流下尚可，但放電峰值更大 | VBAT 壓降與溫升 | G5 前（可加寬） | 否 |
| U-12 | WiFi TX 峰值之 SYS_3V3 紋波／瞬態壓降未實測（負載模型 500 mA 保守包絡，Tier C） | 本關無實機量測能力 | SYS_3V3 紋波裕度未知 | **G6 實測回填**（D-008 續航 8 h 亦須 G6 前實測） | 否 |
| U-13 | QL3301L 掃碼模組供電能力三項未驗證：(1) 工作電流 Tier C 174 mA、(2) 掃碼工作電壓／3.3 V 供電之穩定性、(3) TX 閘置電位與碼制清單 | **D-003 已裁示以 3.3 V 供電之實測探針為先**，探針尚未完成 | 掃碼端供電裕度與碼制未定 | G6 前探針 | 否（已裁示走探針路線） |
| U-14 | J6（跨板 20 腳 2×10P）整板接腳表未取得 | D-034 授權暫定 20 腳先行 | 跨板介面成立性未驗證 | G5 前取得原廠文件 | 否（沿用 D-034 之暫定） |
| U-15 | J3（microSD 卡座）腳位為推定 | 承接自 G2 | SD 資料線腳位對應未經原廠文件確認 | G5 前 | 否 |
| U-16 | D1 之 EasyEDA 庫欄位 `Supplier Footprint`／`Footprint` 未重查 | 承接自 G2 | BOM／CPL 一致性比對可能有誤 | G5 | 否 |
| U-17 | `pcb_setup.py drc` 之 CLI 路徑於第 3 棒連續 3 次失敗（原文 `{"ok": false, "error": "EasyEDA 沒有回傳 JSON：invoke"}`）；DRC 原文改取自 MCP invoke 之同一支 API | CLI 回傳路徑問題，非 EasyEDA 無回應（同一支 CLI 的 status／parity op 正常） | DRC 數值有效，但 CLI 路徑可用性待確認 | G5 前（需修 tools/scripts） | 否 |
| U-18 | 存檔檔案（`PCB1.epcb2`）mtime／LAYER_PHYS 驗證 | **已於本棒更新為已驗證**：PM 實測確認 mtime ＝ 2026-12-25T12:18:24、LAYER_PHYS 含 layer 15／16 與 Dielectric1／2／3 | 無（原列「未驗證」已解除） | 已收斂 | 否 |
| U-19 | **D-037 CST328 I²C 位址**：**已收斂** | PM 於 2026-12-24 查證：Waveshare 官方示範程式碼 `#define CST328_ADDR 0x1A`（Tier A 原廠原始碼），與電量計 0x6C／CST816D 0x15／LTC2941 0x64 皆不同 | 無衝突，**D-014 單一 I²C 匯流排維持不變，無須重裁**；證據 `logs/verify/cst328_i2c_address_evidence_20261224.md` | **已收斂** | 否 |
| U-20 | 覆銅層與天線禁布區、銅箔對外觀（overlay）之關係 | 覆銅於 GND／SYS_3V3 兩層；**禁布區覆銅之量測結論與其未解部分見 U-22** | 天線輻射效率之實際影響需實測 | G6 | 否 |
| U-21 | **J3（microSD 卡座）place_check 殘餘違規 2 項**：(1) keepout 1 —— bbox 右緣 16.00 mm 對禁布區 spec 標稱左界 16.000 mm，名義超出 0.002 mm（實測 region 左界 16.005 mm，實際幾何淨空約 3 µm、無重疊）；(2) edge 1 —— 左邊距 0.30 mm < 0.75 mm 要求（以 `--exempt J3` 豁免；`--exempt` 只豁免 edge、不豁免 keepout）。實測讀回：J3 x=8.28／y=54.57、bbox=[0.30, 47.29, 16.00, 61.85] mm；place_check result=**VIOLATIONS**（非 ok） | 第 2 棒禁布區左界由 15.3 改為 D-255 之 16.0；J3 再左移會違反 Board Outline 間隙 11.8 mil（0.300 mm）之 DRC 規則、右移更侵入禁布區、上下移會壓到 SW3／R3／R4 並使已完成之 SD 網路佈線失效 | 禁布區邊界與 J3 僅約 3 µm 淨空；板緣 0.30 mm 是否可製造未經板廠確認 | G4（禁布區邊界）／G5（板廠 DFM 邊距） | 否（除非 G4 需移動禁布區或 J3） |
| U-22 | **禁布區（ANT_KEEPOUT）內層覆銅之量測結論與 NO_POURS 涵蓋範圍未確認**：第 3 棒可判偽補測實測 Inner1（GND）**0.00 mm²**、Inner2（SYS_3V3）**0.00 mm²**（0.25 mm 網格 6048 點／0.1 mm 細網格 37980 點皆全未覆蓋；覆銅最高點 Inner1 y=47.05／Inner2 y=47.85 mm 皆低於禁布區下緣 48.000 mm；數值來源＝`03_pcb/drafts/pcb_drc_v0.1_20261225.json` 第 152–304 行 `antenna_keepout_pour_check`）。**先前另一版量測之 Inner2 有侵入之估計值與本結果互斥，已判定為單位解讀／量法誤差，本關採補測值** | ① `checkDetailed()` 回 0 violations 但不提供規則適用範圍，**無法由 API 確認 NO_POURS 是否對內層 poured 覆銅逐條檢查**；② 兩份互斥量測之差異僅由補測之自我一致性判準 1–4 與過孔包含校準裁決，非由引擎佐證；③ 不得以覆銅多邊形頂點數或 DRC 0 推論無侵入 | WROOM-1 板載天線效率之實際影響仍未量化（D-018 之 keep-out 相容性尚未成立）；若引擎實際不檢查內層 poured，則禁布區隔離失效 | **G4**（與 D-040 內層重分配一併處理：先重鋪 Inner2 覆銅再以同一網格法重量，並於 GUI 切 Inner2 層目視 X 16.5–33.5／Y 48.0–69.0 mm 佐證；完成後重跑 parity 須仍 45／45・37／37） | **否**（已由 D-041 裁示：G3 得以帶著 U-22 批准，收斂 G4 與 D-040 同批處理；U-22 仍保留於本表與 §11.1b 交棒） |
| U-23 | **老闆 2026-12-25 已裁示接受內層 0.5 oz（D-042）**｜內層銅厚 0.59843 mil（0.5 oz）與 D-021 要求的 1 oz 不同 | EasyEDA 預設四層板的內層銅厚預設為 0.5 oz，要 1 oz 需在板廠製程指定 | 若 JLCPCB 標準製程不提供四層 1 oz，內層載流與散熱能力下降；USB D+/D− 走 L1 不受影響，但 L3 電源平面（僅 SYS_3V3）載流裕度需重估 | G4（與 D-040 內層重分配同批向板廠確認四層 1 oz 可得性；若不可得，本項即以 0.5 oz 結案） | **否（已由 D-042 裁示：接受內層 0.5 oz）** |

---

## 8. 與 DECISIONS.md 之一致性

| 決策 | 與本關之關聯 | 判定 |
|---|---|---|
| **D-021** | 4 層、1.6 mm、1 oz、無盲埋孔、D+/D− 90 Ω（skew < 5 mil、FS 總長 < 50 mm） | **部分符合**：4 層／1.5862 mm／無盲埋孔符合；銅厚條款依 D-042 補註後符合（外層 1 oz／內層 0.5 oz）；D+/D− 之 skew 1.263 mm 與 FS 總長 69.954 mm 未達標（§5.3、U-4／U-5）→ 整體仍判部分符合 |
| **D-039** | 老闆 2026-12-25 裁示方案 1：GUI 重建 4 層實體層堆疊、設 4 層規則組、重跑 DRC；D-021 維持 | **符合**：老闆 12:18 完成 GUI 操作並存檔；本關讀回 4 銅層＋3 介質、總厚 1.5862 mm、規則組 Multiple Layers Board、DRC 0 錯誤 |
| **D-018** | 不設外接天線、採 ESP32-S3-WROOM-1 板載天線；keep-out 相容性須於 G3 覆核 | **待確認**：禁布區內走線／過孔／元件／焊盤皆 0，內層覆銅依第 3 棒可判偽補測實測 Inner1／Inner2 皆 0.00 mm²（§4.4）；但 **NO_POURS 對內層 poured 覆銅之涵蓋範圍無法由 API 確認、且兩份互斥量測僅由補測校準裁決**（§7 U-22），keep-out 與「無外接天線」之相容性**尚未成立** |
| **D-041** | 老闆 2026-12-25 裁示：G3 得以帶著 U-22（禁布區殘餘未解項）批准，該未解項於 G4 與 D-040 內層重分配同批收斂 | **已裁示（與本關 U-22 一致）**：U-22 之「需老闆裁示」已由 D-041 答覆；本關仍保留 U-22 於 §7 與 §11.1b 交棒，收斂關卡 G4（與 D-040 同批）。**裁示範圍不豁免 QA 第 4 輪 4d／4e／4f 三條交付物敘述修正**（4e／4f 屬第 2 棒） |
| **D-042** | 老闆 2026-12-25 裁示：接受內層銅厚 0.5 oz（0.59843 mil／≈15.2 µm／≈0.434 oz 當量），D-021 銅厚條款補註「外層 1 oz／內層 0.5 oz」；U-23 收斂關卡由 G5 前移至 G4，與 D-040 同批向板廠確認四層 1 oz 製程可得性 | **已裁示**：U-23 之「需老闆裁示」欄改為「否（已由 D-042 裁示）」；本關仍保留 U-23 於 §7 與 §11.1b 交棒，收斂關卡 G4（與 D-040 同批）。**裁示範圍不豁免 QA 退回項**（4d／4e／4f 已於第 4 輪修正並通過 QA 第 5 輪 19 項全過）；亦不改 D-021 之其他條款（4 層／1.5862 mm／無盲埋孔／90 Ω／skew／FS 總長），D-021 整體判定仍為「部分符合」 |
| D-016 | 被動元件全案 0603、電源電容允許 0805 | **符合**：C12／C13／C24 為 C0805 22 µF |
| D-017 | IC／連接器限手焊友善封裝（SOP／SOT），例外僅 MAX17048（D-024）與 TPS63020（D-025） | **符合**：U3 footprint = `VSON-14_L4.0-W3.0-P0.50-BL-EP_TI_DSJ`、U4 = MAX17048 8-Lead TDFN-EP；本關未更動封裝 |
| D-024 | MAX17048＝8-Lead TDFN-EP（2.0×2.0×0.75 mm、腳距 0.5 mm），D-017 例外 | **符合**：U4 依此封裝擺位於 I²C 區，本關未動 |
| D-025 | TPS63020＝VSON-14-EP（3×4 mm），D-017 例外 | **符合**：U3 擺位於電源樹區，本關未動 |
| D-013 | 電量偵測採獨立電量計 IC（MAX17048） | **符合**：U4 已與 U1 分開擺放於 I²C 區，ALRT 上拉 R5 與 I²C 共用匯流排 |
| D-014 | 單一 I²C 匯流排（100 kHz）、全板唯一一組上拉（2.2 kΩ×2，置自研板側） | **符合**：R6／R7 為自研板側唯一一組上拉；觸控與電量計併讀（依 D-037 收斂結論） |
| D-007 | SD 卡 16 GB | **符合**：J3 卡座擺於板左上靠板緣（實測 bbox [0.30, 47.29, 16.00, 61.85] mm、左邊距 0.30 mm < 0.75 mm，edge 已 exempt；對禁布區名義超出 0.002 mm，實際幾何淨空約 3 µm，見 §7 U-21） |
| D-010 | 內銷自用、不做環保標章 → RF／EMC 認證不適用 | **符合**：本關 RF 審查僅做天線性能與本板 EMC 風險，未做認證對策 |
| D-008 | 續航目標 8 h，須於 G6 前實測回填 | **未適用於本關**（見 U-12：本關以 500 mA 保守包絡做容量複核，紋波與續航待 G6 實測） |
| D-003 | QL3301L 以 3.3 V 供電之實測探針為先 | **符合**：本關未對碼制清單／TX 閘置電位／3.3 V 掃碼功率定案，列 U-13 |
| D-026／D-034 | 沿用 Waveshare 整板、跨板介面經 J1／J6（暫定 20 腳 2×10P） | **符合但未驗證**：J6 擺於板左下，20 腳為暫定，整板接腳表仍未取得（U-14） |
| D-027 | 電芯幾何方案交 G4 暫不定案 | **符合**：本關用暫定板框並明標未經 G4 確認，未自行裁示（U-7） |
| D-028 | 電感接法：L1 1.5 µH 接 U3 之 L1 腳（8、9）與 L2 腳（6、7）之間 | **符合**：網表 v0.4 之 U3-6／7＝IND_L2、U3-8／9＝IND_L1；本關未改接線 |
| D-029 | 權威設計網表版本基準 | **符合**：本關接線基準＝`design_netlist_g2_v0.4_20261224.json`，parity 以此比對（v0.1／v0.2／v0.3 已作廢，未取用） |
| D-030 | U3 VINA↔GND 0.1 µF 旁路電容不補料 | **符合（已接受之風險）**：本關沿用未補，列為已知風險 U-3，未自行推翻裁示 |
| D-031 | U3 輸出電容 3×22 µF 0805（補 C24） | **符合**：C12／C13／C24 三顆 22 µF 0805，距 U3 5.179／6.898／7.670 mm |
| D-032 | U3 腳 13（PS/SYNC）接 GND（power-save、紋波約 3.5 %） | **符合**：讀回 U3-13 net=GND；PS/SYNC→GND 走線 < 1 mm |
| D-033 | J5-3／J5-4 不補入 nc | **符合**：parity 四類差異皆空，未自行補入 |
| D-035 | USB D+/D− 加 ESD 保護陣列 D1 | **部分符合**：D1 已入網表並擺位，但距 J4 極遠（U-8） |
| D-036 | CHG_STAT 指派 U1-8（IO15） | **符合**：U1-8 net=CHG_STAT（讀回），走線長度 54.26 mm |
| D-038 | 充電 Rs 2.2 kΩ → 454.5 mA | **符合**：R16 於 U2（MCP73831）之 PROG 腳與 GND 之間（MCP invoke 實測：U2-5 與 R16-1 同網路 `$6N65`、R16-2＝GND；對照網表 v0.4：`U2-5`=CHG_PROG、`R16-1`=CHG_PROG、`R16-2`=GND），為 RPROG 程式電阻而非串接限流電阻；IREG = 1000V/RPROG = 1000×1.0/2.2 = 454.5 mA（**D-038 之數值不變**）；發熱功率經修正後為 P = (1.0/2200)²×2200 = 0.4545 mW（非原草稿之 0.454 W，見 §6.5），USB_VBUS 最小線寬 0.254 mm；溫升與壓降未實測，列 §6.5／U-11 |
| D-037 | CST328 I²C 位址（曾列為待裁示） | **已收斂**（0x1A，Tier A 原廠原始碼）→ D-014 維持不變、無須重裁（U-19） |
| D-001 | 空白，老闆確認欄＝待確認 | **未引用為前提** |
| D-002／D-004～D-006／D-011／D-012／D-015／D-019／D-020／D-022／D-023 | 形態、面板、語系、後端、重量、韌體路線、電池容量級別、外殼材質與配色、標示包裝、試作策略 | **未適用於本關**（硬體佈局無直接影響；D-023 試作階段容許手焊／改板，已於 §6.5 記錄 Rs 發熱需實測） |

> 說明：本節僅列本關相關決策；其餘 D-0xx 未逐條引用。本關未推翻任何已確認裁示；凡有衝突或缺口皆寫入 §7，未自行處置。

---

## 9. 本關不涵蓋

- **正式 Gerber／BOM／CPL／STEP 輸出**（屬 G5，且 G3 未經批准）——本關未輸出任何製造檔，未寫 `08_release/`。
- **機構建模、PCB 干涉、板背電芯幾何、IP54 面積帳、按鍵布局、正式機構版本**（屬 G4）。
- **韌體移植、韌體燒錄、既有韌體 repo 修改**。
- **續航與電源紋波實測**（屬 G6，見 U-12）。
- **登入 JLCPCB、付款、下單**（屬 G6）。
- **原理圖修改**：本關接線基準為 G2 已批准的網表 v0.4，未改動任何接線；所發現之項目（D1 位置、VBAT 線寬、去耦距離）皆寫入 §7 待確認交回，不自行改接線。
- **天線實機輻射效能量測、阻抗 TDR 量測**（無工具，列 U-4）。

---

## 10. 工具鏈與自我檢查紀錄

### 10.1 實際執行命令／輸出摘要

| 步驟 | 實際命令／路徑 | 輸出摘要 |
|---|---|---|
| 開工 session 確認 | MCP `easyeda_pro_call` `path=session.list` | 1 個 alive session：`bca739a5-d0cc-44d1-9f58-f062f46ac297`（origin=user、headless=false、title 指向本專案） |
| 層數／製程規則（第 2 棒與第 3 棒） | `pcb_setup.py … layers --copper 4`；`pcb_setup.py … rules --name "JLCPCB Capability(Multiple Layers Board)"`；MCP invoke `pcb_Layer.getStackup()`、`pcb_Drc.getCurrentRuleConfigurationName()` | 規則組 = Multiple Layers Board（GUI 切換後讀回）；4 銅層＋3 介質、總厚 1.5862 mm |
| 板框＋禁布區 | `pcb_setup.py … outline_clear` → `pcb_setup.py … outline --spec …/pcb_outline_v0.1_20261224.json` | outline ok、bbox [-0.127,-0.127,50.027,69.127]、regions 1、keepouts 1 |
| 擺件 | MCP invoke `pcb_PrimitiveComponent.modify(id, {x, y})`（分 3 輪＋1 次收尾，每輪 `beginCommandGroup`／`commitCommandGroup`） | 最終 place_check **result=VIOLATIONS**、keepout 1（J3 對 ANT_KEEPOUT）、edge 0（`--exempt J3` 時）／1（不加 `--exempt` 時）；J3 實測 x=8.28、bbox [0.30, 47.29, 16.00, 61.85] mm |
| 擺件檢查 | `pcb_setup.py … place_check --spec … --edge 0.75 --exempt J3`（主 run）＋同擺位不加 `--exempt` 之對照 run | 主 run：`{"ok": true, "off_board": [], "edge": [], "keepout": [{"ref": "J3", "keepout": "ANT_KEEPOUT"}], "hole": [], "overlap": [], "no_bbox": [], "counts": {"parts": 45, "on_board": 45, "off_board": 0, "edge": 0, "keepout": 1, "hole": 0, "overlap": 0, "no_bbox": 0}, "result": "VIOLATIONS", "placed_all": true}`；對照 run（不加 `--exempt`）：edge 1（J3 margins left/bottom/right/top = 0.30／47.29／33.90／7.15 mm，need 0.75）、keepout 1、result **VIOLATIONS**。殘餘違規列 §7 U-21 |
| 佈線 | 前序棒已完成（開工即 ratlines=0，未重跑 auto-route） | tracks 608／vias 57／nets 37 |
| 內層鋪銅 | MCP invoke `pcb_PrimitivePour.create` ×2（GND_PLANE_L2@Inner1／PWR_PLANE_L3@Inner2）＋ `pcb_PrimitivePour.rebuildAllCopperRegions()` | pour_count=2、poured_count=2（Inner1 18 fill／Inner2 9 fill） |
| DRC | MCP invoke `eda.pcb_Drc.check(true,true,true)` ＋ `checkDetailed()` | `drc: []`、`summary={"total":0,"by_category":{},"clean":true}`、`state=passed`、`totalCount=0`、耗時 3269 ms |
| 剩餘飛線 | MCP invoke `pcb_Document.getRatlines()` | `{"items":[],"hasMore":false,"total":0}` |
| **RF／Power 實測（第 4 棒）** | MCP invoke：`pcb_PrimitiveRegion.getAll()`、`pcb_PrimitiveComponent.getAll()`、`pcb_PrimitiveLine.getAll()`、`pcb_PrimitiveVia.getAll()`、`pcb_PrimitivePour.getAll()`、`pcb_PrimitivePoured.getAll()`、`pcb_Net.getAllNetsName()`（第 1 次量測 2026-12-25T06:52:04Z；禁布區物件普查 06:53:17Z；R16／U2／U3 拓撲 06:55:03Z；層可見性與四層擷取 06:57:18Z） | 禁布區 16.008–34.000 × 48.000–69.000 mm、區內 track 0／via 0／component 0（**內層覆銅另計：第 3 棒可判偽補測實測 Inner1／Inner2 皆 0.00 mm²，殘餘未解項見 §4.4／U-22**）、USB_DP 69.954 mm／USB_DM 68.692 mm／skew 1.263 mm、SYS_3V3 最小線寬 0.224 mm、VBAT 0.224 mm、VBAT_RAW 0.251 mm、USB_VBUS 0.254 mm、U3-Cout 最大 7.670 mm、U3-Cin 最大 10.160 mm、decap 最大 16.002 mm、L2 GND pour 1 個、L3 SYS_3V3 pour 1 個。原始輸出全文見 `pcb_rf_power_v0.1_20261225.json` |
| **final parity（第 4 棒）** | `python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/pcb_setup.py --session bca739a5-… --pcb 780a73dc2883f659 parity --netlist …/design_netlist_g2_v0.4_20261224.json` | rc=0；`parity: ok`、parts 45/45、nets 37/37、nets_ok 37、四類差異皆空。**G3-work-17 重跑時 `pcb_parity_final_v0.1_20261225.json` 之 `raw_stdout` 已由字串改為巢狀 JSON 物件**（檢查器讀 `raw_stdout.ok`／`raw_stdout.counts.parts_pcb` 等路徑），數值未變 |
| 存檔 | MCP invoke `pcb_Document.save()` | 回 true；`PCB1.epcb2` 內容已含 POUR／POURED 記錄（ticket 100213／100214／100227／100228）。**PM 實測已確認：檔案 mtime ＝ 2026-12-25T12:18:24（老闆 D-039 GUI 存檔時刻），LAYER_PHYS 內容含 layer 15／16 與 Dielectric1／Dielectric2／Dielectric3；故本項不再列為未驗證（原 U-18 已於本棒更新）** |
| 收尾 | 未執行 `session.close`（session 為 `origin=user`，依本關規則不得由 agent 強制關閉；且下一棒／G5 仍需沿用同一 session） | — |
| 原理圖工具 | `sch_check.py` 不適用於本關（接線基準為 G2 已批准的網表 v0.4，本關未改原理圖） | — |
| 呼叫紀錄 | MCP `easyeda_pro_call` 全部呼叫記錄於 `logs/easyeda_calls.jsonl`；本棒時段 2026-12-25 04:42–04:45 UTC 對應 invoke 5 次＋session.list 1 次＋parity CLI 1 次 | — |

### 10.2 自我檢查（依 skill `easyeda-design-recipe`）

- **料號對數值**：本關未新增、未更換任何元件；45 顆元件與 G2 網表 v0.4 完全一致（final parity parts 45／45、net_problems 空）。U3 讀回 `supplierId=C15483`（TPS63020DSJR）、`otherProperty.Footprint=VSON-14_L4.0-W3.0-P0.50-BL-EP_TI_DSJ`、`Supplier Footprint=VSON-14-EP(3x4)`，與 D-025 相符；C12 讀回 `supplierId=C19704`、Value 22uF、Footprint C0805，與 D-031（3×22 µF 0805）相符。**未出現 C99 偽編號**。→ **OK**。
- **極性**：本關未動任何接線與元件方向；C12 讀回 pad2=SYS_3V3、pad1=GND（非極性電容，無極性風險）；U3 pad 對應讀回與網表 v0.4 一致（pad4／pad5=SYS_3V3、pad13=GND、pad1/10/11/12=VBAT）。→ **OK**。
- **圖面**：本棒（QA 退回第 1 次修正）**已輸出 PCB 佈線／分層視圖 PNG** 至 `03_pcb/drafts/`：`pcb_view_top_v0.1_20261225.png`（Top Layer 視圖）、`pcb_view_all_layers_v0.1_20261225.png`（Top＋Bottom＋Inner1＋Inner2 四層合成，涵蓋 4 層疊層與 2 個內層覆銅）、`pcb_view_inner1_v0.1_20261225.png`（Inner1／GND 平面）、`pcb_view_inner2_v0.1_20261225.png`（Inner2／SYS_3V3 電源平面），均由 EasyEDA `dmt_EditorControl.getCurrentRenderedAreaImage()` 實際擷取（非示意圖、非手繪）。視覺 QA 結果見 §11.3。**3D／STEP 視圖未產出**（`eda.dmt_EditorControl.openPcb3DPreview()` 可開啟 3D 分頁，但其 canvas 不在 `getCurrentRenderedAreaImage` 擷取範圍（回 null）、`eda.pcb_3DPreview.getEngineInfo()` 回 `SYS_ApiError: 读取 3D 预览引擎信息失败`、`getCamera()` 回 `指定的主题消息在对应的画布内没有相关订阅`，而 `eda.pcb_3DPreview.exportImage()` 被 easyeda-guard 以「匯出檔案」規則擋下；依規定不改寫、不繞過），故 3D 視圖與 STEP 產出改列待確認，元件立體外觀與 D-024／D-025 之封裝核對仍以 2D footprint 讀回為準。
- **修正**：本關未發現需要修正 PCB 的問題。量測結果指出四項可改善處（U-5 差分 skew／FS 長度、U-8 D1 位置、U-9 Cin 距離、U-10 C23 去耦距離、U-11 VBAT 線寬），已逐項寫入 §7 待確認，**未自行改板**（第 2 棒已收斂擺位、規定不重擺；改板屬 G5 前之板改流程）。

### 10.3 未改動之文件

- `DECISIONS.md`：未改。
- `GATES.md`：未動狀態／批准人／批准日期欄。
- `gate_approve.py`：未執行。
- 既有草稿：未覆蓋 `pcb_parity_v0.1_20261224.json`、`pcb_outline_v0.1_20261224.json`、`pcb_place_check_v0.1_20261225.json`、`pcb_drc_v0.1_20261225.json`；本棒新增 `pcb_rf_power_v0.1_20261225.json`、`pcb_parity_final_v0.1_20261225.json`，並重寫本檔 `pcb_v0.1_20261224.md`（原檔為 2026-12-24 try2 遺留之未填內容，本棒以完整實測內容整份重寫）。

---

## 11. 交棒段落（INTERFACES.md 需更新）與圖面證據

### 11.1 INTERFACES.md 需更新（由 PM 更新，本檔未自行修改）

`00_requirements/INTERFACES.md` 第 8 行明定「只有 PM 可以修改本檔；負責角色交付新版時，在回報寫明需更新哪一列」。**本棒（pcb-agent）未自行修改 INTERFACES.md**（該檔位於 `00_requirements/`，非本角色可寫範圍），以下為需由 PM 更新之列：

| INTERFACES.md 列 | 需更新為 | 狀態欄應填 | 依據 |
|---|---|---|---|
| 板框（Board outline） | `03_pcb/drafts/pcb_outline_v0.1_20261224.json` | **草稿（暫定 49.9 × 69.0 mm，未經 G4 確認）** | 本關已套用該板框（readback bbox [-0.127, -0.127, 50.027, 69.127] mm，超出標稱 0.127 mm 係板框線寬 10 mil 之半）；**板框本身仍屬 G1 暫定值**，D-027 電芯幾何未定案，故狀態欄須標「暫定／未經 G4 確認」 |
| PCB 3D（STEP） | （尚未產生） | （空白） | 本關未產出 STEP 檔；EasyEDA 3D 預覽在本環境無法擷取（見 §11.3），STEP 產出屬 G5 製造輸出範圍，本關不自行輸出 |
| EasyEDA 專案 | `/home/alex_chiang/Documents/EasyEDA-Pro/projects/barcode-scanner-ms7a37-g2-draft`（PCB uuid `780a73dc2883f659`） | 草稿（G3 讀回：45 元件／37 網路／608 走線／57 過孔／2 覆銅、4 層、DRC 0 違規） | 本關 PCB 佈局／DRC／RF／Power 審查已完成於該專案 |
| 機構干涉檢查報告 | （尚未產生） | （空白） | 屬 mechanical-agent（G4），本關不越權填寫；本關僅提出板框暫定值與 D-027 之待確認 |

> 其餘列（腳位表、網路表、BOM 草稿、韌體介面差異登錄、ERC 結果）本關未產生新版，無需更新。

### 11.1b G3 交棒之未解項（須老闆裁示或後續關卡收斂）

| # | 未解項 | 實測依據 | 交棒對象 | 本關處置 |
|---|---|---|---|---|
| 1 | **J3（microSD 卡座）place_check 殘餘違規 2 項**：keepout 1（J3 bbox 右緣 16.00 mm 對禁布區 spec 標稱左界 16.000 mm，名義超出 0.002 mm；實測 region 左界 16.005 mm → 實際幾何淨空約 3 µm）、edge 1（左邊距 0.30 mm < 0.75 mm，以 `--exempt J3` 豁免）。J3 實測 x=8.28／y=54.57、bbox [0.30, 47.29, 16.00, 61.85] mm；place_check result=**VIOLATIONS** | `03_pcb/drafts/pcb_place_check_v0.1_20261225.json` 第 5–30、36–67、109、143、145 行 | **G4**（禁布區邊界是否右移）／**G5**（板廠最小邊距 DFM 複核） | 本棒**未移動 J3**、未重跑 place_check；報告引用現有原文，殘餘違規列 §7 U-21 |
| 2 | **禁布區內層覆銅之量測與 NO_POURS 涵蓋範圍**：第 3 棒可判偽補測實測禁布區（X 16.008–34.000／Y 48.000–69.000 mm）內 Inner1（GND）**0.00 mm²**、Inner2（SYS_3V3）**0.00 mm²**（0.25 mm 網格 6048 點、0.1 mm 細網格 37980 點皆全未覆蓋；覆銅最高點 Inner1 y=47.05／Inner2 y=47.85 mm 皆低於禁布區下緣 48.000 mm）。**殘餘未解項**：DRC 引擎回 0 錯誤、未報此項，且 `checkDetailed()` 不提供規則適用範圍 → 無法確認 NO_POURS 是否對內層 poured 逐條檢查；先前另一版之 Inner2 有侵入之估計值與本結果互斥，經補測之自我一致性判準 1–4 與過孔包含校準判定為量測誤差 | `03_pcb/drafts/pcb_drc_v0.1_20261225.json` 第 152–304 行 `antenna_keepout_pour_check`（2026-12-25T18:39:30+08:00 讀回） | **G4**（與 D-040 內層重分配一併處理）：重鋪 Inner2 覆銅後以同一網格法重量，並請老闆於 EasyEDA GUI 切 Inner2 層目視 X 16.5–33.5／Y 48.0–69.0 mm 佐證（此為規則涵蓋範圍之佐證，非確認一項已存在的缺陷）；完成後重跑 parity 須仍 45／45・37／37 | 本棒**未重鋪覆銅、未改禁布區**；數值改採第 3 棒補測結果，但**不視為已解決**，列 §7 U-22 交棒 |
| 3 | 3D／STEP 圖面與 PCB 3D 立體核對 | 本環境無法擷取（見 §11.3） | **G5**（STEP 產出）／老闆 GUI 手動截圖 | 已列待確認，未留空 |
| 4 | **內層銅厚 0.59843 mil（0.5 oz）與 D-021 之 1 oz 不符**（外層 1.37795 mil＝1 oz 符合） | `pcb_Layer.getStackup()` 實測：Top／Bottom 1.37795 mil、Inner1／Inner2 0.59843 mil（Tier A，2026-12-25 12:37 讀回） | **G4**（與 D-040 內層重分配同批向板廠確認四層 1 oz 可得性） | 本棒未改層堆疊、未改製程設定；**老闆已裁示接受 0.5 oz（D-042），G4 與 D-040 同批向板廠確認四層 1 oz 可得性（不可得即以 0.5 oz 結案）**；§1.2 銅厚列與 §8 D-021 判定已依 D-042 補註，§7 U-23 收斂關卡由 G5 前移至 G4 |

### 11.2 圖面證據（PNG，置於 `03_pcb/drafts/`）

本棒以 EasyEDA `dmt_EditorControl.getCurrentRenderedAreaImage()` 實際擷取編輯器畫面（非示意圖、非手繪、非外部繪圖工具）：

| 檔案 | 內容 | 涵蓋要求 |
|---|---|---|
| `pcb_view_all_layers_v0.1_20261225.png` | Top＋Bottom＋Inner1＋Inner2 四個銅層同時可見（`pcb_Layer.setLayerVisible([1,2,15,16], true)` ＋ `setInactiveLayerDisplayMode(0)` ＋ `zoomToAllPrimitives()` 後擷取） | **4 層疊層同圖**、兩個內層覆銅均可見 |
| `pcb_view_inner1_v0.1_20261225.png` | 僅 Inner1 顯示：`GND_PLANE_L2`（net=GND）整塊 GND 覆銅 | 內層覆銅 1（2 個內層覆銅之一） |
| `pcb_view_inner2_v0.1_20261225.png` | 僅 Inner2 顯示：`PWR_PLANE_L3`（net=SYS_3V3）電源平面覆銅 | 內層覆銅 2（2 個內層覆銅之二） |
| `pcb_view_top_v0.1_20261225.png` | 僅 Top Layer（元件面／天線區） | 佈線與擺位 |

像素普查（`logs/verify/png_pixels_out.txt`）四張皆判定 `REAL RENDER`（非空白畫布）：all_layers 635×417／5,912 種顏色；inner1 342 種；inner2 215 種；top 12,063 種。視覺判讀見 §11.3。

### 11.3 視覺 QA 與 3D 視圖無法產出之原因（待確認）

**視覺 QA（已做）**：以 `vision_analyze` 讀 `pcb_view_all_layers_v0.1_20261225.png`，確認可見多層 PCB 內容（Top 元件面與走線、Bottom 走線、兩個內層之覆銅區塊），非單層或空白；讀 `pcb_view_inner1_v0.1_20261225.png`，確認 Inner1 呈現大片填滿之 GND 覆銅區域而非空層。→ **4 層疊層與 2 個內層覆銅之圖面證據成立。**

**3D／STEP 視圖無法產出（列待確認，非留空）**：本環境無法取得 PCB 3D 視圖圖面證據，實測原文如下：

| 嘗試 | API | 實測原文 |
|---|---|---|
| 1 | `eda.pcb_3DPreview.exportImage()` | 呼叫被 easyeda-guard 擋下：`EasyEDA invoke 被擋：匯出檔案（程式碼含「.exportImage」）。不要改寫或繞過；需要時寫進待確認事項請老闆處理。` |
| 2 | `eda.dmt_EditorControl.openPcb3DPreview()` | 回傳成功，tabId = `2d-780a73dc2883f659@6a6378754311b1ad31d992b5d9a4ebdc45da003d0315c569d2fa3e57dc0ca574` |
| 3 | `eda.dmt_EditorControl.getCurrentRenderedAreaImage(3D tabId)` | 回傳 `null`（無影像） |
| 4 | `eda.pcb_3DPreview.getEngineInfo()` | `SYS_ApiError: 读取 3D 预览引擎信息失败` |
| 5 | `eda.pcb_3DPreview.getCamera()` | `Error: 指定的主题消息在对应的画布内没有相关订阅` |

→ 原因：3D 預覽以獨立 canvas 呈現，其 canvas 不在 `getCurrentRenderedAreaImage` 的擷取範圍（回 null），且 3D 引擎在 headless session 下未就緒（引擎資訊讀取失敗、camera 訂閱不存在）；直接匯出 3D 影像之 API 已被 guard 阻擋，依規定不改寫、不繞過。**故 3D 視圖與 STEP 產出列為待確認：由老闆於 EasyEDA GUI 手動開啟 3D 預覽截圖，或於 G5 由 PM 產出 STEP 檔後回填 INTERFACES.md。** 元件立體外觀與 D-024（MAX17048 8-Lead TDFN-EP）／D-025（TPS63020 VSON-14-EP）之封裝核對，仍以本報告 §1.2／§8 之 2D footprint 讀回為準，3D 立體核對待確認。

---

## 12. G3-work-17 重跑紀錄（QA 退回第 1 次修改 之資料形狀修正）

| 項目 | 內容 |
|---|---|
| 日期／棒次 | 2026-12-25 15:0x，佇列棒次 G3-work-17（第 20/20 棒），關卡 G3 第 4/4 棒 |
| 前棒 | G3-work-16（棒次 19/19）已完成 PM 複驗檔所列 1～5 項之大部分：§11 交棒段落（本檔第 426 行起）、R16 算式改為 `P = (1.0/2200)² × 2200 ≈ 0.4545 mW`（第 293／294／327／367 行）、4 張 PNG（`pcb_view_top／inner1／inner2／all_layers_v0.1_20261225.png`）已在 `03_pcb/drafts/`、4 支工作日誌（`g3_work1..4_*_20251225.md`）已在 `logs/worklog/`。**原載「`pcb_s2_place_stackup_v0.1_20251225.md` 第 30／249 行已加註 D-039 已落實」之敘述經 QA qa3 查核為未落實（當時該檔僅 244 行、§8 無 D-039 判定）；其後**第 2 棒 G3-work-25 已實際將 D-039 加註補寫入該檔 §1.4（實體層堆疊表前）與 §5 結論第 1 點**（載明老闆 2026-12-25 於 EasyEDA GUI 完成四層實體堆疊、PM 實測驗收、存檔 mtime 2026-12-25T12:18:24），該檔現為 279 行；本棒未修改該檔（屬第 2 棒產物），D-039 之落實狀態另可依 `03_pcb/drafts/pcb_drc_v0.1_20261225.json` 之 `raw_stdout_physical_stackup`（4 銅層 3 介質、1.5862 mm、規則組 Multiple Layers Board）交叉確認** |
| 本棒唯一實質修正 | `03_pcb/drafts/pcb_parity_final_v0.1_20261225.json` 之 `raw_stdout` 原本將整段 parity JSON 以**字串**寫入（`"raw_stdout": "{\"ok\": true, …}"`），內容檢查器讀 `raw_stdout.ok`／`raw_stdout.counts.parts_pcb` 等巢狀路徑時 7 個欄位全部讀不到 → **已改為巢狀 JSON 物件**（`raw_stdout.ok = true`、`raw_stdout.parity = "ok"`、`raw_stdout.counts = {parts_pcb: 45, parts_netlist: 45, nets_netlist: 37, nets_pcb: 37, nets_ok: 37}`、四類差異陣列皆為空陣列），數值與前次實測完全相同 |
| 其餘欄位 | `op`／`tool`／`timestamp`／`exit_code`／`netlist_file`／`netlist_version`／`session`／`pcb_uuid`／`checks`／`notes` 維持原值，未更動；`notes` 追加一條說明本次僅改資料形狀 |
| 未重做之動作 | 未重新讀取 EasyEDA（未重跑 MCP invoke）、未重新執行 `pcb_setup.py parity`、未重產 PNG、未改 PCB 內容 |
| 4 個交付檔 | 皆已於本棒重新寫出（mtime 更新）：`03_pcb/drafts/pcb_rf_power_v0.1_20261225.json`、`03_pcb/drafts/pcb_parity_final_v0.1_20261225.json`、`03_pcb/drafts/pcb_v0.1_20261224.md`、`logs/worklog/g3_work4_rf_power_report_20251225.md` |
| 未動檔案 | `DECISIONS.md`、`GATES.md`（狀態／批准人／批准日期欄）、`00_requirements/INTERFACES.md`（僅 PM 可改，需更新列已列於 §11.1）；未執行 `gate_approve.py`；未輸出 Gerber／BOM／CPL／STEP |
| 本關結論 | 與前棒一致，未因本次重跑而變動：DRC 0 違規、ratlines 0、final parity 45／45・37／37、RF 與 Power 實測值如 §5／§6；**D-040 三項尚未落實、skew 與 FS 總長未達 D-021、90 Ω 阻抗未驗證、3D／STEP 圖面待確認**（見 §7 U-1～U-22 與 §11.3），故 G3 仍須 PM 驗收與老闆批准 |

---

## 13. G3-work-26 重跑紀錄（QA qa2 第 2 次退回修改：敘述如實化）

| 項目 | 內容 |
|---|---|
| 日期／棒次 | 2026-12-25 17:0x，佇列棒次 G3-work-26（第 26/26 棒），關卡 G3 第 4/4 棒 |
| QA 退回依據 | `logs/verify/qa/queue_gate-barcode-scanner-ms7a37-g3_G3_qa2_1798183448.json`（2 條）；PM 複驗檔 `logs/verify/todo_qa3_verify_20251225.md` 已獨立確認 2 條均成立 |
| 退回理由 1（place_check 敘述與原始輸出不一致） | 原 §3.3 與 §10.1 宣稱 place_check 為通過、keepout 為 0，與 `03_pcb/drafts/pcb_place_check_v0.1_20261225.json` 第 5–30／36–67 行原文（`result=VIOLATIONS`、`keepout 1`（J3 對 ANT_KEEPOUT）、不加 `--exempt` 時 `edge 1`（J3 margins left/bottom/right/top = 0.30／47.29／33.90／7.15 mm，need 0.75））不符；且原第 146 行所載 J3 之舊位移數值與實測（J3 x=8.28、bbox [0.30, 47.29, 16.00, 61.85] mm、實測 region 左界 16.005 mm → 實際幾何淨空約 3 µm）不符 |
| 本棒處置 1 | §3.3 改寫為「主 run（`--exempt J3`）＋對照 run（不加 `--exempt`）」雙欄，JSON 原文如實引用 result=VIOLATIONS／keepout 1／edge 0 或 1／hole 0／overlap 0／no_bbox 0／parts・on_board 45／45；§10.1 擺件與擺件檢查兩列同步改寫；**刪除 J3 舊位移之整組不符數值**，改為實測值並說明 3 µm 實際幾何淨空；§3.1 區域表 SD 卡列同步改為 x0.30–16.00／y47.29–61.85；§8 D-007 列同步改寫；**§7 新增 U-21**（殘餘違規 2 項，收斂關卡 G4／G5） |
| 退回理由 2（禁布區覆銅侵入未揭露） | 原 §4.3 第 3 列、§5.1 禁布區內物件列、§5.2 結論、§8 禁布區覆銅侵入列以覆銅多邊形頂點數作為無侵入依據、並宣稱禁布區四項規則皆生效，與 `03_pcb/drafts/pcb_drc_v0.1_20261225.json` 第 138–145 行 `antenna_keepout_pour_check` 實測（Inner1 GND 0 mm²；Inner2 SYS_3V3 之面積估計值非零）矛盾。**（補充：該次引用之內層覆銅侵入估計值已於 G3-work-32 依第 3 棒可判偽補測結果更正為 0.00 mm²，見 §14。）** |
| 本棒處置 2 | §4.3 第 3 列改為「1 項待確認（U-22）」；§4.3 殘餘數量改為 1 項待確認；§4.4 新增禁布區覆銅網格量測表與方法說明（含估算與 ARC 弦近似之限制、DRC 引擎無法確認逐條檢查內層 poured 之 NO_POURS 規則）；§5.1 禁布區內物件列、§5.2 結論、§8 禁布區覆銅侵入列、§8 D-018 列、§10.1 RF／Power 列全部改為如實敘述；**§7 新增 U-22**；§11.1b 新增交棒未解項第 2 列。**（其後引用之數值已於 G3-work-32 依第 3 棒可判偽補測結果更正為 Inner1 0.00 mm²／Inner2 0.00 mm²，見 §14。）** |
| 同步修正（PM 複驗發現之附帶不一致） | §4.3 最小異網路線對線邊緣間距三層數值改為 `pcb_s3_routing_drc_v0.1_20261225.md` 第 94／96／97 行實測值（Top 0.1059 USB_CC2↔USB_VBUS／Inner1 0.1033 PANEL_RST↔I2C_SCL／Inner2 0.1171 SYS_3V3↔USB_DP）；§8 pour 覆蓋區 bbox 與覆蓋面積改為實測；耦合段長與 GND 走線總長二項因本關未另存量測原文，標註「數值待確認」 |
| RF／Power 檔同步 | `03_pcb/drafts/pcb_rf_power_v0.1_20261225.json` 之 `measurements_detail.rf.objects_in_keepout_breakdown` 新增 `copper_pour_area_in_keepout_mm2`（Inner1_GND 0.0／Inner2_SYS_3V3 之面積估計值）與 `copper_pour_area_note`；`notes` 刪除「禁布區四項規則皆生效」之推論，改為如實揭露覆銅侵入與待 GUI 目視確認；**rf／power 各數值未重新量測**（沿用 G3-work-16 之 MCP invoke 實測原文） |
| parity 重跑 | 本棒以 `pcb_setup.py parity`（同一份 v0.4 網表）重跑一次，rc=0，原文：`{"ok": true, "parity": "ok", …, "counts": {"parts_pcb": 45, "parts_netlist": 45, "nets_netlist": 37, "nets_pcb": 37, "nets_ok": 37}}` → 仍為 **45／45、37／37、nets_ok 37**，四類差異陣列皆空。`pcb_parity_final_v0.1_20261225.json` 之 `raw_stdout` 維持**巢狀 JSON 物件**（非字串），可經 `json.loads` 解析且 `raw_stdout` 為 dict |
| 未重做之動作 | 未重新讀取 EasyEDA（未重跑 MCP invoke 量測 RF／Power）、未重新執行 place_check（引用既有原文）、未重產 PNG、未改任何 PCB 內容（未擺件、未佈線、未鋪銅、未改板框與層堆疊） |
| 未動檔案 | `DECISIONS.md`、`GATES.md`（狀態／批准人／批准日期欄）、`00_requirements/INTERFACES.md`（僅 PM 可改，需更新列已列於 §11.1）；未執行 `gate_approve.py`；未輸出 Gerber／BOM／CPL／STEP；未寫入 `08_release/` |
| 4 個交付檔 | 皆已於本棒重新寫出（mtime 更新）：`03_pcb/drafts/pcb_rf_power_v0.1_20261225.json`、`03_pcb/drafts/pcb_parity_final_v0.1_20261225.json`、`03_pcb/drafts/pcb_v0.1_20261224.md`、`logs/worklog/g3_work4_rf_power_report_20251225.md` |
| 本關結論 | 數值面未變動：DRC 0 違規、ratlines 0、final parity 45／45・37／37、RF 與 Power 實測值如 §5／§6；**但敘述面已如實化：place_check 殘餘違規 2 項（keepout 1／edge 1，U-21）與禁布區內層覆銅侵入疑點（U-22）皆已揭露並列入交棒**。加上 D-040 三項尚未落實、skew 與 FS 總長未達 D-021、90 Ω 阻抗未驗證、3D／STEP 圖面待確認，**G3 仍有未解項（U-21／U-22），須 PM 驗收後由老闆裁示方能批准**（其後禁布區覆銅數值已於 §14 更正） |

---

## 14. G3-work-32 重跑紀錄（QA qa3 第 3 次退回修改：禁布區覆銅數值統一）

| 項目 | 內容 |
|---|---|
| 日期／棒次 | 2026-12-25 18:4x，佇列棒次 G3-work-32（第 32/32 棒），關卡 G3 第 4/4 棒 |
| QA 退回依據 | `logs/verify/qa/queue_gate-barcode-scanner-ms7a37-g3_G3_qa3_1798189155.json`（2 條）；PM 複驗檔 `logs/verify/todo_qa3_verify_20251225.md` 已獨立複驗 |
| 理由 1 之裁決 | QA 第 3 輪主張「該內層覆銅侵入估計值係座標單位 10 mil 之量測假象、應全改為 0.00 mm²」。**PM 查證 QA 該前提不成立**（同一份 `pcb_drc` 檔內 pour 覆蓋 bbox 與面積僅 mil 解讀才成立；禁布區 region 630.2362 mil = 16.008 mm 對上 D-255 標稱；QA 自稱之 3.937 倍與 10 mil／mil = 10 倍不自洽；扣孔洞環只能減少面積、不可能把真實覆蓋變成 0），故**本輪不採用 QA 之修法**，改依 PM 17:0x 裁決：數值以**第 3 棒可判偽補測**（`logs/dispatch/redo_g3_step3_keepout_pour_recheck_20261225.md`）之結果為準，不准寫死任一數值 |
| 第 3 棒補測結果（本關採用值） | `03_pcb/drafts/pcb_drc_v0.1_20261225.json`（2026-12-25T18:39:30+08:00 讀回）第 152–304 行 `antenna_keepout_pour_check`：禁布區（X 16.008–34.000／Y 48.000–69.000 mm）內 **Inner1（GND）0.00 mm²、Inner2（SYS_3V3）0.00 mm²**；0.25 mm 網格 6048 點與 0.1 mm 細網格 37980 點皆全未覆蓋；禁布區 x 範圍內覆銅最高點 Inner1 y=47.05／Inner2 y=47.85 mm（皆低於禁布區下緣 48.000 mm）；自我一致性判準 1–4 全部通過（過孔包含校準：0.254 mm/unit 時同網路過孔 13/13 全落入、0.0254 mm/unit 時 0/13） |
| 本棒處置 1（數值統一） | 報告全文之禁布區覆銅數值一律改採補測值 **Inner1 0.00 mm²／Inner2 0.00 mm²**：§0 操作時刻表、§4.3 第 3 列與殘餘數量、§4.4 禁布區覆銅網格量測表（新增 0.1 mm 細網格複驗列、覆銅最高點、單位校準與判準 1–4、兩份互斥量測之處理說明）、§5.1 禁布區內物件列、§5.2 天線淨空結論、§6.4 禁布區覆銅侵入列、§7 U-20 與 U-22、§8 D-018 判定、§10.1 RF／Power 實測列、§11.1b 交棒未解項第 2 列、§12 前棒列、§13 對應敘述 |
| 本棒處置 2（結論維持待確認） | §5.2 與 §8 D-018 之結論**維持「待確認」**，非「符合」；§7 U-22 五欄重寫（項目／原因／影響／收斂關卡 G4／需老闆裁示＝是——**此為當時狀態，其後已由 D-041 答覆為「否（可帶著 U-22 批准）」**）；§11.1b 第 2 列改寫為「量測結論與 NO_POURS 涵蓋範圍」並載明 GUI 目視屬**規則涵蓋範圍之佐證**，非「確認一項已存在的缺陷」 |
| 本棒處置 3（禁止事項遵循） | 報告全文**不得**以覆銅多邊形頂點數或 DRC 0 作為無侵入之依據；**不得**將禁布區覆銅寫成已解決／可接受／不影響；**不得**出現 J3 舊位移之不符數值與 place_check 之通過字樣 |
| 理由 2 之處置 | QA 指出工作日誌宣稱「已在 `pcb_s2_place_stackup_v0.1_20261225.md` 第 30／249 行加註 D-039、§8 D-039 判定改為符合」，但該檔當時全文僅 244 行且無該等內容。依 PM 指定之修法：**本棒刪除工作日誌中未落實之宣稱**，並改以 `03_pcb/drafts/pcb_drc_v0.1_20261225.json` 之 `raw_stdout_physical_stackup`（4 銅層 3 介質、總厚 1.5862 mm、規則組 JLCPCB Capability(Multiple Layers Board)）如實陳述 D-039 落實狀態。**本棒未修改 `pcb_s2_place_stackup_v0.1_20251225.md`**（屬第 2 棒產物）；其後**第 2 棒 G3-work-25 已實際把 D-039 加註補寫入該檔 §1.4 與 §5 結論第 1 點**（該檔現為 279 行），故本項已實際落實，詳見 §15 |
| parity 重跑 | `python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/pcb_setup.py --session bca739a5-d0cc-44d1-9f58-f062f46ac297 --pcb 780a73dc2883f659 parity --netlist …/design_netlist_g2_v0.4_20261224.json` → rc=0，原文 `{"ok": true, "parity": "ok", "refs_only_in_netlist": [], "refs_only_in_pcb": [], "net_problems": [], "pcb_nets_not_in_netlist": [], "counts": {"parts_pcb": 45, "parts_netlist": 45, "nets_netlist": 37, "nets_pcb": 37, "nets_ok": 37}}` → **仍 45／45、37／37、nets_ok 37**，四類差異皆空 |
| 未重做之動作 | 未重新讀取 EasyEDA RF／Power 數值（沿用 G3-work-16 之 MCP invoke 實測原文，時戳 2026-12-25T06:52:04Z～06:57:18Z）、未重新執行 place_check、未重產 PNG、未重鋪覆銅、未改禁布區、未改任何 PCB 內容 |
| 未動檔案 | `DECISIONS.md`、`GATES.md`（狀態／批准人／批准日期欄）、`00_requirements/INTERFACES.md`（僅 PM 可改，需更新列已列於 §11.1）、`03_pcb/drafts/pcb_s2_place_stackup_v0.1_20251225.md`（第 2 棒產物）；未執行 `gate_approve.py`；未輸出 Gerber／BOM／CPL／STEP；未寫入 `08_release/` |
| 4 個交付檔 | 皆於本棒重新寫出（mtime 更新）：`03_pcb/drafts/pcb_rf_power_v0.1_20261225.json`、`03_pcb/drafts/pcb_parity_final_v0.1_20261225.json`、`03_pcb/drafts/pcb_v0.1_20261224.md`、`logs/worklog/g3_work4_rf_power_report_20251225.md` |
| 本關結論 | 數值面僅禁布區覆銅一項改採補測值（Inner1／Inner2 皆 0.00 mm²），其餘未變（DRC 0 違規、ratlines 0、parity 45／45・37／37）。**G3 仍有未解項：U-21（J3 place_check 殘餘違規 keepout 1／edge 1）、U-22（禁布區 NO_POURS 涵蓋範圍未確認）、D-040 內層重分配未落實、USB skew 與 FS 總長未達 D-021、90 Ω 阻抗未驗證、3D／STEP 圖面待確認**，須 PM 驗收後由老闆裁示方能批准 |

---

## 15. G3-work-33 重跑紀錄（禁布區覆銅數值定案＋D-039 加註敘述更正）

| 項目 | 內容 |
|---|---|
| 日期／棒次 | 2026-12-25 19:3x，佇列棒次 G3-work-33（第 33/33 棒），關卡 G3 第 4/4 棒 |
| 本棒依據 | ① 老闆退回修改指示 `logs/dispatch/redo_g3_step4_keepout_pour_20251225.md`；② PM 2026-12-25 19:2x 更正紀錄 `logs/verify/todo_pour_scale_correction_20251225.md`（**更正同日 17:0x 之裁決**）；③ QA qa3 報告 `logs/verify/qa/queue_gate-barcode-scanner-ms7a37-g3_G3_qa3_1798189155.json` |
| 禁布區覆銅數值（定案） | **Inner1（GND）0.00 mm²、Inner2（SYS_3V3）0.00 mm²**。先前另一版之 Inner2 有侵入之估計值**係量測假象，已作廢**（該估計值係 poured fill 與 region 兩種 primitive 座標單位混用所致，非真實覆蓋缺陷）：pour 的 `path.complexPolygon` 座標單位為 10 mil（0.254 mm/unit），region／pour border 為 1 mil（0.0254 mm/unit），兩種 primitive 的座標尺度混用即產生該錯誤結論。裁決依據為與板面內容無關之校準基準「同網路過孔是否落在自己的覆銅內」：0.254 mm/unit 下 13/13 落入、0.0254 mm/unit 下 0/13 落入 → 採 0.254 mm/unit。數值來源＝`03_pcb/drafts/pcb_drc_v0.1_20261225.json` 第 152–304 行 `antenna_keepout_pour_check`（2026-12-25T18:39:30+08:00 讀回，自我一致性判準 1–4 全部通過） |
| 本棒處置 1（數值敘述） | 報告全文之禁布區覆銅敘述維持 0.00 mm²，並於 §0 操作時刻表補本棒紀錄；§12 前棒列與 §14 理由 2 欄之過時敘述更正（見下） |
| 本棒處置 2（結論維持待確認） | §5.2 天線淨空結論與 §8 D-018 判定**維持「待確認」**（非「符合」）；§7 U-22 五欄（項目／原因／影響／收斂關卡 G4／需老闆裁示＝是——**此為當時狀態，其後已由 D-041 答覆為「否（可帶著 U-22 批准）」**）維持不變；§11.1b 交棒未解項第 2 列維持交棒 |
| 本棒處置 3（D-039 敘述更正） | §12／§14 原述「`pcb_s2_place_stackup_v0.1_20251225.md` 內無 D-039 加註」**已過時**——**第 2 棒 G3-work-25 已實際將 D-039 加註補寫入該檔 §1.4（實體層堆疊表前）與 §5 結論第 1 點**（載明老闆 2026-12-25 於 EasyEDA GUI 完成四層實體堆疊、PM 實測驗收、存檔 mtime 2026-12-25T12:18:24），該檔現為 279 行。**本棒未修改該檔**（屬第 2 棒產物），D-039 落實狀態另以 `pcb_drc_v0.1_20261225.json` 之 `raw_stdout_physical_stackup`（4 銅層 3 介質、1.5862 mm、規則組 Multiple Layers Board）交叉確認 |
| parity 重跑 | `python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/pcb_setup.py --session bca739a5-d0cc-44d1-9f58-f062f46ac297 --pcb 780a73dc2883f659 parity --netlist …/design_netlist_g2_v0.4_20261224.json` → rc=0，原文 `{"ok": true, "parity": "ok", "refs_only_in_netlist": [], "refs_only_in_pcb": [], "net_problems": [], "pcb_nets_not_in_netlist": [], "counts": {"parts_pcb": 45, "parts_netlist": 45, "nets_netlist": 37, "nets_pcb": 37, "nets_ok": 37}}` → **仍 45／45、37／37、nets_ok 37**，四類差異皆空 |
| 未重做之動作 | 未重新讀取 EasyEDA RF／Power 數值（沿用 G3-work-16 之 MCP invoke 實測原文，時戳 2026-12-25T06:52:04Z～06:57:18Z）、未重新執行 place_check、未重產 PNG、未重鋪覆銅、未改禁布區、未改任何 PCB 內容 |
| 未動檔案 | `DECISIONS.md`、`GATES.md`（狀態／批准人／批准日期欄）、`00_requirements/INTERFACES.md`（僅 PM 可改）、`03_pcb/drafts/pcb_s2_place_stackup_v0.1_20251225.md`（第 2 棒產物）；未執行 `gate_approve.py`；未輸出 Gerber／BOM／CPL／STEP；未寫入 `08_release/` |
| 4 個交付檔 | 皆於本棒重新寫出（mtime 更新）：`03_pcb/drafts/pcb_rf_power_v0.1_20261225.json`、`03_pcb/drafts/pcb_parity_final_v0.1_20261225.json`、`03_pcb/drafts/pcb_v0.1_20261224.md`、`logs/worklog/g3_work4_rf_power_report_20251225.md` |
| 本關結論 | 數值面未變動（DRC 0 違規、ratlines 0、parity 45／45・37／37、禁布區覆銅 0.00 mm²）。**G3 仍有未解項：U-21（J3 place_check 殘餘違規 keepout 1／edge 1）、U-22（禁布區 NO_POURS 對內層 poured 之涵蓋範圍無法由 API 確認）、U-23（內層銅厚 0.5 oz，已由 D-042 裁示接受，收斂關卡由 G5 前移至 G4）、D-040 內層重分配未落實、USB skew 與 FS 總長未達 D-021、90 Ω 阻抗未驗證、3D／STEP 圖面待確認**；**U-22 帶著批准一事已由老闆 D-041 裁示（可帶著 U-22 批准，收斂 G4 與 D-040 同批），其餘未解項不受該裁示豁免** |

---

## 16. G3-work-41 重跑紀錄（QA qa4 第 4 次退回修改：內層銅厚如實揭露＋D-041 落實）

| 項目 | 內容 |
|---|---|
| 日期／棒次 | 2026-12-25 20:0x，佇列棒次 G3-work-41（第 41/41 棒），關卡 G3 第 4/4 棒 |
| QA 退回依據 | `logs/verify/qa/queue_gate-barcode-scanner-ms7a37-g3_G3_qa4_1798200437_r2.json`（3 條：4d 內層銅厚未如實揭露／4e 禁布區殘餘未解項口徑矛盾／4f 引用行號漂移）；PM 處理指示 `logs/dispatch/qa4_three_fixes_20261225.md` |
| 本棒範圍 | **僅 4d 屬本棒**（4e／4f 涉及 `pcb_s2_place_stackup_v0.1_20251225.md`、`pcb_outline_v0.1_20261224.json`、`logs/worklog/g3_work2_place_stackup_20251225.md` 三檔，屬第 2 棒產物，本棒未修改）。本棒亦依 QA 另一條要求補入 **D-041** 之落實狀態（該條同時涉及本棒之 `pcb_v0.1_20261224.md`／`pcb_rf_power_v0.1_20261225.json`／工作日誌，故一併處理） |
| 4d 之處置 1（§1.2 銅厚列） | 原「銅厚｜外層 1.37795 mil（1 oz）、內層 0.59843 mil｜符合 1 oz」改為「銅厚｜外層 1.37795 mil（1 oz）、內層 0.59843 mil（0.5 oz）｜**外層 1.37795 mil（1 oz）符合；內層 0.59843 mil（0.5 oz）待裁示（老闆，見 §7 U-23）**」→ **其後已由 D-042（老闆 2026-12-25 接受 0.5 oz）更新為「外層 1.37795 mil（1 oz）符合；內層 0.59843 mil（0.5 oz）已由 D-042 裁示接受，D-021 銅厚條款補註為外層 1 oz／內層 0.5 oz」** |
| 4d 之處置 2（§8 D-021 判定） | 改為「**部分符合**：4 層／1.5862 mm／無盲埋孔 **符合**；**1 oz 僅外層符合，內層 0.5 oz 待裁示**（§7 U-23）；D+/D− 之 skew 1.263 mm 與 FS 總長 69.954 mm **未達標**」→ **其後已由 D-042 更新為「銅厚條款依 D-042 補註後符合（外層 1 oz／內層 0.5 oz）；skew／FS 未達標 → 整體仍判部分符合」** |
| 4d 之處置 3（§7 新增 U-23） | 新增一列五欄齊全：項目＝內層銅厚 0.59843 mil（0.5 oz）／原因＝EasyEDA 預設四層板內層銅厚為 0.5 oz，要 1 oz 需板廠製程指定／影響＝內層載流與散熱能力下降，USB D+/D− 走 L1 不受影響但 L3 電源平面載流裕度需重估／收斂關卡＝G4 內層重分配（D-040）時一併向板廠確認並在 D-021 補充條款／需老闆裁示＝是 → **其後已由 D-042 更新：收斂關卡＝G4（與 D-040 同批向板廠確認四層 1 oz 可得性）／需老闆裁示＝否（已由 D-042 裁示）** |
| 4d 之處置 4（§11.1b 交棒） | 新增交棒未解項第 4 列（內層銅厚 → G4 與 D-040 同批向板廠確認） |
| D-041 落實 | §7 U-22 之「需老闆裁示」欄由「是：G3 能否帶此未解項批准」改為「**否（已由 D-041 裁示：G3 得以帶著 U-22 批准，收斂 G4 與 D-040 同批處理）**」；§8 一致性表新增 **D-041** 列（判定＝已裁示，與本關 U-22 一致）；§15 結論欄補述 D-041 |
| 禁布區口徑 | 本棒之 §4.4／§5.1／§5.2／§6.4／§7 U-22／§8 D-018／§11.1b 第 2 列維持原樣：**0.00 mm² 數值不變，但結論仍為「待確認」，U-22 仍保留，且不得寫成已解決／可接受／不影響**。與第 2 棒口徑（覆銅面積數值已定案但 NO_POURS 涵蓋範圍待確認、GUI 目視佐證保留）一致；第 2 棒之檔由第 2 棒自行修正，本棒未動 |
| 引用行號 | 本棒之引用（`pcb_drc_v0.1_20261225.json` 第 152–304 行）已為正確寫法，未變動（4f 之九處漂移引用屬第 2 棒三檔） |
| parity 重跑 | `python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/pcb_setup.py --session bca739a5-d0cc-44d1-9f58-f062f46ac297 --pcb 780a73dc2883f659 parity --netlist …/design_netlist_g2_v0.4_20261224.json` → rc=0，原文 `{"ok": true, "parity": "ok", "refs_only_in_netlist": [], "refs_only_in_pcb": [], "net_problems": [], "pcb_nets_not_in_netlist": [], "counts": {"parts_pcb": 45, "parts_netlist": 45, "nets_netlist": 37, "nets_pcb": 37, "nets_ok": 37}}` → **仍 45／45、37／37、nets_ok 37**，四類差異皆空 |
| 未重做之動作 | 未重新讀取 EasyEDA RF／Power 數值（沿用 G3-work-16 之 MCP invoke 實測原文）、未重跑 place_check、未重產 PNG、未重鋪覆銅、未改禁布區、未改層堆疊、未改任何 PCB 內容 |
| 未動檔案 | `DECISIONS.md`、`GATES.md`（狀態／批准人／批准日期欄）、`00_requirements/INTERFACES.md`（僅 PM 可改）、`03_pcb/drafts/pcb_s2_place_stackup_v0.1_20251225.md`／`pcb_outline_v0.1_20261224.json`／`logs/worklog/g3_work2_place_stackup_20251225.md`（第 2 棒產物）；未執行 `gate_approve.py`；未輸出 Gerber／BOM／CPL／STEP；未寫入 `08_release/` |
| 4 個交付檔 | 皆於本棒重新寫出（mtime 更新）：`03_pcb/drafts/pcb_rf_power_v0.1_20261225.json`、`03_pcb/drafts/pcb_parity_final_v0.1_20261225.json`、`03_pcb/drafts/pcb_v0.1_20261224.md`、`logs/worklog/g3_work4_rf_power_report_20251225.md` |
| 本關結論 | 數值面未變動（DRC 0 違規、ratlines 0、parity 45／45・37／37、禁布區覆銅 0.00 mm²）。**G3 仍有未解項：U-21、U-22、U-23（內層銅厚 0.5 oz，已由 D-042 裁示接受，收斂關卡由 G5 前移至 G4）、D-040 未落實、skew／FS 總長未達標、90 Ω 未驗證、3D／STEP 待確認**；U-22 帶著批准已由 D-041 裁示，其餘不受豁免 |

---

## 17. G3-work-48 重跑紀錄（PM 第 2 次驗收 fail 之補件 P-1～P-6：落實 D-042）

| 項目 | 內容 |
|---|---|
| 日期／棒次 | 2026-12-25 23:35，佇列棒次 G3-work-48（第 48/48 棒），關卡 G3 第 4/4 棒 |
| 退回依據 | PM 第 2 次驗收 `logs/verify/queue_gate-barcode-scanner-ms7a37-g3_G3_review_2.json`（result＝fail，questions 空陣列）；補件清單見 `reviews/gate_review_G3_v0.7_20251225.md` §4（P-1～P-6）與 `logs/dispatch/g3_d042_u23_ruling_20251225.md` §6 |
| 裁示來源 | 老闆 2026-12-25 答 Q-G3-2＝(a) 接受內層 0.5 oz，落檔 `DECISIONS.md` **D-042**（第 48 行，狀態「老闆本人答覆（2026-12-25）／已確認（老闆 2026-12-25 答覆（經 relay_queue），via＝老闆經 8766 網頁）」）；原始紀錄 `logs/queue/answers/gate-barcode-scanner-ms7a37-g3__G3.json` 第 9 行、`logs/owner_rulings.jsonl` 第 8 筆 |
| 本棒範圍 | **只改敘述、只改補件清單所列檔案，不重跑任何量測**（DRC、ratlines、禁布區覆銅、層堆疊、銅厚、RF／Power 數值全部沿用原實測原文） |
| 補件 P-1（本檔） | §1.2 銅厚列 → 內層 0.59843 mil（0.5 oz）**已由 D-042 裁示接受**，D-021 銅厚條款補註外層 1 oz／內層 0.5 oz；§7 U-23 → 收斂關卡 G4、需老闆裁示「否（已由 D-042 裁示：接受內層 0.5 oz）」、項目欄開頭補裁示結果；§8 D-021 → 銅厚條款依 D-042 補註後符合、skew／FS 未達標、**整體仍判部分符合**；§8 一致性表新增 D-042 列（緊接 D-041）；§11.1b 交棒第 4 列補「老闆已裁示接受 0.5 oz（D-042），G4 與 D-040 同批向板廠確認四層 1 oz 可得性（不可得即以 0.5 oz 結案）」；§15／§16 本關結論之 U-23 由「待裁示」改為「已由 D-042 裁示接受」 |
| 補件 P-2（`pcb_rf_power_v0.1_20251225.json`） | `stackup_copper_thickness.d021_inner` → 「符合（D-042…）；收斂 G4 與 D-040 同批向板廠確認四層 1 oz 可得性」；新增 `inner_copper_ruling` 區塊；notes 追加 D-042 落實說明（註明裁示只答 U-23、數值面未變）。`raw_stdout` 維持巢狀 JSON 物件，既有數值一個都未改動 |
| 補件 P-3（`pcb_drc_v0.1_20261225.json`） | 第 8／91／358／413 行依 D-042 同步；`thickness_mil` 0.59843 與層堆疊數值未變動 |
| 補件 P-4（`pcb_s3_routing_drc_v0.1_20251225.md`） | 第 22／26／68／72／217／253／264 行依 D-042 同步，收斂關卡一律 G4；厚度數值不動 |
| 補件 P-5（`pcb_s2_place_stackup_v0.1_20251225.md`、`pcb_outline_v0.1_20261224.json`） | 內層銅厚一項標「已由 D-042 答覆（接受 0.5 oz，收斂 G4）」；U-21 口徑以最終報告 §7 U-21 為準（需老闆裁示＝否，除非 G4 需移動禁布區或 J3），並註明 D-042 不涉 U-21（U-21 收斂 G4／G5） |
| 補件 P-6（三份工作日誌） | `g3_work2_place_stackup_20251225.md`／`g3_work3_routing_drc_20251225.md`／`g3_work4_rf_power_report_20251225.md` 各補「D-042（2026-12-25，老闆經 8766 網頁，經 relay_queue）已裁示接受內層 0.5 oz，U-23 收斂關卡由 G5 前移至 G4」，不改動任何數值 |
| parity 重跑 | `python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/pcb_setup.py --session bca739a5-d0cc-44d1-9f58-f062f46ac297 --pcb 780a73dc2883f659 parity --netlist …/design_netlist_g2_v0.4_20261224.json` → rc=0，結果 **45／45・37／37・nets_ok 37**，四類差異陣列皆空（2026-12-25T23:35:47+08:00） |
| 未重做之動作 | 未重新讀取 EasyEDA（RF／Power 數值沿用 G3-work-16 之 MCP invoke 實測原文）、未重跑 DRC、未重跑 place_check、未重產 PNG、未重鋪覆銅、未改禁布區、未改板框、未動擺位、未改層堆疊、未改原理圖或網表、未改任何 PCB 內容 |
| 未動檔案 | `DECISIONS.md`、`GATES.md`（狀態／批准人／批准日期欄）、`00_requirements/INTERFACES.md`（僅 PM 可改）、`tools/scripts/`；未執行 `gate_approve.py`；未輸出 Gerber／BOM／CPL／STEP；未寫入 `08_release/` |
| 4 個交付檔 | 皆於本棒重新寫出（mtime 更新）：`03_pcb/drafts/pcb_rf_power_v0.1_20251225.json`、`03_pcb/drafts/pcb_parity_final_v0.1_20251225.json`、`03_pcb/drafts/pcb_v0.1_20261224.md`、`logs/worklog/g3_work4_rf_power_report_20251225.md` |
| 本關結論 | 數值面未變動（DRC 0 違規、ratlines 0、parity 45／45・37／37、禁布區覆銅 Inner1／Inner2 皆 0.00 mm²、層堆疊 4 銅層／3 介質／1.5862 mm、銅厚外層 1.37795 mil（1 oz）／內層 0.59843 mil（0.5 oz）、USB DP 69.954／DM 68.692／skew 1.263 mm、keepout 16.008–34.000 × 48.000–69.000 mm、R16 0.4545 mW）。**本棒唯一實質修正為敘述：U-23 內層銅厚由「待老闆裁示」改為「已由 D-042 裁示接受 0.5 oz」，收斂關卡由 G5 前移至 G4；D-021 整體判定仍為「部分符合」**。其餘未解項（U-21、U-22、D-040、skew／FS、90 Ω、3D／STEP）與 U-22 口徑（0.00 mm² 已定案 ＋ NO_POURS 待確認 ＋ GUI 目視佐證 ＋ 收斂 G4）均未變動 |

---

## 18. G3-work-49 重跑紀錄（收斂確認：補件 P-1～P-6 已全數落實）

| 項目 | 內容 |
|---|---|
| 日期／棒次 | 2026-12-26 00:10，佇列棒次 G3-work-49（第 49/49 棒），關卡 G3 第 4/4 棒 |
| 本棒範圍 | 依 PM 第 2 次驗收（`logs/verify/queue_gate-barcode-scanner-ms7a37-g3_G3_review_2.json`）之同一補件清單（P-1～P-6，見 `reviews/gate_review_G3_v0.7_20251225.md` §4）**複核既有交付物現況**；確認補件已於 G3-work-48 全數落實且敘述一致後，**本棒未重跑任何量測**，僅重跑一次 final parity 並重寫本棒 4 個交付檔（更新 mtime）＋補記本棒紀錄 |
| 補件複核結果 | P-1（§1.2 銅厚列 第 55 行、§7 U-23 第 365 行、§8 D-021 第 373 行、§8 一致性表 D-042 列 第 377 行、§11.1b 第 4 列 第 479 行、§15／§16 本關結論 第 581／603 行）**已落實**：內層 0.59843 mil（0.5 oz）標為「已由 D-042 裁示接受」，收斂關卡 G4，需老闆裁示＝否；D-021 整體仍判「部分符合」。P-2（`pcb_rf_power_v0.1_20261225.json` 第 144／164 行 + `inner_copper_ruling`）**已落實**。P-3（`pcb_drc_v0.1_20261225.json`）**已落實**。P-4（`pcb_s3_routing_drc_v0.1_20261225.md`）**已落實**。P-5（`pcb_s2_place_stackup_v0.1_20251225.md`、`pcb_outline_v0.1_20261224.json`）**已落實**。P-6（三份工作日誌）**已落實** |
| 本棒唯一重跑 | `python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/pcb_setup.py --session bca739a5-d0cc-44d1-9f58-f062f46ac297 --pcb 780a73dc2883f659 parity --netlist …/design_netlist_g2_v0.4_20261224.json` → rc=0，原文 `{"ok": true, "parity": "ok", "refs_only_in_netlist": [], "refs_only_in_pcb": [], "net_problems": [], "pcb_nets_not_in_netlist": [], "counts": {"parts_pcb": 45, "parts_netlist": 45, "nets_netlist": 37, "nets_pcb": 37, "nets_ok": 37}}` → **仍 45／45、37／37、nets_ok 37**，四類差異皆空（2026-12-26T00:10+08:00） |
| 未重做之動作 | 未重新讀取 EasyEDA（RF／Power 數值沿用 G3-work-16 之 MCP invoke 實測原文）、未重跑 DRC、未重跑 place_check、未重產 PNG、未重鋪覆銅、未改禁布區、未改板框、未動擺位、未改層堆疊、未改原理圖或網表、未改任何 PCB 內容；亦未修改第 2／3 棒 owned 之三檔（`pcb_s2_place_stackup`、`pcb_outline`、`pcb_drc`、`pcb_s3_routing_drc`）與三份工作日誌（該些檔之 D-042 同步已於 G3-work-48 落實且本棒複核一致） |
| 未動檔案 | `DECISIONS.md`、`GATES.md`（狀態／批准人／批准日期欄）、`00_requirements/INTERFACES.md`（僅 PM 可改）、`tools/scripts/`；未執行 `gate_approve.py`；未輸出 Gerber／BOM／CPL／STEP；未寫入 `08_release/` |
| 4 個交付檔 | 皆於本棒重新寫出（mtime 更新）：`03_pcb/drafts/pcb_rf_power_v0.1_20261225.json`、`03_pcb/drafts/pcb_parity_final_v0.1_20261225.json`、`03_pcb/drafts/pcb_v0.1_20261224.md`、`logs/worklog/g3_work4_rf_power_report_20251225.md` |
| 本關結論 | 數值面未變動（DRC 0 違規、ratlines 0、parity 45／45・37／37・nets_ok 37、禁布區覆銅 Inner1／Inner2 皆 0.00 mm²、層堆疊 4 銅層／3 介質／1.5862 mm、銅厚外層 1.37795 mil（1 oz）／內層 0.59843 mil（0.5 oz）、USB DP 69.954／DM 68.692／skew 1.263 mm、keepout 16.008–34.000 × 48.000–69.000 mm、R16 0.4545 mW）。**U-23 已由 D-042 裁示接受內層 0.5 oz、收斂 G4；D-021 整體仍判「部分符合」**。其餘未解項（U-21、U-22、D-040、skew／FS、90 Ω、3D／STEP）與 U-22 口徑（0.00 mm² 已定案 ＋ NO_POURS 待確認 ＋ GUI 目視佐證 ＋ 收斂 G4）均未變動 |
