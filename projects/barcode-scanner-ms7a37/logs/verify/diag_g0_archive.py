import json
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
A = ROOT / "logs/queue/archive"
man = json.loads((A / "MANIFEST.json").read_text(encoding="utf-8"))

for rec in man["archived"]:
    if rec["id"] == "gate-barcode-scanner-ms7a37-g0":
        print("MANIFEST 記錄:", json.dumps(rec, ensure_ascii=False, indent=1))

for cat in ("completed", "obsolete"):
    d = A / cat / "gate-barcode-scanner-ms7a37-g0"
    print(f"\n{cat}/gate-barcode-scanner-ms7a37-g0 exists={d.is_dir()}")
    if d.is_dir():
        for p in sorted(d.rglob("*")):
            print("   ", p.relative_to(d))
