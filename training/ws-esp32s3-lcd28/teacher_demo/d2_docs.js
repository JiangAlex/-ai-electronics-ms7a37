// Step 1b: inside the opened eprj3 project, create schematic + PCB, bind them to a board.
const step = [];
const cur = await eda.dmt_Project.getCurrentProjectInfo();
step.push({ project: cur && { uuid: cur.uuid, name: cur.friendlyName || cur.name } });
await eda.dmt_Project.waitForReady(undefined, 30000);

let schUuid, pcbUuid, board;
try { schUuid = await eda.dmt_Schematic.createSchematic("Board1"); step.push({ schUuid }); }
catch (e) { step.push({ createSchematic: String(e) }); }
try { pcbUuid = await eda.dmt_Pcb.createPcb("Board1"); step.push({ pcbUuid }); }
catch (e) { step.push({ createPcb: String(e) }); }
await eda.dmt_Project.waitForReady(undefined, 30000);

let schInfo, pcbInfo;
try { schInfo = await eda.dmt_Schematic.getSchematicInfo(schUuid); } catch (e) { step.push({ getSchematicInfo: String(e) }); }
try { pcbInfo = await eda.dmt_Pcb.getPcbInfo(pcbUuid); } catch (e) { step.push({ getPcbInfo: String(e) }); }
step.push({ schParent: schInfo && schInfo.parentBoardName, pcbParent: pcbInfo && pcbInfo.parentBoardName });

if (schUuid && pcbUuid && !(schInfo && schInfo.parentBoardName && pcbInfo && pcbInfo.parentBoardName)) {
  try { board = await eda.dmt_Board.createBoard(schUuid, pcbUuid); step.push({ board }); }
  catch (e) { step.push({ createBoard: String(e) }); }
  await eda.dmt_Project.waitForReady(undefined, 30000);
}
const boards = await eda.dmt_Board.getAllBoardsInfo();
const schs = await eda.dmt_Schematic.getAllSchematicsInfo();
return { step, boards, schematics: schs && schs.map(s => ({ uuid: s.uuid, name: s.name, parent: s.parentBoardName,
  pages: (s.page || []).map(p => ({ uuid: p.uuid, name: p.name })) })) };
