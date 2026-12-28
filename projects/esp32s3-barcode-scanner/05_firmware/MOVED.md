# 韌體工作區已搬走（2026-12-26）

`05_firmware/repo/` 已搬到 **`projects/barcode-scanner-ms7a37/05_firmware/repo/`**（老闆裁示 a：搬家，不刪除；Redmine #164）。

原因：barcode-scanner-ms7a37 依 D-012「韌體沿用既有實作做硬體差異移植」使用這份韌體，韌體屬於使用它的專案。

已批准的證據（規格書 §13.4、G1 選料、G2 原理圖報告與網表）仍寫舊路徑；那是批准當時的紀錄，不修改。內容在新位置，逐檔相同、git HEAD 相同（a440f14）。

備份：`backups/deleted_20261226/esp32s3_firmware_repo.tar.gz`（不含 .pio）與 `esp32s3_firmware_all_commits.bundle`（含 15 個未推上 GitHub 的 commit）。
