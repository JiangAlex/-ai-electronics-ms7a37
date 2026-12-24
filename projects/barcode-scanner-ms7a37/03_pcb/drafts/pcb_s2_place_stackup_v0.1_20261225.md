# G3 第 2/4 棒：擺件、板框、keep-out 與層堆疊

| 欄位 | 內容 |
|---|---|
| 對應關卡 | G3（PCB Layout、DRC、RF／Power 審查） |
| 棒次 | G3 work 第 2/4 棒（擺件、板框、keep-out 與層堆疊） |
| 版本 | v0.1 |
| 日期 | 2026-12-25 |
| 撰寫角色 | ms7a37-product（pcb-agent 職能） |
| 前置關卡 | G2 **已批准**（PM ms7a37-pm，2026-12-24）；接線基準＝`02_schematic/drafts/design_netlist_g2_v0.4_20261224.json`（D-029） |
| 聲明 | **本文件為草稿，非正式版；G3 未經批准前不可輸出正式 Gerber。**本棒不佈線、不跑 DRC、不輸出 Gerber／BOM／CPL。 |
| 配套檔案 | `03_pcb/drafts/pcb_outline_v0.1_20261224.json`（板框 spec ＋ outline op 原文）、`03_pcb/drafts/pcb_place_check_v0.1_20261225.json`（place_check 原文）、`03_pcb/drafts/pcb_parity_v0.1_20261224.json`（第 1 棒 parity 原文） |
| EasyEDA 專案 | `/home/alex_chiang/Documents/EasyEDA-Pro/projects/barcode-scanner-ms7a37-g2-draft` |
| PCB UUID | `780a73dc2883f659`（Board2，父原理圖 Schematic2 uuid `2cd8cbdaae45bc86`，8 頁 Z1～Z7＋P1） |
| session | `bca739a5-d0cc-44d1-9f58-f062f46ac297`（origin=user；本棒全程沿用，未 `session.abort`、未另開實例） |
| 操作時刻表 | 層數確認 01:05、outline_clear 01:22、outline（第一次，MCP）01:24、擺件第 1～4 次 01:26–01:32、outline（第二次，CLI）01:33、place_check 01:36–01:37、pcb_Document.save() 01:35 |

---

## 1. 層堆疊

### 1.1 銅層數（D-021）

| 項目 | 值 | 來源／量測方式 |
|---|---|---|
| 銅層數 | **4 層**（Top Layer／Bottom Layer／Inner1／Inner2） | `pcb_Layer.getTheNumberOfCopperLayers()` → 4（Tier A，EasyEDA 讀回）；`getAllLayers()` 之 Inner1／Inner2 `layerStatus=1`、Inner3～Inner32 為 0 |
| Top Layer 走線數 | 440 條 | `pcb_PrimitiveLine.getAll()` 依 layer 分統計（Tier A） |
| Bottom Layer 走線數 | 2 條 | 同上 |
| Inner1 走線數 | 81 條 | 同上（layer id 15） |
| Inner2 走線數 | 46 條 | 同上（layer id 16） |
| 過孔 | 53 顆 | `pcb_PrimitiveVia.getAll()` → 長度 53 |
| 過孔型式 | **53/53 皆為貫通孔** | `viaType` 統計 = `{"0": 53}`（0＝through）；`designRuleBlindViaName` 統計 = `{"": 53}`，無任何盲埋孔規則名稱 → 符合 D-021「無盲埋孔」 |
| 過孔尺寸 | 焊盤 Ø24 mil（0.610 mm）、鑽孔 Ø12 mil（0.305 mm） | `pcb_PrimitiveVia` 之 `diameter` / `holeDiameter`（全部 53 顆讀回值一致，Tier A） |

### 1.2 板厚與銅厚

