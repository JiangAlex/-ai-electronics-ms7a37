// place.js — step 1 of tools/scripts/sch_draw.py (Kiro 2026-12-11). Place the parts of one block
// and return where EasyEDA put every pin, so the router can work with the real positions.
// args = { page, parts: [{ ref, code, x, y, rot }] }   (SCH units = 10 mil, y up, rot clockwise)
const A = __CLI__.args;
const num = (v, what) => { const n = Number(v); if (v === "" || v === null || v === undefined || !Number.isFinite(n)) throw new Error(`${what} is not a number: ${JSON.stringify(v)}`); return n; };
for (const p of A.parts || []) { p.x = num(p.x, `${p.ref}.x`); p.y = num(p.y, `${p.ref}.y`); p.rot = p.rot === undefined ? 0 : num(p.rot, `${p.ref}.rot`); p.code = String(p.code).trim(); }
async function openPage(uuid) {
  for (let i = 0; i < 40; i++) {
    try { await eda.dmt_EditorControl.openDocument(uuid); await eda.sch_PrimitiveComponent.getAll(); return; }
    catch (e) { if (i === 39) throw new Error(`page ${uuid} did not become active: ${e}`); }
    await new Promise(r => setTimeout(r, 500));
  }
}
await openPage(A.page);
const existing = new Set((await eda.sch_PrimitiveComponent.getAll()).map(c => c.getState_Designator && c.getState_Designator()).filter(Boolean));
const placed = [];
for (const p of A.parts) {
  if (existing.has(p.ref)) throw new Error(`${p.ref} is already on the page (clear that block first)`);
  const dev = await eda.lib_Device.getByLcscIds(p.code);
  if (!dev) throw new Error(`${p.ref}: ${p.code} not found in the library`);
  const c = await eda.sch_PrimitiveComponent.create(dev, p.x, p.y, undefined, p.rot, false, true, true);
  if (!c) throw new Error(`${p.ref}: create failed`);
  const id = c.getState_PrimitiveId();
  await eda.sch_PrimitiveComponent.modify(id, { designator: p.ref });
  // 2026-12-15 (Redmine #155): report what was actually placed, so a wrong code (10 kΩ vs 100 kΩ) is visible
  const d0 = Array.isArray(dev) ? dev[0] : dev;
  const desc = String((d0 && d0.description) || "");
  const key = desc.match(/(?:Resistance|Capacitance|Inductance|Zener Voltage\(Nom\)|Reverse Stand-Off Voltage \(Vrwm\)|Illumination Color|Emitted Color|Color|Frequency|Current Rating|Voltage - Breakdown|Pins Structure|Number of Pins)\s*:\s*[^:]+?(?=\s+[A-Z][A-Za-z ()\-]*:|$)/g) || [];
  placed.push({ ref: p.ref, id, x: p.x, y: p.y, code: p.code, name: String((d0 && d0.name) || ""), value: key.slice(0, 3).join("; ") });
}
// 2026-12-12: canvas / netlist consistency barrier (SCH_Document.waitForAllDocsConsistent, EDA
// v4.1.118+). Older clients (4.1.117) fall back to waiting and retrying.
async function settle() {
  if (typeof eda.sch_Document.waitForAllDocsConsistent !== "function") { await new Promise(r => setTimeout(r, 1500)); return "unavailable"; }
  const r = await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 });
  if (r && r.ok) return "ok";
  return r && r.timeout ? `timeout ${JSON.stringify(r.details || {}).slice(0, 300)}` : "not-active";
}
const consistent = await settle();
// EasyEDA names a new part with the lowest free number (e.g. R13) and the rename does not always stick
for (let i = 0; i < 4; i++) {
  await new Promise(res => setTimeout(res, 500));
  const bad = [];
  for (const p of placed) {
    const c = await eda.sch_PrimitiveComponent.get(p.id);
    const d = c && c.getState_Designator && c.getState_Designator();
    if (d !== p.ref) { await eda.sch_PrimitiveComponent.modify(p.id, { designator: p.ref }); bad.push(`${p.ref}(was ${d})`); }
  }
  if (!bad.length) break;
  if (i === 3) throw new Error(`designator did not stick: ${bad.join(", ")}`);
}
// 2026-12-12: official pin geometry (SCH_SourcePin.getGeometry, EDA v4.1.91+): which side each pin
// leaves the body and the body's bounding box with rotation applied. Falls back to bare pin
// positions if the API is missing or fails.
const projectId = (await eda.dmt_Project.getCurrentProjectInfo()).uuid;
const sch = (await eda.dmt_Schematic.getAllSchematicsInfo()).find(s => (s.page || []).some(pg => pg.uuid === A.page));
const pageName = sch.page.find(pg => pg.uuid === A.page).name;
const SIDE = { top: "up", bottom: "down", left: "left", right: "right" };
const pins = {};
for (const p of placed) {
  let geo = null;
  try {
    const r = await eda.sch_SourcePin.getGeometry({ projectId, schematicName: sch.name, pageName, primitiveId: p.id });
    if (r && r.ok && Array.isArray(r.value) && r.value.length) geo = r.value;
  } catch (e) { geo = null; }
  if (geo) {
    pins[p.ref] = geo.map(g => ({ num: String(g.pinNumber), name: g.pinName, x: g.x, y: g.y,
      side: SIDE[g.side] || null, length: g.length, bbox: g.bodyBBox ? [g.bodyBBox.minX, g.bodyBBox.minY, g.bodyBBox.maxX, g.bodyBBox.maxY] : null }));
  } else {
    pins[p.ref] = (await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(p.id)).map(q => ({
      num: q.getState_PinNumber(), name: q.getState_PinName(), x: q.getState_X(), y: q.getState_Y() }));
  }
}
await eda.sch_Document.save();
return { anchors: Object.fromEntries(placed.map(p => [p.ref, [p.x, p.y]])), pins, consistent,
  bom: placed.map(p => ({ ref: p.ref, code: p.code, name: p.name, value: p.value })) };
