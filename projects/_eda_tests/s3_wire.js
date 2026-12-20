// Step 3: designators, net-named stub wires on every pin, netlist read-back, save.
const parts = __CLI__.args.parts;        // [{ref, id, pins:[{num,x,y}]}]
const nets = __CLI__.args.nets;          // { "U1.1": ["SDA", dx], ... }  dx = stub direction/length
const log = [];
for (const p of parts) {
  try { await eda.sch_PrimitiveComponent.modify(p.id, { designator: p.ref }); log.push({ ref: p.ref, designator: "ok" }); }
  catch (e) { log.push({ ref: p.ref, designator: String(e) }); }
  for (const pin of p.pins) {
    const key = `${p.ref}.${pin.num}`;
    const spec = nets[key];
    if (!spec) continue;
    const [net, dx] = spec;
    try {
      await eda.sch_PrimitiveWire.create([pin.x, pin.y, pin.x + dx, pin.y], net);
      log.push({ key, net, wire: "ok" });
    } catch (e) { log.push({ key, net, wire: String(e) }); }
  }
}
let netlist = null;
try { netlist = await eda.sch_Netlist.getNetlist(); } catch (e) { log.push({ getNetlist: String(e) }); }
let saved = null;
try { saved = await eda.sch_Document.save(); } catch (e) { log.push({ save: String(e) }); }
const text = typeof netlist === "string" ? netlist : JSON.stringify(netlist);
return { log, saved, netlistType: typeof netlist, netlistHead: text ? text.slice(0, 3000) : null };
