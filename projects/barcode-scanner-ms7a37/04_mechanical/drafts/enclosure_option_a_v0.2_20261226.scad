// =====================================================================
// G4 draft: enclosure shell, D-027 option (a) "board frame extended"
// File   : enclosure_option_a_v0.2_20261226.scad
// Role   : ms7a37-ceo (mechanical-agent), gate G4
// STATUS : DRAFT ONLY. Not a production version (G4 not approved).
// Every parameter carries [Tier] + source. C = computed/estimated.
// v0.2 fixes vs v0.1: LCD front window added (v0.1 had no window -> the
//   display would have been invisible), scan seat no longer overlaps the
//   panel pocket, panel pocket deepened 0.2 mm, screw-boss positions
//   aligned to the proposed board NPTH pattern.
// =====================================================================

$fn = 64;

// ---------------------------------------------------------------- params
wall        = 1.5;    // [C] PLA minimum wall (authority site D-018, spec 8.5)
boss_h      = 2.0;    // [C] screw-boss height = PCB standoff
boss_od     = 6.5;    // [C] boss outer diameter (self-tapping root)
boss_pilot  = 2.2;    // [C] blind pilot hole in boss (self-tapping)
board_t     = 1.5862; // [B] G3 measured PCB total thickness (4 copper / 3 dielectric)

// ---- handle (lower part): PCB + 105080 cell
handle_w    = 57.0;   // [C] 54.0 cavity + 2*1.5 wall
handle_l    = 90.0;   // [C] 87.0 cavity + 2*1.5 wall
handle_t    = 21.1;   // [C] 1.5 + 6.9 (PCB zone) + 0.8 (rib) + 10.4 (cell) + 1.5
pcb_zone_d  = 6.9;    // [C] boss 2.0 + board 1.5862 + 3.1 (U1 module) + 0.21
rib_t       = 0.8;    // [C] stiffening rib between PCB zone and cell zone
cell_zone_d = 10.4;   // [C] 105080 cell 10.0 + 0.4 clearance

// ---- head (upper part): panel module + scan window
head_w      = 76.6;   // [C] spec 8.4 head width lower bound
head_l      = 70.0;   // [C] panel 50.54 + 2*1.5 wall + 9.53 scan band + 2*1.5 wall
head_t      = 9.0;    // [C] 1.5 front wall + 6.2 panel pocket + 1.3 back wall

panel_w     = 73.06;  // [A] Waveshare ESP32-S3-Touch-LCD-2.8 frame (spec 4.1)
panel_l     = 50.54;  // [A] ditto
panel_t     = 6.0;    // [C] module thickness NOT VERIFIED (no Waveshare drawing)
panel_vis_w = 57.60;  // [A] visible area (spec 4.1)
panel_vis_l = 43.20;  // [A] visible area (spec 4.1)
panel_clear = 0.2;    // [C] assembly clearance per side

// ---- scan engine QL3301L: dimensions NOT VERIFIED -> provisional seat only
scan_seat_x0 = 25.0;  // [C] provisional
scan_seat_x1 = 48.0;  // [C] provisional
scan_seat_y0 = 90.5;  // [C] provisional (band between handle and panel pocket)
scan_seat_y1 = 99.0;  // [C] provisional
scan_seat_d  = 4.0;   // [C] provisional seat depth
scan_win_x0  = 28.0;  // [C] provisional window opening
scan_win_x1  = 45.0;  // [C]
scan_win_y0  = 92.0;  // [C]
scan_win_y1  = 97.5;  // [C]

// ---- board placement (two placements are checked in §4)
// (1) current provisional board 49.9 x 69.0  -> pcb_off_x 3.55 / pcb_off_y 10.50
// (2) D-027 option (a) proposal 52.0 x 84.0    -> pcb_a_off_x 2.50 / pcb_a_off_y 3.00
pcb_off_x    = 3.55;  // [C] 1.5 + (54.0-49.9)/2
pcb_off_y    = 10.50; // [C] 1.5 + (87.0-69.0)/2
pcb_off_z    = 3.50;  // [C] board underside on the boss tops
pcb_a_off_x  = 2.50;  // [C] 1.5 + 1.0 clearance to the option-(a) board
pcb_a_off_y  = 3.00;  // [C] 1.5 + 1.5 clearance

