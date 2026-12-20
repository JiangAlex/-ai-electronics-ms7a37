// Demo step 1: create eprj3 project + schematic + PCB + board (pattern verified in _eda_tests/s1).
const name = __CLI__.args.name;
const projectUuid = await eda.dmt_Project.createProject(name, name, undefined, undefined, __CLI__.args.desc, undefined, "eprj3");
return { projectUuid: projectUuid === undefined ? "undefined (expected; check folder)" : projectUuid };
