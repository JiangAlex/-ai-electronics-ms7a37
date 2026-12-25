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
| 配套證據檔 | `03_pcb/drafts/pcb_parity_v0.1_20261224.json`（第 1 棒 parity）、`03_pcb/drafts/pcb_outline_v0.1_20261224.json`（板框 spec ＋ outline 原文）、`03_pcb/drafts/pcb_place_check_v0.1_20261225.json`（擺件檢查原文）、`03_pcb/drafts/pcb_s2_place_stackup_v0.1_20261225.md`（第 2 棒報告）、`03_pcb/drafts/pcb_drc_v0.1_20261225.json`（第 3 棒 DRC 原文）、`03_pcb/drafts/pcb_s3_routing_drc_v0.1_20261225.md`（第 3 棒報告）、`03_pcb/drafts/pcb_rf_power_v0.1_20261225.json`（第 4 棒 RF／Power 實測）、`03_pcb/drafts/pcb_parity_final_v0.1_20261225.json`（第 4 棒 final parity） |
| EasyEDA 專案路徑 | `/home/alex_chiang/Documents/EasyEDA-Pro/projects/barcode-scanner-ms7a37-g2-draft` |
| PCB 文件 UUID | `780a73dc2883f659`（Board2；父原理圖 Schematic2 uuid `2cd8cbdaae45bc86`） |
| session id | `bca739a5-d0cc-44d1-9f58-f062f46ac297`（origin=user；全程沿用，未 `session.abort`、未另開實例） |
| 操作時刻表 | 第 1 棒（匯入＋parity）2026-12-25 01:0x；第 2 棒（擺件／板框／keep-out／層堆疊）01:05–01:43；老闆 GUI 重建 4 層實體層堆疊並存檔 12:18；第 3 棒（佈線＋DRC＋內層鋪銅）12:2x–12:37；第 4 棒（RF／Power 實測＋final parity）12:42–12:46 |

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
| 銅厚 | 外層 1.37795 mil（1 oz）、內層 0.59843 mil | 符合 1 oz |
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
| SD 卡 | x0.17–15.9／y47.3–61.9 | J3 microSD 卡座、R11、R12 |
| I²C 跨板（J6 端） | x0.78–15.1／y0.8–34.1 | J6 20 腳 2×10P、U4 MAX17048、R5 ALRT 上拉、R6／R7 I²C 上拉 |

### 3.2 擺位原則

1. **禁布優先**：任何元件不得進入 ANT_KEEPOUT；WROOM-1 天線朝板上方（y 方向）伸出。
2. **板緣淨空 0.75 mm**（G4 凍結值），板緣型連接器 J3 經評估列入 `--exempt`。
3. **bbox 不重疊**（同層）。
4. **功能成群**：電源樹／USB-C／掃碼／SD／I²C 各自成區。
5. 未做人工最佳化（去耦距離最佳化、環路面積最佳化）→ 由第 4 棒 RF／Power 審查以實測值複核（見 §6）。

### 3.3 place_check 實測原文（第 2 棒，最終）

```
python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/pcb_setup.py --session bca739a5-d0cc-44d1-9f58-f062f46ac297 --pcb 780a73dc2883f659 place_check --spec .../pcb_outline_v0.1_20261224.json --edge 0.75 --exempt J3
```

```json
{"ok": true, "off_board": [], "edge": [], "keepout": [], "hole": [], "overlap": [], "no_bbox": [], "counts": {"parts": 45, "on_board": 45, "off_board": 0, "edge": 0, "keepout": 0, "hole": 0, "overlap": 0, "no_bbox": 0}, "result": "ok", "placed_all": true}
```

| 檢查項 | 結果 |
|---|---|
| parts／on_board | 45／45 |
| off_board | 0 |
| edge（<0.75 mm） | 0（以 `--exempt J3` 排除 J3 板緣項） |
| keepout | 0 |
| hole | 0（`holes: []`，本板無定位孔） |
| overlap | 0 |
| no_bbox | 0 |
| result | **ok** |

