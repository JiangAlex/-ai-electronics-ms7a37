// snap.js — render a schematic page area to PNG (base64). args {page, region: [x1, y1, x2, y2]}.
// 2026-12-11: a snapshot taken right after drawing can come back as an empty grid (the canvas
// has not repainted yet). Wait, take up to 3 snapshots and keep the largest once two agree.
const { page, region } = __CLI__.args;
const sleep = ms => new Promise(r => setTimeout(r, ms));
// 2026-12-23: confirm the page really became active before taking the picture (same retry as place.js /
// export_png.js). A single openDocument + 2 s sleep could leave the previous page on screen.
let tab;
for (let i = 0; i < 40; i++) {
  try { tab = await eda.dmt_EditorControl.openDocument(page); await eda.sch_PrimitiveComponent.getAll(); break; }
  catch (e) { if (i === 39) throw new Error(`page ${page} did not become active: ${e}`); }
  await sleep(500);
}
await sleep(2000);
// region = [x1, y1, x2, y2]; the API takes (left, right, top, bottom)
if (region) await eda.dmt_EditorControl.zoomToRegion(region[0], region[2], region[3], region[1], tab);
else await eda.dmt_EditorControl.zoomToAllPrimitives();
let best = null, prev = -1;
for (let i = 0; i < 3; i++) {
  await sleep(i === 0 ? 2500 : 2000);
  const img = await eda.dmt_EditorControl.getCurrentRenderedAreaImage(tab);
  if (!img) continue;
  if (!best || img.size > best.size) best = img;
  if (Math.abs(img.size - prev) < 200) break;   // two snapshots agree: the canvas is settled
  prev = img.size;
}
if (!best) throw new Error("no image");
const buf = new Uint8Array(await best.arrayBuffer());
let s = ""; for (let i = 0; i < buf.length; i += 8192) s += String.fromCharCode.apply(null, buf.subarray(i, i + 8192));
return { type: best.type, size: best.size, b64: btoa(s) };
