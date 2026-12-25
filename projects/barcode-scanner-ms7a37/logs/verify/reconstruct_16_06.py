"""Where did 16.06 mm2 come from? Reconstruct it from the recorded data.

The 16.06 figure was measured in an earlier (uncommitted) version of
pcb_drc_v0.1_20261225.json. The current file records:
  * pour polygon_source: ["R", 19.685, 2696.8504, 1925.1969, 2696.8504, 0, 0]
    -> in mil: x 0.500..48.900 mm, y 68.500 mm  (a rectangle descriptor)
  * keepout region (measured independently by step 4):
    ["R", 630.2362, 2716.5354, 708.3465, 826.7717, 0, 0]
    -> in mil: x 16.008..18.000 mm, y 21.000..69.000 mm
  * 16.06 mm2 with bbox X 29.88-33.88 / Y 48.13-54.88, 257/6048 cells

6048 cells = the keep-out area on a 0.25 mm grid:
  (34.000-16.008)/0.25 = 71.968 -> 72
  (69.000-48.000)/0.25 = 84
  72 * 84 = 6048   <- the grid is right.

Now: 16.008..34.000 and 48.000..69.000 are the keep-out. But note the
keep-out polygon in step-4's record is x 16.008..18.000 / y 21.000..69.000
if the numbers are (x1,y1,x2,y2) = (630.2362, 2716.5354, 708.3465, 826.7717)
-> x1=630.2362mil=16.008mm, y1=2716.5354mil=69.000mm, x2=708.3465mil=18.000mm,
   y2=826.7717mil=21.000mm.
That is a SWAPPED pair: (x1,y1)=(16.008, 69.000) and (x2,y2)=(18.000, 21.000).

This probe checks the coordinate-pair convention and whether the 16.06
bbox can be produced by a specific plausible mistake.
"""
import json
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
D = ROOT / "projects" / "barcode-scanner-ms7a37" / "03_pcb" / "drafts"

MIL = 0.0254
drc = json.loads((D / "pcb_drc_v0.1_20261225.json").read_text(encoding="utf-8"))
rf = json.loads((D / "pcb_rf_power_v0.1_20261225.json").read_text(encoding="utf-8"))

keepout_poly = rf["measurements_detail"]["rf"]["keepout_source_polygon_mil"]
if isinstance(keepout_poly, list):
    keepout_poly = ",".join(str(x) for x in keepout_poly)
print("keepout polygon (mil, as recorded by step 4):", keepout_poly)
nums = [float(x) for x in keepout_poly.replace('"', "").strip("[]").split(",")
        if x.strip() and x.strip().replace(".", "").isdigit()]
a, b, c, d = nums[-6:-2]
print(f"\n  numbers: {a} {b} {c} {d}")
print(f"  as (x1,y1,x2,y2) in mil: x {a*MIL:.3f}..{c*MIL:.3f} mm, "
      f"y {b*MIL:.3f}..{d*MIL:.3f} mm")
print(f"  as (x1,y2,x2,y1) i.e. x {a*MIL:.3f}..{c*MIL:.3f} mm, "
      f"y {d*MIL:.3f}..{b*MIL:.3f} mm")
print("  the spec keep-out is X 16.0-34.0 / Y 48.0-69.0 mm;")
print("  the recorded readback bbox is [16.005, 47.997, 34.003, 69.003] mm.")
print("  -> 630.2362 mil = 16.008 mm  and  2716.5354 mil = 69.000 mm")
print("     are the keep-out's min-X and max-Y.")

print("\n=== the pour polygon, same convention")
cp = drc["raw_stdout_copper_pour"]
for p in cp["pours"]:
    nums = [float(x) for x in p["polygon_source"].replace('"', "").strip("[]")
            .split(",") if x.strip() and x.strip().replace(".", "").isdigit()]
    a, b, c, d = nums[-6:-2]
    print(f"  {p['pourName']}: numbers {a} {b} {c} {d}")
    print(f"    (x1,y1,x2,y2) in mil: x {a*MIL:.3f}..{c*MIL:.3f}, y {b*MIL:.3f}..{d*MIL:.3f} mm")
    print(f"    swapped  (x1,y2,x2,y1): x {a*MIL:.3f}..{c*MIL:.3f}, y {d*MIL:.3f}..{b*MIL:.3f} mm")

print("\n=== what does 16.06 correspond to?")
print("  16.06 mm2 / 0.0625 mm2 per cell =", 16.06 / 0.0625, "cells")
print("  the recorded bbox: X 29.88-33.88 (4.00 mm wide), Y 48.13-54.88 (6.75 mm tall)")
print("  a 4.00 x 6.75 mm rectangle =", 4.00 * 6.75, "mm2")
print("  29.88..33.88 in mil =", 29.88 / MIL, "..", 33.88 / MIL, "mil")
print("  48.13..54.88 in mil =", 48.13 / MIL, "..", 54.88 / MIL, "mil")
print("  -> 29.88 mm = 1176.7 mil ; 33.88 mm = 1333.9 mil")
print("     48.13 mm = 1894.9 mil ; 54.88 mm = 2160.6 mil")
print("  The pour's own polygon (0.500..48.900 x 68.500 mm) covers the whole")
print("  board, so a 29.88-33.88 x 48.13-54.88 patch of it would be REAL")
print("  copper IF the keep-out were not cutting it out.")

print("\n=== the decisive arithmetic: does the pour polygon reach y=48.13?")
print("  pour rectangle y range (mil reading): 68.500 .. 68.500 mm")
print("  -> a rectangle descriptor only gives ONE y value; the real")
print("     polygon comes from pcb_PrimitiveFill.getAll(), which is what")
print("     the 0.25 mm grid scan actually walked.")
print("  The recorded boundary profile says PWR_PLANE_L3 covers 71/71 at")
print("  y=47.5 and 0/71 at y=48.0 -> the copper stops right at the")
print("  keep-out edge (y=48.000).")
