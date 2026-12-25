"""What is the keep-out region's nominal left edge in the spec file?"""
import json
from pathlib import Path

S = Path("/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37"
         "/03_pcb/drafts/pcb_outline_v0.1_20251224.json")
for p in (S, S.with_name("pcb_outline_v0.1_20261224.json")):
    if not p.exists():
        continue
    print("=== ", p.name)
    d = json.loads(p.read_text())
    print(json.dumps(d, ensure_ascii=False, indent=2)[:3000])
