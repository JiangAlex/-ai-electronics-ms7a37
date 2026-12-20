// pcb_ops.js — Kiro tool (2026-12-17). One PCB operation per call, every op reads back what it did.
// args = { pcb: pcbUuid, op: "status" | "layers" | "rules" | "import" | "parts" | "drc", copper?: 2|4|6 }
//   status : read-only summary (parts, nets, copper layers, tracks, vias, outline, ratlines, rule set)
//   layers : set the number of copper layers (inside a command group; rolled back on error)
//   rules  : make a named JLCPCB rule set the current one (name = e.g. "JLCPCB Capability(Multiple Layers Board)")
//   outline / outline_clear : board outline, NPTH holes, keep-out regions (args W, H, holes[{x,y,d}], keepouts[{x1,y1,x2,y2,name}], mm)
//   bboxes : every part's bounding box in mm (for placement checks)
//   autolayout_start / autolayout_status / autolayout_cancel : EasyEDA's own auto placement as a cancellable job
//   import : schematic -> PCB (importChanges, force) and report parts / nets afterwards
//   parts  : every part { ref, code, name, x, y, rot, layer, pins: [{num, net}] } for netlist parity
//   drc    : strict DRC, returns the item list
const A = __CLI__.args;
const out = { op: A.op };
async function openPcb(uuid) {
  for (let i = 0; i < 40; i++) {
    try { await eda.dmt_EditorControl.openDocument(uuid); await eda.pcb_PrimitiveComponent.getAll(); return; }
    catch (e) { if (i === 39) throw new Error("pcb " + uuid + " did not become active: " + e); }
    await new Promise(r => setTimeout(r, 500));
  }
}
await openPcb(A.pcb);
const safe = async (f, d) => { try { return await f(); } catch (e) { return d === undefined ? { error: String(e).slice(0, 200) } : d; } };
// getStackup() is stale after setTheNumberOfCopperLayers; getAllLayers() layerStatus is the truth (1 = used)
const copperLayers = async () =>
  (await eda.pcb_Layer.getAllLayers()).filter(l => /^(Top Layer|Bottom Layer|Inner\d+)$/.test(l.name || "") && l.layerStatus === 1).map(l => l.name);

