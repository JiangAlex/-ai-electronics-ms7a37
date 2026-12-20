// Teacher only: render the current page area to PNG (base64) for visual review.
const { page, region } = __CLI__.args;
const tab = await eda.dmt_EditorControl.openDocument(page);
await new Promise(r => setTimeout(r, 1500));
// region = [x1, y1, x2, y2]; the API takes (left, right, top, bottom)
if (region) await eda.dmt_EditorControl.zoomToRegion(region[0], region[2], region[3], region[1], tab);
else await eda.dmt_EditorControl.zoomToAllPrimitives();
await new Promise(r => setTimeout(r, 1500));
const img = await eda.dmt_EditorControl.getCurrentRenderedAreaImage(tab);
if (!img) throw new Error("no image");
const buf = new Uint8Array(await img.arrayBuffer());
let s = ""; for (let i = 0; i < buf.length; i += 8192) s += String.fromCharCode.apply(null, buf.subarray(i, i + 8192));
return { type: img.type, size: img.size, b64: btoa(s) };
