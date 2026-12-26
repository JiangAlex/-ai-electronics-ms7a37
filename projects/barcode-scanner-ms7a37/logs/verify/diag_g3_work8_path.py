import re
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
d = ROOT / "logs/queue/archive/completed/gate-barcode-scanner-ms7a37-g3/runs"
print("G3 archive runs/ 裡 work-8 相關:")
for p in sorted(d.glob("*work-8*")):
    print("  ", p.name)
print("runs/ 檔案數:", len(list(d.iterdir())))
print()
plan = ROOT / ("projects/barcode-scanner-ms7a37/logs/dispatch/"
               "queue_gate-barcode-scanner-ms7a37-g3_G3_plan.md")
txt = plan.read_text(encoding="utf-8")
for m in re.finditer(r"logs/queue/gate-barcode-scanner-ms7a37-g3/[^ )`'\"]+", txt):
    print("引用:", m.group(0))
print()
# where does that file actually live now?
for p in (ROOT / "logs/queue").rglob("*09_G3-work-8*"):
    print("實際檔案:", p)
