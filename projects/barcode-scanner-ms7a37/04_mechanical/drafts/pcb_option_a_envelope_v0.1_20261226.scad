// =====================================================================
// G4 draft: extended board block for D-027 option (a)
// File   : pcb_option_a_envelope_v0.1_20261226.scad
// Size   : 52.0 x 84.0 x 1.5862 mm (proposal, G4 does not decide it)
// Why    : 105080 cell is 50 wide x 80..82 long (D-015); the current
//          provisional board is 49.9 x 69.0 -> cell cannot lie behind it.
//          Option (a): board 52.0 wide (cell 50 + 2 x 1.0 margin)
//                     84.0 long (cell 82 + 2 x 1.0 margin)
// STATUS : PROPOSAL ONLY. Board frame is still PROVISIONAL in
//          03_pcb/drafts/pcb_outline_v0.1_20261224.json (_meta.status).
//          Components are NOT modelled (no re-layout exists yet).
// =====================================================================

board_w = 52.0;    // [C] proposal
board_l = 84.0;    // [C] proposal
board_t = 1.5862;  // [B] G3 measured stack-up thickness

cube([board_w, board_l, board_t]);
