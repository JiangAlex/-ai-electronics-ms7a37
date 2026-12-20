// block_build.js — Kiro teaching tool (tested 2026-12-10, EasyEDA Pro 4.1.117).
// Place one circuit block and connect every pin with ONE straight stub.
//
// args = {
//   page:   "<schematic page uuid>",
//   parts:  [{ ref: "U4", code: "C427602", x: 600, y: 400, rot: 0 }, ...],   // SCH units (10 mil), y points UP
//   nets:   { "U4-1": "VCC", "U4-2": "GND", ... },     // every connected pin, "<designator>-<pin number>"
//   power:  ["VCC", "3V3"],                           // nets drawn with a Power flag
//   ground: ["GND"],                                   // nets drawn with a Ground flag
//   nc:     ["U4-4"],                                  // pins marked No-Connect
//   stub:   20                                         // optional stub length
// }
// Every other net gets a net label at the stub end. Same name = same net across the page.
// Returns the pins it placed and the resulting netlist of these parts. Throws on any failure.
const A = __CLI__.args;
// models often send numbers as strings ("420"): coerce, and reject anything that is not a number
const num = (v, what) => { const n = Number(v); if (v === "" || v === null || v === undefined || !Number.isFinite(n)) throw new Error(`${what} is not a number: ${JSON.stringify(v)}`); return n; };
for (const p of A.parts || []) { p.x = num(p.x, `${p.ref}.x`); p.y = num(p.y, `${p.ref}.y`); p.rot = p.rot === undefined ? 0 : num(p.rot, `${p.ref}.rot`); p.code = String(p.code).trim(); }
const L = A.stub === undefined ? 20 : num(A.stub, "stub");
const POWER = new Set(A.power || []), GROUND = new Set(A.ground || []);
// open the page and wait until the canvas API answers (a fresh session needs a few seconds)
async function openPage(uuid) {
  for (let i = 0; i < 40; i++) {
    try { await eda.dmt_EditorControl.openDocument(uuid); await eda.sch_PrimitiveComponent.getAll(); return; }
    catch (e) { if (i === 39) throw new Error(`page ${uuid} did not become active: ${e}`); }
    await new Promise(r => setTimeout(r, 500));
  }
}
await openPage(A.page);

// 1. place parts, set designators, read pins
const placed = [];
const existing = new Set((await eda.sch_PrimitiveComponent.getAll()).map(c => c.getState_Designator && c.getState_Designator()).filter(Boolean));
for (const p of A.parts) {
  if (existing.has(p.ref)) throw new Error(`${p.ref} is already on the page (use clear_region.js first)`);
  const dev = await eda.lib_Device.getByLcscIds(p.code);
  if (!dev) throw new Error(`${p.ref}: ${p.code} not found in the library`);
  const c = await eda.sch_PrimitiveComponent.create(dev, p.x, p.y, undefined, p.rot || 0, false, true, true);
  if (!c) throw new Error(`${p.ref}: create failed`);
  const id = c.getState_PrimitiveId();
  await eda.sch_PrimitiveComponent.modify(id, { designator: p.ref });
  const pins = (await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(id)).map(q => ({
    num: q.getState_PinNumber(), name: q.getState_PinName(), x: q.getState_X(), y: q.getState_Y(), pinId: q.getState_PrimitiveId() }));
  placed.push({ ref: p.ref, code: p.code, id, pins, ax: p.x, ay: p.y });
}

// 1b. 2026-12-11: EasyEDA auto-names a new part with the lowest free number (e.g. R13) and the
// rename above did not always stick (dry run: R49 stayed "R13"). Verify and re-apply.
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

