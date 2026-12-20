"""Make the result of pressing 啟動 visible.

The owner: "啟動佇列->ms7a37-parts-verify-1->無法按 啟動 ?"

The button did work - POST /api/run returned ok and the queue really
started (pid alive, HW turned green). What the owner saw was nothing:

  * the result was a bare <span id="run-msg"> with display:inline and
    0x0 size, in muted grey, at the very top of the section;
  * the message contains newlines, which HTML folds into spaces, so it
    became one long unreadable line;
  * nothing changed for 1.2 s and then the section was re-rendered, so a
    press looked like a no-op.

Now the result is a visible banner: it keeps the line breaks, it is
coloured by outcome, it stays put, and the button is disabled while the
request is in flight so a second press cannot start it twice.
"""
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37/projects/esp32s3-barcode-scanner/06_test")
WEB = ROOT / "web_gui_ms7a37.py"

web = WEB.read_text(encoding="utf-8")

# ------------------------------------------------------------------ CSS
OLD_CSS = """/* an expired approval is not a live one */"""
NEW_CSS = """/* the result of pressing 啟動 must be impossible to miss */
.run-banner{display:block;margin:0 0 10px;padding:9px 11px;border-radius:6px;
border:1px solid var(--line);border-left:3px solid var(--muted);background:var(--panel);
white-space:pre-wrap;overflow-wrap:anywhere;font-size:var(--t-sm);color:var(--ink);line-height:1.45}
.run-banner.ok{border-left-color:var(--led-on);background:#f2fbf5}
.run-banner.err{border-left-color:var(--led-bad);background:#fdf4f4}
.run-banner .run-hd{display:block;font-weight:650;margin-bottom:3px}
.run-banner .run-body{display:block;color:var(--muted);font-size:var(--t-xs)}
/* an expired approval is not a live one */"""
assert web.count(OLD_CSS) == 1, f"css anchor count={web.count(OLD_CSS)}"
web = web.replace(OLD_CSS, NEW_CSS)
print("ok: run banner css")

# ------------------------------------------------------------------ JS state
OLD_STATE = """let REQS=[];
let RUNMSG="";   // kept across the 30s re-render so the result is not lost"""
NEW_STATE = """let REQS=[];
let RUNMSG="";   // kept across the 30s re-render so the result is not lost
let RUNOK=false;
let RUNBUSY=false;   // a press is in flight - do not allow a second one"""
assert web.count(OLD_STATE) == 1, f"state anchor count={web.count(OLD_STATE)}"
web = web.replace(OLD_STATE, NEW_STATE)
print("ok: run state")

# ------------------------------------------------------------------ startQueue
OLD_START = """async function startQueue(rid,btn){
 if(btn) btn.disabled=true;
 try{
  const r=await fetch("/api/run",{method:"POST",headers:{"Content-Type":"application/json"},
    body:JSON.stringify({request_id:rid})});
  const j=await r.json();
  RUNMSG=(j.message||"");
  if(j.ok) setTimeout(()=>load(),1200);
 }catch(e){ RUNMSG="失敗："+e; }
 if(btn) btn.disabled=false;
 requests();
}"""
NEW_START = """async function startQueue(rid,btn){
 if(RUNBUSY){ return; }
 RUNBUSY=true;
 if(btn){ btn.disabled=true; btn.textContent="啟動中…"; }
 RUNMSG="正在啟動 "+rid+" …"; RUNOK=false;
 requests();
 try{
  const r=await fetch("/api/run",{method:"POST",headers:{"Content-Type":"application/json"},
    body:JSON.stringify({request_id:rid})});
  const j=await r.json();
  RUNMSG=(j.message||"");
  RUNOK=!!j.ok;
  if(j.ok) setTimeout(()=>load(),1200);
 }catch(e){ RUNMSG="失敗："+e; RUNOK=false; }
 RUNBUSY=false;
 if(btn){ btn.disabled=false; btn.textContent="啟動"; }
 requests();
}"""
assert web.count(OLD_START) == 1, f"start anchor count={web.count(OLD_START)}"
web = web.replace(OLD_START, NEW_START)
print("ok: startQueue")

# ------------------------------------------------------------------ banner markup
OLD_MSG = """ let html=`<span class="small" id="run-msg">${esc(RUNMSG)}</span>`;"""
NEW_MSG = """ let html="";
 if(RUNMSG){
  const hd=RUNOK?"已送出":"啟動失敗";
  const lines=RUNMSG.split("\\n");
  const body=lines.length>1?lines.slice(1).join("\\n"):lines[0];
  html+=`<div class="run-banner ${RUNOK?"ok":"err"}" id="run-msg">
   <span class="run-hd">${esc(hd)}：${esc(lines[0])}</span>
   ${body?`<span class="run-body">${esc(body)}</span>`:""}</div>`;
 }"""
assert web.count(OLD_MSG) == 1, f"msg anchor count={web.count(OLD_MSG)}"
web = web.replace(OLD_MSG, NEW_MSG)
print("ok: banner markup")

compile(web, str(WEB), "exec")
print("SYNTAX OK (web)")

WEB.write_text(web, encoding="utf-8")
print("web written", len(web))
