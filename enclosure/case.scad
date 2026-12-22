// Osprey FC enclosure: a tray and a lid. All numbers in millimetres.
// openscad -D 'part="tray"' -o tray.stl case.scad      (parts: tray, lid, assembly)
part = "assembly";

board   = [45, 44.5];      // board outline
offset_y = -1.75;          // board centre relative to the mounting-hole centre
corner  = 3;               // board corner radius
hole    = 30.5 / 2;        // mounting pattern
board_t = 1.6;
gap     = 0.6;             // space around the board
wall    = 1.8;
floor_t = 1.6;
under   = 4;               // room below the board
above   = 6;               // room above it (tallest part: connectors, 4.3 mm)
$fn = 48;

inner = [board.x + 2 * gap, board.y + 2 * gap];
split = floor_t + under + board_t;        // the lid starts at the board's top face
height = split + above + floor_t;

module slab(size, r, h) {
    linear_extrude(h) offset(r) square([size.x - 2 * r, size.y - 2 * r], center = true);
}
module holes() { for (x = [-1, 1], y = [-1, 1]) translate([x * hole, y * hole, 0]) children(); }

// an opening in one side wall: position along the side, width, bottom above board top, height
module port(side, pos, w, z0, h) {
    a = side == "left" ? [-board.x / 2 - 3, pos]
      : side == "right" ? [board.x / 2 + 3, pos] : [pos, offset_y - board.y / 2 - 3];
    s = side == "bottom" ? [w, 10, h] : [10, w, h];
    translate([a.x, a.y, split + z0 + h / 2]) cube(s, center = true);
}
module ports() {
    port("left", 5.3, 10, -0.3, 4.2);       // USB-C
    port("right", 6.55, 11.4, -0.1, 4.8);   // GPS
    port("right", -1.6, 7.4, -0.1, 4.8);    // buzzer
    port("bottom", -5.6, 13.4, -0.1, 4.8);  // motors and battery
    port("bottom", 4.7, 9.4, -0.1, 4.8);    // receiver
    // the radio module's antenna sticks out through this window
    translate([0, offset_y + board.y / 2 + 3, split + 2]) cube([19, 12, 4.4], center = true);
}
module tray() {
    difference() {
        union() {
            difference() {
                translate([0, offset_y, 0]) slab(inner + [2 * wall, 2 * wall], corner + wall, split);
                translate([0, offset_y, floor_t]) slab(inner, corner, split);
            }
            holes() cylinder(d = 7, h = floor_t + under);
        }
        holes() translate([0, 0, -1]) cylinder(d = 3.3, h = split + 2);
        holes() translate([0, 0, -0.01]) cylinder(d1 = 6.4, d2 = 3.3, h = 1.6);    // countersink
        ports();
    }
}
module lid() {
    difference() {
        union() {
            difference() {
                translate([0, offset_y, split]) slab(inner + [2 * wall, 2 * wall], corner + wall, height - split);
                translate([0, offset_y, split - 1]) slab(inner, corner, above + 1);
            }
            holes() translate([0, 0, split]) cylinder(d = 7, h = above + 0.5);
        }
        holes() translate([0, 0, split - 1]) cylinder(d = 2.6, h = above + 0.6);   // M3 screws cut their own thread
        ports();
        for (p = [[12.8, 9.5], [12.8, 5.9]]) translate([p.x, p.y, height - 3]) cylinder(d = 2.6, h = 5);   // buttons
        for (y = [-7.2, -9, -10.8]) translate([20.4, y, height - 3]) cylinder(d = 1.4, h = 5);             // lights
        for (i = [-3 : 3]) translate([i * 3.2, 0, height - 2])                                             // air slots
            hull() for (s = [-1, 1]) translate([0, s * 5, 0]) cylinder(d = 1.4, h = 4);
    }
}
module board_model() {
    color("#2c4a3a") difference() {
        translate([0, offset_y, split - board_t]) slab(board, corner, board_t);
        holes() translate([0, 0, split - 3]) cylinder(d = 3.2, h = 5);
    }
    color("#444") translate([0, 13.75, split + 1.6]) cube([18, 25.5, 3.2], center = true);
    color("#ccc") translate([-18.8, 5.3, split + 1.6]) cube([7.3, 9, 3.2], center = true);
    color("white") {
        translate([-5.6, -20.6, split + 2.1]) cube([10, 5, 4.2], center = true);
        translate([4.7, -20.6, split + 2.1]) cube([6, 5, 4.2], center = true);
        translate([19.2, 6.55, split + 2.1]) cube([5, 8, 4.2], center = true);
        translate([19.2, -1.6, split + 2.1]) cube([5, 4, 4.2], center = true);
    }
}
if (part == "tray") tray();
if (part == "lid") translate([0, 0, height]) rotate([180, 0, 0]) lid();     // printed upside down
if (part == "assembly") {
    color("#4C72B0") tray();
    board_model();
    color("#DD8452") translate([0, 0, 16]) lid();
}
