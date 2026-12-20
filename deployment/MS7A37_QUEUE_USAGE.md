# MS-7A37 佇列執行環境 使用說明（v0.1）

日期：2026-12-19
適用主機：ASUS-D500MA（user `alex_chiang`）
工作區：`/home/alex_chiang/ai-electronics-ms7a37`

本文件回答「建好之後怎麼執行」。兩條路：**老闆在終端機直接跑**（現在可用），與 **Telegram `/q`**（plugin 已裝好，但 PM 的 Telegram token 目前是空的，還不能走）。

---

## 0. 一句話版

PM 寫佇列請求檔 → 老闆在終端機跑一行 `relay_queue.py run <檔>` → 佇列自己派棒、QA 驗收、寫 state。

```bash
python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/relay_queue.py \
  run /home/alex_chiang/ai-electronics-ms7a37/logs/queue/requests/<佇列名>.json
```

---

## 1. 目前環境狀態（實測 2026-12-19）

| 項目 | 狀態 | 證據 |
|---|---|---|
| 六個 gateway | `active running` | `ms7a37-gw@ms7a37-{pm,rd,product,ceo,qa,fw}.service` |
| 六個 API | LISTEN | `127.0.0.1:8660`～`8665` |
| orgarch 通道 | 未受影響 | `127.0.0.1:8650`～`8654` 仍 LISTEN |
| 佇列 state | 隔離 | `/home/alex_chiang/ai-electronics-ms7a37/logs/queue/` |
| 佇列設定 | 隔離 | `~/.config/ms7a37-queue/`、`~/.cache/ms7a37-queue/` |
| QA 自動驗收 | 開啟 | `host_overrides.json` 的 `qa_check: true` |
| PM `/q` plugin | 已裝、已啟用 | `queue-control`、`gate-approval`（`plugins list` 顯示 enabled） |
| PM Telegram 身分 | **空的** | `ms7a37-pm/.env` 的 `TELEGRAM_BOT_TOKEN` 長度 0；config.yaml 無 telegram platform block |

→ 所以 **Telegram `/q` 現在還不能用**（見 §6），終端機路線（§2～§5）已完整可用。

---

## 2. 日常流程：三步

### 步驟 1：PM 寫佇列請求檔

檔案放 `logs/queue/requests/<名稱>.json`，名稱只能用英數、`-`、`_`。

最小可用範例（batons 模式）：

```json
{
  "name": "my-queue-1",
  "notify": null,
  "batons": [
    {
      "id": "rd-step1",
      "profile": "ms7a37-rd",
      "timeout": 1800,
      "prompt": "請做第一步的工作……（完整指令寫這裡）",
      "needs":    ["projects/esp32s3-barcode-scanner/02_schematic/drafts/design_netlist_g2_v0.12_20261216.json"],
      "produces": ["projects/esp32s3-barcode-scanner/02_schematic/drafts/design_netlist_g2_v0.13_20261219.json"]
    },
    {
      "id": "qa-step1",
      "profile": "ms7a37-qa",
      "timeout": 900,
      "prompt": "請驗收 rd-step1 的產出……",
      "produces": ["projects/esp32s3-barcode-scanner/reviews/qa_rd_step1_v0.1_20261219.md"]
    }
  ]
}
```

欄位說明：

| 欄位 | 必填 | 說明 |
|---|---|---|
| `name` | 是 | 佇列名，同時當 state 檔名 |
| `notify` | 否 | 填 `null` 或省略＝不外送通知；只能填 `null`／`none`／`~/.config/ms7a37-queue/notify.json` 的 `target` |
| `batons[].id` | 是 | 棒次 id，同一佇列內不可重複 |
| `batons[].profile` | 是 | `ms7a37-pm` / `ms7a37-rd` / `ms7a37-product` / `ms7a37-ceo` / `ms7a37-qa` / `ms7a37-fw`（原角色名 `orgarch`／`orgarch-rd`… 也可，會自動解析） |
| `batons[].prompt` / `prompt_file` | 二擇一 | 指令本體；`prompt_file` 指檔案，必須存在 |
| `batons[].needs` | 否 | 前置檔案，缺任一個該棒直接判 failed 不啟動 |
| `batons[].produces` | 建議必填 | 該棒必須產出的檔案（絕對路徑或相對 `ai-electronics-ms7a37` 的路徑）。**沒有產出就算失敗** |
| `batons[].timeout` | 否 | 該棒 timeout 秒數，預設依角色而定 |
| `batons[].easyeda` | 否 | 該棒需要 EasyEDA 序列化鎖（避免跨通道衝突） |

`stages` 模式（關卡制：`G0`→`G6` 自動推進，含 PM 審核包與老闆批准點）用另一組欄位：`project`、`stages[]`（每個含 `gate`、`owner_profile`…）。要開關卡制佇列時另外跟 PM 說，格式我另外給。

### 步驟 2：老闆啟動

```bash
python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/relay_queue.py \
  run /home/alex_chiang/ai-electronics-ms7a37/logs/queue/requests/my-queue-1.json
```

其他常用旗標：

| 旗標 | 效果 |
|---|---|
| （無） | 正常跑。已完成的棒會跳過（可續跑） |
| `--restart` | 忽略先前 state，所有棒重跑 |
| `--dry-run` | 用假 agent 跑，**不送任何真實請求**，只驗佇列流程 |

想先看流程再真跑 → 建議第一次都先 `--dry-run` 一次。

### 步驟 3：看狀態

