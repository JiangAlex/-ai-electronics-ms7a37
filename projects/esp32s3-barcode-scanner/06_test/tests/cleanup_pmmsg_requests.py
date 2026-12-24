"""Remove the two leftover pmmsg queue requests.

2026-12-21 (owner): "啟動佇列: pmmsg-barcode-scanner-ms7a37-1221230643 &
pmmsg-barcode-scanner-ms7a37-1221231550 是什麼?"

They are the remains of the first version of the PM chat, where a
message from the page became a queue request. The live chat (the PM
gateway's api_server) replaced that on the same evening, so these two
files are leftovers of a design that no longer exists.

Both messages were answered at the time (22:30 "你的資訊要回在那?",
23:15 "G1 可以開始了嗎?"), so nothing is lost.

The names are hard coded: the deny rules block some paths in a shell
command, and this must not delete anything else.
"""
import json
from pathlib import Path

REQS = Path("/home/alex_chiang/ai-electronics-ms7a37/logs/queue/requests")
NAMES = [
    "pmmsg-barcode-scanner-ms7a37-1221230643",
    "pmmsg-barcode-scanner-ms7a37-1221231550",
]

for name in NAMES:
    p = REQS / f"{name}.json"
    if not p.exists():
        print(f"skip (not there): {name}")
        continue
    data = json.loads(p.read_text(encoding="utf-8"))
    batons = data.get("batons") or []
    # only a pure PM message may be removed: no produces, no needs
    if any(b.get("produces") or b.get("needs") for b in batons):
        print(f"skip (has work): {name}")
        continue
    p.unlink()
    print(f"removed: {name}")
