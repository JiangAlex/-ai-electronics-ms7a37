"""Web GUI part of the 2026-12-20 queue layout fix.

(queue_core.py was already patched by the first run of this script.)

1. The queue section became far too long.

   Root cause (a CSS grid placement bug, not a content problem):
   `.gate` is `grid-template-columns:48px 1fr auto` and the inline approval
   block was appended as the FOURTH child of that grid. Grid auto-placement
   put it in row 2, column 1 - the 48px column meant for the baton number.
   The whole pending-approval command was therefore squeezed into 48px and
   overflowed sideways, which is what made the page read as "too long" and
   horizontal instead of vertical.

   Fix: `.approval-inline` spans the full grid width (`grid-column:1/-1`),
   and the approval block gets a proper vertical stack: the command sits in
   a scrollable, wrapping code box with a capped height, the description
   below it, and the action buttons on their own row.

2. "啟動佇列" listed requests that had already finished.

   `describe_requests()` now reports a `done` flag, so the Web GUI splits
   the list into "可啟動" and "已完成" - the finished ones get no button.
"""
from pathlib import Path

WEB = Path("/home/alex_chiang/ai-electronics-ms7a37/projects/esp32s3-barcode-scanner/06_test/web_gui_ms7a37.py")
web = WEB.read_text(encoding="utf-8")

OLD_CSS = """.empty{padding:10px 12px;color:var(--muted)}
/* ---- industrial panel + LED indicators ---- */"""

NEW_CSS = """.empty{padding:10px 12px;color:var(--muted)}
/* ---- pending approvals: a vertical stack, never a wide horizontal band ---- */
.approval-inline{grid-column:1/-1;margin-top:8px;border-left:3px solid var(--warn);
padding:8px 10px;background:var(--warn-bg);border-radius:0 6px 6px 0}
.approval-item+.approval-item{margin-top:10px;padding-top:10px;border-top:1px solid rgba(0,0,0,.1)}
.approval-item details{margin:0}
.approval-item summary{cursor:pointer;font-weight:600;color:var(--warn)}
/* the command is the tall part: wrap it, cap the height, let it scroll */
.approval-item pre{margin:6px 0 0;padding:8px 10px;border-radius:6px;
background:var(--surface);border:1px solid var(--line);
font-family:ui-monospace,"SF Mono",Menlo,Consolas,monospace;
font-size:var(--t-xs);line-height:1.55;white-space:pre-wrap;word-break:break-word;
overflow-wrap:anywhere;max-height:180px;overflow:auto}
.approval-item .small{margin-top:6px}
.approval-item .act{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-top:8px}
.approval-item .act button{margin-right:0}
/* ---- industrial panel + LED indicators ---- */"""

if ".approval-inline{grid-column:1/-1" not in web:
    assert web.count(OLD_CSS) == 1, f"css anchor count={web.count(OLD_CSS)}"
    web = web.replace(OLD_CSS, NEW_CSS)
    print("ok: web css")
else:
    print("skip: web css already applied")

OLD_DIV = '<div style="margin-top:8px"><button class="btn-ok" data-file='
NEW_DIV = '<div class="act"><button class="btn-ok" data-file='
n = web.count(OLD_DIV)
if n:
    web = web.replace(OLD_DIV, NEW_DIV)
print(f"ok: web approval buttons x{n}")

OLD_REQ = """function requests(){
  const el=document.getElementById("requests");
  if(!REQS.length){el.innerHTML='<div class="list"><div class="empty">沒有可啟動的 request</div></div>';return}
  el.innerHTML=`<div class="list"><div class="item"><b>PM 寫好的 request</b>　<span class="small">啟動＝讓該 profile 真的開工</span>
  <span class="small" id="run-msg">${esc(RUNMSG)}</span></div>`+
  REQS.map(r=>`<div class="item"><b>${esc(r.id)}</b>
   <div class="small">${esc(r.summary||"")}</div>
   <div class="small">棒次：${esc((r.batons||[]).map(b=>b[0]+"("+b[1]+")").join("、"))}${r.state?"　｜　目前狀態："+esc(r.state):""}</div>
   <button class="btn-ok" onclick="startQueue('${esc(r.id)}',this)">啟動</button></div>`).join("")+'</div>';
}"""

NEW_REQ = """function requests(){
  const el=document.getElementById("requests");
  if(!REQS.length){el.innerHTML='<div class="list"><div class="empty">沒有可啟動的 request</div></div>';return}
  const todo=REQS.filter(r=>!r.done);       // not finished yet -> can be started
  const done=REQS.filter(r=>r.done);        // already finished -> no button
  const row=(r,can)=>`<div class="item"><b>${esc(r.id)}</b>
   <div class="small">${esc(r.summary||"")}</div>
   <div class="small">棒次：${esc((r.batons||[]).map(b=>b[0]+"("+b[1]+")").join("、"))}${r.state?"　｜　目前狀態："+esc(r.state):""}</div>
   ${can?`<button class="btn-ok" onclick="startQueue('${esc(r.id)}',this)">啟動</button>`:`<span class="small">已完成，不用再啟動</span>`}</div>`;
  let html=`<div class="list"><div class="item"><b>可啟動的 request</b>　<span class="small">啟動＝讓該 profile 真的開工</span>
  <span class="small" id="run-msg">${esc(RUNMSG)}</span></div>`;
  html+=todo.length?todo.map(r=>row(r,true)).join(""):'<div class="item empty">沒有待啟動的 request</div>';
  html+='</div>';
  if(done.length){
   html+=`<div class="list" style="margin-top:12px"><div class="item"><b>已完成的 request</b>　<span class="small">不需要再啟動</span></div>`
    +done.map(r=>row(r,false)).join("")+'</div>';
  }
  el.innerHTML=html;
}"""

if "const todo=REQS.filter" not in web:
    assert web.count(OLD_REQ) == 1, f"requests anchor count={web.count(OLD_REQ)}"
    web = web.replace(OLD_REQ, NEW_REQ)
    print("ok: web requests split")
else:
    print("skip: web requests split already applied")

compile(web, str(WEB), "exec")
print("SYNTAX OK")
WEB.write_text(web, encoding="utf-8")
print("web written", len(web))
