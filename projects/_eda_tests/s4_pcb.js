// Step 4: open PCB, import changes from schematic, draw board outline (56 x 21 mm), list footprints.
const pcb = __CLI__.args.pcb;
const MM = 1000 / 25.4;              // PCB units are mil
const log = [];
await eda.dmt_EditorControl.openDocument(pcb);
if (eda.dmt_EditorControl.waitForDocumentReady) await eda.dmt_EditorControl.waitForDocumentReady(pcb, 30000);

try { log.push({ importChanges: await eda.pcb_Document.importChanges(undefined, true) }); }
catch (e) { log.push({ importChanges: String(e) }); }

try {
  // TPCB_PolygonSourceArray uses SVG coordinates (y down): ['R', x, y, w, h, rotation, cornerRadius]
  const poly = await eda.pcb_MathPolygon.createPolygon(["R", 0, 0, 56 * MM, 21 * MM, 0, 0]);
  const o = await eda.pcb_PrimitivePolyline.create("", 11, poly, 10, false);   // 11 = BOARD_OUTLINE
  log.push({ outline: o ? "ok" : "undefined" });
} catch (e) { log.push({ outline: String(e) }); }

const ids = await eda.pcb_PrimitiveComponent.getAllPrimitiveId();
const comps = [];
for (const id of ids || []) {
  const c = await eda.pcb_PrimitiveComponent.get(id);
  comps.push({ id, designator: c.getState_Designator(), x: c.getState_X(), y: c.getState_Y(),
               layer: c.getState_Layer(), footprint: c.getState_Footprint ? (c.getState_Footprint() || {}).name : undefined });
}
let saved = null;
try { saved = await eda.pcb_Document.save(); } catch (e) { log.push({ save: String(e) }); }
return { log, saved, components: comps };
