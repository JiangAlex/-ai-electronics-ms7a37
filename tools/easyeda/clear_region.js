// clear_region.js — Kiro teaching tool. Delete every component / flag / wire / net label whose
// anchor (wires: any vertex) lies inside the box. Use it to redo one block.
// args = { page, x1, y1, x2, y2 }   (SCH units, y up)   or   { page, all: true }  to clear the whole page
// Wires are removed when any of their segments crosses the box (not only their end points).
const A = __CLI__.args;
const ALL = A.all === true || A.all === "true";
if (ALL) Object.assign(A, { x1: -1e12, y1: -1e12, x2: 1e12, y2: 1e12 });
for (const k of ["x1", "y1", "x2", "y2"]) { const n = Number(A[k]); if (!Number.isFinite(n)) throw new Error(`${k} is not a number: ${JSON.stringify(A[k])}`); A[k] = n; }
// open the page and wait until the canvas API answers (a fresh session needs a few seconds)
async function openPage(uuid) {
  for (let i = 0; i < 40; i++) {
    try { await eda.dmt_EditorControl.openDocument(uuid); await eda.sch_PrimitiveComponent.getAll(); return; }
    catch (e) { if (i === 39) throw new Error(`page ${uuid} did not become active: ${e}`); }
    await new Promise(r => setTimeout(r, 500));
  }
}
await openPage(A.page);
const inBox = (x, y) => x >= Math.min(A.x1, A.x2) && x <= Math.max(A.x1, A.x2) && y >= Math.min(A.y1, A.y2) && y <= Math.max(A.y1, A.y2);
const comps = (await eda.sch_PrimitiveComponent.getAll()).filter(c => inBox(c.getState_X(), c.getState_Y()));
const wires = (await eda.sch_PrimitiveWire.getAll()).filter(w => {
  const ln = w.getState_Line(); const pts = Array.isArray(ln[0]) ? ln.flat() : ln;
  const bx1 = Math.min(A.x1, A.x2), bx2 = Math.max(A.x1, A.x2), by1 = Math.min(A.y1, A.y2), by2 = Math.max(A.y1, A.y2);
  for (let i = 0; i + 3 < pts.length; i += 2) {            // segment bbox overlaps the box
    const [xa, ya, xb, yb] = pts.slice(i, i + 4).map(Number);
    if (Math.max(xa, xb) >= bx1 && Math.min(xa, xb) <= bx2 && Math.max(ya, yb) >= by1 && Math.min(ya, yb) <= by2) return true;
  }
  for (let i = 0; i + 1 < pts.length; i += 2) if (inBox(Number(pts[i]), Number(pts[i + 1]))) return true; return false; });
const labels = eda.sch_PrimitiveAttribute.getAll ? (await eda.sch_PrimitiveAttribute.getAll()).filter(a => a.getState_Key && a.getState_Key() === "NET" && !a.getState_ParentPrimitiveId() && inBox(a.getState_X(), a.getState_Y())) : [];
if (wires.length) await eda.sch_PrimitiveWire.delete(wires);
if (comps.length) await eda.sch_PrimitiveComponent.delete(comps);
if (labels.length && eda.sch_PrimitiveAttribute.delete) await eda.sch_PrimitiveAttribute.delete(labels);
await eda.sch_Document.save();
return { components: comps.length, wires: wires.length, labels: labels.length };
