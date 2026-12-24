-- 011_module_library.sql (PostgreSQL only)
-- 把 modules 擴成分類電路圖庫：加 category，限制 status，補 port 方向檢查。
-- 可安全重跑（IF NOT EXISTS / ON CONFLICT DO NOTHING）。
BEGIN;

ALTER TABLE modules ADD COLUMN IF NOT EXISTS category TEXT;

-- 分類只允許下列值；要新增分類，改這裡並寫新的 migration。
DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'ck_modules_category') THEN
    ALTER TABLE modules ADD CONSTRAINT ck_modules_category CHECK (
      category IS NULL OR category IN
      ('power_ldo','power_buck_boost','power_charger','power_protection',
       'mcu_core','sensor_i2c','storage','scanner','usb','connector','other'));
  END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'ck_modules_status') THEN
    ALTER TABLE modules ADD CONSTRAINT ck_modules_status CHECK (
      status IN ('draft','released','obsolete'));
  END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname = 'ck_module_ports_direction') THEN
    ALTER TABLE module_ports ADD CONSTRAINT ck_module_ports_direction CHECK (
      direction IN ('in','out','bidir'));
  END IF;
END $$;

CREATE INDEX IF NOT EXISTS idx_modules_category ON modules(category);

-- 既有模組補分類
UPDATE modules SET category = 'power_buck_boost'
 WHERE module_key = 'power.esp32s3_core' AND category IS NULL;

INSERT INTO schema_migrations(version) VALUES ('011_module_library')
ON CONFLICT DO NOTHING;

COMMIT;