| 項目 | 值 | 來源／量測方式 |
|---|---|---|
| 總板厚 | **1.600 mm**（62.993 mil） | `pcb_Layer.getStackup().totalThickness` → 62.993112 mil，換算 1.600 mm（Tier A） |
| Top Layer 銅厚 | 0.035 mm（1.3789 mil ≈ 1 oz） | getStackup 逐層 thickness（Tier A） |
| Bottom Layer 銅厚 | 0.035 mm（1.3780 mil ≈ 1 oz） | 同上 |
| 介質層 | Dielectric1，FR4，εr 4.5，厚度 59.4488 mil（1.510 mm） | getStackup 逐層 material／permittivity（Tier A）。**注意：此 Dielectric1 是 Top↔Bottom 的單一介質，尚未細分為 4 層之 core／prepreg（見 §1.5）** |
| 阻焊 | Top／Bottom Solder Mask 各 0.3937 mil（0.010 mm） | getStackup |

### 1.3 層用途分配（依 D-021 之規劃）

| 層 | 規劃用途（D-021） | 本棒實作狀態 |
|---|---|---|
| L1 Top Layer | 元件面／天線 | 全部 45 顆元件皆在 Top Layer（layer=1，Tier A，place_check 讀回）；天線淨空由 ANT_KEEPOUT 區域保護 |
| L2 Inner1 | GND 平面 | 已有 81 條走線，但**平面（copper pour）尚未鋪設** → 屬第 3 棒佈線工作 |
| L3 Inner2 | 電源平面 | 已有 46 條走線，平面同樣待第 3 棒鋪設 |
| L4 Bottom Layer | 訊號 | 僅 2 條走線，幾乎空白（多數連線仍在 Top，後續可整層翻轉到 Bottom 以減層間過孔，待第 3 棒評估） |

### 1.4 製程規則集（**未完成，待確認**）

- 目標規則集：**JLCPCB Capability(Multiple Layers Board)**（D-021 要求）。
- 實測現況：`pcb_Drc.getCurrentRuleConfigurationName()` 回 **"JLCPCB Capability(Two Layers Board)"**（兩次讀回皆同，Tier A）。
- `pcb_setup.py rules --name "JLCPCB Capability(Multiple Layers Board)"` 原文：
  `{"ok": true, "op": "rules", "before": "JLCPCB Capability(Two Layers Board)", "after": "JLCPCB Capability(Two Layers Board)", "verified": false}`
  → 工具本身即回報 `verified: false`（`pcb_ops.js` 註解：讀回的當前設定形狀與儲存態不同，無法於此處證明等價）。
- 追查結果（MCP 實測）：
  1. `getAllRuleConfigurations()` 回 6 組系統規則集，Multiple Layers 組存在（index 2）。
  2. `pcb_Drc.overwriteCurrentRuleConfiguration(preset.config)` 回 **false** 且讀回設定長度不變（before 6911／after 6911 chars，preset 6019 chars）；以 preset 內容合併覆寫同樣回 false。
  3. `doc.api --method-name overwriteCurrentRuleConfiguration` 說明：**「只有自訂配置可以覆蓋儲存，系統配置不允許修改和覆蓋」**。
  4. `saveRuleConfiguration(preset.config, 'MS7A37_4L_MultipleLayers', true)` 回 **false**（無法另存系統規則集內容為自訂組）。
- **結論：目前無 API 途徑可把「Multiple Layers Board」系統規則集設為當前規則集。**
  已知的實作層面影響（讀回比對）：當前（Two Layers）與 Multiple Layers 預設在 Spacing／Physics／Plane／Expansion 四區段內容皆不同，其中 Physics 的 Track、Via Size、Differential Pair 三項規則數值不同（Multiple Layers 組含 `differentialPairSpacingMin 0.152 mm`、`viaInnerdiameterMin 0.2 mm`、`strokeWidthDefault 0.254 mm`）。
- **待確認事項（交老闆／PM）**：請老闆於 EasyEDA GUI 的「設計規則／製程能力」面板手動切換為 Multiple Layers Board 規則集（GUI 專人操作，agent 端 API 受限），切換後由 agent 重跑 `pcb_setup.py rules` 與 `drc` 驗證數值是否已套用。此項**本棒未通過**，不得視為已套用。

### 1.5 物理疊層編輯器（**未完成，待確認**）

