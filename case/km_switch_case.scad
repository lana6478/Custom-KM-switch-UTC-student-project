// Custom KM switch - 3D printed case  (base + lid)
// ---------------------------------------------------------------------------
// PCB and connector positions come from pcb_positions.scad, which is generated
// by tools/layout.py, so the case always matches the PCB placement guide.
//
// Render one part at a time:  set `part` below to "base", "lid" or "both".
// Export:  openscad -D 'part="base"' -o stl/base.stl km_switch_case.scad
// ---------------------------------------------------------------------------
include <pcb_positions.scad>

part = "both";          // "base" | "lid" | "both" (preview, lid lifted)

// ---- tweak these to match YOUR parts / printer -----------------------------
tol          = 0.3;     // extra clearance on every cut-out
screw_pilot  = 2.6;     // pillar hole: 2.6 = M3 self-tapping, 4.0 = M3 heat-set insert
standoff_pilot = 2.6;   // PCB standoff hole (same choice as above)
standoff_d   = 7;
lid_screw_d  = 3.4;     // M3 clearance in the lid
lid_head_d   = 6.2;     // countersink diameter for M3 countersunk screws
pocket_depth = 1.2;     // outer recess round each port so plug overmoulds fit
lip_h        = 3;       // locating lip under the lid
lip_w        = 1.2;
foot_d       = 10.5;    // recesses for stick-on rubber feet
text_depth   = 0.6;
$fn = 48;

// ---- derived ----------------------------------------------------------------
outer_w = board_w + 2 * (wall + pillar + gap);
outer_d = board_h + 2 * (wall + gap);
base_h  = floor_t + inner_h;
pcb_bot = floor_t + standoff_h;
pcb_top = pcb_bot + pcb_t;
pillar_c = [[wall + pillar/2, wall + pillar/2],
            [outer_w - wall - pillar/2, wall + pillar/2],
            [wall + pillar/2, outer_d - wall - pillar/2],
            [outer_w - wall - pillar/2, outer_d - wall - pillar/2]];

module rounded_box(w, d, h, r = 3) {
    hull() for (x = [r, w - r], y = [r, d - r]) translate([x, y, 0]) cylinder(r = r, h = h);
}

// a rectangular hole through a wall, plus a bigger shallow pocket on the outside
// side: "front" (y = 0) or "back" (y = outer_d). x = centre in case coords.
module port(side, x, w, h, z0, pocket_w, pocket_h) {
    zc = z0 + h / 2;
    y_out = (side == "front") ? -1 : outer_d - pocket_depth;
    y_wall = (side == "front") ? -1 : outer_d - wall - 1;
    translate([x - w/2 - tol, y_wall, z0 - tol]) cube([w + 2*tol, wall + 2, h + 2*tol]);
    translate([x - pocket_w/2, y_out, zc - pocket_h/2]) cube([pocket_w, pocket_depth + 1, pocket_h]);
}

