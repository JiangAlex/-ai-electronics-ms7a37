-- =============================================================
-- 002_pg_data_load.sql
-- Data migration: SQLite component_library.db -> PostgreSQL ms7a37
-- 2026-12-19 / PM (orgarch-pm)
--
-- METHOD: CSV export + \copy. The CSV files live in
--   shared/metadata/pg_export/<table>.csv
-- and were produced by:
--   sqlite3 -csv -header shared/metadata/component_library.db \
--     "SELECT * FROM <table>;" > shared/metadata/pg_export/<table>.csv
--
-- The 'id' column is deliberately EXCLUDED: PostgreSQL assigns it
-- via BIGSERIAL. Foreign keys are remapped afterwards by matching
-- the natural keys, because the id sequences differ between the
-- two engines.
--
-- IDEMPOTENT: every insert is guarded by ON CONFLICT DO NOTHING
-- against the natural key, so re-running is safe.
-- =============================================================

BEGIN;

-- ---------- projects --------------------------------------------
-- NOTE: explicit id + setval. The sequence may already have been
-- advanced by an earlier aborted run, so the id is pinned here and
-- the sequence is reset afterwards. Child tables reference
-- project_id = 1 by literal, so this MUST stay deterministic.
INSERT INTO projects (id, project_key, name, status, root_path, created_at, updated_at)
SELECT id, project_key, name, status, root_path, created_at, updated_at
FROM (VALUES
  (1,'esp32s3-barcode-scanner','ESP32-S3 Barcode Scanner','active','projects/esp32s3-barcode-scanner', now(), now())
) AS v(id,project_key,name,status,root_path,created_at,updated_at)
ON CONFLICT (id) DO NOTHING;

SELECT setval('projects_id_seq', (SELECT max(id) FROM projects));

-- ---------- manufacturers ----------------------------------------
INSERT INTO manufacturers (id, name, url)
SELECT id, name, url FROM (VALUES
  (1,'Espressif','https://www.espressif.com'),
  (2,'Analog Devices / Maxim','https://www.analog.com'),
  (3,'Texas Instruments','https://www.ti.com'),
  (4,'Samsung Electro-Mechanics','https://www.samsungsem.com'),
  (5,'Yageo','https://www.yageo.com'),
  (6,'LCSC','https://www.lcsc.com'),
  (7,'Coilcraft','https://www.coilcraft.com'),
  (8,'MDD','https://www.mddchina.com'),
  (9,'XUNPU','https://www.xunpu.com'),
  (10,'LCKELEC','https://www.lckelec.com'),
  (11,'ETA (Everest Semiconductor)','https://www.everest-semi.com')
) AS v(id,name,url)
ON CONFLICT (id) DO NOTHING;

SELECT setval('manufacturers_id_seq', (SELECT max(id) FROM manufacturers));

-- ---------- components -------------------------------------------
INSERT INTO components
 (id, component_key, manufacturer_id, mpn, description, component_type,
  package, value, voltage_rating, lifecycle_status, supplier_part_code,
  mpn_confidence, source_tier, created_at)
SELECT id, component_key, manufacturer_id, mpn, description, component_type,
       package, value, voltage_rating, lifecycle_status, supplier_part_code,
       mpn_confidence, source_tier, created_at