if (A.op === "status") {
  out.parts = (await eda.pcb_PrimitiveComponent.getAll()).length;
  out.nets = (await eda.pcb_Net.getAllNetsName()).length;
  out.copper = await copperLayers();
  out.tracks = (await eda.pcb_PrimitiveLine.getAll()).length;
  out.vias = (await eda.pcb_PrimitiveVia.getAll()).length;
  out.outline = (await eda.pcb_PrimitivePolyline.getAll()).length;
  out.ratlines = await safe(async () => (await eda.pcb_Document.getRatlines()).length);
  out.rules = await safe(() => eda.pcb_Drc.getCurrentRuleConfigurationName());
  out.dfm = await safe(() => eda.pcb_Dfm.getDfmAvailability());
} else if (A.op === "layers") {
  const n = Number(A.copper);
  if (![2, 4, 6].includes(n)) throw new Error("copper must be 2, 4 or 6");
  out.before = await copperLayers();
  const g = await eda.pcb_Document.beginCommandGroup("pcb_ops layers " + n);
  const gid = g && g.groupId;
  if (!gid) throw new Error("beginCommandGroup returned no groupId");
  try {
    await eda.pcb_Layer.setTheNumberOfCopperLayers(n);
    await eda.pcb_Document.commitCommandGroup(gid);
  } catch (e) {
    const rb = await safe(() => eda.pcb_Document.rollbackCommandGroup(gid));
    throw new Error("setTheNumberOfCopperLayers failed (group " + gid + " rolled back: " + JSON.stringify(rb) + "): " + e);
  }
  out.after = await copperLayers();
  await new Promise(r => setTimeout(r, 800));
  out.after = await copperLayers();
  if (out.after.length !== n) throw new Error("copper layers after = " + out.after.length + ", wanted " + n);
} else if (A.op === "rules") {
  const want = String(A.name || "");
  const all = await eda.pcb_Drc.getAllRuleConfigurations();
  const hit = all.find(c => c.name === want);
  if (!hit) throw new Error("rule set not found: " + want + "; have: " + all.map(c => c.name).join(" | "));
  out.before = await eda.pcb_Drc.getCurrentRuleConfigurationName();
  out.overwrite = await eda.pcb_Drc.overwriteCurrentRuleConfiguration(hit.config);
  out.after = await eda.pcb_Drc.getCurrentRuleConfigurationName();
  // The read-back of the current set is shaped differently from the stored one, so equality cannot be proven here;
  // the name label also stays unchanged. Treat the rules as applied only after a DRC run shows the expected limits.
  out.verified = false;
} else if (A.op === "outline" || A.op === "outline_clear") {
  // Board outline (layer 11), NPTH mounting holes and keep-out regions. Board coordinates are mm, origin = lower-left corner,
  // Y up (same as the G4 documents). EasyEDA: unit mil, y up; rectangle polygons are anchored at their top-left corner.
  const K = 39.37007874;
  const isOutline = p => p.getState_Layer && p.getState_Layer() === 11;
  // pads have no parent accessor; the mounting holes this op creates are the only pads with an empty pad number (part pads always have one)
  const freePads = async () => (await eda.pcb_PrimitivePad.getAll()).filter(p => String(p.getState_PadNumber()) === "");
  const state = async () => ({
    outline: (await eda.pcb_PrimitivePolyline.getAll()).filter(isOutline).length,
    regions: (await eda.pcb_PrimitiveRegion.getAll()).length,
    freePads: (await freePads()).length,
  });
  out.before = await state();
  const g = await eda.pcb_Document.beginCommandGroup("pcb_ops " + A.op);
  const gid = g && g.groupId;
  if (!gid) throw new Error("beginCommandGroup returned no groupId");
  try {
    if (A.op === "outline_clear") {
      const pl = (await eda.pcb_PrimitivePolyline.getAll()).filter(isOutline);
      if (pl.length) await eda.pcb_PrimitivePolyline.delete(pl.map(p => p.getState_PrimitiveId()));
      const rg = await eda.pcb_PrimitiveRegion.getAll();
      if (rg.length) await eda.pcb_PrimitiveRegion.delete(rg.map(p => p.getState_PrimitiveId()));
      const fp = await freePads();
      if (fp.length) await eda.pcb_PrimitivePad.delete(fp.map(p => p.getState_PrimitiveId()));
    } else {
      if (out.before.outline || out.before.regions || out.before.freePads) throw new Error("outline / regions / free pads already exist; run outline_clear first");
      const W = Number(A.W), H = Number(A.H);
      if (!(W > 10 && H > 10 && W < 300 && H < 300)) throw new Error("W, H must be 10–300 mm");
      // "R", x, y, w, h: (x, y) is the TOP-left corner in the same y-up frame as parts and pads (the rectangle extends downward).
      // To cover Y 0..H the anchor is y = +H. (First version used -H and put the board at Y -2H..-H; autoLayout's boardOutline showed it.)
      const poly = eda.pcb_MathPolygon.createPolygon(["R", 0, H * K, W * K, H * K, 0, 0]);
      const plc = await eda.pcb_PrimitivePolyline.create("", 11, poly, 10, false);
      const ob = await eda.pcb_Primitive.getPrimitivesBBox([plc.getState_PrimitiveId()]);
      const got = [ob.minX / K, ob.minY / K, ob.maxX / K, ob.maxY / K];
      // the outline line has width 10 mil, so allow 0.3 mm around the nominal rectangle
      if (Math.abs(got[0]) > 0.3 || Math.abs(got[1]) > 0.3 || Math.abs(got[2] - W) > 0.3 || Math.abs(got[3] - H) > 0.3)
        throw new Error("outline landed at " + JSON.stringify(got.map(v => +v.toFixed(2))) + " mm instead of [0,0," + W + "," + H + "]");
      out.outlineBBox_mm = got.map(v => +v.toFixed(3));
      for (const h of (A.holes || [])) {
        if (!(h.x >= 0 && h.x <= W && h.y >= 0 && h.y <= H && h.d > 0.5 && h.d < 10)) throw new Error("bad hole " + JSON.stringify(h));
        await eda.pcb_PrimitivePad.create(12, "", h.x * K, h.y * K, 0, ["ELLIPSE", h.d * K, h.d * K], "", ["ROUND", h.d * K], 0, 0, 0, false);
      }
      for (const k of (A.keepouts || [])) {
        if (!(k.x1 >= 0 && k.x2 <= W + 0.001 && k.y1 >= 0 && k.y2 <= H + 0.001 && k.x2 > k.x1 && k.y2 > k.y1)) throw new Error("bad keepout " + JSON.stringify(k));
        const rp = eda.pcb_MathPolygon.createPolygon(["R", k.x1 * K, k.y2 * K, (k.x2 - k.x1) * K, (k.y2 - k.y1) * K, 0, 0]);
        const R = EPCB_PrimitiveRegionRuleType;
        await eda.pcb_PrimitiveRegion.create(12, rp, [R.NO_COMPONENTS, R.NO_WIRES, R.NO_POURS, R.NO_FILLS], k.name || "keepout", 10, false);
      }
    }
    await eda.pcb_Document.commitCommandGroup(gid);
  } catch (e) {
    const rb = await safe(() => eda.pcb_Document.rollbackCommandGroup(gid));
    throw new Error(A.op + " failed (rolled back: " + JSON.stringify(rb) + "): " + e);
  }
  out.after = await state();
  if (A.op === "outline") {
    const pl = (await eda.pcb_PrimitivePolyline.getAll()).filter(isOutline)[0];
    out.outlineSource = pl ? JSON.stringify(pl.getState_Polygon().getSource()) : null;
    out.holes = (await freePads()).map(p => ({ x_mm: +(p.getState_X() / K).toFixed(3), y_mm: +(p.getState_Y() / K).toFixed(3), hole: JSON.stringify(p.getState_Hole && p.getState_Hole()), plated: p.getState_Metallization && p.getState_Metallization() }));
    out.keepouts = (await eda.pcb_PrimitiveRegion.getAll()).map(r => ({ name: r.getState_RegionName && r.getState_RegionName(), rules: r.getState_RuleType && r.getState_RuleType() }));
  }
} else if (A.op === "bboxes") {
  // every part: designator, side, centre, rotation and bounding box (mm, same frame as outline: origin lower-left, Y up)
  const K = 39.37007874;
  const comps = await eda.pcb_PrimitiveComponent.getAll();
  out.parts = [];
  for (const c of comps) {
    const id = c.getState_PrimitiveId();
    const bb = await safe(() => eda.pcb_Primitive.getPrimitivesBBox([id]));
    out.parts.push({
      ref: c.getState_Designator && c.getState_Designator(),
      layer: c.getState_Layer && c.getState_Layer(),
      x: c.getState_X() / K, y: c.getState_Y() / K, rot: c.getState_Rotation && c.getState_Rotation(),
      bbox: bb && bb.minX !== undefined ? [bb.minX / K, bb.minY / K, bb.maxX / K, bb.maxY / K] : null,
    });
  }
} else if (A.op === "autolayout_start") {
  out.before = { parts: (await eda.pcb_PrimitiveComponent.getAll()).length };
  const h = await eda.pcb_Document.startAutoLayout();
  out.jobId = h && h.jobId;
  if (!out.jobId) throw new Error("startAutoLayout returned no jobId: " + JSON.stringify(h));
} else if (A.op === "autolayout_status" || A.op === "autolayout_cancel") {
  if (!/^[A-Za-z0-9_.:-]{1,80}$/.test(String(A.jobId || ""))) throw new Error("bad jobId");
  if (A.op === "autolayout_cancel") out.cancel = await eda.pcb_Document.cancelAutoJob(A.jobId);
  out.status = await eda.pcb_Document.getAutoJobStatus(A.jobId);
  out.log = await safe(async () => { const l = await eda.pcb_Document.getAutoJobLog(A.jobId); return JSON.stringify(l).slice(-600); });
} else if (A.op === "import") {
  out.before = { parts: (await eda.pcb_PrimitiveComponent.getAll()).length };
  out.result = await eda.pcb_Document.importChanges(undefined, true);
  await new Promise(r => setTimeout(r, 2500));
  out.after = { parts: (await eda.pcb_PrimitiveComponent.getAll()).length, nets: (await eda.pcb_Net.getAllNetsName()).length };
} else if (A.op === "parts") {
  const comps = await eda.pcb_PrimitiveComponent.getAll();
  out.parts = [];
  for (const c of comps) {
    const id = c.getState_PrimitiveId();
    const pins = await safe(() => eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(id), []);
    out.parts.push({
      ref: c.getState_Designator && c.getState_Designator(),
      x: c.getState_X(), y: c.getState_Y(), rot: c.getState_Rotation && c.getState_Rotation(),
      layer: c.getState_Layer && c.getState_Layer(),
      pins: pins.map(p => ({ num: p.getState_PadNumber ? p.getState_PadNumber() : p.padNumber, net: p.getState_Net ? p.getState_Net() : p.net })),
    });
  }
} else if (A.op === "drc") {
  const r = await eda.pcb_Drc.check(true, true, true);
  out.drc = r;
} else {
  throw new Error("unknown op " + A.op);
}
return out;
