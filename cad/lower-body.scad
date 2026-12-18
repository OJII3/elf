// mm; front = -Y. Both legs use [external yaw, abduction, flexion, knee] in degrees.
left = [0,0,0,0];
right = [0,0,0,0];
show_legs = true;
show_motors = true;
show_hardware = true;
piece = "assembly"; // [assembly,bridge,carrier,roll_cover,elbow,pitch_cover,thigh,rod,shin,gauges]
mirror_part = false;
// Isolate rigid groups in the assembly: torso 1, left 2..6, right 7..11.
group = 0;

include <sts3215.scad>
$fn = 48;
// SVG y=443,578,738: pitch, knee and floor. Link dimensions are specific to 500 mm.
pitch_z = 295*500/684;
thigh_l = 135*500/684;
shin_l = 160*500/684;
yaw_x = 19;
yaw_y = 11;
roll_x = 23;
roll_face = 16;
pitch_face = 44.5;
roll_h = 28;
pitch_back = pitch_face-case_t;
deck = 46;
hip_plate = pitch_face+horn_z;
knee_face = hip_plate-case_t;
motor_drop = 31.5;
rod_l = thigh_l-motor_drop;
pin = pcd_r/sqrt(2);
rod_t = 3.2;
rod_top = knee_face-horn_z-2.5-rod_t;
rod_base = 20-0.5-rod_t;
frame = "#dde6ee";
link = "#8197af";
drive = "#ef8f43";
roll_bolts = [6.6,33];
pitch_bolts = [11,30];

// Orient local servo coordinates at the driven mounting surface.
module yaw_mount() {
    translate([yaw_x,yaw_y,roll_h+deck+horn_z]) rotate([180,0,0]) children();
}
module roll_mount() {
    translate([roll_x,roll_face,roll_h]) rotate([-90,0,0]) rotate(180) children();
}
module pitch_mount() {
    translate([pitch_face,0,0]) rotate([0,90,0]) children();
}
module knee_mount() {
    translate([knee_face,0,-motor_drop]) rotate([0,-90,0]) rotate(90) children();
}
module along_x(x,y,z) {
    translate([x,y,z]) rotate([0,90,0]) children();
}

// Rear mounting rails leave both connector banks accessible.
module bridge() {
    difference() {
        block([-yaw_x-14,5.4,0],[yaw_x+14,35.8,mount_t]);
        for(x=[-yaw_x,yaw_x]) translate([x,0,0]) back_cutouts();
        block([-5,11.1,-1],[5,30,5]);
    }
}

// The mounting plates grow outward from the passive faces, away from the horns.
module roll_back_mount() {
    translate([roll_x,roll_face-case_t,0]) rotate([90,0,0]) children();
}
module pitch_back_mount() {
    translate([pitch_back,0,-roll_h]) rotate([0,-90,0]) children();
}

// Local Z is the bolt axis; slide a standard M3 hex nut in from +Y.
module nut_slot() {
    translate([0,0,-10]) drill(3.4,12);
    block([-2.9,-3.4,-5.6],[2.9,9,-2.9]);
}

module cover_bolt() {
    color("#67768a") {
        translate([0,0,mount_t]) cylinder(d=5.7,h=1.7);
        translate([0,0,-5.5]) rotate(30) cylinder(d=6.35,h=2.4,$fn=6);
    }
}

module roll_fasteners() {
    for(x=roll_bolts) translate([x,roll_face,40.1]) rotate([-90,0,0]) rotate(180) children();
}

module pitch_fasteners() {
    for(y=pitch_bolts) along_x(pitch_face,y,-roll_h-17.3) rotate(-90) children();
}

module carrier() {
    difference() {
        union() {
            hull() {
                translate([yaw_x,yaw_y,deck-flange_t]) cylinder(d=23,h=flange_t);
                roll_back_mount() block([-13.5,deck-flange_t,0],[13.5,deck,mount_t]);
                for(x=roll_bolts) block([x-4.1,7,deck-flange_t],[x+4.1,roll_face,deck]);
            }
            roll_back_mount() block([-13.5,5.4,0],[13.5,deck,mount_t]);
            for(x=roll_bolts) block([x-4.1,7,36],[x+4.1,roll_face,deck]);
        }
        translate([yaw_x,yaw_y,deck-flange_t]) rotate(45) flange_holes();
        for(x=roll_bolts) block([x-4.4,roll_face,41],[x+4.4,25,43.9]);
        roll_fasteners() nut_slot();
        roll_back_mount() back_cutouts();
        translate([roll_x,-8,deck-flange_t]) drill(10,flange_t);
    }
}

module roll_cover() {
    difference() {
        union() {
            block([roll_x-13.5,roll_face,5.4],[roll_x+13.5,roll_face+mount_t,38]);
            for(x=roll_bolts)
                block([x-4.1,roll_face,33],[x+4.1,roll_face+mount_t,43.5]);
        }
        translate([roll_x,roll_face,0]) rotate([-90,0,0]) rotate(180) drive_cutouts();
        roll_fasteners() drill(3.4,mount_t);
    }
}

