// Step 6: move parts away from the outline, clear routing, re-route, DRC, save.
const place = __CLI__.args.place;   // {designator: [x, y]} in mil, cartesian (board y from 0 to -827)
const log = [];
const ids = await eda.pcb_PrimitiveComponent.getAllPrimitiveId();
for (const id of ids) {
  const c = await eda.pcb_PrimitiveComponent.get(id);
  const d = c.getState_Designator();
  if (place[d]) {
    try { await eda.pcb_PrimitiveComponent.modify(id, { x: place[d][0], y: place[d][1] }); log.push({ [d]: "moved" }); }
    catch (e) { log.push({ [d]: String(e) }); }
  }
}
try { log.push({ clearRouting: await eda.pcb_Document.clearRouting() }); } catch (e) { log.push({ clearRouting: String(e) }); }
try { const r = await eda.pcb_Document.autoRouting(); log.push({ autoRouting: JSON.stringify(r) }); }
catch (e) { log.push({ autoRouting: String(e) }); }
const lines = await eda.pcb_PrimitiveLine.getAllPrimitiveId();
const rats = await eda.pcb_Document.getRatlines();
log.push({ tracks: lines.length, ratlines: rats && rats.total, ratNets: rats && (rats.items || []).map(r => r.net) });
log.push({ drcPass: await eda.pcb_Drc.check(false, false, false) });
const detail = await eda.pcb_Drc.check(false, false, true);
const summary = [];
for (const cat of detail || []) for (const sub of cat.list || []) summary.push(`${cat.name} / ${sub.name}: ${sub.count ?? (sub.list || []).length}`);
log.push({ drcSummary: summary });
log.push({ saved: await eda.pcb_Document.save() });
return log;
