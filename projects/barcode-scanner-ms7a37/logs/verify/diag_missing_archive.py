import json
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
A = ROOT / "logs/queue/archive"
man = json.loads((A / "MANIFEST.json").read_text(encoding="utf-8"))

print("=== MANIFEST 中記錄的 archive 資料夾 vs 實際 ===")
for rec in man["archived"]:
    cat = rec.get("category") or "completed"
    p = A / cat / rec["id"]
    if not p.is_dir():
        print(f"  缺: {cat}/{rec['id']}  ({len(rec.get('files') or [])} 個檔案紀錄)")
        for f in (rec.get("files") or []):
            print(f"      {f.get('to')}")