// ---- screw bosses = proposed PCB NPTH pattern of the option-(a) board
//      (option a board origin = pcb_a_off_x / pcb_a_off_y; holes 6 mm from edges)
boss_xy = [[8.50, 9.00], [48.50, 9.00], [8.50, 81.00], [48.50, 81.00]];

// ---- openings (PROVISIONAL; final positions depend on the option-(a) re-layout)
// USB-C: J4 (provisional board) abs bbox x 38.12..46.24 / y 60.53..72.27
usb_y0 = 60.0; usb_y1 = 73.0; usb_z0 = 3.5; usb_z1 = 7.0;   // right wall
// microSD: J3 abs bbox x 3.85..19.55 / y 57.79..72.35
sd_y0  = 57.0; sd_y1  = 73.0; sd_z0  = 3.5; sd_z1  = 7.5;   // left wall
// BOOT: SW2 abs centre (41.88, 40.74)
btn_boot  = [41.90, 40.75, 1.70];
// EN/RESET: SW3 abs centre (14.08, 50.74)
btn_reset = [14.10, 50.75, 1.70];
// slide switch SW1 abs x 31.08..34.73 / y 21.64..27.14 -> left wall slot
sw_y0 = 21.5; sw_y1 = 27.5; sw_z0 = 3.5; sw_z1 = 7.5;

// ------------------------------------------------------------- derived
handle_cav_w = handle_w - 2*wall;   // 54.0
handle_cav_l = handle_l - 2*wall;   // 87.0
panel_pocket_x0 = (head_w - panel_w - 2*panel_clear)/2;                  // 1.57
panel_pocket_w  = panel_w + 2*panel_clear;                              // 73.46
panel_pocket_y0 = handle_l + (head_l - panel_l - 2*panel_clear)/2;       // 99.53
panel_pocket_l  = panel_l + 2*panel_clear;                              // 50.94
panel_pocket_d  = panel_t + 0.2;                                       // 6.2
panel_win_x0 = panel_pocket_x0 + (panel_w - panel_vis_w)/2;             // 9.30
panel_win_y0 = panel_pocket_y0 + (panel_l - panel_vis_l)/2;             // 103.40

module outer_body() {
    union() {
        cube([handle_w, handle_l, handle_t]);
        translate([0, handle_l, 0]) cube([head_w, head_l, head_t]);
    }
}

module cavities() {
    // handle: PCB zone
    translate([wall, wall, wall]) cube([handle_cav_w, handle_cav_l, pcb_zone_d]);
    // handle: cell zone (behind the rib)
    translate([wall, wall, wall + pcb_zone_d + rib_t])
        cube([handle_cav_w, handle_cav_l, cell_zone_d]);
    // head: panel module pocket
    translate([panel_pocket_x0, panel_pocket_y0, wall])
        cube([panel_pocket_w, panel_pocket_l, panel_pocket_d]);
    // head: scan engine seat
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
    // USB-C slot, right wall of the handle
    translate([handle_w - wall - 1.0, usb_y0, usb_z0])
        cube([wall + 2.0, usb_y1 - usb_y0, usb_z1 - usb_z0]);
    // microSD slot, left wall of the handle
    translate([-1.0, sd_y0, sd_z0]) cube([wall + 2.0, sd_y1 - sd_y0, sd_z1 - sd_z0]);
    // slide switch slot, left wall of the handle
    translate([-1.0, sw_y0, sw_z0]) cube([wall + 2.0, sw_y1 - sw_y0, sw_z1 - sw_z0]);
    // BOOT key hole, through the front wall of the handle
    translate([btn_boot[0], btn_boot[1], -1.0])
        cylinder(h = wall + 2.0, r = btn_boot[2]);
    // EN/RESET key hole, through the front wall of the handle
    translate([btn_reset[0], btn_reset[1], -1.0])
        cylinder(h = wall + 2.0, r = btn_reset[2]);
}

union() {
    difference() {
        outer_body();
        cavities();
        openings();
    }
    bosses();
}
