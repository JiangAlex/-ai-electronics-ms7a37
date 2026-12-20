-- =============================================================
-- 008_seed_passive_parts.sql
-- 0603 passive parts: real LCSC part numbers, verified against the
-- EasyEDA system library via tools/scripts/part_lookup.py
-- (2026-12-19, PM / orgarch-pm)
--
-- VERIFICATION METHOD (every row below was actually looked up):
--   DISPLAY=:0 XAUTHORITY=/home/alex_chiang/.Xauthority \
--     python3 tools/scripts/part_lookup.py lcsc <CODE>
--   DISPLAY=:0 XAUTHORITY=/home/alex_chiang/.Xauthority \
--     python3 tools/scripts/part_lookup.py search "<MPN>" 5
-- The DISPLAY/XAUTHORITY pair is required: without an X server the
-- EasyEDA CLI child crashes with "Missing X server or $DISPLAY" and
-- returns no JSON (verified 2026-12-19).
--
-- Every supplier_code below was confirmed with pseudo_code=false.
-- Community pseudo numbers (C99xxxxxxx) are NOT used.
--
-- ENGINEERING BASIS for the TPS63020 (U2) passive set:
--   TI SLVS916I (datasheet_ti_tps63020.pdf) Table 4, "Components for
--   Application Characteristic Curves for VOUT = 3.3 V":
--     C1  2 x 10 uF  6.3 V 0603 X5R   GRM188R60J106ME84D  (muRata)
--     C2  3 x 22 uF  6.3 V 0603 X5R   GRM188R60J226MEAOL  (muRata)
--   SLVS916I section 8.2.2.3: "The recommended nominal output capacitors
--   are three times 22 uF."
--   SLVS916I Table 1 footnote (2): "Capacitance tolerance and DC bias
--   voltage derating is anticipated. The effective capacitance can vary
--   by 20% and -50%."
--
--   => The 22 uF / 0603 parts are chosen at 10 V rating where the
--      library offers it (GRM188R61A226ME15L = C167429) so the DC-bias
--      derating at a 3.3 V rail is minimised. The 6.3 V parts
--      (GRM188R60J226MEA0D = C77042) remain the exact match for TI's
--      reference design and are kept as the fallback.
--
-- DECISION D-002 (owner, 2026-12-19): 0603 is the default package for
-- resistors, general capacitors AND power capacitors. Non-0603 needs an
-- explicit decision row with engineering evidence.
-- =============================================================

BEGIN;

-- ---------- 1. manufacturers ----------------------------------
-- TDK and muRata are referenced by the 0603 power capacitors and are
-- not yet in the table.
INSERT INTO manufacturers (name, url) VALUES
    ('TDK',         'https://www.tdk.com'),
    ('muRata',      'https://www.murata.com')
ON CONFLICT (name) DO NOTHING;

-- ---------- 2. components: 0603 capacitors ----------------------
-- component_key is stable and human readable: <MANUFACTURER>-<MPN>.

-- 22 uF / 0603 / X5R / 10 V  (primary choice for a 3.3 V rail)
INSERT INTO components
    (component_key, manufacturer_id, mpn, description, component_type,
     package, value, voltage_rating, lifecycle_status,
     supplier_part_code, mpn_confidence, source_tier)
SELECT 'MURATA-GRM188R61A226ME15L', m.id,
       'GRM188R61A226ME15L',
       'MLCC 22uF 10V X5R +/-20% 0603 (TI SLVS916I Table 4 equivalent)',
       'capacitor', '0603', '22uF', '10V', 'active',
       'C167429', 'confirmed', 'A'
FROM manufacturers m
WHERE m.name = 'muRata'
ON CONFLICT (component_key) DO UPDATE SET
    description     = EXCLUDED.description,
    package         = EXCLUDED.package,
    value           = EXCLUDED.value,
    voltage_rating  = EXCLUDED.voltage_rating,
    lifecycle_status= EXCLUDED.lifecycle_status,
    supplier_part_code = EXCLUDED.supplier_part_code,
    mpn_confidence  = EXCLUDED.mpn_confidence,
    source_tier     = EXCLUDED.source_tier;

