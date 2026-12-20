// wire.js — step 2 of tools/scripts/sch_draw.py (Kiro 2026-12-11). Draw the wires the router
// computed, the power / ground symbols, the net labels and the no-connect marks of one block, then
// read the netlist back and check that every net landed on exactly its own pins.
// args = { page, refs: [..], wires: [{ pts: [[x,y],...] }], flags: [{ kind, net, x, y, dir }],
//          labels: [{ net, x, y }], nc: ["U4-4"], groups: { net: ["U4-1", ...] } }
const A = __CLI__.args;
async function openPage(uuid) {
  for (let i = 0; i < 40; i++) {
    try { await eda.dmt_EditorControl.openDocument(uuid); await eda.sch_PrimitiveComponent.getAll(); return; }
    catch (e) { if (i === 39) throw new Error(`page ${uuid} did not become active: ${e}`); }
    await new Promise(r => setTimeout(r, 500));
  }
}
await openPage(A.page);
for (const w of A.wires || []) {
  if (!(await eda.sch_PrimitiveWire.create(w.pts.flat()))) throw new Error(`wire ${JSON.stringify(w.pts)} failed`);
}
const ROT = { Power: { up: 0, left: 90, down: 180, right: 270 }, Ground: { down: 0, right: 90, up: 180, left: 270 } };
for (const f of A.flags || []) {
  const fl = await eda.sch_PrimitiveComponent.createNetFlag(f.kind, f.net, f.x, f.y, ROT[f.kind][f.dir], false);
  const fid = fl.getState_PrimitiveId();
  let fp = (await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(fid))[0];
  const ox = f.x - fp.getState_X(), oy = f.y - fp.getState_Y();
  if (Math.abs(ox) > 0.01 || Math.abs(oy) > 0.01) {
    await eda.sch_PrimitiveComponent.modify(fid, { x: fl.getState_X() + ox, y: fl.getState_Y() + oy });
    fp = (await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(fid))[0];
  }
  if (Math.hypot(f.x - fp.getState_X(), f.y - fp.getState_Y()) > 0.01) throw new Error(`flag ${f.net} not on its point`);
}
for (const l of A.labels || []) await eda.sch_PrimitiveAttribute.createNetLabel(l.x, l.y, l.net);
const comps = await eda.sch_PrimitiveComponent.getAll();
const byRef = {};
for (const c of comps) { const d = c.getState_Designator && c.getState_Designator(); if (d) byRef[d] = c.getState_PrimitiveId(); }
if ((A.nc || []).length) {
  const proj = await eda.dmt_Project.getCurrentProjectInfo();
  const sch = (await eda.dmt_Schematic.getAllSchematicsInfo()).find(s => (s.page || []).some(pg => pg.uuid === A.page));
  const pageName = sch.page.find(pg => pg.uuid === A.page).name;
  for (const k of A.nc) {
    const i = k.lastIndexOf("-"), ref = k.slice(0, i), pn = k.slice(i + 1);
    const id = byRef[ref]; if (!id) throw new Error(`nc ${k}: ${ref} not on the page`);
    const q = (await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(id)).find(qq => qq.getState_PinNumber() === pn);
    if (!q) throw new Error(`nc ${k}: no such pin`);
    const r = await eda.sch_SourcePin.setNoConnect({ projectId: proj.uuid, schematicName: sch.name, pageName, primitiveId: id, pinId: q.getState_PrimitiveId(), noConnect: true });
    if (!r || r.ok === false) throw new Error(`nc ${k}: ${JSON.stringify(r && r.error)}`);
  }
}
// 2026-12-12: canvas / netlist consistency barrier (SCH_Document.waitForAllDocsConsistent, EDA
// v4.1.118+). Older clients (4.1.117) fall back to waiting and retrying.
async function settle() {
  if (typeof eda.sch_Document.waitForAllDocsConsistent !== "function") { await new Promise(r => setTimeout(r, 1500)); return "unavailable"; }
  const r = await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 });
  if (r && r.ok) return "ok";
  return r && r.timeout ? `timeout ${JSON.stringify(r.details || {}).slice(0, 300)}` : "not-active";
}
const refs = new Set(A.refs || []);
let result = {}, problems = [], consistent = null;
for (let i = 0; i < 5; i++) {
  if (i === 0) consistent = await settle(); else await new Promise(res => setTimeout(res, 2000));
  const n = JSON.parse(await eda.sch_Netlist.getNetlist());
  result = {};
  for (const c of Object.values(n.components || {})) {
    const d = c.props && c.props.Designator;
    if (refs.has(d)) for (const [pin, v] of Object.entries(c.pinInfoMap || {})) result[`${d}-${pin}`] = v.net;
  }
  problems = [];
  const owner = {};
  for (const [g, pins] of Object.entries(A.groups || {})) {
    const nets = [...new Set(pins.map(k => result[k]))];
    if (nets.length !== 1 || !nets[0]) problems.push(`${g} 沒有接成同一條網路：${pins.map(k => `${k}=${result[k]}`).join(", ")}`);
    for (const nn of nets) { if (nn && owner[nn] && owner[nn] !== g) problems.push(`短路：${owner[nn]} 與 ${g} 都在 ${nn}`); if (nn) owner[nn] = g; }
  }
  if (!problems.length || consistent === "ok") break;   // with the barrier one read is authoritative
}
await eda.sch_Document.save();
// 2026-12-12: wait until the change is on disk (SCH_SourceDocument.waitForPersistReady, v4.1.106+)
// before anyone closes the session or hands the project to another agent
let persist = null;
try {
  const projectId = (await eda.dmt_Project.getCurrentProjectInfo()).uuid;
  const r = await eda.sch_SourceDocument.waitForPersistReady({ projectId, timeoutMs: 30000 });
  persist = r && r.ok ? "ok" : `${r && r.error && r.error.code}: ${r && r.error && r.error.message}`;
} catch (e) { persist = `unavailable: ${e}`; }
return { netlist: result, problems, persist, consistent };
