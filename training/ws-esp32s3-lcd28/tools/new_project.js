// new_project.js — Kiro teaching tool. Run in a session opened WITHOUT a project path ({"headless": true}).
// Creates an eprj3 project folder under ~/Documents/EasyEDA-Pro/projects/<name>/.
// createProject() may return undefined even when it worked: check the folder by opening <name>.eprj3 next.
// args = { name, desc }
const { name, desc } = __CLI__.args;
if (!/^[A-Za-z0-9_.-]+$/.test(name || "")) throw new Error("name: letters, digits, _ . - only");
const uuid = await eda.dmt_Project.createProject(name, name, undefined, undefined, desc || "", undefined, "eprj3");
return { projectUuid: uuid || null, next: `open {"path": "/home/alex_chiang/Documents/EasyEDA-Pro/projects/${name}/${name}.eprj3", "headless": true}` };
