-- =============================================================
-- 008_seed_passive_parts.sql
-- 0603 passive parts: real LCSC part numbers, verified against the
-- EasyEDA system library via tools/scripts/part_lookup.py
-- (2026-12-19, PM / orgarch-pm)
--
-- REBUILT 2026-12-20 from the authoritative PostgreSQL copy
-- (shared/metadata/migrations/pg/008_seed_passive_parts.sql).
-- The SQLite file had been overwritten with the placeholder text
-- "fake output" and the SQLite database had never received these rows
-- (migration stamp stuck at 007). The owner ruled SQLite the official
-- store again and PostgreSQL the backup, so the SQLite copy must be
-- complete. Rows are copied verbatim from PostgreSQL.
--
-- Every supplier_code came from tools/scripts/part_lookup.py against the
-- EasyEDA system library, verified with pseudo_code=false. Community
-- pseudo numbers (C99xxxxxxx) are NOT used.
--
-- ENGINEERING BASIS for the TPS63020 (U2) passive set:
--   TI SLVS916I (datasheet_ti_tps63020.pdf) Table 4, "Components for
--   TPS63020 and TPS63020-Q1"
-- =============================================================

BEGIN;

-- ---------- package normalisation: '603' -> '0603' ----------
-- The owner ruled 0603 is the package (D-002). The pre-008 SQLite rows
-- used the shorthand '603'; PostgreSQL already used '0603'.
UPDATE components SET package = '0603' WHERE package = '603';
UPDATE bom_items    SET package = '0603' WHERE package = '603';

-- ---------- drop the superseded tier-B grouped rows ----------
-- These grouped placeholders (C1/C2, C3/C4/C17, R5/R11, R7/R6, R28/R29)
-- are superseded by the per-refdes rows that carry the real part numbers.
DELETE FROM bom_items WHERE refdes IN ('C1/C2','C3/C4/C17','R5/R11','R7/R6','R28/R29');

-- ---------- manufacturers ----------
INSERT OR IGNORE INTO manufacturers(id, name, url) VALUES (4, 'Samsung Electro-Mechanics', 'https://www.samsungsem.com');
INSERT OR IGNORE INTO manufacturers(id, name, url) VALUES (5, 'Yageo', 'https://www.yageo.com');
INSERT OR IGNORE INTO manufacturers(id, name, url) VALUES (12, 'TDK', 'https://www.tdk.com');
INSERT OR IGNORE INTO manufacturers(id, name, url) VALUES (13, 'muRata', 'https://www.murata.com');

