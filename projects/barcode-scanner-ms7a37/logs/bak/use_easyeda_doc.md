# 使用 EasyEDA 的方法：原理圖、PCB Layout、機構

本文件寫的是**這個工作站實際在用的做法**，不是 EasyEDA 的通用教學。每一段都對應到本機的固定工具與實戰紀錄；命令可以直接貼。

寫入日期：2026-12-26　適用版本：EasyEDA Pro 4.1.123（bridge 4.1.123.e61f456f，Electron 36.3.1；2026-12-26 `doctor` 讀回 versionMatch）

## 0. 三個角色、一條主線

| 階段 | 誰做 | 工具 | 產物落點 |
|---|---|---|---|
| 原理圖（Schematic） | `ms7a37-rd`（electronics-agent） | `sch_draw.py`（畫）＋ `sch_check.py`（讀回驗證） | `projects/<p>/02_schematic/drafts/` |
| PCB Layout | `ms7a37-product`（pcb-agent） | `pcb_setup.py`（設定與檢查）＋ MCP `invoke`（匯入、佈線、存檔） | `projects/<p>/03_pcb/drafts/` |
| 機構（Mechanical） | `ms7a37-ceo`（mechanical-agent） | `scad_render.py`（OpenSCAD→STL）＋ `freecad_check.py`（尺寸／干涉） | `projects/<p>/04_mechanical/drafts/` |

**分工界線**：PM 只寫計畫、審核包、驗收判定；**不代畫原理圖、不代畫 PCB、不代建模**。三段的專業實作分別由上面的角色執行。

---

## 1. 共通前提（動手前必讀）

### 1.1 必須有 EasyEDA Pro 在跑，而且螢幕不能鎖

Agent 透過 EasyEDA 的 CLI 橋接控制**老闆已經開著的**編輯器。三個前提缺一不可：

```bash
export DISPLAY=:0.0
export XAUTHORITY=/home/alex_chiang/.Xauthority
```

沒有 X server 時 Electron 子程序會 segfault，症狀是「沒有回傳 JSON」，**不是**輸入格式問題。少了這兩行，後面所有分析都建立在錯誤前提上。

值要**從正在執行的 owner 程序取得，不要猜**：

```bash
for p in $(pgrep -f owner | head -3); do
  tr '\0' '\n' < /proc/$p/environ | grep -E "^(DISPLAY|XAUTHORITY)="
done
```

實測值：`DISPLAY=:0.0`、`XAUTHORITY=/home/alex_chiang/.Xauthority`（2026-12-24 G2 實測）。`:0` 與 `:0.0` 指的是同一個螢幕，兩種寫法都可用：2026-12-26 以 `DISPLAY=:0` 跑 invoke 與 `pcb_setup.py` 皆成功，`eda_awake.py` 內也是固定 `DISPLAY = ":0"`。

螢幕鎖定會讓 EasyEDA 停止處理指令 → 回報「螢幕已鎖定」時**停下回報，不要重試、不要重開 EasyEDA**（`eda_awake.py` 會先擋）。

**`unhandledRejection {}` 是雜訊，不是原因。** EasyEDA 自己的 warn log（`~/Documents/EasyEDA-Pro/logs/warn/YYYYMMDD.log`）每次 open／invoke／close 各出現一筆無內容的 unhandled promise；設定好 DISPLAY 之後照樣出現，而查詢全部成功。**判讀以「查詢是否回傳正確 JSON」為準，不以 log 有沒有 ERROR 為準。**

### 1.1.1 OFFLINE 模式：料號查不到時不要自行切換

EasyEDA 處於 OFFLINE 時元件庫查不到料號（實測：`isOffline:true`、庫清單 `[]`）。**必須由老闆在 EasyEDA 手動切 ONLINE／HALF_OFFLINE，Agent 不得代勞。** 遇到這種情況就回報「須老闆切 ONLINE」，不要嘗試切換。

### 1.2 要對到「有本專案」的那個 session

工作站上可能同時有兩個 EasyEDA 實例。bridge 只連到老闆開了專案的那個。**對錯 session 的症狀是「`session list` 有回應，但 `invoke` 一直 REQUEST_TIMEOUT」**。

做法：先 `session.list`，挑那個已經開了本專案的；找不到就用既有 session id（不要另開、���要關別人的）。

