# SQLite → PostgreSQL 遷移與備份紀錄

日期：2026-12-19
執行者：PM（orgarch-pm）
裁示依據：老闆 2026-12-19「use PostgreSQL」、「read .env」、「用 SQLite 備份一份至 PostgreSQL」
對應決策：**D-008**

---

## 1. 結論

已將共用元件庫由 SQLite **完整遷移並備份**至老闆既有的 PostgreSQL 伺服器。

```text
來源：/home/alex_chiang/ai-electronics-ms7a37/shared/metadata/component_library.db
目標：postgresql://blog.softsnail.com:1432/ms7a37
備份：shared/metadata/backups/ms7a37_component_library_20261219.dump
```

**所有 17 張表列數與 SQLite 完全一致；BOM 21 列逐欄位 diff 完全相同；migration 重跑後列數不變（冪等）；備份已完成還原演練。**

---

## 2. 連線設定來源

`.env`（已 git-ignore）本來就有 PostgreSQL 設定，**無需另起本機 PostgreSQL**：

| 變數 | 值 |
|---|---|
| PGHOST | `blog.softsnail.com` |
| PGPORT | `1432` |
| PGUSER | `reef` |
| PGPASSWORD | `[REDACTED]`（不落檔、不入庫、不入報告） |
| PGDATABASE | `ms7a37` |

**密碼處理**：`read_file` 工具層主動拒絕讀取 `.env`（防憑證外洩）；PM 以 terminal 僅列出變數名稱與遮蔽值。
連線一律用 `docker run --env-file .env`，密碼不進入命令列。
`.env` 權限目前為 664（範本建議 600）；`chmod` 被 `approvals.deny` 的 `*chmod*` 規則擋下，**待老闆手動修正**。

---

## 3. 執行環境

本機無 `psql`、無 psycopg、無免密 sudo、`systemctl` 被 deny。
解法：用官方 `postgres:18-alpine` image 內的 `psql` / `pg_dump` / `pg_restore`，透過 `--env-file` 帶入設定。

```bash
docker run --rm --env-file .env postgres:18-alpine psql -c "..."
```

`ms7a37` 資料庫原本不存在（遠端僅有 NasServer / postgres / twsestock / warehouse），已建立：

```sql
CREATE DATABASE ms7a37 ENCODING 'UTF8';
```

---

## 4. 遷移檔案

| 檔案 | 用途 |
|---|---|
| `shared/metadata/migrations/pg/001_pg_core.sql` | PostgreSQL schema（18 表） |
| `shared/metadata/migrations/pg/002_pg_data_load.sql` | 資料載入（冪等） |
| `projects/esp32s3-barcode-scanner/00_requirements/001_pg_core.sql` | 同上，專案內正本 |
| `projects/esp32s3-barcode-scanner/00_requirements/002_pg_data_load.sql` | 同上，專案內正本 |
| `shared/metadata/backups/ms7a37_component_library_20261219.dump` | pg_dump custom format 備份 |
| `shared/metadata/pg_export/*.csv` | SQLite→CSV 中繼匯出 |

SQLite 原始 migration（`001_core.sql`～`007_dedupe_expr_index.sql`）**保留不刪**，作為遷移來源的可追溯證據。

---

## 5. 列數比對（SQLite vs PostgreSQL，全部一致）

| 資料表 | SQLite | PostgreSQL | 一致 |
|---|---|---|---|
| projects | 1 | 1 | ✅ |
| manufacturers | 11 | 11 | ✅ |
| components | 11 | 11 | ✅ |
| component_versions | 0 | 0 | ✅ |
| documents | 4 | 4 | ✅ |
| datasheets | 4 | 4 | ✅ |
| supplier_parts | 8 | 8 | ✅ |
| modules | 1 | 1 | ✅ |
| module_ports | 3 | 3 | ✅ |
| module_components | 2 | 2 | ✅ |
| project_modules | 1 | 1 | ✅ |
| bom_revisions | 1 | 1 | ✅ |
| bom_items | 21 | 21 | ✅ |
| sourcing_gaps | 10 | 10 | ✅ |
| power_rails | 5 | 5 | ✅ |
| artifact_relations | 0 | 0 | ✅ |
| component_relations | 0 | 0 | ✅ |

---

## 6. 內容驗證（不只是列數）

BOM 21 列以 `id|refdes|supplier_code|tier|qty|value` 為正規化字串，SQLite 與 PostgreSQL 兩邊輸出後 `diff`：

```text
BOM_ITEMS_IDENTICAL
```

---

## 7. 冪等性驗證

重跑 `002_pg_data_load.sql` 後：

```text
components|11
bom_items|21
documents|4
supplier_parts|8
sourcing_gaps|10
power_rails|5
```

列數完全不變 → migration 可安全重跑。

---

## 8. 備份與還原演練

備份：

