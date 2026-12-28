# 韌體來源（2026-12-26）

`repo/` 是本專案的韌體工作區（自己的 git 倉庫，遠端 `github.com/JiangAlex/esp32s3-barcode-scanner`，外層 repo 不追蹤它）。

- 2026-12-26 從 `projects/esp32s3-barcode-scanner/05_firmware/repo/` 搬來（Redmine #164）。依 D-012 沿用既有韌體做硬體差異移植。
- 搬家時 `main` 領先 `origin/main` 15 個 commit，**老闆決定不推上 GitHub**；這 15 個 commit 只在本機與 `backups/deleted_20261226/esp32s3_firmware_all_commits.bundle`。
- `~/projects/esp32s3-barcode-scanner/` 是另一份舊備份，老闆決定保留不刪；它不在 SW 的寫入範圍內（2026-12-21 裁示）。
- 本專案已批准的 G1／G2 證據引用的是舊路徑，不修改。
