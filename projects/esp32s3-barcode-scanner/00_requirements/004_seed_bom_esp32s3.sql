-- =============================================================
-- 004_seed_bom_esp32s3.sql
-- Seeds the real BOM from the existing manufacturing draft:
--   /home/alex_chiang/ai-electronics/projects/esp32s3-barcode-scanner/
--     07_manufacturing/drafts/manufacturing_g1_bom_v0.1_20261212.md
--   /home/alex_chiang/ai-electronics/projects/esp32s3-barcode-scanner/
--     01_research/drafts/g1_selection_v0.6_20261212.md
--
-- Tier legend (project convention):
--   A = EasyEDA system component library (part_lookup.py)  -- live query
--   B = manufacturer datasheet / official document
--   C = engineering derivation, unverified
--   X = source unavailable (no part number at all)
-- Stock / price / MOQ / lead time are tier X for EVERY line
-- (JLCPCB Components API not configured; owner action).
-- =============================================================

-- ---------- 002 was a seed run without a migration stamp ----------
INSERT OR IGNORE INTO schema_migrations(version) VALUES ('002_seed_reference');

INSERT OR IGNORE INTO schema_migrations(version) VALUES ('004_seed_bom_esp32s3');

-- ---------- supplier part numbers for the existing components ----
-- ESP32-S3-WROOM-1-N16R8 : C2913202
INSERT OR IGNORE INTO supplier_parts(component_id, supplier, supplier_code, is_pseudo, note)
SELECT id, 'LCSC', 'C2913202', 0, 'Extended Part; 換料費未查' FROM components
WHERE component_key='ESPRESSIF-ESP32-S3-WROOM-1-N16R8';

-- TPS63020DSJR : C15483
INSERT OR IGNORE INTO supplier_parts(component_id, supplier, supplier_code, is_pseudo, note)
SELECT id, 'LCSC', 'C15483', 0, NULL FROM components
WHERE component_key='TI-TPS63020';

-- MAX17048 : REMOVED from BOM by D-150 -> keep record, mark not in BOM
INSERT OR IGNORE INTO supplier_parts(component_id, supplier, supplier_code, is_pseudo, note)
SELECT id, 'LCSC', 'C2682616', 0, 'D-150 已從 BOM 移除' FROM components
WHERE component_key='MAXIM-MAX17048';

-- 0603 policy: set the convenience code + tier on existing components
UPDATE components SET supplier_part_code='C2913202', source_tier='A', mpn_confidence='confirmed'
WHERE component_key='ESPRESSIF-ESP32-S3-WROOM-1-N16R8';
UPDATE components SET supplier_part_code='C15483', source_tier='A', mpn_confidence='confirmed'
WHERE component_key='TI-TPS63020';
UPDATE components SET supplier_part_code='C2682616', source_tier='A',
  mpn_confidence='confirmed', lifecycle_status='obsolete'
WHERE component_key='MAXIM-MAX17048';

-- ---------- new components discovered in the BOM draft ----------
-- ETA6098D3K : C3033061  (USB charger, no power-path)
INSERT OR IGNORE INTO components
 (component_key, manufacturer_id, mpn, description, component_type, package, value, voltage_rating, source_tier)
SELECT 'ETA-ETA6098D3K', id, 'ETA6098D3K',
 'USB Li-ion charger, TDFN-10-EP 3x3, no power-path', 'ic', 'TDFN-10-EP', '-', '6.5', 'A'
FROM manufacturers WHERE name='LCSC';

INSERT OR IGNORE INTO supplier_parts(component_id, supplier, supplier_code, is_pseudo, note)
SELECT id, 'LCSC', 'C3033061', 0, 'C9900019383 為偽編號不可用' FROM components
WHERE component_key='ETA-ETA6098D3K';

-- Coilcraft XFL4020-152MEC : C3033018
INSERT OR IGNORE INTO manufacturers(name, url) VALUES ('Coilcraft','https://www.coilcraft.com');
INSERT OR IGNORE INTO components
 (component_key, manufacturer_id, mpn, description, component_type, package, value, voltage_rating, source_tier)