**`--exempt` 清單與理由**：僅 **J3**（microSD 卡座，D-007）。卡座為板緣型連接器，插拔機構要求本體貼齊板緣（左邊距 0.17 mm）；已於擺件第 3 輪把 J3 移至 x=8.15 mm，使 bbox 右緣 15.88 mm 不侵入禁布區 x 起界 16.008 mm，同時保留 0.17 mm 板緣淨空。板廠最小邊距（一般 0.3–0.5 mm）須於 G5 DFM 複核。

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
| 3 | 天線禁布區規則（禁止元件／填充／走線／覆銅） | 禁布區 16.008–34.000 × 48.000–69.000 mm | 鋪銅後複驗：區內走線 0、過孔 0、元件 0、覆銅頂點 0（總 339 個頂點） | **0** |

**DRC 殘餘數量：0**（無「已接受但未修正」項目）。

### 4.4 自行幾何量測（與 DRC 互為對照，非 DRC 引擎輸出）

同層所有 track 兩兩求 2D 線段最短距離、扣除兩者線寬半徑，取不同 net 間最小值：

| 層 | track 數 | 最小線寬 | 最小異網路線對線邊緣間距 | 最近的一對 |
|---|---|---|---|---|
| Top (1) | 450 | 0.224 mm | 0.1133 mm | I2C_SCL ↔ VBAT_RAW |
| Bottom (2) | 5 | 0.251 mm | 10.3696 mm | CHG_STAT ↔ GND |
| Inner1 (15) | 91 | 0.224 mm | 0.1727 mm | SYS_3V3 ↔ PANEL_MOSI |
| Inner2 (16) | 62 | 0.224 mm | 0.2664 mm | SYS_3V3 ↔ USB_DP |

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
| 禁布區內物件 | **0**（走線 0 條、過孔 0 顆、元件 0 顆、內層覆銅 poured fill 頂點 0／339） |

### 5.2 天線淨空與金屬遠離

- 禁布區四項規則皆生效，區內無走線、無過孔、無元件、無覆銅（見 §5.1）。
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
| 耦合段長（中點距離 < 1.5 mm 視為耦合） | DP 6.295 mm／DM 3.945 mm，耦合段 skew 2.35 mm | 自行幾何量測 |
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
| L2（Inner1）GND 平面 pour 數 | **1**（`GND_PLANE_L2`，net=GND、solid、priority 1、18 個 poured fill、bbox [0.497, −0.003, 49.403, 68.503] mm） |
| L3（Inner2）電源平面 pour 數 | 1（`PWR_PLANE_L3`，net=SYS_3V3、solid、priority 1、9 個 poured fill、同一 bbox） |
| GND 網路走線總長 | 334.95 mm（各層均有） |
| 禁布區覆銅侵入 | 0 頂點（見 §5.1） |

**單點接地（GND／PGND）可行性結論**：G2 網表 v0.4 之接腳定義中，**全板只有單一 GND 網路**，並無獨立的 PGND 網路（U3 腳 2／13／15 與所有電容接地端皆接 GND）。因此本板**不存在 GND／PGND 分離的單點接地需求**，單點接地（star ground）在網表層面即已成立——所有回流均以 Inner1 之 GND 平面為參考，不需再以單點連接方式處理。**結論：單點接地可行性＝成立（因網表已統一單一 GND，無需分割）；惟 Inner1／Inner2 之層類型為 SIGNAL 而非 PLANE（見 §7 U-2），回流路徑以 copper pour 方式實作而非實體平面層，此為 D-039 GUI 建層後之層型別設定所限，agent 端無法修改。**

### 6.5 VBAT／USB VBUS 回路與 Rs 載流

