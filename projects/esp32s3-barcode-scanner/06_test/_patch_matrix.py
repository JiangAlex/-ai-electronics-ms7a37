"""Two changes the owner asked for on 2026-12-20.

1. The LED matrix: "LED  ● ● ● ● ● ● / 角色 PM HW PCB ME QA SW /
   用LED顏色表示 閒置, 執行 / 一眼就明白status"

   The panel had one big master lamp plus one small LED inside each
   collapsible row, so the eye had to find each row and read its chip.
   The CSS for `.led-row` existed but nothing rendered it.

   Now a strip of six cells sits under the master lamp: one per role,
   each with a big lamp, the role's short name and its state word.
   Colour carries the state - green running, amber waiting for the
   owner, red stuck/offline/problem, grey idle.

2. An expired approval must not look like a live one.

   "現在的狀態是「上次中斷，可重跑」，但待批准清單裡那筆已經過期
    （程序都死了）。這個 approval 要不要清掉、然後用重跑取代
    在WEB也要表示出"

   ms7a37-parts-verify-1 sat in the pending list with working
   "允許這一次 / 拒絕" buttons while its process had been dead for
   hours. Approving it does nothing.

   pending_approvals() now marks such an entry `expired: true` and drops
   the choices, so the Web GUI shows it as a dead entry with a
   "重新執行" button instead of an approval that cannot work.
"""
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37/projects/esp32s3-barcode-scanner/06_test")
WEB = ROOT / "web_gui_ms7a37.py"
CORE = ROOT / "queue_core.py"

web = WEB.read_text(encoding="utf-8")
core = CORE.read_text(encoding="utf-8")

# ================================================================== matrix CSS
OLD_CSS = """.led-row{display:flex;align-items:center;gap:7px}"""

NEW_CSS = """.led-row{display:flex;align-items:center;gap:7px}
/* the glanceable strip: one cell per role, colour = state */
.matrix{display:flex;gap:8px;flex-wrap:wrap;margin:0 0 12px}
.matrix .mcell{flex:1 1 104px;min-width:92px;display:flex;flex-direction:column;align-items:center;
gap:5px;padding:10px 6px;border:1px solid var(--line);border-radius:7px;background:var(--panel);
box-shadow:0 1px 0 rgba(255,255,255,.7) inset,0 1px 2px rgba(16,24,32,.06)}
.matrix .mlamp{width:26px;height:26px;border-radius:50%;flex:0 0 auto;
background:radial-gradient(circle at 34% 28%,#fff 0%,var(--led-off) 45%,#4c5661 100%);
box-shadow:0 0 0 2px rgba(0,0,0,.4) inset}
.matrix .mlamp.on{background:radial-gradient(circle at 34% 28%,#fff 0%,var(--led-on) 36%,#0f7a3d 100%);
box-shadow:0 0 0 2px rgba(0,0,0,.4) inset,0 0 12px 3px color-mix(in srgb,var(--led-on) 60%,transparent)}
.matrix .mlamp.warn{background:radial-gradient(circle at 34% 28%,#fff 0%,var(--led-warn) 36%,#a8791a 100%);
box-shadow:0 0 0 2px rgba(0,0,0,.4) inset,0 0 12px 3px color-mix(in srgb,var(--led-warn) 55%,transparent)}
.matrix .mlamp.bad{background:radial-gradient(circle at 34% 28%,#fff 0%,var(--led-bad) 36%,#a32424 100%);
box-shadow:0 0 0 2px rgba(0,0,0,.4) inset,0 0 14px 4px color-mix(in srgb,var(--led-bad) 60%,transparent)}
.matrix .mlamp.idle{background:radial-gradient(circle at 34% 28%,#fff 0%,var(--led-idle) 38%,#38424d 100%);
box-shadow:0 0 0 2px rgba(0,0,0,.4) inset,0 0 6px 1px color-mix(in srgb,var(--led-idle) 40%,transparent)}
.matrix .mrole{font-weight:650;font-size:var(--t-sm);letter-spacing:-.01em}
.matrix .mstate{font-size:var(--t-xs);color:var(--muted);white-space:nowrap}
.matrix .mstate.on{color:#4ade80}
.matrix .mstate.warn{color:#fbbf24}
.matrix .mstate.bad{color:#f87171}
/* an expired approval is not a live one */
.approval-item.expired{border-left:3px solid var(--led-bad);padding-left:9px}
.approval-item.expired .expired-note{color:#f87171;font-weight:600}"""

assert web.count(OLD_CSS) == 1, f"css anchor count={web.count(OLD_CSS)}"
web = web.replace(OLD_CSS, NEW_CSS)
print("ok: matrix + expired css")

# ================================================================== matrix JS
OLD_JS = """ const master=`<div class="lce"><span class="lamp ${o.cls}"></span>
  <span class="lce-txt"><span class="lce-state">${esc(o.label)}</span>
  <span class="lce-note">${esc(o.note)}</span></span>
  <span class="lce-counts">${chips}</span></div>`;"""