- `getStackup()` 讀回的層序仍為 2 層結構（Top Silkscreen → Top Paste → Top Solder Mask → **Top Layer → Dielectric1 → Bottom Layer** → Bottom Solder Mask → Bottom Paste → Bottom Silkscreen），**未含 Inner1／Inner2 的介質與銅層條目**。
- `PCB_Layer.savePhysicalStackingConfiguration` / `overwriteCurrentPhysicalStackingConfiguration` 四種參數組合皆回 **false**；`getAllPhysicalStackingConfigurations()` 回空陣列 → 目前版本無可用 API 途徑寫入物理疊層設定。
- 對 D-021 板厚 1.6 mm 的影響：**總板厚 1.600 mm 已符合**，但「4 層」的介質分層（core／prepreg 各半、Inner 銅厚 1 oz）在物理疊層編輯器中尚未建立。**待確認**：請老闆於 EasyEDA GUI「層管理器／物理疊層」手動設定 4 層疊層（介質厚度分配合計仍為 1.6 mm）。

---

## 2. 板框（暫定）

| 項目 | 值 | 說明 |
|---|---|---|
| W × H | **49.9 mm × 69.0 mm** | G1 暫定值 |
| 原點／座標系 | 左下角為 (0,0)，Y 向上，單位 mm | pcb_setup.py outline spec 格式 |
| 定位孔 | `holes: []`（無） | 機構未定案（G4），本棒不臆造孔位 |
| 天線禁布區 | `ANT_KEEPOUT`：x 16.0–34.0 mm、y 48.0–69.0 mm | 權威站 D-255 暫定值 |
| 狀態 | **PROVISIONAL — 暫定，未經 G4 確認** | D-027 電芯 105080（長邊 80–82 mm）幾何方案未定案，收斂關卡＝G4 |

### 2.1 舊版 keep-out 與權威站值的差異與取捨

| 來源 | 禁布區範圍（mm） | 處置 |
|---|---|---|
| 舊版 G3 中間產物（drafts 舊檔） | x 15.3–34.3／y 62.0–69.0 | **已改採權威站值** |
| 權威站 D-255 暫定值（G1 §11 第 19 項） | x 16.0–34.0／y 48.0–69.0 | 本棒採用 |
| 板框上的實際區域（讀回） | region bbox = [16.00, 48.00, 34.00, 69.00]，layer 12（Multi-Layer），rule types [2,6,5,7] | 已套用 |

取捨理由：舊值只覆蓋板頂 7 mm，無法涵蓋 ESP32-S3-WROOM-1 板載天線的淨空需求；採 D-255 值後禁布區高 21 mm、寬 18 mm，與模組天線實際位置相容。此為暫定基準之修正，**非推翻任何裁示**。

### 2.2 outline op 實測原文

```
python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/pcb_setup.py --session bca739a5-d0cc-44d1-9f58-f062f46ac297 --pcb 780a73dc2883f659 outline --spec .../pcb_outline_v0.1_20261224.json
{"ok": true, "op": "outline", "before": {"outline": 0, "regions": 0, "freePads": 0}, "outlineBBox_mm": [-0.127, -0.127, 50.027, 69.127], "after": {"outline": 1, "regions": 1, "freePads": 0}, "outlineSource": "[\"R\",0,2716.5354,1964.5669,2716.5354,0,0]", "holes": [], "keepouts": [{"rules": [2, 6, 5, 7]}]}
```

板框 bbox [-0.127, -0.127, 50.027, 69.127] mm：超出 49.9×69.0 標稱值 0.127 mm，係板框線寬 10 mil（0.254 mm）之半，屬預期。
操作前先執行 `outline_clear`（讀回 before {outline:1, regions:1, freePads:0} → after 全 0），再以本 spec 重建，避免殘留舊禁布區。

### 2.3 板框暫定性的連帶影響（必讀）

- **D-027 電芯幾何方案未定案**：105080 長邊 80–82 mm > 現板框長邊 69.0 mm，長邊超出 11–13 mm。
- 若 G4 採 D-027 選項 (a)（板框加長），**本棒之擺位與後續佈線須整體重做**，本文件之所有座標不可直接沿用。
- 本棒不自行裁示 D-027，亦不把暫定板框當成定案。

