"""Rebuild the G2 request so the next run has the right shape.

2026-12-23 02:00. Three things were wrong with the G2 request that the
owner started at 01:25:

  1. timeout: the runner's default is 1800 s and the G1 history shows
     the owner role needs more than that (12m36s / 17m10s / 24m32s, each
     cut off). G2 draws the schematic in EasyEDA, reads it back and runs
     the ERC - it is heavier than G1.
  2. produces: the deliverable path pointed at "02_schematic/schematic
     _v0.1_<date>.md" but the role writes into "02_schematic/drafts/".
     The runner checks the produces paths for a mtime change, so it
     would have seen "no output".
  3. the work baton re-researched what G1 already established. G1's
     three failed runs all died the same way - the research was done,
     the writing never happened. So the G2 baton is told to use the G1
     deliverables and the downloaded datasheets, not to search again.
"""
import json
import pathlib
import sys

ROOT = pathlib.Path("/home/alex_chiang/ai-electronics-ms7a37")
sys.path.insert(0, str(ROOT / "projects" / "esp32s3-barcode-scanner" / "06_test"))
import queue_core as qc  # noqa: E402

PROJECT = "barcode-scanner-ms7a37"
GATE = "G2"

q = qc.build_gate_request(PROJECT, GATE)
qc.REQUESTS_DIR.mkdir(parents=True, exist_ok=True)
path = qc.REQUESTS_DIR / f"{q['name']}.json"
path.write_text(json.dumps(q, ensure_ascii=False, indent=1), encoding="utf-8")
print("name:", q["name"])
print("timeout:", q["stages"][0].get("timeout"))
print("produces:")
for p in q["stages"][0]["produces"]:
    print("  -", p, "exists:", (ROOT / p).exists())
wp = q["stages"][0]["work_prompt"]
print("work_prompt len:", len(wp))
for k in ("【老闆最近的裁示", "【QA 退回的理由", "TDFN-EP", "DECISIONS.md"):
    print(f"  {k!r}: {'有' if k in wp else '沒有'}")
print("request written:", path)
