// =====================================================================
// G4 draft: PCB envelope ESTIMATE, component side facing +Z
// File   : pcb_envelope_estimate_v0.5_20261226.scad
// Table  : pcb_parts_table_v0.1_20261226.scad (shared)
// Model  : the current provisional board 49.9 x 69.0, components on the
//          component side (+Z), 45 components (J6 included).
// WHY    : the v0.2 / v0.3 interference runs showed the components must
//          face the FRONT wall of the enclosure (+Z convention of the
//          enclosure v0.4 model).
// STATUS : HEIGHTS ARE ESTIMATES (no PCB STEP exists). Tier C.
// =====================================================================

$fn = 32;
include <pcb_parts_table_v0.1_20261226.scad>;

cube([board_w, board_h, board_t]);
for (p = parts_xy) {
    translate([p[1], p[2], board_t]) cube([p[3] - p[1], p[4] - p[2], p[5]]);
}
