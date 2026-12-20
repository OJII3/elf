// A layout. Z=0 is the underside of the Yaw drive horn, +Y is back.
use <hip-layouts.scad>
use <roll-pitch-mount.scad>
$fn = 64;
part = "assembly"; // [assembly,frame,cap,rear-brace,carrier-L,carrier-R,gauge]
stage = 5; // [0:5]
angle = 0;
bearings = true;
function yaw_height() = 50.5; // from Roll axis to horn face
function yaw_location() = [29,6,0];
function yaw_to_roll() = [36*650/684-29,-6,-yaw_height()];
seat_d = 32.15;
journal_d = 19.9;
// Keep the head pockets in the Ø22 flange, clear of the bearing journal.
yaw_seat_depth = 8.5;

module bore(d,z1,z2) { translate([0,0,z1]) cylinder(d=d,h=z2-z1); }
module sides() {
    for(s=[-1,1]) scale([s,1,1]) translate(yaw_location()) children();
}
module posts() {
    for(x=[-6.5,6.5],y=[-24,6]) translate([x,y,0]) children();
}
module case_row(distance) {
    for(x=[-10.25,10.25]) translate([x,-distance,0]) children();
}
module yaw_lower_screws() {
    case_row(29) translate([0,0,3-case_seat_depth()]) rotate([180,0,0]) children();
}
module yaw_upper_screws() {
    for(row=[8.3,32.75]) case_row(row)
        translate([0,0,35.4+case_seat_depth()]) children();
}
module waist_side_axes(back) {
    for(s=[-1,1]) scale([s,1,1]) translate([0,back ? 6 : -6,10])
        rotate([0,90,0]) children();
}
module brace_axes() {
    for(x=[-4,4]) translate([x,0,-4]) rotate([-90,0,0]) children();
}
module rear_shell_axis() {
    translate([0,0,10-32-yaw_height()]) rotate([-90,0,0]) children();
}
module rear_brace() {
    color("#7695ac") difference() {
        rotate([90,0,90]) translate([0,0,-8]) linear_extrude(16)
            polygon([[21,2],[37,2],[44,-66],[44,-79],[35.5,-79],[35.5,-66],[27,-15],[21,-10]]);
        brace_axes() {
            bore(3.4,20,35);
            bore(6.6,34,40);
        }
        rear_shell_axis() bore(2.5,35,45);
    }
}
module bearing_seat() {
    bore(seat_d,-7.5,5);
    bore(29.4,-11,-7);
}

// The lower lip supports the outer race only. Both housings share the front web.
module pelvic_frame() {
    color("#a6bdce") difference() {
        union() {
            box([-44,-32,-0.7],[44,12,3]);
            sides() {
                bore(38.6,-9.5,3);
                // Rear tooth stays outside the carrier roof throughout ±30°.
                rotate(84) rotate_extrude(angle=12)
                    translate([17.5,-14]) square([3.5,6]);
                for(x=[-1,1]) scale([x,1,1]) {
                    box([12.7,-38,2],[15,-8,13]);
                    box([9,-38,-9.5],[12,-13,1]);
                }
                box([-15,-38,2],[15,-35.5,13]);
            }
            box([-41,-32,-9.5],[41,-29,0]);
            box([-14,9.5,-9.5],[14,12,0]);
            box([-8,11,-9.5],[8,21,3]);
            box([-1.6,-30,-9.5],[1.6,11,0]);
            posts() bore(10.8,2,35.4);
            for(s=[-1,1]) scale([s,1,1]) box([42,-11,-0.7],[51,11,15]);
        }
        brace_axes() bore(2.5,13,22);
        for(back=[false,true]) waist_side_axes(back) bore(2.5,43,52);
        sides() {
            bearing_seat();
            box([-7.6,-35,1.6],[7.6,-10,4]);
            yaw_lower_screws() case_screw_bore();
            case_row(29) bore(6,-11,-0.7);
        }
        posts() bore(3.5,-11,37);
    }
}

module pelvic_cap() {
    color("#7695ac") difference() {
        union() {
            box([-43,-30,35.4],[43,1,38.2]);
            box([-14,-2,35.4],[14,12,38.2]);
        }
        sides() {
            yaw_upper_screws() case_screw_bore();
            // Keep the plug bank and rear cover clear.
            box([-10.8,-30,34],[10.8,-11,40]);
        }
        posts() bore(3.5,34,40);
    }
}

module roll_screw_axes() {
    for(x=[-10.25,10.25]) {
        translate([x,-16.2-case_seat_depth(),29]) rotate([90,0,0]) children();
        translate([x,16.2+case_seat_depth(),32.75]) rotate([-90,0,0]) children();
    }
}

