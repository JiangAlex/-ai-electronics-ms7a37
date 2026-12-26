// =====================================================================
// G4 draft: enclosure shell, D-027 option (a) "board frame extended"
// File   : enclosure_option_a_v0.5_20261226.scad
// Role   : ms7a37-ceo (mechanical-agent), gate G4
// STATUS : DRAFT ONLY. Not a production version (G4 not approved).
//
// CONVENTION : the FRONT face of the device is +Z.
//
// v0.5 changes vs v0.4 (found by tool output, see report 12):
//   (a) USB-C opening moved from the +Y end wall to the RIGHT wall. On
//       the current board J4 sits 7.2 mm inside the right edge
//       (abs bbox x 38.12..46.24, board right edge 53.45), so no wall
//       slot can reach it: J4 must be moved to the board edge in the
//       option-(a) re-layout, then the right-wall opening applies.
//   (b) microSD opening kept on the LEFT wall (J3 abs bbox
//       x 3.85..19.55 -> J3 sits 3.55 mm inside the left edge, and a
//       left-edge card socket is the only arrangement that gives the
//       card its insertion travel).
//   (c) the scan-engine seat raised to 8 mm above the front wall so the
//       window has a real frame around it.
// =====================================================================

$fn = 64;

// ---------------------------------------------------------------- params
wall        = 1.5;    // [C] PLA minimum wall (authority site D-018, spec 8.5)
boss_h      = 2.0;    // [C] screw-boss height = PCB standoff
boss_od     = 6.5;    // [C] boss outer diameter (self-tapping root)
boss_pilot  = 2.2;    // [C] blind pilot hole in boss (self-tapping)

// ---- handle
handle_w    = 57.0;   // [C] 54.0 cavity + 2*1.5 wall
handle_l    = 92.0;   // [C] 89.0 cavity + 2*1.5 wall
pcb_zone_d  = 12.386; // [C] boss 2.0 + board 1.5862 + tallest part 8.5 (J6) + 0.30
rib_t       = 0.8;    // [C] stiffening rib between PCB zone and cell zone
cell_zone_d = 10.4;   // [C] 105080 cell 10.0 + 0.4 clearance
handle_t    = wall + pcb_zone_d + rib_t + cell_zone_d + wall;  // 26.586

// ---- head
head_w      = 76.6;   // [C] spec 8.4 head width lower bound
head_l      = 70.0;   // [C] panel 50.54 + walls + scan band
head_t      = 9.0;    // [C] back wall 1.5 + panel pocket 6.2 + front wall 1.3

panel_w     = 73.06;  // [A] Waveshare frame (spec 4.1)
panel_l     = 50.54;  // [A]
panel_t     = 6.0;    // [C] module thickness NOT VERIFIED
panel_vis_w = 57.60;  // [A]
panel_vis_l = 43.20;  // [A]
panel_clear = 0.2;    // [C]

// ---- scan engine QL3301L seat: dimensions NOT VERIFIED -> provisional
scan_seat_x0 = 25.0;  // [C]
scan_seat_x1 = 48.0;  // [C]
scan_seat_y0 = 103.0; // [C]
scan_seat_y1 = 112.0; // [C]
scan_seat_d  = 4.0;   // [C]
scan_win_x0  = 28.0;  // [C]
scan_win_x1  = 45.0;  // [C]
scan_win_y0  = 104.0; // [C]
scan_win_y1  = 111.0; // [C]

// ---- screw bosses = option-(a) board NPTH proposal (6 mm from the edges)
//      enclosure coords; board origin (2.50, 4.00) -> board-local
//      (6, 6) (46, 6) (6, 78) (46, 78) on the 52 x 84 board
boss_xy = [[8.50, 10.00], [48.50, 10.00], [8.50, 82.00], [48.50, 82.00]];

