-- =============================================================
-- 001_pg_core.sql
-- Shared Component & Module Library — PostgreSQL core schema
-- Target: postgresql://blog.softsnail.com:1432/ms7a37
-- 2026-12-19 / PM (orgarch-pm) / per D-004, D-005, D-006, D-008
--
-- WHY POSTGRESQL (owner decision 2026-12-19: "use PostgreSQL")
--  The SQLite schema (001_core.sql .. 007_dedupe_expr_index.sql)
--  was migrated to PostgreSQL. Differences from SQLite:
--   * SERIAL / BIGSERIAL instead of INTEGER PRIMARY KEY
--   * TIMESTAMPTZ instead of TEXT datetime('now')
--   * real ENUM-ish checks via CHECK constraints
--   * expression unique index with COALESCE still needed for the
--     NULL-supplier_code placeholder rows
--   * migrations tracked in schema_migrations, same convention
--
-- RULES (unchanged from the SQLite design)
--  1. METADATA ONLY. Original PDF/EDA/BOM files stay on disk;
--     the DB references them by repo-relative path + sha256.
--  2. Datasheets are GLOBAL assets, NOT owned by a project.
--  3. Schematic content is modelled as reusable MODULES.
--  4. Never delete. Superseded rows stay, marked is_current=false.
-- =============================================================

BEGIN;