// The web joins the top edge of the pitch plate, above the case and plug.
module elbow() {
    y0 = roll_face+horn_z;
    difference() {
        union() {
            hull() {
                translate([roll_x,y0,0]) rotate([-90,0,0]) cylinder(d=21.4,h=flange_t);
                block([pitch_back-mount_t,y0,13-roll_h],[pitch_back,y0+flange_t,17-roll_h]);
            }
            pitch_back_mount() block([-13.5,5.4,0],[16.5,35.8,mount_t]);
            translate([0,0,-roll_h]) {
                block([pitch_back-mount_t,5.4,-20.5],[pitch_face,35.8,-13.3]);
                block([pitch_back-mount_t,5.4,-14],[pitch_back,35.8,-12]);
            }
        }
        pitch_fasteners() nut_slot();
        block([pitch_back+3,10,-roll_h-22],[pitch_face-11,31,-roll_h-12]);
        translate([roll_x,y0,0]) rotate([-90,0,0]) flange_holes();
        pitch_back_mount() back_cutouts();
    }
}

module pitch_cover() {
    difference() {
        along_x(pitch_face,0,-roll_h) {
            difference() {
                block([-13.5,5.4,0],[20.5,38,mount_t]);
                drive_cutouts();
            }
        }
        pitch_fasteners() drill(3.4,mount_t);
    }
}

// Pitch horn to knee motor rear face, stepping inward below the motor to the pivot.
module thigh_plate() {
    x = hip_plate;
    difference() {
        union() {
            along_x(x,0,0) cylinder(d=21.4,h=flange_t);
            block([x,-5,-22],[x+flange_t,5,0]);
            hull() {
                block([x,-5,-17],[x+flange_t,5,-16]);
                block([x,-13.6,-motor_drop],[x+flange_t,13.6,-motor_drop+1]);
            }
            block([x,-13.6,-motor_drop-37],[x+flange_t,13.6,-motor_drop]);
            hull() {
                block([x,-13.6,-motor_drop-37],[x+flange_t,13.6,-motor_drop-35.5]);
                block([36.4,-9,-thigh_l+12],[40,9,-thigh_l+14]);
            }
            hull() {
                block([36.4,-9,-thigh_l+13],[40,9,-thigh_l+14]);
                along_x(36.4,0,-thigh_l) cylinder(d=16,h=3.6);
            }
        }
        along_x(x,0,0) flange_holes();
        along_x(x,0,-motor_drop) {
            rotate(-90) back_cutouts(flange_t);
            drill(10,5);
        }
        along_x(36.4,0,-thigh_l) drill(3.4,4);
        hull() for(z=[-thigh_l+17,-motor_drop-40])
            along_x(35,0,z) cylinder(d=10,h=19);
    }
}

// Two 7 mm cranks in phase form a parallelogram. The dogleg clears the case end.
module rod() {
    difference() {
        union() {
            along_x(rod_top,0,0) cylinder(d=7.4,h=rod_t);
            block([rod_top,-3.7,-43],[rod_top+rod_t,3.7,0]);
            hull() {
                block([rod_top,-3.7,-43],[rod_top+rod_t,3.7,-40]);
                block([rod_base,-3.7,-rod_l+7],[rod_base+rod_t,3.7,-rod_l+10]);
            }
            block([rod_base,-3.7,-rod_l],[rod_base+rod_t,3.7,-rod_l+8]);
            along_x(rod_base,0,-rod_l) cylinder(d=7.4,h=rod_t);
        }
        along_x(rod_top,0,0) drill(3.4,rod_t);
        along_x(rod_base,0,-rod_l) drill(3.4,rod_t);
    }
}

module shin() {
    difference() {
        union() {
            hull() {
                along_x(20,0,0) cylinder(d=23,h=16);
                block([20,-13,-35],[36,13,-32]);
            }
            hull() {
                block([20,-13,-35],[36,13,-32]);
                block([20,-9,-shin_l],[36,9,-shin_l+5]);
            }
            hull() {
                block([20,-29,-shin_l],[36,11,-shin_l+7]);
                block([20,-9,-shin_l+12],[36,9,-shin_l+16]);
            }
        }
        along_x(20,0,0) {
            drill(3.4,16);
            translate([0,0,-1]) cylinder(d=6.6,h=4);
        }
        along_x(20,-pin,pin) {
            drill(3.4,16);
            translate([0,0,11.4]) cylinder(d=6.7,h=6,$fn=6);
        }
        for(pair=[[[20,13],[34,15]],[[53,14],[64,12]],[[80,11],[99,9]]])
            hull() for(p=pair) along_x(19,0,-p[0]) cylinder(d=p[1],h=18);
    }
}

