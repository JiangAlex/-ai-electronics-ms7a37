// Step 5: auto-route, DRC, ratline / track counts, save.
const log = [];
const count = async () => {
  let lines = [], rats = null;
  try { lines = await eda.pcb_PrimitiveLine.getAllPrimitiveId(); } catch (e) { log.push({ lines: String(e) }); }
  try { const r = await eda.pcb_Document.getRatlines(); rats = Array.isArray(r) ? r.length : r; } catch (e) { rats = String(e); }
  return { tracks: (lines || []).length, ratlines: rats };
};
log.push({ before: await count() });
try {
  const r = await eda.pcb_Document.autoRouting();
  log.push({ autoRouting: JSON.stringify(r).slice(0, 600) });
} catch (e) { log.push({ autoRouting: String(e) }); }
log.push({ after: await count() });
try { log.push({ drcPass: await eda.pcb_Drc.check(false, false, false) }); } catch (e) { log.push({ drc: String(e) }); }
try {
  const detail = await eda.pcb_Drc.check(false, false, true);
  log.push({ drcDetail: JSON.stringify(detail).slice(0, 1200) });
} catch (e) { log.push({ drcDetail: String(e) }); }
try { log.push({ saved: await eda.pcb_Document.save() }); } catch (e) { log.push({ save: String(e) }); }
return log;
