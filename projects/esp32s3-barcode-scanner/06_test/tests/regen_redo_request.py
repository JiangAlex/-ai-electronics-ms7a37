"""Write the two-baton redo request for G1 again.

The request on disk was written by an older version of the code (one
baton). The split into "look up" and "write" was made on 2026-12-22
after the 13:23 run showed that one baton is too much, so the request
has to be written again from the current code.
"""
import sys
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
sys.path.insert(0, str(ROOT / "projects" / "esp32s3-barcode-scanner" / "06_test"))
import queue_core as qc  # noqa: E402

old = qc.REQUESTS_DIR / "redo-barcode-scanner-ms7a37-g1-20261222.json"
if old.exists():
    old.unlink()
    print("removed the old one-baton request")

code, msg = qc.propose_redo_dispatch("barcode-scanner-ms7a37", "G1")
print(code)
print(msg)

import json  # noqa: E402
req = json.loads(old.read_text(encoding="utf-8"))
for b in req["batons"]:
    print(f"  {b['id']} -> {b['profile']}")
    print(f"    produces: {b['produces']}")
    print(f"    needs:    {b.get('needs')}")
    print(f"    prompt:   {len(b['prompt'])} chars")
print("QA reasons in baton 1:", "仍是骨架" in req["batons"][0]["prompt"])
print("owner ruling in baton 2:", "TDFN-EP" in req["batons"][1]["prompt"])
print("previous results in baton 1:",
      "01_redo-1.output.txt" in req["batons"][0]["prompt"])
