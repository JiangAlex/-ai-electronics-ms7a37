# G2 分棒計畫書 v0.2（草稿，待 PM 審閱後派工）

> v0.2 更新（2026-12-23）：依 PM 意見把第 1 棒拆成 1a（只畫 Z1_Power）與 1b（只畫 Z2_MCU），先用單頁驗證整條流程；新增 §5.5（設計網表沒有 C 編號）與 §5.6（deny 規則實測）。

專案：barcode-scanner-ms7a37　關卡：G2（Schematic、Datasheet、ERC）　日期：2026-12-23
撰寫：Kiro（環境修復後的建議）　對象：ms7a37-pm（派工）、ms7a37-rd（執行）

本文件是建議，不是派工，不改變 GATES.md。G2 仍是「待批准」。

## 1. 為什麼要拆

2026-12-23 的 G2-work-4 一棒要畫 8 頁，60 分鐘被 timeout 砍掉。實測：
- EasyEDA 專案 `barcode-scanner-ms7a37-g2-draft` 八頁都只剩 A4 圖框，導線 0 條（元件紀錄是被刪除的空紀錄）。
- 當天 `errors.log`：`easyeda_pro_call` 缺必要參數 `path` 9 次、EasyEDA 執行錯誤 6 次、terminal 失敗 18 次。
- 原因：RD 載入的 skill 寫死舊路徑 `/home/alex_chiang/ai-electronics/...`（含 `sch_draw.py`）；SOUL 沒有提 `sch_draw.py`。這兩項已於同日修好並重新安裝 RD 的 SOUL，**新 SOUL 要開新 session 才生效**。

## 2. 共同規則（每一棒都適用）

1. **時間上限 30 分鐘；工具呼叫上限 60 次。** 前 15 次內必須完成第 1 頁的 spec 並執行 `sch_draw.py`。超過一半額度還沒開始畫，就停止，把原因寫進待確認事項。
2. **順序固定：寫 spec → `sch_draw.py --netlist` 畫 → 讀回網表比對 → `sch_Document.save()` → 寫草稿與日誌。** 一頁畫完立刻存檔，再做下一頁。
3. **只用 `sch_draw.py`** 放元件與接線；不要用 `easyeda_pro_call` 逐顆手放元件。`easyeda_pro_call` 一定要帶 `path`。
4. **只動自己這一棒的頁面。** 不要刪除、清空其他頁，也不要重建專案。
5. **只用新專案的 session。** 現有 session：`657f7ca9-e50c-4337-923a-ea0ad51e76e8`（`barcode-scanner-ms7a37-g2-draft`）。另一個 `g2-v05` 的 session（舊目錄）不要碰。session 失效時不要自行重開專案，直接回報 EasyEDA 的錯誤代碼與原文（terminal 的 `easyeda-pro` 指令被規則擋下，不要繞過）。
6. **料號只用 G1 選型表**（`01_research/drafts/g1_part_selection_v0.1_20261221.md`）已寫的 C 編號，不要重查。查不到的列入「待補元件」，不要編造。
7. 設計網表是 `02_schematic/drafts/design_netlist_g2_v0.1_20261223.json`；每頁 spec 的 `nets` / `nc` 必須與它一致，`sch_draw.py` 會在畫之前比對。
8. spec 與結果放在 `02_schematic/drafts/g2_<頁>_spec_v0.1_20261223.json`（及 `.result.json`、`.png`）。
9. 不得自行標記關卡通過，不得執行 `gate_approve.py`。

## 3. 頁面 UUID（2026-12-23 由運行中的 EasyEDA 查得）

專案重開後 UUID 可能改變，開工前重查一次（唯讀）：
`easyeda-pro invoke --session <sid> --code 'const p = await eda.dmt_Schematic.getCurrentSchematicAllSchematicPagesInfo(); return p.map(x=>({name:x.name,uuid:x.uuid}));' --args '{}'`
（此指令含 `easyeda-pro`，Hermes 的 terminal 被規則擋下；RD 請改用 MCP `invoke`，或由 PM／老闆代查。）

| 頁 | UUID |
|---|---|
| Z1_Power | `c1677f317d802079` |
| Z2_MCU | `6e23fe6e0cc2f803` |
| Z3_I2C_Gauge | `89f74db323637c89` |
| Z4_Scan | `f2abb3e1fe2df8f9` |
| Z5_SD | `60ac0ad7f39f5316` |
| Z6_USBC_Charge | `404619a237ad8c67` |
| Z7_J1_Bridge | `01f318a5db098846` |
| P1 | `09dcdfe0e697660a` |

## 4. 分棒

