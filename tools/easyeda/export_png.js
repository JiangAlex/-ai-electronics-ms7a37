// export_png.js — Kiro tool (2026-12-16). High-resolution PNG of every schematic page.
// args = { page?: pageUuid to activate first, width: 800–4096 }
// Returns { b64, name, size, type }: getPngFile returns a zip with one PNG per page.
const A = __CLI__.args;
const W = Math.max(800, Math.min(4096, Number(A.width) || 3600));
if (A.page) {
  for (let i = 0; i < 40; i++) {
    try { await eda.dmt_EditorControl.openDocument(A.page); await eda.sch_PrimitiveComponent.getAll(); break; }
    catch (e) { if (i === 39) throw new Error(`page ${A.page} did not become active: ${e}`); }
    await new Promise(r => setTimeout(r, 500));
  }
}
const f = await eda.sch_ManufactureData.getPngFile("schematic", { width: W });
if (!f) throw new Error("getPngFile returned nothing");
const u8 = new Uint8Array(await f.arrayBuffer());
let s = "";
for (let i = 0; i < u8.length; i += 0x8000) s += String.fromCharCode.apply(null, u8.subarray(i, i + 0x8000));
return { b64: btoa(s), name: f.name || "", size: u8.length, type: f.type || "" };
