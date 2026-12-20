-- =============================================================
-- 010_seed_global_datasheet_library.sql
-- Register the 32 files of the global shared datasheet library in
-- PostgreSQL (documents + datasheets), with real SHA-256 and sizes.
--
-- (2026-12-20, PM / orgarch-pm)
--
-- CONTEXT
--   D-004: datasheets are a global shared resource, not project-owned.
--   D-003: fixed storage location, naming convention and index fields.
--   Shared library: shared/reference/datasheets/  (32 files)
--   Index        : shared/reference/indexes/datasheets_index.md
--   Migration report:
--     projects/esp32s3-barcode-scanner/logs/verify/qa/ds_migration_report.md
--
-- EVERY row below was measured with sha256sum / stat on the real file.
-- The 4 pre-existing documents rows pointed at file names that do not
-- exist on disk and had no sha256/size; they are repointed here at the
-- real files and completed.
--
-- Idempotent: re-running keeps row counts unchanged.
-- =============================================================

BEGIN;

-- ---------- 1. documents: the 18 PDFs -----------------------------
-- doc_key convention: <kind>_<mfr>_<part>_<version>
INSERT INTO documents
    (doc_key, kind, file_ext, file_path, file_name, mfr, part_number,
     version_label, source_url, sha256, size_bytes, fetched_on, is_current, notes)
VALUES
-- Espressif
('datasheet_espressif_esp32-s3-series_v2.2', 'datasheet', 'pdf',
 'shared/reference/datasheets/datasheet_espressif_esp32-s3-series_v2.2.pdf',
 'datasheet_espressif_esp32-s3-series_v2.2.pdf', 'Espressif', 'ESP32-S3',
 'v2.2', 'https://www.espressif.com/sites/default/files/documentation/esp32-s3_datasheet_en.pdf',
 '2d5a7cb7fd559d8d972bd88db32669c0196d23f22d7afaafb0f63d099b589a3f', 1098115,
 '2026-12-20', true,
 'ESP32-S3 series datasheet; Flash/PSRAM variants and GPIO restrictions'),

('datasheet_espressif_esp32-s3-wroom-1_wroom-1u', 'datasheet', 'pdf',
 'shared/reference/datasheets/datasheet_espressif_esp32-s3-wroom-1_wroom-1u.pdf',
 'datasheet_espressif_esp32-s3-wroom-1_wroom-1u.pdf', 'Espressif', 'ESP32-S3-WROOM-1',
 'WROOM-1U', 'https://www.espressif.com/sites/default/files/documentation/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf',
 '27d71971da07c280c6068d08c74720d1a25b8f20cf8494dc1765bdd28d40d435', 1280501,
 '2026-12-20', true,
 'WROOM-1 / WROOM-1U module datasheet; pinout, dimensions, antenna'),

('hardware_guideline_espressif_esp32-s3_hw_guidelines', 'hardware_guideline', 'pdf',
 'shared/reference/datasheets/hardware_guideline_espressif_esp32-s3_hw_guidelines.pdf',
 'hardware_guideline_espressif_esp32-s3_hw_guidelines.pdf', 'Espressif', 'ESP32-S3',
 'HW Guidelines', 'https://www.espressif.com/sites/default/files/documentation/esp32-s3_hardware_guidelines_en.pdf',
 'f2d24a58733307bab0f4b751ee1bfed6c936d2fb9491f9cb9adf6f6c2d57a26d', 1564660,
 '2026-12-20', true,
 'Strapping pins, keep-out, power and antenna placement rules'),

-- Power
('datasheet_ti_tps63020_slvs916i', 'datasheet', 'pdf',
 'shared/reference/datasheets/datasheet_ti_tps63020.pdf',
 'datasheet_ti_tps63020.pdf', 'Texas Instruments', 'TPS63020', 'SLVS916I',
 '未追溯（RD 抓取，原始 URL 未記錄）',
 'd117773bb7370fd79377bc70ce987eec3469ea5979547a09df52fca5f95b2e69', 1855244,
 '2026-12-20', true,
 'Buck-boost converter; sec 8.2.2.3 "three times 22 uF" output cap, Table 1/4 CIN/COUT sets, DC-bias derating note'),

