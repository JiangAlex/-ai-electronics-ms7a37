"""Make the Agent panel readable at a glance.

The owner asked: "Agent 狀態面板：要一眼就明白 status".

Until now the summary row carried only the role, the profile plate and a
status chip; everything that says WHAT the agent is actually doing (the
current task, how long it has been running, the last tool) was hidden
behind a click.

The first layer now carries, without any click:
    LED | role | profile | status word | current task | elapsed time

and the details (tool calls, last action, gateway) stay in the expandable
part.

Also: the overall state gets a plain sentence instead of "Agent status："
so the top line reads as a conclusion, not a label.
"""
from pathlib import Path

WEB = Path("/home/alex_chiang/ai-electronics-ms7a37/projects/esp32s3-barcode-scanner/06_test/web_gui_ms7a37.py")
web = WEB.read_text(encoding="utf-8")

# ------------------------------------------------------------------ CSS
OLD_CSS = """.agent .astate{margin-left:auto;display:flex;align-items:center;gap:8px}"""

NEW_CSS = """.agent .astate{margin-left:auto;display:flex;align-items:center;gap:8px}
/* the first layer has to answer "what is it doing" without a click */
.agent .atask{font-weight:500;color:var(--text);max-width:46ch;overflow:hidden;
text-overflow:ellipsis;white-space:nowrap}
.agent .atask.empty{color:var(--muted);font-weight:400}
.agent .atime{font-variant-numeric:tabular-nums;color:var(--muted);font-size:var(--t-xs);
white-space:nowrap}
.agent .astate .st{font-size:var(--t-sm)}
.agent .alead{display:flex;align-items:center;gap:10px;min-width:0;flex:1}
.agent .alead .arole{flex:0 0 auto}"""

assert web.count(OLD_CSS) == 1, f"css anchor count={web.count(OLD_CSS)}"
web = web.replace(OLD_CSS, NEW_CSS)
print("ok: css")

# ------------------------------------------------------------------ JS
OLD_JS = """ document.getElementById("agents").innerHTML=master+a.map((x,i)=>{
  const s=x.session||{};const task=x.last_inbound||s.title||"";
  const calls=s.tool_calls!=null?`累計 ${s.tool_calls}${x.max_turns?`　每輪上限 ${x.max_turns}`:""}`:"無";
  const last=s.last_tool?`${esc(s.last_tool)} <span class="small">${tm(s.last_tool_at)}</span>`:"無";
  const gw=`${esc(x.gateway)}${x.cli.length?`　CLI ${x.cli.length} 個`:""}`;
  const prob=x.last_problem?`<div class="small">${st("problem")} ${esc(x.last_problem.text)} <span class="small">${tm(x.last_problem.at)}</span></div>`:"";
  const flags=(x.flags||[]).map(f=>`<div class="small">${esc(f)}</div>`).join("");
  return `<details class="agent" id="agent-${i}">
  <summary><span class="arole">${led(x.state)}<span>${esc(x.role)}</span>
    <span class="nameplate">${esc(x.profile)}</span></span>
   <span class="astate">${st(x.state)}<span class="small">${esc(x.note)}</span></span></summary>
  <div class="adetail">
   ${flags}${prob}
   <dl>
    <dt>目前任務</dt><dd>${esc(task)||"無"}${s.source||s.activity?` <span class="small">${esc(s.source||"")} ${esc(s.activity||"")}</span>`:""}</dd>
    <dt>工具呼叫</dt><dd>${calls}</dd>
    <dt>最後動作</dt><dd>${last}</dd>
    <dt>gateway</dt><dd>${gw}</dd>
   </dl>
  </div></details>`}).join("");
}"""

