"""Two fixes the owner reported on 2026-12-20.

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

   `describe_requests()` already returns the queue state, but the Web GUI
   rendered a "啟動" button for every request, including one whose state is
   `done`. Re-running a finished request does nothing useful: relay_queue
   skips the batons that are already done.

   Fix: `describe_requests()` now also reports `done`, and the Web GUI
   splits the list into "可啟動" and "已完成" (the finished ones show no
   button at all). The CLI listing says the same thing.

   A dry-run state is NOT treated as done: it never did the work, so it
   stays runnable.
"""
from pathlib import Path

WEB = Path("/home/alex_chiang/ai-electronics-ms7a37/projects/esp32s3-barcode-scanner/06_test/web_gui_ms7a37.py")
CORE = Path("/home/alex_chiang/ai-electronics-ms7a37/projects/esp32s3-barcode-scanner/06_test/queue_core.py")

# ------------------------------------------------------------------ queue_core.py
core = CORE.read_text(encoding="utf-8")

OLD_STATE = """    state = ""
    sf = STATE_DIR / f"{rid}.state.json"
    if sf.exists():
        try:
            st = json.loads(sf.read_text(encoding="utf-8"))
            status = str(st.get("status") or "")
            if st.get("dry_run"):
                # a dry-run only exercises the flow; it never did the work
                state = f"dry-run 完成（未真正執行，status={status}）"
            else:
                state = status
        except Exception:
            state = ""
"""

NEW_STATE = """    state = ""
    done = False
    sf = STATE_DIR / f"{rid}.state.json"
    if sf.exists():
        try:
            st = json.loads(sf.read_text(encoding="utf-8"))
            status = str(st.get("status") or "")
            if st.get("dry_run"):
                # a dry-run only exercises the flow; it never did the work
                state = f"dry-run 完成（未真正執行，status={status}）"
            else:
                state = status
                done = status == "done"
        except Exception:
            state = ""
"""

assert core.count(OLD_STATE) == 1, f"state anchor count={core.count(OLD_STATE)}"
core = core.replace(OLD_STATE, NEW_STATE)
print("ok: core state + done flag")

OLD_RET = """        "needs": needs,
        "state": state,
    }"""
NEW_RET = """        "needs": needs,
        "state": state,
        "done": done,
    }"""
assert core.count(OLD_RET) == 1, f"return anchor count={core.count(OLD_RET)}"
core = core.replace(OLD_RET, NEW_RET)
print("ok: core return field")

OLD_TXT = """        if d["state"]:
            detail.append(f"目前狀態：{d['state']}")"""
NEW_TXT = """        if d["state"]:
            detail.append(f"目前狀態：{d['state']}")
        if d.get("done"):
            detail.append("已完成，不必再啟動")"""
assert core.count(OLD_TXT) == 1, f"text anchor count={core.count(OLD_TXT)}"
core = core.replace(OLD_TXT, NEW_TXT)
print("ok: core cli text")

compile(core, str(CORE), "exec")
CORE.write_text(core, encoding="utf-8")
print("core written", len(core))

# ------------------------------------------------------------------ web_gui_ms7a37.py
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

assert web.count(OLD_CSS) == 1, f"css anchor count={web.count(OLD_CSS)}"
web = web.replace(OLD_CSS, NEW_CSS)
print("ok: web css")

# both approval builders wrap their buttons in the same div; replace_all
OLD_DIV = '<div style="margin-top:8px"><button class="btn-ok" data-file='
NEW_DIV = '<div class="act"><button class="btn-ok" data-file='
n = web.count(OLD_DIV)
assert n == 2, f"approval button div count={n}"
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

assert web.count(OLD_REQ) == 1, f"requests anchor count={web.count(OLD_REQ)}"
web = web.replace(OLD_REQ, NEW_REQ)
print("ok: web requests split")

compile(web, str(WEB), "exec")
print("SYNTAX OK")
WEB.write_text(web, encoding="utf-8")
print("web written", len(web))
