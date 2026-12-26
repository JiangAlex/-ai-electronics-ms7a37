## 佇列與 8766 網頁主控台

本工作站的佇列（queue）是 PM 派工給專業 Agent 的執行單位。每件工作是一個 **request**（JSON），由 `relay_queue.py` 逐棒（baton）交給不同 profile 執行，每棒結束由 QA（`orgarch-qa`）檢驗，最後 PM 驗收。

### 啟動

- **網頁**：`http://localhost:8766/`（Tailscale 端需登入）。老闆在這裡按「啟動佇列」、「啟動 Gx」、回答問題、批准 G6。
- **自動拉起**：crontab 每分鐘跑 `projects/esp32s3-barcode-scanner/06_test/webgui8766_watchdog.sh`。若 8766 沒在聽就啟動 GUI；若在聽就不動（不會重啟迴圈）。同一支 watchdog 也會推進老闆已授權的 chain。
  - **改 `queue_core.py` 或 `web_gui_ms7a37.py` 後必須重啟 GUI**（模組層級 import，舊行程不會載入新程式）。方式：停止舊 PID，等 watchdog 每分鐘拉起新的；確認新 PID 的啟動時間晚於改動檔案的 mtime。
  - log：`logs/webgui8766.log`、`logs/chain_advance.log`。
- **終端機**：`python3 tools/scripts/relay_queue.py status` 看佇列狀態；`run <queue>`、`answer`、`approve --choice once`。

### 頁面怎麼算「老闆現在要做什麼」

頁面最上方「下一步」不是猜的，是 `queue_core.owner_next_actions()` 從佇列狀態、待批准關卡、待答題目、停住的佇列算出來的。四種結果：

- **do**（要老闆做）：有指令待批准、有題待回答、佇列停住了、等 PM 驗收、該關的前置還沒完成 → 這時按「啟動 Gx」。
- **wait**（不用動作）：佇列正在跑。
- **info**：狀態說明，例如「舊派工從沒執行過，而該關已批准，可能已過時（可封存）」。
- 沒有任何 do／wait 時會明講「目前沒有要你做的事」。

**PM 退回的關卡可以再推**：PM 判 fail 會把該關退回產出階段（`reopen_gate_for_another_fix_round()`），帶著退回理由重跑負責角色，而不是卡在 review 反覆重驗。PM 的退回理由會顯示在頁面的失敗欄位（`failure_reason_from_state()`）。

### 頁面上的三個 request 桶

| 桶 | 意義 |
|---|---|
| 需要啟動 | 還沒跑過，或停下來等你動作 |
| 已完成 | 佇列跑完並通過檢驗，或該關卡已在 `GATES.md` 正式批准 |
| 已收起 | 封存在 archive 的 `obsolete` 架上（被取代、失敗、從來沒做過的實質工作） |

封存不是刪除。`logs/queue/archive/` 有兩個架（`completed`／`obsolete`）與 `MANIFEST.json`，記錄每個被搬走檔案的舊路徑與新路徑。

2026-12-26 分流後，live 只留可啟動的 request。當時保留的是 `ms7a37-g2-docs-evidence-1`，因為它的裁示前提明寫「取得原廠文件後須回本專案重裁」（D-032／D-034／D-037）。2026-12-26 老闆裁示後，該 id 因三題中有兩題已閉合（Q2-4 已由 D-032 裁示、Q2-9 已收斂為位址 0x1A）而過時，**已搬進 `archive/obsolete/`（不刪除）**；其唯一未閉合的 Q2-6／D-034 改由新 request `ms7a37-d034-waveshare-pinout-1` 承接。其餘已批准關卡、完成佇列與過時的推送說明都搬進 archive。

**清理規則**：只用 `archive_queue()` 搬移，不直接刪。已批准的關卡與完成的佇列 → `completed`；過時或沒做過實質工作的 → `obsolete`。裁示紀錄（`DECISIONS.md`）會引用 `logs/queue/answers/…` 當來源證據，而 runner 用過答案檔後會把它改名成 `.usedN.json`，所以搬移後要為**文件實際引用的路徑**建立 symlink 指向 archive，引用才不會失效。共用工作目錄（`answers/`、`pending/`、`questions/`、`qa/`）不要刪 —— 工具不會自己建立。

### 現況（2026-12-26）

`projects/barcode-scanner-ms7a37`：G0–G4 已批准，G5（製造）待批准，G6 只有老闆能批准。

| 待老闆裁示 | 內容 |
|---|---|
| 三件改板工作無人承接 | G4 §9.1 的 D-040／D-044／D-047 是 PCB 工作，但 G4 owner 是 mechanical、G5 owner 是 QA 且只產出製造草稿 → 需在流程上插入 PCB 棒。裁示件 `logs/dispatch/todo_d040_owner_gap_20251226.md` |
| D-040 細節 | USB FS 總長現為 69.954／68.693 mm，須降到 D-021 的 50 mm 內（J4 移板緣、U-31 更新） |
| G5 啟動時機 | 現為可啟動，但建議先解決上面那項，否則 G5 會在板級資料不完整的狀態下進行 |

