-- =============================================================
-- 002_seed_reference.sql
-- Reference seed: real parts already decided for esp32s3-barcode-scanner
-- plus one reusable module (ESP32-S3 core power block).
-- Idempotent (INSERT OR IGNORE / upsert by natural key).
-- 2026-12-19 / PM (orgarch-pm)
-- =============================================================

-- ---------- manufacturers ----------
INSERT OR IGNORE INTO manufacturers(name, url) VALUES
 ('Espressif','https://www.espressif.com'),
 ('Analog Devices / Maxim','https://www.analog.com'),
 ('Texas Instruments','https://www.ti.com'),
 ('Samsung Electro-Mechanics','https://www.samsungsem.com'),
 ('Yageo','https://www.yageo.com'),
 ('LCSC','https://www.lcsc.com');

-- ---------- components ----------
INSERT OR IGNORE INTO components
 (component_key, manufacturer_id, mpn, description, component_type, package, value, voltage_rating, lifecycle_status)
SELECT 'ESPRESSIF-ESP32-S3-WROOM-1-N16R8', id,
 'ESP32-S3-WROOM-1-N16R8',
 'Wi-Fi + BLE 5 module, ESP32-S3, 16MB flash / 8MB Octal PSRAM',
 'module','SMD-76P','-','3.3','active'
FROM manufacturers WHERE name='Espressif';

INSERT OR IGNORE INTO components
 (component_key, manufacturer_id, mpn, description, component_type, package, value, voltage_rating)
SELECT 'MAXIM-MAX17048', id,
 'MAX17048',
 '1S Li-ion battery fuel gauge, I2C',
 'ic','TQFN-12','-','3.6'
FROM manufacturers WHERE name='Analog Devices / Maxim';

INSERT OR IGNORE INTO components
 (component_key, manufacturer_id, mpn, description, component_type, package, value, voltage_rating)
SELECT 'TI-TPS63020', id,
 'TPS63020',
 'Buck-boost converter, 1.8-5.5V in, 3.3V/2A out, fixed',
 'ic','VSON-10','-','5.5'
FROM manufacturers WHERE name='Texas Instruments';

INSERT OR IGNORE INTO components
 (component_key, manufacturer_id, mpn, description, component_type, package, value, voltage_rating)
SELECT 'SAMSUNG-CL21A226MAQNNNE', id,
 'CL21A226MAQNNNE',
 'MLCC 22uF 25V X5R 0603',
 'capacitor','0603','22uF','25V'
FROM manufacturers WHERE name='Samsung Electro-Mechanics';

INSERT OR IGNORE INTO components
 (component_key, manufacturer_id, mpn, description, component_type, package, value, voltage_rating)
SELECT 'SAMSUNG-CL10A106MQ8NNNC', id,
 'CL10A106MQ8NNNC',
 'MLCC 10uF 16V X5R 0603',
 'capacitor','0603','10uF','16V'
FROM manufacturers WHERE name='Samsung Electro-Mechanics';

INSERT OR IGNORE INTO components
 (component_key, manufacturer_id, mpn, description, component_type, package, value, voltage_rating)
SELECT 'SAMSUNG-CL10B104KB8NNNC', id,
 'CL10B104KB8NNNC',
 'MLCC 100nF 50V X7R 0603',
 'capacitor','0603','100nF','50V'
FROM manufacturers WHERE name='Samsung Electro-Mechanics';

-- ---------- projects ----------
INSERT OR IGNORE INTO projects(project_key, name, root_path)
VALUES ('esp32s3-barcode-scanner','ESP32-S3 Barcode Scanner','projects/esp32s3-barcode-scanner');

-- ---------- documents (global datasheet library) ----------
INSERT OR IGNORE INTO documents
 (doc_key, kind, file_ext, file_path, file_name, mfr, part_number, version_label, notes)