-- 22 uF / 0603 / X5R / 6.3 V  (exact match to TI reference design)
INSERT INTO components
    (component_key, manufacturer_id, mpn, description, component_type,
     package, value, voltage_rating, lifecycle_status,
     supplier_part_code, mpn_confidence, source_tier)
SELECT 'MURATA-GRM188R60J226MEA0D', m.id,
       'GRM188R60J226MEA0D',
       'MLCC 22uF 6.3V X5R +/-20% 0603 (TI SLVS916I Table 4 C2 value)',
       'capacitor', '0603', '22uF', '6.3V', 'active',
       'C77042', 'confirmed', 'A'
FROM manufacturers m
WHERE m.name = 'muRata'
ON CONFLICT (component_key) DO UPDATE SET
    description     = EXCLUDED.description,
    package         = EXCLUDED.package,
    value           = EXCLUDED.value,
    voltage_rating  = EXCLUDED.voltage_rating,
    lifecycle_status= EXCLUDED.lifecycle_status,
    supplier_part_code = EXCLUDED.supplier_part_code,
    mpn_confidence  = EXCLUDED.mpn_confidence,
    source_tier     = EXCLUDED.source_tier;

-- 22 uF / 0603 / X5R / 10 V  (TDK alternate, second source)
INSERT INTO components
    (component_key, manufacturer_id, mpn, description, component_type,
     package, value, voltage_rating, lifecycle_status,
     supplier_part_code, mpn_confidence, source_tier)
SELECT 'TDK-C1608X5R1A226MT000E', m.id,
       'C1608X5R1A226MT000E',
       'MLCC 22uF 10V X5R +/-20% 0603',
       'capacitor', '0603', '22uF', '10V', 'active',
       'C342824', 'confirmed', 'A'
FROM manufacturers m
WHERE m.name = 'TDK'
ON CONFLICT (component_key) DO UPDATE SET
    description     = EXCLUDED.description,
    package         = EXCLUDED.package,
    value           = EXCLUDED.value,
    voltage_rating  = EXCLUDED.voltage_rating,
    lifecycle_status= EXCLUDED.lifecycle_status,
    supplier_part_code = EXCLUDED.supplier_part_code,
    mpn_confidence  = EXCLUDED.mpn_confidence,
    source_tier     = EXCLUDED.source_tier;

-- 10 uF / 0603 / X5R / 6.3 V  (TI reference design C1 value)
INSERT INTO components
    (component_key, manufacturer_id, mpn, description, component_type,
     package, value, voltage_rating, lifecycle_status,
     supplier_part_code, mpn_confidence, source_tier)
SELECT 'MURATA-GRM188R60J106ME84D', m.id,
       'GRM188R60J106ME84D',
       'MLCC 10uF 6.3V X5R +/-20% 0603 (TI SLVS916I Table 4 C1 value)',
       'capacitor', '0603', '10uF', '6.3V', 'active',
       'C192094', 'confirmed', 'A'
FROM manufacturers m
WHERE m.name = 'muRata'
ON CONFLICT (component_key) DO UPDATE SET
    description     = EXCLUDED.description,
    package         = EXCLUDED.package,
    value           = EXCLUDED.value,
    voltage_rating  = EXCLUDED.voltage_rating,
    lifecycle_status= EXCLUDED.lifecycle_status,
    supplier_part_code = EXCLUDED.supplier_part_code,
    mpn_confidence  = EXCLUDED.mpn_confidence,
    source_tier     = EXCLUDED.source_tier;

-- 10 uF / 0603 / X5R / 10 V  (Samsung alternate, second source)
INSERT INTO components
    (component_key, manufacturer_id, mpn, description, component_type,
     package, value, voltage_rating, lifecycle_status,
     supplier_part_code, mpn_confidence, source_tier)
SELECT 'SAMSUNG-CL10A106KP8NNNC', m.id,
       'CL10A106KP8NNNC',
       'MLCC 10uF 10V X5R +/-10% 0603',
       'capacitor', '0603', '10uF', '10V', 'active',
       'C19702', 'confirmed', 'A'
