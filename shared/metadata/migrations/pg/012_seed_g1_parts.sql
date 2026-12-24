-- 012_seed_g1_parts.sql (PostgreSQL only)
-- 把 G1 選型表（g1_part_selection_v0.1_20261221.md）有、但資料庫還沒有的 11 個 LCSC 料號補進 components / supplier_parts。
-- 來源：EasyEDA 官方元件庫查詢（part_lookup.py lcsc，2026-12-23）。不含庫存與價格。
-- 只新增，不修改既有列。可安全重跑（ON CONFLICT DO NOTHING）。
-- 已知限制：
--   * C7469031 官方庫沒有廠商欄位 → 暫掛 manufacturers 'LCSC'，mpn_confidence='unknown'。
--   * C19704 官方庫只有規格名稱（22uF ±20% 10V），沒有真正的 MPN → mpn 用規格名稱，mpn_confidence='unknown'。
BEGIN;

INSERT INTO manufacturers(name) VALUES
  ('Würth Elektronik'), ('LX (連欣科技)'), ('Hanxia (韓下)'), ('Microchip'), ('Sunlord (順絡)')
ON CONFLICT (name) DO NOTHING;

CREATE TEMP TABLE src(component_key, mfr, mpn, description, component_type, package, value, voltage_rating, mpn_confidence, code) ON COMMIT DROP AS
  SELECT * FROM (VALUES
  ('TI-TPS63020DSJT',                 'Texas Instruments',         'TPS63020DSJT',                 'Buck-boost converter, 2A version (TPS63020DSJT)',        'ic',        'VSON-14-EP(3x4)', NULL,    NULL,  'confirmed', 'C544952'),
  ('LCSC-USB616FC-C2014208',          'LCSC',                      'USB616FC-C2014208',            'USB-C receptacle, 16-pin, sink-only; manufacturer not given by library', 'connector', 'USB-SMD_16Pin', NULL, NULL, 'unknown',   'C7469031'),
  ('WURTH-693071010811',              'Würth Elektronik',          '693071010811',                 'microSD (TF) card socket, push-pull, 1.98 mm above board', 'connector', 'SMD',          NULL,    NULL,  'confirmed', 'C2680620'),
  ('LX-XDTP-1001-098',                'LX (連欣科技)',              'XDTP-1001-098',                'microSD (TF) card socket, push-push, 1.85 mm (alternate)', 'connector', 'SMD',          NULL,    NULL,  'confirmed', 'C7498123'),
  ('HANXIA-HX-3X4X2.5-PA-4N',         'Hanxia (韓下)',              'HX 3x4x2.5-PA-4N',             'SMD push button switch, 4-pin, 3x4x2.5 mm',             'switch',    'SMD-4P,4.2x3.4mm', NULL,  NULL,  'confirmed', 'C55200589'),
  ('MICROCHIP-MCP73831T-2ATI-OT',     'Microchip',                 'MCP73831T-2ATI/OT',            'Single-cell Li-ion/Li-polymer linear charger, SOT-23-5', 'ic',        'SOT-23-5',        NULL,    NULL,  'confirmed', 'C14879'),
  ('SUNLORD-SWPA4030S1R5MT',          'Sunlord (順絡)',             'SWPA4030S1R5MT',               'Power inductor 1.5 uH ±20%, 4x4 mm',                    'inductor',  'SMD,4x4mm',       '1.5uH', NULL,  'confirmed', 'C316358'),
  ('YAGEO-RC0603FR-07180KL',          'Yageo',                     'RC0603FR-07180KL',             'Resistor 180 kOhm ±1% 0603',                            'resistor',  '0603',            '180k',  NULL,  'confirmed', 'C123419'),
  ('MURATA-GRM21BR61A106KE19L',       'muRata',                    'GRM21BR61A106KE19L',           'Capacitor 10 uF 10 V X5R 0805',                         'capacitor', '0805',            '10uF',  '10V', 'confirmed', 'C77073'),
  ('SAMSUNG-C19704',                  'Samsung Electro-Mechanics', '22uF ±20% 10V',                'Capacitor 22 uF ±20% 10 V 0805; real MPN not given by library (LCSC C19704)', 'capacitor', '0805', '22uF', '10V', 'unknown', 'C19704'),
  ('ANALOG-LTC2941IMS8E-PBF',         'Analog Devices / Maxim',    'LTC2941IMS8E#PBF',             'Battery gas gauge (coulomb counter), MSOP-8-EP; G1 alternate, not selected', 'ic', 'MSOP-8-EP', NULL, NULL, 'confirmed', 'C107796')
) AS v(component_key, mfr, mpn, description, component_type, package, value, voltage_rating, mpn_confidence, code);

INSERT INTO components(component_key, manufacturer_id, mpn, description, component_type, package, value,
                       voltage_rating, lifecycle_status, supplier_part_code, mpn_confidence, source_tier)
SELECT s.component_key, m.id, s.mpn, s.description, s.component_type, s.package, s.value,
       s.voltage_rating, 'unknown', s.code, s.mpn_confidence, 'A'
  FROM src s JOIN manufacturers m ON m.name = s.mfr
ON CONFLICT DO NOTHING;

INSERT INTO supplier_parts(component_id, supplier, supplier_code, supplier_url, is_pseudo, note)
SELECT c.id, 'LCSC', s.code, 'https://www.lcsc.com/product-detail/' || s.code || '.html', false,
       'EasyEDA system library lookup 2026-12-23; pseudo_code=false; G1 part selection'
  FROM src s JOIN components c ON c.component_key = s.component_key
ON CONFLICT DO NOTHING;

INSERT INTO schema_migrations(version) VALUES ('012_seed_g1_parts') ON CONFLICT DO NOTHING;

COMMIT;
