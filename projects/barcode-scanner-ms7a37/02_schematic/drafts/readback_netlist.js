// readback_netlist.js — raw sch_Netlist.getNetlist() text for one page, for G2 readback evidence.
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
return raw;
