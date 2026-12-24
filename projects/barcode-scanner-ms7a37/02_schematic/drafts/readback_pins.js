// readback_pins.js — per-page full-pin readback (all components on the active page).
// args = { page }
async function openPage(uuid) {
  for (let i = 0; i < 40; i++) {
    try { await eda.dmt_EditorControl.openDocument(uuid); await eda.sch_PrimitiveComponent.getAll(); return; }
    catch (e) { if (i === 39) throw new Error(`page ${uuid} did not become active: ${e}`); }
    await new Promise(r => setTimeout(r, 500));
  }
}
await openPage(__CLI__.args.page);
if (typeof eda.sch_Document.waitForAllDocsConsistent === "function") {
  await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 });
} else await new Promise(r => setTimeout(r, 1500));
const n = JSON.parse(await eda.sch_Netlist.getNetlist());
const comps = [];
for (const c of Object.values(n.components || {})) {
  const p = c.props || {};
  const pins = [];
  for (const [pin, v] of Object.entries(c.pinInfoMap || {})) {
    pins.push({ pin, net: v.net === undefined ? "" : v.net, name: v.name || "" });
  }
  pins.sort((a, b) => a.pin.localeCompare(b.pin, undefined, { numeric: true }));
  comps.push({
    designator: p.Designator || "",
    supplierPart: p["Supplier Part"] || "",
    partName: p["LCSC Part Name"] || "",
    footprint: p["Supplier Footprint"] || "",
    symbol: p.Symbol || "",
    device: p.Device || "",
    pinCount: pins.length,
    pins: pins
  });
}
comps.sort((a, b) => a.designator.localeCompare(b.designator, undefined, { numeric: true }));
const ercList = await eda.sch_Drc.check(false, false, true);
return {
  page: __CLI__.args.page,
  netlistVersion: n.version,
  componentCount: comps.length,
  components: comps,
  ercTotal: (ercList || []).length,
  ercRules: Array.from(new Set((ercList || []).map(e => e.type + ":" + e.rule)))
};