// The journal and the M3 head recesses share the same four screw axes.
module carrier() {
    d = yaw_to_roll();
    color("#72b4ac") difference() {
        union() {
            bore(journal_d,-10.6,0);
            bore(22,-10.6,-7.8);
            for(s=[-1,1]) scale([s,1,1]) {
                rotate(40) rotate_extrude(angle=14)
                    translate([16,-13.8]) square([5,3.7]);
                hull() {
                    rotate(40) rotate_extrude(angle=14)
                        translate([16,-13.8]) square([5,2]);
                    box([8,8,-13.8],[10,10,-11]);
                }
            }
            translate(d) {
                box([-16,-19.9,36.7],[16,19,40]);
                for(s=[-1,1]) scale([s,1,1]) box([12.7,-19.9,18],[16,19,38]);
                box([-16,-19.9,18],[16,-16.2,38]);
                box([-16,16.2,30],[16,19,38]);
                // Rear cheeks receive the Roll wings on radial faces.
                for(s=[-1,1]) scale([s,1,1]) translate([0,22,0])
                    rotate([90,0,0]) linear_extrude(5)
                        polygon([[13,13*tan(30)],[16,16*tan(30)],[16,24],[13,24]]);
            }
        }
        bore(6.6,-16,1);
        horn_pattern() {
            bore(3.4,-12,1);
            bore(6.2,-36,-yaw_seat_depth);
        }
        translate(d) {
            box([-7.6,-17.6,17],[7.6,-16,34.6]);
            roll_screw_axes() case_screw_bore();
        }
    }
}

module yaw_case() {
    color("#324153") difference() {
        box([-12.365,-35.115,3.2],[12.365,10.115,35.2]);
        bore(3.2,2,10);
    }
    color("#485b70") {
        difference() {
            box([-6.72,-33.67,2.1],[6.72,-9.57,3.2]);
            bore(20,2,4);
        }
        box([-8.74,-29.2,35.2],[8.74,-19.77,37.1]);
    }
    color("#adb9c2") bore(5.5,35.2,37.8);
    yaw_lower_screws() fastener(2,5,4,1.6);
}
module frame_assembly(step=5,with_bearings=true,shell_tabs=false) {
    pelvic_frame();
    if(with_bearings) sides() color("#89909c") difference() {
        bore(32,-7.5,-0.5);
        bore(20,-8,0);
    }
    if(step>=1) sides() yaw_case();
    if(step>=2) {
        pelvic_cap();
        if(shell_tabs) {
            rear_brace();
            brace_axes() translate([0,0,34]) fastener(3,20,5.7,1.7);
            rear_shell_axis() translate([0,0,49]) fastener(3,12,5.7,1.7);
        }
        if(shell_tabs) for(back=[false,true]) waist_side_axes(back)
            translate([0,0,56]) fastener(3,12,5.7,1.7);
        sides() yaw_upper_screws() fastener(2,5,4,1.6);
        posts() {
            translate([0,0,-0.7]) rotate([180,0,0]) fastener(3,shell_tabs ? 50 : 45,5.7,1.7);
            color("#adb9c2") translate([0,0,shell_tabs ? 41.2 : 38.2]) cylinder(d=6.35,h=4,$fn=6);
        }
    }
}
module carrier_assembly(step=5) {
    color("#9570b5") bore(19.2,0,3.2);
    rotate([180,0,0]) fastener(3,6,5.7,1.7);
    if(step>=3) {
        carrier();
        horn_pattern() translate([0,0,-yaw_seat_depth]) rotate([180,0,0]) fastener(3,10,5.7,1.7);
    }
    if(step>=4) translate(yaw_to_roll()) {
        roll_reference();
        roll_screw_axes() fastener(2,5,4,1.6);
    }
}

if(part=="assembly") {
    frame_assembly(stage,bearings);
    if(stage>=2) sides() rotate(angle) {
        carrier_assembly(stage);
        if(stage>=5) translate(yaw_to_roll()-[0,0,32]) mounted_pitch();
    }
} else if(part=="frame") translate([0,0,14]) pelvic_frame();
else if(part=="rear-brace") translate([0,0,8]) rotate([0,90,0]) rear_brace();
else if(part=="cap") translate([0,0,-35.4]) pelvic_cap();
else if(part=="carrier-L" || part=="carrier-R")
    translate([0,0,yaw_to_roll().x+16]) rotate([0,90,0])
        scale([1,part=="carrier-L" ? 1 : -1,1]) carrier();
else if(part=="gauge") {
    translate([0,0,9.5]) difference() { bore(38.6,-9.5,-1); bearing_seat(); }
    // Match the horizontal journal orientation of the carrier, including its support.
    translate([34,0,11]) rotate([0,90,0]) {
        box([-11,-11,-3],[11,11,0]);
        difference() { bore(journal_d,0,7); bore(14,-1,8); }
    }
}
