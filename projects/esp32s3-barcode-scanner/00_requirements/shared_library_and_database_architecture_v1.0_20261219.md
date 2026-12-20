# 共用元件庫與資料庫架構 v1.0

日期：2026-12-19
對應關卡：G1～G5 適用（架構層）
決策依據：**D-004**（Datasheet 為全域共用資源）、**D-005**（電路圖模組化 + SQLite metadata）
狀態：**已確認**，非草稿

---

## 1. 為什麼這樣做

老闆裁示（2026-12-19）：

> datasheet 可共用，不以專案；而電路圖是可分割成模組化，是否可利用 sql

拆成兩個獨立問題：

| 問題 | 答案 | 本文件對應 |
|---|---|---|
| Datasheet 放哪？ | 提到專案之上，變成**全域共用庫** | §2、§3 |
| 電路圖模組化 + SQL | 可行。SQL 管**metadata 與關聯**，檔案仍在檔案系統 | §4、§5 |

**核心原則：SQL 不取代原始檔案。**
PDF、EasyEDA 原始檔、BOM、STEP 檔一律留在檔案系統；資料庫只存「路徑 + SHA-256 + 版本 + 關聯」。
理由：原始檔是二進位／EDA 格式，SQL 存不進去也沒有意義；真正需要查詢的是「這個料號有哪些文件版本」「這個模組被哪些專案用」「0603 政策覆蓋率」這類**關聯問題**。

---

## 2. 目錄結構

```text
ai-electronics-ms7a37/
├── shared/                              ← 全域共用，不屬於任何單一專案
│   ├── reference/
│   │   ├── datasheets/                  ← 共用 datasheet 本體（PDF + TXT）
│   │   └── indexes/
│   │       └── datasheets_index.md      ← 共用文件索引（含 SHA-256）
│   ├── modules/                         ← 可重用電路模組的原始檔
│   ├── metadata/
│   │   ├── component_library.db         ← SQLite 主檔
│   │   └── migrations/
│   │       ├── 001_core.sql             ← schema
│   │       └── 002_seed_reference.sql   ← 參考資料
│   └── docs/
├── projects/
│   └── <project>/                       ← 專案只放「本專案特有」的東西
```

### 界線規則

| 內容 | 位置 | 理由 |
|---|---|---|
| Datasheet、App Note、HW Guideline | `shared/reference/datasheets/` | 多專案會用到同一顆 IC |
| 模組（電源、MCU 核心、介面） | `shared/modules/` | 模組本身要能跨專案重用 |
| 元件 metadata、關聯、版本 | `shared/metadata/component_library.db` | 需要查詢與統計 |
| 專案特有需求、DECISIONS、GATES、原理圖主檔 | `projects/<project>/` | 專案私有 |

---

## 3. Datasheet 共用規則

1. **歸屬**：datasheet 屬於「元件」，不屬於「專案」。
   資料庫關聯路徑是 `project → component → datasheet`，不是 `project → datasheet`。
2. **命名**：`<kind>_<mfr>_<mpn>_<version>.<ext>`，例如
   `datasheet_espressif_esp32-s3-wroom-1_n16r8_v1.4.pdf`
3. **索引**：新增或更新文件，必須在 `shared/reference/indexes/datasheets_index.md` 增／改一列，含 SHA-256 與來源網址。
4. **版本**：不覆蓋。新版新增檔案 + 新增索引列，舊列標註「已被 X 取代」，資料庫 `documents.is_current=0` 並指向 `superseded_by`。
5. **文字版**：PDF 若有文字版（`.txt`），base name 必須與 PDF 完全相同。

---

## 4. 電路圖模組化

### 模組定義

一個模組 = 一段有明確介面、可獨立驗證的電路區塊。

```text
Module
├── key        power.esp32s3_core     （全域唯一）
├── revision   v0.1
├── ports      VIN / SYS_3V3 / GND    （介面，專案之間靠 port 對接）
└── components C1=22uF, C2=100nF      （引用共用元件庫）
```

### 為什麼 ports 很重要

兩個專案要用同一模組時，只要 **port 名稱與方向一致**就能直接實例化，
不必複製內部電路。這是「可重用」與「只是複製貼上」的差別。

```text
project_modules
  project_id + instance_name('U1') + module_revision
```

`module_revision` 要 pin 住，因為模組會改版；專案要能說明「我用的是哪一版」。

### 模組狀態

```text
draft → reviewed → released → obsolete
```