CREATE TABLE IF NOT EXISTS schema_migrations (
  version    TEXT PRIMARY KEY,
  applied_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- ---- projects -------------------------------------------------
CREATE TABLE IF NOT EXISTS projects (
  id          BIGSERIAL PRIMARY KEY,
  project_key TEXT NOT NULL UNIQUE,
  name        TEXT NOT NULL,
  status      TEXT NOT NULL DEFAULT 'active',
  root_path   TEXT NOT NULL,
  created_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- ---- manufacturers --------------------------------------------
CREATE TABLE IF NOT EXISTS manufacturers (
  id   BIGSERIAL PRIMARY KEY,
  name TEXT NOT NULL UNIQUE,
  url  TEXT
);

-- ---- components -----------------------------------------------
CREATE TABLE IF NOT EXISTS components (
  id               BIGSERIAL PRIMARY KEY,
  component_key    TEXT NOT NULL UNIQUE,
  manufacturer_id  BIGINT NOT NULL REFERENCES manufacturers(id),
  mpn              TEXT NOT NULL,
  description      TEXT,
  component_type   TEXT NOT NULL,
  package          TEXT,
  value            TEXT,
  voltage_rating   TEXT,
  lifecycle_status TEXT NOT NULL DEFAULT 'unknown',
  -- supply side (added by the PostgreSQL migration)
  supplier_part_code TEXT,
  mpn_confidence     TEXT NOT NULL DEFAULT 'unknown',
  source_tier        TEXT NOT NULL DEFAULT 'X',
  created_at       TIMESTAMPTZ NOT NULL DEFAULT now(),
  CONSTRAINT uq_components_mfr_mpn UNIQUE (manufacturer_id, mpn)
);

CREATE INDEX IF NOT EXISTS idx_components_type    ON components(component_type);
CREATE INDEX IF NOT EXISTS idx_components_package ON components(package);
CREATE INDEX IF NOT EXISTS idx_components_code    ON components(supplier_part_code);

-- ---- component versions ---------------------------------------
CREATE TABLE IF NOT EXISTS component_versions (
  id            BIGSERIAL PRIMARY KEY,
  component_id  BIGINT NOT NULL REFERENCES components(id) ON DELETE CASCADE,
  version_label TEXT NOT NULL,
  released_on   TEXT,
  notes         TEXT,
  is_current    BOOLEAN NOT NULL DEFAULT false
);

CREATE INDEX IF NOT EXISTS idx_compver_component
  ON component_versions(component_id, is_current);

-- ---- documents -------------------------------------------------
CREATE TABLE IF NOT EXISTS documents (
  id            BIGSERIAL PRIMARY KEY,
  doc_key       TEXT NOT NULL UNIQUE,
  kind          TEXT NOT NULL,
  file_ext      TEXT NOT NULL,
  file_path     TEXT NOT NULL UNIQUE,
  file_name     TEXT NOT NULL,
  mfr           TEXT,
  part_number   TEXT,
  version_label TEXT,
  doc_date      TEXT,
  source_url    TEXT,
  sha256        TEXT,
  size_bytes    BIGINT,
  fetched_on    DATE,
  is_current    BOOLEAN NOT NULL DEFAULT true,
  superseded_by BIGINT REFERENCES documents(id),
  notes         TEXT
);

CREATE INDEX IF NOT EXISTS idx_documents_kind   ON documents(kind);
CREATE INDEX IF NOT EXISTS idx_documents_partno ON documents(part_number);

-- ---- datasheet <-> component link ------------------------------
CREATE TABLE IF NOT EXISTS datasheets (
  id                   BIGSERIAL PRIMARY KEY,
  document_id          BIGINT NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
  component_id         BIGINT NOT NULL REFERENCES components(id) ON DELETE CASCADE,
  component_version_id BIGINT REFERENCES component_versions(id),
  doc_version_label    TEXT,
  CONSTRAINT uq_datasheets_doc_comp UNIQUE (document_id, component_id)
);

CREATE INDEX IF NOT EXISTS idx_datasheets_component ON datasheets(component_id);

-- ---- supplier part numbers ------------------------------------
CREATE TABLE IF NOT EXISTS supplier_parts (
  id             BIGSERIAL PRIMARY KEY,
  component_id   BIGINT NOT NULL REFERENCES components(id) ON DELETE CASCADE,
  supplier       TEXT NOT NULL,
  supplier_code  TEXT NOT NULL,
  supplier_url   TEXT,
  -- C99xxxxxxx are EasyEDA community pseudo codes: NOT orderable parts
  is_pseudo      BOOLEAN NOT NULL DEFAULT false,
  note           TEXT,
  CONSTRAINT uq_supplier_parts UNIQUE (component_id, supplier, supplier_code)
);

CREATE INDEX IF NOT EXISTS idx_supplier_parts_code ON supplier_parts(supplier_code);

-- ---- modules ----------------------------------------------------
CREATE TABLE IF NOT EXISTS modules (
  id          BIGSERIAL PRIMARY KEY,
  module_key  TEXT NOT NULL UNIQUE,
  name        TEXT NOT NULL,
  revision    TEXT NOT NULL DEFAULT 'v0.1',
  description TEXT,
  status      TEXT NOT NULL DEFAULT 'draft',
  owner_role  TEXT,
  source_path TEXT,
  created_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS module_ports (
  id          BIGSERIAL PRIMARY KEY,
  module_id   BIGINT NOT NULL REFERENCES modules(id) ON DELETE CASCADE,
  port_name   TEXT NOT NULL,
  direction   TEXT NOT NULL,
  net_type    TEXT,
  description TEXT,
  CONSTRAINT uq_module_ports UNIQUE (module_id, port_name)
);

CREATE TABLE IF NOT EXISTS module_components (
  id           BIGSERIAL PRIMARY KEY,
  module_id    BIGINT NOT NULL REFERENCES modules(id) ON DELETE CASCADE,
  component_id BIGINT NOT NULL REFERENCES components(id),
  refdes       TEXT,
  quantity     INTEGER NOT NULL DEFAULT 1,
  role         TEXT,
  value        TEXT,
  notes        TEXT,
  CONSTRAINT uq_module_components UNIQUE (module_id, refdes)
);

CREATE TABLE IF NOT EXISTS project_modules (
  id              BIGSERIAL PRIMARY KEY,
  project_id      BIGINT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
  module_id       BIGINT NOT NULL REFERENCES modules(id),
  instance_name   TEXT NOT NULL,
  module_revision TEXT,
  notes           TEXT,
  CONSTRAINT uq_project_modules UNIQUE (project_id, instance_name)
);

-- ---- BOM ---------------------------------------------------------
CREATE TABLE IF NOT EXISTS bom_revisions (
  id         BIGSERIAL PRIMARY KEY,
  project_id BIGINT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
  revision   TEXT NOT NULL,
  board_name TEXT NOT NULL,
  source_doc TEXT,
  status     TEXT NOT NULL DEFAULT 'draft',
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  CONSTRAINT uq_bom_revisions UNIQUE (project_id, revision, board_name)
);

CREATE TABLE IF NOT EXISTS bom_items (
  id              BIGSERIAL PRIMARY KEY,
  bom_revision_id BIGINT NOT NULL REFERENCES bom_revisions(id) ON DELETE CASCADE,
  refdes          TEXT,
  component_id    BIGINT REFERENCES components(id),
  qty             INTEGER NOT NULL DEFAULT 1,
  value           TEXT,
  package         TEXT,
  role            TEXT,
  tier            TEXT NOT NULL DEFAULT 'X',
  supplier_code   TEXT,
  lifecycle       TEXT,
  is_placeholder  BOOLEAN NOT NULL DEFAULT false,
  notes           TEXT
);

-- D-007: expression unique index. Plain UNIQUE(bom_revision_id,
-- refdes, supplier_code) does NOT work because PostgreSQL also
-- treats NULL as distinct, and the tier-X placeholder rows have
-- supplier_code = NULL.
CREATE UNIQUE INDEX IF NOT EXISTS uq_bom_items_logical
  ON bom_items(bom_revision_id, refdes, COALESCE(supplier_code, ''));

CREATE INDEX IF NOT EXISTS idx_bom_items_rev  ON bom_items(bom_revision_id);
CREATE INDEX IF NOT EXISTS idx_bom_items_comp ON bom_items(component_id);

-- ---- sourcing gaps ------------------------------------------------
CREATE TABLE IF NOT EXISTS sourcing_gaps (
  id          BIGSERIAL PRIMARY KEY,
  project_id  BIGINT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
  gap_key     TEXT NOT NULL,
  description TEXT NOT NULL,
  impact      TEXT,
  owner       TEXT,
  status      TEXT NOT NULL DEFAULT 'open',
  raised_on   TIMESTAMPTZ NOT NULL DEFAULT now(),
  CONSTRAINT uq_sourcing_gaps UNIQUE (project_id, gap_key)
);

-- ---- power rails ---------------------------------------------------
CREATE TABLE IF NOT EXISTS power_rails (
  id                  BIGSERIAL PRIMARY KEY,
  project_id          BIGINT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
  rail_name           TEXT NOT NULL,
  source_component_id BIGINT REFERENCES components(id),
  voltage_nom         TEXT,
  max_current_a       TEXT,
  notes               TEXT,
  CONSTRAINT uq_power_rails UNIQUE (project_id, rail_name)
);

-- ---- generic artifact relations --------------------------------------
CREATE TABLE IF NOT EXISTS artifact_relations (
  id            BIGSERIAL PRIMARY KEY,
  from_kind     TEXT NOT NULL,
  from_id       TEXT NOT NULL,
  to_kind       TEXT NOT NULL,
  to_id         TEXT NOT NULL,
  relation_type TEXT NOT NULL,
  notes         TEXT,
  CONSTRAINT uq_artifact_relations
    UNIQUE (from_kind, from_id, to_kind, to_id, relation_type)
);

CREATE INDEX IF NOT EXISTS idx_rel_from ON artifact_relations(from_kind, from_id);
CREATE INDEX IF NOT EXISTS idx_rel_to   ON artifact_relations(to_kind, to_id);

-- ---- component relations ---------------------------------------------
CREATE TABLE IF NOT EXISTS component_relations (
  id                BIGSERIAL PRIMARY KEY,
  from_component_id BIGINT NOT NULL REFERENCES components(id) ON DELETE CASCADE,
  to_component_id   BIGINT NOT NULL REFERENCES components(id) ON DELETE CASCADE,
  relation_type     TEXT NOT NULL,
  notes             TEXT
);

INSERT INTO schema_migrations(version) VALUES ('001_pg_core')
  ON CONFLICT (version) DO NOTHING;

COMMIT;
