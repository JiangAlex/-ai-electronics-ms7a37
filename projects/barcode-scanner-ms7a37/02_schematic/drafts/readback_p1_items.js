// readback_p1_items.js — page-scoped primitive readback for P1 (page uuid hardcoded).
const PAGE = "09dcdfe0e697660a";
async function openPage(uuid) {
  for (let i = 0; i < 40; i++) {
    try { await eda.dmt_EditorControl.openDocument(uuid); await eda.sch_PrimitiveComponent.getAll(); return; }
    catch (e) { if (i === 39) throw new Error(`page ${uuid} did not become active: ${e}`); }
    await new Promise(r => setTimeout(r, 500));
  }
}
await openPage(PAGE);
if (typeof eda.sch_Document.waitForAllDocsConsistent === "function") {
  await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 });
} else await new Promise(r => setTimeout(r, 1500));
const comps = await eda.sch_PrimitiveComponent.getAll();
const compList = (comps || []).map(c => ({
  designator: (c.props && c.props.Designator) || "",
  part: (c.props && c.props["Supplier Part"]) || "",
  name: (c.props && c.props["LCSC Part Name"]) || ""
}));
let labels = [];
try {
  if (eda.sch_PrimitiveNetLabel && typeof eda.sch_PrimitiveNetLabel.getAll === "function") {
    const ls = await eda.sch_PrimitiveNetLabel.getAll();
    labels = (ls || []).map(l => l.net || l.text || l.name || "");
  }
} catch (e) { labels = ["ERR:" + e.message]; }
let texts = [];
try {
  if (eda.sch_PrimitiveText && typeof eda.sch_PrimitiveText.getAll === "function") {
    const ts = await eda.sch_PrimitiveText.getAll();
    texts = (ts || []).map(t => (t.text || t.value || "").slice(0, 300));
  }
} catch (e) { texts = ["ERR:" + e.message]; }
let buses = [];
try {
  if (eda.sch_PrimitiveBus && typeof eda.sch_PrimitiveBus.getAll === "function") {
    const bs = await eda.sch_PrimitiveBus.getAll();
    buses = (bs || []).map(b => b.name || "");
  }
} catch (e) { buses = ["ERR:" + e.message]; }
let wires = 0;
try {
  if (eda.sch_PrimitiveWire && typeof eda.sch_PrimitiveWire.getAll === "function") {
    wires = (await eda.sch_PrimitiveWire.getAll() || []).length;
  }
} catch (e) { wires = -1; }
const ercList = await eda.sch_Drc.check(false, false, true);
return {
  page: PAGE,
  componentCount: compList.length,
  components: compList,
  netLabels: labels,
  texts: texts,
  buses: buses,
  wireCount: wires,
  ercTotal: (ercList || []).length,
  ercRules: Array.from(new Set((ercList || []).map(e => e.type + ":" + e.rule)))
};
