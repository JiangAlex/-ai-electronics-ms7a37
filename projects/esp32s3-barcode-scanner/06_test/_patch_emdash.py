"""Remove the em-dashes from the page copy.

The gemini-frontend-design checklist says the generated copy must contain
zero em-dashes or spaced en-dashes. These were in the notice strings that
the server builds and in the Agent detail rows.

The existing wording is kept, only the punctuation changes: an em-dash
becomes a comma (or a colon where it introduced a command).
"""
from pathlib import Path

P = Path("/home/alex_chiang/ai-electronics-ms7a37/projects/esp32s3-barcode-scanner/06_test/web_gui_ms7a37.py")
src = P.read_text(encoding="utf-8")

REPL = [
    ("""f"韌體燒錄申請（{redact(x.get('env', ''))}）等你批准 — 在 {x.get('host', '')} \"""",
     """f"韌體燒錄申請（{redact(x.get('env', ''))}）等你批准，請在 {x.get('host', '')} \""""),
    ("""f"{len(x.get('questions', []))} 題等你回答 — 在 {x.get('host', '')} 執行 relay_queue.py answer，或私訊 PM /q answer",""",
     """f"{len(x.get('questions', []))} 題等你回答，請在 {x.get('host', '')} 執行 relay_queue.py answer，或私訊 PM /q answer","""),
    ("""f"佇列 {q['name']}：{why} — 在 {q['host']} 執行 relay_queue.py gate\"""",
     """f"佇列 {q['name']}：{why}，請在 {q['host']} 執行 relay_queue.py gate\""""),
    ("""const calls=s.tool_calls!=null?`累計 ${s.tool_calls}${x.max_turns?`　每輪上限 ${x.max_turns}`:""}`:"—";""",
     """const calls=s.tool_calls!=null?`累計 ${s.tool_calls}${x.max_turns?`　每輪上限 ${x.max_turns}`:""}`:"無";"""),
    ("""const last=s.last_tool?`${esc(s.last_tool)} <span class="small">${tm(s.last_tool_at)}</span>`:"—";""",
     """const last=s.last_tool?`${esc(s.last_tool)} <span class="small">${tm(s.last_tool_at)}</span>`:"無";"""),
    ("""<dt>目前任務</dt><dd>${esc(task)||"—"}${s.source||s.activity?` <span class="small">${esc(s.source||"")} ${esc(s.activity||"")}</span>`:""}</dd>""",
     """<dt>目前任務</dt><dd>${esc(task)||"無"}${s.source||s.activity?` <span class="small">${esc(s.source||"")} ${esc(s.activity||"")}</span>`:""}</dd>"""),
]
for old, new in REPL:
    n = src.count(old)
    assert n == 1, f"anchor count={n} for {old[:44]}"
    src = src.replace(old, new)
    print(f"ok: {old[:52]}")

compile(src, str(P), "exec")
print("SYNTAX OK")
P.write_text(src, encoding="utf-8")
print("written", len(src))