-- ---------- components (0603 passive set) ----------
INSERT OR IGNORE INTO components(id, component_key, manufacturer_id, mpn, description, component_type, package, value, voltage_rating, lifecycle_status) VALUES (5, 'SAMSUNG-CL10A106MQ8NNNC', 4, 'CL10A106MQ8NNNC', 'MLCC 10uF 6.3V X5R +/-20% 0603', 'capacitor', '0603', '10uF', '6.3V', 'active');
INSERT OR IGNORE INTO components(id, component_key, manufacturer_id, mpn, description, component_type, package, value, voltage_rating, lifecycle_status) VALUES (6, 'SAMSUNG-CL10B104KB8NNNC', 4, 'CL10B104KB8NNNC', 'MLCC 100nF 50V X7R +/-10% 0603', 'capacitor', '0603', '100nF', '50V', 'active');
INSERT OR IGNORE INTO components(id, component_key, manufacturer_id, mpn, description, component_type, package, value, voltage_rating, lifecycle_status) VALUES (12, 'MURATA-GRM188R61A226ME15L', 13, 'GRM188R61A226ME15L', 'MLCC 22uF 10V X5R +/-20% 0603 (TI SLVS916I Table 4 equivalent)', 'capacitor', '0603', '22uF', '10V', 'active');
INSERT OR IGNORE INTO components(id, component_key, manufacturer_id, mpn, description, component_type, package, value, voltage_rating, lifecycle_status) VALUES (13, 'MURATA-GRM188R60J226MEA0D', 13, 'GRM188R60J226MEA0D', 'MLCC 22uF 6.3V X5R +/-20% 0603 (TI SLVS916I Table 4 C2 value)', 'capacitor', '0603', '22uF', '6.3V', 'active');
INSERT OR IGNORE INTO components(id, component_key, manufacturer_id, mpn, description, component_type, package, value, voltage_rating, lifecycle_status) VALUES (14, 'TDK-C1608X5R1A226MT000E', 12, 'C1608X5R1A226MT000E', 'MLCC 22uF 10V X5R +/-20% 0603', 'capacitor', '0603', '22uF', '10V', 'active');
INSERT OR IGNORE INTO components(id, component_key, manufacturer_id, mpn, description, component_type, package, value, voltage_rating, lifecycle_status) VALUES (15, 'MURATA-GRM188R60J106ME84D', 13, 'GRM188R60J106ME84D', 'MLCC 10uF 6.3V X5R +/-20% 0603 (TI SLVS916I Table 4 C1 value)', 'capacitor', '0603', '10uF', '6.3V', 'active');
INSERT OR IGNORE INTO components(id, component_key, manufacturer_id, mpn, description, component_type, package, value, voltage_rating, lifecycle_status) VALUES (16, 'SAMSUNG-CL10A106KP8NNNC', 4, 'CL10A106KP8NNNC', 'MLCC 10uF 10V X5R +/-10% 0603', 'capacitor', '0603', '10uF', '10V', 'active');
INSERT OR IGNORE INTO components(id, component_key, manufacturer_id, mpn, description, component_type, package, value, voltage_rating, lifecycle_status) VALUES (18, 'YAGEO-RC0603FR-071ML', 5, 'RC0603FR-071ML', 'Thick film resistor 1M ohm +/-1% 100mW 0603', 'resistor', '0603', '1M', NULL, 'active');
INSERT OR IGNORE INTO components(id, component_key, manufacturer_id, mpn, description, component_type, package, value, voltage_rating, lifecycle_status) VALUES (19, 'YAGEO-RC0603FR-0718KL', 5, 'RC0603FR-0718KL', 'Thick film resistor 18k ohm +/-1% 100mW 0603', 'resistor', '0603', '18k', NULL, 'active');
INSERT OR IGNORE INTO components(id, component_key, manufacturer_id, mpn, description, component_type, package, value, voltage_rating, lifecycle_status) VALUES (20, 'YAGEO-RC0603FR-07200KL', 5, 'RC0603FR-07200KL', 'Thick film resistor 200k ohm +/-1% 100mW 0603', 'resistor', '0603', '200k', NULL, 'active');
INSERT OR IGNORE INTO components(id, component_key, manufacturer_id, mpn, description, component_type, package, value, voltage_rating, lifecycle_status) VALUES (21, 'YAGEO-RC0603FR-07100KL', 5, 'RC0603FR-07100KL', 'Thick film resistor 100k ohm +/-1% 100mW 0603', 'resistor', '0603', '100k', NULL, 'active');
INSERT OR IGNORE INTO components(id, component_key, manufacturer_id, mpn, description, component_type, package, value, voltage_rating, lifecycle_status) VALUES (22, 'YAGEO-RC0603FR-0782KL', 5, 'RC0603FR-0782KL', 'Thick film resistor 82k ohm +/-1% 100mW 0603', 'resistor', '0603', '82k', NULL, 'active');
INSERT OR IGNORE INTO components(id, component_key, manufacturer_id, mpn, description, component_type, package, value, voltage_rating, lifecycle_status) VALUES (23, 'YAGEO-RC0603FR-073KL', 5, 'RC0603FR-073KL', 'Thick film resistor 3k ohm +/-1% 100mW 0603', 'resistor', '0603', '3k', NULL, 'active');
INSERT OR IGNORE INTO components(id, component_key, manufacturer_id, mpn, description, component_type, package, value, voltage_rating, lifecycle_status) VALUES (24, 'YAGEO-RC0603FR-075K1L', 5, 'RC0603FR-075K1L', 'Thick film resistor 5.1k ohm +/-1% 100mW 0603', 'resistor', '0603', '5.1k', NULL, 'active');
INSERT OR IGNORE INTO components(id, component_key, manufacturer_id, mpn, description, component_type, package, value, voltage_rating, lifecycle_status) VALUES (25, 'YAGEO-RC0603FR-071KL', 5, 'RC0603FR-071KL', 'Thick film resistor 1k ohm +/-1% 100mW 0603', 'resistor', '0603', '1k', NULL, 'active');
INSERT OR IGNORE INTO components(id, component_key, manufacturer_id, mpn, description, component_type, package, value, voltage_rating, lifecycle_status) VALUES (26, 'YAGEO-RC0603FR-0710RL', 5, 'RC0603FR-0710RL', 'Thick film resistor 10 ohm +/-1% 100mW 0603', 'resistor', '0603', 10, NULL, 'active');
INSERT OR IGNORE INTO components(id, component_key, manufacturer_id, mpn, description, component_type, package, value, voltage_rating, lifecycle_status) VALUES (27, 'YAGEO-RC0603FR-07100RL', 5, 'RC0603FR-07100RL', 'Thick film resistor 100 ohm +/-1% 100mW 0603', 'resistor', '0603', 100, NULL, 'active');
INSERT OR IGNORE INTO components(id, component_key, manufacturer_id, mpn, description, component_type, package, value, voltage_rating, lifecycle_status) VALUES (28, 'YAGEO-RC0603JR-070RL', 5, 'RC0603JR-070RL', 'Thick film jumper 0 ohm +/-5% 100mW 0603', 'resistor', '0603', 0, NULL, 'active');