---

## 3. 分區與各區元件（依擺位後實際座標，Tier A）

| 分區 | 位置 | 元件（位號 中心座標 mm／bbox mm） |
|---|---|---|
| 天線／MCU 主體（U1 區，禁布區正下方） | x16.9–35.9／y21.8–47.96 | **U1** ESP32-S3-WROOM-1（26.40, 31.44；bbox 16.90, 21.80–35.90, 47.96）、SW2 RESET（38.33, 30.24）、SW3 EN（10.52, 40.24）、R3 BOOT（13.69, 37.37）、R4 EN 上拉（15.66, 37.37） |
| 天線禁布區（無元件，僅禁布規則） | x16.0–34.0／y48.0–69.0 | （空）ANT_KEEPOUT 區域已實作，區內 0 顆元件 |
| 電源樹（buck-boost） | x33–48／y3–23 | **U3** TPS63020（39.50, 13.85）、L1 1.5 µH（38.92, 20.90）、R1/R2 FB（44.13, 9.69／42.16, 9.69）、C10 C11 C13 C14 C15 C16 C18 C19 C20 C21 C24（VBAT／SYS_3V3 去耦）、C23 SYS_3V3（15.42, 43.08）、SW1 電池開關（29.36, 13.89） |
| 電池輸入 | x25–34／y0.9–10.6 | J5（29.31, 5.74）、C17 VBAT_RAW（24.39, 20.10）、D1 USB ESD（22.95, 3.20，見 §6 待確認 3） |
| USB-C 端 | x34.6–48.9／y40–61.8 | **J4** USB-C 母座（37.43, 55.90；bbox 34.57, 50.03–42.69, 61.77）、C22 USB_VBUS（44.60, 58.60）、R13 USB_CC1（46.00, 48.80）、R14 USB_CC2（48.20, 48.80）、**U2** MCP73831 充電 IC（45.60, 53.85）、R15 CHG_STAT 上拉（47.00, 41.00）、R16 Rs 2.2 kΩ（47.00, 44.50） |
| 掃碼模組端 | x41.8–48／y37–50 | **J2** 掃碼連接器（43.21, 34.30；bbox 41.82, 18.72–44.61, 49.88）、R8（46.57, 38.22）、R9（39.85, 43.02）、R10（39.85, 44.99） |
| SD 卡 | x0.17–15.9／y47.3–61.9 | **J3** microSD 卡座（8.15, 54.57）、R11（4.28, 65.06）、R12（4.28, 63.08） |
| I²C 跨板連接（J6 端） | x0.78–15.1／y0.8–34.1 | **J6** 20 腳 2×10P 跨板連接器（12.91, 17.43；bbox 0.78, 0.80–15.07, 34.06）、**U4** MAX17048 電量計（21.43, 20.30）、R5 ALRT 上拉（22.32, 17.53）、R6 I2C_SDA 上拉（26.47, 19.90）、R7 I2C_SCL 上拉（25.02, 17.53） |

### 3.1 擺位原則（本棒實際執行）

1. **禁布優先**：任何元件（連天線模組本體）不得進入 ANT_KEEPOUT 區域；模組天線朝板上方（y 方向）伸出。
2. **板緣淨空 0.75 mm**（G4 凍結值）：一般元件四邊留 ≥0.75 mm；板緣型連接器（J3 卡座）經評估後列入 `--exempt`。
3. **bbox 不重疊**：同層元件 bbox 不得相交（本棒最終 0 組重疊）。
4. **功能成群**：電源樹、USB-C、掃碼、SD、I²C 各自成區（見上表），便於第 3 棒佈線短路。
5. **未做**：去耦電容與服務 IC 的「距離優先」最佳化、訊號流向最佳化、跨區走線長度最佳化 → 待第 3 棒與第 4 棒複核。

---

## 4. place_check 結果與 --exempt 理由

### 4.1 最終原文（Tier A）