FROM manufacturers m
WHERE m.name = 'Samsung Electro-Mechanics'
ON CONFLICT (component_key) DO UPDATE SET
    description     = EXCLUDED.description,
    package         = EXCLUDED.package,
    value           = EXCLUDED.value,
    voltage_rating  = EXCLUDED.voltage_rating,
    lifecycle_status= EXCLUDED.lifecycle_status,
    supplier_part_code = EXCLUDED.supplier_part_code,
    mpn_confidence  = EXCLUDED.mpn_confidence,
    source_tier     = EXCLUDED.source_tier;

-- 100 nF / 0603 / X7R / 50 V (general decoupling)
INSERT INTO components
    (component_key, manufacturer_id, mpn, description, component_type,
     package, value, voltage_rating, lifecycle_status,
     supplier_part_code, mpn_confidence, source_tier)
SELECT 'SAMSUNG-CL10B104KB8NNNC', m.id,
       'CL10B104KB8NNNC',
       'MLCC 100nF 50V X7R +/-10% 0603',
       'capacitor', '0603', '100nF', '50V', 'active',
       'C1591', 'confirmed', 'A'
FROM manufacturers m
WHERE m.name = 'Samsung Electro-Mechanics'
ON CONFLICT (component_key) DO UPDATE SET
    description     = EXCLUDED.description,
    package         = EXCLUDED.package,
    value           = EXCLUDED.value,
    voltage_rating  = EXCLUDED.voltage_rating,
    lifecycle_status= EXCLUDED.lifecycle_status,
    supplier_part_code = EXCLUDED.supplier_part_code,
    mpn_confidence  = EXCLUDED.mpn_confidence,
    source_tier     = EXCLUDED.source_tier;

-- ---------- 3. components: 0603 resistors ----------------------
-- Yageo RC0603FR-07xxL: 1% tolerance, 100 ppm/C, 0603.
-- Values come from the TPS63020 feedback divider, the MAX17048
-- divider and the ETA6098 charge-current sense (see bom_items below).

INSERT INTO components
    (component_key, manufacturer_id, mpn, description, component_type,
     package, value, voltage_rating, lifecycle_status,
     supplier_part_code, mpn_confidence, source_tier)
SELECT v.component_key, m.id, v.mpn, v.description, 'resistor',
       '0603', v.value, NULL, 'active',
       v.supplier_part_code, 'confirmed', 'A'
FROM (VALUES
    ('YAGEO-RC0603FR-071ML',   'RC0603FR-071ML',   'Thick film resistor 1M ohm +/-1% 100mW 0603',   '1M',   'C105578'),
    ('YAGEO-RC0603FR-0718KL',  'RC0603FR-0718KL',  'Thick film resistor 18k ohm +/-1% 100mW 0603',  '18k',  'C114610'),
    ('YAGEO-RC0603FR-07200KL', 'RC0603FR-07200KL', 'Thick film resistor 200k ohm +/-1% 100mW 0603', '200k', 'C105574'),
    ('YAGEO-RC0603FR-07100KL', 'RC0603FR-07100KL', 'Thick film resistor 100k ohm +/-1% 100mW 0603', '100k', 'C14675'),
    ('YAGEO-RC0603FR-0782KL',  'RC0603FR-0782KL',  'Thick film resistor 82k ohm +/-1% 100mW 0603',  '82k',  'C137678'),
    ('YAGEO-RC0603FR-073KL',   'RC0603FR-073KL',   'Thick film resistor 3k ohm +/-1% 100mW 0603',   '3k',   'C126358'),
    ('YAGEO-RC0603FR-075K1L',  'RC0603FR-075K1L',  'Thick film resistor 5.1k ohm +/-1% 100mW 0603','5.1k', 'C105580'),
    ('YAGEO-RC0603FR-071KL',   'RC0603FR-071KL',   'Thick film resistor 1k ohm +/-1% 100mW 0603',   '1k',   'C22548'),
    ('YAGEO-RC0603FR-0710RL',  'RC0603FR-0710RL',  'Thick film resistor 10 ohm +/-1% 100mW 0603',  '10',   'C109318'),
    ('YAGEO-RC0603FR-07100RL', 'RC0603FR-07100RL', 'Thick film resistor 100 ohm +/-1% 100mW 0603', '100',  'C105588'),
    ('YAGEO-RC0603JR-070RL',   'RC0603JR-070RL',   'Thick film jumper 0 ohm +/-5% 100mW 0603',     '0',    'C95177')
) AS v(component_key, mpn, description, value, supplier_part_code)
CROSS JOIN manufacturers m
WHERE m.name = 'Yageo'
ON CONFLICT (component_key) DO UPDATE SET
    description     = EXCLUDED.description,
    package         = EXCLUDED.package,
    value           = EXCLUDED.value,
    lifecycle_status= EXCLUDED.lifecycle_status,
    supplier_part_code = EXCLUDED.supplier_part_code,
    mpn_confidence  = EXCLUDED.mpn_confidence,
    source_tier     = EXCLUDED.source_tier;

