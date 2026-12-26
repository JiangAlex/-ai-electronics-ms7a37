// =====================================================================
// G4 draft: Waveshare ESP32-S3-Touch-LCD-2.8 panel module block
// File   : panel_module_estimate_v0.1_20261226.scad
// Frame  : 73.06 x 50.54 mm (Tier A, spec 4.1 / authority site D-026)
// Visible: 57.60 x 43.20 mm (Tier A, same source)
// Height : NOT VERIFIED - no manufacturer mechanical drawing in this project.
//          6.0 mm modelled as a placeholder and must be re-measured.
// STATUS : estimate, not a measured part.
// =====================================================================

panel_w = 73.06;  // [A]
panel_l = 50.54;  // [A]
panel_t = 6.0;    // [C] PLACEHOLDER - unverified

cube([panel_w, panel_l, panel_t]);
