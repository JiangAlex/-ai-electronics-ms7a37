# 推理效能彙總（Task 5）

主機：MS-7A37，Ryzen 5 1600（6C/12T）、76 GB DDR4、RTX 4060 8 GB（驅動 595.84）。
llama.cpp commit `90a6562cd`（build 13042），CUDA 12.4，`-fa on -ngl 99 --threads 6`。
兩個模型皆 Unsloth UD-Q4_K_XL。

## 1. llama-bench（3 次平均，token/秒）

| 模型 | 設定 | pp512 | pp8192 | pp32768 | tg128 | tg128 @32k 深度 | 顯存峰值 |
|---|---|---|---|---|---|---|---|
| Qwen3-30B-A3B-Instruct-2507 | ncmoe 36，KV q8_0 | 327.6 | 328.0 | 302.7 | 27.0 | 16.7 | 7153 MiB（32k） |
| Qwen3-30B-A3B-Instruct-2507 | ncmoe 40，KV q8_0 | 302.8 | 305.2 | 283.8 | 27.1 | 16.4 | 5847 MiB（32k） |
| Qwen3-30B-A3B-Instruct-2507 | ncmoe 32 | 顯存不足 | | | | | |
| Qwen4-35B-A3B | ncmoe 40，engram 放 CPU（mmap、lazy） | 277.8 | 309.8 | 304.6 | 26.0 | **25.2** | 4033 MiB（32k） |

- Qwen3 的 ncmoe 36 只快約 8%，但服務要開 64k 上下文，KV 多 1.6 GB 會超過 8 GB，正式服務用 40。
- Qwen4 的 ncmoe 34 在服務啟動時就顯存不足，用 40。
- llama-bench 不支援 MTP，Qwen4 的生成速度另見下方 API 實測。
- 長上下文時 Qwen4 生成幾乎不變慢（26.0→25.2），Qwen3 掉 39%（27.1→16.4），來自 Qwen4 的線性注意力。

## 2. 真實 Hermes 請求的第一個字等待時間（TTFT）

請求內容：`aie-localmodel-test` 的一次真實請求（`HERMES_DUMP_REQUESTS=1` 取得），
system prompt 加 28 個工具定義，約 17.7k token。`cache_prompt=false`，每項 2 次。

| 模型 | 服務設定 | TTFT | 讀提示速度 | 顯存 |
|---|---|---|---|---|
| Qwen4 | ub 512，MTP | 102.0 s | 174 t/s | 6.0 GB |
| Qwen4 | ub 512，不開 MTP | 101.9 s | 174 t/s | 6.0 GB |
| Qwen4 | ub 512，MTP，moe-cache 1500 MiB | 97.0 s | 182 t/s | 7.5 GB（生成降到 15–20 t/s） |
| Qwen4 | ub 2048 | 顯存不足（服務當掉） | | |
| **Qwen4** | **ub 1024，MTP（採用）** | **60.5 s** | **292 t/s** | 6.4 GB |
| Qwen3-Instruct | ub 512 | 65.3 s | 272 t/s | 7.3 GB |
| **Qwen3-Instruct** | **ub 1024（採用）** | **39.7 s** | **448 t/s** | 7.5 GB |

Qwen3-Thinking 與 Instruct 架構相同，讀提示速度視為相同，未重測。

## 3. 生成速度（API 實測，短回答）

- Qwen4 開 MTP（draft 2）：約 26–31 t/s，推測接受率約 70–85%。
- Qwen3-Instruct：約 24 t/s；Qwen3-Thinking：約 24 t/s。

## 4. 結論

- 讀 Hermes 的長提示：Qwen3 比 Qwen4 快（40 秒對 60 秒）。
- 長對話後的生成速度：Qwen4 較穩定（32k 深度仍有 25 t/s，Qwen3 只剩 16 t/s）。
- 兩者每次 Hermes 呼叫都至少要等 40–60 秒才出第一個字；llama-server 預設有 prompt cache，
  同一個 session 的後續呼叫只需處理新增的部分，實際會快很多（Task 8 實測）。
