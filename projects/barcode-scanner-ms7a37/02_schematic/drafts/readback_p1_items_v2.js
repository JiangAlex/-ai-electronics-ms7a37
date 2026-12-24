// readback_p1_items_v2.js — page-scoped primitive readback for the P1 power-tree page.
// args = { page }
const PAGE = __CLI__.args.page;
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

const comps = (await eda.sch_PrimitiveComponent.getAll()) || [];
const compList = [];
for (const c of comps) {
  const id = c.getState_PrimitiveId();
  let attrs = [];
  try {
    const as = (await eda.sch_PrimitiveAttribute.getAll(id)) || [];
    for (const a of as) {
      let k = "", v = "";
      try { k = a.getState_Key ? a.getState_Key() : (a.key || ""); } catch (e) {}
      try { v = a.getState_Value ? a.getState_Value() : (a.value || ""); } catch (e) {}
      attrs.push({ key: k, value: String(v) });
    }
  } catch (e) { attrs.push({ key: "ERR", value: String(e && e.message) }); }
  compList.push({
    primitiveId: id,
    designator: (c.props && c.props.Designator) || "",
    supplierPart: (c.props && c.props["Supplier Part"]) || "",
    partName: (c.props && c.props["LCSC Part Name"]) || "",
    x: c.getState_X ? c.getState_X() : null,
    y: c.getState_Y ? c.getState_Y() : null,
    attributes: attrs
  });
}

let texts = [];
try {
  const ts = (await eda.sch_PrimitiveText.getAll()) || [];
  texts = ts.map(t => {
    let s = "";
    try { s = t.getState_Content ? t.getState_Content() : (t.text || ""); } catch (e) { s = ""; }
    let x = null, y = null;
    try { x = t.getState_X(); y = t.getState_Y(); } catch (e) {}
    return { text: String(s).slice(0, 400), x: x, y: y };
  });
} catch (e) { texts = [{ text: "ERR:" + String(e && e.message), x: null, y: null }]; }

let wires = 0;
try { wires = ((await eda.sch_PrimitiveWire.getAll()) || []).length; } catch (e) { wires = -1; }

let labels = [];
try {
  const ls = (await eda.sch_PrimitiveAttribute.getAll()) || [];
  for (const a of ls) {
    let k = "", v = "";
    try { k = a.getState_Key ? a.getState_Key() : (a.key || ""); } catch (e) {}
    try { v = a.getState_Value ? a.getState_Value() : (a.value || ""); } catch (e) {}
    if (String(k) === "Global Net Name") labels.push(String(v));
  }
} catch (e) { labels = ["ERR:" + String(e && e.message)]; }

const ercList = await eda.sch_Drc.check(false, false, true);
return {
  page: PAGE,
  componentCount: compList.length,
  components: compList,
  textsCount: texts.length,
  texts: texts,
  wireCount: wires,
  globalNetNameAttributes: labels,
  ercTotal: (ercList || []).length,
  ercRules: Array.from(new Set((ercList || []).map(e => e.type + ":" + e.rule)))
};
