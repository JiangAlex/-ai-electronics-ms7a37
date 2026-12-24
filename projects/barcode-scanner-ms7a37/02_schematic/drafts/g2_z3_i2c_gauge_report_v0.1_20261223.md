# G2 Z3_I2C_Gauge 交付報告 v0.1（草稿）

專案：barcode-scanner-ms7a37　對應關卡：G2（Schematic／Datasheet／ERC）
日期：2026-12-23　棒次：ms7a37-g2-z3z4-batch2　撰寫：ms7a37-rd（electronics-agent）
前置關卡：G1 已批准（2026-12-23）。G2 狀態：**本棒只做草稿，未執行 ERC 全板檢查，未標記任何關卡**。

## 1. 專案路徑與頁面

- 專案路徑：`/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37`
- EasyEDA 專案路徑：`/home/alex_chiang/Documents/EasyEDA-Pro/projects/barcode-scanner-ms7a37-g2-draft`
- 原理圖頁：**Z3_I2C_Gauge**，pageUuid `89f74db323637c89`
- session：`657f7ca9-e50c-4337-923a-ea0ad51e76e8`
- 磁碟原理圖檔：`/home/alex_chiang/Documents/EasyEDA-Pro/projects/barcode-scanner-ms7a37-g2-draft/sch/Schematic2/Z3_I2C_Gauge.esch2`

## 2. 料號與查證方式（逐顆）

查詢工具：`python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/part_lookup.py lcsc C2682616 C98220 C114662 C1591 C22548`（2026-12-23，exit 0，來源 `easyeda-system-library`，**不含庫存與價格**）。完整原文見 `part_lookup_z3z4_output.txt`。

| 位號 | C 編號 | 廠商／MPN | 值 | 封裝 | Tier | 狀態 |
|---|---|---|---|---|---|---|
| U4 | C2682616 | ADI(MAXIM)／MAX17048G+T10 | 電量計 IC，Iq 3 µA，2.5 V–4.5 V | DFN-8-EP(2×2) / TDFN-8 | A | **已確認**（G1 D-024 定案；官方庫規格欄位相符） |
| R5 | C98220 | Yageo／RC0603FR-0710KL | 10 kΩ ±1% 100 mW | 0603 | A | 本棒採用 G1 §3.4 之值（阻值屬 Tier C 提案） |
| R6 | C114662 | Yageo／RC0603FR-072K2L | 2.2 kΩ ±1% 100 mW | 0603 | A | 本棒採用 G1 §4.3 之值（阻值屬 Tier C 提案） |
| R7 | C114662 | Yageo／RC0603FR-072K2L | 2.2 kΩ ±1% 100 mW | 0603 | A | 同上 |
| C17 | C1591 | SAMSUNG／CL10B104KB8NNNC | 100 nF ±10% 50 V X7R | 0603 | A | 本棒選定；值有 datasheet 依據（L421「Bypass with 0.1µF to GND」） |

全部為 EasyEDA 官方庫可查之**真實料號**（無 C99 偽編號）。「建議」級的 C98220／C114662 本棒依 G1 已批准內容直接採用，**但阻值本身仍是 G1 的設計提案（Tier C），非原廠規範值**。

## 3. 產出檔案（絕對路徑）

| 項目 | 路徑 |
|---|---|
| 腳位對照 | `/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_u4_datasheet_pin_check_v0.1_20261223.md` |
| spec | `/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_z3_i2c_gauge_spec_v0.1_20261223.json` |
| result | `/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_z3_i2c_gauge_spec_v0.1_20261223.result.json` |
| 圖面 PNG（原廠匯出） | `/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_z3_i2c_gauge_spec_v0.1_20261223.png` |
| 全腳讀回 | `/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_readback_all_pins_z3_v0.1_20261223.md` |
| 本報告 | `/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_z3_i2c_gauge_report_v0.1_20261223.md` |
| 料號查證原文 | `/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/part_lookup_z3z4_output.txt` |
| 原廠 PNG 原始檔 | `/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/hd/20261223/Z3_I2C_Gauge.png` |

## 4. 腳位對照結論

詳見 `g2_u4_datasheet_pin_check_v0.1_20261223.md`。摘要：

- **U4-1～U4-9 全部與 MAX17048 datasheet 一致**（Maxim/ADI 19-6171 Rev 7；11/16，L417–L433），網表無誤，**沒有觸發停下回報的條件**。
- **CELL（腳 2）可以 nc**：datasheet L419–L420 明載 MAX17048 之 CELL「Not internally connected」，L677–L681 說明 MAX17048 的 VCELL 量測在 VDD–GND 之間（L111–L113：MAX17048 用 VDD pin，MAX17049 才用 CELL pin）。G1 §11 第 5 項的記載正確。
- **VDD（腳 3）＝ VBAT_RAW 正確**：L421–L423（MAX17048 之 VDD 為電壓感測輸入，接電池正極）、L975（Table 3，1S pack-side：Power directly from battery）。供電範圍核對：datasheet VDD 2.5 V–4.5 V（L87），本專案 1S 電芯放電截止 3.0 V、充電截止 4.2 V → 相容。
- **ALRT 開漏低電有效 → R5 上拉至 SYS_3V3 正確**：L425–L427（Open-Drain, Active-Low）、L909–L910（系統必須為 ALRT／SDA／SCL 提供 pullup）、L121（VOL max 0.4 V @ 4 mA）。
- **SCL／SDA 內建下拉與外加上拉不衝突**：內建的是 0.2–0.4 µA 的漏電流偵測下拉（L123–L125），外加 2.2 kΩ 上拉的短路電流約 1.5 mA，方向相反且量級差約 4 個數量級；內建下拉正是「匯流排斷線偵測」所需。**且外部上拉是必要的**：Note 6（L174）指出 SCL、SDA 皆低於 VIL 超過 2.5 s 時 IC 進入 sleep，無上拉則永遠讀不到 SoC。
- 全腳讀回（EasyEDA `sch_Netlist.getNetlist()`，2026-12-23）：**17 支腳全部與設計網表一致**，無一支落到別的網路；U4-2 讀回為空字串（= nc）。
- sch_draw.py 自檢：`ok: true`、`problems: []`、`consistent: "ok"`、`persist: "ok"`、`label_fallback: []`、`pins_not_in_spec: []`；nets 6、wires 21、power 1、ground 5、labels 4。
- 磁碟 .esch2 實查：Designator U4（L2331）、C17（L2366）、R5（L2393）、R6（L2422）、R7（L2451）；料號 META：C2682616（L357）、C1591（L355）、C98220（L359）、C114662（L361）。

