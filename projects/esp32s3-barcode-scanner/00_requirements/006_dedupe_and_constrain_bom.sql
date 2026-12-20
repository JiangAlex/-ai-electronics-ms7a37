-- =============================================================
-- 006_dedupe_and_constrain_bom.sql
-- BUG FOUND BY PM REVIEW (2026-12-19):
--   004_seed_bom_esp32s3.sql was re-run after 005, and
--   `INSERT OR IGNORE` did NOT prevent duplicates because
--   bom_items had NO unique constraint. Row count went 21 -> 42.
--
-- FIX:
--   1. delete the duplicated rows (keep the earliest id per
--      logical key = bom_revision_id + refdes + supplier_code)
--   2. add the missing unique constraint via a NEW index
--      (SQLite cannot ALTER TABLE ADD CONSTRAINT; a UNIQUE
--      index is the supported way and is enforced identically)
--   3. rebuild bom_items so the constraint is a true table
--      constraint, then re-insert the cleaned rows
--   4. same treatment for bom_revisions / supplier_parts which
--      DO have UNIQUE constraints already -> only verify
-- =============================================================

PRAGMA foreign_keys = ON;

-- ---- 1. find and report duplicates before deleting ------------
CREATE TEMP TABLE IF NOT EXISTS _dup_check AS
SELECT bom_revision_id, refdes, COALESCE(supplier_code,'(none)') AS code, COUNT(*) AS n,
       MIN(id) AS keep_id, MAX(id) AS drop_max
FROM bom_items
GROUP BY bom_revision_id, refdes, COALESCE(supplier_code,'(none)')
HAVING COUNT(*) > 1;

-- ---- 2. delete all but the earliest row per logical key --------
DELETE FROM bom_items
WHERE id NOT IN (
  SELECT MIN(id) FROM bom_items
  GROUP BY bom_revision_id, refdes, COALESCE(supplier_code,'(none)')
);

-- ---- 3. rebuild with a real UNIQUE constraint ------------------
CREATE TABLE bom_items_new (
  id             INTEGER PRIMARY KEY,
  bom_revision_id INTEGER NOT NULL REFERENCES bom_revisions(id) ON DELETE CASCADE,
  refdes         TEXT,
  component_id   INTEGER REFERENCES components(id),
  qty            INTEGER NOT NULL DEFAULT 1,
  value          TEXT,
  package        TEXT,
  role           TEXT,
  tier           TEXT NOT NULL DEFAULT 'X',
  supplier_code  TEXT,
  lifecycle      TEXT,
  is_placeholder INTEGER NOT NULL DEFAULT 0 CHECK (is_placeholder IN (0,1)),
  notes          TEXT,
  UNIQUE (bom_revision_id, refdes, supplier_code)
);

INSERT INTO bom_items_new
  (id, bom_revision_id, refdes, component_id, qty, value, package, role,
   tier, supplier_code, lifecycle, is_placeholder, notes)
SELECT
  id, bom_revision_id, refdes, component_id, qty, value, package, role,
  tier, supplier_code, lifecycle, is_placeholder, notes
FROM bom_items;

DROP TABLE bom_items;
ALTER TABLE bom_items_new RENAME TO bom_items;

CREATE INDEX IF NOT EXISTS idx_bom_items_rev  ON bom_items(bom_revision_id);
CREATE INDEX IF NOT EXISTS idx_bom_items_comp ON bom_items(component_id);

-- ---- 4. keep the seed migration stamps consistent --------------
INSERT OR IGNORE INTO schema_migrations(version) VALUES ('006_dedupe_and_constrain_bom');
