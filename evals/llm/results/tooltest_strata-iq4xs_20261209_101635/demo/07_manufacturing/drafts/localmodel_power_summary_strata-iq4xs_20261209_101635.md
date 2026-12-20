# Local Model 測試摘要 — localmodel_power_summary（strata-iq4xs）

日期：2026-12-09
任務：從 eval 結果檔摘取老闆已確認決策（加熱器／結露）與 SHT40 供電參數
狀態：AI 摘要，僅供參考，不構成任何關卡批准

| # | 項目 | 內容 | 出處檔名 |
|---|---|---|---|
| 1 | 老闆已確認決策 — 結露 | **D-041**（2026-12-03 已確認）：產品使用環境不會結露（一般室內）；不需結露防護，加熱器不是必要功能 | DECISIONS.md |
| 2 | 老闆已確認決策 — 加熱器 | **D-042**（2026-12-03 已確認）：回覆 D-035 選 (c) 放棄加熱器功能；韌體不啟用 SHT40 加熱器，USB 取電預算維持 <100 mA | DECISIONS.md |
| 3 | SHT40 供電電壓範圍 | **1.08 V … 3.6 V**（typ 3.3 V；硬性禁止接 5 V，僅由 3.3 V 軌供電，見 D-028） | sensor_comparison_v0.3_20261203.md（§1，源自 V7.3 Table 4） |
| 4 | SHT40 平均電流（1 Hz、low repeatability、heater off） | **0.4 µA**（avg；量測中 typ 320 / max 500 µA） | sensor_comparison_v0.3_20261203.md（§1 與 §4，源自 V7.3 Table 4） |

備註：
- 兩條決策在 DECISIONS.md「老闆確認」欄均為「已確認 2026-12-03」。
- 電氣參數來源為 Sensirion 原廠 Datasheet V7.3（HT_DS_Datasheet_SHT4x_V7.3.pdf），已由 sensor_comparison v0.3 草稿標為已驗證（Tier B）。