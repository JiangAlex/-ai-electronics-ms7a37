"""Add an LCE master lamp above the per-role rows.

Owner request (2026-12-20):
    離線 gateway inactive. 用 LCE 不就可以表示,
    最上可以 LCE 表示 Agent status, 紅綠, 再下一檔是各角色

Design:
  * the panel gets a master row at the very top: one big LCE lamp that shows
    the overall agent status (red / amber / green / grey), with a short
    summary of how many roles are in each state
  * below it the individual roles keep their own small LEDs, unchanged
  * the master lamp is the "system" level; the rows are the "channel" level

Overall rule (worst state wins):
    any role bad/stuck/offline  -> red    (something is wrong)
    else any role waiting        -> amber  (something needs the owner)
    else any role running        -> green  (work in progress)
    else                          -> grey   (all idle)

"offline" is red on purpose: a gateway that is not answering is a fault of
the workstation, not a normal idle state. It used to be grey, which hid the
problem - that is what the owner pointed out.
"""
from pathlib import Path

P = Path("/home/alex_chiang/ai-electronics-ms7a37/projects/esp32s3-barcode-scanner/06_test/web_gui_ms7a37.py")
src = P.read_text(encoding="utf-8")

# ---------------------------------------------------------------- 1. CSS for the master lamp
OLD_CSS = """/* the LED itself: a lens with a lit core and a glow */"""
NEW_CSS = """/* ---- LCE master lamp: the overall agent status ---- */
/* one big lens with a glow, plus a label plate beside it */
.lce{margin:0 0 10px;padding:12px 14px;border-radius:8px;
background:linear-gradient(180deg,var(--panel-dark) 0%,#1b242d 100%);
border:1px solid #0d141a;display:flex;align-items:center;gap:16px;
box-shadow:0 2px 6px rgba(8,14,20,.35),0 1px 0 rgba(255,255,255,.07) inset}
.lce .lamp{position:relative;width:38px;height:38px;border-radius:50%;flex:0 0 auto;
background:radial-gradient(circle at 34% 28%,#fff 0%,var(--led-off) 45%,#4c5661 100%);
box-shadow:0 0 0 3px rgba(0,0,0,.45) inset,0 0 0 1px rgba(255,255,255,.12) inset,0 2px 4px rgba(0,0,0,.5)}
.lce .lamp.on{background:radial-gradient(circle at 34% 28%,#fff 0%,var(--led-on) 36%,#0f7a3d 100%);
box-shadow:0 0 0 3px rgba(0,0,0,.45) inset,0 0 0 1px rgba(255,255,255,.12) inset,0 0 16px 5px color-mix(in srgb,var(--led-on) 60%,transparent)}
.lce .lamp.warn{background:radial-gradient(circle at 34% 28%,#fff 0%,var(--led-warn) 36%,#a8791a 100%);
box-shadow:0 0 0 3px rgba(0,0,0,.45) inset,0 0 0 1px rgba(255,255,255,.12) inset,0 0 16px 5px color-mix(in srgb,var(--led-warn) 55%,transparent)}
.lce .lamp.bad{background:radial-gradient(circle at 34% 28%,#fff 0%,var(--led-bad) 36%,#a32424 100%);
box-shadow:0 0 0 3px rgba(0,0,0,.45) inset,0 0 0 1px rgba(255,255,255,.12) inset,0 0 18px 6px color-mix(in srgb,var(--led-bad) 65%,transparent)}
.lce .lamp.idle{background:radial-gradient(circle at 34% 28%,#fff 0%,var(--led-idle) 38%,#38424d 100%);
box-shadow:0 0 0 3px rgba(0,0,0,.45) inset,0 0 0 1px rgba(255,255,255,.12) inset,0 0 8px 2px color-mix(in srgb,var(--led-idle) 40%,transparent)}
.lce .lce-txt{display:flex;flex-direction:column;gap:3px;min-width:0}
.lce .lce-state{color:#eef4f9;font-weight:700;font-size:15px;letter-spacing:.04em}
.lce .lce-note{color:#9fb0bf;font-size:12px}
.lce .lce-counts{margin-left:auto;display:flex;gap:6px;flex-wrap:wrap;justify-content:flex-end}
.lce .chip{display:inline-flex;align-items:center;gap:5px;padding:3px 9px;border-radius:11px;
background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.12);color:#cfdae4;font-size:12px}
/* the LED itself: a lens with a lit core and a glow */"""

assert src.count(OLD_CSS) == 1, f"css anchor count={src.count(OLD_CSS)}"
src = src.replace(OLD_CSS, NEW_CSS)
print("ok: lce css")

# ---------------------------------------------------------------- 2. JS: overall state + master row
OLD_JS = """function agents(a){
 document.getElementById("agents").innerHTML=a.map((x,i)=>{"""

NEW_JS = """// overall workstation state, worst case wins
function overallState(a){
 if(!a||!a.length)return{cls:"idle",label:"沒有 Agent",note:"找不到任何 profile"};
 const bad=a.filter(x=>x.state==="stuck"),off=a.filter(x=>x.state==="offline"),
       wait=a.filter(x=>["waiting","answer","owner"].includes(x.state)),
       run=a.filter(x=>x.state==="running"),idle=a.filter(x=>x.state==="idle");
 if(bad.length)return{cls:"bad",label:"有異常",note:`${bad.length} 個角色疑似卡住`};
 if(off.length)return{cls:"bad",label:"離線",note:`${off.length} 個角色 gateway 未回應（inactive）`};
 if(wait.length)return{cls:"warn",label:"等待處理",note:`${wait.length} 個角色等你批准或回覆`};
 if(run.length)return{cls:"on",label:"執行中",note:`${run.length} 個角色正在工作`};
 return{cls:"idle",label:"全部閒置",note:`${idle.length} 個角色待命`};
}
function agents(a){
 const o=overallState(a);
 const counts={};
 for(const x of a){const c=LEDCLASS[x.state]||"idle";counts[c]=(counts[c]||0)+1;}
 const chips=Object.entries(counts).map(([c,n])=>`<span class="chip"><span class="led ${c}"></span>${esc(LABEL[c==="on"?"running":c==="warn"?"waiting":c==="bad"?"stuck":"idle"]||c)} ${n}</span>`).join("");
 const master=`<div class="lce"><span class="lamp ${o.cls}"></span>
  <span class="lce-txt"><span class="lce-state">Agent status：${esc(o.label)}</span>
  <span class="lce-note">${esc(o.note)}</span></span>
  <span class="lce-counts">${chips}</span></div>`;
 document.getElementById("agents").innerHTML=master+a.map((x,i)=>{"""

assert src.count(OLD_JS) == 1, f"js anchor count={src.count(OLD_JS)}"
src = src.replace(OLD_JS, NEW_JS)
print("ok: lce js")

compile(src, str(P), "exec")
print("SYNTAX OK")
P.write_text(src, encoding="utf-8")
print("written", len(src))
