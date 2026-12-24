# G2 Z4_Scan 交付報告 v0.1（草稿）

專案：barcode-scanner-ms7a37　對應關卡：G2（Schematic／Datasheet／ERC）
日期：2026-12-23　棒次：ms7a37-g2-z3z4-batch2　撰寫：ms7a37-rd（electronics-agent）
前置關卡：G1 已批准（2026-12-23）。G2 狀態：**本棒只做草稿，未執行 ERC 全板檢查，未標記任何關卡**。

## 1. 專案路徑與頁面

- 專案路徑：`/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37`
- EasyEDA 專案路徑：`/home/alex_chiang/Documents/EasyEDA-Pro/projects/barcode-scanner-ms7a37-g2-draft`
- 原理圖頁：**Z4_Scan**，pageUuid `f2abb3e1fe2df8f9`
- session：`657f7ca9-e50c-4337-923a-ea0ad51e76e8`
- 磁碟原理圖檔：`/home/alex_chiang/Documents/EasyEDA-Pro/projects/barcode-scanner-ms7a37-g2-draft/sch/Schematic2/Z4_Scan.esch2`

## 2. 料號與查證方式（逐顆）

查詢工具：`python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/part_lookup.py`（2026-12-23，exit 0，來源 `easyeda-system-library`，**不含庫存與價格**）。完整原文見 `part_lookup_z3z4_output.txt`。

| 位號 | C 編號 | 廠商／MPN | 值 | 封裝 | Tier | 狀態 |
|---|---|---|---|---|---|---|
| J2 | **C55020531** | BXCONN(寶訊)／AM-PM2.54-V10-1*12P | 單排 12P 母座、2.54 mm 腳距、直插 Through Hole、額定 3 A | SIP-12 / 排針座 | A（料號）／**B（型式待定）** | 本棒依 part_lookup 實查選定之候選；**最終型式待選定**（QL3301L 模組外形未確認） |
| R8 | C22548 | Yageo／RC0603FR-071KL | 1 kΩ ±1% | 0603 | A | **已確認**（G1 §11.2） |
| R9 | C98220 | Yageo／RC0603FR-0710KL | **10 kΩ（預留暫定值）** | 0603 | C（值未定義） | 料號沿用 0603 10 kΩ 作預留；**分壓比未定義** |
| R10 | C98220 | Yageo／RC0603FR-0710KL | **10 kΩ（預留暫定值）** | 0603 | C（值未定義） | 同上 |

J2 料號查證過程（全部 exit 0，原文見 `part_lookup_z3z4_output.txt` §2）：

| 查詢字串 | 結果 | 判斷 |
|---|---|---|
| `module_lib.py parts --type header` | `[]`，exit 3 | PostgreSQL 元件庫無 header 類 → 改查 EasyEDA 官方庫 |
| `search "2.54mm 12P header" 10` | 10 筆 | 多為 `C99xxxxxx` 偽編號（`pseudo_code: true`），不可採購 |
| `search "1*12 2.54mm 排针" 10` | 10 筆 | `C9900016095`（间距2.54MM1*12P铜针, SIP-12）為**偽編號**，排除 |
| `search "单排 12P 2.54 直插 排针 针座" 10` | 1 筆 `C2887121`（1×4P） | 腳數不符 |
| `search "1*12P" 10` | 10 筆 | 篩腳距後僅 **`C55020531`（2.54 mm、單排、12P、直插）** 符合 |

排除項：`C247920`（反彎／Right Angle）、`C29356`（1.27 mm）、`C66507`（2.0 mm）、`C55020569`（1.27 mm SMD）、`C55020581`／`C55020585`（1.0 mm）、`C28953`（1.27 mm）、`C5200236`（2×30 雙排）、`C66689`（2×6 雙排）。

## 3. 產出檔案（絕對路徑）