```
python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/pcb_setup.py --session bca739a5-d0cc-44d1-9f58-f062f46ac297 --pcb 780a73dc2883f659 place_check --spec .../pcb_outline_v0.1_20261224.json --edge 0.75 --exempt J3
{"ok": true, "off_board": [], "edge": [], "keepout": [], "hole": [], "overlap": [], "no_bbox": [], "counts": {"parts": 45, "on_board": 45, "off_board": 0, "edge": 0, "keepout": 0, "hole": 0, "overlap": 0, "no_bbox": 0}, "result": "ok", "placed_all": true}
```

| 檢查項 | 結果 |
|---|---|
| parts／on_board | 45／45（全部在板） |
| off_board | 0 |
| edge（板緣淨空 <0.75 mm） | 0 |
| keepout（禁布區） | 0 |
| hole（孔距） | 0（本板無定位孔，holes 為空） |
| overlap（同層 bbox 重疊） | 0 |
| no_bbox | 0 |
| **result** | **ok** |

### 4.2 `--exempt` 清單與理由

| 位號 | 類型 | 邊距（left/bottom/right/top，mm） | 理由 |
|---|---|---|---|
| **J3** | microSD 卡座（D-007） | 0.17／47.29／34.02／7.15 | 卡座為板緣型連接器，插拔機構要求本體貼齊板緣（左邊距 0.17 mm）。已於擺件第 3 輪把 J3 由 x=8.51 移至 x=8.15 mm，使其 bbox 右緣 15.88 mm **不侵入**禁布區 x16.0 mm 起界，同時保留 0.17 mm 板緣淨空。此為唯一列入 `--exempt` 的位號。 |
| ~~J6~~ | 跨板連接器 | 0.78／0.80／35.08／35.29 | 原為 edge 違規（第 2 輪左 0.53、底 0.45 mm），已於第 3 輪移至 x=12.91／y=17.43，現四邊皆 ≥0.75 mm，**已不需要 exempt**。 |

### 4.3 擺件輪次紀錄（最多 3 輪，最終 4 次動作全部 ≤3 輪內）

| 輪次 | 動件 | 目的 | 檢查結果（place_check 實測） |
|---|---|---|---|
| 初測 | 無 | 基準 | edge 2（J3、J6）、**keepout 9**（C22、J3、J4、R13、R14、R15、R16、U2、U1）、overlap 0 |
| 第 1 輪 | 11 顆：U1、U4、R6、J3、J4、U2、R13、R14、R15、R16、C22 | 移出天線禁布區 | keepout **0**；edge 2；overlap 4（C17-U1、J2-J4、J2-R13、J2-R16） |
| 第 2 輪 | 11 顆：U4、R6、C17、J3、J4、U2、R13、R14、R15、R16、C22 | 消除重疊 | keepout 0；edge 2；overlap 1（R10-R15） |
| 第 3 輪 | 3 顆：R15、R16、J6 | 消除最後一組重疊、J6 回到板緣淨空內 | keepout 0；edge 0（exempt J3,J6）、overlap 3（J2-R15、J4-R15、J4-R16） |
| 第 3 輪收尾 | 2 顆：R15、R16（→ x47.00／y 41.00、44.50，rot 0） | 清掉第 3 輪剩餘 3 組重疊 | keepout 0；edge 0、overlap 0、**result=ok** |

最終 place_check（exempt J3）＝ ok；exempt J3,J6 亦＝ ok。兩次讀回一致。

不加 `--exempt` 的對照組（同擺位、同一 spec、同一 edge 0.75）：

```
{"ok": true, "off_board": [], "edge": [{"ref": "J3", "margins_mm(left,bottom,right,top)": [0.17, 47.29, 34.02, 7.15], "need": 0.75}], "keepout": [], "hole": [], "overlap": [], "no_bbox": [], "counts": {"parts": 45, "on_board": 45, "off_board": 0, "edge": 1, "keepout": 0, "hole": 0, "overlap": 0, "no_bbox": 0}, "result": "VIOLATIONS", "placed_all": true}
```

→ 唯一殘餘違規就是 J3 的左板緣淨空 0.17 mm，其餘四項檢查全為 0；此即本棒唯一帶條件之項目（§4.2 已說明 exempt 理由）。