### 1.3 session 的生命週期

| 動作 | 能不能做 |
|---|---|
| 沿用既有 session | ✅ 應該這樣做 |
| 另開 headless session（`open --headless true`） | ⚠️ 只有 `part_lookup.py` 這類唯讀查詢會自己開、自己關；**畫圖／佈線不可** |
| `session.close --destroy true` | ✅ 收尾時可以（但那是別人開的 session 就不要關） |
| `session.abort` | ❌ **絕對不行** —— 會強制關掉別人的視窗並遺失未存檔內容 |
| `session.activate`／`session.stop` | ❌ 不要動 |
| 重啟／kill EasyEDA | ❌ 這是主人的桌面應用程式，掛掉就回報 |
| 用 CDP／remote-debugging 操作 | ❌ |
| 自己開 easyeda-api bridge | ❌ 現成的 CLI 路徑就是既定介面 |

### 1.4 TMPDIR 陷阱

EasyEDA 的 CLI 透過 `$TMPDIR` 裡的 socket 找執行中的編輯器。Agent profile 各自設了自己的 TMPDIR，**不指定就找不到老闆的 EasyEDA，會在同一份 userData 上再開一個**。所以所有 CLI 呼叫都要 `TMPDIR=/tmp`（`sch_draw.py`、`part_lookup.py` 內已固定）。

### 1.5 deny 規則會擋命令

本機 `approvals.deny` 對**命令列整串**做字面比對（連 shell 變數展開後的內容都掃到）。唯一可靠做法是**命令列完全不含被禁字樣**。

| 被擋的寫法 | 規則 | 替代 |
|---|---|---|
| `python3 ./relative/path.py` | `*python3 [!/~-]*` | `python3 /absolute/path.py` |
| 命令列含 `easyeda-pro` | `*easyeda-pro*` | 用 `tools/scripts/` 的固定腳本 |
| 命令列含 `01_research`／`02_schematic`／`03_pcb` 等設計目錄（**只有 PM 與 fw 角色**有這條；rd／product／ceo 沒有） | `PM_ROLE_DIR_DENY`、`FW_DENY`（`gen_agents.py`） | 這是角色分工界線：PM 不進設計目錄，交給對應角色做 |
| `bash tools/scripts/eda_diag.sh` | `*>*tools/scripts/*` | 用 `tools/scripts/` 裡允許直接呼叫的固定工具；沒有就回報 |
| `2>&1` 等重導向、管線 | 多條 | 不要加 |

**被擋就停下來，照原文回報，不要改寫法再試。** 不得另寫腳本、拼接字串、用變數組裝路徑、改檔名或拆開字串來避開 deny 規則（`gen_agents.py` 第 269–270 行）；改寫法就是繞過。替代欄只列「本來就允許的正規做法」。

### 1.5.1 MCP 呼叫格式：`path` 是必填欄位

```text
path: "invoke"
input: {
  "session": "<有效的 sessionId>",
  "code": "<JavaScript 原始碼字串>",
  "args": { ... }
}
```

**漏了 `path` 工具完全不會被執行**，症狀是「模型把 invoke 區塊當成純文字吐出來，回合結束、沒有任何檔案落盤」（2026-12-23 連續三次 G2 因此失敗）。

看到「回合結束但沒有任何產出」時，**先確認 `path` 有沒有帶**，不要急著改程式。

### 1.6 料號的唯一合法來源

**料號只能來自兩個工具查詢的結果**（D-008，skill §3d）：先查本地模組庫 `module_lib.py parts`（PostgreSQL），查不到才用 `part_lookup.py`（查 EasyEDA 系統元件庫）。人工抄寫、從 datasheet 推導、從聽來的 → 不可當正式料號。`C99xxxxxxx` 是社群偽編號，不可下單。**查不到就留空，不准編一個看起來合理的。**

```bash
export DISPLAY=:0.0
export XAUTHORITY=/home/alex_chiang/.Xauthority
python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/part_lookup.py search "TPS63020" 5
python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/part_lookup.py lcsc C15483
```

限制：`lcsc` 一次最多 **20 個** C 編號；`search` 的 limit 是 1–10。

輸出欄位名依指令而異：`search` → `devices[]`；`lcsc` → `parts{}`（**不是** `devices`）。解析前先看實際 JSON 鍵名。

