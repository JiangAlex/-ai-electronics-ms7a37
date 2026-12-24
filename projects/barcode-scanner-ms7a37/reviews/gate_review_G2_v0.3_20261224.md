# G2 審核包：barcode-scanner-ms7a37（v0.3）

檔名：`projects/barcode-scanner-ms7a37/reviews/gate_review_G2_v0.3_20261224.md`（一個關卡一份；改版就升版號，不覆蓋 v0.1／v0.2）
撰寫：Electronics PM（AI 草稿）　日期：2026-12-24
前置關卡：G1 **已批准**（PM（ms7a37-pm），2026-12-23；證據 `01_research/drafts/g1_part_selection_v0.1_20261221.md`、`02_schematic/drafts/g1_circuit_architecture_v0.1_20261221.md`、`reviews/gate_review_G1_v0.3_20261223.md`）

> **本文件為草稿（AI 草稿），非正式版；本關（G2）未批准前不可畫正式 PCB。**
> **版本沿革**：v0.1＝第 1 次驗收後之定稿（§4 列 10 題待老闆裁示）→ v0.2＝老闆答覆後之覆核版（判定 fail，退回 RD 補件 P-1～P-7）→ **本 v0.3＝補件完成、第三次驗收（queue baton G2-review-4）通過之定稿**。v0.1／v0.2 保留原檔未刪改。
> **PM 覆核**：QA 第 4 次檢驗（`logs/verify/qa/queue_gate-barcode-scanner-ms7a37-g2_G2_qa4_1798115322.json`）結果＝pass（9 項 checks 全數 pass、21 條 unverified）。QA 的 pass 不等於本關可批准；本版已就「P-1～P-7 補件是否已實體落地」逐項覆核。

## 1. 這次要批准什麼（一句話）

原理圖（8 頁 EasyEDA 草稿，**45 顆元件／207 支腳**）之接法、datasheet 逐腳比對與 ERC 判讀收斂為可據以進入 G3（PCB Layout）的草稿基準——**前提是交付物已反映老闆 2026-12-24 之 10 題裁示（D-029～D-038），此前提已於第 19 棒補件並經本次驗收確認成立**。

**本次批准涵蓋**：`02_schematic/drafts/schematic_v0.1_20261223.md`（原理圖文件 v0.1，674 行）、`02_schematic/drafts/g2_readback_all_pins_v0.2_20261223.md`（全腳位讀回與 ERC 原文 v0.2，298 行）、權威網表 `02_schematic/drafts/design_netlist_g2_v0.4_20261224.json`（**pins 172／nc 33**，meta.status＝已採用）。

**本次批准不涵蓋**：PCB Layout（G3）、機構（G4）、BOM／CPL／Gerber 一致性（G5）、下單（G6）。

**批准後仍不會解決的事**（詳 §5）：41 筆 `OBJECTOUTSIDESHEET` 版面警告（已接受，交 G3）、QL3301L 探針三項（交實測）、Waveshare 整板接腳表（交供應商文件）、J3 microSD 原廠腳位圖（交供應商文件）、CST328 I²C 位址（若與 0x6C 衝突則重裁 D-014）、TPS63020 VINA 旁路電容缺料（D-030 已裁示接受）、SYS_3V3 之 WiFi TX 峰值複核、EasyEDA session 未關閉（程序性，交棒前處理）。

## 2. 要看的檔案（最多 5 個，依重要性）

