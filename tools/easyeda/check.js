// check.js — Kiro teaching tool. Whole-page netlist (designator-pin -> net) + ERC list and pass flag.
// args = { page }
// open the page and wait until the canvas API answers (a fresh session needs a few seconds)
async function openPage(uuid) {
  for (let i = 0; i < 40; i++) {
    try { await eda.dmt_EditorControl.openDocument(uuid); await eda.sch_PrimitiveComponent.getAll(); return; }
    catch (e) { if (i === 39) throw new Error(`page ${uuid} did not become active: ${e}`); }
    await new Promise(r => setTimeout(r, 500));
  }
}
await openPage(__CLI__.args.page);
// 2026-12-12: wait for the canvas / netlist to be consistent (EDA v4.1.118+); older: short wait
let consistent = "unavailable";
if (typeof eda.sch_Document.waitForAllDocsConsistent === "function") {
  const r = await eda.sch_Document.waitForAllDocsConsistent({ timeoutMs: 60000 });
  consistent = r && r.ok ? "ok" : (r && r.timeout ? "timeout" : "not-active");
} else await new Promise(r => setTimeout(r, 1500));
const n = JSON.parse(await eda.sch_Netlist.getNetlist());
const pinNets = {};
for (const c of Object.values(n.components || {})) {
  const d = c.props && c.props.Designator; if (!d) continue;
  for (const [pin, v] of Object.entries(c.pinInfoMap || {})) pinNets[`${d}-${pin}`] = v.net;
}
const ercList = await eda.sch_Drc.check(false, false, true);
const ercPass = await eda.sch_Drc.check(false, false, false);
const shorted = (ercList || []).filter(e => e.rule === "GLOBALNETSHORTED");
// 2026-12-24: also return each part's codes (what the G2 readback evidence lists per pin)
const parts = Object.values(n.components || {}).filter(c => c.props && c.props.Designator)
  .map(c => ({ ref: c.props.Designator, code: c.props["Supplier Part"] || "", mpn: c.props["Manufacturer Part"] || "" }));
return { consistent, pinNets, parts, ercPass, ercCount: (ercList || []).length, shorted: shorted.length,
         erc: (ercList || []).map(e => ({ type: e.type, rule: e.rule, net: e.net, items: (e.primitives || []).map(p => p.designator ? `${p.designator}.${p.name}` : p.name) })) };
