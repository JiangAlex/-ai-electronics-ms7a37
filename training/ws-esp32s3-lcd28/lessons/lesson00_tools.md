# 第 0 課：工具與規則（先讀完再開始第 1 課）

## 0.1 你只能用 EasyEDA MCP

- 工具：`mcp__easyeda__easyeda_pro_help`、`mcp__easyeda__easyeda_pro_discover`、`mcp__easyeda__easyeda_pro_call`。
- **terminal 裡的 `easyeda-pro` 指令、以及用 shell 碰 `~/Documents/EasyEDA-Pro/` 都被 `approvals.deny` 擋住，這是刻意的**（12-08 起，因為曾有 Agent 自己寫 JS 直接呼叫 CLI）。不要找繞路的方法，不要說「環境壞了」。所有 EasyEDA 操作都走 MCP。
- 每次 `easyeda_pro_call` 都會經過 `easyeda-guard` 外掛檢查並記錄在 `/home/alex_chiang/ai-electronics/logs/easyeda_calls.jsonl`。畫圖用的 invoke 都會放行；匯出、刪除專案或文件、讀寫檔案、連網會被擋。

## 0.2 呼叫格式（照抄）

1. 開 session
   - 建新專案時（不帶專案）：`{"path": "open", "input": {"headless": true}}`
   - 開練習專案：`{"path": "open", "input": {"path": "/home/alex_chiang/Documents/EasyEDA-Pro/projects/ws-esp32s3-lcd28-practice/ws-esp32s3-lcd28-practice.eprj3", "headless": true}}`
   - 回傳的 `value.sessionId` 記下來。
2. 執行老師的工具程式（**用 `codeFile`，不要把程式碼貼進 `code`**）：
   `{"path": "invoke", "input": {"session": "<sessionId>", "codeFile": "/home/alex_chiang/ai-electronics/training/ws-esp32s3-lcd28/tools/<工具>.js", "args": {...}, "timeout": 120000}}`
   - `session` 放在 `input` 裡面；`args` 一定是物件。
   - 回傳 `ok:true` 只代表程式跑完；工具程式自己會檢查結果，不對就丟出錯誤。
3. 收尾：`{"path": "session.close", "input": {"session": "<sessionId>", "destroy": true}}`

## 0.3 老師的工具

| 工具 | 用途 | args |
|---|---|---|
| `new_project.js` | 建專案（session 不帶專案開） | `{"name": "...", "desc": "..."}` |
| `init_docs.js` | 建 / 找 Board1、原理圖頁，回傳 `pageUuid`（可重複執行） | 不用 args |
| `block_build.js` | 放一個區塊的元件並接好每一支腳 | 見下方 |
| `check.js` | 讀回整頁網表 + ERC | `{"page": "<pageUuid>"}` |
| `clear_region.js` | 刪掉一個方框內的所有東西（重畫用） | `{"page", "x1", "y1", "x2", "y2"}` |

`block_build.js` 的 args：

```json
{
  "page": "<pageUuid>",
  "parts": [{"ref": "U4", "code": "C427602", "x": 600, "y": 3100, "rot": 0}],
  "nets": {"U4-1": "VCC", "U4-2": "GND"},
  "power": ["VCC", "3V3"],
  "ground": ["GND"],
  "nc": ["U4-4"]
}
```

- `nets` 的鍵是「位號-腳號」，**每一支要接的腳都要列**；空腳列在 `nc`。
- 工具會從每支腳往元件外側拉一段直線：朝上 / 朝下的腳接電源或接地符號，左右兩側的腳接網路標籤。同名就是同一條網路，所以兩個區塊不用畫線連起來，網路名稱一樣就通。
- 工具最後會讀回網表，`mismatches` 不是空的就代表有腳沒接對。

## 0.4 座標與方向（老師備課踩過的坑）

- 單位是 10 mil，**y 軸朝上**。元件 `x, y` 是錨點，不是中心。
- **同一種元件換料號，符號方向可能不同**（10uF C19702 和 100nF C1525 的第 1 腳一左一右）。放完一定看回傳的 `placed[].pins`（`腳號:名稱@x,y`）確認方向。
- 電容建議直放：`rot` 用 90 或 270，讓接電源的腳在上（y 較大）、接地的腳在下。放錯方向就 `clear_region.js` 清掉，換 `rot` 重放。
- 相鄰兩個元件至少間隔 60，否則接腳的短線和符號會疊在一起。
- 只在分配給你的區域內放東西。

## 0.5 料號

- 用 `part_lookup` skill 查料號（`lcsc <C編號>` 或 `search "<關鍵字>"`）。
- 優先選有完整製造商資料的料號（`Manufacturer`、`Manufacturer Part` 有值）。例如 C1525 只是陽春的 `CAP_0402`，ERC 會報 `ATTRMATCHCODE`；100nF 0402 改用 **C307331**（Samsung CL05B104KB54PNC，Basic Part）。
- 找不到跟官方相同的料號時，用接腳相同的替代料號，並在報告裡寫：官方料號、你用的料號、為什麼。

## 0.6 怎樣才算完成

1. `block_build.js` 回傳 `mismatches: []`。
2. 跑 `check.js`：
   - **`shorted` 必須是 0**。ERC 的 `ercPass` 就算是 `true` 也可能有短路（老師示範時 VCC 和 GND 短路，`ercPass` 仍是 true，只在 `GLOBALNETSHORTED` 警告裡）。
   - `SHOWDANDLING`（網路只有一端）在別的區塊還沒畫之前是正常的，報告裡寫出來即可。
   - 其他警告要說明原因。
3. 關 session。
4. 回報：專案路徑、pageUuid、每個元件用的料號、`mismatches`、`check.js` 的 ERC 摘要、遇到的錯誤原文。

## 0.7 第 1 課第一次上課的批改重點（2026-12-10）

- **args 裡的數字要寫成數字**：`"x": 600`，不要寫 `"x": "600"`。上次字串座標讓 EasyEDA 回 `数据不符合规范`，還畫出一條座標被接成 `20310020` 的怪線，把 VCC 和 3V3 短路。工具現在會自動轉換，但請照規範寫。
- **只用老師的工具，不要自己寫程式、不要去查 `doc.api`**。上次 60 次工具呼叫有一半花在自己查 API，最後沒時間關 session。工具出錯就照 0.8 停下回報，由老師修工具。
- **一定要關 session**（`session.close`）。沒關的 session 會讓 EasyEDA 卡住，下一個人就開不了。
- 預算：第 1 課大約 10 次 EasyEDA 呼叫就能做完（open、new_project、close、open、init_docs、block_build、check、close，加上查料號）。

## 0.8 失敗規則

- 每次失敗都要回報 EasyEDA 的錯誤代碼與原文。
- 同一個錯誤出現 2 次就停下回報，不要一直重試。
- 連續 3 次失敗 MCP 會暫停約 60 秒，通常是自己的參數錯了。
