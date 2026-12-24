---
name: easyeda-design-recipe
description: "electronics-agent（原理圖）與 pcb-agent（PCB）共用：用 EasyEDA MCP 在 EasyEDA Pro 畫原理圖與 PCB 的已驗證步驟（Kiro 2026-12-03 實測）：開專案、依 LCSC 編號放元件、帶網路名稱接線、網表核對、ERC（`sch_check.py`，Kiro 2026-12-24 實測讀回與 ERC 可用）、匯入 PCB、板框、擺件、自動佈線、DRC、存檔。要在 EasyEDA 建立或修改設計時先讀。"
version: 0.4.4
platforms: [linux]
metadata:
  hermes:
    tags: [EasyEDA, Schematic, PCB, AutoRoute, DRC]
---

# easyeda-design-recipe：EasyEDA 原理圖 → PCB 已驗證步驟

先遵守 `ai-electronics-workflow`。**G1 未經老闆批准，不得建立正式 Schematic；G3 未批准，不得輸出正式 Gerber。** 批准前只能做草稿專案，專案名稱要含 `draft`。

## 分工（2026-12-08 老闆決定）

| 誰 | 做哪幾步 | 對應關卡 |
|---|---|---|
| electronics-agent（orgarch-rd；MS-7A37 為 orgarch-hw） | 1–8 與 ERC：建專案與原理圖頁、放元件、位號、接線、網表核對、ERC、存原理圖 | G2 |
| pcb-agent（orgarch-product；MS-7A37 為 orgarch-pcb） | 9–15：從 electronics 存好的專案匯入 PCB、板框、擺件、佈線、DRC、存 PCB | G3 |

- **同一時間只能有一個 Agent 操作同一個 EasyEDA 專案。** electronics 交棒前必須 `sch_Document.save()` 並關閉 session（第 15 步），在交棒訊息寫明專案路徑（`~/Documents/EasyEDA-Pro/projects/<name>/<name>.eprj3`）、原理圖頁 UUID、網表核對與 ERC 結果。
- pcb-agent 不改原理圖；發現原理圖錯誤時寫進待確認事項，交回 electronics。electronics 不做 PCB 步驟。

## 工具

- 只用 EasyEDA MCP：`mcp__easyeda__easyeda_pro_help`、`..._discover`、`..._call`。每次呼叫都經過 `easyeda-guard` 外掛檢查（2026-12-08 起）：一般畫圖與唯讀查詢直接執行；匯出 Gerber / BOM / CPL、刪除專案或文件、讀寫檔案系統、連網、`mode` / `config` 會被擋下（被擋就停下並寫進待確認事項，**不要改寫程式碼繞過**）；`stop`、開專案目錄外的檔案會跳出老闆批准。所有呼叫都記錄在 `ai-electronics/logs/easyeda_calls.jsonl`。
- **`easyeda_pro_call` 一定要帶 `path`**（命令路徑，例如 `invoke`；不確定時先用 `easyeda_pro_help` 不帶 path 看頂層，或 `easyeda_pro_discover` 搜尋），參數放在 `input` 物件。漏掉 `path` 會直接報錯、不會執行。
- 回傳太大時，Hermes 會把完整結果存到 `$TMPDIR/hermes-results/<id>.txt`（每個 profile 自己的 `cache/scratch`，不是 /tmp），用 `read_file` 讀該路徑即可，不要改用 terminal 繞路。
- 先用 `help` / `call doc.api` 確認簽名，**不要憑記憶寫參數**。
- 程式碼用 `call` 執行 `invoke`（`--code` 或 `--code-file`，資料用 `__CLI__.args` 傳），**每一步一個 invoke**，失敗才容易定位。
- 每一步前在回覆中說明這一步要做什麼（老闆在群組看得到進度）；跳出批准時等老闆決定。

> EasyEDA 操作參考（Source API、等待同步點、session、doc 查詢）：skill `easyeda-cli`（EasyEDA 官方，2026-12-12 安裝）。
> 檔案格式參考（欄位定義、檔案驗證）：skill `easyeda-format`（EasyEDA 官方，2026-12-12 安裝）。它只用來查格式與檢查檔案，**畫圖仍照下節用 `sch_draw.py`**。

## 原理圖畫法（2026-12-11 起，強制）

原理圖要畫成人看得懂的圖：**依功能擺放元件，元件之間畫真正的線**。不要再用「每支腳拉一小段線加標籤」的畫法（那只有網表對，人看不出電路）。

### 擺放規則（你決定，寫進 layout spec）