---

## 2. 原理圖（Schematic）

### 2.1 流程總覽

```
設計網表 JSON（權威）
   ↓
分頁 spec JSON（每頁一個）        ← 人工寫，決定元件放哪、每支腳接哪
   ↓
sch_draw.py --pins  （先量腳位）   ← 量測，不是猜
   ↓
sch_draw.py（畫：放件 → 繞線 → 畫符號 → 讀回）
   ↓
sch_check.py（讀回 + ERC + 對網表）
   ↓
sch_export_png.py（目視用的 PNG）
```

### 2.2 第一步：先量腳位，不要從 datasheet 推

**器件 identity 已知 ≠ 腳號映射已知。** 實測踩過：工作假設寫 `1=USB_DM、2=GND、3=USB_DP`，而符號實測是 `1=IO1、2=IO2、3=GND` —— 照假設畫完會有兩條硬性短路，而且文件寫得很漂亮，錯的一路流到 BOM 與製板。

```bash
python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/sch_draw.py \
  --session <sessionId> --page <pageUuid> --pins C1855726 C15483
```

- `--pins` **必須**搭配 `--page <pageUuid>`（只給 `--pins` 會被擋）
- 一次最多 8 個 C 編號
- 輸出：每個 C 編號在 rot 0／90／180／270 四個方向的腳號、名稱、offset、出口方向
- 腳號與名稱**不隨旋轉改變** → 四向都量可當互驗
- 判讀：雙向 ESD 陣列這類「兩通道＋一支 GND」的器件，**GND 常在最後一支**，不要假設 GND 在中間

這支工具會把元件放到畫布外量完再刪掉，所以**畫 spec 之前就要跑**，不要自己亂放測試元件。

### 2.3 第二步：寫分頁 spec

spec 必須放在 `projects/<專案>/02_schematic/drafts/`（或 `training/`）底下，否則工具直接拒絕執行。

```json
{
  "page": "c1677f317d802079",
  "netlist": "/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/design_netlist_g2_v0.4_20261224.json",
  "parts": [
    {"ref": "U3", "code": "C15483", "x": 1250, "y": 3000, "rot": 0},
    {"ref": "L1", "code": "C316358", "x": 1250, "y": 2880, "rot": 180},
    {"ref": "C15", "code": "C1591", "x": 1080, "y": 2790, "rot": 90}
  ],
  "nets": {
    "U3-1": "VBAT", "U3-2": "GND", "U3-4": "SYS_3V3",
    "L1-1": "IND_L1", "L1-2": "IND_L2",
    "C15-1": "SYS_3V3", "C15-2": "GND"
  },
  "nc": ["U3-14"],
  "power": ["VBAT", "SYS_3V3"],
  "ground": ["GND"],
  "external": ["SPICLK"]
}
```

硬規則（工具會擋，不會幫你修）：

| 欄位 | 規則 |
|---|---|
| `page` | 原理圖頁的 pageUuid，`^[0-9a-f]{8,40}$` |
| `parts` | 1–60 個（大區塊要拆頁） |
| `parts[].code` | 必須是 LCSC C 編號（`^C\d{1,9}$`） |
| `parts[].x` / `.y` | 數字且**是 5 的倍數**（SCH 單位 10 mil，y 向上）；不能是字串 |
| `parts[].rot` | 只能是 0 / 90 / 180 / 270（順時針） |
| `nets` | 鍵是「位號-腳號」，值是網路名；**不能空** |
| `nc` | 本區塊刻意留空的腳，不能同時出現在 `nets` |
| `power` / `ground` / `external` | 網路名稱清單 |

**`nets` 必須涵蓋每一支接線的腳** —— 漏掉的腳在畫完會被當成意外連接。

### 2.4 第三步：畫

```bash
python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/sch_draw.py \
  --session <sessionId> \
  --netlist /home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/design_netlist_g2_v0.4_20261224.json \
  /home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_z1_power_spec_v0.4_20261224.json
```

它依序做五件事：

1. `place.js` 放上元件並**讀回每支腳的真實位置**
2. `sch_route.py` 在格線上繞線（不產生意外連接；允許交叉）
3. `wire.js` 畫線、電源／接地符號、網路標籤、no-connect 記號，並檢查每個網路是否只落在自己的腳上
4. `snap.js` 截 PNG 放在 spec 旁邊
5. 寫 `<spec>.result.json`（證據檔）