SELECT 'COILCRAFT-XFL4020-152MEC', id, 'XFL4020-152MEC',
 'Power inductor 1.5uH, Isat 4.1A@10%, DCR 14.4mOhm, 4x4mm', 'inductor', '4020', '1.5uH', '-', 'A'
FROM manufacturers WHERE name='Coilcraft';

INSERT OR IGNORE INTO supplier_parts(component_id, supplier, supplier_code, is_pseudo, note)
SELECT id, 'LCSC', 'C3033018', 0, 'TI 建議之 XFL4020-152ML 本庫無對應' FROM components
WHERE component_key='COILCRAFT-XFL4020-152MEC';

-- S8050 : C139514
INSERT OR IGNORE INTO manufacturers(name, url) VALUES ('MDD','https://www.mddchina.com');
INSERT OR IGNORE INTO components
 (component_key, manufacturer_id, mpn, description, component_type, package, value, voltage_rating, source_tier)
SELECT 'MDD-S8050', id, 'S8050',
 'NPN transistor, SOT-23', 'transistor', 'SOT-23', '-', '-', 'A'
FROM manufacturers WHERE name='MDD';

INSERT OR IGNORE INTO supplier_parts(component_id, supplier, supplier_code, is_pseudo, note)
SELECT id, 'LCSC', 'C139514', 0, '韌體關機鎖存用途' FROM components
WHERE component_key='MDD-S8050';

-- XUNPU TF-110 : C266613
INSERT OR IGNORE INTO manufacturers(name, url) VALUES ('XUNPU','https://www.xunpu.com');
INSERT OR IGNORE INTO components
 (component_key, manufacturer_id, mpn, description, component_type, package, value, voltage_rating, source_tier)
SELECT 'XUNPU-TF-110', id, 'TF-110',
 'microSD card socket, side-insert 10P, height 1.32mm, NO card-detection pin', 'connector', 'SMD-10P', '-', '-', 'A'
FROM manufacturers WHERE name='XUNPU';

INSERT OR IGNORE INTO supplier_parts(component_id, supplier, supplier_code, is_pseudo, note)
SELECT id, 'LCSC', 'C266613', 0, '無 CD 腳；板高 1.32mm；Q-P3 未凍結' FROM components
WHERE component_key='XUNPU-TF-110';

-- LCKELEC TF-110H2309 : C50380695
INSERT OR IGNORE INTO manufacturers(name, url) VALUES ('LCKELEC','https://www.lckelec.com');
INSERT OR IGNORE INTO components
 (component_key, manufacturer_id, mpn, description, component_type, package, value, voltage_rating, source_tier)
SELECT 'LCKELEC-LCK-TF-110H2309-WLG', id, 'LCK-TF-110H2309-WLG',
 'microSD card socket, side-insert 10P, height 2.3mm, HAS card-detection pin', 'connector', 'SMD-10P', '-', '-', 'A'
FROM manufacturers WHERE name='LCKELEC';

INSERT OR IGNORE INTO supplier_parts(component_id, supplier, supplier_code, is_pseudo, note)
SELECT id, 'LCSC', 'C50380695', 0, '有 CD 腳；板高 2.3mm；Q-P3 未凍結' FROM components
WHERE component_key='LCKELEC-LCK-TF-110H2309-WLG';

-- ---------- BOM revision header ----------
INSERT OR IGNORE INTO bom_revisions(project_id, revision, board_name, source_doc, status)
SELECT id, 'v0.1', 'main',
 '/home/alex_chiang/ai-electronics/projects/esp32s3-barcode-scanner/07_manufacturing/drafts/manufacturing_g1_bom_v0.1_20261212.md',
 'draft'
FROM projects WHERE project_key='esp32s3-barcode-scanner';