| # | 檔案 | 一句話內容 |
|---|---|---|
| 1 | `02_schematic/drafts/schematic_v0.1_20261223.md` | 原理圖文件 v0.1（674 行）：§0 配套檔案表（權威網表 v0.4 與三個作廢版）、§1 工具鏈實測、§2 八頁分頁結構、§3 逐頁接法、§4 網表統計與三項自檢、§5 datasheet 逐腳比對、§6 ERC 逐條判讀、§7 電源與接地完整性、§8 特殊接法（含 3 項新補料）、§9 被動元件與 footprint、§10 未驗證清單（U-1～U-25）、§11 與 DECISIONS 一致性（D-001～D-038）、§12 本關不涵蓋 |
| 2 | `02_schematic/drafts/g2_readback_all_pins_v0.2_20261223.md` | 全腳位讀回與 ERC 原文 v0.2（298 行）：§0 工具鏈／session／8 頁 pageUuid、§1 專案級讀回原文（45 顆元件逐腳）、§1.1 統計、§1.2 35 支 nc 清單、§1.3 網路名稱一致性與各網路腳數、§2 各頁讀回、§3 ERC 原文與頁別切分、§4 三項自檢、§5 未驗證事項 |
| 3 | `02_schematic/drafts/design_netlist_g2_v0.4_20261224.json` | **權威設計網表**：pins **172**／nc **33**；＝D-029 指定之基準版 v0.2（166／34）＋ D-031 之 C24（＋2）＋ D-035 之 D1（＋3）＋ D-036 之 U1-8（＋1），且 D1 腳號經 EasyEDA 符號實測修正（1=IO1／2=IO2／3=GND） |
| 4 | `logs/verify/qa/queue_gate-barcode-scanner-ms7a37-g2_G2_qa4_1798115322.json` | QA 第 4 次檢驗報告：result＝pass，9 項 checks 全數 pass，21 條 unverified |
| 5 | `DECISIONS.md` | **D-029～D-038**＝老闆 2026-12-24 之 10 題裁示（D-002～D-028 為先前已確認決策，未被改動） |

## 3. 檢查清單