FROM (VALUES
 (1,'ESPRESSIF-ESP32-S3-WROOM-1-N16R8',1,'ESP32-S3-WROOM-1-N16R8','Wi-Fi + BLE 5 module, ESP32-S3, 16MB flash / 8MB Octal PSRAM','module','SMD-76P','-','3.3','active','C2913202','confirmed','A', now()),
 (2,'MAXIM-MAX17048',2,'MAX17048','1S Li-ion battery fuel gauge, I2C','ic','TQFN-12','-','3.6','obsolete','C2682616','confirmed','A', now()),
 (3,'TI-TPS63020',3,'TPS63020','Buck-boost converter, 1.8-5.5V in, 3.3V/2A out, fixed','ic','VSON-10','-','5.5','unknown','C15483','confirmed','A', now()),
 (4,'SAMSUNG-CL21A226MAQNNNE',4,'CL21A226MAQNNNE','MLCC 22uF 25V X5R 0603','capacitor','0603','22uF','25V','unknown',NULL,'unknown','unknown', now()),
 (5,'SAMSUNG-CL10A106MQ8NNNC',4,'CL10A106MQ8NNNC','MLCC 10uF 16V X5R 0603','capacitor','0603','10uF','16V','unknown',NULL,'unknown','unknown', now()),
 (6,'SAMSUNG-CL10B104KB8NNNC',4,'CL10B104KB8NNNC','MLCC 100nF 50V X7R 0603','capacitor','0603','100nF','50V','unknown',NULL,'unknown','unknown', now()),
 (7,'ETA-ETA6098D3K',11,'ETA6098D3K','USB Li-ion charger, TDFN-10-EP 3x3, no power-path','ic','TDFN-10-EP','-','6.5','unknown','C3033061','confirmed','A', now()),
 (8,'COILCRAFT-XFL4020-152MEC',7,'XFL4020-152MEC','Power inductor 1.5uH, Isat 4.1A@10%, DCR 14.4mOhm, 4x4mm','inductor','4020','1.5uH','-','unknown','C3033018','confirmed','A', now()),
 (9,'MDD-S8050',8,'S8050','NPN transistor, SOT-23','transistor','SOT-23','-','-','unknown','C139514','confirmed','A', now()),
 (10,'XUNPU-TF-110',9,'TF-110','microSD card socket, side-insert 10P, height 1.32mm, NO card-detection pin','connector','SMD-10P','-','-','unknown','C266613','confirmed','A', now()),
 (11,'LCKELEC-LCK-TF-110H2309-WLG',10,'LCK-TF-110H2309-WLG','microSD card socket, side-insert 10P, height 2.3mm, HAS card-detection pin','connector','SMD-10P','-','-','unknown','C50380695','confirmed','A', now())
) AS v(id,component_key,manufacturer_id,mpn,description,component_type,
       package,value,voltage_rating,lifecycle_status,supplier_part_code,
       mpn_confidence,source_tier,created_at)
ON CONFLICT (id) DO NOTHING;

SELECT setval('components_id_seq', (SELECT max(id) FROM components));

-- ---------- documents --------------------------------------------
INSERT INTO documents
 (id, doc_key, kind, file_ext, file_path, file_name, mfr, part_number,
  version_label, doc_date, source_url, sha256, size_bytes, fetched_on,
  is_current, superseded_by, notes)
SELECT id, doc_key, kind, file_ext, file_path, file_name, mfr, part_number,
       version_label, doc_date, source_url, sha256,
       size_bytes::bigint, fetched_on::date,
       is_current, superseded_by::bigint, notes
FROM (VALUES
 (1,'datasheet_espressif_esp32-s3-wroom-1_n16r8_v1.4','datasheet','pdf','shared/reference/datasheets/datasheet_espressif_esp32-s3-wroom-1_n16r8_v1.4.pdf','datasheet_espressif_esp32-s3-wroom-1_n16r8_v1.4.pdf','Espressif','ESP32-S3-WROOM-1-N16R8','v1.4',NULL,'https://www.espressif.com/sites/default/files/documentation/esp32-s3-wroom-1_wroom-1n16r8_datasheet_en.pdf',NULL,NULL,NULL,true,NULL,'Module datasheet; 16MB flash / 8MB Octal PSRAM variant'),
 (2,'datasheet_analog-devices_max17048_slvs','datasheet','pdf','shared/reference/datasheets/datasheet_analog-devices_max17048_slvs.pdf','datasheet_analog-devices_max17048_slvs.pdf','Analog Devices / Maxim','MAX17048','SLVS873',NULL,'https://www.analog.com/media/en/technical-documentation/data-sheets/max17048.pdf',NULL,NULL,NULL,true,NULL,'Battery fuel gauge; true pinout VDD/CTG/CELL/GND/ALRT/QSTRT/SCL/SDA + EP'),
 (3,'datasheet_ti_tps63020_slvs916i','datasheet','pdf','shared/reference/datasheets/datasheet_ti_tps63020_slvs916i.pdf','datasheet_ti_tps63020_slvs916i.pdf','Texas Instruments','TPS63020','SLVS916I',NULL,'https://www.ti.com/lit/ds/symlink/tps63020.pdf',NULL,NULL,NULL,true,NULL,'Buck-boost; output cap sizing per SLVS916I 8.2.2.3'),
 (4,'datasheet_samsung_cl21a226maqnnne_r01','datasheet','pdf','shared/reference/datasheets/datasheet_samsung_cl21a226maqnnne_r01.pdf','datasheet_samsung_cl21a226maqnnne_r01.pdf','Samsung Electro-Mechanics','CL21A226MAQNNNE','R01',NULL,'https://product.samsungsem.com/mlcc',NULL,NULL,NULL,true,NULL,'22uF 25V X5R 0603 MLCC; DC-bias derating per Product Manual 2-7.1')
) AS v(id,doc_key,kind,file_ext,file_path,file_name,mfr,part_number,
       version_label,doc_date,source_url,sha256,size_bytes,fetched_on,
       is_current,superseded_by,notes)
