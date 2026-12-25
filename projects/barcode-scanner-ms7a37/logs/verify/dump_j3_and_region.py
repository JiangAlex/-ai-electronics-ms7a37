"""Pull J3's placement and the ANT_KEEPOUT region bbox out of the place-check file."""
import json
from pathlib import Path

P = Path("/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37"
         "/03_pcb/drafts/pcb_place_check_v0.1_20261225.json")
d = json.loads(P.read_text())

print("=== J3 in raw_stdout_part_placement")
parts = d["raw_stdout_part_placement"]["raw_stdout"]["parts"]
for c in parts:
    if c.get("ref") == "J3":
        print(json.dumps(c, ensure_ascii=False, indent=2))

print("\n=== the region (keep-out) bbox")
reg = d["raw_stdout_outline_readback"]["raw_stdout"]["region"]
print("region_name:", reg.get("region_name"))
print("layer:", reg.get("layer"))
print("bbox_mm:", reg.get("bbox_mm"))
print("rules:", json.dumps(reg.get("rules"), ensure_ascii=False, indent=2))

print("\n=== the board polyline bbox")
print(d["raw_stdout_outline_readback"]["raw_stdout"]["polyline"])

print("\n=== the control run (no --exempt) edge entry")
ctl = d["additional_runs"][0]["raw_stdout"]
print("counts:", json.dumps(ctl["counts"], ensure_ascii=False))
print("edge:", json.dumps(ctl["edge"], ensure_ascii=False, indent=2))
print("keepout:", json.dumps(ctl["keepout"], ensure_ascii=False, indent=2))

print("\n=== the main run (--exempt J3)")
m = d["raw_stdout"]
print("counts:", json.dumps(m["counts"], ensure_ascii=False))
print("edge:", json.dumps(m["edge"], ensure_ascii=False))
print("keepout:", json.dumps(m["keepout"], ensure_ascii=False, indent=2))

print("\n=== notes")
print(json.dumps(d.get("notes"), ensure_ascii=False, indent=2)[:2000])