('datasheet_eta_eta6098', 'datasheet', 'pdf',
 'shared/reference/datasheets/datasheet_eta_eta6098.pdf',
 'datasheet_eta_eta6098.pdf', 'ETA (Everest Semiconductor)', 'ETA6098', NULL,
 '未追溯（RD 抓取，原始 URL 未記錄）',
 '27c352eeefd302bb7b2624af2e95e37e218701f6ef6282fc13081e21583db928', 547932,
 '2026-12-20', true,
 'Power management / charger IC; ISET resistor setting, charge path'),

-- Battery gauge
('datasheet_analog-devices_max17048_slvs873', 'datasheet', 'pdf',
 'shared/reference/datasheets/datasheet_analog-devices_max17048.pdf',
 'datasheet_analog-devices_max17048.pdf', 'Analog Devices / Maxim', 'MAX17048', 'SLVS873',
 '未追溯（RD 抓取，原始 URL 未記錄）',
 '70dc8eef0e012276dcdc58b6dce64af08258304bcf865ceace64e856b8029330', 1109267,
 '2026-12-20', true,
 'Battery fuel gauge; true pinout VDD/CTG/CELL/GND/ALRT/QSTRT/SCL/SDA + EP->GND'),

-- Passives
('datasheet_murata_c02e21_mlcc-general', 'datasheet', 'pdf',
 'shared/reference/datasheets/datasheet_murata_c02e21_mlcc-general.pdf',
 'datasheet_murata_c02e21_mlcc-general.pdf', 'Murata', 'C02E21', NULL,
 '未追溯（RD 抓取，原始 URL 未記錄）',
 '9a8a89cd730ba1b1b678b51bad5ab28083f45ed6a8d1ee61fcf7180834feebb5', 10764016,
 '2026-12-20', true,
 '0603 MLCC general catalogue; value/voltage codes and DC-bias curves (used for 22 uF 0603 sourcing)'),

('datasheet_samsung_cl10a226mp8nrnc', 'datasheet', 'pdf',
 'shared/reference/datasheets/datasheet_samsung_cl10a226mp8nrnc.pdf',
 'datasheet_samsung_cl10a226mp8nrnc.pdf', 'Samsung Electro-Mechanics', 'CL10A226MP8NRNC', NULL,
 '未追溯（RD 抓取，原始 URL 未記錄）',
 '840495d4eebfaceda78a267b615b2082840e8fcd6dc67df297899a2634440fde', 1410564,
 '2026-12-20', true,
 '0603 22 uF 10 V X5R reference sheet; MPN derived from the document, NOT a part_lookup result'),

('datasheet_samsung_mlcc_product_manual_2014', 'datasheet', 'pdf',
 'shared/reference/datasheets/datasheet_samsung_mlcc_product_manual_2014.pdf',
 'datasheet_samsung_mlcc_product_manual_2014.pdf', 'Samsung Electro-Mechanics', 'MLCC Product Manual', '2014',
 '未追溯（RD 抓取，原始 URL 未記錄）',
 '96baebe4bd0ce363e87be28b5b003f511f1502e084a6fc4f02333ded56c808f6', 7856403,
 '2026-12-20', true,
 '0603/0805 MLCC code tables and sec 2-7.1 DC-bias curves (used for the D-002 0603 power capacitor check)'),

-- Interface / protection
('datasheet_ti_tpd2e2u06_rev-c', 'datasheet', 'pdf',
 'shared/reference/datasheets/datasheet_ti_tpd2e2u06_rev-c.pdf',
 'datasheet_ti_tpd2e2u06_rev-c.pdf', 'Texas Instruments', 'TPD2E2U06', 'Rev. C',
 '未追溯（RD 抓取，原始 URL 未記錄）',
 'a133b86ea3d3c3d34667339b92d3b5e98d541d10e9775d63e7cdfa153794f4ed', 785929,
 '2026-12-20', true,
 'USB-C ESD protection; pinout and connection'),