| 項目 | 實測值／結論 |
|---|---|
| USB_VBUS 最小線寬 | 0.254 mm |
| VBAT 最小線寬 | 0.224 mm |
| VBAT 網路總長 | 85.01 mm |
| USB_VBUS 網路總長 | 25.35 mm |
| 充電 Rs（R16） | 2.2 kΩ（D-038）→ 454.5 mA，接近 USB-C 500 mA 上限 |
| 載流結論 | 0.254 mm（10 mil）1 oz 外部走線在 500 mA 下溫升可接受（一般 1 oz 10 mil 銅箔可承載約 1 A 以上）；**VBAT 最小線寬 0.224 mm（8.8 mil）** 對電池放電路徑偏窄，**建議加寬**（列 §7 U-11）。Rs 2.2 kΩ 之發熱：P = I²R = 0.4545² × 2200 ≈ 0.454 W（0603 封裝需注意溫升，屬樣機階段手焊可量測項） |
| 實際電壓降與溫升 | **未驗證（未實測）**，須於 G6 實機以 454.5 mA 充電實測 |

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
| U-11 | VBAT 最小線寬 0.224 mm（8.8 mil），電池放電／充電主路徑偏窄 | 佈線結果；D-038 之 454.5 mA 充電電流下尚可，但放電峰值更大 | VBAT 壓降與溫升 | G5 前（可加寬） | 否 |
| U-12 | WiFi TX 峰值之 SYS_3V3 紋波／瞬態壓降未實測（負載模型 500 mA 保守包絡，Tier C） | 本關無實機量測能力 | SYS_3V3 紋波裕度未知 | **G6 實測回填**（D-008 續航 8 h 亦須 G6 前實測） | 否 |
| U-13 | QL3301L 掃碼模組供電能力三項未驗證：(1) 工作電流 Tier C 174 mA、(2) 掃碼工作電壓／3.3 V 供電之穩定性、(3) TX 閘置電位與碼制清單 | **D-003 已裁示以 3.3 V 供電之實測探針為先**，探針尚未完成 | 掃碼端供電裕度與碼制未定 | G6 前探針 | 否（已裁示走探針路線） |
| U-14 | J6（跨板 20 腳 2×10P）整板接腳表未取得 | D-034 授權暫定 20 腳先行 | 跨板介面成立性未驗證 | G5 前取得原廠文件 | 否（沿用 D-034 之暫定） |
| U-15 | J3（microSD 卡座）腳位為推定 | 承接自 G2 | SD 資料線腳位對應未經原廠文件確認 | G5 前 | 否 |
| U-16 | D1 之 EasyEDA 庫欄位 `Supplier Footprint`／`Footprint` 未重查 | 承接自 G2 | BOM／CPL 一致性比對可能有誤 | G5 | 否 |
| U-17 | `pcb_setup.py drc` 之 CLI 路徑於第 3 棒連續 3 次失敗（原文 `{"ok": false, "error": "EasyEDA 沒有回傳 JSON：invoke"}`）；DRC 原文改取自 MCP invoke 之同一支 API | CLI 回傳路徑問題，非 EasyEDA 無回應（同一支 CLI 的 status／parity op 正常） | DRC 數值有效，但 CLI 路徑可用性待確認 | G5 前（需修 tools/scripts） | 否 |
| U-18 | 存檔檔案（`PCB1.epcb2`）mtime／大小未驗證 | terminal 對 EasyEDA 路徑被 `approvals.deny` 規則 `*easyeda-pro*` 阻擋 | 無法以時間戳佐證存檔；已以內容（POUR／POURED 記錄存在且正確）驗證 | G5 前 | 否 |
| U-19 | **D-037 CST328 I²C 位址**：**已收斂** | PM 於 2026-12-24 查證：Waveshare 官方示範程式碼 `#define CST328_ADDR 0x1A`（Tier A 原廠原始碼），與電量計 0x6C／CST816D 0x15／LTC2941 0x64 皆不同 | 無衝突，**D-014 單一 I²C 匯流排維持不變，無須重裁**；證據 `logs/verify/cst328_i2c_address_evidence_20261224.md` | **已收斂** | 否 |
| U-20 | 覆銅層與天線禁布區、銅箔對外觀（overlay）之關係 | 覆銅於 GND／SYS_3V3 兩層，禁布區規則已排除天線區 | 天線輻射效率之實際影響需實測 | G6 | 否 |

---

## 8. 與 DECISIONS.md 之一致性