-- ---------- supplier parts ----------
INSERT OR IGNORE INTO supplier_parts(id, component_id, supplier, supplier_code, supplier_url, is_pseudo, note) VALUES (9, 12, 'LCSC', 'C167429', 'https://www.lcsc.com/product-detail/C167429.html', 0, 'EasyEDA system library lookup 2026-12-19; pseudo_code=false');
INSERT OR IGNORE INTO supplier_parts(id, component_id, supplier, supplier_code, supplier_url, is_pseudo, note) VALUES (10, 13, 'LCSC', 'C77042', 'https://www.lcsc.com/product-detail/C77042.html', 0, 'EasyEDA system library lookup 2026-12-19; pseudo_code=false');
INSERT OR IGNORE INTO supplier_parts(id, component_id, supplier, supplier_code, supplier_url, is_pseudo, note) VALUES (11, 14, 'LCSC', 'C342824', 'https://www.lcsc.com/product-detail/C342824.html', 0, 'EasyEDA system library lookup 2026-12-19; pseudo_code=false');
INSERT OR IGNORE INTO supplier_parts(id, component_id, supplier, supplier_code, supplier_url, is_pseudo, note) VALUES (12, 15, 'LCSC', 'C192094', 'https://www.lcsc.com/product-detail/C192094.html', 0, 'EasyEDA system library lookup 2026-12-19; pseudo_code=false');
INSERT OR IGNORE INTO supplier_parts(id, component_id, supplier, supplier_code, supplier_url, is_pseudo, note) VALUES (13, 16, 'LCSC', 'C19702', 'https://www.lcsc.com/product-detail/C19702.html', 0, 'EasyEDA system library lookup 2026-12-19; pseudo_code=false');
INSERT OR IGNORE INTO supplier_parts(id, component_id, supplier, supplier_code, supplier_url, is_pseudo, note) VALUES (14, 6, 'LCSC', 'C1591', 'https://www.lcsc.com/product-detail/C1591.html', 0, 'EasyEDA system library lookup 2026-12-19; pseudo_code=false');
INSERT OR IGNORE INTO supplier_parts(id, component_id, supplier, supplier_code, supplier_url, is_pseudo, note) VALUES (15, 18, 'LCSC', 'C105578', 'https://www.lcsc.com/product-detail/C105578.html', 0, 'EasyEDA system library lookup 2026-12-19; pseudo_code=false');
INSERT OR IGNORE INTO supplier_parts(id, component_id, supplier, supplier_code, supplier_url, is_pseudo, note) VALUES (16, 19, 'LCSC', 'C114610', 'https://www.lcsc.com/product-detail/C114610.html', 0, 'EasyEDA system library lookup 2026-12-19; pseudo_code=false');
INSERT OR IGNORE INTO supplier_parts(id, component_id, supplier, supplier_code, supplier_url, is_pseudo, note) VALUES (17, 20, 'LCSC', 'C105574', 'https://www.lcsc.com/product-detail/C105574.html', 0, 'EasyEDA system library lookup 2026-12-19; pseudo_code=false');
INSERT OR IGNORE INTO supplier_parts(id, component_id, supplier, supplier_code, supplier_url, is_pseudo, note) VALUES (18, 21, 'LCSC', 'C14675', 'https://www.lcsc.com/product-detail/C14675.html', 0, 'EasyEDA system library lookup 2026-12-19; pseudo_code=false');
INSERT OR IGNORE INTO supplier_parts(id, component_id, supplier, supplier_code, supplier_url, is_pseudo, note) VALUES (19, 22, 'LCSC', 'C137678', 'https://www.lcsc.com/product-detail/C137678.html', 0, 'EasyEDA system library lookup 2026-12-19; pseudo_code=false');
INSERT OR IGNORE INTO supplier_parts(id, component_id, supplier, supplier_code, supplier_url, is_pseudo, note) VALUES (20, 23, 'LCSC', 'C126358', 'https://www.lcsc.com/product-detail/C126358.html', 0, 'EasyEDA system library lookup 2026-12-19; pseudo_code=false');
INSERT OR IGNORE INTO supplier_parts(id, component_id, supplier, supplier_code, supplier_url, is_pseudo, note) VALUES (21, 24, 'LCSC', 'C105580', 'https://www.lcsc.com/product-detail/C105580.html', 0, 'EasyEDA system library lookup 2026-12-19; pseudo_code=false');
INSERT OR IGNORE INTO supplier_parts(id, component_id, supplier, supplier_code, supplier_url, is_pseudo, note) VALUES (22, 25, 'LCSC', 'C22548', 'https://www.lcsc.com/product-detail/C22548.html', 0, 'EasyEDA system library lookup 2026-12-19; pseudo_code=false');
INSERT OR IGNORE INTO supplier_parts(id, component_id, supplier, supplier_code, supplier_url, is_pseudo, note) VALUES (23, 26, 'LCSC', 'C109318', 'https://www.lcsc.com/product-detail/C109318.html', 0, 'EasyEDA system library lookup 2026-12-19; pseudo_code=false');
INSERT OR IGNORE INTO supplier_parts(id, component_id, supplier, supplier_code, supplier_url, is_pseudo, note) VALUES (24, 27, 'LCSC', 'C105588', 'https://www.lcsc.com/product-detail/C105588.html', 0, 'EasyEDA system library lookup 2026-12-19; pseudo_code=false');
INSERT OR IGNORE INTO supplier_parts(id, component_id, supplier, supplier_code, supplier_url, is_pseudo, note) VALUES (25, 28, 'LCSC', 'C95177', 'https://www.lcsc.com/product-detail/C95177.html', 0, 'EasyEDA system library lookup 2026-12-19; pseudo_code=false');
INSERT OR IGNORE INTO supplier_parts(id, component_id, supplier, supplier_code, supplier_url, is_pseudo, note) VALUES (27, 5, 'LCSC', 'C1691', 'https://www.lcsc.com/product-detail/C1691.html', 0, 'EasyEDA system library lookup 2026-12-19; pseudo_code=false');

