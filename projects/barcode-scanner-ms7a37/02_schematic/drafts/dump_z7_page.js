// dump_z7_page.js — page-scoped primitive dump for Z7_J1_Bridge.
// args = { page }
async function openPage(uuid) {
  for (let i = 0; i < 40; i++) {
    try { await eda.dmt_EditorControl.openDocument(uuid); await eda.sch_PrimitiveComponent.getAll(); return; }
    catch (e) { if (i === 39) throw new Error(`page ${uuid} did not become active: ${e}`); }
    await new Promise(r => setTimeout(r, 500));
  }
}
await openPage(__CLI__.args.page);
await new Promise(r => setTimeout(r, 1200));
const comps = await eda.sch_PrimitiveComponent.getAll();
const compList = comps.map(x => ({
  designator: (x.getState_Designator && x.getState_Designator()) || null,
  x: x.getState_X(), y: x.getState_Y(),
  rot: (x.getState_Rotation && x.getState_Rotation()) || null
}));
const wires = await eda.sch_PrimitiveWire.getAll();
const pts = [];
for (const w of wires) {
  const ln = w.getState_Line();
  const a = Array.isArray(ln[0]) ? ln.flat() : ln;
  for (let i = 0; i + 1 < a.length; i += 2) pts.push([Number(a[i]), Number(a[i + 1])]);
}
const xs = pts.map(p => p[0]), ys = pts.map(p => p[1]);
const attrs = await eda.sch_PrimitiveAttribute.getAll();
const nets = attrs.filter(a => a.getState_Key && a.getState_Key() === "NET");
const pageNetLabels = [], pinNetLabels = [];
for (const a of nets) {
  const par = a.getState_ParentPrimitiveId && a.getState_ParentPrimitiveId();
  const rec = { x: a.getState_X(), y: a.getState_Y(), net: (a.getState_Net && a.getState_Net()) || "" };
  if (!par) pageNetLabels.push(rec); else pinNetLabels.push(rec);
}
let power = [], ground = [], text = [];
try { if (eda.sch_PrimitivePowerPort) { const p = await eda.sch_PrimitivePowerPort.getAll(); power = p.map(x => ({ net: (x.getState_Net && x.getState_Net()) || "", x: x.getState_X(), y: x.getState_Y() })); } } catch (e) { power = ["ERR:" + e.message]; }
try { if (eda.sch_PrimitiveGroundPort) { const g = await eda.sch_PrimitiveGroundPort.getAll(); ground = g.map(x => ({ x: x.getState_X(), y: x.getState_Y() })); } } catch (e) { ground = ["ERR:" + e.message]; }
try { if (eda.sch_PrimitiveText) { const t = await eda.sch_PrimitiveText.getAll(); text = t.map(x => (x.getState_Text && x.getState_Text()) || ""); } } catch (e) { text = ["ERR:" + e.message]; }
return {
  page: __CLI__.args.page,
  components: compList,
  wireCount: wires.length,
  wireVerts: pts.length,
  wireBBox: xs.length ? { x1: Math.min(...xs), x2: Math.max(...xs), y1: Math.min(...ys), y2: Math.max(...ys) } : null,
  pageNetLabels: pageNetLabels,
  pinNetLabelCount: pinNetLabels.length,
  power: power,
  ground: ground,
  text: text
};