-- ---------- BOM line items with real part numbers (Tier A) ----------
INSERT OR IGNORE INTO bom_items(bom_revision_id, refdes, component_id, qty, value, package, role, tier, supplier_code, lifecycle, notes)
SELECT b.id, 'U1', c.id, 1, '-', 'SMD 25.5x18mm', 'mcu_module', 'A', 'C2913202', 'active',
 '天線在模組內；Extended Part 換料費未查'
FROM bom_revisions b, components c
WHERE b.revision='v0.1' AND c.component_key='ESPRESSIF-ESP32-S3-WROOM-1-N16R8';

INSERT OR IGNORE INTO bom_items(bom_revision_id, refdes, component_id, qty, value, package, role, tier, supplier_code, lifecycle, notes)
SELECT b.id, 'U2', c.id, 1, '-', 'VSON-14-EP 3x4', 'buck_boost', 'A', 'C15483', 'active',
 '3.3V/2A；距袋投影無 8mm 硬要求'
FROM bom_revisions b, components c
WHERE b.revision='v0.1' AND c.component_key='TI-TPS63020';

INSERT OR IGNORE INTO bom_items(bom_revision_id, refdes, component_id, qty, value, package, role, tier, supplier_code, lifecycle, notes)
SELECT b.id, 'U3', c.id, 1, '-', 'TDFN-10-EP 3x3', 'charger', 'A', 'C3033061', 'active',
 '距袋體投影 >=8.0mm (D-187)；無 power-path；充電電流 Tier X'
FROM bom_revisions b, components c
WHERE b.revision='v0.1' AND c.component_key='ETA-ETA6098D3K';

INSERT OR IGNORE INTO bom_items(bom_revision_id, refdes, component_id, qty, value, package, role, tier, supplier_code, lifecycle, notes)
SELECT b.id, 'L3', c.id, 1, '1.5uH', '4020', 'inductor', 'A', 'C3033018', 'active',
 'Isat 4.1A vs IPEAK 0.833A (裕度 4.9x)'
FROM bom_revisions b, components c
WHERE b.revision='v0.1' AND c.component_key='COILCRAFT-XFL4020-152MEC';

INSERT OR IGNORE INTO bom_items(bom_revision_id, refdes, component_id, qty, value, package, role, tier, supplier_code, lifecycle, notes)
SELECT b.id, 'Q3', c.id, 1, '-', 'SOT-23', 'transistor', 'A', 'C139514', 'active',
 'DLED 是否實作待裁 (Q-E11)；位號將於 G2 重編 (Q-E5)'
FROM bom_revisions b, components c
WHERE b.revision='v0.1' AND c.component_key='MDD-S8050';

INSERT OR IGNORE INTO bom_items(bom_revision_id, refdes, component_id, qty, value, package, role, tier, supplier_code, lifecycle, notes)
SELECT b.id, 'J_SD', c.id, 1, '-', 'SMD', 'sd_socket', 'A', 'C266613', 'active',
 '候選 1/2；無 CD 腳、板高 1.32mm；原廠 drawing 未取得 Q-P3 未凍結'
FROM bom_revisions b, components c
WHERE b.revision='v0.1' AND c.component_key='XUNPU-TF-110';

INSERT OR IGNORE INTO bom_items(bom_revision_id, refdes, component_id, qty, value, package, role, tier, supplier_code, lifecycle, notes)
SELECT b.id, 'J_SD', c.id, 1, '-', 'SMD', 'sd_socket', 'A', 'C50380695', 'active',
 '候選 2/2；有 CD 腳、板高 2.3mm；原廠 drawing 未取得 Q-P3 未凍結'
FROM bom_revisions b, components c
WHERE b.revision='v0.1' AND c.component_key='LCKELEC-LCK-TF-110H2309-WLG';

-- ---------- BOM line items WITHOUT part numbers (tier X, placeholders) ----
INSERT OR IGNORE INTO bom_items(bom_revision_id, refdes, component_id, qty, value, package, role, tier, supplier_code, lifecycle, is_placeholder, notes)
SELECT b.id, 'L1', NULL, 1, '2.2uH/1.9A', '2520', 'inductor', 'X', NULL, 'not_found', 1,
 'charger 電感；料號缺口 M-1；D-148 回 BOM'
