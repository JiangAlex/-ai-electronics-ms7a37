# MS-7A37 佇列環境 gateway unit（owner 安裝指引）

本目錄只放「安裝前的檔案」。`~/.config/systemd/user/` 屬 owner 管線，
agent 不得自行寫入或啟停 systemd（orgarch deny 規則：`*systemctl*`、`*.config/systemd*`、`*hermes-gateway*`）。

## 檔案

- `ms7a37-gw@.service`：樣板，profile 名稱由 `%i` 帶入。

## 對應的 profile 與 API 埠位

| profile | API 埠位 | 角色 |
|---|---|---|
| ms7a37-pm | 8660 | PM（佇列控制、gate 批准 G0–G5） |
| ms7a37-rd | 8661 | electronics（原理圖／架構） |
| ms7a37-product | 8662 | pcb（PCB 佈局、ERC/DRC 清單） |
| ms7a37-ceo | 8663 | mechanical（機構、裝配公差） |
| ms7a37-qa | 8664 | qa（每棒驗收，qa_check=true） |
| ms7a37-fw | 8665 | firmware（韌體編譯；燒錄仍需老闆批准） |

## 老闆一次性安裝／啟動指令（在本機 shell 執行，不要在 Hermes 對話裡跑）

```bash
install -m 644 /home/alex_chiang/ai-electronics-ms7a37/deployment/systemd/ms7a37-gw@.service \
  /home/alex_chiang/.config/systemd/user/ms7a37-gw@.service

systemctl --user daemon-reload

for p in ms7a37-pm ms7a37-rd ms7a37-product ms7a37-ceo ms7a37-qa ms7a37-fw; do
  systemctl --user enable --now "ms7a37-gw@$p.service"
done

# 檢查六個 API listener 是否起來
ss -ltn | grep -E ':(8660|8661|8662|8663|8664|8665)\b'
```

## 不影響既有 orgarch 環境

- 既有 `hermes-gateway-orgarch@` 系列 unit 與 `~/.config/orgarch-queue/`、`~/.cache/orgarch-queue/`、
  127.0.0.1:8650–8654 全部維持原狀，本 unit 不覆寫、不取代。
- `ms7a37` 全部使用 8660–8665，與 8650–8654 不重疊。

## 停用（若要回滾）

```bash
for p in ms7a37-pm ms7a37-rd ms7a37-product ms7a37-ceo ms7a37-qa ms7a37-fw; do
  systemctl --user disable --now "ms7a37-gw@$p.service"
done
rm -f /home/alex_chiang/.config/systemd/user/ms7a37-gw@.service
systemctl --user daemon-reload
```