('datasheet_tx_sn74lvc2t45', 'datasheet', 'pdf',
 'shared/reference/datasheets/datasheet_tx_sn74lvc2t45.pdf',
 'datasheet_tx_sn74lvc2t45.pdf', 'Texas Instruments', 'SN74LVC2T45', NULL,
 '未追溯（RD 抓取，原始 URL 未記錄）',
 'e8f75e820b0976633b5a740c4ea8e4565bab7b42986a05f2812b0e5a0644acd6', 1708969,
 '2026-12-20', true,
 'Dual-bit transceiver for I2C/UART level shifting; direction control pin'),

-- Inductor
('datasheet_coilcraft_xfl4020', 'datasheet', 'pdf',
 'shared/reference/datasheets/datasheet_coilcraft_xfl4020.pdf',
 'datasheet_coilcraft_xfl4020.pdf', 'Coilcraft', 'XFL4020', NULL,
 '未追溯（RD 抓取，原始 URL 未記錄）',
 '6dca915ac1daa47210f7708a7540221ffef4f34a88a8621c94bd50cdf48647e6', 232753,
 '2026-12-20', true,
 'L3 1.5 uH power inductor; rated current, DCR, 4x4x2 mm package'),

-- Touch
('datasheet_goodix_gt911', 'datasheet', 'pdf',
 'shared/reference/datasheets/datasheet_goodix_gt911.pdf',
 'datasheet_goodix_gt911.pdf', 'Goodix', 'GT911', NULL,
 '未追溯（RD 抓取，原始 URL 未記錄）',
 '227d240eb4344a643237ffcbff0da08d4765dd75f6d335382c283a77fc26c8ab', 1634301,
 '2026-12-20', true,
 'Capacitive touch controller; I2C address, INT pin, reset timing'),

-- Connector
('datasheet_lckelec_lck-tf-110hxxxx09-wlg', 'datasheet', 'pdf',
 'shared/reference/datasheets/datasheet_lckelec_lck-tf-110hxxxx09-wlg.pdf',
 'datasheet_lckelec_lck-tf-110hxxxx09-wlg.pdf', 'LCKELEC', 'TF-110', NULL,
 '未追溯（RD 抓取，原始 URL 未記錄）',
 'f476018872faebbbb04263808e1b6187022eef03b0a8523c6e00ef15ca06fc67', 168514,
 '2026-12-20', true,
 'J_SD microSD socket; pin definition, CD pin present/absent, board height 2.3 mm'),

-- Modules / mechanical
('integration_manual_quectel_ql3301l_r1', 'integration_manual', 'pdf',
 'shared/reference/datasheets/integration_manual_quectel_ql3301l_r1.pdf',
 'integration_manual_quectel_ql3301l_r1.pdf', 'Quectel', 'QL3301L', 'R1',
 '未追溯（RD 抓取，原始 URL 未記錄）',
 '9a3a1e6500ee53fc5613d3af245d16f72c0e4c109141078d84caa2dba09cb4be', 2251392,
 '2026-12-20', true,
 '4G module integration manual; antenna, SIM, power sequencing, RF layout'),

('datasheet_waveshare_esp32-s3-touch-lcd-2.8', 'datasheet', 'pdf',
 'shared/reference/datasheets/datasheet_waveshare_esp32-s3-touch-lcd-2.8.pdf',
 'datasheet_waveshare_esp32-s3-touch-lcd-2.8.pdf', 'Waveshare', 'ESP32-S3-Touch-LCD-2.8', NULL,
 'https://web.archive.org/web/20260712090102/https://files.waveshare.com/wiki/ESP32-S3-Touch-LCD-2.8/ESP32-S3-Touch-LCD-2.8.pdf',
 'ff9b842b8254e4045c2824f449e0c259f76c3b8658d3ec359f288e458a833c88', 836845,
 '2026-12-20', true,
 'Reference board schematic and LCD interface (Z3_Panel section reference)'),

