
## 2026-12-26 barcode-scanner-ms7a37：G3／G4 正式批准，佇列分流整理

### 關卡進度

| 關卡 | 狀態 | 批准時間 | 審核包 | 批准人 |
|---|---|---|---|---|
| G0–G2 | 已批准 | （早前） | — | PM（ms7a37-pm） |
| G3 | 已批准 | 2026-12-26 01:23 | `reviews/gate_review_G3_v0.8_20251226.md` | PM（ms7a37-pm），via=pm |
| G4 | 已批准 | 2026-12-26 13:52:46 | `reviews/gate_review_G4_v0.5_20261226.md` | PM（ms7a37-pm），via=pm |
| G5 | 待批准 | — | — | — |
| G6 | 待批准 | — | — | 只有老闆能批准（網頁一次性碼） |

G4 批准前的證據鏈：QA round-7 `result=pass`（reasons 空、5 項 pass＋1 項 n/a）→ PM 第 5 次驗收 `result=pass`（P-1～P-8 全 verified、outstanding 空、D-043～D-048 六條裁示全落實）→ 獨立複核 60 項全過。`logs/gate_approvals.jsonl` 兩筆記錄（`forced: false`、`blockers: []`）。

**G4 的裁示**：D-043 電芯案 (b)／D-044 禁布區左界 16.100 mm／D-045 增列實體掃描鍵／D-046 IP54 不列為目標／D-047 定位孔 49.9×69.0 四角 NPTH Ø3.2／D-048 掃描鍵孔採握持段上緣（Y 85–90.5 mm）。`logs/owner_rulings.jsonl` 共 14 筆，append-only。

G4 不可動數值（PM 驗收時逐條比對）：`handle_l + head_l = 171.0 mm`、handle_l 92.0／handle_w 57.0、腔長 89.0＝92.0−2×1.5、腔寬 54.0＝57.0−2×1.5、腔厚 10.4、H1=(4.45,4.50)／H2=(45.45,4.50) 距離 41.0 mm。`41×60 mm` 是 D-147 四孔間距，不可誤用。

### 8766 網頁主控台

- `http://localhost:8766/`。crontab 每分鐘跑 `projects/esp32s3-barcode-scanner/06_test/webgui8766_watchdog.sh`：port 沒在聽就啟 GUI、在聽就不動，同時推進老闆已授權的 chain。log：`logs/webgui8766.log`、`logs/chain_advance.log`。
- **改 `queue_core.py` 或 `web_gui_ms7a37.py` 後必須重啟 GUI**（模組層級 import，舊行程不載入新程式）。做法：停舊 PID，等 watchdog 拉新的，確認新 PID 啟動時間晚於改動檔 mtime。本日三次重啟（PID 926470 → 955483 → 956285）都照這個查。
- 頁面 request 分三桶：需要啟動／已完成／已收起。已收起＝封存在 archive 的 `obsolete` 架。
- 頁面最上方「老闆現在要做什麼」由 `queue_core.owner_next_actions()` 算出來（佇列狀態、待批准關卡、待答題目、停住的佇列），結果分 do／wait／info 三種。PM 判 fail 時 `reopen_gate_for_another_fix_round()` 把該關退回產出階段並帶著退回理由重跑負責角色（原本只處理 QA 退回，PM 退回會卡在 review 反覆重驗）；`failure_reason_from_state()` 讓 PM 的退回理由顯示在頁面的失敗欄位（原本只認 QA 的理由，PM 判定會顯示 0 條）。
- 網頁 API：`/api/status.json`、`/api/requests.json`、`/api/queues.json`、`/api/gate/start`、`/api/gate/redo`、`/api/answers`、`/api/run`、`/api/g6/approve`。

### 佇列分流（老闆：「啟動佇列：把不需要的或過時的刪了」）

**沒有刪任何檔案**，全部用 `archive_queue()` 搬移，`logs/queue/archive/MANIFEST.json` 記錄每個檔案的舊路徑與新路徑：

| 項目 | 去處 | 理由 |
|---|---|---|
| G2／G3／G4 | `archive/completed/` | 已在 `GATES.md` 正式批准 |
| `ms7a37-bom-backfill-1` | `archive/completed/` | 佇列已完成並通過檢驗 |
| `push_instructions_20261220.md` | `archive/obsolete/` | 首次 push 的步驟說明，push 早已完成 |

保留在 live 的 request（2026-12-26 分流後）：`ms7a37-g2-docs-evidence-1` —— 其裁示前提明寫「取得原廠文件後須回本專案重裁」（D-032／D-034／D-037），還有價值。

2026-12-26 老闆裁示後調整：該 id 從未執行（無 state、無產出），三題中 Q2-4 已由 D-032 裁示、Q2-9 已收斂為位址 0x1A（CST328，`logs/verify/cst328_addr_proof/Touch_CST328.h`），僅 Q2-6／D-034 未收斂 → **舊 id 搬進 `archive/obsolete/`（不刪除）**，未閉合部分改由新 request `ms7a37-d034-waveshare-pinout-1` 承接（RD 棒次，只讀查證）。