`released` 的模組才允許被新專案引用。`obsolete` 不刪除，只標記並停止新建引用。

---

## 5. SQLite metadata 架構

### 為什麼是 SQLite

- 單機、單檔、無伺服器 → 適合目前的單機工作站
- 零安裝（本機已有 sqlite3 3.46.1）
- 可版本控制（schema 用 migration 檔）
- 未來要服務化／多人並行時，schema 可平滑搬到 PostgreSQL

不選 PostgreSQL 的理由：目前是單機工作站、單一寫入者，PostgreSQL 增加運維成本卻沒有對應收益。**等到出現多人並行寫入或需要網路服務查詢，再評估遷移。**

### 資料表

| 表 | 用途 |
|---|---|
| `projects` | 專案登記（薄殼，實際檔案在磁碟） |
| `manufacturers` | 製造商 |
| `components` | 元件主體（料號 = 身分） |
| `component_versions` | 元件版本（datasheet 修訂版） |
| `documents` | 任何檔案（datasheet / app note / 3D model…）含 SHA-256、來源網址、取代關係 |
| `datasheets` | 文件 ↔ 元件 的多對多連結 |
| `modules` | 可重用電路模組 |
| `module_ports` | 模組介面 |
| `module_components` | 模組內元件（refdes + 數量 + 角色） |
| `project_modules` | 專案實例化模組（pin revision） |
| `artifact_relations` | 通用關聯（uses / derived_from / supersedes / contains / references） |
| `component_relations` | 元件間關係（powers / decoupled_by / regulates / charges） |
| `supplier_parts` | 供應商料號（LCSC C 碼等）與偽編號旗標 |
| `bom_revisions` | BOM 版本標頭（主控板／面板／掃碼模組分開） |
| `bom_items` | BOM 明細（位號、數量、值、封裝、role、tier、料號） |
| `sourcing_gaps` | 料號缺口 M-1～M-10 這類「還查不到」的清單 |
| `power_rails` | 電源軌（VBAT／SYS_3V3／USB_5V…） |
| `schema_migrations` | migration 版本追蹤 |

### BOM 與選料資料從哪裡來（老闆 2026-12-19 追問）

「元件、供應商、料號與版本要去哪找？BOM 呢？」——實查結果：

| 資料 | 現況實際位置 | 權威性 | 匯入 DB 的方式 |
|---|---|---|---|
| **料號（C 碼）** | `tools/scripts/part_lookup.py` → EasyEDA 系統元件庫 | Tier A | `supplier_parts` |
| 製造商 / MPN | 同上查詢結果；原廠 datasheet 為 Tier B | A / B | `manufacturers` + `components` |
| 封裝 / 值 / 額定 | 同上 + 原廠 datasheet | A / B | `components.package` / `.value` |
| 版本 | 原廠文件版本號（SLVS916I、R01、v1.4…） | B | `component_versions` + `documents.version_label` |
| **BOM** | 目前只有 markdown 草稿 `07_manufacturing/drafts/manufacturing_g1_bom_v0.1_*.md` | 草稿 | `bom_revisions` + `bom_items` |
| 料號缺口 | 同上草稿 §1.4（M-1～M-10） | 草稿 | `sourcing_gaps` |
| 電源樹 | `02_schematic/drafts/g1_power_gpio_interface_*.md` | 草稿 | `power_rails` |
| Datasheet | `shared/reference/datasheets/` | 已索引 | `documents` + `datasheets` |

**結論：料號的唯一合法來源是 `part_lookup.py`（EasyEDA 系統元件庫），不是人工抄寫。**
BOM 現況是 markdown，不是結構化檔；DB 補的就是這一層。

### Tier 證據分級（沿用專案既有慣例，不可混用）

| Tier | 意義 |
|---|---|
| A | `part_lookup.py` 查 EasyEDA 系統元件庫實查 |
| B | 原廠 datasheet／官方文件原文 |
| C | 工程推導，未驗證 |
| X | 來源無法取得（無料號） |

**庫存、單價、MOQ、交期一律 Tier X**，直到老闆啟用 JLCPCB Components API（`part_lookup.py stock` 目前回 "not configured"）。

**偽編號警告**：EasyEDA 回傳的 `C99xxxxxxx` 是社群偽編號，不可下單。`supplier_parts.is_pseudo` 專記此狀態。

### 冪等性陷阱（實測踩到，已修）

`INSERT OR IGNORE` **只在有 UNIQUE 約束時才有效**。踩到兩個坑：