('mechanical_drawing_waveshare_esp32-s3-touch-lcd-2.8_structure', 'mechanical_drawing', 'pdf',
 'shared/reference/datasheets/mechanical_drawing_waveshare_esp32-s3-touch-lcd-2.8_structure.pdf',
 'mechanical_drawing_waveshare_esp32-s3-touch-lcd-2.8_structure.pdf', 'Waveshare', 'ESP32-S3-Touch-LCD-2.8', NULL,
 'https://web.archive.org/web/20260712090102/https://files.waveshare.com/wiki/ESP32-S3-Touch-LCD-2.8/ESP32-S3-Touch-LCD-2.8%202D.pdf',
 '15195530aced221846fb3a1e2eaeff3542c899d1bf5d8fad083e5aeecedc4c62', 196570,
 '2026-12-20', true,
 'Reference board 2D outline; vector-only PDF, no text layer'),

('mechanical_drawing_l5_fpc_20pin_0.5mm', 'mechanical_drawing', 'pdf',
 'shared/reference/datasheets/mechanical_drawing_l5_fpc_20pin_0.5mm.pdf',
 'mechanical_drawing_l5_fpc_20pin_0.5mm.pdf', NULL, 'L5 FPC 20-pin 0.5mm', NULL,
 '未追溯（RD 抓取，原始 URL 未記錄）',
 'aa3c7b4dde3a5627464307e6ba4c6704f6b757c8e11014319e339ec5afdfd891', 335725,
 '2026-12-20', true,
 'L5 20-pin 0.5 mm FPC connector drawing (J_QL / J_SD placement)')
ON CONFLICT (doc_key) DO UPDATE SET
    kind           = EXCLUDED.kind,
    file_ext       = EXCLUDED.file_ext,
    file_path      = EXCLUDED.file_path,
    file_name      = EXCLUDED.file_name,
    mfr            = EXCLUDED.mfr,
    part_number    = EXCLUDED.part_number,
    version_label  = EXCLUDED.version_label,
    source_url     = EXCLUDED.source_url,
    sha256         = EXCLUDED.sha256,
    size_bytes     = EXCLUDED.size_bytes,
    fetched_on     = EXCLUDED.fetched_on,
    is_current     = EXCLUDED.is_current,
    notes          = EXCLUDED.notes;

-- ---------- 2. documents: the 14 text layers -----------------------
-- Stored as kind='text_layer' so the text versions are addressable
-- without pretending they are separate documents.
INSERT INTO documents
    (doc_key, kind, file_ext, file_path, file_name, mfr, part_number,
     version_label, source_url, sha256, size_bytes, fetched_on, is_current, notes)
VALUES
('text_datasheet_analog-devices_max17048', 'text_layer', 'txt',
 'shared/reference/datasheets/datasheet_analog-devices_max17048.txt',
 'datasheet_analog-devices_max17048.txt', 'Analog Devices / Maxim', 'MAX17048', 'SLVS873',
 '未追溯（RD 抓取，原始 URL 未記錄）',
 'da112a1c8a89b7439f00486515effa530277334de9d16f14fd973361cb276ed1', 100830,
 '2026-12-20', true, 'Text layer of the MAX17048 datasheet; grep-friendly'),

('text_datasheet_coilcraft_xfl4020', 'text_layer', 'txt',
 'shared/reference/datasheets/datasheet_coilcraft_xfl4020.txt',
 'datasheet_coilcraft_xfl4020.txt', 'Coilcraft', 'XFL4020', NULL,
 '未追溯（RD 抓取，原始 URL 未記錄）',
 'e6a26f3de80278666cdd3150dc4d349c433c583e4186f1b9dff5291af22eae72', 18535,
 '2026-12-20', true, 'Text layer of the XFL4020 datasheet'),

