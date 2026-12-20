-- =============================================================
-- 001_core.sql  Shared Component & Module Library — core schema
-- Target: shared/metadata/component_library.db
-- 2026-12-19 / PM (orgarch-pm) / per D-004, D-005
--
-- RULES
--  1. METADATA ONLY. Original PDF/EDA/BOM files stay on disk;
--     the DB references them by repo-relative path + sha256.
--  2. Datasheets are GLOBAL assets, NOT owned by a project.
--     project -> component -> datasheet.
--  3. Schematic content is modelled as reusable MODULES (ports +
--     components) so many projects share one block.
--  4. Never delete. Superseded rows stay, marked is_current=0 /
--     superseded_by.
-- =============================================================

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS schema_migrations (
  version    TEXT PRIMARY KEY,
  applied_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS projects (
  id          INTEGER PRIMARY KEY,
  project_key TEXT NOT NULL UNIQUE,
  name        TEXT NOT NULL,
  status      TEXT NOT NULL DEFAULT 'active',
  root_path   TEXT NOT NULL,
  created_at  TEXT NOT NULL DEFAULT (datetime('now')),
  updated_at  TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS manufacturers (
  id   INTEGER PRIMARY KEY,
  name TEXT NOT NULL UNIQUE,
  url  TEXT
);

CREATE TABLE IF NOT EXISTS components (
  id               INTEGER PRIMARY KEY,
  component_key    TEXT NOT NULL UNIQUE,
  manufacturer_id  INTEGER NOT NULL REFERENCES manufacturers(id),
  mpn              TEXT NOT NULL,
  description      TEXT,
  component_type   TEXT NOT NULL,
  package          TEXT,
  value            TEXT,
  voltage_rating   TEXT,
  lifecycle_status TEXT DEFAULT 'unknown',
  created_at       TEXT NOT NULL DEFAULT (datetime('now')),
  UNIQUE (manufacturer_id, mpn)
);
CREATE INDEX IF NOT EXISTS idx_components_type    ON components(component_type);
CREATE INDEX IF NOT EXISTS idx_components_package ON components(package);

CREATE TABLE IF NOT EXISTS component_versions (
  id            INTEGER PRIMARY KEY,
  component_id  INTEGER NOT NULL REFERENCES components(id) ON DELETE CASCADE,
  version_label TEXT NOT NULL,
  released_on   TEXT,
  notes         TEXT,
  is_current    INTEGER NOT NULL DEFAULT 0 CHECK (is_current IN (0,1))
);
CREATE INDEX IF NOT EXISTS idx_compver_component ON component_versions(component_id, is_current);

CREATE TABLE IF NOT EXISTS documents (
  id            INTEGER PRIMARY KEY,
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
  size_bytes    INTEGER,
  fetched_on    TEXT,
  is_current    INTEGER NOT NULL DEFAULT 1 CHECK (is_current IN (0,1)),
  superseded_by INTEGER REFERENCES documents(id),
  notes         TEXT
);
CREATE INDEX IF NOT EXISTS idx_documents_kind   ON documents(kind);
CREATE INDEX IF NOT EXISTS idx_documents_partno ON documents(part_number);

CREATE TABLE IF NOT EXISTS datasheets (
  id                  INTEGER PRIMARY KEY,
  document_id         INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
  component_id        INTEGER NOT NULL REFERENCES components(id) ON DELETE CASCADE,
  component_version_id INTEGER REFERENCES component_versions(id),
  doc_version_label   TEXT,
  UNIQUE (document_id, component_id)
);
CREATE INDEX IF NOT EXISTS idx_datasheets_component ON datasheets(component_id);

CREATE TABLE IF NOT EXISTS modules (
  id          INTEGER PRIMARY KEY,
  module_key  TEXT NOT NULL UNIQUE,
  name        TEXT NOT NULL,
  revision    TEXT NOT NULL DEFAULT 'v0.1',
  description TEXT,
  status      TEXT NOT NULL DEFAULT 'draft',
  owner_role  TEXT,
  source_path TEXT,
  created_at  TEXT NOT NULL DEFAULT (datetime('now')),
  updated_at  TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS module_ports (
  id          INTEGER PRIMARY KEY,
  module_id   INTEGER NOT NULL REFERENCES modules(id) ON DELETE CASCADE,
  port_name   TEXT NOT NULL,
  direction   TEXT NOT NULL,
  net_type    TEXT,
  description TEXT,
  UNIQUE (module_id, port_name)
);

CREATE TABLE IF NOT EXISTS module_components (
  id           INTEGER PRIMARY KEY,
  module_id    INTEGER NOT NULL REFERENCES modules(id) ON DELETE CASCADE,
  component_id INTEGER NOT NULL REFERENCES components(id),
  refdes       TEXT,
  quantity     INTEGER NOT NULL DEFAULT 1,
  role         TEXT,
  value        TEXT,
  notes        TEXT,
  UNIQUE (module_id, refdes)
);

CREATE TABLE IF NOT EXISTS project_modules (
  id              INTEGER PRIMARY KEY,
  project_id      INTEGER NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
  module_id       INTEGER NOT NULL REFERENCES modules(id),
  instance_name   TEXT NOT NULL,
  module_revision TEXT,
  notes           TEXT,
  UNIQUE (project_id, instance_name)
);

CREATE TABLE IF NOT EXISTS artifact_relations (
  id            INTEGER PRIMARY KEY,
  from_kind     TEXT NOT NULL,
  from_id       TEXT NOT NULL,
  to_kind       TEXT NOT NULL,
  to_id         TEXT NOT NULL,
  relation_type TEXT NOT NULL,
  notes         TEXT,
  UNIQUE (from_kind, from_id, to_kind, to_id, relation_type)
);
CREATE INDEX IF NOT EXISTS idx_rel_from ON artifact_relations(from_kind, from_id);
CREATE INDEX IF NOT EXISTS idx_rel_to   ON artifact_relations(to_kind, to_id);

CREATE TABLE IF NOT EXISTS component_relations (
  id                INTEGER PRIMARY KEY,
  from_component_id INTEGER NOT NULL REFERENCES components(id) ON DELETE CASCADE,
  to_component_id   INTEGER NOT NULL REFERENCES components(id) ON DELETE CASCADE,
  relation_type     TEXT NOT NULL,
  notes             TEXT
);

INSERT OR IGNORE INTO schema_migrations(version) VALUES ('001_core');
