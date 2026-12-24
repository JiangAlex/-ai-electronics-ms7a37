# D1（C1855726）符號腳號實查 — 2026-12-24

## 問題來源

老闆 2026-12-24 指示：「D1（C1855726）的符號腳號還沒實查。目前記的
1=USB_DM、2=GND、3=USB_DP 是推得的，要在畫之前確認。」

## 量測方法

`sch_draw.py --pins`（把元件放到畫布外量測腳位幾何後刪除），
不是靠 datasheet 推的：

```
python3 tools/scripts/sch_draw.py --session bca739a5-d0cc-44d1-9f58-f062f46ac297 \
    --page 404619a237ad8c67 --pins C1855726
```

原始輸出存於 `logs/verify/d1_pin_evidence_20261224.json`。

## 實查結果

| 腳 | 符號名 | 幾何（rot 0） |
|---|---|---|
| **1** | **IO1** | dx=-35, dy=+5, 出口 left |
| **2** | **IO2** | dx=-35, dy=-5, 出口 left |
| **3** | **GND** | dx=+35, dy=0, 出口 right |

四個旋轉方向皆量測過，腳號與名稱不隨旋轉改變。

## 與工作假設的差異 → 網表有硬性短路

工作假設（design_netlist_g2_v0.3_20261224.json 與
g2_z6_usbc_charge_spec_v0.2_20261224.json 兩份都這樣寫）：

```json
"D1-1": "USB_DM", "D1-2": "GND", "D1-3": "USB_DP"
```

實查後正確對應應為：

```json
"D1-1": "USB_DM", "D1-2": "USB_DP", "D1-3": "GND"
```

**原假設會造成短路**：把 `GND` 接到 D1-2（實際是 IO2 通道），
等於把 USB 的一條資料線直接接到地；同時把 `USB_DP` 接到 D1-3
（實際是 GND 腳），等於把 USB_DP 接到地。兩條都是硬性短路，
不是接法偏好問題。原假設的推論基礎（TI 雙通道雙向架構「兩通道共用一支 GND」
→ 假設 GND 在中間的 pin 2）是錯的：SC-70-3 封裝的腳序是
IO1(1)／IO2(2)／GND(3)，GND 在最後一支。

## 交叉驗證

- 元件庫存證（`projects/esp32s3-barcode-scanner/logs/verify/qa/raw_rd/q47.json`）：
  C1855726 = TPD2E2U06DCKR，TI，**SC-70-3**，Polarity **Bidirectional**，
  Vrwm 5.5 V，Clamping 12.4 V，Ipp 5.5 A @ 8/20 µs。
  雙向 → IO1 與 IO2 對調不改變電氣行為，所以 1/2 誰是 D+ 誰是 D− 是自由的；
  但 **3 必須是 GND**，不能拿來接 USB_DP。
- EasyEDA 符號量測（上面的方法）＝ 1=IO1／2=IO2／3=GND，與 TI SC-70-3 腳序一致。

## 結論與待辦

1. `design_netlist_g2_v0.3_20261224.json` 的 `pins["D1-3"]` 與 `pins["D1-2"]`
   必須互換，且 `D1-3` 改接 GND。這是**權威網表的修正**，需由 RD 出新版本
   （v0.4），不要就地改 v0.3（版本檔不覆蓋）。
2. `g2_z6_usbc_charge_spec_v0.2_20261224.json` 同樣要修（spec 的 nets 必須
   與網表一致，`sch_draw.py` 會在畫之前擋下不一致的 spec）。
3. `schematic_v0.1_20261223.md` §3.6 的 D1 腳位表與 §10.2 U-24 也要同步。
4. 原假設的前提是「D1-1 與 D1-3 對調不改變電氣」——這句對 IO1/IO2 成立，
   但**對 GND 腳不成立**。原 netlist 裡的 `not_verified` 段落本身也說
   「腳號對應仍待 EasyEDA 符號實查後確認」，本次即為該確認。
