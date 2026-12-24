"""Keep only the last ruling with the same text.

The file was written twice while the helper was being built; a duplicate
ruling in the dispatch prompt is noise, and it would also make the
audit trail look like the owner said it twice.
"""
import sys
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
sys.path.insert(0, str(ROOT / "projects" / "esp32s3-barcode-scanner" / "06_test"))
import queue_core as qc  # noqa: E402

p = qc.owner_rulings_path("barcode-scanner-ms7a37")
lines = [l for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]
seen = set()
keep = []
for l in reversed(lines):          # newest first
    if l in seen:
        continue
    seen.add(l)
    keep.append(l)
keep.reverse()
p.write_text("\n".join(keep) + "\n", encoding="utf-8")
print(f"lines {len(lines)} -> {len(keep)}")
for r in qc.owner_rulings("barcode-scanner-ms7a37"):
    print("  -", r["date"], r["text"][:70])
