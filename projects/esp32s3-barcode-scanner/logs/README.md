# logs/ 檔案分類（2026-12-15 老闆指示，Redmine #157）

| 位置 | 放什麼 | 誰寫 |
|---|---|---|
| `logs/worklog.md`、`logs/next_work.md` | 工作紀錄、待辦（只新增，不改舊紀錄） | 任何 Agent |
| `logs/dispatch/` | 交棒稿、分派訊息（`dispatch_<主題>_<版>_<日期>.md`） | PM |
| `logs/worklog/` | 各輪的詳細工作紀錄（`worklog_<主題>_<日期>.md`） | 各 Agent |
| `logs/verify/` | 驗算、核對、查證用的紀錄與結果 | PM／各 Agent |
| `logs/bak/` | GATES.md、DECISIONS.md 修改前的備份 | PM |
| `logs/gate_approvals.jsonl`、`part_lookup.log`、`freecad.log`、`openscad.log` | 工具自動寫入，不要搬動 | 工具 |

規則：不要把新檔直接丟在 `logs/` 根目錄，依上表放進子資料夾；用完且沒有被 GATES.md／DECISIONS.md 引用的暫存檔要刪除。