('text_datasheet_eta_eta6098', 'text_layer', 'txt',
 'shared/reference/datasheets/datasheet_eta_eta6098.txt',
 'datasheet_eta_eta6098.txt', 'ETA (Everest Semiconductor)', 'ETA6098', NULL,
 '未追溯（RD 抓取，原始 URL 未記錄）',
 '51327586e1556cc5ac7f367e46804301486d36046cf3b9fe9f832af6d0a50ae6', 22442,
 '2026-12-20', true, 'Text layer of the ETA6098 datasheet'),

('text_datasheet_goodix_gt911', 'text_layer', 'txt',
 'shared/reference/datasheets/datasheet_goodix_gt911.txt',
 'datasheet_goodix_gt911.txt', 'Goodix', 'GT911', NULL,
 '未追溯（RD 抓取，原始 URL 未記錄）',
 '1aa19639db44295c78c573614b7fc6997cf27114b9812d63b05d58b5d0a20d3f', 91185,
 '2026-12-20', true, 'Text layer of the GT911 datasheet'),

('text_datasheet_lckelec_lck-tf-110hxxxx09-wlg', 'text_layer', 'txt',
 'shared/reference/datasheets/datasheet_lckelec_lck-tf-110hxxxx09-wlg.txt',
 'datasheet_lckelec_lck-tf-110hxxxx09-wlg.txt', 'LCKELEC', 'TF-110', NULL,
 '未追溯（RD 抓取，原始 URL 未記錄）',
 'fc2baec5e3d42944a5e5793de0b988bcd87edcaa020d47fa7f231974e52d4c93', 3058,
 '2026-12-20', true, 'Text layer of the TF-110 datasheet'),

('text_datasheet_murata_c02e21_mlcc-general', 'text_layer', 'txt',
 'shared/reference/datasheets/datasheet_murata_c02e21_mlcc-general.txt',
 'datasheet_murata_c02e21_mlcc-general.txt', 'Murata', 'C02E21', NULL,
 '未追溯（RD 抓取，原始 URL 未記錄）',
 '9167643e3589c399aead9e4e4ac04417d4384b5186a1b25190d340cfbbee4dd9', 3191126,
 '2026-12-20', true, 'Text layer of the Murata C02E21 catalogue'),

('text_datasheet_samsung_cl10a226mp8nrnc', 'text_layer', 'txt',
 'shared/reference/datasheets/datasheet_samsung_cl10a226mp8nrnc.txt',
 'datasheet_samsung_cl10a226mp8nrnc.txt', 'Samsung Electro-Mechanics', 'CL10A226MP8NRNC', NULL,
 '未追溯（RD 抓取，原始 URL 未記錄）',
 'f5374a67deb3a038b97a9692014b93845ea72de31f6e3d6952f8b15bb36073af', 67803,
 '2026-12-20', true, 'Text layer of the Samsung 0603 22 uF reference sheet'),

('text_datasheet_samsung_mlcc_product_manual_2014', 'text_layer', 'txt',
 'shared/reference/datasheets/datasheet_samsung_mlcc_product_manual_2014.txt',
 'datasheet_samsung_mlcc_product_manual_2014.txt', 'Samsung Electro-Mechanics', 'MLCC Product Manual', '2014',
 '未追溯（RD 抓取，原始 URL 未記錄）',
 '666a3ef1350ebed9d8143075a71eda792a7287717efa478f57beea87f8565845', 456884,
 '2026-12-20', true, 'Text layer of the Samsung MLCC product manual'),

('text_datasheet_ti_tpd2e2u06_rev-c', 'text_layer', 'txt',
 'shared/reference/datasheets/datasheet_ti_tpd2e2u06_rev-c.txt',
 'datasheet_ti_tpd2e2u06_rev-c.txt', 'Texas Instruments', 'TPD2E2U06', 'Rev. C',
 '未追溯（RD 抓取，原始 URL 未記錄）',
 'c7f44dcf12d0ab60515e5f5d6a26335808242ed759db2fccedd74ee0e84f364e', 73479,
 '2026-12-20', true, 'Text layer of the TPD2E2U06 datasheet'),

