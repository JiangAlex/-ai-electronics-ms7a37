"""Carry the selftest flag through to the API and give the self-tests their own
group in the launch list.

The owner: "啟動佇列:還是有些是已完成的佇列"

The three guard requests are self-tests whose purpose is already fulfilled
and verified. They must not sit in the same list as the real work.
"""
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37/projects/esp32s3-barcode-scanner/06_test")
CORE = ROOT / "queue_core.py"
WEB = ROOT / "web_gui_ms7a37.py"

core = CORE.read_text(encoding="utf-8")
web = WEB.read_text(encoding="utf-8")

# ------------------------------------------------------------------ core
OLD = '''        "done": done,
        "kind": kind,'''
NEW = '''        "done": done,
        "kind": kind,
        "selftest": bool(req.get("selftest")),'''
assert core.count(OLD) == 1, f"core anchor count={core.count(OLD)}"
core = core.replace(OLD, NEW)
print("ok: core selftest field")

compile(core, str(CORE), "exec")
print("SYNTAX OK (core)")

# ------------------------------------------------------------------ web
OLD_JS = """ const groups=[["never","尚未執行過"],["stale","上次中斷，可以重跑"],["failed","已執行過（失敗）"],
               ["running","執行中"],["done","已完成"]];"""
NEW_JS = """ // self-tests are regression evidence, not pending work - they get their own group
 const groups=[["never","尚未執行過"],["stale","上次中斷，可以重跑"],["failed","已執行過（失敗）"],
               ["running","執行中"],["done","已完成"]];
 const selftests=REQS.filter(r=>r.selftest);
 const work=REQS.filter(r=>!r.selftest);"""
assert web.count(OLD_JS) == 1, f"web groups anchor count={web.count(OLD_JS)}"
web = web.replace(OLD_JS, NEW_JS)
print("ok: web groups split")

OLD_USE = """  const g=REQS.filter(r=>(r.kind||"never")===k);"""
NEW_USE = """  const g=work.filter(r=>(r.kind||"never")===k);"""
assert web.count(OLD_USE) == 1, f"web filter anchor count={web.count(OLD_USE)}"
web = web.replace(OLD_USE, NEW_USE)
print("ok: web filter uses work")

OLD_END = """  el.innerHTML=html;
}
async function loadRequests(){"""
NEW_END = """ if(selftests.length){
  html+=`<div class="list" style="margin-top:12px"><div class="item"><b>防護自我測試</b>　<span class="small">不是待做的工作，是防護機制的驗證證據；要重跑才會有作用</span></div>`
   +selftests.map(r=>row(r,true)).join("")+'</div>';
 }
 el.innerHTML=html;
}
async function loadRequests(){"""
assert web.count(OLD_END) == 1, f"web end anchor count={web.count(OLD_END)}"
web = web.replace(OLD_END, NEW_END)
print("ok: web selftest group")

compile(web, str(WEB), "exec")
print("SYNTAX OK (web)")

CORE.write_text(core, encoding="utf-8")
WEB.write_text(web, encoding="utf-8")
print("core written", len(core), "web written", len(web))