**專案底下的 spec 一定要帶 `--netlist`（或在 spec 裡寫 `"netlist"` 欄）** —— 不對照權威網表就不畫任何東西，並列出不符的項目。spec 與網表不一致時**什麼都不畫**，這是設計好的安全閘。

守護條件：送進 EasyEDA 的 JavaScript 是**固定的**（`tools/easyeda/*.js`），只傳資料。從 EasyEDA 裡不匯出、不讀檔、不上網。

### 2.5 第四步：讀回驗證（ERC）

```bash
python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/sch_check.py \
  --session <sessionId> --page <pageUuid> \
  --out /home/alex_chiang/ai-electronics-ms7a37/projects/<p>/02_schematic/drafts/<檔名>.json \
  --netlist /home/alex_chiang/ai-electronics-ms7a37/projects/<p>/02_schematic/drafts/design_netlist_g2_v0.4_20261224.json
```

這支工具跑的是**固定的** `tools/easyeda/check.js`，回傳網路對到腳的結果、parts 清單、ERC 清單；帶 `--netlist` 會另外做逐腳比對。

**為什麼用固定腳本而不是自己寫 JavaScript**：2026-12-24 在 G2 發生過四次「模型把 invoke 區塊當成純文字吐出來，回合結束、沒有任何檔案落盤」。固定工具 = Agent 只傳資料、拿檔案，不會漏跑。

**驗收時要回頭查實體**：網表改了不算修好；要用同一支量測路徑讀回（例如 `D1[1=USB_DM,2=USB_DP,3=GND]`），並確認兩個訊號網路都不含 GND。

### 2.6 第五步：目視用的 PNG

```bash
python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/sch_export_png.py \
  --session <sessionId> --project barcode-scanner-ms7a37 --page Z1 --tiles 2
```

**正式的圖面證據用這支工具，不要用 `sch_draw.py` 自動產生的 PNG。** 自動 PNG 是畫圖當下的截圖；重畫後它是舊畫面，不能當證據。

### 2.7 原理圖常見坑

| 坑 | 後果 | 怎麼避 |
|---|---|---|
| 腳號映射用猜的 | 兩條硬性短路，文件卻很漂亮 | 先跑 `--pins` 量測 |
| spec 漏掉某支腳 | 畫完被當成意外連接 | `nets` 涵蓋每一支接線的腳 |
| 只看「圖和網表一致」就過 | 網表本身電氣錯誤（實例：TPS63020 單電感拓撲被寫成雙電感） | 對 datasheet 典型電路逐腳比對 |
| 用 `sch_draw.py` 的 PNG 當證據 | 重畫後是舊畫面 | 用 `sch_export_png.py` |
| 在頁上留測試元件 | 下一棒重畫時位號衝突 | 用 `--pins`（會自動清掉） |
| 重畫不清整頁 | 舊元件跟新元件疊在一起 | `clear_region.js` 只清該區塊 |

---

## 3. PCB Layout

### 3.1 流程總覽

```
原理圖（已批准）
   ↓
pcb_setup.py import  → 原理圖匯入 PCB
   ↓
pcb_setup.py layers --copper 4    → 層數（D-021：4 層）
pcb_setup.py rules --name "..."    → 製程規則集
pcb_setup.py outline --spec ...   → 板框＋NPTH 孔＋禁布區
   ↓
pcb_setup.py autolayout --spec ... → EasyEDA 自動擺件（可取消的 job）
pcb_setup.py place_check --spec ... → 擺件檢查（邊距／禁布區／孔距／重疊）
   ↓
MCP invoke: getRatlines() → total==0 就不要重跑佈線
   ↓
MCP invoke: pcb_Drc.check() → DRC（CLI 的 drc op 會失敗）
   ↓
MCP invoke: pcb_Document.save()（只有改動板面時才呼叫）
```

### 3.2 匯入與設定

```bash
# 匯入（原理圖 → PCB）；force=true 不跳視窗
MCP easyeda_pro_call → path="invoke", input={"session":"<sid>","code":"await eda.pcb_Document.importChanges(undefined, true);","args":{}}

# 層數
python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/pcb_setup.py \
  --session <sid> --pcb <pcbUuid> layers --copper 4

# 製程規則集
python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/pcb_setup.py \
  --session <sid> --pcb <pcbUuid> rules --name "JLCPCB Capability(Multiple Layers Board)"
```

