// =====================================================================
// G4 draft: PCB envelope ESTIMATE, component side facing -Z (front wall)
// File   : pcb_envelope_estimate_v0.2_20261226.scad
// Table  : pcb_parts_table_v0.1_20261226.scad (shared)
// Model  : the current provisional board 49.9 x 69.0, components on the
//          component side (-Z), 45 components, J6 INCLUDED.
// STATUS : HEIGHTS ARE ESTIMATES (no PCB STEP exists). Tier C.
// =====================================================================

$fn = 32;
include <pcb_parts_table_v0.1_20261226.scad>;

cube([board_w, board_h, board_t]);
for (p = parts_xy) {
    translate([p[1], p[2], -p[5]]) cube([p[3] - p[1], p[4] - p[2], p[5]]);
}
