# 已批准關卡的變更流程（設計稿 v0.1，待老闆確認）

日期：2026-12-26　撰寫：Kiro　狀態：**設計稿，尚未實作**

## 1. 要解決的問題

到了後面的關卡（例如 G5）才發現前面要改（例如 G2 原理圖），目前系統只能：

1. 老闆撤銷 G2（`gate_approve.py revoke` 會把 G2 和之後所有已批准的關卡改回「待批准」）。
2. 依序重跑 G2 → G3 → G4 → G5（`build_gate_request` 規定前一關沒批准不能啟動）。
3. 每一關都用**完整的關卡 request** 重跑：G3 會從第 1 棒重新匯入、擺件、佈線；G4 會重寫整份機構報告。

順序是對的，但每關全部重做太慢、太容易逾時，而且撤銷時沒有記錄「為什麼改、改了什麼」，下游無從判斷要驗什麼。

## 2. 原則

| # | 原則 | 理由 |
|---|---|---|
| P1 | **問題出在哪一關，就從那一關退**；之後每一關都要重新批准，**不跳關** | 下游的證據是建立在上游那一版上的，上游一改，下游的 parity、DRC、干涉、BOM 都可能失效 |
| P2 | 起點關卡做**完整修改**；下游關卡做**變更驗證**（只驗被影響的部分） | 不必每關重做，但每關都要有證據證明「這次修改沒有破壞它」 |
| P3 | 影響範圍由 **PM 提出、老闆核准**，agent 不能自己縮小範圍 | 避免為了過關而少驗 |
| P4 | 下游發現影響比變更單寫的大 → **停下改問老闆**（擴大範圍），不能自己決定 | 同上 |
| P5 | 所有檔案另存新版，不覆蓋；EasyEDA 專案修改前先備份 | 已批准的那一版要能找回來 |
| P6 | 變更前的基準 = 該關**批准當時**的證據檔（`logs/gate_approvals.jsonl` 已記錄每個檔的 sha256） | 比對有客觀依據，不靠記憶 |

## 3. 流程

```
發現要改（任何關卡：QA／PM 驗收、老闆、實測）
  │
  ▼
① PM 寫變更單草稿 CR-<nnn>
   logs/changes/CR-<nnn>_<YYYYMMDD>.json（＋同名 .md 給老闆看）
   內容：原因、要改什麼、起點關卡、影響類型、各下游關卡要驗的項目
  │
  ▼
② 老闆核准變更單（網頁「變更」區或 /q）
   核准 → 寫進 DECISIONS.md（D-0xx：核准 CR-<nnn>，起點 Gx，影響類型 T?）
   不核准 → 變更單結案（rejected），不撤銷任何關卡
  │
  ▼
③ 撤銷起點關卡（現有 gate_approve.py revoke，新增 --change CR-<nnn>）
   起點與其後已批准關卡 → 待批准；撤銷紀錄寫上 CR 編號
   自動備份：EasyEDA 專案資料夾、該關以後各關的 drafts 快照
  │
  ▼
④ 起點關卡：修改模式（完整的關卡流程，但 prompt 帶變更單）
   PM 分派 → 負責角色修改（另存新版）→ QA → PM 驗收 → pm-approve
  │
  ▼
⑤ 下游每一關依序：變更驗證模式
   PM 分派（只列這一關要驗的項目）→ 負責角色驗證（必要時修補，另存新版）
   → 寫「變更驗證報告」→ QA → PM 驗收 → pm-approve
   ├─ 驗證發現影響超出變更單 → ask：老闆決定擴大範圍（改 CR、可能要回到更前面的關卡）
   └─ 全部通過 → 下一關
  │
  ▼
⑥ 回到原本發現問題的那一關（例如 G5），照正常流程重跑
  │
  ▼
⑦ 變更單結案（closed）：列出各關新版檔案、批准時間
```

## 4. 影響類型與各關要驗的項目

由 PM 在變更單上選一種（可複選），老闆核准。

| 類型 | 例子 | 起點 | G3 要驗 | G4 要驗 | G5 要驗 |
|---|---|---|---|---|---|
| **T1 料號替換，封裝與腳位相同** | R16 換廠牌、同為 0603 | G2（或 G1） | 重新匯入後 parity 45/45、37/37；DRC；`bom_g3` 新版 | 元件高度不變 → 只更新 `bom_g4`；高度變 → 干涉重跑 | 重新匯出、重新比對 |
| **T2 封裝改變（腳位相同）** | 0603 → 0805 | G2 | 匯入、parity、擺件修補、place_check、DRC、受影響區域的 RF／Power 讀回 | 高度或外形變 → 干涉重跑 | 同上 |
| **T3 接線改變／加減元件** | 加一顆去耦電容、改 CHG_STAT 腳位 | G2 | 4 棒全部，但第 2～4 棒只處理差異元件與受影響網路；完整 parity、DRC、RF／Power | 新元件位置或高度 → 干涉重跑 | 同上 |
| **T4 只有 PCB** | 線寬、DRC、禁布區、D-040 內層 | G3 | （起點） | 板框與元件位置不變 → 只確認；有變 → 干涉重跑 | 同上 |
| **T5 只有機構** | 外殼開孔、螺柱 | G4 | — | （起點） | STL 一致性 |
| **T6 板框或元件位置改變** | 板框加長 | G3 或 G4 | 擺件、佈線、DRC 全部 | 干涉全部 | 同上 |

每一項都對應一個**可客觀檢查**的工具輸出（parity JSON、DRC JSON、interference JSON、`bom_check` 結果），runner 用現有的 `step_check_problems` 檢查。

## 5. 變更單格式（`logs/changes/CR-<nnn>_<YYYYMMDD>.json`）