FROM bom_revisions b WHERE b.revision='v0.1';

INSERT OR IGNORE INTO bom_items(bom_revision_id, refdes, component_id, qty, value, package, role, tier, supplier_code, lifecycle, is_placeholder, notes)
SELECT b.id, 'Q1/Q2', NULL, 2, '-', 'SOT-23', 'mosfet', 'X', NULL, 'not_found', 1,
 'AO3401 charger 切換；料號缺口 M-1；位號將於 G2 重編 Q-E5'
FROM bom_revisions b WHERE b.revision='v0.1';

INSERT OR IGNORE INTO bom_items(bom_revision_id, refdes, component_id, qty, value, package, role, tier, supplier_code, lifecycle, is_placeholder, notes)
SELECT b.id, 'J1', NULL, 1, '-', 'SMD 16P', 'usb_c_receptacle', 'X', NULL, 'not_found', 1,
 'USB-C 母座；料號缺口 M-1；外型須 G2 取得'
FROM bom_revisions b WHERE b.revision='v0.1';

INSERT OR IGNORE INTO bom_items(bom_revision_id, refdes, component_id, qty, value, package, role, tier, supplier_code, lifecycle, is_placeholder, notes)
SELECT b.id, 'J_BAT', NULL, 1, '-', 'MX1.25 2P', 'battery_connector', 'X', NULL, 'not_found', 1,
 '料號缺口 M-1'
FROM bom_revisions b WHERE b.revision='v0.1';

INSERT OR IGNORE INTO bom_items(bom_revision_id, refdes, component_id, qty, value, package, role, tier, supplier_code, lifecycle, is_placeholder, notes)
SELECT b.id, 'SW1-SW4', NULL, 4, '-', '-', 'switch', 'X', NULL, 'not_found', 1,
 'BOOT/RESET/掃描/滑動電源；料號缺口 M-1'
FROM bom_revisions b WHERE b.revision='v0.1';

INSERT OR IGNORE INTO bom_items(bom_revision_id, refdes, component_id, qty, value, package, role, tier, supplier_code, lifecycle, is_placeholder, notes)
SELECT b.id, 'J_QL', NULL, 1, '-', 'SMD 12P 0.5mm', 'fpc_socket', 'X', NULL, 'not_found', 1,
 'QL3301L 板端接頭；僅偽編號 C9900036520/C9900000203 不可用；料號缺口 M-1'
FROM bom_revisions b WHERE b.revision='v0.1';

INSERT OR IGNORE INTO bom_items(bom_revision_id, refdes, component_id, qty, value, package, role, tier, supplier_code, lifecycle, is_placeholder, notes)
SELECT b.id, 'L5', NULL, 1, '-', 'SMD 6P 0.5mm', 'fpc_socket', 'X', NULL, 'not_found', 1,
 '觸控 FPC 座；僅偽編號不可用；D-156 待 electronics 於 G2 複核'
FROM bom_revisions b WHERE b.revision='v0.1';

INSERT OR IGNORE INTO bom_items(bom_revision_id, refdes, component_id, qty, value, package, role, tier, supplier_code, lifecycle, is_placeholder, notes)
SELECT b.id, 'FFC', NULL, 1, '200mm 12P', 'FPC', 'fpc_cable', 'X', NULL, 'not_found', 1,
 '200mm 同面直連 12P/0.5mm FFC；part_lookup 0 筆；料號缺口 M-2'
FROM bom_revisions b WHERE b.revision='v0.1';

INSERT OR IGNORE INTO bom_items(bom_revision_id, refdes, component_id, qty, value, package, role, tier, supplier_code, lifecycle, is_placeholder, notes)
SELECT b.id, 'D1/D2', NULL, 2, '-', '-', 'esd', 'X', NULL, 'not_found', 1,
 'USB-C ESD B5819WS；料號缺口 M-1'