## 5. 「Z2 以後每頁畫圖前先寫 IC 腳位對照 datasheet 典型電路」這條要求的執行

- 本棒 **Z3 有 IC（U4）**，已在畫圖前完成 `g2_u4_datasheet_pin_check_v0.1_20261223.md`：逐腳列出 datasheet 腳號與功能（含行號）、對照網表 U4-1～U4-9，並額外做三項指定確認（CELL 可否 nc、VDD 接法、ALRT 上拉與內建下拉衝突判斷）。
- 該文件同時引用 datasheet 的典型應用電路（Figure 14 / Table 3，L948–L979）作為 VDD、ALRT、QSTRT 接法的依據。
- **Z4 本頁沒有 IC**（J2 為無源排針／座、R8／R9／R10 為無源電阻），QL3301L 模組本身不是本板元件且原廠手冊未取得（G2-1），故本頁無法做「IC 腳位對照 datasheet 典型電路」，此項**在本頁不適用（誠實註記，非遺漏）**。

## 6. 未驗證清單

1. R5／R6／R7 阻值（10 kΩ／2.2 kΩ）為 G1 設計提案 Tier C，未做匯流排電容與上升時間精算，未驗證。
2. ALRT 門檻（ATHD 15 %、VALRT.MIN 3.50 V、VALRT.MAX 4.30 V）為 G1 提案值，需韌體寫入，本頁硬體不涉及。
3. 未執行全板 ERC：與 Z2（U1-18／U1-19）、Z7（J6-9／J6-10）的匯流排是否有重複上拉，需在 Z7 頁畫完後做全板層級檢查。
4. TDFN-EP 的焊膏量與散熱鋪銅由 G3（pcb-agent）處理，本棒不做 PCB。
5. 未驗證 ALRT 上拉 10 kΩ 在 ESP32 中斷腳上的 RC 與訊號完整性（匯流排速率 100 kHz，屬可接受範圍但未精算）。

## 7. 待確認事項

1. **R5／R6／R7 的阻值是否採為定案值**（10 kΩ／2.2 kΩ），請 PM 於 G2 審核包確認。
2. **ALRT 接到 ESP32-S3 的 U1-7（IO7）** —— G1 §3.4 原寫「是否接 GPIO 中斷腳待 G2 決定」，本棒已定為接 U1-7，請 PM 確認此一裁示。
3. **R6／R7 上拉電阻置放位置**：G1 §4.3 寫「置於自研板側介面端」。本頁在 Z3_I2C_Gauge（自研板上），跨板接腳 J6-9／J6-10 通往 Waveshare 整板 → 請確認「自研板側」即指本自研板，避免跨頁重複上拉。
4. C17 = C1591（0.1 µF 0603）為本棒新選定，G1 選型表原無 C 編號 → 請一併確認。
5. C17 的耐壓 50 V、X7R、±10% 皆優於需求（VBAT_RAW 最高 4.2 V），無需升級；僅請確認是否接受 0603（符合 D-016）。

## 8. 交棒稿

INTERFACES.md 需更新：網表 -> /home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/design_netlist_g2_v0.1_20261223.json（Z3_I2C_Gauge 頁：U4、R5、R6、R7、C17；Z4_Scan 頁：J2、R8、R9、R10）；EasyEDA 專案 -> /home/alex_chiang/Documents/EasyEDA-Pro/projects/barcode-scanner-ms7a37-g2-draft（Z3_I2C_Gauge 頁 uuid 89f74db323637c89；Z4_Scan 頁 uuid f2abb3e1fe2df8f9）；BOM 草稿 -> /home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/schematic_v0.1_20261223.md（Z3：U4＝MAX17048G+T10 C2682616、R5 10 kΩ、R6／R7 2.2 kΩ、C17 去耦；Z4：J2＝QL3301L 介面排針 12 腳（料號待選定）、R8 1 kΩ、R9／R10 分壓預留 0603）。

## 9. 本棒未做的事

- 未改 `DECISIONS.md`、未改 `GATES.md`、未執行 `gate_approve.py`、未標記任何關卡。
- 未動 Z1_Power／Z2_MCU／Z5_SD／Z6_USBC_Charge／Z7_J1_Bridge／P1。
- 未寫 `08_release/`、未產出 Gerber／正式 BOM／CPL。
- 未修改設計網表 `design_netlist_g2_v0.1_20261223.json`。
- 未改 `tools/`、`skills/`、`agents/`；未安裝任何 Skill 或 MCP Server。
- 未關閉 session（交棒給 pcb-agent 前由下一棒或 PM 統一處理）。