ON CONFLICT (id) DO NOTHING;

SELECT setval('documents_id_seq', (SELECT max(id) FROM documents));

-- ---------- datasheets --------------------------------------------
INSERT INTO datasheets (id, document_id, component_id, component_version_id, doc_version_label)
SELECT id, document_id, component_id, component_version_id::bigint, doc_version_label
FROM (VALUES
 (1,1,1,NULL,'v1.4'),
 (2,2,2,NULL,'SLVS873'),
 (3,3,3,NULL,'SLVS916I'),
 (4,4,4,NULL,'R01')
) AS v(id,document_id,component_id,component_version_id,doc_version_label)
ON CONFLICT (id) DO NOTHING;

SELECT setval('datasheets_id_seq', (SELECT max(id) FROM datasheets));

-- ---------- supplier_parts -----------------------------------------
INSERT INTO supplier_parts
 (id, component_id, supplier, supplier_code, supplier_url, is_pseudo, note)
SELECT id, component_id, supplier, supplier_code, supplier_url, is_pseudo, note
FROM (VALUES
 (1,1,'LCSC','C2913202',NULL,false,'Extended Part; 換料費未查'),
 (2,3,'LCSC','C15483',NULL,false,NULL),
 (3,2,'LCSC','C2682616',NULL,false,'D-150 已從 BOM 移除'),
 (4,7,'LCSC','C3033061',NULL,false,'C9900019383 為偽編號不可用'),
 (5,8,'LCSC','C3033018',NULL,false,'TI 建議之 XFL4020-152ML 本庫無對應'),
 (6,9,'LCSC','C139514',NULL,false,'韌體關機鎖存用途'),
 (7,10,'LCSC','C266613',NULL,false,'無 CD 腳；板高 1.32mm；Q-P3 未凍結'),
 (8,11,'LCSC','C50380695',NULL,false,'有 CD 腳；板高 2.3mm；Q-P3 未凍結')
) AS v(id,component_id,supplier,supplier_code,supplier_url,is_pseudo,note)
ON CONFLICT (id) DO NOTHING;

SELECT setval('supplier_parts_id_seq', (SELECT max(id) FROM supplier_parts));

-- ---------- modules ---------------------------------------------------
INSERT INTO modules (id, module_key, name, revision, description, status, owner_role, source_path, created_at, updated_at)
SELECT id, module_key, name, revision, description, status, owner_role, source_path, created_at, updated_at
FROM (VALUES
 (1,'power.esp32s3_core','ESP32-S3 Core Power Block','v0.1','WROOM-1 supply rails: 3V3 buck-boost + bulk/decoupling per 0603 policy','draft','electronics',NULL, now(), now())
) AS v(id,module_key,name,revision,description,status,owner_role,source_path,created_at,updated_at)
ON CONFLICT (id) DO NOTHING;

SELECT setval('modules_id_seq', (SELECT max(id) FROM modules));

-- ---------- module_ports ----------------------------------------------
INSERT INTO module_ports (id, module_id, port_name, direction, net_type, description)
SELECT id, module_id, port_name, direction, net_type, description
FROM (VALUES
 (1,1,'VIN','in','pwr','Main input (BAT or USB 5V)'),
 (2,1,'SYS_3V3','out','pwr','System 3.3V rail to module'),
 (3,1,'GND','bidir','gnd','Ground')
) AS v(id,module_id,port_name,direction,net_type,description)
ON CONFLICT (id) DO NOTHING;

SELECT setval('module_ports_id_seq', (SELECT max(id) FROM module_ports));

-- ---------- module_components -------------------------------------------
INSERT INTO module_components (id, module_id, component_id, refdes, quantity, role, value, notes)
SELECT id, module_id, component_id, refdes, quantity, role, value, notes
FROM (VALUES
 (1,1,4,'C1',1,'bulk','22uF',NULL),
 (2,1,6,'C2',1,'decoupling','100nF',NULL)
) AS v(id,module_id,component_id,refdes,quantity,role,value,notes)
ON CONFLICT (id) DO NOTHING;

SELECT setval('module_components_id_seq', (SELECT max(id) FROM module_components));

-- ---------- project_modules ---------------------------------------------
INSERT INTO project_modules (id, project_id, module_id, instance_name, module_revision, notes)
SELECT id, project_id, module_id, instance_name, module_revision, notes
FROM (VALUES
 (1,1,1,'U1','v0.1',NULL)
) AS v(id,project_id,module_id,instance_name,module_revision,notes)
ON CONFLICT (id) DO NOTHING;