1. `bom_items` 原本沒有 UNIQUE → 重跑 seed 列數 21 → 35 → 49 持續成長。
2. 加上 `UNIQUE (bom_revision_id, refdes, supplier_code)` **仍然沒用**：SQLite 把 NULL 視為相異，而 tier X 的佔位列 `supplier_code` 正是 NULL。

正確做法（`007_dedupe_expr_index.sql`）：

```sql
CREATE UNIQUE INDEX uq_bom_items_logical
  ON bom_items(bom_revision_id, refdes, COALESCE(supplier_code,''));
```

**規則：每張 seed 表都必須有自然鍵的表達式唯一索引，且 migration 必須能安全重跑。**
驗收方式：重跑 seed 兩次，列數不得變動。

### 查詢範例（實測可用）

```sql
-- Q1: 某元件有哪些 datasheet（跨專案共用）
SELECT c.component_key, d.doc_key, d.file_path, d.is_current
FROM components c
LEFT JOIN datasheets ds ON ds.component_id = c.id
LEFT JOIN documents  d  ON d.id = ds.document_id;

-- Q2: 某專案用了哪些模組、模組內元件
SELECT p.project_key, pm.instance_name, m.module_key, m.revision,
       mc.refdes, comp.component_key, comp.value, comp.package
FROM project_modules pm
JOIN projects p        ON p.id = pm.project_id
JOIN modules m         ON m.id = pm.module_id
LEFT JOIN module_components mc ON mc.module_id = m.id
LEFT JOIN components comp      ON comp.id = mc.component_id;

-- Q3: 0603 政策覆蓋率
SELECT package, count(*) FROM components
WHERE component_type IN ('capacitor','resistor') GROUP BY package;
```

### 遷移規則

1. 每個 schema 變更 = 一個 `NNN_name.sql` 檔，放在 `shared/metadata/migrations/`。
2. 套用：`sqlite3 shared/metadata/component_library.db < shared/metadata/migrations/NNN_name.sql`
3. 每支 migration 結尾必須 `INSERT OR IGNORE INTO schema_migrations(version) VALUES ('NNN_name')`。
4. 永不使用 `DROP TABLE`；改欄位用新欄位 + 搬資料 + 標記舊欄位 deprecated。

---

## 6. 誰可以動這些檔案

| 動作 | 權責 |
|---|---|
| `shared/reference/datasheets/` 增刪檔 | electronics / manufacturing |
| `shared/metadata/migrations/` 新增 | PM（架構）+ 負責角色（內容） |
| `shared/modules/` | 負責該區塊的 Agent |
| `shared/metadata/component_library.db` 資料 | 所有 Agent 可新增；schema 變更須走 migration |

---

## 7. 現況（2026-12-19 已落地並實測）

```text
shared/metadata/component_library.db
  components         11
  supplier_parts      8
  documents           4
  datasheets          4
  modules             1  (power.esp32s3_core)
  module_ports        3  (VIN / SYS_3V3 / GND)
  module_components   2  (C1 22uF, C2 100nF)
  project_modules     1  (esp32s3-barcode-scanner → U1)
  bom_revisions       1  (v0.1 main)
  bom_items          21
  sourcing_gaps      10  (M-1..M-10)
  power_rails         5  (VBAT / SYS_3V3 / USB_5V / 3V3_QR / 3V3_PANEL)
```

migrations：`001_core` → `002_seed_reference` → `003_bom_and_sourcing` → `004_seed_bom_esp32s3` → `005_fix_data_errors` → `006_dedupe_and_constrain_bom` → `007_dedupe_expr_index`

已實測查詢：料號→元件全欄、0603 政策違規檢查（0 筆）、供應商碼→datasheet 連結、BOM 有料號／無料號分組、冪等性（重跑 seed 3 次列數不變）。

**PM 複查時發現並已修正的資料錯誤**：
1. ETA6098D3K 原被登記在製造商 `LCSC`（分銷商誤植為製造商）→ 改為 `ETA (Everest Semiconductor)`。
2. R28/R29 仍為 0402，違反 D-002 → 改 0603。

**尚未做**：權威 repo 既有 31 份 PDF 尚未搬入 `shared/reference/datasheets/`；需派棒給 electronics／RD 執行搬遷 + 重命名 + 產生索引列。
**尚未做**：被動元件（BOM 內 tier B 群）的具體料號仍為佔位；須由 RD 用 `part_lookup.py` 逐批查回並回填 `supplier_parts`。