FROM bom_revisions b WHERE b.revision='v0.1';

-- ---------- passive groups (no per-part numbers yet) ----------
INSERT OR IGNORE INTO bom_items(bom_revision_id, refdes, component_id, qty, value, package, role, tier, supplier_code, lifecycle, is_placeholder, notes)
SELECT b.id, 'R28/R29', NULL, 2, '1M/180k', '0402', 'feedback_divider', 'B', NULL, 'unknown', 1,
 'TPS63020 FB 分壓設 3.3V (SLVS916I Eq.3)；值有依據但料號未列；G2 補'
FROM bom_revisions b WHERE b.revision='v0.1';

INSERT OR IGNORE INTO bom_items(bom_revision_id, refdes, component_id, qty, value, package, role, tier, supplier_code, lifecycle, is_placeholder, notes)
SELECT b.id, 'C1/C2', NULL, 2, '10uF', '0603', 'buck_boost_cin', 'B', NULL, 'unknown', 1,
 'TPS63020 Cin (datasheet)；符合 0603 政策 D-002'
FROM bom_revisions b WHERE b.revision='v0.1';

INSERT OR IGNORE INTO bom_items(bom_revision_id, refdes, component_id, qty, value, package, role, tier, supplier_code, lifecycle, is_placeholder, notes)
SELECT b.id, 'C3/C4/C17', NULL, 3, '22uF', '0603', 'buck_boost_cout', 'B', NULL, 'unknown', 1,
 'TPS63020 Cout datasheet 要求 3x22uF；符合 0603 政策 D-002；0805 料號 C45783 不可沿用'
FROM bom_revisions b WHERE b.revision='v0.1';

INSERT OR IGNORE INTO bom_items(bom_revision_id, refdes, component_id, qty, value, package, role, tier, supplier_code, lifecycle, is_placeholder, notes)
SELECT b.id, 'R5/R11', NULL, 2, '200k/100k 1%', '0603', 'battery_adc_divider', 'B', NULL, 'unknown', 1,
 'D-150 官方分壓取代 MAX17048；封裝待 0603 化 (D-002)'
FROM bom_revisions b WHERE b.revision='v0.1';

INSERT OR IGNORE INTO bom_items(bom_revision_id, refdes, component_id, qty, value, package, role, tier, supplier_code, lifecycle, is_placeholder, notes)
SELECT b.id, 'R7/R6', NULL, 2, '82k/3k', '0603', 'charger_iset', 'B', NULL, 'unknown', 1,
 'ETA6098 ISET 82k / STAT 3k 官方值；封裝待 0603 化 (D-002)'
FROM bom_revisions b WHERE b.revision='v0.1';

-- ---------- sourcing gaps (M-1 .. M-10) ----------
INSERT OR IGNORE INTO sourcing_gaps(project_id, gap_key, description, impact, owner, status)
SELECT p.id, 'M-1', 'USB-C 母座、J_QL 12P 座、L5 6P 座、MX1.25 電池座、L1 2520、AO3401、ESD B5819WS、按鍵',
 'BOM 無法定案、成本無法估','G2','open' FROM projects p WHERE p.project_key='esp32s3-barcode-scanner';

INSERT OR IGNORE INTO sourcing_gaps(project_id, gap_key, description, impact, owner, status)
SELECT p.id, 'M-2', '200mm 同面直連 12P FFC（料號 0 筆）','掃碼模組連接成本／交期','採購端','open' FROM projects p WHERE p.project_key='esp32s3-barcode-scanner';

INSERT OR IGNORE INTO sourcing_gaps(project_id, gap_key, description, impact, owner, status)
SELECT p.id, 'M-3', '面板模組單買可行性','專案重大風險','owner','open' FROM projects p WHERE p.project_key='esp32s3-barcode-scanner';

