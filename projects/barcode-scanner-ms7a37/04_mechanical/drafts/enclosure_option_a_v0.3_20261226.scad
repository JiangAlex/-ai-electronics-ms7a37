// =====================================================================
// G4 draft: enclosure shell, D-027 option (a) "board frame extended"
// File   : enclosure_option_a_v0.3_20261226.scad
// Role   : ms7a37-ceo (mechanical-agent), gate G4
// STATUS : DRAFT ONLY. Not a production version (G4 not approved).
// v0.3 fixes vs v0.2 (both found by tool output, see report 12):
//   (a) PCB zone depth enlarged 6.9 -> 12.386 mm so the tallest part
//       (J6 8.5 mm vertical header, G3 measured bbox) actually fits;
//   (b) handle length 90 -> 92 mm so the option-(a) board 52 x 84 mm
//       has 2.5 mm clearance at both ends;
//   (c) USB-C slot moved to the FRONT wall (J4 sits 7.2 mm inside the
//       right board edge, so a side-wall opening cannot reach it) and
//       the microSD slot kept on the left wall (J3 is 0.30 mm from the
//       left board edge);
//   (d) screw-boss positions set to the option-(a) board NPTH proposal.
// =====================================================================

$fn = 64;

// ---------------------------------------------------------------- params
wall        = 1.5;    // [C] PLA minimum wall (authority site D-018, spec 8.5)
boss_h      = 2.0;    // [C] screw-boss height = PCB standoff
boss_od     = 6.5;    // [C] boss outer diameter (self-tapping root)
boss_pilot  = 2.2;    // [C] blind pilot hole in boss (self-tapping)
board_t     = 1.5862; // [B] G3 measured PCB total thickness

// ---- handle (lower part)
handle_w    = 57.0;   // [C] 54.0 cavity + 2*1.5 wall
handle_l    = 92.0;   // [C] 89.0 cavity + 2*1.5 wall
pcb_zone_d  = 12.386; // [C] boss 2.0 + board 1.5862 + tallest part 8.5 (J6) + 0.30
rib_t       = 0.8;    // [C] stiffening rib between PCB zone and cell zone
cell_zone_d = 10.4;   // [C] 105080 cell 10.0 + 0.4 clearance
handle_t    = wall + pcb_zone_d + rib_t + cell_zone_d + wall;  // 26.586

// ---- head (upper part)
head_w      = 76.6;   // [C] spec 8.4 head width lower bound
head_l      = 70.0;   // [C] panel 50.54 + walls + scan band
head_t      = 9.0;    // [C] 1.5 front wall + 6.2 panel pocket + 1.3 back wall

panel_w     = 73.06;  // [A] Waveshare frame (spec 4.1)
panel_l     = 50.54;  // [A]
panel_t     = 6.0;    // [C] module thickness NOT VERIFIED
panel_vis_w = 57.60;  // [A]
panel_vis_l = 43.20;  // [A]
panel_clear = 0.2;    // [C]

// ---- scan engine QL3301L seat: dimensions NOT VERIFIED -> provisional
scan_seat_x0 = 25.0;  // [C]
scan_seat_x1 = 48.0;  // [C]
scan_seat_y0 = 101.0; // [C]
scan_seat_y1 = 110.0; // [C]
scan_seat_d  = 4.0;   // [C]
scan_win_x0  = 28.0;  // [C]
scan_win_x1  = 45.0;  // [C]
scan_win_y0  = 102.0; // [C]
scan_win_y1  = 108.0; // [C]

// ---- board placements (checked in report 4)
// (1) current provisional board 49.9 x 69.0  -> off (3.55, 10.50, 3.50)
// (2) D-027 option (a) proposal 52.0 x 84.0    -> off (2.50,  4.00, 3.50)
pcb_off_x    = 3.55;  // [C]
pcb_off_y    = 10.50; // [C]
pcb_off_z    = 3.50;  // [C] board underside on the boss tops
pcb_a_off_x  = 2.50;  // [C]
pcb_a_off_y  = 4.00;  // [C]
pcb_a_off_z  = 3.50;  // [C]

// ---- screw bosses = option-(a) board NPTH proposal (6 mm from the edges)
boss_xy = [[8.50, 10.00], [48.50, 10.00], [8.50, 82.00], [48.50, 82.00]];