VALUES
 ('datasheet_espressif_esp32-s3-wroom-1_n16r8_v1.4','datasheet','pdf',
  'shared/reference/datasheets/datasheet_espressif_esp32-s3-wroom-1_n16r8_v1.4.pdf',
  'datasheet_espressif_esp32-s3-wroom-1_n16r8_v1.4.pdf',
  'Espressif','ESP32-S3-WROOM-1-N16R8','v1.4',
  'Module datasheet; 16MB flash / 8MB Octal PSRAM variant'),
 ('datasheet_analog-devices_max17048_slvs','datasheet','pdf',
  'shared/reference/datasheets/datasheet_analog-devices_max17048_slvs.pdf',
  'datasheet_analog-devices_max17048_slvs.pdf',
  'Analog Devices / Maxim','MAX17048','SLVS873',
  'Battery fuel gauge; true pinout VDD/CTG/CELL/GND/ALRT/QSTRT/SCL/SDA + EP'),
 ('datasheet_ti_tps63020_slvs916i','datasheet','pdf',
  'shared/reference/datasheets/datasheet_ti_tps63020_slvs916i.pdf',
  'datasheet_ti_tps63020_slvs916i.pdf',
  'Texas Instruments','TPS63020','SLVS916I',
  'Buck-boost; output cap sizing per SLVS916I 8.2.2.3'),
 ('datasheet_samsung_cl21a226maqnnne_r01','datasheet','pdf',
  'shared/reference/datasheets/datasheet_samsung_cl21a226maqnnne_r01.pdf',
  'datasheet_samsung_cl21a226maqnnne_r01.pdf',
  'Samsung Electro-Mechanics','CL21A226MAQNNNE','R01',
  '22uF 25V X5R 0603 MLCC; DC-bias derating per Product Manual 2-7.1');

-- ---------- datasheet <-> component links ----------
INSERT OR IGNORE INTO datasheets(document_id, component_id, doc_version_label)
SELECT d.id, c.id, d.version_label
FROM documents d, components c
WHERE d.part_number = c.mpn
  AND d.mfr = (SELECT name FROM manufacturers WHERE id = c.manufacturer_id);

-- ---------- reusable module: ESP32-S3 core power block ----------
INSERT OR IGNORE INTO modules(module_key, name, revision, description, status, owner_role, source_path)
VALUES ('power.esp32s3_core','ESP32-S3 Core Power Block','v0.1',
 'WROOM-1 supply rails: 3V3 buck-boost + bulk/decoupling per 0603 policy',
 'draft','electronics',NULL);

INSERT OR IGNORE INTO module_ports(module_id, port_name, direction, net_type, description)
SELECT m.id,'VIN','in','pwr','Main input (BAT or USB 5V)'
FROM modules m WHERE m.module_key='power.esp32s3_core';

INSERT OR IGNORE INTO module_ports(module_id, port_name, direction, net_type, description)
SELECT m.id,'SYS_3V3','out','pwr','System 3.3V rail to module'
FROM modules m WHERE m.module_key='power.esp32s3_core';

INSERT OR IGNORE INTO module_ports(module_id, port_name, direction, net_type, description)
SELECT m.id,'GND','bidir','gnd','Ground'
FROM modules m WHERE m.module_key='power.esp32s3_core';

INSERT OR IGNORE INTO module_components(module_id, component_id, refdes, quantity, role, value)
SELECT m.id, c.id, 'C1', 1, 'bulk', '22uF'
FROM modules m, components c
WHERE m.module_key='power.esp32s3_core'
  AND c.component_key='SAMSUNG-CL21A226MAQNNNE';

INSERT OR IGNORE INTO module_components(module_id, component_id, refdes, quantity, role, value)
SELECT m.id, c.id, 'C2', 1, 'decoupling', '100nF'
FROM modules m, components c
WHERE m.module_key='power.esp32s3_core'
  AND c.component_key='SAMSUNG-CL10B104KB8NNNC';

-- ---------- project instantiates the module ----------
INSERT OR IGNORE INTO project_modules(project_id, module_id, instance_name, module_revision)
SELECT p.id, m.id, 'U1', 'v0.1'
FROM projects p, modules m
WHERE p.project_key='esp32s3-barcode-scanner'
  AND m.module_key='power.esp32s3_core';