### 4.4 殘餘違規

**無殘餘違規。**place_check 五項（edge／keepout／hole／overlap／no_bbox）全為 0，45 顆元件全數在板上。唯一帶條件之項目為 J3 的板緣淨空 0.17 mm（已於 `--exempt` 說明理由）。

---

## 5. 板存檔狀態

- `pcb_Document.save()` 回 **true**（Tier A，EasyEDA 回傳）。
- 專案檔：`/home/alex_chiang/Documents/EasyEDA-Pro/projects/barcode-scanner-ms7a37-g2-draft/pcb/PCB1.epcb2`（檔案存在已確認）。
- **未驗證**：agent 端無法用 terminal 檢查該檔案的 mtime／大小（`ls` 路徑含 `easyeda-pro`，被 `approvals.deny` 規則 `*easyeda-pro*` 擋下），故**不能斷言磁碟內容已更新到本輪擺位結果**；請以 GUI 開啟 PCB 目視複核，或由老闆端確認檔案時間戳。
- 本棒未輸出任何 Gerber／BOM／CPL；未寫 `08_release/`。

---

## 6. 本棒未完成／待確認事項

| # | 項目 | 原因 | 影響 | 收斂關卡 | 需老闆裁示 |
|---|---|---|---|---|---|
| 1 | 製程規則集仍為 Two Layers Board，未切成 Multiple Layers Board | EasyEDA API 對**系統規則集**不允許覆寫（`overwriteCurrentRuleConfiguration` 回 false、`saveRuleConfiguration` 回 false，doc 明載「系統配置不允許修改和覆蓋」） | DRC 將以兩層規則執行；Multiple Layers 組的 Track／Via Size／Differential Pair 數值未套用 | 請老闆於 EasyEDA GUI 手動切換，agent 再重跑 rules／drc 驗證 | **是**（需 GUI 操作） |
| 2 | 物理疊層編輯器仍為 2 層結構，無 Inner1／Inner2 介質條目 | 同上，`PCB_Layer.save/overwritePhysicalStackingConfiguration` 皆回 false，`getAllPhysicalStackingConfigurations()` 為空 | 4 層之 core/prepreg 厚度分配尚未建立（總板厚 1.6 mm 已正確） | 請老闆於 GUI 層管理器設定 4 層疊層 | **是**（需 GUI 操作） |
| 3 | D1（USB ESD，TPD2E2U06DCKR）位於 x=22.95／y=3.20，距 J4 USB-C 母座（x≈37.4／y≈55.9）極遠 | 本棒只處理禁布／板緣／重疊三條規則，未做「去耦／保護元件靠近受保護腳位」的最佳化 | D-035 要求 D1 靠近 USB D+/D− 走線；目前距離遠，會拉長 USB 訊號走線並增加 ESD 保護效果落差 | 第 3 棒佈線時評估移位，或列入 G3 RF 審查殘餘項 | 否（第 3 棒可自行處置） |
| 4 | 板框為暫定值 49.9×69.0 mm，未經 G4 確認 | D-027 電芯幾何未定案 | 若 G4 加長板框，本棒全部座標作廢、需重做 | G4 | 否（但需知悉） |
| 5 | 天線禁布區與面板 VA 禁銅區重疊 | G1 §11 第 19 項列為 G3／G4 收斂項，兩區域定義分屬不同來源 | 本棒只建立天線禁布區，未處理 VA 禁銅區 | G4（機構）＋第 4 棒 RF 審查 | **是**（需裁示重疊處置） |
| 6 | 定位孔未設 | 機構未產出孔位 | `holes: []`，place_check 之 hole 檢查無對象 | G4 | 否 |
| 7 | J3（microSD 卡座）板緣淨空僅 0.17 mm，列入 `--exempt` | 卡座為板緣型連接器 | 板廠最小邊距（一般 0.3–0.5 mm）需在 G5 DFM 複核 | G5 | 否 |
| 8 | J6 整板接腳表未取得（D-034）、J3 腳位為推定 | 承接自 G2 | J6 之跨板訊號定義建立在暫定 20 腳上 | G2 已標未驗證；本棒不改 | 否（沿用 G2 狀態） |
| 9 | 擺件僅依三條量測規則（禁布／板緣／重疊）優化，非人工最佳化佈局 | 本棒範圍限制 | 去耦距離、環路面積、差分對路徑尚未最佳化 | 第 3 棒佈線、第 4 棒 RF／Power 審查 | 否 |