// ---- openings (PROVISIONAL)
// USB-C J4: opening sized to the connector body 8.12 x 3.20 mm
usb_y0 = 60.53; usb_y1 = 72.27; usb_z0 = 4.60; usb_z1 = 8.40;   // RIGHT wall
// microSD J3: slot 14.56 x 4.10 mm
sd_y0  = 57.79; sd_y1  = 72.35; sd_z0  = 4.50; sd_z1  = 8.60;  // LEFT wall
// slide switch SW1: slot 3.65 x 5.50 mm on the front wall
sw_x0 = 31.08; sw_x1 = 34.73; sw_y0 = 21.64; sw_y1 = 27.14;
// BOOT key SW2: abs centre (41.88, 40.74) -> front wall
btn_boot  = [41.88, 40.74, 1.70];
// EN/RESET key SW3: abs centre (14.08, 50.74) -> front wall
btn_reset = [14.08, 50.74, 1.70];

// ------------------------------------------------------------- derived
handle_cav_w   = handle_w - 2*wall;      // 54.0
handle_cav_l   = handle_l - 2*wall;      // 89.0
pcb_zone_z0    = wall;                   // 1.5
cell_zone_z0   = wall + pcb_zone_d + rib_t;      // 14.686
front_wall_z0  = wall + pcb_zone_d + rib_t + cell_zone_d;  // 25.086
head_z0        = handle_t - head_t;      // 17.586
head_back_z0   = head_z0 + wall;         // 19.086
head_front_z0  = head_z0 + head_t - wall;// 25.286
panel_pocket_x0 = (head_w - panel_w - 2*panel_clear)/2;
panel_pocket_w  = panel_w + 2*panel_clear;
panel_pocket_y0 = handle_l + (head_l - panel_l - 2*panel_clear)/2;
panel_pocket_l  = panel_l + 2*panel_clear;
panel_pocket_d  = panel_t + 0.2;
panel_win_x0    = panel_pocket_x0 + (panel_w - panel_vis_w)/2;
panel_win_y0    = panel_pocket_y0 + (panel_l - panel_vis_l)/2;

module outer_body() {
    union() {
        cube([handle_w, handle_l, handle_t]);
        translate([0, handle_l, head_z0]) cube([head_w, head_l, head_t]);
    }
}

module cavities() {
    translate([wall, wall, pcb_zone_z0]) cube([handle_cav_w, handle_cav_l, pcb_zone_d]);
    translate([wall, wall, cell_zone_z0]) cube([handle_cav_w, handle_cav_l, cell_zone_d]);
    translate([panel_pocket_x0, panel_pocket_y0, head_back_z0])
        cube([panel_pocket_w, panel_pocket_l, panel_pocket_d]);
    translate([scan_seat_x0, scan_seat_y0, head_back_z0])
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
    translate([panel_win_x0, panel_win_y0, head_front_z0 - 0.1])
        cube([panel_vis_w, panel_vis_l, wall + 0.2]);
    // scan window through the front wall of the head
    translate([scan_win_x0, scan_win_y0, head_front_z0 - 0.1])
        cube([scan_win_x1 - scan_win_x0, scan_win_y1 - scan_win_y0, wall + 0.2]);
    // USB-C slot through the RIGHT wall of the handle
    translate([handle_w - wall - 0.1, usb_y0, usb_z0])
        cube([wall + 0.2, usb_y1 - usb_y0, usb_z1 - usb_z0]);
    // microSD slot through the LEFT wall of the handle
    translate([-0.1, sd_y0, sd_z0]) cube([wall + 0.2, sd_y1 - sd_y0, sd_z1 - sd_z0]);
    // slide switch slot through the front wall of the handle
    translate([sw_x0, sw_y0, front_wall_z0 - 0.1])
        cube([sw_x1 - sw_x0, sw_y1 - sw_y0, wall + 0.2]);
    // BOOT key hole through the front wall of the handle
    translate([btn_boot[0], btn_boot[1], front_wall_z0 - 0.1])
        cylinder(h = wall + 0.2, r = btn_boot[2]);
    // EN/RESET key hole through the front wall of the handle
    translate([btn_reset[0], btn_reset[1], front_wall_z0 - 0.1])
        cylinder(h = wall + 0.2, r = btn_reset[2]);
}

union() {
    difference() {
        outer_body();
        cavities();
        openings();
    }
    bosses();
}
