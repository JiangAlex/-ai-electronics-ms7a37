# S0 盤點結果：共用程式裡寫死的專案值（Redmine #164）

日期：2026-12-26　工具：`tools/scripts/hardcode_inventory.py`（唯讀，可重跑）　完整明細：`logs/verify/hardcode_inventory.json`

## 1. 基線數字（S2 驗收用）

| 指標 | 現況 | S2 目標 |
|---|---|---|
| 共用程式中，寫死的專案值（程式碼＋字串，含派給 agent 的 prompt） | **464** | 0 |
| 同上，只是註解、docstring、說明文件 | 214 | 可保留 |
| 共用程式中含 `ms7a37`／`barcode-scanner` 的行數（和先前 grep 同口徑） | 224 | 0（註解除外） |
| 有寫死值的共用檔案數 | 45 | 0 |
| 測試與評測資料的命中數 | 1375 | 不要求歸零 |
| 安裝紀錄與規則文件的命中數 | 241 | 歷史紀錄，不改 |

「共用程式」指引擎（`06_test` 非測試檔）、`tools/`、`skills/`、`agents/`、`templates/`、`PROJECT_TEMPLATE`。`code`＝會執行的程式碼；`string`＝字串，其中大部分是派給 agent 的 prompt 文字。

## 2. 寫死的值有哪些（共用程式）

| 類別 | 程式碼 | 字串 | 註解／說明 | 怎麼處理（S2） |
|---|---|---|---|---|
| 專案名稱（ms7a37、barcode-scanner-…） | 4 | 198 | 62 | 改成專案參數，路徑用 `projects/<p>/` 組出 |
| 角色 profile（ms7a37-pm、orgarch-rd …） | 0 | 136 | 73 | 改讀 `workflow.json` 的 `roles`，共用一組角色 |
| 根路徑 /home/alex_chiang | 3 | 62 | 69 | 改由安裝位置推得（`Path(__file__)`），不寫絕對路徑 |
| EasyEDA session id | 0 | 8 | 2 | 不入設定，執行時用 `session.list` 對專案名查 |
| EasyEDA PCB／頁面 id | 0 | 17 | 0 | 同上，從 session 查 |
| 寫死的合格數（45/45、37/37） | 0 | 12 | 0 | 移到 `workflow.json` 的 `expect` |
| 板框與禁布區尺寸 | 0 | 8 | 0 | 從專案 spec 讀，工具內不得出現 |
| 特定料號 | 0 | 16 | 8 | 只留在專案 prompt，不放共用程式 |
| 裁示編號（D-0xx、Q-Gn-n、U-nn）；不列入歸零驗收 | 0 | 166 | 24 | 屬某專案的歷史，隨該專案 prompt 移走 |

## 3. 哪些檔案要動（共用程式，依命中數排序）

| 檔案 | 角色 | 含專案名的行 | 命中 |
|---|---|---|---|
| `projects/esp32s3-barcode-scanner/06_test/queue_core.py` | engine | 94 | 432 |
| `tools/scripts/gen_agents.py` | tool | 18 | 66 |
| `projects/esp32s3-barcode-scanner/06_test/web_gui_ms7a37.py` | engine | 8 | 33 |
| `skills/shared/ai-electronics-workflow/SKILL.md` | skill | 11 | 28 |
| `tools/scripts/relay_queue.py` | tool | 8 | 24 |
| `projects/esp32s3-barcode-scanner/06_test/web_gui_test_instance.py` | engine | 2 | 21 |
| `tools/scripts/orgarch_status_web.py` | tool | 2 | 21 |
| `tools/scripts/gate_approve.py` | tool | 6 | 18 |
| `projects/esp32s3-barcode-scanner/06_test/archive_queue_move.py` | engine | 14 | 17 |
| `tools/scripts/build_parts_evidence.py` | tool | 8 | 17 |
| `agents/firmware.md` | agent_doc | 4 | 14 |
| `tools/scripts/profile_names.py` | tool | 0 | 14 |
| `projects/esp32s3-barcode-scanner/06_test/restore_g0_deliverables.py` | engine | 5 | 12 |
| `projects/esp32s3-barcode-scanner/06_test/verify_restored_g0.py` | engine | 2 | 12 |
| `tools/plugins/write-root-guard/__init__.py` | tool | 3 | 12 |
| `agents/product-manager.queue.md` | agent_doc | 0 | 11 |
| `projects/esp32s3-barcode-scanner/06_test/verify_restore_bytewise.py` | engine | 4 | 11 |
| `agents/product-manager.md` | agent_doc | 0 | 9 |
| `agents/electronics-design.md` | agent_doc | 4 | 8 |
| `projects/esp32s3-barcode-scanner/06_test/webgui8766_watchdog.sh` | engine | 6 | 8 |
| `projects/esp32s3-barcode-scanner/06_test/verify_against_qa_profile.py` | engine | 4 | 7 |
| `tools/scripts/fw_flash.py` | tool | 3 | 7 |
| `skills/mechanical/freecad-check/SKILL.md` | skill | 3 | 6 |
| `tools/scripts/sch_check.py` | tool | 1 | 5 |
| `agents/manufacturing-qa.md` | agent_doc | 0 | 4 |
| `agents/mechanical-cad.md` | agent_doc | 0 | 4 |
| `agents/pcb-design.md` | agent_doc | 0 | 4 |
| `projects/esp32s3-barcode-scanner/06_test/queue_runner_with_retry.py` | engine | 2 | 4 |
| `skills/mechanical/openscad-render/SKILL.md` | skill | 1 | 4 |
| `skills/parts/part-lookup/SKILL.md` | skill | 2 | 4 |
| `tools/plugins/queue-control/__init__.py` | tool | 2 | 4 |
| `tools/scripts/sch_draw.py` | tool | 2 | 4 |