1. **一張圖分區塊**，一個功能一個區塊（電源輸入、充電、穩壓、MCU、USB、I2C、顯示、SD、對外接頭…）。區塊之間留 ≥ 150 的空白，一個區塊一個 spec。
2. **訊號左進右出**：輸入（電源進來、接頭、感測器）放左邊，輸出（負載、下一級）放右邊；IC 放區塊中間。
3. **電源在上、地在下**：兩腳元件（R、C、L、二極體）直放，接電源或訊號的腳在上，接地的腳在下。**只能用 `rot` 調方向**（0 / 90 / 180 / 270，順時針；用 `--pins` 查各角度哪支腳朝上），**絕對不要為了方向對調兩支腳的網路**（有極性的元件會接反；2026-12-11 C31 / C32 就是這樣錯的）。
4. **去耦電容緊靠它服務的電源腳**（同一側、距離 50–120）；上拉 / 下拉電阻靠近它的訊號腳；晶振與負載電容靠近 IC 的晶振腳。
5. **間距**：元件之間 ≥ 60，IC 外圍要留出拉線的走道（每側 ≥ 80）。座標用 5 的倍數，數字不要寫成字串。
6. **網路名稱**：電源 / 地放進 `power` / `ground`（工具會自動放電源符號、每支地腳各一個地符號）；會連到其他區塊的網路放進 `external`（工具會放一個網路標籤）；區塊內部的網路工具會直接畫線連起來。

### 設計網表（2026-12-12 起，強制）

畫任何區塊之前，先把整張板子的接線寫成**一份設計網表**，這是唯一的接線依據：
`projects/<專案>/02_schematic/drafts/design_netlist_v<版>_<日期>.json`
```json
{"pins": {"U4-1": "VCC", "U4-2": "GND", "C8-1": "GND", "C8-2": "VCC"}, "nc": ["U4-4"]}
```
（也可以寫成 `{"nets": {"VCC": ["U4-1", "C8-2"], ...}, "nc": [...]}`；腳號是 EasyEDA 符號上的號碼，用 `--pins` 查。）
- 每個 layout spec 的 `nets` / `nc` 必須和設計網表完全一致：`sch_draw.py --netlist <設計網表>`（或 spec 裡寫 `"netlist": "<路徑>"`）會在畫之前逐腳比對，不一致就**什麼都不畫**，列出哪幾支腳不同。`projects/` 底下的 spec 沒給設計網表會被拒絕。
- 要改接線：先改設計網表（另存新版本、寫進 DECISIONS 或待確認事項），再改 spec。不要只改 spec 讓它「過關」。

### 工具：`sch_draw.py`（擺放之後的事都交給它）

1. 用 MCP `open` 開專案取得 `sessionId`，用 `init_docs` 或 `dmt_Board.getAllBoardsInfo()` 取得原理圖頁 `pageUuid`。
2. **先查腳位再擺**（不要自己放測試元件）：
   `python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/sch_draw.py --session <sessionId> --page <pageUuid> --pins <C編號> <C編號> ...`（一次最多 8 個；同一批要一次查完，不要反覆試：每次放置再刪除都會在頁面檔留下空紀錄）
   回傳每個料號在 rot 0 / 90 / 180 / 270 時，每支腳的腳號、腳名、相對元件 x, y 的位置（`dx`, `dy`）與出線方向（`leaves`）。用它決定 rot（兩腳元件：接電源 / 訊號的腳 `leaves: up`、接地的腳 `leaves: down`）與元件間距（引腳前方要留 ≥ 25）。
3. 用 `write_file` 寫 layout spec：`projects/<專案>/02_schematic/drafts/<區塊>_layout_v<版>_<日期>.json`：
   ```json
   {"page": "<pageUuid>",
    "parts": [{"ref": "U4", "code": "C427602", "x": 600, "y": 3100, "rot": 0},
              {"ref": "C8", "code": "C19702", "x": 440, "y": 3040, "rot": 270}],
    "nets": {"U4-1": "VCC", "U4-2": "GND", "U4-3": "VCC", "U4-5": "3V3", "C8-1": "GND", "C8-2": "VCC"},
    "nc": ["U4-4"], "power": ["VCC", "3V3"], "ground": ["GND"], "external": []}
   ```
   `nets` 要列出**每一支要接的腳**（「位號-腳號」，腳號是 EasyEDA 符號上的號碼）；不接的腳放 `nc`。
