// Step 1: create an offline eprj3 project with one board (schematic + PCB) and open the schematic page.
const name = "kiro_eda_feasibility_" + __CLI__.args.tag;
const projectUuid = await eda.dmt_Project.createProject(name, name, undefined, undefined,
  "Kiro feasibility test - NOT a real design", undefined, "eprj3");
if (!projectUuid) throw new Error("createProject returned undefined");
await eda.dmt_Project.openProject(projectUuid);
await eda.dmt_Project.waitForReady(projectUuid, 30000);

const schUuid = await eda.dmt_Schematic.createSchematic("Board1");
const pcbUuid = await eda.dmt_Pcb.createPcb("Board1");
await eda.dmt_Project.waitForReady(projectUuid, 30000);
let schInfo = await eda.dmt_Schematic.getSchematicInfo(schUuid);
let pcbInfo = await eda.dmt_Pcb.getPcbInfo(pcbUuid);
let boardName = schInfo && schInfo.parentBoardName;
if (!boardName || !(pcbInfo && pcbInfo.parentBoardName)) {
  boardName = await eda.dmt_Board.createBoard(schUuid, pcbUuid);
  await eda.dmt_Project.waitForReady(projectUuid, 30000);
  schInfo = await eda.dmt_Schematic.getSchematicInfo(schUuid);
  pcbInfo = await eda.dmt_Pcb.getPcbInfo(pcbUuid);
}
const pages = (schInfo && schInfo.page) || [];
const pageUuid = pages.length ? pages[0].uuid : undefined;
return { projectUuid, name, schUuid, pcbUuid, boardName,
         schParentBoard: schInfo && schInfo.parentBoardName, pcbParentBoard: pcbInfo && pcbInfo.parentBoardName,
         pageUuid, schInfoKeys: schInfo ? Object.keys(schInfo) : null };