('text_datasheet_ti_tps63020', 'text_layer', 'txt',
 'shared/reference/datasheets/datasheet_ti_tps63020.txt',
 'datasheet_ti_tps63020.txt', 'Texas Instruments', 'TPS63020', 'SLVS916I',
 '未追溯（RD 抓取，原始 URL 未記錄）',
 '9f491bb6e7eda2ad8fbf7525efc34a02a9b35720f7b7aea860a171c5cbe2d19b', 131351,
 '2026-12-20', true, 'Text layer of the TPS63020 datasheet; source of the 3x22 uF output cap rule'),

('text_datasheet_tx_sn74lvc2t45', 'text_layer', 'txt',
 'shared/reference/datasheets/datasheet_tx_sn74lvc2t45.txt',
 'datasheet_tx_sn74lvc2t45.txt', 'Texas Instruments', 'SN74LVC2T45', NULL,
 '未追溯（RD 抓取，原始 URL 未記錄）',
 'b24e514cb66b5ed44061dd248863def4d3d7910bd32cad0352e4d3e7720581e7', 138990,
 '2026-12-20', true, 'Text layer of the SN74LVC2T45 datasheet'),

('text_integration_manual_quectel_ql3301l_r1', 'text_layer', 'txt',
 'shared/reference/datasheets/integration_manual_quectel_ql3301l_r1.txt',
 'integration_manual_quectel_ql3301l_r1.txt', 'Quectel', 'QL3301L', 'R1',
 '未追溯（RD 抓取，原始 URL 未記錄）',
 'fb3dbf39eee64d30e3137937110edc40d6272bcf0858b8a176f8862ed30cf610', 22312,
 '2026-12-20', true, 'Text layer of the QL3301L integration manual'),

('text_datasheet_waveshare_esp32-s3-touch-lcd-2.8', 'text_layer', 'txt',
 'shared/reference/datasheets/datasheet_waveshare_esp32-s3-touch-lcd-2.8.txt',
 'datasheet_waveshare_esp32-s3-touch-lcd-2.8.txt', 'Waveshare', 'ESP32-S3-Touch-LCD-2.8', NULL,
 'https://web.archive.org/web/20260712090102/https://files.waveshare.com/wiki/ESP32-S3-Touch-LCD-2.8/ESP32-S3-Touch-LCD-2.8.pdf',
 'd0fd4c927cca510726a01ac593dfc7baf9ef2be3cf99316a1bde6cc78b60255f', 372109,
 '2026-12-20', true, 'Text layer of the Waveshare reference board PDF'),

('text_mechanical_drawing_l5_fpc_20pin_0.5mm', 'text_layer', 'txt',
 'shared/reference/datasheets/mechanical_drawing_l5_fpc_20pin_0.5mm.txt',
 'mechanical_drawing_l5_fpc_20pin_0.5mm.txt', NULL, 'L5 FPC 20-pin 0.5mm', NULL,
 '未追溯（RD 抓取，原始 URL 未記錄）',
 '3d3e28aef38dc1917c3a25abbf4e16bc44a1f85bf71de0b12378037a0f378967', 11392,
 '2026-12-20', true, 'Text layer of the L5 FPC drawing')
ON CONFLICT (doc_key) DO UPDATE SET
    kind           = EXCLUDED.kind,
    file_ext       = EXCLUDED.file_ext,
    file_path      = EXCLUDED.file_path,
    file_name      = EXCLUDED.file_name,
    mfr            = EXCLUDED.mfr,
    part_number    = EXCLUDED.part_number,
    version_label  = EXCLUDED.version_label,
    source_url     = EXCLUDED.source_url,
    sha256         = EXCLUDED.sha256,
    size_bytes     = EXCLUDED.size_bytes,
    fetched_on     = EXCLUDED.fetched_on,
    is_current     = EXCLUDED.is_current,
    notes          = EXCLUDED.notes;

