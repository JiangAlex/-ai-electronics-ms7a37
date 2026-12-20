// Step 2: open schematic page, place parts from the EasyEDA system library by LCSC code, read pins.
const page = __CLI__.args.page;
await eda.dmt_EditorControl.openDocument(page);
if (eda.dmt_EditorControl.waitForDocumentReady) await eda.dmt_EditorControl.waitForDocumentReady(page, 30000);

const plan = [
  { ref: "U1", code: "C2848306", x: 400, y: 300 },   // SHT40-AD1B-R3
  { ref: "C1", code: "C1525",    x: 200, y: 300 },   // 100nF 0402 (Basic)
  { ref: "R1", code: "C25905",   x: 650, y: 420 },   // 5.1k 0402 (Basic) SDA pull-up
  { ref: "R2", code: "C25905",   x: 750, y: 420 },   // 5.1k 0402 (Basic) SCL pull-up
];
const out = [];
for (const p of plan) {
  const dev = await eda.lib_Device.getByLcscIds(p.code);
  if (!dev) { out.push({ ref: p.ref, code: p.code, error: "device not found" }); continue; }
  try {
    const c = await eda.sch_PrimitiveComponent.create(dev, p.x, p.y, undefined, 0, false, true, true);
    const id = c.getState_PrimitiveId();
    const pins = await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(id);
    out.push({ ref: p.ref, code: p.code, id, name: dev.name,
      designator: c.getState_Designator ? c.getState_Designator() : undefined,
      pins: (pins || []).map(q => ({ num: q.getState_PinNumber(), name: q.getState_PinName(),
                                    x: q.getState_X(), y: q.getState_Y() })) });
  } catch (e) { out.push({ ref: p.ref, code: p.code, error: String(e) }); }
}
return out;
