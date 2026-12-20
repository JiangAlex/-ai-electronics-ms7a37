// Teacher only: clear the demo page (all wires, components, flags, labels).
const { page } = __CLI__.args;
await eda.dmt_EditorControl.openDocument(page);
const w = await eda.sch_PrimitiveWire.getAll(); if (w.length) await eda.sch_PrimitiveWire.delete(w);
const c = await eda.sch_PrimitiveComponent.getAll(); if (c.length) await eda.sch_PrimitiveComponent.delete(c);
const a = eda.sch_PrimitiveAttribute && eda.sch_PrimitiveAttribute.getAll ? await eda.sch_PrimitiveAttribute.getAll() : [];
return { wires: w.length, comps: c.length, attrs: a.length,
         left: (await eda.sch_PrimitiveWire.getAll()).length + (await eda.sch_PrimitiveComponent.getAll()).length };