-- ---------- 3. drop the 3 stale rows that pointed nowhere ----------
-- These doc_keys named files that do not exist in the library and had
-- no sha256/size_bytes. Their content is now stored under the
-- corrected doc_keys in section 1/2. The `datasheets` rows that
-- referenced them are removed by ON DELETE CASCADE.
--
-- 'datasheet_ti_tps63020_slvs916i' is deliberately NOT deleted: that
-- doc_key was reused and now points at the real file
-- shared/reference/datasheets/datasheet_ti_tps63020.pdf.
DELETE FROM documents
WHERE doc_key IN ('datasheet_espressif_esp32-s3-wroom-1_n16r8_v1.4',
                  'datasheet_analog-devices_max17048_slvs',
                  'datasheet_samsung_cl21a226maqnnne_r01');

-- ---------- 4. datasheets: link documents to components -----------
-- Only PDF documents are linked as datasheets; text layers are
-- companions of the same document, not separate datasheet records.
--
-- Only components that actually exist in the library are linked. The
-- documents below are registered in `documents` but have no component
-- to attach to yet; they are listed as open items in the migration
-- report and must not be linked to an invented component:
--   datasheet_ti_tpd2e2u06_rev-c       -> no component for TPD2E2U06
--   datasheet_tx_sn74lvc2t45           -> no component for SN74LVC2T45
--   datasheet_goodix_gt911             -> no component for GT911
--   integration_manual_quectel_ql3301l_r1 -> no component for QL3301L
--   datasheet_waveshare_esp32-s3-touch-lcd-2.8 / its structure drawing
--                                      -> no component for the Waveshare board
INSERT INTO datasheets (document_id, component_id, doc_version_label)
SELECT d.id, c.id, d.version_label
FROM (VALUES
    ('datasheet_espressif_esp32-s3-wroom-1_wroom-1u', 'ESPRESSIF-ESP32-S3-WROOM-1-N16R8'),
    ('datasheet_espressif_esp32-s3-series_v2.2',       'ESPRESSIF-ESP32-S3-WROOM-1-N16R8'),
    ('hardware_guideline_espressif_esp32-s3_hw_guidelines','ESPRESSIF-ESP32-S3-WROOM-1-N16R8'),
    ('datasheet_analog-devices_max17048_slvs873',      'MAXIM-MAX17048'),
    ('datasheet_ti_tps63020_slvs916i',                 'TI-TPS63020'),
    ('datasheet_eta_eta6098',                         'ETA-ETA6098D3K'),
    ('datasheet_coilcraft_xfl4020',                    'COILCRAFT-XFL4020-152MEC'),
    ('datasheet_samsung_cl10a226mp8nrnc',              'SAMSUNG-CL10A226MP8NRNC'),
    ('datasheet_murata_c02e21_mlcc-general',          'SAMSUNG-CL10A226MP8NRNC'),
    ('datasheet_samsung_mlcc_product_manual_2014',     'SAMSUNG-CL10A226MP8NRNC'),
    ('datasheet_lckelec_lck-tf-110hxxxx09-wlg',        'LCKELEC-LCK-TF-110H2309-WLG')
) AS v(doc_key, ck)
JOIN documents d ON d.doc_key = v.doc_key
JOIN components c ON c.component_key = v.ck
ON CONFLICT (document_id, component_id) DO UPDATE SET
    doc_version_label = EXCLUDED.doc_version_label;

-- ---------- 5. sequences ----------------------------------------
SELECT setval(pg_get_serial_sequence('documents','id'),
              (SELECT COALESCE(MAX(id),1) FROM documents), true);
SELECT setval(pg_get_serial_sequence('datasheets','id'),
              (SELECT COALESCE(MAX(id),1) FROM datasheets), true);

-- ---------- 6. record the migration ----------------------------
INSERT INTO schema_migrations (version) VALUES ('010_seed_global_datasheet_library')
ON CONFLICT (version) DO NOTHING;

COMMIT;
