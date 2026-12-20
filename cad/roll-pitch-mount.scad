// Left hip, mm. +Y is back, +X is outboard. Pitch axis is at the origin.
use <hip-layouts.scad>
$fn = 64;
part = "assembly"; // [assembly,bracket,print]
right_side = false;
roll_gap = 0; // [0:60]
pitch_gap = 0; // [0:65]
show_screws = true;
show_tools = false;

// SO101 Assembly.step: distances from the case midplane, not the shaft tip.
function roll_face(s) = s < 0 ? 19.2 : 18.05;
function case_seat_depth() = 2.2;

// Origin: underside of the screw head. Local +Z points away from the case.
module case_screw_bore() {
    translate([0,0,-case_seat_depth()-1]) cylinder(d=2.4,h=case_seat_depth()+2);
    cylinder(d=4.5,h=14);
}
face_gap = 0.15;
ear = 4.2;
roof = 15.7;

module roll_seats() {
    for(s=[-1,1]) translate([0,s*(roll_face(s)+face_gap),32])
        rotate([-90*s,0,0]) children();
}
module horn_pattern() {
    for(a=[45:90:315]) rotate(a) translate([7,0,0]) children();
}
// Local Z runs from the horn face toward the screw head.
module horn_mount_bores() {
    translate([0,0,-1]) cylinder(d=6.6,h=ear+2);
    horn_pattern() {
        translate([0,0,-1]) cylinder(d=3.4,h=ear+2);
        translate([0,0,horn_seat_depth()]) cylinder(d=6.2,h=ear);
    }
}
function horn_seat_depth() = 3.2;
module pitch_pattern() {
    for(s=[-1,1], z=[-10.25,10.25])
        translate([s*(16.2+case_seat_depth()),s>0 ? 29 : 32.75,z]) rotate([0,90*s,0]) children();
}

// Polar angle in the YZ plane: zero points down. Shared stop geometry.
module stop_sector(a,b,r0,r1,x0,x1) {
    translate([x0,0,0]) rotate([0,90,0]) rotate(a)
        rotate_extrude(angle=b-a,$fn=180)
            translate([r0,0]) square([r1-r0,x1-x0]);
}

module hip_bracket() {
    difference() {
        union() {
            // Fixed abutments: moving lug spans 176..184 degrees at neutral.
            // Flexion rotates about -X: contacts at -20 and +91 degrees.
            // Both roots return load to the structural roof/rear wall.
            for(s=[-1,1]) scale([s,1,1]) {
                hull() {
                    stop_sector(204,214,18,23,20,24);
                    box([17,-13,12.65],[24,-8,15.7]);
                }
                hull() {
                    stop_sector(75,85,18,23,20,24);
                    box([17,30,-8],[24,36,-4]);
                }
            }
            // Continuous web and rear wall; the Pitch case enters from -Y.
            box([-19,-29,12.65],[19,38.5,roof]);
            box([-19,35.5,-13.8],[19.9,38.5,roof]);
            box([-19,30,-13.8],[-16.2,36,roof]);
            box([16.2,18,-13.8],[19.9,36,roof]);
            for(s=[-1,1]) scale([1,s,1]) {
                y = roll_face(s)+face_gap;
                // Positive Roll raises the +X wing; the rear stops sit at 30°.
                if(s>0) for(k=[-1,1]) scale([k,1,1])
                    translate([0,y+ear,32]) rotate([90,0,0])
                        rotate(k>0 ? -25 : 5) rotate_extrude(angle=23)
                            translate([9.5,0]) square([8.3,ear]);
                hull() {
                    translate([0,y,32]) rotate([-90,0,0]) cylinder(d=21.6,h=ear);
                    box([-15,y,15],[15,y+ear,17]);
                }
                // Flared roots outside the sliding path and screw head circles.
                for(k=[-1,1]) scale([k,1,1]) hull() {
                    box([9,y,15],[13,y+ear+5,16]);
                    box([9,y,24],[11,y+ear,25]);
                }
            }
        }
        // Drive-side label protrudes 1.1 mm beyond the mounting lands.
        box([15,17,-7.5],[17.5,35.5,7.5]);
        pitch_pattern() case_screw_bore();
        roll_seats() horn_mount_bores();
        // Entry groove for the end of the idle shaft, not a bearing surface.
        box([-3.15,18,32],[3.15,18.95,45]);
    }
}

module fastener(d,len,head,h) {
    color("#b65c24") translate([0,0,-len]) cylinder(d=d,h=len);
    color("#e79843") difference() {
        cylinder(d=head,h=h);
        translate([0,0,h/2]) cylinder(d=d*0.85,h=h,$fn=6);
    }
    if(show_tools) color("#4f9e77",0.45) cylinder(d=head+0.4,h=42);
}
module roll_fasteners() {
    roll_seats() horn_pattern() translate([0,0,horn_seat_depth()]) fastener(3,5,5.7,1.7);
}
module pitch_fasteners() {
    pitch_pattern() fastener(2,5,4,1.6);
}
module mounted_pitch() {
    color("#83b2c6") hip_bracket();
    translate([0,-pitch_gap,0]) rotate([0,90,0]) servo("#4572cf");
    if(show_screws && pitch_gap==0) pitch_fasteners();
    translate([0,0,32+roll_gap]) roll_horns();
    if(show_screws && roll_gap==0) {
        roll_fasteners();
        translate([0,-19.2,32]) rotate([90,0,0]) fastener(3,6,5.7,1.7);
    }
}
module roll_horns() {
    for(s=[-1,1]) scale([1,s,1]) translate([0,16,0]) rotate([-90,0,0])
        color("#0c9c94") difference() {
            cylinder(d=19.2,h=roll_face(s)-16);
            translate([0,0,-1]) {
                cylinder(d=s>0 ? 6.05 : 3.2,h=6);
                horn_pattern() cylinder(d=2.5,h=6);
            }
        }
}
module roll_reference() {
    color("#324153") difference() {
        box([-12.365,-16,-10.115],[12.365,16,35.115]);
        translate([0,-17,0]) rotate([-90,0,0]) cylinder(d=3.2,h=5);
    }
    color("#adb9c2") translate([0,16,0]) rotate([-90,0,0]) cylinder(d=5.5,h=2.6);
}
scale([right_side ? -1 : 1,1,1]) {
    if(part=="assembly") {
        translate([0,0,32+roll_gap]) roll_reference();
        mounted_pitch();
    } else if(part=="bracket") hip_bracket();
    else if(part=="print") translate([0,0,38.5]) rotate([-90,0,0]) hip_bracket();
}