NEW_JS = """ const master=`<div class="lce"><span class="lamp ${o.cls}"></span>
  <span class="lce-txt"><span class="lce-state">${esc(o.label)}</span>
  <span class="lce-note">${esc(o.note)}</span></span>
  <span class="lce-counts">${chips}</span></div>`;
 // the glanceable strip: one cell per role, colour carries the state
 const SHORT={running:"執行",waiting:"等批准",answer:"等你答",owner:"等你處理",
              stuck:"卡住",offline:"離線",idle:"閒置",problem:"錯誤",pending:"待確認"};
 const matrix=`<div class="matrix">`+a.map(x=>{
  const c=LEDCLASS[x.state]||"idle";
  const word=SHORT[x.state]||x.state;
  const role=(x.role||"").replace(/（.*?）/g,"").trim()||x.profile;
  return `<div class="mcell" title="${esc(x.role+"（"+x.profile+"）："+word)}">
   <span class="mlamp ${c}"></span><span class="mrole">${esc(role)}</span>
   <span class="mstate ${c}">${esc(word)}</span></div>`}).join("")+`</div>`;"""

assert web.count(OLD_JS) == 1, f"js anchor count={web.count(OLD_JS)}"
web = web.replace(OLD_JS, NEW_JS)
print("ok: matrix js")

OLD_USE = """ document.getElementById("agents").innerHTML=master+a.map((x,i)=>{"""
NEW_USE = """ document.getElementById("agents").innerHTML=master+matrix+a.map((x,i)=>{"""
assert web.count(OLD_USE) == 1
web = web.replace(OLD_USE, NEW_USE)
print("ok: matrix inserted")

# ================================================================== expired approval JS
OLD_ITEM = """ const nobtn=!a.choices||!a.choices.length;   // e.g. a flash request: no buttons
 const body=inst
  ? `<div class="small">${esc(a.description||"這一根棒子失敗了，請給它指示後重跑")}</div>
    <div style="margin-top:6px"><textarea class="inp" rows="3" data-draft="${esc(k)}" placeholder="要給這一根棒子的指示（例：改用 X 路徑、不要動 Y、補做 Z）">${esc(DRAFT[k]||"")}</textarea></div>
    <div style="margin-top:6px"><button class="btn-ok" data-inst="${esc(a.queue)}" data-baton="${esc(a.baton)}">送出指示並重跑</button>
    <span class="small" data-msg="${esc(k)}"></span></div>`
  : `<details open><summary>指令（請看清楚再決定）</summary><pre>${esc(a.command)}</pre></details>
    ${a.description?`<div class="small">${esc(a.description)}</div>`:""}
    ${nobtn?"":`<div class="act"><button class="btn-ok" data-file="${esc(a.file)}" data-choice="once" data-run="${esc(a.run_id)}" data-prof="${esc(a.profile)}" data-q="${esc(a.queue)}" data-b="${esc(a.baton)}">允許這一次</button>
    <button class="btn-no" data-file="${esc(a.file)}" data-choice="deny" data-run="${esc(a.run_id)}" data-prof="${esc(a.profile)}" data-q="${esc(a.queue)}" data-b="${esc(a.baton)}">拒絕</button>
    <span class="small" data-msg="${esc(a.file)}"></span></div>`}`;
 return `<div class="approval-item">${body}</div>`;"""

NEW_ITEM = """ const nobtn=!a.choices||!a.choices.length;   // e.g. a flash request: no buttons
 // an expired approval cannot be acted on: the run it belonged to is dead
 const dead=a.expired;
 const body=inst
  ? `<div class="small">${esc(a.description||"這一根棒子失敗了，請給它指示後重跑")}</div>
    <div style="margin-top:6px"><textarea class="inp" rows="3" data-draft="${esc(k)}" placeholder="要給這一根棒子的指示（例：改用 X 路徑、不要動 Y、補做 Z）">${esc(DRAFT[k]||"")}</textarea></div>
    <div style="margin-top:6px"><button class="btn-ok" data-inst="${esc(a.queue)}" data-baton="${esc(a.baton)}">送出指示並重跑</button>
    <span class="small" data-msg="${esc(k)}"></span></div>`
  : dead
  ? `<div class="expired-note">已過期：這個執行的程序已經結束，批准不會有作用</div>
    <details><summary>當時的指令（僅供參考）</summary><pre>${esc(a.command)}</pre></details>
    ${a.description?`<div class="small">${esc(a.description)}</div>`:""}
    <div class="act"><button class="btn-ok" onclick="startQueue('${esc(a.queue)}',this)">重新執行這個 request</button>
    <span class="small" data-msg="${esc(k)}"></span></div>`
  : `<details open><summary>指令（請看清楚再決定）</summary><pre>${esc(a.command)}</pre></details>
    ${a.description?`<div class="small">${esc(a.description)}</div>`:""}
    ${nobtn?"":`<div class="act"><button class="btn-ok" data-file="${esc(a.file)}" data-choice="once" data-run="${esc(a.run_id)}" data-prof="${esc(a.profile)}" data-q="${esc(a.queue)}" data-b="${esc(a.baton)}">允許這一次</button>
    <button class="btn-no" data-file="${esc(a.file)}" data-choice="deny" data-run="${esc(a.run_id)}" data-prof="${esc(a.profile)}" data-q="${esc(a.queue)}" data-b="${esc(a.baton)}">拒絕</button>
    <span class="small" data-msg="${esc(a.file)}"></span></div>`}`;
 return `<div class="approval-item${dead?" expired":""}">${body}</div>`;"""

