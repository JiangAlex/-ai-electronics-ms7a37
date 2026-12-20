# Datasheet 與參考文件存放／命名標準 v1.0

日期：2026-12-19
對應關卡：G1～G5 全適用
決策依據：**D-003**（老闆本人答覆 2026-12-19／已確認）
狀態：**已確認**，非草稿

---

## 1. 存放位置（只有兩個）

| 類型 | 路徑 | 權責 |
|---|---|---|
| 專案專屬元件／模組文件 | `projects/<project>/01_research/drafts/` | electronics-agent 可寫；PM 唯讀 |
| 跨專案共用／平台級文件 | `docs/reference/`（repo 根） | 非專案產物 |

**不得再散落**於 `00_requirements/*_ref/`、`logs/`、專案根目錄或任意子目錄。

---

## 2. 檔名規範

格式：`<類型>_<供應商>_<料號或型號>_<版本或日期>.<ext>`

### 2.1 類型代碼（固定，不得自創）

`datasheet`、`hardware_guideline`、`appnote`、`integration_manual`、`mechanical_drawing`、`cert`、`image`

### 2.2 規則

1. 全部小寫英文＋底線分隔；**不得**有空格、中文、`final`、`最新版`、`v2_new`、`new` 之類模糊字。
2. 料號／型號用原廠正式字號（`cl21a226maqnnne`、`slvs916i`、`esp32-s3-wroom-1`）。
3. 版本用原廠版本／文件編號（`slvs916i`、`v1.4`、`r01`）；原廠無版本者用下載日期 `YYYYMMDD`。
4. 同名元件不同版本 → 不同檔名，索引表各列一行，**不覆蓋**。
5. 同一份 PDF 的 OCR 文字檔用**完全相同**的 base name，僅副檔名不同。
6. 下載時不做內容改寫；來源網址記於索引表，不塞進檔名。

### 2.3 範例

```
datasheet_espressif_esp32-s3-wroom-1_v1.4_202312.pdf
datasheet_ti_tps63020_slvs916i_202308.pdf
datasheet_samsung_cl21a226maqnnne_r01.pdf
datasheet_samsung_cl21a226maqnnne_r01.txt
hardware_guideline_espressif_esp32-s3_hw_guidelines_v1.3.pdf
integration_manual_ql3301l_integration_manual_r1.pdf
```

---

## 3. 索引表（強制）

同目錄維護 `datasheets_index.md`，欄位：

`料號／型號 | 檔名 | 類型 | 供應商 | 版本／下載日期 | 來源網址 | SHA-256 | 用途（哪顆元件／哪條電路用到）`

- **SHA-256 必填**（可稽核、辨識同檔異名）。
- **「用途」欄不可留空**——這是後續查證「某料號的 datasheet 在哪」的入口。
- 範本：`00_requirements/datasheet_index_template.md`。
- 索引與實際檔案不一致時，在回報中點名，**不得自行挑一個版本當最新版**。

---

## 4. 現況盤點（2026-12-19，權威 repo `/home/alex_chiang/ai-electronics`）

`projects/esp32s3-barcode-scanner` 內共 **31 份 PDF**，分布：

| 位置 | 份數 | 問題 |
|---|---|---|
| `01_research/drafts/` | 26 | 含試抓殘檔 `dg_try.pdf`／`dg_try3.pdf`／`dg_pdf_try.pdf`／`_hw_latest.pdf`；檔名任意（`xfl4020.pdf`、`grm21_226.pdf`、`ws28_sch.pdf`、`dg_wb.pdf`）；無索引表、無 SHA-256 |
| `00_requirements/ql3301l_ref/` | 1 | 位置不符規範；含 `q.txt` 等零散檔 |
| `00_requirements/waveshare_ref/` | 4 | 位置不符規範；PDF／PNG／HTML／XML／TXT 混雜（37 個檔），無索引 |

### 4.1 整治待辦（派棒予 RD）

1. 依 §2.2 全部重新命名，舊檔名不刪（先搬後清，保留可逆）。
2. 建立 `01_research/drafts/datasheets_index.md`，補齊 31 筆 SHA-256 與用途欄。
3. `00_requirements/*_ref/` 之內容併入 `01_research/drafts/` 或 `docs/reference/`，原目錄清空後刪除。
4. 試抓殘檔（`dg_try*`、`dg_pdf_try`、`_hw_latest`）確認無用後刪除，刪前列入備份清單。

---

## 5. 引用之既有決策

- D-003：本次存放／命名決策本身。
- D-251／D-252／D-253：電源電容與 ISET 電阻料號（受 D-002 封裝變更影響，其 datasheet 須以新料號重新歸檔）。