| 項目 | 路徑 |
|---|---|
| spec | `/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_z4_scan_spec_v0.1_20261223.json` |
| result | `/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_z4_scan_spec_v0.1_20261223.result.json` |
| 圖面 PNG（原廠匯出） | `/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_z4_scan_spec_v0.1_20261223.png` |
| 全腳讀回 | `/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_readback_all_pins_z4_v0.1_20261223.md` |
| 本報告 | `/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_z4_scan_report_v0.1_20261223.md` |
| 料號查證原文 | `/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/part_lookup_z3z4_output.txt` |
| 原廠 PNG 原始檔 | `/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/hd/20261223/Z4_Scan.png` |

## 4. 本頁的誠實界線（QL3301L 原廠手冊未取得，G2-1）

1. **J2 是「自研板上接模組的排針／座」，不是 QL3301L 本身。** 圖上畫的是 12 腳無源連接器，網路嚴格照設計網表接。
2. **SCAN_TX／SCAN_TX_ESP／SCAN_TRIG 對應到 J2 的哪一腳並未驗證。** 讀回只證明「圖上的連接與設計網表一致」，**不證明「與 QL3301L 模組實體一致」**。J2-1～J2-5 的腳序只是本專案的暫定對應。
3. **R9／R10 的分壓比未定義。** D-003 規定探針完成前不對 TX 閘置電位、成功率、距離、工作電流定案，因此分壓比無法計算。本棒填 0603 10 kΩ／10 kΩ 僅作**預留暫定值**，D-003 探針完成後回填。spec 的 `notes` 欄與本報告均已明寫此點。**不是已定案值。**
4. **不得臆造 QL3301L 的腳位功能、不得臆造碼制清單** —— 本棒未寫入任何 QL3301L 專屬的功能描述或碼制資訊。
5. J2 的最終型式（直插排針 or 母座）**待選定**：目前 C55020531 為母座（Female Headers 分類），若模組端為排針，板對板對插即為母座接排針 → 合理；但模組外形未取得，故仍列「待選定」。

## 5. 網路與讀回

sch_draw.py 自檢（同一頁、同一 session）：
- `ok: true`、`problems: []`、`consistent: "ok"`、`persist: "ok"`
- `parts: ["J2","R10","R8","R9"]`、`nets: 7`、`wires: 15`、`power_symbols: 1`、`ground_symbols: 2`、`labels: 5`
- `label_fallback: []`（無網路退化成「只有 stub + 標籤」）、`pins_not_in_spec: []`
- 七條網路：SYS_3V3、GND、SCAN_TX、SCAN_TX_ESP、SCAN_TRIG、SCAN_TRIG_ESP、SCAN_TX_DIV

EasyEDA `sch_Netlist.getNetlist()` 全腳讀回（2026-12-23，詳見 `g2_readback_all_pins_z4_v0.1_20261223.md`）：
- **18 支腳（J2 12 + R8 2 + R9 2 + R10 2）全部與設計網表一致**；J2-6～J2-12 讀回皆為空字串（= nc，已下 no-connect）。

磁碟 .esch2 實查：
- Designator：J2（L1276）、R9（L1311）、R10（L1340）、R8（L1369）
- 料號 META：`AM-PM2.54-V10-1*12P`（L119）、`RC0603FR-071KL`（L66）、`RC0603FR-0710KL`（L48）
- 符號 PIN 定義：J2 pin 1～12 由 y=55 遞減至 y=-55、x=-20（與 `sch_draw.py --pins` 量測 dx/dy 完全一致），R8／R9／R10 為 0603 兩腳（x=±20）。

## 6. 「Z2 以後每頁畫圖前先寫 IC 腳位對照 datasheet 典型電路」這條要求的執行

- **本頁不適用**：Z4_Scan 頁沒有 IC。頁上只有 J2（無源排針／座）與 R8／R9／R10（無源電阻）。
- QL3301L 掃碼模組**不是本板元件**，其原廠手冊未取得（G2-1），故本頁無法也無權做「IC 腳位對照 datasheet 典型電路」。
- 同樣規則已在 **Z3 頁（U4 MAX17048）落實**：`g2_u4_datasheet_pin_check_v0.1_20261223.md` 逐腳對照 datasheet L417–L433，並引用 Figure 14／Table 3（L948–L979）典型應用電路。
- **本頁缺少的等價證據是 QL3301L 的腳位對照**，已列為待確認事項第 1 項，待 G2-1 關閉後補做。