assert web.count(OLD_ITEM) == 1, f"item anchor count={web.count(OLD_ITEM)}"
web = web.replace(OLD_ITEM, NEW_ITEM)
print("ok: expired approval js")

compile(web, str(WEB), "exec")
print("SYNTAX OK (web)")

# ================================================================== expired approval core
OLD_PEND = """            out.append({
                "source": "pending", "file": f.name,
                "queue": redact(x.get("queue", "")), "baton": redact(x.get("baton", "")),
                "profile": redact(x.get("profile", "")), "run_id": x.get("run_id", ""),
                "command": redact(x.get("command", "")),
                "description": redact(x.get("description", "")),
                "choices": choices or list(APPROVAL_CHOICES),
                "requested": x.get("requested"), "host": x.get("host", ""),
                "age": _dur(time.time() - x.get("requested", time.time())),
                "baton_status": "waiting_approval", "needs_instruction": False,
            })"""

NEW_PEND = """            # Is the run that asked for this approval still alive? If not,
            # the approval cannot be acted on and must not look live.
            sf = STATE_DIR / f"{x.get('queue', '')}.state.json"
            expired = st_pid_dead(sf) if sf.exists() else False
            out.append({
                "source": "pending", "file": f.name,
                "queue": redact(x.get("queue", "")), "baton": redact(x.get("baton", "")),
                "profile": redact(x.get("profile", "")), "run_id": x.get("run_id", ""),
                "command": redact(x.get("command", "")),
                "description": redact(x.get("description", "")),
                "choices": [] if expired else (choices or list(APPROVAL_CHOICES)),
                "requested": x.get("requested"), "host": x.get("host", ""),
                "age": _dur(time.time() - x.get("requested", time.time())),
                "baton_status": "expired" if expired else "waiting_approval",
                "needs_instruction": False, "expired": expired,
            })"""

assert core.count(OLD_PEND) == 1, f"pend anchor count={core.count(OLD_PEND)}"
core = core.replace(OLD_PEND, NEW_PEND)
print("ok: pending expired")

# the state-file source too
OLD_STATE = """            out.append({
                "source": "state", "file": sf.name,
                "queue": redact(qname), "baton": redact(b.get("id", "")),
                "profile": redact(b.get("profile", "")), "run_id": b.get("run_id", ""),
                "command": redact(cmd),
                "description": redact(ap.get("description", "") or b.get("note", "")),
                "choices": list(APPROVAL_CHOICES) if cmd and st in ("waiting_approval", "waiting_owner") else [],
                "requested": b.get("started"), "host": q.get("host", ""),
                "age": _dur(time.time() - b.get("started", time.time())),
                "baton_status": st, "needs_instruction": st in ("failed", "stuck"),
            })"""

NEW_STATE = """            # The state file survives the process. If the process is gone and
            # the work is not done, this approval is dead - do not offer it.
            dead = st_pid_dead(sf)
            out.append({
                "source": "state", "file": sf.name,
                "queue": redact(qname), "baton": redact(b.get("id", "")),
                "profile": redact(b.get("profile", "")), "run_id": b.get("run_id", ""),
                "command": redact(cmd),
                "description": redact(ap.get("description", "") or b.get("note", "")),
                "choices": [] if dead else (list(APPROVAL_CHOICES) if cmd and st in ("waiting_approval", "waiting_owner") else []),
                "requested": b.get("started"), "host": q.get("host", ""),
                "age": _dur(time.time() - b.get("started", time.time())),
                "baton_status": "expired" if dead else st,
                "needs_instruction": st in ("failed", "stuck"), "expired": dead,
            })"""

assert core.count(OLD_STATE) == 1, f"state anchor count={core.count(OLD_STATE)}"
core = core.replace(OLD_STATE, NEW_STATE)
print("ok: state expired")

compile(core, str(CORE), "exec")
print("SYNTAX OK (core)")

WEB.write_text(web, encoding="utf-8")
CORE.write_text(core, encoding="utf-8")
print("web written", len(web), "core written", len(core))
