PRAGMA foreign_keys=OFF;
BEGIN TRANSACTION;
CREATE TABLE schema_migrations (
  version    TEXT PRIMARY KEY,
  applied_at TEXT NOT NULL DEFAULT (datetime('now'))
);
INSERT INTO schema_migrations VALUES('001_core','2026-12-19 14:27:50');
INSERT INTO schema_migrations VALUES('003_bom_and_sourcing','2026-12-19 14:53:13');
INSERT INTO schema_migrations VALUES('002_seed_reference','2026-12-19 14:53:29');
INSERT INTO schema_migrations VALUES('005_fix_data_errors','2026-12-19 14:53:37');
INSERT INTO schema_migrations VALUES('006_dedupe_and_constrain_bom','2026-12-19 14:53:46');
INSERT INTO schema_migrations VALUES('007_dedupe_expr_index','2026-12-19 14:53:51');
CREATE TABLE projects (
  id          INTEGER PRIMARY KEY,
  project_key TEXT NOT NULL UNIQUE,
  name        TEXT NOT NULL,
  status      TEXT NOT NULL DEFAULT 'active',
  root_path   TEXT NOT NULL,
  created_at  TEXT NOT NULL DEFAULT (datetime('now')),
  updated_at  TEXT NOT NULL DEFAULT (datetime('now'))
);
INSERT INTO projects VALUES(1,'esp32s3-barcode-scanner','ESP32-S3 Barcode Scanner','active','projects/esp32s3-barcode-scanner','2026-12-19 14:27:57','2026-12-19 14:27:57');
CREATE TABLE manufacturers (
  id   INTEGER PRIMARY KEY,
  name TEXT NOT NULL UNIQUE,
  url  TEXT
);
INSERT INTO manufacturers VALUES(1,'Espressif','https://www.espressif.com');
INSERT INTO manufacturers VALUES(2,'Analog Devices / Maxim','https://www.analog.com');
INSERT INTO manufacturers VALUES(3,'Texas Instruments','https://www.ti.com');
INSERT INTO manufacturers VALUES(4,'Samsung Electro-Mechanics','https://www.samsungsem.com');
INSERT INTO manufacturers VALUES(5,'Yageo','https://www.yageo.com');
INSERT INTO manufacturers VALUES(6,'LCSC','https://www.lcsc.com');
INSERT INTO manufacturers VALUES(7,'Coilcraft','https://www.coilcraft.com');
INSERT INTO manufacturers VALUES(8,'MDD','https://www.mddchina.com');
INSERT INTO manufacturers VALUES(9,'XUNPU','https://www.xunpu.com');
INSERT INTO manufacturers VALUES(10,'LCKELEC','https://www.lckelec.com');
INSERT INTO manufacturers VALUES(11,'ETA (Everest Semiconductor)','https://www.everest-semi.com');
CREATE TABLE components (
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
  created_at       TEXT NOT NULL DEFAULT (datetime('now')), supplier_part_code TEXT, mpn_confidence TEXT DEFAULT 'unknown', source_tier TEXT DEFAULT 'X',
  UNIQUE (manufacturer_id, mpn)
);
INSERT INTO components VALUES(1,'ESPRESSIF-ESP32-S3-WROOM-1-N16R8',1,'ESP32-S3-WROOM-1-N16R8','Wi-Fi + BLE 5 module, ESP32-S3, 16MB flash / 8MB Octal PSRAM','module','SMD-76P','-','3.3','active','2026-12-19 14:27:57','C2913202','confirmed','A');
INSERT INTO components VALUES(2,'MAXIM-MAX17048',2,'MAX17048','1S Li-ion battery fuel gauge, I2C','ic','TQFN-12','-','3.6','obsolete','2026-12-19 14:27:57','C2682616','confirmed','A');
INSERT INTO components VALUES(3,'TI-TPS63020',3,'TPS63020','Buck-boost converter, 1.8-5.5V in, 3.3V/2A out, fixed','ic','VSON-10','-','5.5','unknown','2026-12-19 14:27:57','C15483','confirmed','A');
INSERT INTO components VALUES(4,'SAMSUNG-CL21A226MAQNNNE',4,'CL21A226MAQNNNE','MLCC 22uF 25V X5R 0603','capacitor','0603','22uF','25V','unknown','2026-12-19 14:27:57',NULL,'unknown','X');
INSERT INTO components VALUES(5,'SAMSUNG-CL10A106MQ8NNNC',4,'CL10A106MQ8NNNC','MLCC 10uF 16V X5R 0603','capacitor','0603','10uF','16V','unknown','2026-12-19 14:27:57',NULL,'unknown','X');
INSERT INTO components VALUES(6,'SAMSUNG-CL10B104KB8NNNC',4,'CL10B104KB8NNNC','MLCC 100nF 50V X7R 0603','capacitor','0603','100nF','50V','unknown','2026-12-19 14:27:57',NULL,'unknown','X');
INSERT INTO components VALUES(7,'ETA-ETA6098D3K',11,'ETA6098D3K','USB Li-ion charger, TDFN-10-EP 3x3, no power-path','ic','TDFN-10-EP','-','6.5','unknown','2026-12-19 14:53:29',NULL,'unknown','A');
INSERT INTO components VALUES(8,'COILCRAFT-XFL4020-152MEC',7,'XFL4020-152MEC','Power inductor 1.5uH, Isat 4.1A@10%, DCR 14.4mOhm, 4x4mm','inductor','4020','1.5uH','-','unknown','2026-12-19 14:53:29',NULL,'unknown','A');
INSERT INTO components VALUES(9,'MDD-S8050',8,'S8050','NPN transistor, SOT-23','transistor','SOT-23','-','-','unknown','2026-12-19 14:53:29',NULL,'unknown','A');
INSERT INTO components VALUES(10,'XUNPU-TF-110',9,'TF-110','microSD card socket, side-insert 10P, height 1.32mm, NO card-detection pin','connector','SMD-10P','-','-','unknown','2026-12-19 14:53:29',NULL,'unknown','A');
INSERT INTO components VALUES(11,'LCKELEC-LCK-TF-110H2309-WLG',10,'LCK-TF-110H2309-WLG','microSD card socket, side-insert 10P, height 2.3mm, HAS card-detection pin','connector','SMD-10P','-','-','unknown','2026-12-19 14:53:29',NULL,'unknown','A');
CREATE TABLE component_versions (
  id            INTEGER PRIMARY KEY,
  component_id  INTEGER NOT NULL REFERENCES components(id) ON DELETE CASCADE,
  version_label TEXT NOT NULL,
  released_on   TEXT,
  notes         TEXT,
  is_current    INTEGER NOT NULL DEFAULT 0 CHECK (is_current IN (0,1))
);
CREATE TABLE documents (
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
INSERT INTO documents VALUES(1,'datasheet_espressif_esp32-s3-wroom-1_n16r8_v1.4','datasheet','pdf','shared/reference/datasheets/datasheet_espressif_esp32-s3-wroom-1_n16r8_v1.4.pdf','datasheet_espressif_esp32-s3-wroom-1_n16r8_v1.4.pdf','Espressif','ESP32-S3-WROOM-1-N16R8','v1.4',NULL,NULL,NULL,NULL,NULL,1,NULL,'Module datasheet; 16MB flash / 8MB Octal PSRAM variant');
INSERT INTO documents VALUES(2,'datasheet_analog-devices_max17048_slvs','datasheet','pdf','shared/reference/datasheets/datasheet_analog-devices_max17048_slvs.pdf','datasheet_analog-devices_max17048_slvs.pdf','Analog Devices / Maxim','MAX17048','SLVS873',NULL,NULL,NULL,NULL,NULL,1,NULL,'Battery fuel gauge; true pinout VDD/CTG/CELL/GND/ALRT/QSTRT/SCL/SDA + EP');
INSERT INTO documents VALUES(3,'datasheet_ti_tps63020_slvs916i','datasheet','pdf','shared/reference/datasheets/datasheet_ti_tps63020_slvs916i.pdf','datasheet_ti_tps63020_slvs916i.pdf','Texas Instruments','TPS63020','SLVS916I',NULL,NULL,NULL,NULL,NULL,1,NULL,'Buck-boost; output cap sizing per SLVS916I 8.2.2.3');
INSERT INTO documents VALUES(4,'datasheet_samsung_cl21a226maqnnne_r01','datasheet','pdf','shared/reference/datasheets/datasheet_samsung_cl21a226maqnnne_r01.pdf','datasheet_samsung_cl21a226maqnnne_r01.pdf','Samsung Electro-Mechanics','CL21A226MAQNNNE','R01',NULL,NULL,NULL,NULL,NULL,1,NULL,'22uF 25V X5R 0603 MLCC; DC-bias derating per Product Manual 2-7.1');
CREATE TABLE datasheets (
  id                  INTEGER PRIMARY KEY,
  document_id         INTEGER NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
  component_id        INTEGER NOT NULL REFERENCES components(id) ON DELETE CASCADE,
  component_version_id INTEGER REFERENCES component_versions(id),
  doc_version_label   TEXT,
  UNIQUE (document_id, component_id)
);
INSERT INTO datasheets VALUES(1,1,1,NULL,'v1.4');
INSERT INTO datasheets VALUES(2,2,2,NULL,'SLVS873');
INSERT INTO datasheets VALUES(3,3,3,NULL,'SLVS916I');
INSERT INTO datasheets VALUES(4,4,4,NULL,'R01');
CREATE TABLE modules (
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
INSERT INTO modules VALUES(1,'power.esp32s3_core','ESP32-S3 Core Power Block','v0.1','WROOM-1 supply rails: 3V3 buck-boost + bulk/decoupling per 0603 policy','draft','electronics',NULL,'2026-12-19 14:27:57','2026-12-19 14:27:57');
CREATE TABLE module_ports (
  id          INTEGER PRIMARY KEY,
  module_id   INTEGER NOT NULL REFERENCES modules(id) ON DELETE CASCADE,
  port_name   TEXT NOT NULL,
  direction   TEXT NOT NULL,
  net_type    TEXT,
  description TEXT,
  UNIQUE (module_id, port_name)
);
INSERT INTO module_ports VALUES(1,1,'VIN','in','pwr','Main input (BAT or USB 5V)');
INSERT INTO module_ports VALUES(2,1,'SYS_3V3','out','pwr','System 3.3V rail to module');
INSERT INTO module_ports VALUES(3,1,'GND','bidir','gnd','Ground');
CREATE TABLE module_components (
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
INSERT INTO module_components VALUES(1,1,4,'C1',1,'bulk','22uF',NULL);
INSERT INTO module_components VALUES(2,1,6,'C2',1,'decoupling','100nF',NULL);
CREATE TABLE project_modules (
  id              INTEGER PRIMARY KEY,
  project_id      INTEGER NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
  module_id       INTEGER NOT NULL REFERENCES modules(id),
  instance_name   TEXT NOT NULL,
  module_revision TEXT,
  notes           TEXT,
  UNIQUE (project_id, instance_name)
);
INSERT INTO project_modules VALUES(1,1,1,'U1','v0.1',NULL);
CREATE TABLE artifact_relations (
  id            INTEGER PRIMARY KEY,
  from_kind     TEXT NOT NULL,
  from_id       TEXT NOT NULL,
  to_kind       TEXT NOT NULL,
  to_id         TEXT NOT NULL,
  relation_type TEXT NOT NULL,
  notes         TEXT,
  UNIQUE (from_kind, from_id, to_kind, to_id, relation_type)
);
CREATE TABLE component_relations (
  id                INTEGER PRIMARY KEY,
  from_component_id INTEGER NOT NULL REFERENCES components(id) ON DELETE CASCADE,
  to_component_id   INTEGER NOT NULL REFERENCES components(id) ON DELETE CASCADE,
  relation_type     TEXT NOT NULL,
  notes             TEXT
);
CREATE TABLE supplier_parts (
  id              INTEGER PRIMARY KEY,
  component_id    INTEGER NOT NULL REFERENCES components(id) ON DELETE CASCADE,
  supplier        TEXT NOT NULL,          -- LCSC / JLCPCB / MPN-direct / ...
  supplier_code   TEXT NOT NULL,          -- C2913202
  supplier_url    TEXT,
  is_pseudo       INTEGER NOT NULL DEFAULT 0 CHECK (is_pseudo IN (0,1)),
  -- C99xxxxxxx are EasyEDA community pseudo codes: NOT real orderable parts.
  note            TEXT,
  UNIQUE (component_id, supplier, supplier_code)
);
INSERT INTO supplier_parts VALUES(1,1,'LCSC','C2913202',NULL,0,'Extended Part; 換料費未查');
INSERT INTO supplier_parts VALUES(2,3,'LCSC','C15483',NULL,0,NULL);
INSERT INTO supplier_parts VALUES(3,2,'LCSC','C2682616',NULL,0,'D-150 已從 BOM 移除');
INSERT INTO supplier_parts VALUES(4,7,'LCSC','C3033061',NULL,0,'C9900019383 為偽編號不可用');
INSERT INTO supplier_parts VALUES(5,8,'LCSC','C3033018',NULL,0,'TI 建議之 XFL4020-152ML 本庫無對應');
INSERT INTO supplier_parts VALUES(6,9,'LCSC','C139514',NULL,0,'韌體關機鎖存用途');
INSERT INTO supplier_parts VALUES(7,10,'LCSC','C266613',NULL,0,'無 CD 腳；板高 1.32mm；Q-P3 未凍結');
INSERT INTO supplier_parts VALUES(8,11,'LCSC','C50380695',NULL,0,'有 CD 腳；板高 2.3mm；Q-P3 未凍結');
CREATE TABLE bom_revisions (
  id            INTEGER PRIMARY KEY,
  project_id    INTEGER NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
  revision      TEXT NOT NULL,           -- v0.1, v0.2 ...
  board_name    TEXT NOT NULL,           -- main / panel / scanner
  source_doc    TEXT,                    -- path of the markdown draft or exported CSV
  status        TEXT NOT NULL DEFAULT 'draft', -- draft/reviewed/released
  created_at    TEXT NOT NULL DEFAULT (datetime('now')),
  UNIQUE (project_id, revision, board_name)
);
INSERT INTO bom_revisions VALUES(1,1,'v0.1','main','/home/alex_chiang/ai-electronics/projects/esp32s3-barcode-scanner/07_manufacturing/drafts/manufacturing_g1_bom_v0.1_20261212.md','draft','2026-12-19 14:53:29');
CREATE TABLE sourcing_gaps (
  id            INTEGER PRIMARY KEY,
  project_id    INTEGER NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
  gap_key       TEXT NOT NULL,           -- M-1 .. M-10
  description   TEXT NOT NULL,
  impact        TEXT,
  owner         TEXT,                    -- G2 / manufacturing / owner
  status        TEXT NOT NULL DEFAULT 'open', -- open/closed/deferred
  raised_on     TEXT NOT NULL DEFAULT (datetime('now')),
  UNIQUE (project_id, gap_key)
);
INSERT INTO sourcing_gaps VALUES(1,1,'M-1','USB-C 母座、J_QL 12P 座、L5 6P 座、MX1.25 電池座、L1 2520、AO3401、ESD B5819WS、按鍵','BOM 無法定案、成本無法估','G2','open','2026-12-19 14:53:29');
INSERT INTO sourcing_gaps VALUES(2,1,'M-2','200mm 同面直連 12P FFC（料號 0 筆）','掃碼模組連接成本／交期','採購端','open','2026-12-19 14:53:29');
INSERT INTO sourcing_gaps VALUES(3,1,'M-3','面板模組單買可行性','專案重大風險','owner','open','2026-12-19 14:53:29');
INSERT INTO sourcing_gaps VALUES(4,1,'M-4','TF-110 兩案未凍結（CD 腳有無、板高 1.32 vs 2.3mm）','SD 走廊尺寸、板背平台開口','G2','open','2026-12-19 14:53:29');
INSERT INTO sourcing_gaps VALUES(5,1,'M-5','ETA6098 充電電流（Tier X）','充電時間估算','G2','open','2026-12-19 14:53:29');
INSERT INTO sourcing_gaps VALUES(6,1,'M-6','CST3530 datasheet（位址／INT 極性／reset 時序）','韌體驅動','G2','open','2026-12-19 14:53:29');
INSERT INTO sourcing_gaps VALUES(7,1,'M-7','電芯型號／Wh／容量／保護板厚度／極耳方向','袋體與續航','owner','open','2026-12-19 14:53:29');
INSERT INTO sourcing_gaps VALUES(8,1,'M-8','L4 座 C9349 非官方同料號','面板 FPC 對位與焊接','G2','open','2026-12-19 14:53:29');
INSERT INTO sourcing_gaps VALUES(9,1,'M-9','掃碼模組 QL3301L 3D 外形','面板/外殼落位','RD','open','2026-12-19 14:53:29');
INSERT INTO sourcing_gaps VALUES(10,1,'M-10','所有元件之庫存／單價／MOQ／交期（全部 Tier X）','無任何報價基礎','owner','open','2026-12-19 14:53:29');
CREATE TABLE power_rails (
  id            INTEGER PRIMARY KEY,
  project_id    INTEGER NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
  rail_name     TEXT NOT NULL,           -- SYS_3V3, VBAT, USB_5V, 3V3_PANEL
  source_component_id INTEGER REFERENCES components(id),
  voltage_nom   TEXT,
  max_current_a TEXT,
  notes         TEXT,
  UNIQUE (project_id, rail_name)
);
INSERT INTO power_rails VALUES(1,1,'VBAT',NULL,'3.0-4.2V',NULL,'1S 鋰電；電芯型號未取得 M-7');
INSERT INTO power_rails VALUES(2,1,'SYS_3V3',3,'3.3V','2A','TPS63020 buck-boost 輸出；Cout 3x22uF (0603)');
INSERT INTO power_rails VALUES(3,1,'USB_5V',NULL,'5V',NULL,'USB-C 母座料號缺口 M-1；ETA6098 無 power-path');
INSERT INTO power_rails VALUES(4,1,'3V3_QR',NULL,'3.3V',NULL,'掃碼模組供電支路；R31 0R 隔離');
INSERT INTO power_rails VALUES(5,1,'3V3_PANEL',NULL,'3.3V',NULL,'面板供電支路；R32 0R 隔離');
CREATE TABLE IF NOT EXISTS "bom_items" (
  id             INTEGER PRIMARY KEY,
  bom_revision_id INTEGER NOT NULL REFERENCES bom_revisions(id) ON DELETE CASCADE,
  refdes         TEXT,
  component_id   INTEGER REFERENCES components(id),
  qty            INTEGER NOT NULL DEFAULT 1,
  value          TEXT,
  package        TEXT,
  role           TEXT,
  tier           TEXT NOT NULL DEFAULT 'X',
  supplier_code  TEXT,
  lifecycle      TEXT,
  is_placeholder INTEGER NOT NULL DEFAULT 0 CHECK (is_placeholder IN (0,1)),
  notes          TEXT
);
INSERT INTO bom_items VALUES(1,1,'U1',1,1,'-','SMD 25.5x18mm','mcu_module','A','C2913202','active',0,'天線在模組內；Extended Part 換料費未查');
INSERT INTO bom_items VALUES(2,1,'U2',3,1,'-','VSON-14-EP 3x4','buck_boost','A','C15483','active',0,'3.3V/2A；距袋投影無 8mm 硬要求');
INSERT INTO bom_items VALUES(3,1,'U3',7,1,'-','TDFN-10-EP 3x3','charger','A','C3033061','active',0,'距袋體投影 >=8.0mm (D-187)；無 power-path；充電電流 Tier X');
INSERT INTO bom_items VALUES(4,1,'L3',8,1,'1.5uH','4020','inductor','A','C3033018','active',0,'Isat 4.1A vs IPEAK 0.833A (裕度 4.9x)');
INSERT INTO bom_items VALUES(5,1,'Q3',9,1,'-','SOT-23','transistor','A','C139514','active',0,'DLED 是否實作待裁 (Q-E11)；位號將於 G2 重編 (Q-E5)');
INSERT INTO bom_items VALUES(6,1,'J_SD',10,1,'-','SMD','sd_socket','A','C266613','active',0,'候選 1/2；無 CD 腳、板高 1.32mm；原廠 drawing 未取得 Q-P3 未凍結');
INSERT INTO bom_items VALUES(7,1,'J_SD',11,1,'-','SMD','sd_socket','A','C50380695','active',0,'候選 2/2；有 CD 腳、板高 2.3mm；原廠 drawing 未取得 Q-P3 未凍結');
INSERT INTO bom_items VALUES(8,1,'L1',NULL,1,'2.2uH/1.9A','2520','inductor','X',NULL,'not_found',1,'charger 電感；料號缺口 M-1；D-148 回 BOM');
INSERT INTO bom_items VALUES(9,1,'Q1/Q2',NULL,2,'-','SOT-23','mosfet','X',NULL,'not_found',1,'AO3401 charger 切換；料號缺口 M-1；位號將於 G2 重編 Q-E5');
INSERT INTO bom_items VALUES(10,1,'J1',NULL,1,'-','SMD 16P','usb_c_receptacle','X',NULL,'not_found',1,'USB-C 母座；料號缺口 M-1；外型須 G2 取得');
INSERT INTO bom_items VALUES(11,1,'J_BAT',NULL,1,'-','MX1.25 2P','battery_connector','X',NULL,'not_found',1,'料號缺口 M-1');
INSERT INTO bom_items VALUES(12,1,'SW1-SW4',NULL,4,'-','-','switch','X',NULL,'not_found',1,'BOOT/RESET/掃描/滑動電源；料號缺口 M-1');
INSERT INTO bom_items VALUES(13,1,'J_QL',NULL,1,'-','SMD 12P 0.5mm','fpc_socket','X',NULL,'not_found',1,'QL3301L 板端接頭；僅偽編號 C9900036520/C9900000203 不可用；料號缺口 M-1');
INSERT INTO bom_items VALUES(14,1,'L5',NULL,1,'-','SMD 6P 0.5mm','fpc_socket','X',NULL,'not_found',1,'觸控 FPC 座；僅偽編號不可用；D-156 待 electronics 於 G2 複核');
INSERT INTO bom_items VALUES(15,1,'FFC',NULL,1,'200mm 12P','FPC','fpc_cable','X',NULL,'not_found',1,'200mm 同面直連 12P/0.5mm FFC；part_lookup 0 筆；料號缺口 M-2');
INSERT INTO bom_items VALUES(16,1,'D1/D2',NULL,2,'-','-','esd','X',NULL,'not_found',1,'USB-C ESD B5819WS；料號缺口 M-1');
INSERT INTO bom_items VALUES(17,1,'R28/R29',NULL,2,'1M/180k','0603','feedback_divider','B',NULL,'unknown',1,'TPS63020 FB 分壓設 3.3V (SLVS916I Eq.3)；值有依據但料號未列；G2 補；封裝已依 D-002 改 0603');
INSERT INTO bom_items VALUES(18,1,'C1/C2',NULL,2,'10uF','0603','buck_boost_cin','B',NULL,'unknown',1,'TPS63020 Cin (datasheet)；符合 0603 政策 D-002');
INSERT INTO bom_items VALUES(19,1,'C3/C4/C17',NULL,3,'22uF','0603','buck_boost_cout','B',NULL,'unknown',1,'TPS63020 Cout datasheet 要求 3x22uF；符合 0603 政策 D-002；0805 料號 C45783 不可沿用');
INSERT INTO bom_items VALUES(20,1,'R5/R11',NULL,2,'200k/100k 1%','0603','battery_adc_divider','B',NULL,'unknown',1,'D-150 官方分壓取代 MAX17048；封裝待 0603 化 (D-002)');
INSERT INTO bom_items VALUES(21,1,'R7/R6',NULL,2,'82k/3k','0603','charger_iset','B',NULL,'unknown',1,'ETA6098 ISET 82k / STAT 3k 官方值；封裝待 0603 化 (D-002)');
CREATE INDEX idx_components_type    ON components(component_type);
CREATE INDEX idx_components_package ON components(package);
CREATE INDEX idx_compver_component ON component_versions(component_id, is_current);
CREATE INDEX idx_documents_kind   ON documents(kind);
CREATE INDEX idx_documents_partno ON documents(part_number);
CREATE INDEX idx_datasheets_component ON datasheets(component_id);
CREATE INDEX idx_rel_from ON artifact_relations(from_kind, from_id);
CREATE INDEX idx_rel_to   ON artifact_relations(to_kind, to_id);
CREATE INDEX idx_supplier_parts_code ON supplier_parts(supplier_code);
CREATE UNIQUE INDEX uq_bom_items_logical
  ON bom_items(bom_revision_id, refdes, COALESCE(supplier_code,''));
CREATE INDEX idx_bom_items_rev  ON bom_items(bom_revision_id);
CREATE INDEX idx_bom_items_comp ON bom_items(component_id);
COMMIT;