| # | 項目 | 結果（通過／不通過／未驗證） | 證據 |
|---|---|---|---|
| 1 | 兩個 produces 檔案皆存在、非空殼、§0～§12 全章節有實質內容 | 通過 | `schematic_v0.1_20261223.md` 674 行（L18 修訂紀錄記第 19 棒三頁重畫）；`g2_readback_all_pins_v0.2_20261223.md` 298 行（L7 標明本版為本棒實測值） |
| 2 | 網表三項自檢（一腳多網路／單點網路／NC∩已接腳）皆為 0 | 通過 | 交付物 1 §4.2 L194–L196（實測欄位 172↔172 一對一、最小網路腳數 2、nc 33＋J5-3／J5-4 不相交）；交付物 2 §1.1 L104–L106（`single_point_nets=[]`／`multi_net_pin={}`／`GLOBALNETSHORTED=0`） |
| 3 | 網路名稱跨頁一致；元件／網路／pin／nc 統計與檔案內容相符 | 通過 | 交付物 2 §1.3 L131–L134（讀回 37 ↔ 網表 37；差異僅 EasyEDA 自動編號 `$1N112`／`$1N113`／`$6N65` ↔ IND_L2／IND_L1／CHG_PROG，拓撲等價）；各網路腳數表與交付物 1 §4.1 L186 一致 |
| 4 | **PM 獨立手算網表筆數** | 通過 | PM 逐行讀 `design_netlist_g2_v0.4_20261224.json` L15–L87：pins 手算＝172、nc 手算＝33，與 §4.1 L179–L182 一致；`calc.py` 重算 `166+2+3+1`＝172、`34-1`＝33 |
| 5 | 每頁 ERC 確實執行過，原始欄位齊備、逐條判讀完、未處理 0 筆 | 通過 | PM 實讀 `g2_z1_power_spec_v0.4_20261224.result.json` L207–L216、`g2_z2_mcu_spec_v0.3_20261224.result.json` L121–L130、`g2_z3_i2c_gauge_spec_v0.1_20261223.result.json` L80–L89、`g2_z4_scan_spec_v0.1_20261223.result.json` L74–L83：皆 scope=project-level／ercTotal 41／error 0／shorted 0／ercPass true；頁別 0＋0＋21＋15＋0＋0＋0＋5＝41（交付物 1 §6.1 L372–L380、§6.2 L387）。**PM 註**：EasyEDA 無頁級 ERC API，交付物已如實標示 scope，未誇大 |
| 6 | Datasheet 比對覆蓋全部主要元件，每腳有建議接法／依據（檔名＋行號）／判定／Tier | 通過 | 交付物 1 §5.1（L211–L255，U1 41 腳）、§5.2（L261–L279，U3 15 腳）、§5.3（L285–L297，U4 9 腳）、§5.4（L303–L312）、§5.5（L318–L330）、§5.6（L334–L338）、§5.7（L342–L359） |
| 7 | 每個數值帶單位、每個料號有來源＋Tier 標記；查無結果者明寫「未驗證」 | 通過 | 交付物 1 §7.1 L420–L431（含 Tier C 假設值）、§9.1 L491–L514、§9.2 L520–L537（D1 之 Supplier Footprint 欄位標為「部分驗證」、J3 標為推定）；§10.2 U-8 明寫 Access Denied |
| 8 | 全板 I²C 上拉唯一一組（2.2 kΩ×2，自研板側）有明確確認句 | 通過 | 交付物 1 §7.4 L455 確認句、L457 佐證（I2C_SDA／SCL 各 4 腳；全專案 2.2 kΩ 共 3 顆：R6／R7 為上拉、R16 為充電 Rs） |
| 9 | §8 特殊接法全部落實（IO35/36/37、IO47/48、IO45、EN、EPAD、strapping）＋本棒 3 項新補料 | 通過 | 交付物 1 §8 L463–L483 共 19 項逐項附讀回實證；新補料見第 17–19 項（L481 D1、L482 CHG_STAT、L483 C24） |
| 10 | 被動元件符合 D-016；IC 封裝符合 D-017 且僅 MAX17048／TPS63020 為例外 | 通過 | 交付物 1 §9.1 L516（全案 0603；電源電容 0805）、§9.2 L539（僅 U3／U4 為核准例外） |
| 11 | QL3301L 探針三項一律標「未驗證（待探針）」 | 通過 | 交付物 1 §10.1 G2-1 L549、§10.2 U-12 L579、§7.1 L425（Tier C／未驗證）、§9.1 R9／R10 L501–L502；全文無臆造數值 |
| 12 | G1 §12 移交之 14 項（G2-1～G2-14）逐項有處理結果 | 通過 | 交付物 1 §10.1 L549–L562，14 列齊備，各列載「收斂關卡」與「需老闆裁示」 |
| 13 | §10 未驗證清單每項具備五欄（項目／原因／影響／收斂關卡／需老闆裁示） | 通過 | 交付物 1 §10.2 L566–L592，U-1～U-25 共 25 列；已裁示者於「需老闆裁示」欄載「已裁示（2026-12-24，見 D-0xx）」 |
| 14 | §11 一致性章節存在，無推翻已確認裁示 | 通過 | 交付物 1 §11 L615–L651（D-001～D-038 逐條）、L653 衝突檢查明載無衝突；PM 覆核 DECISIONS.md L35–L44 十列裁示，實質內容未被推翻 |
| 15 | 未出現未實際執行之檢查的「已通過」宣稱 | 通過 | 交付物 1 §10.3 L596、§12 L659–L670（明列未做 DRC／佈線／天線 keep-out／機構／韌體移植／實測／下單） |
| 16 | 交付新版交接物時有寫「INTERFACES.md 需更新：…」 | 通過 | 交付物 1 §10.4 L600–L607 共 6 條需更新列（網路表→v0.4、EasyEDA 專案與 8 頁 pageUuid、BOM 草稿、腳位表、韌體介面差異、ERC 結果）；PM 已於本棒實際更新 `00_requirements/INTERFACES.md`（該檔 L8 載明只有 PM 可改） |
| 17 | 審核包符合 `templates/gate_review_template.md` 六節；第 2 節皆為專案內相對路徑 | 通過 | 本檔 §1～§6 齊備；第 2 節 5 個檔案皆為專案內相對路徑（唯一絕對路徑為 EasyEDA 專案目錄，位於交付物 2 §0，非本檔第 2 節） |
| 18 | GATES.md G2 列欄 6 相對路徑逐字存在、欄 7 已清空、欄 3／4／5 未動 | 通過 | 欄 6 現列 13 條專案內相對路徑（含權威網表 v0.4、qa4 報告、本審核包、review_3.json、D1 實查證據），PM 已逐條驗檔存在；欄 7 已清空（老闆 10 題全答＋補件 P-1～P-7 全關閉）；欄 3＝待批准、欄 4／5 留空 |
| 19 | QA 檢驗維持 pass | 通過 | qa4 報告：result＝pass，9 項 checks 全 pass，21 條 unverified |
| 20 | 與 DECISIONS.md 已確認決策無衝突 | 通過 | 交付物 §11 L642–L651 逐條 D-029～D-038；PM 抽查 D-029（網表基準）、D-031（C24）、D-035（D1）、D-036（U1-8）、D-033（J5-3/4 不補入）、D-038（Rs 2.2 kΩ）均已實體落地 |
| 21 | 關鍵數值經 PM 獨立重算 | 通過 | `calc.py`：`166+2+3+1`→172；`34-1`→33；`1000/2.2`→454.5454545 mA（對應 D-038 與交付物 L309／L359／L508）；`3.3/2.2`→1.5 mA（I²C 上拉單支，交付物 §7.1 L429） |
| 22 | 未動 GATES.md 狀態／批准人／批准日期、未執行 `gate_approve.py`、未建正式 EDA／製造檔 | 通過 | 欄 3＝待批准、欄 4／5 空白；交付物 §12 L669 |
| 23 | **交付物已反映老闆 2026-12-24 之 10 題裁示（v0.2 之 P-1～P-5、P-6）** | **通過（本次由不通過翻轉）** | P-1 網表 v0.4 meta.status＝已採用（v0.4 L8）、v0.1／v0.3 標作廢（交付物 §0 L28–L29、L183–L184）；P-2 C24（v0.4 L68、交付物 §7.2 L440、§8 L483）；P-3 D1（v0.4 L70、交付物 §8 L481、§6.4 L412）；P-4 U1-8＝CHG_STAT（v0.4 L17、交付物 §5.1 L220、§8 L482、readback L66／L125）；P-5 統計與 INTERFACES（交付物 §4.1 L179–L186、§10.4 L602–L607＋本棒已更新 INTERFACES.md）；P-6 §10.2 裁示欄已更新（L568／L569／L570／L572／L574／L578／L582／L584／L587／L590）、§11 補列至 D-038（L642–L651） |
| 24 | **補料後已重跑 ERC 並更新 8 頁 result.json 與讀回檔（P-7）** | **通過（本次由不通過翻轉）** | 交付物 §6.1 L367–L381（2026-12-24 第 19 棒重跑，ercTotal 41／error 0／shorted 0／ercPass true）、§4.2 L190–L196（三項自檢實測 0）；PM 實讀 4 份 result.json 之 erc 區塊（見第 5 項）；三頁讀回 `diffs=[]`／`diff_count=0`（交付物 2 L140、readback 檔） |

