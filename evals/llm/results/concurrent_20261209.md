# 5 Agent 併發測試（2026-12-09，Redmine #151）

主機 100.70.162.36（RTX 4060 8 GB），Strata 0.1.77，Qwen4-35B-A3B UD-IQ4_XS。
工具：`evals/llm/concurrent.py`，5 個請求同時送出，每個都是 17.7k token 的 Hermes 提示（system 第一行不同，避免共用快取）。
原始數據：`results/concurrent.jsonl`。

| 設定 | 測試 | 成功 | 全部完成 | 最慢一個的首字 |
|---|---|---|---|---|
| parallel=1（現行），context 131072 | 短回答（15–160 token） | 5/5 | 18.6 s | 18.5 s |
| parallel=1 | 短回答，關閉提示快取 | 5/5 | 18.9 s | 18.7 s |
| parallel=1 | 長回答（各 1024 token） | 5/5 | 85.3 s | 71.3 s |
| parallel=2，context 65536 | 短回答 | 5/5 | 60.7 s | 58.1 s |
| parallel=2，context 65536 | 長回答（各 1024 token） | 5/5 | 177.8 s | 135.7 s |
| parallel=2，context 131072 | — | 引擎啟動失敗（顯存不足） | — | — |

單一請求：parallel=1 讀提示約 3 s（重開後第一次 10.7 s），生成約 70 t/s；parallel=2 讀提示 38 s、生成 42 t/s。

結論：
- parallel=1 時，5 個同時來的請求會排隊，一個一個處理，沒有錯誤也沒有逾時。
- parallel=2 每個 slot 要占 0.8–1.55 GB 顯存，expert cache 只剩 515 格，結果整體慢一倍。8 GB 卡不適合。
- 維持 parallel=1。群組流程是交棒，通常一次只有一個 Agent 在想，排隊影響小。最壞情況是 5 個都在寫長回答，最後一個要等約 70 s。
- 設定檔：`~/llm/strata-qwen4.json`（現行）、`strata-qwen4.json.bak-p1-20261209`（備份）、`strata-qwen4.json.tried-p2-64k`（試過的 2 slot）。
