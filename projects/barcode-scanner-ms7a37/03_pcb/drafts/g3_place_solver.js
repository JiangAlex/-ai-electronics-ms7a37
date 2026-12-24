// g3_place_solver.js — G3 擺件求解器（ms7a37-product, 2026-12-25）
// 用法：MCP invoke --code-file <此檔> --args {"op":"solve"|"apply"}
// 判準（全部以 EasyEDA 實測 bbox 為準，mm，原點左下、Y 向上）：
//   板框 49.9 x 69.0（D-021 4 層；板框為 G1 暫定值，未經 G4 確認）
//   板邊距 >= 0.75 mm（連接器 J2-J6 與天線模組 U1 除外，理由見報告 §3）
//   天線禁布區 ANT_KEEPOUT x15.3-34.3 / y62.0-69.0（U1 天線本體所在，除 U1 外不得有任何元件）
//   同層 bbox 不得重疊（額外間距 0.15 mm）
const A = __CLI__.args;
const K = 39.37007874;
const W = 49.9, H = 69.0, EDGE = 0.75, GAP = 0.15, RADIUS = 8, STEP = 0.25;
const KEEP = [{ name: "ANT_KEEPOUT", x1: 15.3, y1: 62.0, x2: 34.3, y2: 69.0 }];
const EX = ["J2", "J3", "J4", "J5", "J6", "U1"];

async function openPcb(uuid) {
  for (let i = 0; i < 40; i++) {
    try { await eda.dmt_EditorControl.openDocument(uuid); await eda.pcb_PrimitiveComponent.getAll(); return; }
    catch (e) { if (i === 39) throw new Error("pcb " + uuid + " did not become active: " + e); }
    await new Promise(r => setTimeout(r, 500));
  }
}
await openPcb(A.pcb || "780a73dc2883f659");

const comps = await eda.pcb_PrimitiveComponent.getAll();
const info = {};
for (const c of comps) {
  const id = c.getState_PrimitiveId();
  const b = await eda.pcb_Primitive.getPrimitivesBBox([id]);
  info[c.getState_Designator()] = { id: id, w: (b.maxX - b.minX) / K, h: (b.maxY - b.minY) / K, layer: c.getState_Layer() };
}

const bb = (r, x, y) => { const s = info[r]; return [x - s.w / 2, y - s.h / 2, x + s.w / 2, y + s.h / 2]; };
const placed = [];
const conf = (b, l) => {
  for (const q of placed) {
    if (q.l !== l) continue;
    if (b[0] < q.b[2] + GAP && b[2] + GAP > q.b[0] && b[1] < q.b[3] + GAP && b[3] + GAP > q.b[1]) return q.r;
  }
  return null;
};
const ok = (r, x, y) => {
  const s = info[r]; const b = bb(r, x, y);
  if (b[0] < 0 || b[1] < 0 || b[2] > W || b[3] > H) return false;
  if (EX.indexOf(r) < 0) {
    const m = [b[0], b[1], W - b[2], H - b[3]];
    if (Math.min(m[0], m[1], m[2], m[3]) < EDGE) return false;
  }
  for (const k of KEEP) {
    if (r === "U1") continue;
    if (b[0] < k.x2 && b[2] > k.x1 && b[1] < k.y2 && b[3] > k.y1) return false;
  }
  if (conf(b, s.layer)) return false;
  return true;
};