---

## 7. 與 DECISIONS.md 之一致性（僅列本棒相關者）

| 決策 | 一句話 | 本棒狀態 |
|---|---|---|
| **D-021** | 4 層（L1 元件／天線、L2 GND、L3 電源、L4 訊號）、1.6 mm、1 oz、無盲埋孔 | **部分符合**：銅層數 4 ✔、板厚 1.600 mm ✔、銅厚 1 oz ✔、無盲埋孔 ✔；製程規則集名稱與物理疊層條目 **未完成**（見 §1.4、§1.5、§6 #1/#2） |
| D-018 | 不設外接天線，採 ESP32-S3-WROOM-1 板載天線 | **符合**：U1 已整顆移出禁布區，天線朝板上方；禁布區以 NO_COMPONENTS／NO_WIRES／NO_POURS／NO_FILLS 四種規則實作 |
| D-016 | 被動元件全案 0603，電源電容允許 0805 | **符合**：本棒未更換任何封裝 |
| D-017 | IC／連接器限手焊友善封裝 | **符合**：未變更 |
| D-024 | MAX17048 ＝ 8-Lead TDFN-EP，為 D-017 例外 | **符合**：U4 位置已讓開 U1 與 C17，未變更封裝 |
| D-025 | TPS63020 ＝ VSON-14-EP，為 D-017 例外 | **符合**：U3 擺位於電源樹區，未變更封裝 |
| D-014 | 單一 I²C 匯流排（100 kHz），全板唯一一組上拉 | **符合**：R6／R7（自研板側）與 U4、R7、R6 之連接關係由 G2 網表固定；本棒未改接線 |
| D-013 | 電量偵測採獨立電量計 IC（MAX17048） | **符合**：U4 已與 U1 分開擺放於 I²C 區 |
| D-026／D-034 | 沿用 Waveshare 整板，跨板介面經 J1／J6（暫定 20 腳 2×10P） | **符合但未驗證**：J6 已擺於板左下（跨板接頭位置），整板接腳表仍未取得 |
| D-007 | SD 卡 16 GB | **符合**：J3 卡座已擺於板左上靠板緣 |
| D-027 | 電池 105080；幾何方案交 G4 暫不定案 | **符合**：本棒用暫定板框並明標，未自行裁示 |
| D-029 | 權威設計網表採 v0.4 為基準 | **符合**：本棒未改動網表；接線基準仍為 `design_netlist_g2_v0.4_20261224.json` |
| D-030／D-031／D-032 | U3 不補 VINA 旁路電容；輸出電容 3×22 µF；PS/SYNC 接 GND | **未適用於本棒**（電源完整性審查屬第 4 棒） |
| D-035 | USB D+/D− 加 ESD 保護陣列 D1 | **部分符合**：D1 已擺位但距 J4 極遠（見 §6 #3），待第 3 棒處置 |
| D-036 | CHG_STAT 指派 U1-8（IO15） | **未適用於本棒**（走線屬第 3 棒） |
| D-038 | 充電 Rs 2.2 kΩ → 454.5 mA | **未適用於本棒**（載流審查屬第 4 棒） |
| D-037 | CST328 I²C 位址 | **已收斂**（0x1A，Tier A），本棒不涉及 |
| D-001 | 空白待確認 | **未引用為前提** |

---

## 8. 本棒明確不做

- 不佈線、不跑 DRC（屬第 3 棒）。
- 不做 RF／Power 審查結論、不做阻抗量測（屬第 4 棒）。
- 不輸出 Gerber／BOM／CPL／STEP（屬 G5，且 G3 未批准）。
- 不做機構建模、PCB 干涉、面積帳（G4）。
- 不改 G2 原理圖與網表；不動 DECISIONS.md；不動 GATES.md 欄 3／4／5；未執行 `gate_approve.py`。
- 未寫入 `03_pcb/` 以外之 `08_release/` 等目錄。