4. terminal 執行（一定用 `python3` 開頭，不要加 `2>&1` 等重導向）：
   `python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/sch_draw.py --session <sessionId> --netlist <設計網表完整路徑> <spec 完整路徑>`
   工具會：放元件 → 讀回真正的腳位 → 繞線（只走水平 / 垂直，不碰別條網路的腳、不在別條網路的線上轉彎或停下；交叉可以，EasyEDA 交叉不會相連）→ 畫線、電源 / 地符號、標籤、NC → 讀回網表逐條核對 → 在 spec 旁存 PNG。
5. 看回傳 JSON：
   - `mismatches`（錯誤，沒有畫任何東西）：spec 和設計網表不一致，逐條照著改 spec；`hints` 會指出對調網路的兩腳元件 → 改 rot。
   - `ok: true` 且 `problems: []` 才算畫好。
   - `label_fallback`：這些網路找不到乾淨的路，改用標籤連（連線仍正確，但圖不好看）→ 把相關元件拉開或換位置，重畫。
   - `pins_not_in_spec`：符號上有、spec 沒寫的腳 → 補進 `nets` 或 `nc`。
   - `missing`（錯誤）：腳號跟 EasyEDA 符號對不上 → 錯誤訊息裡有符號的真實腳號與腳名，照著改。
6. **一定要看 PNG**（`vision_analyze` 讀 spec 旁的 `.png`）：元件有沒有照功能排、線有沒有擠在一起、有沒有難以辨認的交叉。不好就重畫。
7. 重畫：MCP `invoke` 執行 `codeFile: /home/alex_chiang/ai-electronics-ms7a37/tools/easyeda/clear_region.js`，args `{"page", "x1", "y1", "x2", "y2"}`（用回傳的 `region`），再改 spec 重跑。**只清自己這個區塊的範圍。**
8. 全部區塊畫完（或要交讀回證據時）：用固定工具讀回網表並跑 ERC，**不要自己寫 JavaScript 經 MCP 讀回或跑 ERC**（2026-12-24 G2：自寫讀回程式時，模型 4 次把工具呼叫印成文字、沒有執行，整棒沒有產出）：
   `python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/sch_check.py --session <sessionId> --page <pageUuid> --out <projects/<專案>/02_schematic/drafts/xxx_check_v<版>_<日期>.json> --netlist <設計網表完整路徑>`
   - 結果檔內有讀回原文（`readback.pinNets` 逐腳網路、`readback.parts` 每顆元件的 C 編號與 MPN、`readback.erc` ERC 明細）與設計網表逐腳比對（`diffs`）；交件時引用這個檔案，讀回證據不用再手抄。
   - `shorted` 必須是 0；`diffs` 必須是空的；ERC 警告逐條說明（別的頁還沒畫時，`SHOWDANDLING` 網路只有一端是正常的）。
   - 比對的是連線，不只名稱：沒有網路標籤的網路 EasyEDA 會自動命名（例如 `$2N89`），連線正確時列在 `notes`，不算差異；要不要補標籤由你判斷並在報告說明。
   - exit 0＝沒有短路、沒有差異；2＝讀回成功但有問題；1＝讀不到（照錯誤原文回報，不要重試超過 1 次）。
   - `easyeda_pro_call` 只用在固定工具沒有涵蓋的操作（例如開專案、存檔、關 session）。
9. 存檔、關 session（見下節），交付時附每個區塊的 spec、PNG 路徑與 check 結果。

## 交件前自我檢查（必做，2026-12-16 老闆指示）

**`sch_draw.py` 自動產生的 PNG 只供參考，不能當圖面證據**（2026-12-23 g2-z1-1a：RD 發現它可能是未重畫的舊畫面）；交件的圖面證據一律用 `sch_export_png.py` 匯出的 PNG。

`sch_draw.py` 的 `consistent: ok` 只代表「圖和網表一致」，**不代表網表或料號是對的**（12-15 Z5：R18 放錯成 100 kΩ、D5 齊納接反，工具都顯示通過）。每畫完一區，交件前自己做完下面 4 項，結果寫進回報，不要等老闆或 Kiro 檢查：

1. **料號對數值**：讀 result.json 的 `bom`（實際放上的型號與數值），逐一對照料號表的「用途／應有值」。不符就改 spec 另存新版重畫。
2. **極性**：讀 result.json 的 `polarity`（每顆有極性元件的腳名 → 網路）。二極體、LED、電晶體、有極性電容逐顆寫出電流方向並確認合理，例如：
   - 上鉗位二極體：A＝訊號、K＝電源；下鉗位：K＝訊號、A＝GND。
   - LED：A 接限流電阻（往電源），K 接開關（往 GND）。
   - NPN：E 接 GND（低側開關），B 經電阻接控制訊號。
   換料號時，**新料號的 pin1 可能是 A 也可能是 K**（12-15：amber C729291 pin1=A，綠色 C5252984 pin1=K），一定要重查 `--pins`。
