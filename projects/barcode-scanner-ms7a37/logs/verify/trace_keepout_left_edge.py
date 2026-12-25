"""Reproduce (or refute) the owner's 'nominal 0.002 mm' and '3 um clearance' claims.

The owner (and the step-2 notes inside the place-check JSON) say:
  * J3 bbox right edge 16.00 mm vs the keep-out's NOMINAL left edge
    -> nominal overlap 0.002 mm
  * the real geometry clearance is ~3 um

This probe looks for every place in the project files that carries a
keep-out left edge (16.0 / 16.005 / 16.008 / ...) and J3's right edge,
so the numbers can be traced to their source.
"""
import json
import re
from pathlib import Path

D = Path("/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37")
PLACE = D / "03_pcb" / "drafts" / "pcb_place_check_v0.1_20261225.json"
OUT = D / "03_pcb" / "drafts" / "pcb_outline_v0.1_20261224.json"

print("=== every number like 16.0xx in the place-check file")
txt = PLACE.read_text(encoding="utf-8")
for m in sorted(set(re.findall(r"16\.\d{3,4}", txt))):
    print("   ", m)

print("\n=== every '16.0xx' in the outline spec file")
txt2 = OUT.read_text(encoding="utf-8")
for m in sorted(set(re.findall(r"16\.\d{3,4}", txt2))):
    print("   ", m)

print("\n=== '0.002' / '3 µm' mentions in the place-check file")
for i, l in enumerate(txt.splitlines(), 1):
    if "0.002" in l or "3 µm" in l or "3µm" in l or "0.003 mm" in l:
        print(f"   line {i}: {l.strip()[:260]}")

print("\n=== the outline spec keepout + the applied readback")
o = json.loads(txt2)
ko = (o.get("keepouts") or [{}])[0]
print("   spec keepout:", ko)
rb = o.get("_meta", {}).get("applied_to_pcb", {}).get("readback", {})
print("   region_bbox_mm:", rb.get("region_bbox_mm"))
print("   region tolerance note:",
      o.get("_meta", {}).get("applied_to_pcb", {}).get("region_bbox_tolerance"))

print("\n=== J3's placement record (full precision)")
p = json.loads(PLACE.read_text())
j3 = next(c for c in p["raw_stdout_part_placement"]["raw_stdout"]["parts"]
          if c["ref"] == "J3")
print("   ", json.dumps(j3, ensure_ascii=False))

print("\n=== arithmetic")
spec_x1 = ko.get("x1")
rb_left = (rb.get("region_bbox_mm") or [None])[0]
j3_right = j3["bbox"][2]
print(f"   spec keepout x1        = {spec_x1}")
print(f"   region readback left    = {rb_left}")
print(f"   J3 bbox right           = {j3_right}")
print(f"   nominal overlap vs spec = {j3_right - spec_x1:+.6f} mm")
print(f"   real clearance vs drawn= {rb_left - j3_right:+.6f} mm "
      f"= {(rb_left - j3_right)*1000:.1f} um")
print(f"   report's claimed 0.002  -> needs a nominal left edge of "
      f"{j3_right - 0.002:.3f}")
print(f"   report's claimed 3 um   -> needs a drawn left edge of "
      f"{j3_right + 0.003:.3f}")