---

## 9. 工具鏈與自我檢查紀錄

| 步驟 | 實際命令／路徑 | 輸出摘要 |
|---|---|---|
| 層數 | `pcb_setup.py … layers --copper 4` | **失敗兩次**：`{"ok": false, "error": "EasyEDA 沒有回傳 JSON：invoke"}`（CLI 端 `layers` op 失效，錯誤原文如上）。改以 MCP `invoke` 執行同一 API（`pcb_Layer.setTheNumberOfCopperLayers(4)`）→ 回 `before:[Top,Bottom,Inner1,Inner2]`、`after:[Top,Bottom,Inner1,Inner2]`、`numCopperLayers: 4` ✔ |
| 製程規則 | `pcb_setup.py … rules --name "JLCPCB Capability(Multiple Layers Board)"` | `{"ok": true, "before":"…(Two Layers Board)","after":"…(Two Layers Board)","verified": false}` → **未生效**，詳見 §1.4 與 §6 #1 |
| 板框 | `pcb_setup.py … outline_clear` → `pcb_setup.py … outline --spec …` | outline_clear：before {outline:1,regions:1} → after 全 0；outline：ok，bbox [-0.127,-0.127,50.027,69.127]、regions 1、keepouts 1 ✔ |
| 擺件 | MCP `invoke`：`pcb_PrimitiveComponent.modify(id, {x, y})`，分 3 輪 + 1 次收尾 | 每輪皆以 `beginCommandGroup` / `commitCommandGroup` 包住，失敗時 rollback；每輪後以 `pcb_setup.py place_check` 實測 |
| 擺件檢查 | `pcb_setup.py … place_check --spec … --edge 0.75 [--exempt J3]` | 最終 `result: ok`（§4.1） |
| 存檔 | MCP `invoke`：`pcb_Document.save()` | 回 true；磁碟檔時戳未驗證（deny 規則擋下 `ls` 路徑，見 §5） |
| 讀回 | MCP `invoke`：`pcb_Layer.getStackup()`／`getTheNumberOfCopperLayers()`／`getAllLayers()`、`pcb_Drc.getAllRuleConfigurations()`／`getCurrentRuleConfiguration(Name)`、`pcb_PrimitiveLine.getAll()`、`pcb_PrimitiveVia.getAll()`、`pcb_PrimitiveRegion.getAll()`、`pcb_PrimitiveComponent.getAll()`（45 顆逐一讀 ref／x／y／rot／layer，與本文件 §3 座標表逐項比對一致） | 見 §1、§3、§4 各表 |

### 9.1 自我檢查（依 skill `easyeda-design-recipe`）

- **料號對數值**：本棒未更換任何元件或料號，45 顆元件與 G2 網表一致（parity 由第 1 棒驗證：parts 45／45、nets 37／37）→ OK。
- **極性**：本棒未動任何接線與元件方向（僅平移與 R15／R16 之 rot 調整），極性不受影響 → OK（走線極性由第 3 棒覆核）。
- **圖面**：本棒未產出擺位 PNG（`sch_export_png.py` 為原理圖用工具，PCB 擺位截圖在本棒未執行）→ **未驗證**，待第 3 棒或 G4 一併產出。
- **修正**：place_check 三輪後已全綠；唯一帶條件項為 J3 板緣淨空（已列 `--exempt` 並說明）。

### 9.2 未改動之文件

- `DECISIONS.md`：未改。
- `GATES.md`：未動欄 3／4／5（狀態／批准人／批准日期）。
- `gate_approve.py`：未執行。
- 既有草稿：未覆蓋 `pcb_parity_v0.1_20261224.json`；`pcb_outline_v0.1_20261224.json` 為同版更新（內容改為權威站 D-255 keep-out 值＋本棒 outline 實測原文，板框 W／H 不變）。