module base() {
    difference() {
        union() {
            difference() {
                rounded_box(outer_w, outer_d, base_h);
                translate([wall, wall, floor_t]) cube([outer_w - 2*wall, outer_d - 2*wall, base_h]);
            }
            // corner screw pillars
            for (c = pillar_c) translate([c[0] - pillar/2, c[1] - pillar/2, 0])
                cube([pillar, pillar, base_h]);
            // PCB standoffs
            for (m = mount_holes) translate([pcb_x0 + m[0], pcb_y0 + m[1], 0])
                cylinder(d = standoff_d, h = pcb_bot);
        }
        // pilot holes
        for (c = pillar_c) translate([c[0], c[1], floor_t]) cylinder(d = screw_pilot, h = base_h);
        for (m = mount_holes) translate([pcb_x0 + m[0], pcb_y0 + m[1], 1]) cylinder(d = standoff_pilot, h = 20);

        // back wall: USB-B to the PCs
        for (b = usb_b) port("back", pcb_x0 + b[0], b[1], b[2], pcb_top, 16.5, 14);
        // front wall: USB-A for keyboard and mouse
        for (a = usb_a) port("front", pcb_x0 + a[0], a[1], a[2], pcb_top, 17.5, 10);
        // front wall: LEDs
        for (x = led_x) translate([pcb_x0 + x, -1, pcb_top + led_axis_h]) rotate([-90, 0, 0])
            cylinder(d = led_d + tol, h = wall + 2);

        // labels on the front and back walls
        translate([pcb_x0 + usb_a[0][0], text_depth - 0.01, pcb_top + usb_a[0][2] + 4])
            rotate([90, 0, 0]) linear_extrude(text_depth + 0.01)
            text("KEYBOARD", size = 3.2, halign = "center", font = "Liberation Sans:style=Bold");
        translate([pcb_x0 + usb_a[1][0], text_depth - 0.01, pcb_top + usb_a[1][2] + 4])
            rotate([90, 0, 0]) linear_extrude(text_depth + 0.01)
            text("MOUSE", size = 3.2, halign = "center", font = "Liberation Sans:style=Bold");
        for (i = [0, 1]) translate([pcb_x0 + usb_b[i][0], outer_d - text_depth + 0.01, pcb_top + usb_b[i][2] + 6])
            rotate([90, 0, 180]) linear_extrude(text_depth + 0.01)
            text(str("PC ", i + 1), size = 3.5, halign = "center", font = "Liberation Sans:style=Bold");

        // rubber feet recesses
        for (x = [12, outer_w - 12], y = [12, outer_d - 12]) translate([x, y, -0.01])
            cylinder(d = foot_d, h = 0.8);
    }
}

module lid() {
    difference() {
        union() {
            rounded_box(outer_w, outer_d, lid_t);
            // locating lip that drops just inside the walls (skips the pillars)
            difference() {
                translate([wall + tol, wall + tol, -lip_h])
                    cube([outer_w - 2*(wall + tol), outer_d - 2*(wall + tol), lip_h]);
                translate([wall + tol + lip_w, wall + tol + lip_w, -lip_h - 1])
                    cube([outer_w - 2*(wall + tol + lip_w), outer_d - 2*(wall + tol + lip_w), lip_h + 2]);
                for (c = pillar_c) translate([c[0] - pillar/2 - tol, c[1] - pillar/2 - tol, -lip_h - 1])
                    cube([pillar + 2*tol, pillar + 2*tol, lip_h + 2]);
            }
        }
        // countersunk screw holes
        for (c = pillar_c) translate([c[0], c[1], -lip_h - 1]) {
            cylinder(d = lid_screw_d, h = lip_h + lid_t + 2);
            translate([0, 0, lip_h + 1 + lid_t - (lid_head_d - lid_screw_d)/2])
                cylinder(d1 = lid_screw_d, d2 = lid_head_d, h = (lid_head_d - lid_screw_d)/2 + 0.01);
        }
        // toggle switch
        sx = pcb_x0 + switch_xy[0];
        sy = pcb_y0 + switch_xy[1];
        translate([sx, sy, -1]) cylinder(d = switch_hole_d, h = lid_t + 2);
        // labels: lever towards the back = PC 1, towards the front = PC 2
        translate([sx, sy + 7, lid_t - text_depth]) linear_extrude(text_depth + 0.01)
            text("PC 1", size = 4, halign = "center", font = "Liberation Sans:style=Bold");
        translate([sx, sy - 11, lid_t - text_depth]) linear_extrude(text_depth + 0.01)
            text("PC 2", size = 4, halign = "center", font = "Liberation Sans:style=Bold");
        // title
        translate([pcb_x0 + 26, pcb_y0 + 30, lid_t - text_depth]) linear_extrude(text_depth + 0.01)
            text("KM SWITCH", size = 7, halign = "center", valign = "center",
                 font = "Liberation Sans:style=Bold");
    }
}

if (part == "base") base();
else if (part == "lid") translate([0, 0, lid_t]) rotate([180, 0, 0]) translate([0, -outer_d, 0]) lid();  // print flat side down
else {
    base();
    translate([0, 0, base_h + 15]) lid();
}
