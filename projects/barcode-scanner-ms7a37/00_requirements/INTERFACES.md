# 交接物索引（INTERFACES）

專案：barcode-scanner-ms7a37

> **規則（2026-12-16 老闆定案）**
> - 這是各角色之間共用的「真相來源入口」：開工前先讀本檔，只使用「目前版本路徑」欄的檔案，不要憑檔名猜最新版。
> - 檔案本身維持版本檔名（`_vX.Y_YYYYMMDD`），**不覆蓋、另存新版**；本檔只指向最新版。
> - **只有 PM 可以修改本檔**（它在 `00_requirements/`）。負責角色交付新版時，在回報（`logs/dispatch/` 的交棒稿或產出檔）寫明「INTERFACES.md 需更新哪一列」，由 PM 更新。
> - 路徑相對於 `projects/<專案>/`。尚未產生的交接物，路徑欄寫「（尚未產生）」。
> - 「狀態」欄只寫事實（草稿 / 已被某關卡引用），批准與否以 `GATES.md` 為準。

| 交接物 | 目前版本路徑 | 產出者 | 使用者 | 狀態 | 更新日期 |
|---|---|---|---|---|---|
| 腳位表（Pinmux） | （尚未產生） | electronics-agent | firmware、pcb-agent | | |
| 網表（Netlist） | （尚未產生） | electronics-agent | pcb-agent、firmware | | |
| EasyEDA 專案 | （尚未產生） | electronics-agent | pcb-agent | | |
| BOM 草稿 | （尚未產生） | electronics-agent | pcb-agent、manufacturing-agent | | |
| 板框（Board outline） | （尚未產生） | mechanical-agent | pcb-agent | | |
| PCB 3D（STEP） | （尚未產生） | pcb-agent | mechanical-agent | | |
| 機構干涉檢查報告 | （尚未產生） | mechanical-agent | pcb-agent、PM | | |
| 韌體腳位標頭（board_pins.h） | （尚未產生） | firmware | electronics-agent（核對） | | |
