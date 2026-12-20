"""Bring the remaining hard-coded font sizes onto the type scale.

The skill's rule is at most 3 body size steps (a 4th compact step is
allowed for a dense dashboard). These four rules were still on literal
pixel values, which made the scale impossible to keep consistent.
"""
from pathlib import Path

P = Path("/home/alex_chiang/ai-electronics-ms7a37/projects/esp32s3-barcode-scanner/06_test/web_gui_ms7a37.py")
src = P.read_text(encoding="utf-8")

REPL = [
    (".lce .lce-state{color:#eef4f9;font-weight:700;font-size:15px;letter-spacing:.04em}",
     ".lce .lce-state{color:#eef4f9;font-weight:650;font-size:var(--t-sm);letter-spacing:-.01em}"),
    (".lce .lce-note{color:#9fb0bf;font-size:12px}",
     ".lce .lce-note{color:#a8b8c6;font-size:var(--t-xs)}"),
    (".agent .adetail dt{color:var(--muted);font-size:12px}",
     ".agent .adetail dt{color:var(--muted);font-size:var(--t-xs)}"),
    (".agent .adetail dd{margin:0;font-size:13px}",
     ".agent .adetail dd{margin:0;font-size:var(--t-sm)}"),
]
for old, new in REPL:
    assert src.count(old) == 1, f"anchor count for {old[:40]}: {src.count(old)}"
    src = src.replace(old, new)
    print(f"ok: {old[:46]}")

compile(src, str(P), "exec")
print("SYNTAX OK")
P.write_text(src, encoding="utf-8")
print("written", len(src))