-- ---------- BOM items ----------
INSERT OR IGNORE INTO bom_items(id, bom_revision_id, refdes, component_id, qty, value, package, role, tier, supplier_code, lifecycle, notes) VALUES (22, 1, 'R28', 18, 1, '1M', '0603', 'feedback_divider', 'A', 'C105578', 'active', 'TPS63020 FB upper R (TI SLVS916I R1)');
INSERT OR IGNORE INTO bom_items(id, bom_revision_id, refdes, component_id, qty, value, package, role, tier, supplier_code, lifecycle, notes) VALUES (23, 1, 'R29', 19, 1, '180k', '0603', 'feedback_divider', 'A', 'C114610', 'active', 'TPS63020 FB lower R (TI SLVS916I R2)');
INSERT OR IGNORE INTO bom_items(id, bom_revision_id, refdes, component_id, qty, value, package, role, tier, supplier_code, lifecycle, notes) VALUES (24, 1, 'C1', 15, 1, '10uF', '0603', 'buck_boost_cin', 'A', 'C192094', 'active', 'TPS63020 CIN; TI SLVS916I Table 4 C1 = 2 x 10uF 6.3V 0603 X5R');
INSERT OR IGNORE INTO bom_items(id, bom_revision_id, refdes, component_id, qty, value, package, role, tier, supplier_code, lifecycle, notes) VALUES (25, 1, 'C2', 15, 1, '10uF', '0603', 'buck_boost_cin', 'A', 'C192094', 'active', 'TPS63020 CIN; TI SLVS916I Table 4 C1 = 2 x 10uF 6.3V 0603 X5R');
INSERT OR IGNORE INTO bom_items(id, bom_revision_id, refdes, component_id, qty, value, package, role, tier, supplier_code, lifecycle, notes) VALUES (26, 1, 'C3', 12, 1, '22uF', '0603', 'buck_boost_cout', 'A', 'C167429', 'active', 'TPS63020 COUT; TI SLVS916I 8.2.2.3 "three times 22 uF"; 10V part chosen over 6.3V to limit DC-bias derating');
INSERT OR IGNORE INTO bom_items(id, bom_revision_id, refdes, component_id, qty, value, package, role, tier, supplier_code, lifecycle, notes) VALUES (27, 1, 'C4', 12, 1, '22uF', '0603', 'buck_boost_cout', 'A', 'C167429', 'active', 'TPS63020 COUT; TI SLVS916I 8.2.2.3 "three times 22 uF"; 10V part chosen over 6.3V to limit DC-bias derating');
INSERT OR IGNORE INTO bom_items(id, bom_revision_id, refdes, component_id, qty, value, package, role, tier, supplier_code, lifecycle, notes) VALUES (28, 1, 'C17', 12, 1, '22uF', '0603', 'buck_boost_cout', 'A', 'C167429', 'active', 'TPS63020 COUT; TI SLVS916I 8.2.2.3 "three times 22 uF"; 10V part chosen over 6.3V to limit DC-bias derating');
INSERT OR IGNORE INTO bom_items(id, bom_revision_id, refdes, component_id, qty, value, package, role, tier, supplier_code, lifecycle, notes) VALUES (29, 1, 'R5', 20, 1, '200k', '0603', 'battery_adc_divider', 'A', 'C105574', 'active', 'MAX17048 battery-ADC divider (D-150)');
INSERT OR IGNORE INTO bom_items(id, bom_revision_id, refdes, component_id, qty, value, package, role, tier, supplier_code, lifecycle, notes) VALUES (30, 1, 'R11', 21, 1, '100k', '0603', 'battery_adc_divider', 'A', 'C14675', 'active', 'MAX17048 battery-ADC divider (D-150)');
INSERT OR IGNORE INTO bom_items(id, bom_revision_id, refdes, component_id, qty, value, package, role, tier, supplier_code, lifecycle, notes) VALUES (31, 1, 'R7', 22, 1, '82k', '0603', 'charger_iset', 'A', 'C137678', 'active', 'ETA6098 charge current sense (ISET)');
INSERT OR IGNORE INTO bom_items(id, bom_revision_id, refdes, component_id, qty, value, package, role, tier, supplier_code, lifecycle, notes) VALUES (32, 1, 'R6', 23, 1, '3k', '0603', 'charger_iset', 'A', 'C126358', 'active', 'ETA6098 charge current sense (ISET)');

-- ---------- migration stamp ----------
INSERT OR IGNORE INTO schema_migrations(version) VALUES ('008_seed_passive_parts');

COMMIT;