3. **看圖**：用 `vision_analyze` 看 result.json 的 PNG：元件和線都有畫出來（不是空白）、文字沒有嚴重重疊、沒有被畫面切掉。
4. **修正**：前 3 項有錯就自己改（spec 或網表另存新版），每區最多 3 次；網表的改動要另寫一份變更說明。只有「需要產品決定」的事（例如 LED 顏色）才問老闆。

回報第一行固定寫：「自我檢查：料號 OK／極性 OK／圖面 OK」，有問題就寫出問題與修正方式。

### 高解析度 PNG（逐字核對位號／阻值，2026-12-16）

result.json 的 PNG 解析度不夠讀小字。要逐字核對（G2 全部畫完的整體檢視必做，單區有疑問時也可用）：

```
python3 tools/scripts/sch_export_png.py --session <sid> --project <專案> [--page Z5] [--width 3600] [--tiles 2]
```

- 輸出到 `projects/<專案>/02_schematic/drafts/hd/<YYYYMMDD>/<頁名>.png`；`--tiles 2`（或 3）另外切成 2×2（3×3）張有重疊的小圖。
- 不給 `--page` 就匯出全部頁（空白頁自動略過）。
- 用 `vision_analyze` 一次看一張小圖，逐顆對照 `bom` 的位號、數值、料號。

## 螢幕鎖定會讓 EasyEDA 停止（2026-12-15）

- D500MA 螢幕鎖定時，EasyEDA 不處理任何指令，只會等到逾時（12-15 18:12～22:32 實例）。
- `sch_draw.py`、`part_lookup.py` 執行時會自動讓螢幕保持不鎖（最後一次使用後 30 分鐘），並先用 15 秒確認 EasyEDA 有回應。
- 回報「螢幕已鎖定」或「15 秒內沒有回應」時：**停下來回報老闆，不要重試、不要重開 EasyEDA、不要呼叫 activate／open**。

## Session（**每個 invoke 都要帶 session**，2026-12-08 實測）

`invoke` 沒帶 `session` 會被 EasyEDA 拒絕：`VALIDATION_ERROR: (root): must have required property 'session'`。正確順序：

1. 開專案取得 session：
   `easyeda_pro_call` → `{"path": "open", "input": {"path": "/home/alex_chiang/ai-electronics-ms7a37/projects/<專案>/02_schematic/easyeda/<name>/<name>.eprj3", "headless": true}}`
   → 從回傳的 `value` 取出 `sessionId`（記下來，整個步驟都要用）。
2. 每一步：
   `easyeda_pro_call` → `{"path": "invoke", "input": {"session": "<sessionId>", "code": "<async 函式內容>", "args": {...}}}`
   - `args` 必須是物件（不能是陣列）；程式碼用 `__CLI__.args` 讀。
   - 回傳 `ok:true` 只代表程式有跑，不代表操作成功：在程式碼裡自己檢查結果，不對就 `throw`。
3. 收尾：`{"path": "session.close", "input": {"session": "<sessionId>", "destroy": true}}`
4. 不確定 session 還在不在：`{"path": "session.list"}`。

`session.abort` 會強制關掉任何視窗（包括別的 Agent 的），未存檔內容會遺失 → 會跳出老闆批准，平常不要用。

## 失敗處理與回報（強制）

- **每次失敗都要回報 EasyEDA 的錯誤代碼與原文**（例如 `VALIDATION_ERROR: (root): must have required property 'session'`），不要只寫「session 失效」「橋接逾時」這類結論。
- **同一個錯誤出現 2 次就停**，在回覆中列出：哪一步、送出的 `path` 與 `input`（程式碼可節錄）、錯誤代碼與原文、你判斷的原因、下一步建議。不要一直重試。
- 連續失敗 3 次，Hermes 會暫停這個 MCP 約 60 秒（`MCP server 'easyeda' is unreachable after 3 consecutive failures`）。這通常是**自己的參數錯誤**造成，不是伺服器壞掉；先修參數，不要等它恢復後重送同樣的呼叫。
- `open` 回 `REQUEST_TIMEOUT`（EasyEDA 自己的 60 秒上限）：操作可能其實還在進行。先等 30 秒，用 `doctor` 確認伺服器在線，再用 `session.list` 看該專案是否已經有 session；有就直接用，沒有才重送一次 `open`。第二次仍逾時就停下回報。
- 每次呼叫的放行 / 擋下與結果（成功或錯誤代碼、訊息）都記在 `/home/alex_chiang/ai-electronics-ms7a37/logs/easyeda_calls.jsonl`，回報時可以引用。

