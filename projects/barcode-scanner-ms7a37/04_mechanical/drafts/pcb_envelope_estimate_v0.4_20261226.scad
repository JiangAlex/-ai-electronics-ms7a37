// =====================================================================
// G4 draft: PCB envelope ESTIMATE, J6 (8.5 mm vertical header) EXCLUDED
// File   : pcb_envelope_estimate_v0.4_20261226.scad
// Table  : pcb_parts_table_v0.1_20261226.scad (shared)
// Model  : current provisional board 49.9 x 69.0, components on the
//          component side (-Z), 44 components.
// WHY    : the v0.2 interference run showed the 8.5 mm J6 header conflicts
//          with the front-wall clearance. This variant models the
//          "J6 replaced by a soft interconnect (FPC/ribbon)" assumption,
//          which would need a schematic + PCB change (G2/G3), NOT a
//          decision taken here.
// STATUS : HEIGHTS ARE ESTIMATES (no PCB STEP exists). Tier C.
// NOTE   : v0.3 of this file failed to parse ("continue" is not valid
//          OpenSCAD inside a for body) -> re-written with a list filter.
// =====================================================================

$fn = 32;
include <pcb_parts_table_v0.1_20261226.scad>;

parts_no_j6 = [for (p = parts_xy) if (p[0] != "J6") p];

cube([board_w, board_h, board_t]);
for (p = parts_no_j6) {
    translate([p[1], p[2], -p[5]]) cube([p[3] - p[1], p[4] - p[2], p[5]]);
}