INSERT OR IGNORE INTO sourcing_gaps(project_id, gap_key, description, impact, owner, status)
SELECT p.id, 'M-4', 'TF-110 兩案未凍結（CD 腳有無、板高 1.32 vs 2.3mm）','SD 走廊尺寸、板背平台開口','G2','open' FROM projects p WHERE p.project_key='esp32s3-barcode-scanner';

INSERT OR IGNORE INTO sourcing_gaps(project_id, gap_key, description, impact, owner, status)
SELECT p.id, 'M-5', 'ETA6098 充電電流（Tier X）','充電時間估算','G2','open' FROM projects p WHERE p.project_key='esp32s3-barcode-scanner';

INSERT OR IGNORE INTO sourcing_gaps(project_id, gap_key, description, impact, owner, status)
SELECT p.id, 'M-6', 'CST3530 datasheet（位址／INT 極性／reset 時序）','韌體驅動','G2','open' FROM projects p WHERE p.project_key='esp32s3-barcode-scanner';

INSERT OR IGNORE INTO sourcing_gaps(project_id, gap_key, description, impact, owner, status)
SELECT p.id, 'M-7', '電芯型號／Wh／容量／保護板厚度／極耳方向','袋體與續航','owner','open' FROM projects p WHERE p.project_key='esp32s3-barcode-scanner';

INSERT OR IGNORE INTO sourcing_gaps(project_id, gap_key, description, impact, owner, status)
SELECT p.id, 'M-8', 'L4 座 C9349 非官方同料號','面板 FPC 對位與焊接','G2','open' FROM projects p WHERE p.project_key='esp32s3-barcode-scanner';

INSERT OR IGNORE INTO sourcing_gaps(project_id, gap_key, description, impact, owner, status)
SELECT p.id, 'M-9', '掃碼模組 QL3301L 3D 外形','面板/外殼落位','RD','open' FROM projects p WHERE p.project_key='esp32s3-barcode-scanner';

INSERT OR IGNORE INTO sourcing_gaps(project_id, gap_key, description, impact, owner, status)
SELECT p.id, 'M-10', '所有元件之庫存／單價／MOQ／交期（全部 Tier X）','無任何報價基礎','owner','open' FROM projects p WHERE p.project_key='esp32s3-barcode-scanner';

-- ---------- power rails ----------
INSERT OR IGNORE INTO power_rails(project_id, rail_name, source_component_id, voltage_nom, max_current_a, notes)
SELECT p.id, 'VBAT', NULL, '3.0-4.2V', NULL, '1S 鋰電；電芯型號未取得 M-7'
FROM projects p WHERE p.project_key='esp32s3-barcode-scanner';

INSERT OR IGNORE INTO power_rails(project_id, rail_name, source_component_id, voltage_nom, max_current_a, notes)
SELECT p.id, 'SYS_3V3', c.id, '3.3V', '2A', 'TPS63020 buck-boost 輸出；Cout 3x22uF (0603)'
FROM projects p, components c
WHERE p.project_key='esp32s3-barcode-scanner' AND c.component_key='TI-TPS63020';

INSERT OR IGNORE INTO power_rails(project_id, rail_name, source_component_id, voltage_nom, max_current_a, notes)
SELECT p.id, 'USB_5V', NULL, '5V', NULL, 'USB-C 母座料號缺口 M-1；ETA6098 無 power-path'
FROM projects p WHERE p.project_key='esp32s3-barcode-scanner';

INSERT OR IGNORE INTO power_rails(project_id, rail_name, source_component_id, voltage_nom, max_current_a, notes)
SELECT p.id, '3V3_QR', NULL, '3.3V', NULL, '掃碼模組供電支路；R31 0R 隔離'
FROM projects p WHERE p.project_key='esp32s3-barcode-scanner';

INSERT OR IGNORE INTO power_rails(project_id, rail_name, source_component_id, voltage_nom, max_current_a, notes)
SELECT p.id, '3V3_PANEL', NULL, '3.3V', NULL, '面板供電支路；R32 0R 隔離'
FROM projects p WHERE p.project_key='esp32s3-barcode-scanner';