> **殘留瑕疵（不阻擋批准，已列待辦）**：交付物 1 §12 第 10 項（L670）仍寫「144 筆 OBJECTOUTSIDESHEET」，該數值為重畫前之歷史值；本棒權威值為 41（§6.1 L372、§6.2 L387、§10.2 U-21 L588、交付物 2 §3 L205–L239 四處皆為 41）。屬敘述過期，不影響任何接法、統計或結論；PM 不得自行改寫 `02_schematic/drafts/` 之 RD 產出，故列為 RD 下次版面重排時一併更正之待辦。

## 4. 老闆要先回答的問題（批准前必須有答案；每題附 PM 建議）

**老闆已於 2026-12-24 經 8766 網頁逐題答覆 Q2-1～Q2-10（10／10 全答，無跳過）**，答案已寫入 `DECISIONS.md` **D-029～D-038**（老闆確認欄＝「老闆 2026-12-24 答覆（經 relay_queue）／已確認」）。**本節保留為裁示對照與補件關閉紀錄，已不再是待答題目；本次第三次驗收無新增裁示題（`questions` 為空陣列）。**

| # | 問題（摘要） | 老闆答覆 | 對應決策 | 交付物是否已反映 | 補件項 |
|---|---|---|---|---|---|
| Q2-1 | 權威網表版本 | (a) 採用 v0.2（pins 166／nc 34） | D-029 | **是**：本關以 v0.4（＝v0.2 基準 ＋ 三項補料，且 D1 腳號實測修正）為權威網表，v0.1 之 J3-11～J3-18 依裁示作廢（交付物 §4.1 L179–L185、§0 L27–L30） | P-1、P-5 已關閉 |
| Q2-2 | VINA 側 0.1 µF 補料 | (b) 不補 | D-030 | 是：§5.7 L348、§7.2 L441、§10.2 U-2 L569 均載「依 D-030 維持現狀、不補料」，未自行補料 | P-6 已關閉 |
| Q2-3 | 輸出電容補第 3 顆 22 µF 0805 | (a) 補 | D-031 | **是**：C24 已入網表 v0.4（L68）與 Z1 spec v0.4，Z1 已重畫並讀回實測 C24-1＝GND／C24-2＝SYS_3V3（交付物 §7.2 L440、§8 L483） | P-2 已關閉 |
| Q2-4 | PS/SYNC 接腳 | (a) 維持接 GND | D-032 | 是：網表 v0.4 之 U3-13＝GND 未改接（交付物 §11 L645） | P-6 已關閉 |
| Q2-5 | J5-3／J5-4 是否補入 nc | (b) 維持不列 | D-033 | 是：nc 33 筆不含此二腳；讀回未接 35 筆＝33＋此二腳，兩集合不相交（交付物 §4.2 L196、readback L113／L124） | P-6 已關閉 |
| Q2-6 | Waveshare 整板接腳表 | (b) 授權 PM 依 20 腳暫定先行 | D-034 | 是：J6 維持 20 腳、C7497835、`TH-2X10P`；影響標為裁示接受（交付物 §10.2 U-11 L578、§11 L647） | P-6 已關閉 |
| Q2-7 | USB ESD 保護 | (a) 加（低電容 ESD 保護陣列） | D-035 | **是**：D1＝TPD2E2U06DCKR（C1855726）入網表 v0.4（L70），Z6 已重畫並讀回 D1-1＝USB_DM／D1-2＝USB_DP／D1-3＝GND，兩 USB 網路各 4 腳且皆不含 GND（交付物 §8 L481、§6.4 L412） | P-3 已關閉 |
| Q2-8 | CHG_STAT 指派腳位 | (a) U1-8（IO15） | D-036 | **是**：v0.4 之 U1-8＝CHG_STAT；Z2 已重畫並讀回實測，CHG_STAT 網路腳數 2→3（交付物 §5.1 L220、§8 L482；readback L66／L125） | P-4 已關閉 |
| Q2-9 | CST328 I²C 位址 | (b) 視為可能與 0x6C 衝突，預留重裁 D-014 | D-037 | 是：§10.2 U-20 L587 載「確認前視為可能衝突，最遲 G3 佈線前回本專案重裁」；單一匯流排與唯一一組上拉維持 | P-6 已關閉 |
| Q2-10 | 充電 Rs 取值 | (a) 維持 2.2 kΩ（454.5 mA） | D-038 | 是：§5.4 L309、§7.1 L430、§9.1 L508、§10.2 U-23 L590 一致；PM 以 `calc.py` 重算 `1000/2.2`＝454.5454545 mA | P-6 已關閉 |

