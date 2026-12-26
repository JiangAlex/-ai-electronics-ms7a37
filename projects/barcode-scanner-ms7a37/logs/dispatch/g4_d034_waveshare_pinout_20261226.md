# D-034 收斂交棒稿：Waveshare 整板對外接腳表查證（Q2-6）

日期：2026-12-26
決策對應：**D-034**（Waveshare ESP32-S3-Touch-LCD-2.8 整板之對外接腳表：授權 PM 依 20 腳（2×10P 2.54 mm，J6＝`TH-2X10P`）暫定先行，取得原廠文件後再修正）
關聯未解項：**U-14**（G3 報告 §7「J6 整板接腳表未取得」，收斂關卡＝G5 前）
負責角色：**rd**（ms7a37-rd）
性質：**只讀查證**。不改原理圖、不改網表、不裁示、不動 EasyEDA。

## 為什麼要重做（原 request 已封存）

原 request `ms7a37-g2-docs-evidence-1`（2026-12-24 建立，從未執行）要處理三題：

| 題 | 現況 |
|---|---|
| Q2-4（PS/SYNC 接法） | **已裁示** D-032：維持接 GND。原棒的第 1 段已無意義 |
| Q2-9（CST328 位址） | **已收斂** 2026-12-24：位址 0x1A（`logs/verify/cst328_addr_proof/Touch_CST328.h` 第 6 行 `#define CST328_ADDR 0x1A`），與 0x6C／0x64 皆不同 → D-037 觸發條件不成立 |
| Q2-6（Waveshare 接腳表） | **仍未收斂** → 本棒唯一任務 |

原棒另有兩個問題：`needs` 指向 `01_research/drafts/cst328_ds.pdf`，該檔是 138 bytes 的 nginx `404 Not Found` HTML 假 PDF（**已於 2026-12-26 依老闆裁示刪除**）；`cst328.html` 是 Bing 搜尋結果頁，不可當文件引用。

## PM 已先查到的線索（你要自己去複核，不要照抄）

2026-12-26 PM 以唯讀方式檢視 `shared/reference/datasheets/` 三份文件，發現**與 D-034 的暫定值可能不一致**：

1. `datasheet_waveshare_esp32-s3-touch-lcd-2.8.txt`（839 行）與 `.pdf` 經 `pdftotext -layout` 轉出後**同樣是 839 行**，且含大量 EasyEDA 內部 ID（`COJ1`／`PIJ601`／`NLxxx`／`PIRxxxx`）→ **這份「datasheet」實際是整板 schematic 的文字轉出，不是接腳表**。
2. 該 schematic 中 `COJ6` 後面跟的腳數是 **5**（第 522 行 `COJ6 5`，腳位 `PIJ601`／`PIJ602`／`PIJ603`／`PIJ604`／`PIJ600`），**不是 20**。而其周邊網路名為 `NLSPIQ`／`NLSCL`／`UART_RXD`／`UART_TXD`／`SDA`／`SCL` → 語意上像**觸控排線座（FPC）**，不是 2×10P 排針。
3. 該 schematic 內可辨識的板載連接器為：J1＝USB Type-C、J3＝U.FL-R IPEX、J4／J5／J7／J8／J9＝各類小連接器、**沒有 40 腳或 20 腳排針**。
4. `mechanical_drawing_waveshare_esp32-s3-touch-lcd-2.8_structure.pdf` **無文字層**（`pdftotext` 輸出 0 行）→ 須以視覺判讀。

⚠️ **PM 的線索是「暫定值可能錯」的方向，不是結論。** schematic 文字層的連接器編號未必等同本專案 J6 之編號；也不能排除原廠文件本身沒有對外排針。你要查證後寫出**可判偽**的結論。

## 你要產出 1 個檔

```
/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/02_schematic/drafts/g2_waveshare_pinout_evidence_v0.1_20261226.md
```

## 要查的文件（全部已存在，不要重新下載、不要重新搜網路）

```
A) 整板 schematic（文字轉出）
   /home/alex_chiang/ai-electronics-ms7a37/shared/reference/datasheets/datasheet_waveshare_esp32-s3-touch-lcd-2.8.txt
B) 整板 schematic（PDF 原件）
   /home/alex_chiang/ai-electronics-ms7a37/shared/reference/datasheets/datasheet_waveshare_esp32-s3-touch-lcd-2.8.pdf
C) 機構外形圖（無文字層，須視覺判讀）
   /home/alex_chiang/ai-electronics-ms7a37/shared/reference/datasheets/mechanical_drawing_waveshare_esp32-s3-touch-lcd-2.8_structure.pdf
```

## 必答的 6 題

1. **整板對外接腳實際有幾腳？連接器編號與型式？**（排針？FPC？分離式？）逐項列出腳位編號與其對應訊號名。若原廠文件未提供對外排針，明確寫「原廠文件未見對外排針」。
2. **本專案 J6 暫定「20 腳（2×10P 2.54 mm，TH-2X10P）」與原廠實況是否一致？** 不一致就寫出差異（腳數、型式、腳位順序、訊號對應）。
3. **整板供電條件**：板上有哪些穩壓 IC、供電軌名稱與電壓（3V3／5V／VBAT／VIN 等）、USB-C 是否供電、可否由外部供電。
4. **面板與觸控**：面板介面是否 SPI？觸控晶片型號與接腳？INT 腳是哪一腳？
5. **板上 I²C 是否有列出裝置位址？**（對照本專案已證實之 CST328＝0x1A）
6. **跨板介面成立性**：若對外不是排針而是 FPC，本專案 G2 已鋪之 J1／J6 跨板走線（暫定 2×10P）是否仍成立？列出需要重裁的項目。

## 寫作格式

1. §0 工具與文件清單（每份文件的絕對路徑、位元組大小、你用了什麼唯讀方法、session／工具名稱若有）
2. §1 整板對外接腳實況（逐腳表格：腳位編號／訊號名／方向／出處行號）
3. §2 與本專案 J6 暫定值之比對（一致／不一致，不一致就列差異）
4. §3 供電條件
5. §4 面板與觸控
6. §5 I²C 位址
7. §6 跨板介面成立性與需重裁項目
8. §7 未驗證清單（每項寫：編號／項目／原因／影響／建議收斂關卡）
9. §8 對 D-034 之影響（**只寫「這份證據如何改變 D-034 的選項權衡」，不得寫任何裁示結論、不得寫「建議選 (a)」這種代答**）

## 紀律

- 所有原文引用必須帶**絕對路徑 + 行號**（文字版）或**絕對路徑 + 頁碼**（PDF）。PDF 無文字層的頁面要寫明用了視覺判讀、圖上看到什麼。
- 查不到就寫查不到。**絕對不要編造行號或頁碼。**
- **不得寫任何裁示結論。** D-034 的條款是「取得原廠文件後若證實未引出，須回本專案重裁」——那是老闆的裁示權，不是你的。
- 不要引用搜尋引擎摘要頁當 datasheet。
- 不要用 `python3 -c`、不要用 `;`／`|`／`&&` 串接命令；一次一個 terminal 呼叫只跑一個命令。
- 讀 `shared/reference/` 與 `01_research/` 下檔案若被權限擋下，改用 `read_file` / `search_files` 工具，不要繞過規則。
- 本棒不碰 EasyEDA、不改任何 `.json` 網表、不改 `02_schematic/` 既有草稿（除了本棒要新寫的這個檔）、不改 `DECISIONS.md`、不改 `GATES.md`。