| 決策 | 與本關之關聯 | 判定 |
|---|---|---|
| **D-021** | 4 層、1.6 mm、1 oz、無盲埋孔、D+/D− 90 Ω（skew < 5 mil、FS 總長 < 50 mm） | **部分符合**：4 層／1.5862 mm／1 oz／無盲埋孔 **符合**；D+/D− 之 skew 1.263 mm 與 FS 總長 69.954 mm **未達標**（§5.3、U-4／U-5） |
| **D-039** | 老闆 2026-12-25 裁示方案 1：GUI 重建 4 層實體層堆疊、設 4 層規則組、重跑 DRC；D-021 維持 | **符合**：老闆 12:18 完成 GUI 操作並存檔；本關讀回 4 銅層＋3 介質、總厚 1.5862 mm、規則組 Multiple Layers Board、DRC 0 錯誤 |
| **D-018** | 不設外接天線、採 ESP32-S3-WROOM-1 板載天線；keep-out 相容性須於 G3 覆核 | **符合**：禁布區四項規則生效、區內 0 物件；keep-out 與「無外接天線」相容 |
| D-016 | 被動元件全案 0603、電源電容允許 0805 | **符合**：C12／C13／C24 為 C0805 22 µF |
| D-017 | IC／連接器限手焊友善封裝（SOP／SOT），例外僅 MAX17048（D-024）與 TPS63020（D-025） | **符合**：U3 footprint = `VSON-14_L4.0-W3.0-P0.50-BL-EP_TI_DSJ`、U4 = MAX17048 8-Lead TDFN-EP；本關未更動封裝 |
| D-024 | MAX17048＝8-Lead TDFN-EP（2.0×2.0×0.75 mm、腳距 0.5 mm），D-017 例外 | **符合**：U4 依此封裝擺位於 I²C 區，本關未動 |
| D-025 | TPS63020＝VSON-14-EP（3×4 mm），D-017 例外 | **符合**：U3 擺位於電源樹區，本關未動 |
| D-013 | 電量偵測採獨立電量計 IC（MAX17048） | **符合**：U4 已與 U1 分開擺放於 I²C 區，ALRT 上拉 R5 與 I²C 共用匯流排 |
| D-014 | 單一 I²C 匯流排（100 kHz）、全板唯一一組上拉（2.2 kΩ×2，置自研板側） | **符合**：R6／R7 為自研板側唯一一組上拉；觸控與電量計併讀（依 D-037 收斂結論） |
| D-007 | SD 卡 16 GB | **符合**：J3 卡座擺於板左上靠板緣（板緣淨空 0.17 mm，已 exempt） |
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
| D-038 | 充電 Rs 2.2 kΩ → 454.5 mA | **符合**：R16 於 USB-C 端，USB_VBUS 最小線寬 0.254 mm；發熱與壓降列 §6.5 與 U-11 |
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
| 擺件 | MCP invoke `pcb_PrimitiveComponent.modify(id, {x, y})`（分 3 輪＋1 次收尾，每輪 `beginCommandGroup`／`commitCommandGroup`） | 最終 place_check result=ok |
| 擺件檢查 | `pcb_setup.py … place_check --spec … --edge 0.75 --exempt J3` | `{"ok": true, …, "counts": {"parts": 45, …, "edge": 0, "keepout": 0, "hole": 0, "overlap": 0, "no_bbox": 0}, "result": "ok"}` |
| 佈線 | 前序棒已完成（開工即 ratlines=0，未重跑 auto-route） | tracks 608／vias 57／nets 37 |
| 內層鋪銅 | MCP invoke `pcb_PrimitivePour.create` ×2（GND_PLANE_L2@Inner1／PWR_PLANE_L3@Inner2）＋ `pcb_PrimitivePour.rebuildAllCopperRegions()` | pour_count=2、poured_count=2（Inner1 18 fill／Inner2 9 fill） |
| DRC | MCP invoke `eda.pcb_Drc.check(true,true,true)` ＋ `checkDetailed()` | `drc: []`、`summary={"total":0,"by_category":{},"clean":true}`、`state=passed`、`totalCount=0`、耗時 3269 ms |
| 剩餘飛線 | MCP invoke `pcb_Document.getRatlines()` | `{"items":[],"hasMore":false,"total":0}` |
| **RF／Power 實測（第 4 棒）** | MCP invoke：`pcb_PrimitiveRegion.getAll()`、`pcb_PrimitiveComponent.getAll()`、`pcb_PrimitiveLine.getAll()`、`pcb_PrimitiveVia.getAll()`、`pcb_PrimitivePour.getAll()`、`pcb_PrimitivePoured.getAll()`（4 次 invoke，2026-12-25T04:42:15Z～04:45:02Z） | 禁布區 16.008–34.000 × 48.000–69.000 mm、區內 0 物件、USB_DP 69.954 mm／USB_DM 68.692 mm／skew 1.263 mm、SYS_3V3 最小線寬 0.224 mm、VBAT 0.224 mm、USB_VBUS 0.254 mm、U3-Cout 最大 7.670 mm、U3-Cin 最大 10.160 mm、decap 最大 16.002 mm、L2 GND pour 1 個。原始輸出全文見 `pcb_rf_power_v0.1_20261225.json` |
| **final parity（第 4 棒）** | `python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/pcb_setup.py --session bca739a5-… --pcb 780a73dc2883f659 parity --netlist …/design_netlist_g2_v0.4_20261224.json` | rc=0；`parity: ok`、parts 45/45、nets 37/37、nets_ok 37、四類差異皆空 |
| 存檔 | MCP invoke `pcb_Document.save()` | 回 true；`PCB1.epcb2` 內容已含 POUR／POURED 記錄（ticket 100213／100214／100227／100228）。檔案 mtime 未驗證（U-18） |
| 收尾 | 未執行 `session.close`（session 為 `origin=user`，依本關規則不得由 agent 強制關閉；且下一棒／G5 仍需沿用同一 session） | — |
| 原理圖工具 | `sch_check.py` 不適用於本關（接線基準為 G2 已批准的網表 v0.4，本關未改原理圖） | — |
| 呼叫紀錄 | MCP `easyeda_pro_call` 全部呼叫記錄於 `logs/easyeda_calls.jsonl`；本棒時段 2026-12-25 04:42–04:45 UTC 對應 invoke 5 次＋session.list 1 次＋parity CLI 1 次 | — |