**畫原理圖不要用 MCP 一段一段畫** → 用 `sch_draw.py`（可重跑、會自動寫 `<spec>.result.json` 當證據）。PCB 端相反：`pcb_setup.py` 沒有 autoroute op，佈線必須走 MCP `invoke`。

`layers` 與 `rules` 都在 EasyEDA 的 command group 裡執行，出錯會 rollback。

**`rules` 的讀回無法證明規則真的生效** —— 讀回形狀與儲存的形狀不同，名稱也不變，所以工具回 `verified: false`。**規則真的套用了，要等 DRC 跑出預期的限值才算數。**

### 3.3 板框、NPTH 孔、禁布區

spec 是 JSON（mm，原點左下，Y 向上）：`W`、`H`、`holes[{x,y,d}]`、`keepouts[{x1,y1,x2,y2,name}]`。

```bash
python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/pcb_setup.py \
  --session <sid> --pcb <pcbUuid> outline --spec /home/alex_chiang/ai-electronics-ms7a37/projects/<p>/03_pcb/drafts/pcb_outline_v0.1_20261224.json
```

`outline_clear` 可以只移除板框、區域與自由焊盤（元件不動）。

**板框是暫定值還是定案，要寫在 spec 裡**（`_meta.status` = PROVISIONAL 或 FINAL），並在交付物中明標。若 G4 採「板框加長」方案，本板之擺位／佈線要重做 —— 這句必須寫進交付物。

本專案的實例（`03_pcb/drafts/pcb_outline_v0.1_20261224.json`）：標稱板框 49.9×69.0 mm（`_meta.status` = PROVISIONAL）；spec 目前 `holes: []`（定位孔未寫入）。D-047 已裁示四角 NPTH Ø3.2，板本地座標 (6,6)(43.9,6)(6,63)(43.9,63)，待 pcb 角色寫入 `holes` 欄。天線禁布區 `ANT_KEEPOUT` 標稱 X 16.0–34.0／Y 48.0–69.0 mm。**實際讀回的板框 bbox 是 X −0.127–50.027／Y −0.127–69.127 mm**（板框線寬 10 mil 故各外擴 0.127 mm）—— 報告裡要寫讀回值，不是標稱值。

### 3.4 擺件與擺件檢查

```bash
# EasyEDA 自己的自動擺件（可取消的 job，逾時會取消並丟棄結果）
python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/pcb_setup.py \
  --session <sid> --pcb <pcbUuid> autolayout --spec <outline.json> --max-wait 600

# 擺件檢查
python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/pcb_setup.py \
  --session <sid> --pcb <pcbUuid> place_check --spec <outline.json> \
  --edge 0.75 --exempt J3 --hole-clear 1.0 --gap 0.0
```

`place_check` 檢查：板緣淨空、禁布區侵入、孔距、元件 bbox 重疊。輸出 `result` = `ok` 或 `VIOLATIONS`，並分別給各類數量。

**`--exempt` 只豁免 edge（板緣淨空），不豁免 keepout。** 實測：J3（microSD 卡座）被 `--exempt J3` 豁免了 edge，但 keepout 違規仍是 1 筆。報告裡要把兩者分開寫，不要混成一句。

`autolayout` 的逾時會**取消 job 並丟棄已算出的結果** —— 磁碟上會只剩骨架。

### 3.5 佈線與剩餘飛線

**`pcb_setup.py` 沒有 autoroute op，`pcb_ops.js` 裡也沒有** —— 佈線要由 Agent 透過 MCP `invoke` **直接呼叫 EasyEDA editor API**（G3 實測即如此，證據檔 `03_pcb/drafts/pcb_drc_v0.1_20261225.json` 的 `tool` 欄記錄了 `pcb_Document.getRatlines`／`pcb_Drc.check`／`pcb_PrimitivePour.getAll` 等實際呼叫）。

**正確順序是「先查飛線，再決定要不要重跑」**（G3 實戰教訓）：

```
1. eda.pcb_Document.getRatlines()   → {items:[], hasMore:false, total:0}
2. total == 0（或 ≤ 5）→ 不要重跑整輪自動佈線，直接進入量測
3. 只有飛線很多時才需要 clearRouting() → autoRouting()（離線可用，最多 900 s）
```