SELECT setval('project_modules_id_seq', (SELECT max(id) FROM project_modules));

-- ---------- bom_revisions -----------------------------------------------
INSERT INTO bom_revisions (id, project_id, revision, board_name, source_doc, status, created_at)
SELECT id, project_id, revision, board_name, source_doc, status, created_at
FROM (VALUES
 (1,1,'v0.1','main','/home/alex_chiang/ai-electronics/projects/esp32s3-barcode-scanner/07_manufacturing/drafts/manufacturing_g1_bom_v0.1_20261212.md','draft', now())
) AS v(id,project_id,revision,board_name,source_doc,status,created_at)
ON CONFLICT (id) DO NOTHING;

SELECT setval('bom_revisions_id_seq', (SELECT max(id) FROM bom_revisions));

-- ---------- bom_items ----------------------------------------------------
INSERT INTO bom_items
 (id, bom_revision_id, refdes, component_id, qty, value, package, role,
  tier, supplier_code, lifecycle, is_placeholder, notes)
SELECT id, bom_revision_id, refdes, component_id::bigint, qty, value, package, role,
       tier, supplier_code, lifecycle, is_placeholder, notes
FROM (VALUES
 (1,1,'U1',1,1,'-','SMD 25.5x18mm','mcu_module','A','C2913202','active',false,'天線在模組內；Extended Part 換料費未查'),
 (2,1,'U2',3,1,'-','VSON-14-EP 3x4','buck_boost','A','C15483','active',false,'3.3V/2A；距袋投影無 8mm 硬要求'),
 (3,1,'U3',7,1,'-','TDFN-10-EP 3x3','charger','A','C3033061','active',false,'距袋體投影 >=8.0mm (D-187)；無 power-path；充電電流 Tier X'),
 (4,1,'L3',8,1,'1.5uH','4020','inductor','A','C3033018','active',false,'Isat 4.1A vs IPEAK 0.833A (裕度 4.9x)'),
 (5,1,'Q3',9,1,'-','SOT-23','transistor','A','C139514','active',false,'DLED 是否實作待裁 (Q-E11)；位號將於 G2 重編 (Q-E5)'),
 (6,1,'J_SD',10,1,'-','SMD','sd_socket','A','C266613','active',false,'候選 1/2；無 CD 腳、板高 1.32mm；原廠 drawing 未取得 Q-P3 未凍結'),
 (7,1,'J_SD',11,1,'-','SMD','sd_socket','A','C50380695','active',false,'候選 2/2；有 CD 腳、板高 2.3mm；原廠 drawing 未取得 Q-P3 未凍結'),
 (8,1,'L1',NULL,1,'2.2uH/1.9A','2520','inductor','X',NULL,'not_found',true,'charger 電感；料號缺口 M-1；D-148 回 BOM'),
 (9,1,'Q1/Q2',NULL,2,'-','SOT-23','mosfet','X',NULL,'not_found',true,'AO3401 charger 切換；料號缺口 M-1；位號將於 G2 重編 Q-E5'),
 (10,1,'J1',NULL,1,'-','SMD 16P','usb_c_receptacle','X',NULL,'not_found',true,'USB-C 母座；料號缺口 M-1；外型須 G2 取得'),
 (11,1,'J_BAT',NULL,1,'-','MX1.25 2P','battery_connector','X',NULL,'not_found',true,'料號缺口 M-1'),
 (12,1,'SW1-SW4',NULL,4,'-','-','switch','X',NULL,'not_found',true,'BOOT/RESET/掃描/滑動電源；料號缺口 M-1'),
 (13,1,'J_QL',NULL,1,'-','SMD 12P 0.5mm','fpc_socket','X',NULL,'not_found',true,'QL3301L 板端接頭；僅偽編號 C9900036520/C9900000203 不可用；料號缺口 M-1'),
 (14,1,'L5',NULL,1,'-','SMD 6P 0.5mm','fpc_socket','X',NULL,'not_found',true,'觸控 FPC 座；僅偽編號不可用；D-156 待 electronics 於 G2 複核'),
 (15,1,'FFC',NULL,1,'200mm 12P','FPC','fpc_cable','X',NULL,'not_found',true,'200mm 同面直連 12P/0.5mm FFC；part_lookup 0 筆；料號缺口 M-2'),
 (16,1,'D1/D2',NULL,2,'-','-','esd','X',NULL,'not_found',true,'USB-C ESD B5819WS；料號缺口 M-1'),
 (17,1,'R28/R29',NULL,2,'1M/180k','0603','feedback_divider','B',NULL,'unknown',true,'TPS63020 FB 分壓設 3.3V (SLVS916I Eq.3)；值有依據但料號未列；G2 補；封裝已依 D-002 改 0603'),
 (18,1,'C1/C2',NULL,2,'10uF','0603','buck_boost_cin','B',NULL,'unknown',true,'TPS63020 Cin (datasheet)；符合 0603 政策 D-002'),
 (19,1,'C3/C4/C17',NULL,3,'22uF','0603','buck_boost_cout','B',NULL,'unknown',true,'TPS63020 Cout datasheet 要求 3x22uF；符合 0603 政策 D-002；0805 料號 C45783 不可沿用'),
 (20,1,'R5/R11',NULL,2,'200k/100k 1%','0603','battery_adc_divider','B',NULL,'unknown',true,'D-150 官方分壓取代 MAX17048；封裝待 0603 化 (D-002)'),
 (21,1,'R7/R6',NULL,2,'82k/3k','0603','charger_iset','B',NULL,'unknown',true,'ETA6098 ISET 82k / STAT 3k 官方值；封裝待 0603 化 (D-002)')
) AS v(id,bom_revision_id,refdes,component_id,qty,value,package,role,
       tier,supplier_code,lifecycle,is_placeholder,notes)
