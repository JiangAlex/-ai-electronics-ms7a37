// draw.js — Kiro teaching tool (2026-12-11). Draw one block as a readable schematic:
// parts placed by function, real wires between pins, one flag per power net, per-pin ground
// symbols, net labels only where a net leaves the block. The wiring is computed beforehand by
// teacher_demo/route.py (grid router that never bends, ends or passes on another net's pin or
// wire; plain crossings are allowed, EasyEDA does not join crossing wires without a junction).
//
// args = {
//   page,
//   parts:  [{ ref, code, x, y, rot }],
//   wires:  [{ net, named, pts: [[x,y], [x,y], ...] }],   // named: give the wire the net name (flag nets)
//   flags:  [{ kind: "Power"|"Ground", net, x, y, dir }],  // dir = direction of the stub it sits on
//   labels: [{ net, x, y }],
//   nc:     ["U4-4"],
//   groups: { "<net>": ["U4-1", "C8-2", ...] }            // pins that must end up on one net (checked)
// }
const A = __CLI__.args;
for (const p of A.parts || []) { p.x = Number(p.x); p.y = Number(p.y); p.rot = Number(p.rot || 0); p.code = String(p.code).trim(); }
async function openPage(uuid) {
  for (let i = 0; i < 40; i++) {
    try { await eda.dmt_EditorControl.openDocument(uuid); await eda.sch_PrimitiveComponent.getAll(); return; }
    catch (e) { if (i === 39) throw new Error(`page ${uuid} did not become active: ${e}`); }
    await new Promise(r => setTimeout(r, 500));
  }
}
await openPage(A.page);

// 1. parts
const placed = [];
const existing = new Set((await eda.sch_PrimitiveComponent.getAll()).map(c => c.getState_Designator && c.getState_Designator()).filter(Boolean));
for (const p of A.parts) {
  if (existing.has(p.ref)) throw new Error(`${p.ref} is already on the page (use clear_region.js first)`);
  const dev = await eda.lib_Device.getByLcscIds(p.code);
  if (!dev) throw new Error(`${p.ref}: ${p.code} not found in the library`);
  const c = await eda.sch_PrimitiveComponent.create(dev, p.x, p.y, undefined, p.rot, false, true, true);
  if (!c) throw new Error(`${p.ref}: create failed`);
  const id = c.getState_PrimitiveId();
  await eda.sch_PrimitiveComponent.modify(id, { designator: p.ref });
  const pins = (await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(id)).map(q => ({
    num: q.getState_PinNumber(), x: q.getState_X(), y: q.getState_Y(), pinId: q.getState_PrimitiveId() }));
  placed.push({ ref: p.ref, id, pins });
}
async function fixDesignators() {
  const bad = [];
  for (const p of placed) {
    const c = await eda.sch_PrimitiveComponent.get(p.id);
    const d = c && c.getState_Designator && c.getState_Designator();
    if (d !== p.ref) { await eda.sch_PrimitiveComponent.modify(p.id, { designator: p.ref }); bad.push(`${p.ref}(was ${d})`); }
  }
  return bad;
}
for (let i = 0; i < 4; i++) {
  await new Promise(res => setTimeout(res, 500));
  const bad = await fixDesignators();
  if (!bad.length) break;
  if (i === 3) throw new Error(`designator did not stick: ${bad.join(", ")}`);
}
// the router used computed pin positions: make sure EasyEDA put the pins exactly there
const want = A.pinPos || {};
const off = [];
for (const p of placed) for (const q of p.pins) {
  const w = want[`${p.ref}-${q.num}`];
  if (w && (Math.abs(w[0] - q.x) > 0.5 || Math.abs(w[1] - q.y) > 0.5)) off.push(`${p.ref}-${q.num} at ${q.x},${q.y} not ${w}`);
}
if (off.length) throw new Error(`pin positions differ from the plan: ${off.slice(0, 5).join("; ")}`);

// 2. wires
for (const w of A.wires || []) {
  const flat = w.pts.flat();
  const ok = w.named ? await eda.sch_PrimitiveWire.create(flat, w.net) : await eda.sch_PrimitiveWire.create(flat);
  if (!ok) throw new Error(`wire ${w.net} ${JSON.stringify(w.pts)} failed`);
}
// 3. flags (same placement logic as block_build.js)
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
// 4. labels
for (const l of A.labels || []) await eda.sch_PrimitiveAttribute.createNetLabel(l.x, l.y, l.net);
// 5. no-connect
if ((A.nc || []).length) {
  const proj = await eda.dmt_Project.getCurrentProjectInfo();
  const sch = (await eda.dmt_Schematic.getAllSchematicsInfo()).find(s => (s.page || []).some(pg => pg.uuid === A.page));
  const pageName = sch.page.find(pg => pg.uuid === A.page).name;
  for (const k of A.nc) {
    const p = placed.find(pp => k.startsWith(pp.ref + "-")); if (!p) throw new Error(`nc ${k}: part not in this block`);
    const q = p.pins.find(qq => `${p.ref}-${qq.num}` === k); if (!q) throw new Error(`nc ${k}: no such pin`);
    const r = await eda.sch_SourcePin.setNoConnect({ projectId: proj.uuid, schematicName: sch.name, pageName, primitiveId: p.id, pinId: q.pinId, noConnect: true });
    if (!r || r.ok === false) throw new Error(`nc ${k}: ${JSON.stringify(r && r.error)}`);
  }
}
// 6. read back: every group on one net, different groups on different nets
const refs = new Set(A.parts.map(p => p.ref));
let result = {}, problems = [];
for (let i = 0; i < 5; i++) {
  await new Promise(res => setTimeout(res, i === 0 ? 1500 : 2000));
  if ((await fixDesignators()).length) continue;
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
    if (nets.length !== 1 || !nets[0]) problems.push(`${g} split: ${pins.map(k => `${k}=${result[k]}`).join(", ")}`);
    for (const nn of nets) { if (nn && owner[nn] && owner[nn] !== g) problems.push(`short: ${owner[nn]} and ${g} both on ${nn}`); if (nn) owner[nn] = g; }
  }
  if (!problems.length) break;
}
await eda.sch_Document.save();
return { netlist: result, problems };
