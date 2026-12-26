import json
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
A = ROOT / "logs/queue/archive"
man = json.loads((A / "MANIFEST.json").read_text(encoding="utf-8"))

gone = []
for rec in man["archived"]:
    for f in (rec.get("files") or []):
        to = f.get("to")
        if to and not Path(to).exists():
            gone.append((rec["id"], rec.get("category"), to))

print(f"記錄了但檔案不見的條目：{len(gone)}")
for rid, cat, to in gone:
    print(f"  id={rid} cat={cat}")
    print(f"     {to}")
