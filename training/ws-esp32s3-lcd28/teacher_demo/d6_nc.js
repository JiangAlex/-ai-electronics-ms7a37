// Mark NC pins with the pin's own No-Connect property (sch_SourcePin.setNoConnect, EDA >= 4.1.116).
const { nc } = __CLI__.args;                // ["U4-4", ...]
const proj = await eda.dmt_Project.getCurrentProjectInfo();
const sch = (await eda.dmt_Schematic.getAllSchematicsInfo())[0];
const pageName = sch.page[0].name;
const comps = await eda.sch_PrimitiveComponent.getAll();
const byRef = {};
for (const c of comps) { const d = c.getState_Designator && c.getState_Designator(); if (d) byRef[d] = c.getState_PrimitiveId(); }
const out = [];
for (const k of nc) {
  const [ref, num] = k.split("-");
  const pid = byRef[ref]; if (!pid) throw new Error(`no part ${ref}`);
  const pins = await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(pid);
  const pin = pins.find(p => p.getState_PinNumber() === num); if (!pin) throw new Error(`no pin ${k}`);
  const r = await eda.sch_SourcePin.setNoConnect({ projectId: proj.uuid, schematicName: sch.name, pageName,
    primitiveId: pid, pinId: pin.getState_PrimitiveId(), noConnect: true });
  if (!r || r.ok === false) throw new Error(`${k}: ${JSON.stringify(r && r.error)}`);
  out.push({ pin: k, pinId: pin.getState_PrimitiveId(), result: r.value });
}
await new Promise(res => setTimeout(res, 1500));   // netlist / ERC refresh asynchronously
return out;
