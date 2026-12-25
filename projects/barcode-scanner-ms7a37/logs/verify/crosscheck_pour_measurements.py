"""Cross-check the two keep-out pour measurements (16.06 vs 0.00) against
each other, using only data already in the repo (2026-12-25).

The conflict:
  * step-3 (16:38 re-run) says Inner2 SYS_3V3 covers 16.06 mm2 inside
    ANT_KEEPOUT, bbox X 29.88-33.88 / Y 48.13-54.88  -> report must expose it
  * QA-3 (same re-run, later) says both layers measure 0.00 mm2 and the
    16.06 was an artefact of reading the fill coordinate unit as 10 mil
    instead of mil

Both use a 0.25 mm grid with even-odd point-in-polygon. So the difference
must be in (a) the coordinate unit, (b) the hole-ring subtraction, or
(c) the polygon vertex ordering.

This probe does NOT re-measure the PCB (that belongs to the pcb agent).
It checks the arithmetic that is already recorded, and it decides the
unit question from the recorded polygon coordinates.
"""
import json
import math
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
D = ROOT / "projects" / "barcode-scanner-ms7a37" / "03_pcb" / "drafts"

drc = json.loads((D / "pcb_drc_v0.1_20261225.json").read_text(encoding="utf-8"))
cp = drc["raw_stdout_copper_pour"]
block = cp["antenna_keepout_pour_check"]

print("=== 1. the coordinate-unit question, decided from the recorded polygon")
for p in cp["pours"]:
    poly = p["polygon_source"]
    print(f"\n  pour {p['pourName']} (layer {p['layerName']})")
    print(f"    polygon_source = {poly}")
    # "R", x1, y1, x2, y2, 0, 0
    nums = [float(x) for x in poly.replace('"', "").strip("[]").split(",")
            if x.strip() and x.strip().replace(".", "").replace("-", "").isdigit()]
    # keep the numeric tail
    tail = nums[-6:]
    print(f"    numeric tail  = {tail}")
    x1, y1, x2, y2 = tail[0], tail[1], tail[2], tail[3]
    for unit_name, unit in (("mil", 0.0254), ("10 mil", 0.254)):
        w = (x2 - x1) * unit
        h = (y2 - y1) * unit
        print(f"    if unit = {unit_name:>5}: bbox width  {w:10.3f} mm   height {h:10.3f} mm"
              f"   (x {x1*unit:.3f}..{x2*unit:.3f}, y {y1*unit:.3f}..{y2*unit:.3f})")
    print(f"    the file's own measured cover bbox = {p['poured_area_grid']}")

print("\n  -> board outline is 49.9 x 69.0 mm (spec), polyline readback bbox")
print("     [-0.127, -0.127, 50.027, 69.127].")
print("     A unit of '10 mil' would place the pour at 685 mm tall, i.e. far")
print("     outside the board: impossible.")

print("\n=== 2. the recorded boundary profile (step-3's own grid scan)")
bp = block.get("boundary_profile_x16_34")
if bp:
    for name, prof in bp.items():
        print(f"  {name}: {prof}")

print("\n=== 3. the 16.06 figure: what grid cells would it be?")
print("  16.06 mm2 at a 0.25 mm grid = 16.06 / 0.0625 =",
      round(16.06 / 0.0625, 2), "cells")
print("  the file records ko_cells_covered = 257 and ko_cells_total = 6048")
print("  257 * 0.0625 =", 257 * 0.0625, "mm2")
print("  the ko bbox for the 16.06 claim: X 29.88-33.88 (4.00 mm),"
      " Y 48.13-54.88 (6.75 mm)")
print("  that box area =", round(4.00 * 6.75, 2), "mm2 -> the 16.06 mm2 is")
print("  about", round(16.06 / (4.00 * 6.75) * 100, 1),
      "% of the bbox it was measured in.")

print("\n=== 4. does the recorded boundary profile agree with 0.00?")
if bp:
    for name, prof in bp.items():
        y475 = prof.get("y_47_5")
        y480 = prof.get("y_48_0")
        y690 = prof.get("y_69_0")
        print(f"  {name}: y47.5={y475}  y48.0={y480}  y69.0={y690}")
    print("  keep-out starts at y = 48.000 mm; if the cover at y48.0 and")
    print("  above is 0/71, the area inside the keep-out is 0 -> 0.00 mm2.")

print("\n=== 5. the hole-ring question")
print("  the '16.06' version did NOT subtract hole rings; the 0.00 version does.")
print("  Subtracting holes can only REMOVE area, so it cannot turn a real")
print("  16.06 mm2 of copper into 0.00 mm2 - it can only reduce it.")
print("  -> the two results cannot both be explained by the hole-ring step.")
