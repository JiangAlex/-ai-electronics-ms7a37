// init_docs.js — Kiro teaching tool (tested 2026-12-10). Run in a session opened ON the project (.eprj3 path).
// Makes sure the project has Board1 = Schematic1 + PCB1 and returns the schematic page uuid.
// createSchematic / createPcb return undefined and the project tree updates a few seconds later,
// so this polls getAllBoardsInfo() instead of trusting the return values. Safe to run again.
const sleep = ms => new Promise(r => setTimeout(r, ms));
const boardsNow = async () => ((await eda.dmt_Board.getAllBoardsInfo()) || []).filter(b => b.schematic && (b.schematic.page || []).length);
let boards = await boardsNow();
let created = false;
if (!boards.length) {
  await eda.dmt_Schematic.createSchematic("Board1");
  await eda.dmt_Pcb.createPcb("Board1");
  created = true;
  for (let i = 0; i < 30 && !boards.length; i++) { await sleep(1000); boards = await boardsNow(); }
}
if (!boards.length) throw new Error("no board with a schematic page after 30 s");
const b = boards[0];
return { created, board: b.name, schematicUuid: b.schematic.uuid, pageUuid: b.schematic.page[0].uuid,
         pageName: b.schematic.page[0].name, pcbUuid: b.pcb ? b.pcb.uuid : null };
