// Read back netlist (designator-pin -> net) and run ERC (verbose list + pass flag).
const n = JSON.parse(await eda.sch_Netlist.getNetlist());
const pinNets = {};
for (const c of Object.values(n.components || {})) {
  const des = c.props && c.props.Designator;
  if (!des) continue;
  for (const [pin, v] of Object.entries(c.pinInfoMap || {})) pinNets[`${des}-${pin}`] = v.net;
}
let ercList = null, ercPass = null;
try { ercList = await eda.sch_Drc.check(false, false, true); } catch (e) { ercList = "ERR " + e; }
try { ercPass = await eda.sch_Drc.check(false, false, false); } catch (e) { ercPass = "ERR " + e; }
return { pinNets, ercPass, ercList };