> **PM 對本關可批准性之結論**：檢查清單 24 項全部通過（第 23／24 項於本次翻轉）。交付物達標、裁示全數反映並實體落地、待確認事項已清空 → **可批准**。批准前 PM 仍會以 `gate_approve.py show` 確認無阻擋項。
> 老闆 10 題已全數答覆，**無跳過題目**；本審核包未代填任何裁示結果，PM 建議未被充作老闆答案。

## 5. 已知風險與未驗證事項（批准後仍成立的風險）

- **Waveshare 整板接腳表未取得（最高優先）**：D-034 已授權依 20 腳暫定先行，但整板供電條件與對外接腳定義仍未獲原廠文件支持，方案 A 之跨板介面成立性未驗證；取得文件後若證實未引出，須回本專案重裁改採方案 B。
- **CST328 I²C 位址未驗證（D-037）**：老闆已裁示在位址確認前視為可能與電量計 0x6C 衝突並預留重裁 D-014；取得觸控 datasheet 或實測位址後，最遲 G3 佈線前須回本專案裁示。
- **TPS63020 VINA 旁路電容缺料（D-030 已裁示不補）**：TI SLVS916I 要求 VINA↔GND 需 0.1 µF（≤0.22 µF），缺料之控制迴路供電雜音風險由 RD 於後續版本自評；此為老闆已知並接受之取捨。
- **SYS_3V3 負載之三個不確定度未收斂**：QL3301L 174 mA（Tier C，D-003 探針未執行）、背光 80／150 mA（假設）、WiFi TX 500 mA（保守包絡假設；可查證 Tier B 值 340 mA，U-19／G2-12 未複核）。兩種取值下 SYS_3V3 容量皆足夠（匯總 857.003／927.003 mA 對 Boost 2 A 裕度 1142.997／1072.997 mA，PM 已以 `calc.py` 獨立重算）。
- **QL3301L 一切數值仍是推估值**：TX 閘置電位、支援碼制、3.3 V 下成功率與距離全標「未驗證（待探針）」（U-12）；`J2-1`～`J2-5` 與實體腳序未驗證（U-13）。
- **J3（microSD C2680620）腳位為推定（U-8／U-9）**：原廠文件 Access Denied，10 腳對應為依 EasyEDA 官方符號腳名與 microSD 標準接腳之推定；`SD_DET` 是否有效未確認。
- **D1 之 EasyEDA 庫欄位未重查**：符號腳號已實查並實體驗證，但 `Supplier Footprint`／`Footprint` 欄位本棒未重查（封裝暫依元件庫存證 SC-70-3）；G5 BOM／CPL 一致性前須補。
- **`OBJECTOUTSIDESHEET` 41 筆 warning 未消除（U-21，已接受）**：全為版面／圖框座標問題，非接線錯誤；修正需重排 8 頁版面，屬 G3。重畫 Z1／Z2 後已由 144 降至 41（Z1 59→0、Z2 44→0），證其為座標問題。
- **PCB 層面尚未驗證（U-22）**：單點接地（GND／PGND）、天線 keep-out、焊膏量、D+/D− 90 Ω 差分與 skew 皆屬 G3。
- **EasyEDA session 未關閉（U-25，程序性）**：session `bca739a5-d0cc-44d1-9f58-f062f46ac297` 之 `origin=user`，agent 無權強制關閉；交棒 pcb-agent 前需由下一棒或 PM 統一關閉，避免下游同時操作同一專案。
- **本關為草稿**：兩份文件皆標「AI 草稿，非正式版」；未建立任何正式 `.epcb2`／Gerber／BOM／CPL／STL，未登入 JLCPCB、未付款、未下單，續航仍待 G6 實測（§12）。