// 2. every pin listed in nets: one straight stub away from the part body, then flag or label
const ROT = { Power: { up: 0, left: 90, down: 180, right: 270 }, Ground: { down: 0, right: 90, up: 180, left: 270 } };
const known = new Set();
for (const p of placed) {
  const xs = p.pins.map(q => q.x), ys = p.pins.map(q => q.y);
  const cx = (Math.min(...xs) + Math.max(...xs)) / 2, cy = (Math.min(...ys) + Math.max(...ys)) / 2;
  const minX = Math.min(...xs), maxX = Math.max(...xs), minY = Math.min(...ys), maxY = Math.max(...ys);
  for (const q of p.pins) {
    const key = `${p.ref}-${q.num}`; known.add(key);
    const net = A.nets[key];
    if (!net) continue;
    const dx = q.x - cx, dy = q.y - cy;
    // 2026-12-11: decide the side from the pin's column / row, not from |dx| vs |dy|. On tall
    // ICs and connectors (ESP32-S3 QFN, USB-C) the top / bottom pins of the left and right
    // columns were sent up / down and their stubs overlapped (shorts found in the dry run).
    let dir;
    const near = (a, b) => Math.abs(a - b) < 0.5;
    if (maxX - minX < 0.5 && p.pins.length > 2) dir = q.x < p.ax ? "left" : "right";  // one-column connector: away from the body
    else if (maxX - minX > 0.5 && near(q.x, minX)) dir = "left";
    else if (maxX - minX > 0.5 && near(q.x, maxX)) dir = "right";
    else if (maxY - minY > 0.5 && near(q.y, maxY)) dir = "up";
    else if (maxY - minY > 0.5 && near(q.y, minY)) dir = "down";
    else dir = Math.abs(dx) >= Math.abs(dy) ? (dx < 0 ? "left" : "right") : (dy > 0 ? "up" : "down");
    const v = { left: [-L, 0], right: [L, 0], up: [0, L], down: [0, -L] }[dir];
    const ex = q.x + v[0], ey = q.y + v[1];
    // flags only on pins pointing up/down; side pins (100 mil pitch) get a label even for power nets,
    // because sideways flags overlap each other. Same name = same net either way.
    const vertical = dir === "up" || dir === "down";
    const kind = !vertical ? null : POWER.has(net) ? "Power" : GROUND.has(net) ? "Ground" : null;
    // flag stubs carry the net name; label stubs do not (the label names them, else ERC ONENETNAME)
    if (!(await (kind ? eda.sch_PrimitiveWire.create([q.x, q.y, ex, ey], net) : eda.sch_PrimitiveWire.create([q.x, q.y, ex, ey]))))
      throw new Error(`wire ${key} failed`);
    if (kind) {
      const f = await eda.sch_PrimitiveComponent.createNetFlag(kind, net, ex, ey, ROT[kind][dir], false);
      const fid = f.getState_PrimitiveId();
      let fp = (await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(fid))[0];
      const ox = ex - fp.getState_X(), oy = ey - fp.getState_Y();
      if (Math.abs(ox) > 0.01 || Math.abs(oy) > 0.01) {
        await eda.sch_PrimitiveComponent.modify(fid, { x: f.getState_X() + ox, y: f.getState_Y() + oy });
        fp = (await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(fid))[0];
      }
      if (Math.hypot(ex - fp.getState_X(), ey - fp.getState_Y()) > 0.01) throw new Error(`flag of ${key} not on its stub`);
    } else {
      await eda.sch_PrimitiveAttribute.createNetLabel(ex, ey, net);   // beta API: may return undefined even when it worked; step 4 verifies
    }
  }
}
const unknown = Object.keys(A.nets).filter(k => known.has(k) === false && A.parts.some(p => k.startsWith(p.ref + "-")));
if (unknown.length) throw new Error(`pins not found on the placed symbols: ${unknown.join(", ")}`);

// 3. No-Connect pins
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

// 4. read back the netlist of these parts (netlist refreshes asynchronously; a read right after
// drawing can show stale net names, so retry before reporting a mismatch)
const refs = new Set(A.parts.map(p => p.ref));
let result = {}, wrong = [];
for (let i = 0; i < 5; i++) {
  await new Promise(res => setTimeout(res, i === 0 ? 1500 : 2000));
  if ((await fixDesignators()).length) continue;
  const n = JSON.parse(await eda.sch_Netlist.getNetlist());
  result = {};
  for (const c of Object.values(n.components || {})) {
    const d = c.props && c.props.Designator;
    if (refs.has(d)) for (const [pin, v] of Object.entries(c.pinInfoMap || {})) result[`${d}-${pin}`] = v.net;
  }
  wrong = Object.entries(A.nets).filter(([k, net]) => result[k] !== net).map(([k, net]) => `${k}: want ${net}, got ${result[k]}`);
  if (!wrong.length) break;
}
await eda.sch_Document.save();
return { placed: placed.map(p => ({ ref: p.ref, code: p.code, pins: p.pins.map(q => `${q.num}:${q.name}@${Math.round(q.x)},${Math.round(q.y)}`) })),
         netlist: result, mismatches: wrong };