-- ---------- 4. supplier_parts ----------------------------------
INSERT INTO supplier_parts (component_id, supplier, supplier_code, supplier_url, is_pseudo, note)
SELECT c.id, 'LCSC', c.supplier_part_code,
       'https://www.lcsc.com/product-detail/' || c.supplier_part_code || '.html',
       false,
       'EasyEDA system library lookup 2026-12-19; pseudo_code=false'
FROM components c
WHERE c.component_key IN (
    'MURATA-GRM188R61A226ME15L', 'MURATA-GRM188R60J226MEA0D',
    'TDK-C1608X5R1A226MT000E', 'MURATA-GRM188R60J106ME84D',
    'SAMSUNG-CL10A106KP8NNNC', 'SAMSUNG-CL10B104KB8NNNC',
    'YAGEO-RC0603FR-071ML', 'YAGEO-RC0603FR-0718KL', 'YAGEO-RC0603FR-07200KL',
    'YAGEO-RC0603FR-07100KL', 'YAGEO-RC0603FR-0782KL', 'YAGEO-RC0603FR-073KL',
    'YAGEO-RC0603FR-075K1L', 'YAGEO-RC0603FR-071KL', 'YAGEO-RC0603FR-0710RL',
    'YAGEO-RC0603FR-07100RL', 'YAGEO-RC0603JR-070RL')
ON CONFLICT (component_id, supplier, supplier_code) DO UPDATE SET
    supplier_url = EXCLUDED.supplier_url,
    is_pseudo    = EXCLUDED.is_pseudo,
    note         = EXCLUDED.note;

-- ---------- 5. fix the three pre-existing passive rows ----------
-- These three were seeded from document reading with an assumed 0603
-- package and no supplier code. Real lookups show:
--   CL21A226MAQNNNE  -> 0805 (not 0603), C45783, 22uF 25V, Basic Part
--   CL10A106MQ8NNNC  -> 0603, C1691, 10uF 6.3V (the row said 16V)
--   CL10B104KB8NNNC  -> 0603, C1591, 100nF 50V
UPDATE components SET
    package           = '0805',
    value             = '22uF',
    voltage_rating    = '25V',
    description       = 'MLCC 22uF 25V X5R +/-20% 0805',
    lifecycle_status  = 'active',
    supplier_part_code= 'C45783',
    mpn_confidence    = 'confirmed',
    source_tier       = 'A'
WHERE component_key = 'SAMSUNG-CL21A226MAQNNNE';

UPDATE components SET
    package           = '0603',
    value             = '10uF',
    voltage_rating    = '6.3V',
    description       = 'MLCC 10uF 6.3V X5R +/-20% 0603',
    lifecycle_status  = 'active',
    supplier_part_code= 'C1691',
    mpn_confidence    = 'confirmed',
    source_tier       = 'A'
WHERE component_key = 'SAMSUNG-CL10A106MQ8NNNC';

UPDATE components SET
    package           = '0603',
    value             = '100nF',
    voltage_rating    = '50V',
    description       = 'MLCC 100nF 50V X7R +/-10% 0603',
    lifecycle_status  = 'active',
    supplier_part_code= 'C1591',
    mpn_confidence    = 'confirmed',
    source_tier       = 'A'
WHERE component_key = 'SAMSUNG-CL10B104KB8NNNC';

INSERT INTO supplier_parts (component_id, supplier, supplier_code, supplier_url, is_pseudo, note)
SELECT c.id, 'LCSC', c.supplier_part_code,
       'https://www.lcsc.com/product-detail/' || c.supplier_part_code || '.html',
       false,
       'EasyEDA system library lookup 2026-12-19; pseudo_code=false'
