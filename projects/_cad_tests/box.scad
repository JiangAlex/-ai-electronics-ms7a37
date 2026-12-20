// Parametric enclosure test (spec §11.3). All parameters in one place.
outer = [60, 35, 12];   // mm, outer size
wall  = 1.6;            // mm
usb_w = 9.0; usb_h = 3.5;

difference() {
  cube(outer);
  translate([wall, wall, wall]) cube([outer[0]-2*wall, outer[1]-2*wall, outer[2]]);
  translate([-1, (outer[1]-usb_w)/2, wall+1]) cube([wall+2, usb_w, usb_h]);
}
