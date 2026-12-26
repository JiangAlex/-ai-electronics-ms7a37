// =====================================================================
// G4 draft: 105080 cell block (D-015)
// File   : cell_105080_v0.1_20261226.scad
// Size   : 10 (thick) x 50 (wide) x 80..82 (long) mm, PCM included
//          -> worst case (longest) 82 mm modelled
// STATUS : length is the worst case of the 80..82 mm range (Tier A spec 7.2);
//          total height including the PCM protection board is NOT VERIFIED.
// =====================================================================

cell_w = 50.0;   // [A] spec 7.2 / D-015
cell_l = 82.0;   // [A] worst case of 80..82 (D-015)
cell_t = 10.0;   // [A] nominal thickness 10 mm incl. PCM (D-015)

cube([cell_w, cell_l, cell_t]);