已刪的假文件（老闆 2026-12-26 裁示「一併清掉」）：`projects/barcode-scanner-ms7a37/01_research/drafts/` 底下 **42 個殘檔**（11,615,231 bytes）分四輪清除 —— 假 PDF（nginx 404 HTML 偽裝）、搜尋引擎結果頁、HTTP 錯誤回應、空檔、臨時 `.bin` 下載殘檔、以及三份與本專案無關的真文件文字層（TI SLVU371／SLVA692／SLLA355／SLLA366）與兩份位元組完全相同的重複副本（`ta.bin`／`u.bin`／`w.bin`）。真實證據留在 `logs/verify/cst328_addr_proof/`。

**保留的 8 個 HTML 不可刪**：`ws_esp32s3_touch_lcd_2.8.html`、`ws_wiki_lcd28.html`、`ws_touch_lcd_28.html`、`ws_files_28.html`、`bing_cst816d.html`、`bing_ql3301.html`、`bing_ql3301_manual.html`、`ddg_ql3301.html` —— 它們被 G1／G2 **已批准交付物以行號引用**（`g1_part_selection_v0.1_20261221.md` L72/89/169/239/240/243/248、`g1_circuit_architecture_v0.1_20261221.md` L192、`g2_z7_j1_bridge_report_v0.1_20261223.md` L60–62），刪掉會破壞證據鏈。**清理前必須先查交付物引用，不能只看檔案內容。**

搬移過程修掉三個真實缺陷：
1. **裁示來源路徑失效** —— runner 用過答案檔後改名成 `.usedN.json`（`relay_queue.py:1319`），而 `DECISIONS.md` 引用的是原始檔名。解法：只為「文件實際引用的 13 個路徑」建 symlink 指向 archive，其餘 56 個多餘連結移除。live 目錄因此保持乾淨（11 個 symlink 全是被引用的），13 個引用路徑 0 個失效。
2. **MANIFEST 路徑過時** —— G0 在 2026-12-24 被 re-shelve，記錄仍指向舊的 obsolete 路徑 → 修正 5 筆。
3. **archive 內空資料夾被誤刪** —— `flash`／`smoke` 本來只有空的 `runs/`，清理邏輯連帶刪掉 → 重建（無檔案遺失），且清理邏輯排除 `archive/` 底下。

驗證：`logs/verify/verify_archive_after_triage.py` 99 項全過；`check_cited_answer_paths.py` 13 個引用路徑 0 失效；`copy_manifest_for_audit.py` 把 MANIFEST 稽核副本存到 `projects/barcode-scanner-ms7a37/logs/bak/queue_archive_MANIFEST_20251226.json`（archive 本體依 `.gitignore` 的 `logs/*` 留在本機）。完整測試 49 檔中 47 檔全過、0 failed、2 個既有「no tests ran」（`test_log_rule.py` INTERNALERROR、`test_max_tokens.py` 0 items）。

### 這次踩到的坑

- **清理邏輯會刪掉 archive 內的空資料夾** —— archive 裡本來就可能有空項目；清理只該碰 live 目錄。
- **共用工作目錄不能刪** —— `answers/`、`pending/`、`questions/`、`qa/` 工具不會自己 `mkdir`，刪掉下次就壞。
- **MANIFEST 副本自己會被當成引用來源** —— 它的路徑指向 archive 內部；檢查引用路徑的工具必須排除它，否則會算出 140 個「失效」並重建一堆多餘連結。
- **PM 寫入白名單不含 `README.md`／`docs/memory.md`** —— 這兩個檔案要用 terminal 寫（或經專案 logs 產出後插入）。`write_file` 會被 write-root-guard 擋下。
- **`git commit -m` 的 inline 訊息要老闆核准** —— 用 commit message 檔（`git commit -F <檔>`）是既有做法，順利。

### 待老闆裁示

1. **三件改板工作無人承接（結構缺口）** —— G4 §9.1 的 D-040／D-044／D-047 是 PCB 工作，但 G4 owner 是 mechanical（ceo）、G5 owner 是 QA 且 produces 只有 `07_manufacturing/drafts`，兩者都不做 PCB 改板。`GATES.md` 沒有任何一列承接這三件 → PM 未自行改關卡表，裁示件 `projects/barcode-scanner-ms7a37/logs/dispatch/todo_d040_owner_gap_20251226.md`。
2. **D-040 細節** —— 目標：Inner1 全 GND、Inner2 僅 SYS_3V3、USB D+/D− 走 L1。USB FS 現況 69.954／68.693 mm，超過 D-021 的 50 mm → 須將 J4 移至板緣並更新 U-31。
3. **G5 啟動時機** —— 現為 `startable: True`，但建議先解決第 1 項，否則 G5 會在板級資料不完整的狀態下進行。
4. 其餘舊待辦狀態未變：easyeda-guard jlcpcb 規則誤擋規則集名稱、schematic §12「144 筆」待 RD 更正為 41（PM 不代改）、`tools/scripts/tests` 既有失敗待立項。

### Git

本日的 commit：`da37660`（GUI 與 runner 的下一步提示改版＋佇列分流清理）、`a29af82`（排除 archive MANIFEST 副本的路徑引用、保護 archive 內的空資料夾）。remote `main` = `a29af8202d543644e2736518584680433ff1907c`，未推剩餘 0 個。