**重跑自動佈線會把整板走線洗掉重來** —— G3 實測時飛線已是 0，若照計畫預定的「clearRouting → autoRouting」跑，會白白摧毀已完成且 DRC 0 錯誤的走線。這一條是本工作站最貴的坑。

覆銅（pour）同理：**先讀回 `pcb_PrimitivePour.getAll()` 確認銅箔已在板上**，不要隨意呼叫 `rebuildAllCopperRegions()`。

### 3.6 DRC 與存檔

```bash
python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/pcb_setup.py \
  --session <sid> --pcb <pcbUuid> drc
```

回傳含 `summary.total`／`by_category`／`clean`。

**CLI 的 `drc` 現在可用**：2026-12-26 重測 `pcb_setup.py drc` 回 ok，`summary {total: 0, clean: true}`，exit 0。G3 期間曾連續三棒回 `{"ok": false, "error": "EasyEDA 沒有回傳 JSON：invoke"}`（exit 1）；再遇到時，DRC 原文改以 MCP `invoke` 直接呼叫同一支 API 取得：

```
eda.pcb_Drc.check(true, true, true)      # 嚴格 DRC，回 summary
eda.pcb_Drc.checkDetailed()              # 明細
eda.pcb_Drc.getCurrentRuleConfigurationName()
```

**規則組讀回是 `JLCPCB Capability(Multiple Layers Board)` 才算 4 層規則組生效**（若讀回 `Two Layers Board`，內層間隙就沒被引擎檢查過）。

**存檔**走 MCP `invoke` → `eda.pcb_Document.save()`。**但純讀回量測時不要呼叫 save** —— 避免產生無意義的存檔動作（G3 實測即如此）。回報存檔結果時要列出 `.epcb2` 的路徑、mtime 與大小（headless 可能回 true 但沒落盤）。

### 3.7 禁布區覆銅要自己量，而且要確認尺度一致

**「多邊形頂點落在禁布區內的數量 = 0」不是「沒有覆銅」的證據** —— 多邊形的邊可以斜切過禁布區角落而所有頂點都在區外。

**正確做法**：用網格面積量測（把區域切格、算覆蓋格數 × 格子面積），並且要分層（Inner1／Inner2 分開算）。

**但更重要的前提是尺度一致。** 本專案踩過最貴的一次：EasyEDA 的 `pcb_PrimitivePour` 的 `complexPolygon` 單位是 **10 mil**，而 `pcb_PrimitiveRegion` 的單位是 **1 mil** —— 兩者混用時，量出「Inner2 侵入 16.06 mm²」與「交集 0.00 mm²」兩個互斥結論。真相是 **16.06 mm² 是尺度混用造成的量測假象**，補測（0.25 mm 網格 6048 點 ＋ 0.1 mm 細網格 37980 點）實測交集為 **0.00 mm²**。

**教訓：同一份數據出現兩個互斥結論時，先懷疑單位與尺度，再懷疑資料。** 這比「重算一次」有用。

另外：DRC 是否檢查內層已鋪覆銅與禁布區的關係**未經驗證**，不能拿 DRC 當證據。

### 3.8 PCB 常見坑

| 坑 | 後果 |
|---|---|
| 板框是暫定值卻當定案用 | 板框一改，擺位／佈線全部白做 |
| 只寫「DRC 0 error」不附原文 | 無法判讀，驗收退回 |
| 用頂點數量判斷禁布區覆銅 | 漏掉斜切侵入 |
| 混用 pour（10 mil）與 region（1 mil）的尺度 | 量出假象（16.06 mm²）；先確認單位再下結論 |
| 以為 `--exempt` 連 keepout 一起豁免 | 殘餘違規被誤報成已解決 |
| 自動擺件逾時 | job 被取消、結果丟棄，只剩骨架 |
| 把 MCP 呼叫寫成文字 | 回合結束、沒有任何產出（`path` 欄漏了最常見） |
| headless `save()` 回 true 就當存好了 | 沒落盤 → 交付物指向舊檔 |

### 3.9 已知會擋的規則