```bash
docker run --rm --env-file .env -v "$PWD/shared/metadata/backups:/out" \
  postgres:18-alpine pg_dump --format=custom \
  --file=/out/ms7a37_component_library_20261219.dump
```

大小 62,329 bytes。

還原演練（另建 `ms7a37_restore_test`）：

```text
components|11
bom_items|21
documents|4
supplier_parts|8
sourcing_gaps|10
power_rails|5
modules|1
schema_migrations|2
```

與來源一致 → 備份可還原。演練後測試庫已 `dropdb` 清除。

**唯一警告**：`pg_restore` 報 `unrecognized configuration parameter "transaction_timeout"`。
原因：`pg_dump` 18 版寫入該 SET 指令，而該參數需 PG 17+；本機 image 為 18.7 但設定不含此 GUC。屬無害警告，資料完整還原，已實測列數證實。

---

## 9. 實測查詢

### Q1：BOM 完整資訊（料號 → 製造商 / MPN / 封裝）

```text
 refdes | qty | value |    package     | tier | supplier_code |             mfr             |          mpn
--------+-----+-------+----------------+------+---------------+-----------------------------+--------------------
 U1     |   1 | -     | SMD 25.5x18mm  | A    | C2913202      | Espressif                   | ESP32-S3-WROOM-1-N16R8
 U2     |   1 | -     | VSON-14-EP 3x4 | A    | C15483        | Texas Instruments           | TPS63020
 U3     |   1 | -     | TDFN-10-EP 3x3 | A    | C3033061      | ETA (Everest Semiconductor) | ETA6098D3K
 L3     |   1 | 1.5uH | 4020           | A    | C3033018      | Coilcraft                   | XFL4020-152MEC
 Q3     |   1 | -     | SOT-23         | A    | C139514       | MDD                         | S8050
 J_SD   |   1 | -     | SMD            | A    | C266613       | XUNPU                       | TF-110
 J_SD   |   1 | -     | SMD            | A    | C50380695     | LCKELEC                     | LCK-TF-110H2309-WLG
```

### Q2：元件 → Datasheet（D-004 全域共用，非專案歸屬）

```text
          component_key           |                                    file_path
----------------------------------+------------------------------------------------------------------------------
 ESPRESSIF-ESP32-S3-WROOM-1-N16R8 | shared/reference/datasheets/datasheet_espressif_esp32-s3-wroom-1_n16r8_v1.4.pdf
 MAXIM-MAX17048                   | shared/reference/datasheets/datasheet_analog-devices_max17048_slvs.pdf
 SAMSUNG-CL21A226MAQNNNE          | shared/reference/datasheets/datasheet_samsung_cl21a226maqnnne_r01.pdf
 TI-TPS63020                      | shared/reference/datasheets/datasheet_ti_tps63020_slvs916i.pdf
```

### Q3：專案引用的模組

```text
         project_key       |     module_key     | revision | status | instance_name
--------------------------+--------------------+----------+--------+--------------
 esp32s3-barcode-scanner | power.esp32s3_core | v0.1     | draft  | U1
```

---

## 10. 過程中踩到的坑（已修）

### 坑 1：PostgreSQL `VALUES` 推導型別把 NULL 視為 text

```text
ERROR: column "size_bytes" is of type bigint but expression is of type text
```

修法：對所有可空 FK / 數值欄位加明確 CAST：

```sql
size_bytes::bigint, fetched_on::date, superseded_by::bigint,
component_version_id::bigint, component_id::bigint, source_component_id::bigint
```

### 坑 2：sequence 已被前次中止的執行推進，導致 FK 不匹配

```text
ERROR: insert or update on table "project_modules" violates foreign key constraint
```

症狀：`projects` 實際取得 id=4，但子表硬編碼 `project_id=1`。
修法：`projects` 改為**明確指定 id=1**，並在每張表後 `setval('<table>_id_seq', max(id))`。
**教訓：migration 必須自行固定 id 與 sequence，不可依賴 sequence 的目前狀態。**

### 坑 3：單一交易回滾

前兩次失敗都是整份 migration 回滾，所以「看起來有資料」其實是錯覺——必須重新查 DB 確認，不能只看 INSERT 輸出。

---

## 11. 尚未完成

| 項目 | 狀態 | 原因 |
|---|---|---|
| `.env` 權限改 600 | 待老闆手動 | `*chmod*` 被 deny 規則擋下 |
| 被動元件正式料號（22 µF/10 µF/100 nF/電阻群） | 未完成 | RD 棒產出為 `fake output`，需重派 |
| Datasheet 搬遷（31 份 PDF → `shared/reference/datasheets/`） | 未完成 | 同上，RD 棒產出為 `fake output` |
| SQLite 檔案處置 | 保留作備份 | 尚未取得老闆裁示是否改為唯讀 |
| 架構文件與 skill 改寫為「PostgreSQL 為正式目標」 | 待更新 | 需先確認 SQLite 最終定位 |
