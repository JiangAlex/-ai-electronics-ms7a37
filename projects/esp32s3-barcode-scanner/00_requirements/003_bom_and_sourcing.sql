-- =============================================================
-- 003_bom_and_sourcing.sql
-- Adds: LCSC/supplier part numbers on components, and structured
--        project BOM tables + sourcing tiers.
-- 2026-12-19 / PM (orgarch-pm) / per D-006
--
-- WHY
--  The BOM today is a MARKDOWN DRAFT (07_manufacturing/drafts/
--  manufacturing_g1_bom_v0.1_*.md). Markdown cannot answer
--  "which part numbers exist, who supplies them, what version".
--  This migration gives the DB the missing supply-side fields and
--  a real (project, refdes) -> component table, so the BOM can be
--  queried, diffed between revisions, and checked for policy.
--
-- DATA SOURCES (tiered, per project convention)
--  A = EasyEDA system component library (part_lookup.py)  -- live lookup
--  B = manufacturer datasheet / official document         -- document text
--  C = engineering derivation, not verified
--  X = source unavailable (no part number, no stock/price)
--  Stock / price / MOQ / lead-time are ALWAYS tier X until the
--  owner enables the JLCPCB Components API.
-- =============================================================

PRAGMA foreign_keys = ON;

-- ---- supplier part numbers ----------------------------------
-- A component may be buyable from several suppliers. This table is
-- the join between our internal component and a distributor code.
CREATE TABLE IF NOT EXISTS supplier_parts (
  id              INTEGER PRIMARY KEY,
  component_id    INTEGER NOT NULL REFERENCES components(id) ON DELETE CASCADE,
  supplier        TEXT NOT NULL,          -- LCSC / JLCPCB / MPN-direct / ...
  supplier_code   TEXT NOT NULL,          -- C2913202
  supplier_url    TEXT,
  is_pseudo       INTEGER NOT NULL DEFAULT 0 CHECK (is_pseudo IN (0,1)),
  -- C99xxxxxxx are EasyEDA community pseudo codes: NOT real orderable parts.
  note            TEXT,
  UNIQUE (component_id, supplier, supplier_code)
);

CREATE INDEX IF NOT EXISTS idx_supplier_parts_code ON supplier_parts(supplier_code);

-- Add the short, most-used code onto components for convenience.
-- supplier_part_code = the code we would actually type in a BOM.
ALTER TABLE components ADD COLUMN supplier_part_code TEXT;
ALTER TABLE components ADD COLUMN mpn_confidence TEXT DEFAULT 'unknown';
ALTER TABLE components ADD COLUMN source_tier TEXT DEFAULT 'X';

-- ---- BOM header (one BOM revision) ---------------------------
CREATE TABLE IF NOT EXISTS bom_revisions (
  id            INTEGER PRIMARY KEY,
  project_id    INTEGER NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
  revision      TEXT NOT NULL,           -- v0.1, v0.2 ...
  board_name    TEXT NOT NULL,           -- main / panel / scanner
  source_doc    TEXT,                    -- path of the markdown draft or exported CSV
  status        TEXT NOT NULL DEFAULT 'draft', -- draft/reviewed/released
  created_at    TEXT NOT NULL DEFAULT (datetime('now')),
  UNIQUE (project_id, revision, board_name)
);

-- ---- BOM line items -----------------------------------------
CREATE TABLE IF NOT EXISTS bom_items (
  id             INTEGER PRIMARY KEY,
  bom_revision_id INTEGER NOT NULL REFERENCES bom_revisions(id) ON DELETE CASCADE,
  refdes         TEXT,                   -- U1, C2, R31...  (NULL for non-placed items)
  component_id   INTEGER REFERENCES components(id),
  qty            INTEGER NOT NULL DEFAULT 1,
  value          TEXT,
  package        TEXT,
  role           TEXT,                   -- decoupling / bulk / iset / mcu ...
  tier           TEXT NOT NULL DEFAULT 'X',  -- A/B/C/X evidence tier
  supplier_code  TEXT,                   -- denormalised for quick reading
  lifecycle      TEXT,                   -- active / obsolete / not_found
  is_placeholder INTEGER NOT NULL DEFAULT 0 CHECK (is_placeholder IN (0,1)),
  notes          TEXT
);

CREATE INDEX IF NOT EXISTS idx_bom_items_rev  ON bom_items(bom_revision_id);
CREATE INDEX IF NOT EXISTS idx_bom_items_comp ON bom_items(component_id);

-- ---- sourcing gaps (the "no part number" list) ---------------
CREATE TABLE IF NOT EXISTS sourcing_gaps (
  id            INTEGER PRIMARY KEY,
  project_id    INTEGER NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
  gap_key       TEXT NOT NULL,           -- M-1 .. M-10
  description   TEXT NOT NULL,
  impact        TEXT,
  owner         TEXT,                    -- G2 / manufacturing / owner
  status        TEXT NOT NULL DEFAULT 'open', -- open/closed/deferred
  raised_on     TEXT NOT NULL DEFAULT (datetime('now')),
  UNIQUE (project_id, gap_key)
);

-- ---- component relations: which part powers which ------------
CREATE TABLE IF NOT EXISTS power_rails (
  id            INTEGER PRIMARY KEY,
  project_id    INTEGER NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
  rail_name     TEXT NOT NULL,           -- SYS_3V3, VBAT, USB_5V, 3V3_PANEL
  source_component_id INTEGER REFERENCES components(id),
  voltage_nom   TEXT,
  max_current_a TEXT,
  notes         TEXT,
  UNIQUE (project_id, rail_name)
);

INSERT OR IGNORE INTO schema_migrations(version) VALUES ('003_bom_and_sourcing');