`tools/plugins/easyeda-guard/` 對送進 EasyEDA 的程式碼做**字串比對**，命中就擋。其中 `jlcpcb|placeOrder|\border\w*\s*\(` 這條會**誤擋 JLCPCB 規則集名稱**（那只是字串常數，不是下單 API）。

- 受影響：走 MCP 路徑設定製程規則會被 BLOCKED
- 不受影響：走 `pcb_setup.py`（CLI）同一個設定 rc=0
- 真正的下單防護仍有效

裁示件：`projects/barcode-scanner-ms7a37/logs/dispatch/todo_easyeda_guard_jlcpcb_false_positive_20251225.md`（PM 無權自行修改 guard，不在寫入白名單內）。

**現況解法：設定層數與規則集走 `pcb_setup.py`（CLI 路徑）。**

---

## 4. 機構（Mechanical）

機構這一段**不用 EasyEDA**，用 OpenSCAD 建模、FreeCAD 量測。EasyEDA 只在需要 PCB STEP 時提供讀取。

### 4.1 流程總覽

```
參數化外殼草稿 .scad（ceo 寫）
   ↓
scad_render.py  →  STL ＋ bbox ＋ sha256
   ↓
freecad_check.py info  →  尺寸、體積、有效性
   ↓
freecad_check.py interference  →  干涉體積 ＋ 最小間隙
   ↓
freecad_check.py to-step  →  STL → STEP
   ↓
機構報告（04_mechanical/drafts/）
```

### 4.2 建模 → STL

```bash
/home/alex_chiang/ai-electronics-ms7a37/tools/scripts/scad_render.py \
  /home/alex_chiang/ai-electronics-ms7a37/projects/<p>/04_mechanical/drafts/enclosure_option_a_v0.6_20261226.scad
```

守護條件：

- 輸入必須是 `projects/<專案>/04_mechanical/drafts/` 下的 `.scad`
- `include/use/import` 只能引用**同一個 drafts/ 目錄**裡的檔案（不准絕對路徑、不准 `..`）
- 輸出 STL 放在輸入旁邊、同名；**既有 STL 永不覆蓋**（要改就存新版本的 `.scad`）
- OpenSCAD 有時間上限、輸入大小上限
- 每次執行都追加到 `projects/<專案>/logs/openscad.log`

### 4.3 量測與干涉

```bash
# 尺寸／體積
/home/alex_chiang/ai-electronics-ms7a37/tools/scripts/freecad_check.py info /home/alex_chiang/ai-electronics-ms7a37/projects/<p>/04_mechanical/drafts/<檔名>.step

# 干涉量測（第三個參數是偏移 mm，可選）
/home/alex_chiang/ai-electronics-ms7a37/tools/scripts/freecad_check.py interference <外殼絕對路徑> <零件絕對路徑> [x,y,z]

# STL → STEP
/home/alex_chiang/ai-electronics-ms7a37/tools/scripts/freecad_check.py to-step /home/alex_chiang/ai-electronics-ms7a37/projects/<p>/04_mechanical/drafts/<檔名>.stl
```

守護條件：

- 輸入：同一專案內 `04_mechanical/drafts/` 或 `03_pcb/drafts/`（PCB STEP 只讀）
- 輸出：**只寫** `04_mechanical/drafts/`，永不覆蓋
- 干涉結果寫成 JSON 放在外殼旁
- FreeCAD 有時間上限；每次執行追加到 `projects/<專案>/logs/freecad.log`

工具位置：`/usr/bin/openscad`、`/snap/bin/freecad`（**FreeCAD 只有 snap 版**）。

### 4.4 機構的硬規則

**不得自行寫分析程式** —— 所有量測必須走上面這兩個固定腳本。

**沒有 PCB STEP 就只能用估算外型模型**（如 `pcb_envelope_estimate_v*.scad`），而且報告中要**明標「零件模型為估算」**，不得寫成已驗證的干涉結論。

**未量測的東西要標未驗證**：PLA 列印收縮率沒量 → 公差堆疊標「未驗證」。

### 4.5 機構常見坑

| 坑 | 後果 |
|---|---|
| 干涉模型用估算的 PCB 外框 | 結論不可信（必須標估算） |
| 列印收縮率沒量卻寫死公差 | 公差堆疊沒有依據 |
| `include` 引用 drafts/ 以外的檔 | 工具直接拒絕 |
| 覆蓋既有 STL | 證據被改寫，無法回溯 |
| 干涉結果沒寫成 JSON | 交付物沒有可查的原始證據 |