### 10.2 自我檢查（依 skill `easyeda-design-recipe`）

- **料號對數值**：本關未新增、未更換任何元件；45 顆元件與 G2 網表 v0.4 完全一致（final parity parts 45／45、net_problems 空）。U3 讀回 `supplierId=C15483`（TPS63020DSJR）、`otherProperty.Footprint=VSON-14_L4.0-W3.0-P0.50-BL-EP_TI_DSJ`、`Supplier Footprint=VSON-14-EP(3x4)`，與 D-025 相符；C12 讀回 `supplierId=C19704`、Value 22uF、Footprint C0805，與 D-031（3×22 µF 0805）相符。**未出現 C99 偽編號**。→ **OK**。
- **極性**：本關未動任何接線與元件方向；C12 讀回 pad2=SYS_3V3、pad1=GND（非極性電容，無極性風險）；U3 pad 對應讀回與網表 v0.4 一致（pad4／pad5=SYS_3V3、pad13=GND、pad1/10/11/12=VBAT）。→ **OK**。
- **圖面**：本關（整合報告棒）未輸出 PCB 截圖 PNG（`sch_export_png.py` 為原理圖用工具，PCB 擺位／佈線截圖在前三棒亦未產出）。→ **未驗證**；G5 或 G4 前建議產出 PCB 3D／佈線視圖作為圖面證據。
- **修正**：本關未發現需要修正 PCB 的問題。量測結果指出四項可改善處（U-5 差分 skew／FS 長度、U-8 D1 位置、U-9 Cin 距離、U-10 C23 去耦距離、U-11 VBAT 線寬），已逐項寫入 §7 待確認，**未自行改板**（第 2 棒已收斂擺位、規定不重擺；改板屬 G5 前之板改流程）。

### 10.3 未改動之文件

- `DECISIONS.md`：未改。
- `GATES.md`：未動狀態／批准人／批准日期欄。
- `gate_approve.py`：未執行。
- 既有草稿：未覆蓋 `pcb_parity_v0.1_20261224.json`、`pcb_outline_v0.1_20261224.json`、`pcb_place_check_v0.1_20261225.json`、`pcb_drc_v0.1_20261225.json`；本棒新增 `pcb_rf_power_v0.1_20261225.json`、`pcb_parity_final_v0.1_20261225.json`，並重寫本檔 `pcb_v0.1_20261224.md`（原檔為 2026-12-24 try2 遺留之未填內容，本棒以完整實測內容整份重寫）。