## 步驟（每一步都要檢查回傳 `ok`）

| # | 動作 | 已驗證要點 |
|---|---|---|
| 1 | 建專案 | `dmt_Project.createProject(name, name, undefined, undefined, desc, undefined, "eprj3")` 可能回傳 `undefined` 但實際已建立在 `~/Documents/EasyEDA-Pro/projects/<name>/`。之後用 `open`（帶 `path` 指向 `<name>.eprj3`、`headless: true`）開啟取得 session，見上方「Session」 |
| 2 | 建原理圖 / PCB / 板子 | `dmt_Schematic.createSchematic`、`dmt_Pcb.createPcb`；回讀 `getSchematicInfo` 的 `parentBoardName`，沒有才 `dmt_Board.createBoard(schUuid, pcbUuid)`。用 `dmt_Board.getAllBoardsInfo()` 取得原理圖頁 UUID 與 PCB UUID |
| 3 | 開文件 | `dmt_EditorControl.openDocument(uuid)` 再 `waitForDocumentReady`；不開文件，畫布 API 都無效 |
| 4–7 | **放元件、位號、接線、核對網表：一律用上一節的 `sch_draw.py`**（2026-12-11 起）。以下 4–7 是工具內部做的事，只在除錯時參考 | |
| 4 | 放元件 | `lib_Device.getByLcscIds("C…")` 取得器件 → `sch_PrimitiveComponent.create(dev, x, y, undefined, 0, false, true, true)`；用 `getAllPinsByPrimitiveId` 讀引腳的 `getState_PinNumber/PinName/X/Y` |
| 5 | 位號 | `sch_PrimitiveComponent.modify(id, { designator: "U1" })` |
| 6 | 接線 | `sch_PrimitiveWire.create([x1, y1, x2, y2], "<網路名>")`：起點用**引腳原始座標**（不要四捨五入），同名網路自動連通 |
| 7 | 核對網表 | `sch_draw.py` 畫完會自己核對；整頁或交件前用 `sch_check.py --netlist`（見上節第 8 點）。工具內部用 `sch_Netlist.getNetlist()`，不要自己寫 |
| 7b | ERC | **用 `sch_check.py`（見上節第 8 點）**，它呼叫 `sch_Drc.check(false, false, true)`（tools/easyeda/check.js，訓練課程用過）。不要自己找 API、不要自己寫程式；工具失敗時標「ERC 未執行」並附錯誤原文，不要捏造結果 |
| 8 | 存原理圖 | `sch_Document.save()` |
| 9 | 匯入 PCB | 開 PCB 文件 → `pcb_Document.importChanges(undefined, true)`（`force=true` 不跳視窗） |
| 10 | 板框 | `pcb_MathPolygon.createPolygon(["R", 0, 0, W, H, 0, 0])` → `pcb_PrimitivePolyline.create("", 11, poly, 10, false)`。**PCB 單位 mil**（1 mm = 39.37 mil）；多邊形用 SVG 座標（y 向下），元件座標用笛卡兒（y 向上）→ 板內 y 為負值 |
| 11 | 擺件 | `pcb_PrimitiveComponent.modify(id, { x, y })`；離板框至少 0.5 mm |
| 12 | 自動佈線 | `pcb_Document.clearRouting()` → `pcb_Document.autoRouting()`（離線可用，最多 900 秒）；檢查 `successNetsCount == totalNetsCount`，再用 `getRatlines()` 確認 `total == 0` |
| 13 | DRC | `pcb_Drc.check(false, false, false)` 回傳是否通過；`check(false, false, true)` 取得明細 |
| 14 | 存 PCB | `pcb_Document.save()`；headless 可能回 true 但未落盤 → 回報時列出 `.epcb2` 檔案時間與大小 |
| 15 | 收尾 | `{"path": "session.close", "input": {"session": "<sessionId>", "destroy": true}}` |

## 回報時要寫清楚

- 專案路徑、原理圖頁與 PCB UUID、每一步結果。
- 網表核對結果（幾個引腳、有沒有不一致）；ERC 結果與明細，或「ERC 未執行」與原因。
- 自動佈線網路數、剩餘飛線、DRC 結果與明細。
- 這是草稿；自動佈線未做阻抗、電流、RF 考量，**不代表 G2 / G3 通過**。
- 不輸出 Gerber / BOM / CPL（G3、G5 未批准）。

參考實作（Kiro 驗證腳本，唯讀）：`/home/alex_chiang/ai-electronics-ms7a37/projects/_eda_tests/`