FROM components c
WHERE c.component_key IN ('SAMSUNG-CL21A226MAQNNNE','SAMSUNG-CL10A106MQ8NNNC','SAMSUNG-CL10B104KB8NNNC')
ON CONFLICT (component_id, supplier, supplier_code) DO NOTHING;

-- ---------- 6. correct the TPS63020 package ----------------------
-- part_lookup on C15483 returns TPS63020DSJR / VSON-14-EP (3x4 mm).
-- The seeded row said VSON-10, which is wrong.
UPDATE components SET
    package         = 'VSON-14-EP 3x4',
    description     = 'Buck-boost converter 1.8-5.5V in, 3A, VSON-14-EP (TPS63020DSJR)'
WHERE component_key = 'TI-TPS63020';

-- ---------- 7. link the passive BOM rows -----------------------
-- The existing bom_items rows for the passive groups carry no
-- component_id and no supplier_code. Attach them to the verified
-- components so the BOM is machine-readable.
-- The group rows mix several values, so replace them with one row per
-- refdes carrying its own verified part. The DELETE only removes the
-- old group rows; the per-refdes rows are upserted so that re-running
-- this migration is idempotent (uq_bom_items_logical is on
-- (bom_revision_id, refdes, COALESCE(supplier_code,''))).
DELETE FROM bom_items WHERE refdes IN ('R28/R29','C1/C2','C3/C4/C17','R5/R11','R7/R6');

-- R28 = 1M, R29 = 180k  (TPS63020 feedback divider)
INSERT INTO bom_items (bom_revision_id, refdes, component_id, qty, value, package, role, tier, supplier_code, lifecycle, notes)
SELECT 1, v.refdes, c.id, 1, v.value, '0603', v.role, 'A', c.supplier_part_code, 'active', v.note
FROM (VALUES
    ('R28', 'YAGEO-RC0603FR-071ML',  '1M',   'feedback_divider', 'TPS63020 FB upper R (TI SLVS916I R1)'),
    ('R29', 'YAGEO-RC0603FR-0718KL', '180k', 'feedback_divider', 'TPS63020 FB lower R (TI SLVS916I R2)')
) AS v(refdes, ck, value, role, note)
JOIN components c ON c.component_key = v.ck
ON CONFLICT (bom_revision_id, refdes, COALESCE(supplier_code, '')) DO UPDATE SET
    component_id = EXCLUDED.component_id,
    qty          = EXCLUDED.qty,
    value        = EXCLUDED.value,
    package      = EXCLUDED.package,
    role         = EXCLUDED.role,
    tier         = EXCLUDED.tier,
    lifecycle    = EXCLUDED.lifecycle,
    notes        = EXCLUDED.notes;

-- C1/C2 = 10uF 0603 (TPS63020 input capacitor, TI SLVS916I 2 x 10uF 6.3V 0603 X5R)
INSERT INTO bom_items (bom_revision_id, refdes, component_id, qty, value, package, role, tier, supplier_code, lifecycle, notes)
SELECT 1, v.refdes, c.id, 1, '10uF', '0603', 'buck_boost_cin', 'A', c.supplier_part_code, 'active',
       'TPS63020 CIN; TI SLVS916I Table 4 C1 = 2 x 10uF 6.3V 0603 X5R'
FROM (VALUES ('C1'), ('C2')) AS v(refdes)
JOIN components c ON c.component_key = 'MURATA-GRM188R60J106ME84D'
ON CONFLICT (bom_revision_id, refdes, COALESCE(supplier_code, '')) DO UPDATE SET
    component_id = EXCLUDED.component_id,
    qty          = EXCLUDED.qty,
    value        = EXCLUDED.value,
    package      = EXCLUDED.package,
    role         = EXCLUDED.role,
    tier         = EXCLUDED.tier,
    lifecycle    = EXCLUDED.lifecycle,
    notes        = EXCLUDED.notes;

