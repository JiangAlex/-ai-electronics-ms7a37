-- =============================================================
-- 007_dedupe_expr_index.sql
-- ROOT CAUSE of the 21 -> 35 -> 49 growth:
--   SQLite treats NULL as DISTINCT in a UNIQUE constraint.
--   bom_items rows with supplier_code = NULL (the tier X
--   placeholders, i.e. exactly the rows that most need dedupe
--   protection) were therefore never blocked by
--   UNIQUE (bom_revision_id, refdes, supplier_code).
--
-- FIX:
--   1. delete duplicates again (keep lowest id per logical key)
--   2. rebuild the table with an EXPRESSION UNIQUE INDEX using
--      COALESCE(supplier_code,'') so NULL rows are covered too
--   3. verify by re-running the seed: row count must not move
-- =============================================================

PRAGMA foreign_keys = ON;

-- ---- 1. dedupe (keep lowest id per logical key) -----------------
DELETE FROM bom_items
WHERE id NOT IN (
  SELECT MIN(id) FROM bom_items
  GROUP BY bom_revision_id, refdes, COALESCE(supplier_code,'')
);

-- ---- 2. rebuild with expression unique index --------------------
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
  notes          TEXT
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

-- expression index: COALESCE makes NULL equal to '' so placeholder
-- rows are protected as well
CREATE UNIQUE INDEX IF NOT EXISTS uq_bom_items_logical
  ON bom_items(bom_revision_id, refdes, COALESCE(supplier_code,''));

CREATE INDEX IF NOT EXISTS idx_bom_items_rev  ON bom_items(bom_revision_id);
CREATE INDEX IF NOT EXISTS idx_bom_items_comp ON bom_items(component_id);

INSERT OR IGNORE INTO schema_migrations(version) VALUES ('007_dedupe_expr_index');