```json
{
  "id": "CR-001",
  "project": "barcode-scanner-ms7a37",
  "status": "draft | approved | in_progress | closed | rejected",
  "found_at": "G5",
  "found_by": "QA（queue_gate-…-g5_G5_qa1_….json）",
  "reason": "R16 料號 C25804 停產",
  "change": "R16 改用 C… （同 0603、同 2.2 kΩ）",
  "start_gate": "G2",
  "impact": ["T1"],
  "verify": {
    "G3": ["parity", "drc", "bom"],
    "G4": ["bom"],
    "G5": ["full"]
  },
  "baseline": {"G2": "<批准時 review_sha256>", "G3": "…", "G4": "…"},
  "decision": "D-0xx",
  "history": [{"at": "…", "event": "approved", "by": "owner"}]
}
```

- `baseline` 由工具從 `logs/gate_approvals.jsonl` 填入，不手寫。
- `verify` 的項目名稱對應第 4 節的固定清單，agent 不能自己新增「不驗」的項目。

## 6. 下游關卡的「變更驗證報告」

每關一份：`<該關 drafts>/change_<CR>_<Gx>_v0.1_<日期>.md`，加上原本的證據 JSON 新版。內容固定：

1. 變更單編號、這一關要驗的項目（照抄變更單）。
2. 每一項：工具命令、輸出原文（或 JSON 路徑）、和基準版的差異、結論（不受影響／已修補／超出範圍）。
3. 新版交付物清單（例如 `pcb_v0.2_…md`、`bom_g3_v0.2_…csv`），以及「INTERFACES.md 需更新：…」。
4. 超出範圍的發現 → 列為 ask，不自行處理。

runner 的內容檢查：報告存在、mtime 晚於棒次開始、每個 `verify` 項目都有對應的工具輸出檔、`bom_check` 通過。

## 7. 需要的系統修改（確認設計後才實作）

| # | 位置 | 修改 |
|---|---|---|
| S1 | `tools/scripts/gate_approve.py` | `revoke` 新增 `--change CR-<nnn>`：撤銷紀錄寫 CR 編號；同時把變更單 `status` 改 `in_progress`。批准（`pm-approve`）時若該關屬於進行中的變更單，要求有變更驗證報告 |
| S2 | 新工具 `tools/scripts/change_tool.py` | `new`（PM 建草稿、自動填 baseline）、`show`、`close`；`snapshot`（撤銷前備份 EasyEDA 專案資料夾與各關 drafts 到 `backups/`） |
| S3 | 新工具 `tools/scripts/netlist_diff.py` | 兩版設計網表逐腳差異（新增／刪除／改網路），給 T2／T3 判斷影響的元件與網路 |
| S4 | `bom_check.py` | 加 `--diff <基準版>`：列出列的新增／修改／標刪 |
| S5 | `queue_core.build_gate_request` | 讀進行中的變更單：起點關卡帶「修改模式」prompt；下游關卡改用 `GATE_CHANGE_STEPS`（依 `verify` 項目組出較短的棒次與內容檢查） |
| S6 | `relay_queue.py` | 不用改流程；沿用 `work_steps` 與 `step_check_problems` |
| S7 | 8766 網頁 | 「變更」區：PM 草稿列表、老闆核准／退回、進度（目前在哪一關）；「下一步」顯示變更單要老闆做的事 |
| S8 | skill `ai-electronics-workflow` 與各角色 prompt | 寫入第 2 節原則與變更驗證報告格式 |
| S9 | 測試 | 撤銷帶 CR、下游 request 只含指定項目、超出範圍時 ask、baseline 正確 |

## 8. 要老闆決定的事

| # | 問題 | 建議 |
|---|---|---|
| Q1 | 變更單由誰起草？ | PM 起草；任何角色發現問題都寫進回報，由 PM 轉成變更單 |
| Q2 | 變更單用網頁核准，還是寫進 DECISIONS.md 就算核准？ | 兩者都要：網頁按核准，系統同時寫一列 DECISIONS（留紀錄） |
| Q3 | 下游關卡的變更驗證，退回次數是否另計？ | 沿用每關最多退回 2 次 |
| Q4 | 小變更（T1）的下游關卡是否可以合併成一張派工，一次驗 G3、G4？ | 不建議：每關仍要各自批准，才能維持「前一關批准才能下一關」；但 T1 的每關只有 1 棒，很快 |
| Q5 | EasyEDA 專案在修改前的備份要保留幾份？ | 每張變更單一份，放 `backups/`，結案後保留 |
| Q6 | 實作順序 | 先 S1、S2、S5（能跑最小流程），再 S3、S4、S7，最後 S8、S9 |

## 9. 範例：G5 發現 R16 料號停產

1. G5 QA 報告寫「R16 C25804 停產」→ PM 起草 CR-001：起點 G2、影響 T1、G3 驗 parity／DRC／BOM、G4 驗 BOM、G5 全部。
2. 老闆在網頁核准 → DECISIONS 新增 D-0xx；`revoke G2 --change CR-001` → G2～G4 變回待批准；EasyEDA 專案與 drafts 自動備份。
3. G2（修改模式）：HW 改 R16 料號、重畫受影響頁、`sch_check` 讀回 ERC、`bom_g2_v0.2` → QA → PM 批准。
4. G3（變更驗證，1 棒）：重新匯入、parity 45/45、37/37、DRC 0、`bom_g3_v0.2`、變更驗證報告 → QA → PM 批准。
5. G4（變更驗證，1 棒）：元件高度不變 → `bom_g4_v0.2`、報告註明不需重跑干涉 → QA → PM 批准。
6. G5 照正常流程重跑 → 通過 → CR-001 結案。