## 7. 未驗證清單

1. **J2-1～J2-5 與 QL3301L 實體腳序的對應 —— 未驗證**（原廠手冊未取得）。
2. **R9／R10 分壓比 —— 未定義**（D-003 探針未完成），10 kΩ／10 kΩ 為預留暫定值。
3. **QL3301L 的 TX 閘置電位、掃碼成功率、掃碼距離、工作電流 —— 未驗證**（D-003 規定探針完成前不定案）。
4. **QL3301L 的碼制清單 —— 未驗證**，本棒未寫入任何碼制資訊。
5. **J2 最終型式（排針 or 座）—— 待選定**；C55020531 的額定 3 A 來自庫內 description，耐壓與接觸電阻未驗證。
6. SCAN_TX 分壓節點 SCAN_TX_DIV 在本頁無下游客（ESP32 端接腳未在本專案確定），實際用途未驗證。
7. J2-6～J2-12 標記為 nc，若後續 QL3301L 需要其他訊號（例如模組使能、碼制選擇），此七腳將需重新規劃。

## 8. 待確認事項

1. **QL3301L 原廠手冊（重點：腳位順序、接腳型式、電位、工作電流）** —— 建議向供應商索取；未取得則本頁的 J2 腳序無法驗證，G2 不能對本頁給「已驗證」結論。
2. **D-003 探針的執行時程** —— 探針完成後回填 R9／R10 真實阻值與分壓比，本頁料號同步更新。
3. **J2 最終料號** —— 候選 C55020531（2.54 mm 單排 12P 直插，額定 3 A），請 PM／老闆確認採用；或待模組外形確認後改用排針。
4. **SCAN_TX_ESP 的來源** —— 網表中 R8-1 為 SCAN_TX_ESP，該訊號應來自 ESP32 端的一個 GPIO，但 G1 未指明具體腳位，請 PM 補齊或確認由 Z2 頁的某腳驅動。
5. **SCAN_TX_DIV 的下游客** —— 分壓節點接到 ESP32 哪一腳未定義，請 PM 於 Z2 頁一併指派。

## 9. 交棒稿

INTERFACES.md 需更新：網表 -> /home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/design_netlist_g2_v0.1_20261223.json（Z3_I2C_Gauge 頁：U4、R5、R6、R7、C17；Z4_Scan 頁：J2、R8、R9、R10）；EasyEDA 專案 -> /home/alex_chiang/Documents/EasyEDA-Pro/projects/barcode-scanner-ms7a37-g2-draft（Z3_I2C_Gauge 頁 uuid 89f74db323637c89；Z4_Scan 頁 uuid f2abb3e1fe2df8f9）；BOM 草稿 -> /home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/schematic_v0.1_20261223.md（Z3：U4＝MAX17048G+T10 C2682616、R5 10 kΩ、R6／R7 2.2 kΩ、C17 去耦；Z4：J2＝QL3301L 介面排針 12 腳（料號待選定）、R8 1 kΩ、R9／R10 分壓預留 0603）。

## 10. 本棒未做的事

- 未改 `DECISIONS.md`、未改 `GATES.md`、未執行 `gate_approve.py`、未標記任何關卡。
- 未動 Z1_Power／Z2_MCU／Z5_SD／Z6_USBC_Charge／Z7_J1_Bridge／P1。
- 未寫 `08_release/`、未產出 Gerber／正式 BOM／CPL。
- 未修改設計網表 `design_netlist_g2_v0.1_20261223.json`。
- 未修改 `tools/`、`skills/`、`agents/`；未安裝任何 Skill 或 MCP Server。
- 未關閉 session（交棒給 pcb-agent 前由下一棒或 PM 統一處理）。
