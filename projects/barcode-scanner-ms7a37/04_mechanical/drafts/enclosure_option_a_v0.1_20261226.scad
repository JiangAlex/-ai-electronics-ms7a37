// =====================================================================
// G4 draft: enclosure shell, D-027 option (a) "board frame extended"
// File   : enclosure_option_a_v0.1_20261226.scad
// Role   : ms7a37-ceo (mechanical-agent), gate G4
// STATUS : DRAFT ONLY. Not a production version (G4 not approved).
// Every parameter carries [Tier] + source. C = computed/estimated.
// =====================================================================

$fn = 64;

// ---------------------------------------------------------------- params
wall        = 1.5;    // [C] PLA minimum wall (authority site D-018, spec 8.5)
boss_h      = 2.0;    // [C] screw-boss height = PCB standoff
boss_od     = 6.5;    // [C] boss outer diameter (M2/M3 self-tapping root)
boss_pilot  = 2.2;    // [C] blind pilot hole in boss (self-tapping)
board_t     = 1.5862; // [B] G3 measured PCB total thickness (4 copper / 3 dielectric)

// handle (lower part): carries PCB + 105080 cell
handle_w    = 57.0;   // [C] 52.0 board + 2*1.5 wall + 1.0 side clearance
handle_l    = 90.0;   // [C] 84.0 board + 2*1.5 wall + 1.0 end clearance
handle_t    = 21.1;   // [C] stack-up: 1.5 wall + 6.9 PCB zone + 0.8 rib + 10.4 cell + 1.5 back
pcb_zone_d  = 6.9;    // [C] boss 2.0 + board 1.5862 + U1 module 3.1 + 0.21 clearance
rib_t       = 0.8;    // [C] stiffening rib between PCB zone and cell zone
cell_zone_d = 10.4;   // [C] 105080 cell 10.0 + 0.4 clearance

// head (upper part): carries panel module + scan-engine window
head_w      = 76.6;   // [C] spec 8.4 head width lower bound (73.06 + 2*1.5 + 1.0)
head_l      = 70.0;   // [C] 50.54 panel + 2*1.5 wall + 18.5 scan-window zone (PROVISIONAL)
head_t      = 9.0;    // [C] 1.5 front wall + 6.0 panel module + 1.5 back wall

panel_w     = 73.06;  // [A] Waveshare ESP32-S3-Touch-LCD-2.8 frame (spec 4.1)
panel_l     = 50.54;  // [A] ditto
panel_t     = 6.0;    // [C] module thickness NOT VERIFIED (no Waveshare mechanical drawing)
panel_clear = 0.2;    // [C] assembly clearance per side

// scan engine QL3301L module: dimensions NOT VERIFIED -> provisional cavity only
scan_x0     = 6.0;    // [C] provisional
scan_x1     = 70.0;   // [C] provisional
scan_y0     = 91.5;   // [C] provisional
scan_y1     = 105.0;  // [C] provisional
scan_d      = 3.0;    // [C] provisional depth for the module seat

// PCB envelope in the handle (option a: board 52 x 84)
board_w_a   = 52.0;   // [C] option (a) proposal, 49.9 + 2.1 (cell width 50 + 2*1.0 margin)
board_l_a   = 84.0;   // [C] option (a) proposal, >= 82 (cell length 80..82) + 2.0 margin
board_x0    = 2.0;    // [C] 0.5 clearance to cavity wall
board_y0    = 2.0;    // [C] 0.5 clearance to cavity wall
board_z0    = 3.55;   // [C] rests on boss tops (3.5) + 0.05 assembly gap

// screw bosses / proposed PCB NPTH positions (pcb_outline spec still holes: [])
boss_xy     = [[5.5, 5.5], [51.5, 5.5], [5.5, 84.5], [51.5, 84.5]];

// openings (PROVISIONAL: final positions depend on the PCB re-layout of option (a))
usb_y0 = 80.0; usb_y1 = 88.0; usb_z0 = 3.5; usb_z1 = 7.0;   // USB-C, right wall
sd_y0  = 55.0; sd_y1  = 72.0; sd_z0  = 3.5; sd_z1  = 7.5;   // microSD, left wall
btn_boot   = [10.0, 84.0, 1.7];   // [x, y, r] BOOT key, through front wall
btn_reset  = [47.0, 84.0, 1.7];   // [x, y, r] EN/RESET key, through front wall
btn_power  = [28.5, 84.0, 3.0];   // [x, y, r] slide switch slot (half-round)

// ------------------------------------------------------------- derived
handle_cav_w = handle_w - 2*wall;   // 54.0
handle_cav_l = handle_l - 2*wall;   // 87.0
panel_pocket_x0 = (head_w - panel_w - 2*panel_clear)/2;                 // 1.57
panel_pocket_y0 = handle_l + (head_l - panel_l - 2*panel_clear)/2;      // 106.8
panel_pocket_d  = panel_t + 0.0;                                      // 6.0
panel_pocket_l  = panel_l + 2*panel_clear;                             // 50.94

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
        cube([panel_pocket_w(), panel_pocket_l, panel_pocket_d]);
    // head: scan engine seat (provisional, module size unverified)
    translate([scan_x0, scan_y0, wall])
        cube([scan_x1 - scan_x0, scan_y1 - scan_y0, scan_d]);
}

function panel_pocket_w() = panel_w + 2*panel_clear;

module bosses() {
    for (p = boss_xy) {
        translate([p[0], p[1], wall])
            difference() {
                cylinder(h = boss_h, d = boss_od);
                translate([0, 0, boss_h - 1.2])
                    cylinder(h = 1.4, d = boss_pilot);
            }
    }
}

module openings() {
    // USB-C slot, right wall of the handle
    translate([handle_w - wall - 1.0, usb_y0, usb_z0])
        cube([wall + 2.0, usb_y1 - usb_y0, usb_z1 - usb_z0]);
    // microSD slot, left wall of the handle
    translate([-1.0, sd_y0, sd_z0])
        cube([wall + 2.0, sd_y1 - sd_y0, sd_z1 - sd_z0]);
    // BOOT key hole, through the front wall
    translate([btn_boot[0], btn_boot[1], -1.0])
        cylinder(h = wall + 2.0, r = btn_boot[2]);
    // EN/RESET key hole, through the front wall
    translate([btn_reset[0], btn_reset[1], -1.0])
        cylinder(h = wall + 2.0, r = btn_reset[2]);
    // slide switch slot, through the front wall
    translate([btn_power[0], btn_power[1], -1.0])
        cube([6.0, 2.6, wall + 2.0], center = false);
}

difference() {
    outer_body();
    cavities();
    openings();
}
union() {
    difference() {
        outer_body();
        cavities();
        openings();
    }
    bosses();
}