// ---- openings (PROVISIONAL)
// USB-C (J4, abs bbox x 38.12..46.24 / y 60.53..72.27 on the current board)
//   -> FRONT wall opening, the connector is 7.2 mm inside the right edge
usb_x0 = 41.0; usb_x1 = 47.0; usb_y0 = 61.0; usb_y1 = 72.0; usb_z0 = 3.5; usb_z1 = 7.0;
// microSD (J3, abs bbox x 3.85..19.55 / y 57.79..72.35) -> LEFT wall slot
sd_y0  = 57.0; sd_y1  = 73.0; sd_z0  = 3.5; sd_z1  = 7.5;
// slide switch SW1 (abs x 31.08..34.73 / y 21.64..27.14) -> LEFT wall slot
sw_y0  = 21.5; sw_y1  = 27.5; sw_z0  = 3.5; sw_z1  = 7.5;
// BOOT key SW2 (abs centre 41.88, 40.74) -> front wall
btn_boot  = [41.90, 40.75, 1.70];
// EN/RESET key SW3 (abs centre 14.08, 50.74) -> front wall
btn_reset = [14.10, 50.75, 1.70];

// ------------------------------------------------------------- derived
handle_cav_w  = handle_w - 2*wall;   // 54.0
handle_cav_l  = handle_l - 2*wall;   // 89.0
panel_pocket_x0 = (head_w - panel_w - 2*panel_clear)/2;
panel_pocket_w  = panel_w + 2*panel_clear;
panel_pocket_y0 = handle_l + (head_l - panel_l - 2*panel_clear)/2;
panel_pocket_l  = panel_l + 2*panel_clear;
panel_pocket_d  = panel_t + 0.2;
panel_win_x0    = panel_pocket_x0 + (panel_w - panel_vis_w)/2;
panel_win_y0    = panel_pocket_y0 + (panel_l - panel_vis_l)/2;
cell_zone_z0    = wall + pcb_zone_d + rib_t;      // 14.686

module outer_body() {
    union() {
        cube([handle_w, handle_l, handle_t]);
        translate([0, handle_l, 0]) cube([head_w, head_l, head_t]);
    }
}

module cavities() {
    translate([wall, wall, wall]) cube([handle_cav_w, handle_cav_l, pcb_zone_d]);
    translate([wall, wall, cell_zone_z0]) cube([handle_cav_w, handle_cav_l, cell_zone_d]);
    translate([panel_pocket_x0, panel_pocket_y0, wall])
        cube([panel_pocket_w, panel_pocket_l, panel_pocket_d]);
    translate([scan_seat_x0, scan_seat_y0, wall])
        cube([scan_seat_x1 - scan_seat_x0, scan_seat_y1 - scan_seat_y0, scan_seat_d]);
}

module bosses() {
    for (p = boss_xy) {
        translate([p[0], p[1], wall])
            difference() {
                cylinder(h = boss_h, d = boss_od);
                translate([0, 0, boss_h - 1.2]) cylinder(h = 1.4, d = boss_pilot);
            }
    }
}

module openings() {
    // LCD window through the front wall of the head
    translate([panel_win_x0, panel_win_y0, -1.0])
        cube([panel_vis_w, panel_vis_l, wall + 1.0]);
    // scan window through the front wall of the head
    translate([scan_win_x0, scan_win_y0, -1.0])
        cube([scan_win_x1 - scan_win_x0, scan_win_y1 - scan_win_y0, wall + 1.0]);
    // USB-C opening through the FRONT wall of the handle
    translate([usb_x0, usb_y0, -1.0]) cube([usb_x1 - usb_x0, usb_y1 - usb_y0, wall + 1.0]);
    // microSD slot, left wall
    translate([-1.0, sd_y0, sd_z0]) cube([wall + 2.0, sd_y1 - sd_y0, sd_z1 - sd_z0]);
    // slide switch slot, left wall
    translate([-1.0, sw_y0, sw_z0]) cube([wall + 2.0, sw_y1 - sw_y0, sw_z1 - sw_z0]);
    // BOOT key hole
    translate([btn_boot[0], btn_boot[1], -1.0]) cylinder(h = wall + 2.0, r = btn_boot[2]);
    // EN/RESET key hole
    translate([btn_reset[0], btn_reset[1], -1.0]) cylinder(h = wall + 2.0, r = btn_reset[2]);
}

union() {
    difference() {
        outer_body();
        cavities();
        openings();
    }
    bosses();
}
