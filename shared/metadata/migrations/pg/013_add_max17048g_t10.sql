-- 013_add_max17048g_t10.sql (PostgreSQL only)
-- G1／D-024 選定 MAX17048G+T10（C2682616，DFN-8-EP 2x2）。庫內 C2682616 原掛在舊元件 MAXIM-MAX17048
-- （TQFN-12、obsolete），與官方元件庫（2026-12-23 查詢）不符。
-- 做法：新增正確的元件，把 C2682616 的連結移過去；舊元件保留為歷史資料，不刪除。
-- 舊元件 id=2 沒有被 bom_items、module_components 引用（2026-12-23 查證）。可安全重跑。
BEGIN;

INSERT INTO components(component_key, manufacturer_id, mpn, description, component_type, package, value,
                       voltage_rating, lifecycle_status, supplier_part_code, mpn_confidence, source_tier)
SELECT 'MAXIM-MAX17048G-T10', m.id, 'MAX17048G+T10',
       '1-cell ModelGauge battery fuel gauge, I2C 0x6C, Iq 3 uA, 8-lead TDFN-EP 2x2 (G1 selected, D-024)',
       'ic', 'DFN-8-EP(2x2)', NULL, NULL, 'unknown', 'C2682616', 'confirmed', 'A'
  FROM manufacturers m WHERE m.name = 'Analog Devices / Maxim'
ON CONFLICT DO NOTHING;

UPDATE supplier_parts
   SET component_id = (SELECT id FROM components WHERE component_key = 'MAXIM-MAX17048G-T10'),
       note = 'EasyEDA system library lookup 2026-12-23; pseudo_code=false; moved from MAXIM-MAX17048 (TQFN-12, obsolete) by 013'
 WHERE supplier = 'LCSC' AND supplier_code = 'C2682616'
   AND component_id = (SELECT id FROM components WHERE component_key = 'MAXIM-MAX17048')
   AND EXISTS (SELECT 1 FROM components WHERE component_key = 'MAXIM-MAX17048G-T10');

UPDATE components SET supplier_part_code = NULL
 WHERE component_key = 'MAXIM-MAX17048' AND supplier_part_code = 'C2682616';

INSERT INTO schema_migrations(version) VALUES ('013_add_max17048g_t10') ON CONFLICT DO NOTHING;

COMMIT;