-- C3/C4/C17 = 22uF 0603 (TPS63020 output capacitor, TI SLVS916I 3 x 22uF 0603 X5R)
INSERT INTO bom_items (bom_revision_id, refdes, component_id, qty, value, package, role, tier, supplier_code, lifecycle, notes)
SELECT 1, v.refdes, c.id, 1, '22uF', '0603', 'buck_boost_cout', 'A', c.supplier_part_code, 'active',
       'TPS63020 COUT; TI SLVS916I 8.2.2.3 "three times 22 uF"; 10V part chosen over 6.3V to limit DC-bias derating'
FROM (VALUES ('C3'), ('C4'), ('C17')) AS v(refdes)
JOIN components c ON c.component_key = 'MURATA-GRM188R61A226ME15L'
ON CONFLICT (bom_revision_id, refdes, COALESCE(supplier_code, '')) DO UPDATE SET
    component_id = EXCLUDED.component_id,
    qty          = EXCLUDED.qty,
    value        = EXCLUDED.value,
    package      = EXCLUDED.package,
    role         = EXCLUDED.role,
    tier         = EXCLUDED.tier,
    lifecycle    = EXCLUDED.lifecycle,
    notes        = EXCLUDED.notes;

-- R5/R11 = 200k / 100k 1% (MAX17048 battery ADC divider)
INSERT INTO bom_items (bom_revision_id, refdes, component_id, qty, value, package, role, tier, supplier_code, lifecycle, notes)
SELECT 1, v.refdes, c.id, 1, v.value, '0603', 'battery_adc_divider', 'A', c.supplier_part_code, 'active',
       'MAX17048 battery-ADC divider (D-150)'
FROM (VALUES
    ('R5',  'YAGEO-RC0603FR-07200KL', '200k'),
    ('R11', 'YAGEO-RC0603FR-07100KL', '100k')
) AS v(refdes, ck, value)
JOIN components c ON c.component_key = v.ck
ON CONFLICT (bom_revision_id, refdes, COALESCE(supplier_code, '')) DO UPDATE SET
    component_id = EXCLUDED.component_id,
    qty          = EXCLUDED.qty,
    value        = EXCLUDED.value,
    package      = EXCLUDED.package,
    role         = EXCLUDED.role,
    tier         = EXCLUDED.tier,
    lifecycle    = EXCLUDED.lifecycle,
    notes        = EXCLUDED.notes;

-- R7/R6 = 82k / 3k 1% (ETA6098 charge-current sense)
INSERT INTO bom_items (bom_revision_id, refdes, component_id, qty, value, package, role, tier, supplier_code, lifecycle, notes)
SELECT 1, v.refdes, c.id, 1, v.value, '0603', 'charger_iset', 'A', c.supplier_part_code, 'active',
       'ETA6098 charge current sense (ISET)'
FROM (VALUES
    ('R7', 'YAGEO-RC0603FR-0782KL', '82k'),
    ('R6', 'YAGEO-RC0603FR-073KL',  '3k')
) AS v(refdes, ck, value)
JOIN components c ON c.component_key = v.ck
ON CONFLICT (bom_revision_id, refdes, COALESCE(supplier_code, '')) DO UPDATE SET
    component_id = EXCLUDED.component_id,
    qty          = EXCLUDED.qty,
    value        = EXCLUDED.value,
    package      = EXCLUDED.package,
    role         = EXCLUDED.role,
    tier         = EXCLUDED.tier,
    lifecycle    = EXCLUDED.lifecycle,
    notes        = EXCLUDED.notes;

-- ---------- 8. sequences ----------------------------------------
SELECT setval(pg_get_serial_sequence('manufacturers','id'),
              (SELECT COALESCE(MAX(id),1) FROM manufacturers), true);
SELECT setval(pg_get_serial_sequence('components','id'),
              (SELECT COALESCE(MAX(id),1) FROM components), true);
SELECT setval(pg_get_serial_sequence('supplier_parts','id'),
              (SELECT COALESCE(MAX(id),1) FROM supplier_parts), true);
SELECT setval(pg_get_serial_sequence('bom_items','id'),
              (SELECT COALESCE(MAX(id),1) FROM bom_items), true);

-- ---------- 9. record the migration ----------------------------
INSERT INTO schema_migrations (version) VALUES ('008_seed_passive_parts')
ON CONFLICT (version) DO NOTHING;

COMMIT;