NEW_JS = """ document.getElementById("agents").innerHTML=master+a.map((x,i)=>{
  const s=x.session||{};
  const full=x.last_inbound||s.title||"";
  // what it is doing, readable at a glance
  const doing=(x.state==="running"&&x.last_inbound)?x.last_inbound
              :(s.source==="api_server"?(s.activity||s.title||"")
              :(s.title||""));
  const task=doing||"";
  const calls=s.tool_calls!=null?`累計 ${s.tool_calls}${x.max_turns?`　每輪上限 ${x.max_turns}`:""}`:"無";
  const last=s.last_tool?`${esc(s.last_tool)} <span class="small">${tm(s.last_tool_at)}</span>`:"無";
  const gw=`${esc(x.gateway)}${x.cli.length?`　CLI ${x.cli.length} 個`:""}`;
  const prob=x.last_problem?`<div class="small">${st("problem")} ${esc(x.last_problem.text)} <span class="small">${tm(x.last_problem.at)}</span></div>`:"";
  const flags=(x.flags||[]).map(f=>`<div class="small">${esc(f)}</div>`).join("");
  // the first layer says what is happening; the detail block keeps the rest
  const brief=x.state==="running"?(task||"處理中")
              :x.state==="waiting"?"等你批准"
              :x.state==="answer"?"等你回答"
              :x.state==="owner"?"等你處理"
              :x.state==="stuck"?"疑似卡住"
              :x.state==="offline"?"gateway 未回應"
              :x.state==="problem"?"有錯誤"
              :"沒有進行中的工作";
  const age=x.activity_age!=null?durShort(x.activity_age):"";
  return `<details class="agent" id="agent-${i}">
  <summary><span class="alead"><span class="arole">${led(x.state)}<span>${esc(x.role)}</span>
    <span class="nameplate">${esc(x.profile)}</span></span>
   <span class="atask${task?"":" empty"}" title="${esc(full||task)}">${esc(brief)}</span></span>
   <span class="astate">${st(x.state)}${age?`<span class="atime">${esc(age)}</span>`:""}</span></summary>
  <div class="adetail">
   ${flags}${prob}
   <dl>
    <dt>目前任務</dt><dd>${esc(full)||"無"}${s.source||s.activity?` <span class="small">${esc(s.source||"")} ${esc(s.activity||"")}</span>`:""}</dd>
    <dt>工具呼叫</dt><dd>${calls}</dd>
    <dt>最後動作</dt><dd>${last}</dd>
    <dt>gateway</dt><dd>${gw}</dd>
   </dl>
  </div></details>`}).join("");
}"""

assert web.count(OLD_JS) == 1, f"js anchor count={web.count(OLD_JS)}"
web = web.replace(OLD_JS, NEW_JS)
print("ok: js")

# ------------------------------------------------------------------ the elapsed helper
OLD_TM = """const tm=t=>t?new Date(t*1000).toLocaleString("zh-TW",{hour12:false,month:"2-digit",day:"2-digit",hour:"2-digit",minute:"2-digit"}):"";"""
NEW_TM = OLD_TM + """
// short elapsed time, for the at-a-glance column
const durShort=s=>{s=Math.max(0,Math.floor(s));if(s<60)return s+" 秒";
 if(s<3600)return Math.floor(s/60)+" 分";return Math.floor(s/3600)+" 小時 "+Math.floor(s%3600/60)+" 分";};"""
assert web.count(OLD_TM) == 1, f"tm anchor count={web.count(OLD_TM)}"
web = web.replace(OLD_TM, NEW_TM)
print("ok: durShort")

# ------------------------------------------------------------------ the top line reads as a conclusion
OLD_M = """  <span class="lce-txt"><span class="lce-state">Agent status：${esc(o.label)}</span>"""
NEW_M = """  <span class="lce-txt"><span class="lce-state">Agent status：${esc(o.label)}</span>"""
NEW_M = NEW_M.replace('Agent status：${esc(o.label)}', '${esc(o.label)}')
OLD_M = """<span class="lce-state">Agent status：${esc(o.label)}</span>"""
NEW_M = """<span class="lce-state">${esc(o.label)}</span>"""
assert web.count(OLD_M) == 1, f"master anchor count={web.count(OLD_M)}"
web = web.replace(OLD_M, NEW_M)
print("ok: master line")

compile(web, str(WEB), "exec")
print("SYNTAX OK")
WEB.write_text(web, encoding="utf-8")
print("web written", len(web))
