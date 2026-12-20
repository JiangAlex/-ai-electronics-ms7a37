// Demo step 3: open the page, place parts by LCSC code, set designators, read pins back.
const { page, plan } = __CLI__.args;              // plan: [{ref, code, x, y, rot}]
await eda.dmt_EditorControl.openDocument(page);
if (eda.dmt_EditorControl.waitForDocumentReady) await eda.dmt_EditorControl.waitForDocumentReady(page, 30000);
const out = [];
for (const p of plan) {
  const dev = await eda.lib_Device.getByLcscIds(p.code);
  if (!dev) throw new Error(`${p.ref}: ${p.code} not found in library`);
  const c = await eda.sch_PrimitiveComponent.create(dev, p.x, p.y, undefined, p.rot || 0, false, true, true);
  const id = c.getState_PrimitiveId();
  await eda.sch_PrimitiveComponent.modify(id, { designator: p.ref });
  const pins = await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(id);
  out.push({ ref: p.ref, code: p.code, id, x: p.x, y: p.y,
    pins: pins.map(q => ({ num: q.getState_PinNumber(), name: q.getState_PinName(), x: q.getState_X(), y: q.getState_Y() })) });
}
return out;