// FIXED：天線模組頂緣齊板緣、連接器靠板緣（功能分區錨點）
const FIXED = {
  U1: [24.8, 55.917],   // WROOM-1，天線端在上緣
  J2: [2.0, 42.0],      // 掃碼模組排針，左緣
  J3: [41.45, 26.0],   // microSD 卡座，右下
  J4: [7.0, 6.0],      // USB-C 母座，左下
  J5: [5.0, 20.0],     // 電池接點，左中
  J6: [30.0, 8.2],     // 跨板連接器，下緣
};
// PREF：功能分區的期望中心（求解器可在 ±RADIUS mm 內微調，STEP 網格）
const PREF = {
  // 電源樹（左上）：buck-boost U3、單電感 L1、輸入電容、FB 分壓、輸出電容群
  U3: [7.0, 59.0], L1: [7.0, 53.0], C10: [11.5, 60.5], C11: [11.5, 57.0], C14: [11.5, 53.5],
  R1: [11.5, 49.5], R2: [11.5, 46.0], C12: [7.0, 45.0], C13: [7.0, 40.0], C24: [7.0, 35.0],
  // SYS_3V3 高頻去耦
  C15: [12.0, 32.0], C16: [12.0, 28.5], C18: [8.0, 31.0], C19: [12.0, 25.0], C20: [8.0, 24.0], C21: [12.0, 21.0],
  // 掃碼介面（左中，近 J2）
  R8: [7.5, 30.0], R9: [7.5, 26.5], R10: [7.5, 23.0],
  // 主電源開關 SW1（電池側）
  SW1: [12.5, 17.0],
  // MCU 週邊（右上）：BOOT/EN 上拉、去耦、按鍵
  R3: [37.0, 56.0], R4: [37.0, 59.0], C23: [37.0, 51.0], SW2: [42.0, 45.0], SW3: [42.0, 40.0],
  // I²C 電量計（中右）
  U4: [45.0, 58.0], C17: [45.0, 54.0], R5: [45.0, 50.5], R6: [37.0, 48.0], R7: [41.0, 48.0],
  // SD 拉高（右下，近 J3）
  R11: [36.0, 21.0], R12: [36.0, 17.5],
  // USB-C 與充電（USB 資料線近 J4）
  D1: [14.5, 6.0], C22: [18.0, 6.0], R13: [21.5, 6.0], R14: [14.5, 11.0],
  U2: [22.0, 11.0], R16: [26.0, 11.0], R15: [26.0, 15.0],
};

for (const r of Object.keys(FIXED)) placed.push({ r: r, b: bb(r, FIXED[r][0], FIXED[r][1]), l: info[r].layer });
const fixedConflicts = [];
for (const r of Object.keys(FIXED)) {
  const b = bb(r, FIXED[r][0], FIXED[r][1]);
  const c = conf(b, info[r].layer);
  if (c) fixedConflicts.push([r, c]);
}
const unplaced = [];
const chosen = {};
for (const r of Object.keys(PREF)) {
  if (!info[r]) { unplaced.push([r, "NO_COMPONENT"]); continue; }
  const p = PREF[r];
  const cd = [];
  for (let x = Math.max(0.5, p[0] - RADIUS); x <= Math.min(W - 0.5, p[0] + RADIUS); x += STEP)
    for (let y = Math.max(0.5, p[1] - RADIUS); y <= Math.min(H - 0.5, p[1] + RADIUS); y += STEP)
      cd.push([Math.pow(x - p[0], 2) + Math.pow(y - p[1], 2), x, y]);
  cd.sort((a, b) => a[0] - b[0]);
  let done = false;
  for (const q of cd) {
    if (ok(r, q[1], q[2])) {
      chosen[r] = [q[1], q[2]];
      placed.push({ r: r, b: bb(r, q[1], q[2]), l: info[r].layer });
      done = true; break;
    }
  }
  if (!done) unplaced.push([r, "NO_FREE_SLOT"]);
}

if (A.op === "apply") {
  const g = await eda.pcb_Document.beginCommandGroup("g3 place solve");
  const gid = g && g.groupId;
  if (!gid) throw new Error("beginCommandGroup returned no groupId");
  try {
    for (const r of Object.keys(FIXED)) await eda.pcb_PrimitiveComponent.modify(info[r].id, { x: FIXED[r][0] * K, y: FIXED[r][1] * K });
    for (const r of Object.keys(chosen)) await eda.pcb_PrimitiveComponent.modify(info[r].id, { x: chosen[r][0] * K, y: chosen[r][1] * K });
    await eda.pcb_Document.commitCommandGroup(gid);
  } catch (e) {
    await eda.pcb_Document.rollbackCommandGroup(gid);
    throw new Error("modify failed (rolled back): " + e);
  }
}
return { total: Object.keys(info).length, fixedConflicts: fixedConflicts, unplaced: unplaced, chosen: chosen };
