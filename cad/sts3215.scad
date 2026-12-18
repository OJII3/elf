// Local +Z points out of the driven face; +Y points toward the long end.
// Z=0 is the M2 seating surface, not the label, spline or horn.
// ST3215-2D.zip / ST3215.pdf and SO101 Assembly.step, see README.
case_t = 32;
lug_x = 10.25;
near_row = 8.30;
drive_row = 29.00;
back_row = 32.75;
horn_z = 3.2;
pcd_r = 7;
mount_t = 3.2;  // 2.8 mm engagement with ST2x6
flange_t = 4.2; // 1.8 mm engagement with M3x6

module block(lo, hi) {
    translate(lo) cube(hi-lo);
}

module drill(d, t) {
    translate([0,0,-1]) cylinder(d=d,h=t+2);
}

module case_holes(back=false, t=mount_t) {
    for(x=[-lug_x,lug_x], y=[near_row,back ? back_row : drive_row])
        translate([x,y,0]) {
            drill(2.4,t);
            if(t>mount_t) translate([0,0,mount_t]) cylinder(d=4.5,h=t);
        }
}

module flange_holes() {
    drill(7,flange_t);
    for(a=[0:90:270]) rotate(a) translate([pcd_r,0,0]) drill(3.5,flange_t);
}

module case_heads(back=false) {
    color("#738198")
    for(x=[-lug_x,lug_x], y=[near_row,back ? back_row : drive_row])
        translate([x,y,mount_t]) cylinder(d=4,h=1.6);
}

module flange_heads() {
    color("#5f697a") for(a=[0:90:270]) rotate(a)
        translate([pcd_r,0,flange_t]) cylinder(d=5.7,h=1.7);
}

// Visual references only. The passive disc is not installed.
module motor(accent, angle=0) {
    color("#263447") {
        block([-12.365,-10.115,-30.5],[12.365,35.115,-1.5]);
        block([-12.2,6,-1.5],[12.2,35,0]);
        block([-6.8,9,0],[6.8,34,1.1]);
        block([-12.2,6,-case_t],[12.2,35,-30.5]);
        block([-9,19.8,-34],[9,29.3,-case_t]);
    }
    color("#9da7b0") translate([0,0,-34.6]) cylinder(d=6,h=36.5);
    color(accent) translate([0,0,horn_z-2.1]) rotate(angle) difference() {
        cylinder(d=20,h=2.1);
        flange_holes();
    }
    if(show_hardware) {
        color("#5f697a") translate([0,0,horn_z]) cylinder(d=5.7,h=1.7);
        // Plug envelope only; allow additional space for the wires.
        color("#c8d0d6") translate([0,14.05,-case_t-3]) cube([20,5,6],center=true);
    }
}

// Small trial piece: a driven-face template and a separate horn gauge.
module gauges() {
    difference() {
        block([-13.5,5.5,0],[13.5,38,mount_t]);
        block([-7.4,5,-1],[7.4,34.8,5]);
        drill(22,5);
        case_holes();
    }
    translate([29,15,0]) difference() {
        cylinder(d=22,h=flange_t);
        flange_holes();
    }
}