| 棒 | 頁 | 內容（來源：G1 §9.1 與設計網表） | 備註 |
|---|---|---|---|
| G2-batch-1a | Z1_Power | B1 電源：TPS63020（U3）、電感、FB 分壓、Cin／Cout、電池接點與主開關 | **先驗證整條流程**：新 SOUL、skill 路徑、`sch_draw.py` 執行權限、session、存檔與落盤證據。成功才派 1b |
| G2-batch-1b | Z2_MCU | B2 ESP32 模組：U1、EN／BOOT 網路、按鍵、去耦 | 1a 通過後再派 |
| G2-batch-2 | Z3_I2C_Gauge、Z4_Scan | B7 電量計（MAX17048 U4、ALRT／SDA／SCL 上拉）；B3 掃描模組（QL3301L 12PIN、TRIG 串阻、TXD 分壓預留） | QL3301L 手冊仍未取得，TXD 路徑標「未驗證」 |
| G2-batch-3 | Z5_SD、Z6_USBC_Charge | B5 microSD；B1 的 USB-C 與充電（MCP73831 U2、Rs 2.2 kΩ） | |
| G2-batch-4 | Z7_J1_Bridge、P1 | B8 跨板連接器 J1；電源樹總覽頁 | 取決於 G2-4（Waveshare 整板接腳表）。未取得就只畫已知訊號，其餘標未驗證 |

元件到頁的對應是依 G1 區塊推定。**各 ref（U／L／R／C／J／SW）屬於哪一頁，由 RD 在 spec 裡依設計網表確認，並在回報寫明。**

## 5. 已知問題（RD 開工前要處理）

1. **G1 文件與設計網表的位號不一致**：G1 §7 寫 EN 上拉為 R9、BOOT 上拉為 R8；網表裡 BOOT 上拉是 R3、EN 上拉是 R4，R8 是掃碼 TRIG 的串阻。**以設計網表為準**，並在回報列出差異。
2. **資料庫（PostgreSQL）還沒有 G1 最終選型的料號**。庫內的 supplier_parts 是舊選型（例如 ETA6098D3K、XFL4020 電感），沒有 MCP73831（C14879）、電感 C316358、R2 C123419、Cin C77073、Cout C19704、USB-C C7469031、microSD C2680620、開關 C55200589。這些 C 編號只存在於 G1 選型表。RD 以選型表為準；補進資料庫另案處理，**不在 G2 內臨時補**。
3. **BOM 有 9 筆沒有對應元件**（L1、Q1/Q2、J1、J_BAT、SW1-SW4、J_QL、L5、FFC、D1/D2）。同樣另案處理。
4. 本機 EasyEDA 編輯器已連續執行 7 天。若呼叫逾時或無回應，不要連續重試；同一個錯誤出現 2 次就停下回報，由老闆或 Kiro 用 `eda_diag.sh` 診斷。


5.5. **設計網表只有位號與網路，沒有 LCSC C 編號**，但 `sch_draw.py` 強制每個 part 都要有合法的 `Cxxxx`。RD 要從已批准的 G1 選型表建立每頁 spec：
   - G1 已有 C 編號的，直接沿用（2026-12-23 已逐項對 EasyEDA 官方庫核對，16 個全部吻合，見 §5.7）。
   - G1 明寫「料號待 G2 選定」的（例如 I²C 上拉 2.2 kΩ、ALRT 上拉 10 kΩ、MCP73831 的 PROG／分壓電阻），由 RD 用 `part-lookup` 選定，結果存草稿。資料庫目前沒有 10 kΩ 與 2.2 kΩ 0603 電阻。
   - 不得編造料號；不得臨時改 G1 拓撲；G1 文件與網表位號不同時以網表為準，差異列入報告。

5.6. **deny 規則實測**：RD 的 `approvals.deny` 有 `*./*.py*`，擔心會擋掉 `sch_draw.py`。2026-12-23 用 Hermes 自己的 `_match_user_deny_rule` 對 `ms7a37-rd` 實測：以絕對路徑執行 `sch_draw.py`（畫圖與 `--pins`）、`module_lib.py`、`part_lookup.py` **都不會被擋**；相對路徑（`python3 ./foo.py`）與 `projects/` 內的腳本會被擋。該規則只在命令裡出現 `./` 時才命中，所以 **RD 的命令一律用完整絕對路徑，參數裡不要出現 `./` 或 `../`**。不需要修改安全規則。

5.7. **C 編號核對（2026-12-23）**：G1 選型表的 16 個 C 編號都在官方庫查到，料號一致；其中 11 個已補進資料庫（migration 012），MAX17048G+T10 已另外新增並掛上 C2682616（migration 013）。

## 6. 每棒的驗收條件

- 該棒的每一頁：spec、`.result.json`、`.png` 都在 `02_schematic/drafts/`。
- `sch_draw.py` 回報 `consistent: ok`，且 RD 另外做完 recipe 裡的 4 項人工檢查（`consistent: ok` 不代表網表或料號正確）。
- 讀回網表原文（`sch_Netlist.getNetlist`）貼進 `g2_readback_all_pins_v0.1_20261223.md`，不摘要、不改寫。
- EasyEDA 已存檔；回報寫明專案路徑、頁面 UUID、結果與待確認事項。
- 草稿 `schematic_v0.1_20261223.md` 對應章節已填。
- 全部 4 棒完成後，才進行 ERC（G2-11）、Datasheet 逐腳比對與審核包；本計畫書不涵蓋這些。

## 7. 還沒驗證的事

- 新 SOUL 與 skill 路徑修正後，RD 實際跑一棒的結果（尚未執行）。
- `sch_draw.py` 的整頁畫圖流程（只測過 `--pins` 查腳位，Z4_Scan 頁成功）。
- 30 分鐘與 60 次工具呼叫的上限是建議值，沒有實測依據。