---

## 5. 證據紀律

### 5.1 什麼算證據

| 產物 | 算不算證據 |
|---|---|
| `sch_check.py` 的 `--out` JSON | ✅ 工具原始輸出 |
| `sch_draw.py` 的 `<spec>.result.json` | ✅ |
| `pcb_setup.py` 的 `status`／`drc`／`place_check` 輸出 | ✅ |
| `pcb_parity`（網表一致性） | ✅ 但要重跑，舊 session 可能已失效 |
| `freecad_check.py` 的 JSON | ✅ |
| `sch_export_png.py` 的 PNG | ✅ 圖面證據 |
| `sch_draw.py` 自動產生的 PNG | ❌ 重畫後是舊畫面 |
| 報告裡寫「0 error」但沒附原文 | ❌ 不可判讀 |
| 「工具已安裝」 | ❌ 不是「設計已完成」 |

### 5.2 沒經過對應工具實際執行並驗證的檔案，只能叫「草稿」或「參考」。

### 5.3 一次做完當棒的事，立刻把那棒的證據檔寫完

實測失敗模式：花 27 分鐘重擺元件，30 分鐘上限一到就被砍掉 → 磁碟上只剩骨架，沒有任何實質成果。**正確順序：先做完當棒的事 → 立刻把那棒的證據檔寫完 → 內容檢查通過了再進下一棒。**

交付物**必須一次寫成完整內容** —— 實測有整份報告的章節全是「（待填）」、`tool`／`timestamp` 是「（待填：…）」的情形，內容檢查會擋下含「（填實中）」「骨架」「（待填）」的檔。

### 5.4 交付物檔名

`<主題>_v<版本>_<YYYYMMDD>.<副檔名>`（例：`pcb_outline_v0.1_20261224.json`），放該階段目錄的 `drafts/` 下，**不覆蓋既有檔案**。

---

## 6. 相關文件

| 文件 | 內容 |
|---|---|
| `projects/barcode-scanner-ms7a37/logs/dispatch/queue_gate-barcode-scanner-ms7a37-g2_G2_plan.md` | G2 原理圖關的完整派工（含工具鏈與分頁做法） |
| `projects/barcode-scanner-ms7a37/logs/dispatch/queue_gate-barcode-scanner-ms7a37-g3_G3_plan.md` | G3 PCB 關的完整派工（含工具鏈、RF／Power 審查項） |
| `projects/barcode-scanner-ms7a37/logs/dispatch/queue_gate-barcode-scanner-ms7a37-g4_G4_plan.md` | G4 機構關的完整派工 |
| `projects/barcode-scanner-ms7a37/logs/dispatch/g2_z1_fix_inductor_v0.1_20261223.md` | 網表拓撲錯誤的實例（單電感 vs 雙電感）與重畫流程 |
| `projects/barcode-scanner-ms7a37/logs/dispatch/redo_g3_step4_keepout_pour_20261225.md` | 禁布區覆銅侵入的量測與揭露做法 |
| `projects/barcode-scanner-ms7a37/logs/dispatch/todo_easyeda_guard_jlcpcb_false_positive_20251225.md` | guard 誤擋裁示件 |
| `tools/easyeda/*.js` | 固定 JavaScript：`place.js` `wire.js` `snap.js` `check.js` `clear_region.js` `export_png.js` `pcb_ops.js` |
| `tools/scripts/sch_draw.py` `sch_route.py` `sch_check.py` `sch_export_png.py` `pcb_setup.py` `part_lookup.py` `scad_render.py` `freecad_check.py` `eda_awake.py` | 固定工具 |

skill `easyeda-cli-operations` 也有詳細說明，含兩個 reference。**目前只裝在 `ms7a37-pm` profile**（`~/.hermes/profiles/ms7a37-pm/skills/easyeda-cli-operations/`），ms7a37-rd／product／ceo 讀不到：

| reference | 內容 |
|---|---|
| `references/easyeda-cli-diagnostics.md` | 三種失敗指紋、診斷順序、探針腳本、deny 規則實測表 |
| `references/live-symbol-pin-verification.md` | 符號腳號實測、多實例 session 選法、`sys.exit` 坑 |