另有 13 個檔案各 1–3 處，明細見 JSON。

## 4. 觀察

- `queue_core.py` 一個檔案就有 432 處命中（含 94 行有專案名），佔共用程式大部分。其中多數是 G2／G3／G4 的派工 prompt 文字，裡面寫了專案檔名、session id、PCB 頁面 id、合格數（45/45、37/37）、板框尺寸。S3 把量測改成 python 步驟後，這些 prompt 大部分可以直接刪掉，不必改寫。
- **`skills/`、`agents/`、`templates/` 的 .md 檔雖然歸在「說明」欄，但它們是 agent 每次會讀的指示**，裡面有 101 處寫死的專案值（14 個檔案）。S2 要和程式一起處理，不能因為是文件就略過。
- `profile_names.py` 本來就是 profile 名稱的對應模組，它的 14 處是正當的集中點；S2 可以把它擴充成讀 `workflow.json`。
- 引擎本身放在 `projects/esp32s3-barcode-scanner/06_test/`，所以掃描範圍包含它；S1 搬到 `tools/workflow/` 後路徑改變，但命中數不變。
- 設計稿第 1.2 節寫 `web_gui_ms7a37.py` 有 10 處，實測為 8 行（含 `esp32s3-barcode` 的字樣才是 10）；以本表為準。
- 有 `ms7a37`／`barcode-scanner` 字樣、但不在掃描範圍的地方：`skills/pcb` 2 個檔、`shared` 5 個、`training` 1 個。專案目錄、備份和紀錄本來就是專案內容，不算寫死。

## 5. 重跑方式

```bash
python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/hardcode_inventory.py --out /home/alex_chiang/ai-electronics-ms7a37/logs/verify/hardcode_inventory.json --summary
```

S2 完成後再跑一次，`shared_must_be_zero_code_and_string` 必須是 0。

## 6. 進度更新（2026-12-26，S1／S2 之後）

盤點口徑在 S2 調整過：`ms7a37` 是這台主機的代號，不是專案名，所以主機名與角色代號（`orgarch-*`）不再算專案值；刻意保留的主機層名稱用 `# hardcode-ok` 標記。下表用**同一把新尺**量 S1 commit 與現況。

| 指標 | S1 commit 時 | 現況 | S2 目標 |
|---|---|---|---|
| 共用程式寫死的專案值（程式碼＋字串） | 207 | **67** | 0 |
| 含 `ms7a37`／`barcode-scanner` 的行數 | 207 | 119 | 0（註解除外） |
| `queue_core.py` 行數 | 6123 | 5139 | — |

剩下的 67 處：`gen_agents.py` 18、`queue_core.py` 11（G1 重做派工的文字、韌體路徑）、`build_parts_evidence.py` 10、`relay_queue.py` 9、其餘小檔。

## 7. 進度更新（2026-12-26，tools/scripts 處理後）

| 指標 | S1 commit 時 | S2 引擎後 | 現況 |
|---|---|---|---|
| 共用程式寫死的專案值（程式碼＋字串） | 207 | 67 | **25** |
| 含專案名的行 | 207 | 119 | 86 |

剩下的 25 處分兩類，都需要老闆決定才能處理：

| 類別 | 位置 | 處數 | 卡在哪裡 |
|---|---|---|---|
| 韌體路徑 | `gen_agents.py`、`fw_flash.py`、`write-root-guard`、`queue_core.py` | 9 | 老闆已決定「韌體不再用就先備份再刪」，但還沒說韌體用不用。用的話路徑要改成專案參數；不用的話這 9 處直接刪 |
| G1 重做派工的文字 | `queue_core.py` `propose_redo_dispatch` | 8 | ms7a37 的 G1 料號、規格書、章節名。要改寫成專案資料函式，排在 S3／S4 |
| G3 舊步驟文字 | `queue_core.py` 第 1020、1034 行 | 2 | `build_work_steps` 內的 G3 舊文字，隨 S3 一起移出 |
| 舊佇列名單 | `archive_queue_move.py` | 4 | 一次性的封存腳本，名單本身就是 ms7a37 的佇列名 |
| 其他 | `gen_agents.py` 範例文字 | 2 | 角色說明裡舉的例子 |

另外改列為「一次性腳本」、不計入共用程式：`tools/scripts/build_parts_evidence.py`（2026-12-20 為 esp32s3 專案組裝料號證據，查詢清單整份是該專案的）、`tools/scripts/phase5_test.sh`（舊 `aie-localmodel-test` profile 的測試，仍指向舊路徑 `/home/alex_chiang/ai-electronics/`）。建議之後搬回各自的專案或 `backups/`。
