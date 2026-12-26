// =====================================================================
// G4 draft: shortened 105080 variant for D-027 option (c)
// File   : cell_105080_short_v0.1_20261226.scad
// Size   : 10 (thick) x 50 (wide) x 60 (long) mm
// Why    : D-027 option (c) = use a shorter cell so the cell long edge
//          (<= 69.0 mm) fits behind the current board.
// WARNING : this is a HYPOTHETICAL variant. No such cell is selected,
//          its capacity is NOT VERIFIED (a 60 mm cell of the same
//          thickness/family would hold less than the 5000 mAh of
//          D-015, roughly 3750 mAh by volume ratio = 0.75).
//          Changing the cell means changing D-015, which is the boss's
//          call, not this agent's.
// =====================================================================

cell_w = 50.0;   // [C] same 50 mm width
cell_l = 60.0;   // [C] HYPOTHETICAL shorter length
cell_t = 10.0;   // [C] same 10 mm thickness

cube([cell_w, cell_l, cell_t]);
