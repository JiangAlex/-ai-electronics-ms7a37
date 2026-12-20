"""Two changes the owner asked for on 2026-12-20.

1. "PM ms7a37-pm 待命 閒置 / HW ... / 就可以不要了"

   The Agent panel listed the six roles twice: once as the LED matrix
   (role + colour + state word) and again as six <details> rows carrying
   exactly the same role, profile and state. The matrix already answers
   "一眼就明白 status", so the duplicate rows are noise.

   They are removed. The drill-down is not lost: each matrix cell becomes
   a <details> that carries the same detail block (current task, tool
   calls, last action, gateway) that the rows used to hold.

2. "ds-migrate2 ms7a37-rd 等老闆處理 -> 沒有Button ?"

   ms7a37-ds-migrate-2 was judged done at queue level (2/2 real outputs on
   disk) but its baton status was still the stale "waiting_owner" the
   runner left behind when it was killed. The Web page therefore showed a
   baton that says "等老闆處理" with no button - an impossible state: the
   owner is told to handle something that is already finished and has
   nothing to approve.

   When the queue's real outputs are all present, every baton of that
   queue is reported as done, and the stale "waiting_owner" note is
   dropped. A baton that is genuinely waiting for the owner still gets its
   buttons (that path comes from queue_core.pending_approvals()).
"""
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37/projects/esp32s3-barcode-scanner/06_test")
WEB = ROOT / "web_gui_ms7a37.py"

web = WEB.read_text(encoding="utf-8")

# ================================================================== 1. matrix cells become details
OLD_MATRIX = """ // the glanceable strip: one cell per role, colour carries the state
 const SHORT={running:"執行",waiting:"等批准",answer:"等你答",owner:"等你處理",
              stuck:"卡住",offline:"離線",idle:"閒置",problem:"錯誤",pending:"待確認"};
 const matrix=`<div class="matrix">`+a.map(x=>{
  const c=LEDCLASS[x.state]||"idle";
  const word=SHORT[x.state]||x.state;
  const role=(x.role||"").replace(/（.*?）/g,"").trim()||x.profile;
  return `<div class="mcell" title="${esc(x.role+"（"+x.profile+"）："+word)}">
   <span class="mlamp ${c}"></span><span class="mrole">${esc(role)}</span>
   <span class="mstate ${c}">${esc(word)}</span></div>`}).join("")+`</div>`;"""

NEW_MATRIX = """ // the glanceable strip: one cell per role, colour carries the state.
 // Each cell is also the drill-down: click it for the task detail.
 const SHORT={running:"執行",waiting:"等批准",answer:"等你答",owner:"等你處理",
              stuck:"卡住",offline:"離線",idle:"閒置",problem:"錯誤",pending:"待確認"};
 const detailOf=x=>{
  const s=x.session||{};
  const full=x.last_inbound||s.title||"";
  const calls=s.tool_calls!=null?`累計 ${s.tool_calls}${x.max_turns?`　每輪上限 ${x.max_turns}`:""}`:"無";
  const last=s.last_tool?`${esc(s.last_tool)} <span class="small">${tm(s.last_tool_at)}</span>`:"無";
  const gw=`${esc(x.gateway)}${x.cli.length?`　CLI ${x.cli.length} 個`:""}`;
  const prob=x.last_problem?`<div class="small">${st("problem")} ${esc(x.last_problem.text)} <span class="small">${tm(x.last_problem.at)}</span></div>`:"";
  const flags=(x.flags||[]).map(f=>`<div class="small">${esc(f)}</div>`).join("");
  return `<dl>
   <dt>目前任務</dt><dd>${esc(full)||"無"}${s.source||s.activity?` <span class="small">${esc(s.source||"")} ${esc(s.activity||"")}</span>`:""}</dd>
   <dt>工具呼叫</dt><dd>${calls}</dd>
   <dt>最後動作</dt><dd>${last}</dd>
   <dt>gateway</dt><dd>${gw}</dd>
  </dl>`;
 };
 const matrix=`<div class="matrix">`+a.map(x=>{
  const c=LEDCLASS[x.state]||"idle";
  const word=SHORT[x.state]||x.state;
  const role=(x.role||"").replace(/（.*?）/g,"").trim()||x.profile;
  return `<details class="mcell" title="${esc(x.role+"（"+x.profile+"）："+word)}">
   <summary><span class="mlamp ${c}"></span><span class="mrole">${esc(role)}</span>
    <span class="mstate ${c}">${esc(word)}</span></summary>
   <div class="adetail">${detailOf(x)}</div></details>`}).join("")+`</div>`;"""

assert web.count(OLD_MATRIX) == 1, f"matrix anchor count={web.count(OLD_MATRIX)}"
web = web.replace(OLD_MATRIX, NEW_MATRIX)
print("ok: matrix cells are details")

# drop the duplicated role rows entirely
start_marker = """ document.getElementById("agents").innerHTML=master+matrix+a.map((x,i)=>{"""
end_marker = """  </div></details>`}).join("");
}"""
si = web.index(start_marker)
ei = web.index(end_marker, si) + len(end_marker)
web = web[:si] + """ document.getElementById("agents").innerHTML=master+matrix;
}""" + web[ei:]
print("ok: role rows removed")

compile(web, str(WEB), "exec")
print("SYNTAX OK (web)")

# ================================================================== 2. done queue -> batons are done
OLD_BAT = """                    "batons": [{"id": redact(b.get("id", "")), "profile": b.get("profile", ""),
                                "status": b.get("status", ""), "note": redact(b.get("note", "")),"""
NEW_BAT = """                    "batons": [{"id": redact(b.get("id", "")), "profile": b.get("profile", ""),
                                "status": ("done" if prog["done"] else b.get("status", "")),
                                "note": ("" if prog["done"] else redact(b.get("note", ""))),"""
assert web.count(OLD_BAT) == 1, f"baton anchor count={web.count(OLD_BAT)}"
web = web.replace(OLD_BAT, NEW_BAT)
print("ok: batons follow the real output state")

compile(web, str(WEB), "exec")
print("SYNTAX OK (web) 2")

WEB.write_text(web, encoding="utf-8")
print("web written", len(web))
