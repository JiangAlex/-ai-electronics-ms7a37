// readback_z7_raw.js — raw netlist + page-scoped primitive dump for Z7_J1_Bridge.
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
const raw = await eda.sch_Netlist.getNetlist();
const n = JSON.parse(raw);
const comps = [];
for (const c of Object.values(n.components || {})) {
  const p = c.props || {};
  const pins = [];
  for (const [pin, v] of Object.entries(c.pinInfoMap || {})) {
    pins.push({ pin: pin, name: (v && v.name) || "", net: (v && v.net !== undefined && v.net !== null && v.net !== "") ? v.net : "" });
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
const ercErrors = (ercList || []).filter(e => String(e.type).toLowerCase().indexOf("error") >= 0);
return {
  page: __CLI__.args.page,
  netlistVersion: n.version,
  componentCount: comps.length,
  components: comps,
  ercTotal: (ercList || []).length,
  ercErrorCount: ercErrors.length,
  ercRules: Array.from(new Set((ercList || []).map(e => e.type + ":" + e.rule)))
};