## 6. 批准方式（G0–G5：PM 批准並報告老闆；G6：只有老闆）

- G0–G5：PM 在 terminal 執行 `python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/gate_approve.py pm-approve barcode-scanner-ms7a37 G2`，會寫報告 `reviews/gate_approval_report_G2_<日期>.md`。老闆不同意：`/gate revoke barcode-scanner-ms7a37 G2`（本機佇列制，無 Telegram 群組）。
- 先看這次會批准什麼：`python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/gate_approve.py show barcode-scanner-ms7a37 G2`
- 查狀態：`python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/gate_approve.py status barcode-scanner-ms7a37`
- **本次尚未執行 `pm-approve`**（由佇列 approve 棒執行）。
- 老闆答覆方式（本機佇列）：`/q answer`（逐題作答；跳過者維持「待確認」）。

批准的是 GATES.md 該列「AI 草稿 / 證據」欄列出的檔案。該欄現列（皆為專案內相對路徑）：`02_schematic/drafts/schematic_v0.1_20261223.md`；`02_schematic/drafts/g2_readback_all_pins_v0.2_20261223.md`；`02_schematic/drafts/design_netlist_g2_v0.4_20261224.json`；`logs/verify/qa/queue_gate-barcode-scanner-ms7a37-g2_G2_qa4_1798115322.json`；`reviews/gate_review_G2_v0.3_20261224.md`；`logs/verify/queue_gate-barcode-scanner-ms7a37-g2_G2_review_3.json`；`logs/verify/d1_pin_evidence_20261224.json`；`logs/verify/d1_pin_findings_20261224.md`。

除了 PM 的 `pm-approve`（G0–G5），AI 不得執行上述指令，也不得直接修改 GATES.md 的狀態、批准人、批准日期。