module knee_pins() {
    color("#67768a") {
        // Upper pivot: 2.5 mm stand-off behind the rod, 0.5 mm washer under head.
        along_x(rod_top+rod_t,0,0) cylinder(d=6,h=2.5);
        for(p=[[rod_top,0],[rod_base,-rod_l]]) {
            along_x(p[0]-0.5,0,p[1]) cylinder(d=7,h=0.5);
            along_x(p[0]-2.2,0,p[1]) cylinder(d=5.7,h=1.7);
        }
        along_x(19.5,0,-rod_l) cylinder(d=7,h=0.5);
    }
}

module axle() {
    color("#67768a") {
        along_x(21.3,0,0) cylinder(d=5.7,h=1.7);
        along_x(23,0,0) cylinder(d=3,h=22);
        along_x(40,0,0) cylinder(d=7,h=0.5);
        along_x(40.5,0,0) cylinder(d=6.35,h=4,$fn=6);
    }
}

module leg(a,i) {
    translate([yaw_x,yaw_y,roll_h]) rotate([0,0,a[0]])
    translate([-yaw_x,-yaw_y,0]) {
        if(!group || group==i) {
            color(frame) carrier();
            color("#92b6cb") roll_cover();
            if(show_motors) translate([0,0,-roll_h]) roll_mount() motor("#29b6a6",-a[1]);
            if(show_hardware) {
                translate([yaw_x,yaw_y,deck]) rotate(45) rotate([180,0,0]) flange_heads();
                roll_back_mount() case_heads();
                translate([0,0,-roll_h]) roll_mount() case_heads(drive_row);
                roll_fasteners() cover_bolt();
            }
        }
        translate([roll_x,0,0]) rotate([0,-a[1],0]) translate([-roll_x,0,0]) {
            if(!group || group==i+1) {
                color(link) elbow();
                color("#92b6cb") pitch_cover();
                if(show_motors) translate([0,0,-roll_h]) pitch_mount() motor("#597dde",-a[2]);
                if(show_hardware) {
                    translate([0,0,-roll_h]) roll_mount() translate([0,0,horn_z]) flange_heads();
                    pitch_back_mount() case_heads();
                    translate([0,0,-roll_h]) pitch_mount() case_heads(drive_row);
                    pitch_fasteners() cover_bolt();
                }
            }
            if(show_legs) translate([0,0,-roll_h]) rotate([-a[2],0,0]) {
                if(!group || group==i+2) {
                    color(frame) thigh_plate();
                    if(show_motors) knee_mount() motor(drive,45-a[3]);
                    if(show_hardware) {
                        pitch_mount() translate([0,0,horn_z]) flange_heads();
                        along_x(hip_plate,0,-motor_drop) rotate(-90) case_heads();
                        translate([0,0,-thigh_l]) axle();
                    }
                }
                if(!group || group==i+3)
                    translate([0,0,-motor_drop]) rotate([a[3],0,0])
                    translate([0,-pin,pin]) rotate([-a[3],0,0]) {
                        color(drive) rod();
                        if(show_hardware) knee_pins();
                    }
                if(!group || group==i+4)
                    translate([0,0,-thigh_l]) rotate([a[3],0,0]) color(frame) shin();
            }
        }
    }
}

module assembly() {
    if(!group || group==1) {
        if(show_motors) for(s=[-1,1])
            scale([s,1,1]) yaw_mount() motor(drive,45-(s==1 ? left[0] : right[0]));
        if(show_hardware) for(s=[-1,1])
            translate([s*yaw_x,yaw_y,roll_h+deck+horn_z+case_t]) rotate(180) case_heads();
        translate([0,yaw_y,roll_h+deck+horn_z+case_t]) rotate(180) color(frame) bridge();
    }
    leg(left,2);
    mirror([1,0,0]) leg(right,7);
}

if(piece=="assembly") translate([0,0,pitch_z]) assembly();
else scale([mirror_part ? -1 : 1,1,1]) {
    if(piece=="bridge") bridge();
    if(piece=="carrier") translate([0,0,deck]) rotate([180,0,0]) carrier();
    if(piece=="roll_cover") translate([0,0,-roll_face]) rotate([90,0,0]) roll_cover();
    if(piece=="elbow") translate([0,0,mount_t-pitch_back]) rotate([0,-90,0]) elbow();
    if(piece=="pitch_cover") translate([0,0,-pitch_face]) rotate([0,-90,0]) pitch_cover();
    if(piece=="thigh") translate([0,0,hip_plate+flange_t]) rotate([0,90,0]) thigh_plate();
    if(piece=="rod") translate([0,0,3.7]) rotate([90,0,0]) rod();
    if(piece=="shin") translate([0,0,-20]) rotate([0,-90,0]) shin();
    if(piece=="gauges") gauges();
}
