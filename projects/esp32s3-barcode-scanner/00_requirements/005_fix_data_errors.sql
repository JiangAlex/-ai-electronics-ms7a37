-- =============================================================
-- 005_fix_data_errors.sql
-- Two corrections found by PM review of the seeded BOM:
--
--  1. ETA6098D3K was registered under manufacturer 'LCSC'.
--     LCSC is the DISTRIBUTOR, not the manufacturer. The real
--     manufacturer is ETA (Everest Semiconductor / 深圳市矽緯?).*
--     -> new manufacturer row, component repointed.
--     (* name recorded as 'ETA (Everest Semiconductor)')
--
--  2. R28/R29 still carried package 0402, violating D-002
--     (0603 for all passives, including power caps).
--     -> moved to 0603.
--
-- Also: 002_seed_reference.sql was missing its migration stamp in the
-- original run; 004 fixed it. Kept here for idempotency safety.
-- 2026-12-19 / PM (orgarch-pm)
-- =============================================================

PRAGMA foreign_keys = ON;

-- ---- 1. correct the ETA6098 manufacturer ------------------------
INSERT OR IGNORE INTO manufacturers(name, url)
VALUES ('ETA (Everest Semiconductor)', 'https://www.everest-semi.com');

UPDATE components
SET manufacturer_id = (SELECT id FROM manufacturers WHERE name='ETA (Everest Semiconductor)')
WHERE component_key='ETA-ETA6098D3K';

-- ---- 2. 0603 policy on the feedback divider --------------------
UPDATE bom_items SET package='0603',
  notes='TPS63020 FB 分壓設 3.3V (SLVS916I Eq.3)；值有依據但料號未列；G2 補；封裝已依 D-002 改 0603'
WHERE refdes='R28/R29' AND value='1M/180k';

-- ---- 3. record the distributor on the manufacturer row ----------
-- supplier_parts already carries LCSC as the distributor; nothing to do.

INSERT OR IGNORE INTO schema_migrations(version) VALUES ('005_fix_data_errors');
