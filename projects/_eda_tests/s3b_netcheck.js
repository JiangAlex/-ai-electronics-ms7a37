// Step 3b: summarize netlist as designator.pin -> net.
const n = JSON.parse(await eda.sch_Netlist.getNetlist());
const out = {};
for (const [id, c] of Object.entries(n.components || {})) {
  const des = (c.props && c.props.Designator) || id;
  const pins = Object.fromEntries(Object.entries(c.pinInfoMap || {}).map(([k, v]) => [k, v.net]));
  for (const [pin, net] of Object.entries(pins)) out[`${des}.${pin}`] = net;
}
return { keys: Object.keys(n), pinNets: out, sample: JSON.stringify(Object.values(n.components || {})[0] || {}).slice(0, 400) };
