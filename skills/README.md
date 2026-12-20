# Skill 清單

skill 分兩層：`shared/` 給所有 Agent，角色目錄只給對應的 Agent。由 `tools/scripts/gen_agents.py` 寫入各 profile 的 `skills.external_dirs`。

| Skill | 目錄 | 版本 | 給誰 | 用途 |
|---|---|---|---|---|
| `ai-electronics-workflow` | `skills/shared/` | 0.1.0 | 5 個正式 profile、aie-localmodel-test | G0–G6、目錄慣例、存檔紀律、禁止事項 |
| `openscad-render` | `skills/mechanical/` | 0.1.0 | 只有 orgarch-ceo（mechanical-cad） | 用 `tools/scripts/scad_render.py` 把 drafts/ 的 .scad 輸出成草稿 STL |
| `freecad-check` | `skills/mechanical/` | 0.1.0 | 只有 orgarch-ceo（mechanical-cad） | 用 `tools/scripts/freecad_check.py` 查尺寸、干涉、STL → STEP |
| `mfg-check` | `skills/manufacturing/` | 0.1.0 | 只有 orgarch-qa（manufacturing-qa） | 用 `tools/scripts/mfg_check.py` 檢查製造包齊全度、BOM/CPL 一致性、SHA256 |
| `part-lookup` | `skills/parts/` | 0.1.0 | orgarch-rd（electronics-design）、orgarch-qa（manufacturing-qa） | 用 `tools/scripts/part_lookup.py` 從 EasyEDA 官方元件庫查 LCSC 料號（不含庫存價格） |

來源：全部自建，無第三方 skill。

## Hermes 內建 skill

- orgarch 保留 Hermes 隨附的 bundled skills。
- orgarch-rd / product / ceo / qa 有 `.no-bundled-skills`，不載入隨附 skill。
- 2026-11-30 封存的舊 skill 在 `~/.hermes/backups/orgarch-migration-20261130_233609/archived/<profile>/skills/`。

## 新增 skill 的規則

- 第三方 skill 需老闆核准，記錄來源與版本後才放進 `skills/`。
- 角色專屬 skill 放 `skills/<角色>/`，在 `gen_agents.py` 該角色加 `skill_dirs`，再執行 `apply`。
- 修改 `SKILL.md` 後不需重啟 gateway；新 session 會自動讀到。改 `skill_dirs` 要重新 `apply` 並重啟該 gateway。