```bash
python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/relay_queue.py status
```

輸出格式：

```
my-queue-1  done  12-19 09:30
  1. rd-step1             ms7a37-rd        done
  2. qa-step1             ms7a37-qa        done
```

state 檔：`logs/queue/<佇列名>.state.json`（含每棒 status／qa 結果／note）
QA 報告：`logs/queue/qa/<佇列名>__<棒次>_qa<n>.json`
每棒對話輸出：`logs/queue/<佇列名>/NN_<棒次>.output.txt`

---

## 3. 佇列跑到一半需要老闆介入的兩種情況

### 情況 A：某棒有指令需要批准（write_approval 造成）

佇列會停下來，state 變 `waiting_owner`，並寫出待批准清單。

老闆看：

```bash
python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/relay_queue.py approve
```

（會列出每筆：佇列／棒次／profile／指令內容／已等多久）

批准：

```bash
python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/relay_queue.py approve once
```

選項：`once`（這一次）／`session`（這個任務）／`always`（永久，加進允許清單）／`deny`（拒絕）。
多筆待批准時要先挑哪一筆（選單）或用 `approve once 2` 指定第 2 筆。

批准完再跑一次 `run`（同一個佇列檔）即可續跑。

### 情況 B：PM 有問題要老闆回答

state 變 `waiting_answer`，問題寫在 `logs/queue/questions/`。

```bash
python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/relay_queue.py answer
```

互動式逐題作答（↑↓ 選、Enter 確定、數字鍵直接選、`q` 取消）。可用 `skip` 跳過＝維持「待確認」。
答完會自動續跑佇列。不想立刻續跑：加 `--no-resume`。

---

## 4. 關卡批准（G6 只有老闆能批）

`relay_queue.py` 有一個 `gate` 子命令，直接包 `gate_approve.py`：

```bash
# 批准 G6（花錢下單，只有老闆能做）
python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/relay_queue.py gate \
  --project esp32s3-barcode-scanner --gate G6 --action approve

# 撤銷
... --action revoke
```

注意：`gate` 必須在互動式終端機執行（`gate_approve.py` 需要 tty）。PM 自己只能批 G0～G5，走 `gate_approve.py pm-approve`；G6 一定由老闆在終端機或群組下指令。

---

## 5. 韌體燒錄

`host_overrides.json` 的 `fw_flash_approval: true` ＝ 燒錄流程保留、每次實燒都要老闆批准。

燒錄申請會出現在待批准清單裡（`kind: "flash"`，選項只有 `once`／`deny`）。老闆批 `once` 才會真的燒。
韌體目前只編譯過（`lcd2` env 成功，RAM 54.7%／Flash 69.2%，`firmware.bin` 已產出），**尚未燒錄**。

---

## 6. Telegram `/q`（plugin 已裝，但現在走不通）

PM profile 的 `queue-control` 與 `gate-approval` 兩個 plugin 都已安裝並啟用，功能是：

```
/q status                     佇列、待批准、待回答
/q run <id> [--dry-run]       啟動 logs/queue/requests/<id>.json
/q approve                    列出待批准
/q approve <once|session|always|deny> [編號]
/q answer                     看 PM 的題目和目前答案
/q answer <題號> <選項編號|a|b…|skip|文字>
/q answer done                送出（沒答的當跳過），佇列接著跑
/q answer reset               清掉已輸入的答案
```

限制與現況：

1. plugin 只認 **老闆本人** 的 Telegram id（`1092944593`）在私聊中下指令，其他一律忽略。
2. **`ms7a37-pm` 目前沒有 Telegram 身分** —— `.env` 的 `TELEGRAM_BOT_TOKEN`／`TELEGRAM_ALLOWED_USERS`／`TELEGRAM_HOME_CHANNEL` 全是空字串，`config.yaml` 也沒有 telegram platform block，gateway 是純 API 模式跑的。
3. 這是刻意的：避免與 orgarch 共用同一個 bot 的 long-poll 身分而互相搶訊息。

所以要開通 `/q`，老闆要決定：
- 給 ms7a37 一組**新的** Telegram bot token（不與 orgarch 共用），我來填 `.env` 並 reload gateway；或
- 維持純 API／終端機模式，`/q` 先擱著。

在老闆決定前，請走終端機路線（§2～§5），功能完全等價。

---

## 7. 常用檢查指令

```bash
# 佇列狀態
python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/relay_queue.py status

# 完整環境檢查（unit／listener／六個 API／與 orgarch 隔離；不輸出憑證）
bash /home/alex_chiang/ai-electronics/projects/esp32s3-barcode-scanner/06_test/check_ms7a37_gateways.sh

# 端到端煙霧測試（會清掉並重跑 smoke 佇列）
bash /home/alex_chiang/ai-electronics/projects/esp32s3-barcode-scanner/06_test/run_ms7a37_smoke.sh
```

---

## 8. 附帶注意

- `relay_queue.py` 在 agent（PM／各角色）端被 deny 規則擋下（`*relay_queue*`、`*>tools/scripts/*`），所以**啟動、批准、回答都是老闆的動作**。PM 只負責寫請求檔。這是刻意的安全邊界，不是故障。
- 韌體燒錄、`08_release/`、正式 Gerber／BOM／CPL 輸出、JLCPCB 登入付款，全部維持禁止。
- 韌體 build 在隔離 workspace：`/home/alex_chiang/ai-electronics-ms7a37/projects/esp32s3-barcode-scanner/05_firmware/repo`。
