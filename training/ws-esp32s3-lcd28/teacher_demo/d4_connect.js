// Demo step 4 (v2): every pin gets ONE straight stub pointing away from its part,
// ending in a power/ground flag (pin aligned exactly to the stub end) or a net label.
// No L-shaped routing, so stubs of different pins can never touch each other.
const { parts, conns, len } = __CLI__.args;      // conns: [{pin:"U4-1", net, flag?: "Power"|"Ground"}]
const L = len || 20;
const byPin = {}, center = {};
for (const p of parts) {
  const xs = p.pins.map(q => q.x), ys = p.pins.map(q => q.y);
  center[p.ref] = [(Math.min(...xs) + Math.max(...xs)) / 2, (Math.min(...ys) + Math.max(...ys)) / 2];
  for (const q of p.pins) byPin[`${p.ref}-${q.num}`] = { ref: p.ref, x: q.x, y: q.y };
}
// flag rotation per stub direction (rotation 0: Power points up, Ground points down)
const ROT = { Power: { up: 0, left: 90, down: 180, right: 270 }, Ground: { down: 0, right: 90, up: 180, left: 270 } };
const log = [];
for (const c of conns) {
  const p = byPin[c.pin]; if (!p) throw new Error(`unknown pin ${c.pin}`);
  const [cx, cy] = center[p.ref];
  const dx = p.x - cx, dy = p.y - cy;
  const dir = Math.abs(dx) >= Math.abs(dy) ? (dx < 0 ? "left" : "right") : (dy > 0 ? "up" : "down");
  const v = { left: [-L, 0], right: [L, 0], up: [0, L], down: [0, -L] }[dir];
  const ex = p.x + v[0], ey = p.y + v[1];
  const w = await eda.sch_PrimitiveWire.create([p.x, p.y, ex, ey], c.net);
  if (!w) throw new Error(`wire ${c.pin} failed`);
  if (c.flag) {
    const f = await eda.sch_PrimitiveComponent.createNetFlag(c.flag, c.net, ex, ey, ROT[c.flag][dir], false);
    const id = f.getState_PrimitiveId();
    let fp = (await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(id))[0];
    const ox = ex - fp.getState_X(), oy = ey - fp.getState_Y();
    if (Math.abs(ox) > 0.01 || Math.abs(oy) > 0.01) {          // move flag so its pin sits on the stub end
      await eda.sch_PrimitiveComponent.modify(id, { x: f.getState_X() + ox, y: f.getState_Y() + oy });
      fp = (await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(id))[0];
    }
    const err = Math.hypot(ex - fp.getState_X(), ey - fp.getState_Y());
    if (err > 0.01) throw new Error(`flag pin of ${c.pin} is ${err} away from the stub end`);
  } else {
    await eda.sch_PrimitiveAttribute.createNetLabel(ex, ey, c.net);
  }
  log.push({ pin: c.pin, net: c.net, dir, flag: c.flag || "label" });
}
return log;