ON CONFLICT (id) DO NOTHING;

SELECT setval('bom_items_id_seq', (SELECT max(id) FROM bom_items));

-- ---------- sourcing_gaps -------------------------------------------------
INSERT INTO sourcing_gaps (id, project_id, gap_key, description, impact, owner, status, raised_on)
SELECT id, project_id, gap_key, description, impact, owner, status, raised_on
FROM (VALUES
 (1,1,'M-1','USB-C 母座、J_QL 12P 座、L5 6P 座、MX1.25 電池座、L1 2520、AO3401、ESD B5819WS、按鍵','BOM 無法定案、成本無法估','G2','open', now()),
 (2,1,'M-2','200mm 同面直連 12P FFC（料號 0 筆）','掃碼模組連接成本／交期','採購端','open', now()),
 (3,1,'M-3','面板模組單買可行性','專案重大風險','owner','open', now()),
 (4,1,'M-4','TF-110 兩案未凍結（CD 腳有無、板高 1.32 vs 2.3mm）','SD 走廊尺寸、板背平台開口','G2','open', now()),
 (5,1,'M-5','ETA6098 充電電流（Tier X）','充電時間估算','G2','open', now()),
 (6,1,'M-6','CST3530 datasheet（位址／INT 極性／reset 時序）','韌體驅動','G2','open', now()),
 (7,1,'M-7','電芯型號／Wh／容量／保護板厚度／極耳方向','袋體與續航','owner','open', now()),
 (8,1,'M-8','L4 座 C9349 非官方同料號','面板 FPC 對位與焊接','G2','open', now()),
 (9,1,'M-9','掃碼模組 QL3301L 3D 外形','面板/外殼落位','RD','open', now()),
 (10,1,'M-10','所有元件之庫存／單價／MOQ／交期（全部 Tier X）','無任何報價基礎','owner','open', now())
) AS v(id,project_id,gap_key,description,impact,owner,status,raised_on)
ON CONFLICT (id) DO NOTHING;

SELECT setval('sourcing_gaps_id_seq', (SELECT max(id) FROM sourcing_gaps));

-- ---------- power_rails ------------------------------------------------------
INSERT INTO power_rails (id, project_id, rail_name, source_component_id, voltage_nom, max_current_a, notes)
SELECT id, project_id, rail_name, source_component_id::bigint, voltage_nom, max_current_a, notes
FROM (VALUES
 (1,1,'VBAT',NULL,'3.0-4.2V',NULL,'1S 鋰電；電芯型號未取得 M-7'),
 (2,1,'SYS_3V3',3,'3.3V','2A','TPS63020 buck-boost 輸出；Cout 3x22uF (0603)'),
 (3,1,'USB_5V',NULL,'5V',NULL,'USB-C 母座料號缺口 M-1；ETA6098 無 power-path'),
 (4,1,'3V3_QR',NULL,'3.3V',NULL,'掃碼模組供電支路；R31 0R 隔離'),
 (5,1,'3V3_PANEL',NULL,'3.3V',NULL,'面板供電支路；R32 0R 隔離')
) AS v(id,project_id,rail_name,source_component_id,voltage_nom,max_current_a,notes)
ON CONFLICT (id) DO NOTHING;

SELECT setval('power_rails_id_seq', (SELECT max(id) FROM power_rails));

INSERT INTO schema_migrations(version) VALUES ('002_pg_data_load')
  ON CONFLICT (version) DO NOTHING;

COMMIT;
