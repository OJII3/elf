// Dimensions in mm. Front = -Y. Angles [yaw out, roll out, pitch forward, knee flexion].
right = [0, 0, 0, 0];
left = [0, 0, 0, 0];
height = 500; // [450:5:500]
show_frame = true;
show_legs = true;
// 0 = assembly, 1 = torso, 2..5 = left chain, 6..9 = right chain
part = 0;

$fn = 48;
// Assets: SVG floor y=738, head y=54, hip guide y=443, knee y=578.
scale_mm = height / 684;
pitch_z = 295 * scale_mm;
thigh = 135 * scale_mm;
shin = 160 * scale_mm;
hip_x = 36 * scale_mm;
knee_offset = (40.5 - 36) * scale_mm;
ankle_offset = (50 - 40.5) * scale_mm;
yaw_x = 17;
yaw_y = -4;
roll_x = 22.5;
roll_above_pitch = 36;
yaw_above_roll = 66.5;
yaw_z = pitch_z + roll_above_pitch + yaw_above_roll;
frame = "#dde6ee";
link = "#8297ad";
case_color = "#263447";
metal = "#b3bdc7";
yaw_color = "#ed9942";
roll_color = "#29b6a6";
pitch_color = "#597dde";

module box(p, size) {
    translate(p) cube(size, center=true);
}

// STS3215-C001 drawing, pp. 6–7. Shaft along +Z, long end toward +Y.
// Origin is midway between shaft tips. Horn and housing details are schematic.
module servo(accent) {
    color(case_color) {
        box([0,12.5,-3.25], [24.73,45.23,25.5]);
        box([0,12.5,14.25], [24.73,45.23,3.5]);
    }
    color(accent) box([0,12.5,11], [24.73,45.23,3]);
    color(metal) cylinder(d=6,h=36.5,center=true);
    color(accent) translate([0,0,16]) difference() {
        cylinder(d=19.95,h=4.5);
        for(a=[0:90:270]) rotate(a) translate([7,0,-1]) cylinder(d=3,h=7);
        translate([0,0,-1]) cylinder(d=3.2,h=7);
    }
    color(metal) translate([0,0,-19]) cylinder(d=19.95,h=3);
}

// Approximate 3 mm bands indicate attachment zones, not manufacturing drawings.
module band() {
    color(frame) difference() {
        cube([31,14,38],center=true);
        cube([24.73,16,32],center=true);
    }
}

module torso() {
    translate([0,0,yaw_z]) {
        for(s=[-1,1]) {
            translate([s*yaw_x,yaw_y,0]) rotate([0,180,0]) servo(yaw_color);
            if(show_frame) translate([s*yaw_x,11,0]) band();
        }
        if(show_frame) color(frame) box([0,11,0],[5,14,38]);
    }
}

module roll_stage() {
    rotate([-90,0,0]) rotate([0,0,180]) servo(roll_color);
    if(show_frame) {
        // Clip the four corners to clear the opposite cradle during yaw.
        intersection() {
            translate([0,0,26]) rotate([90,0,0]) band();
            rotate(45) box([0,0,26],[44,44,16]);
        }
        color(frame) {
            box([0,0,35],[25,38,4]);
            box([0,0,39.75],[24,28,4.5]);
            hull() for(p=[[0,0,44],[yaw_x-roll_x,yaw_y,44]])
                translate(p) cylinder(d=24,h=4,center=true);
        }
    }
}

module pitch_stage() {
    reach = hip_x-roll_x;
    if(show_frame) color(link) {
        // Rear roll horn to outboard pitch horn; the front stays open for flexion.
        hull() {
            translate([0,22.5,0]) rotate([90,0,0]) cylinder(d=22,h=4,center=true);
            box([reach+23,22.5,-12],[4,4,10]);
        }
        box([reach+23,7,-12],[4,35,10]);
        hull() for(z=[-12,-roll_above_pitch])
            translate([reach+22.75,0,z]) rotate([0,90,0]) cylinder(d=21,h=4.5,center=true);
    }
}

module section(z,w,d,offset=0) {
    translate([0,offset,z]) scale([w/2,d/2,1]) cylinder(r=1,h=1,center=true);
}

module upper_leg() {
    rotate([0,90,0]) rotate([0,0,-90]) servo(pitch_color);
    if(show_frame) {
        translate([0,0,-27]) rotate([0,90,0]) rotate([0,0,-90]) band();
        color(frame) box([0,0,-36.75],[38,31,3.25]);
    }
    if(show_legs) color(frame) {
        hull() {
            section(-38,40,34);
            translate([knee_offset,0,0]) section(-thigh+18,30,27);
        }
        translate([knee_offset,0,0]) difference() {
            hull() {
                section(-thigh+19,30,27);
                translate([0,0,-thigh]) rotate([0,90,0]) cylinder(d=24,h=29,center=true);
            }
            translate([0,0,-thigh]) cube([19,40,31],center=true);
            translate([0,0,-thigh]) rotate([0,90,0]) cylinder(d=4.4,h=40,center=true);
        }
    }
}

module lower_leg() {
    if(show_legs) {
        color(link) rotate([0,90,0]) cylinder(d=4,h=32,center=true);
        color(link) rotate([0,90,0]) cylinder(d=22,h=18,center=true);
        color(frame) {
            hull() {
                section(-6,17,15);
                section(-25,17,17);
            }
            hull() {
                section(-20,17,16);
                translate([2,0,0]) section(-36,28,30);
                translate([ankle_offset,0,0]) section(-shin+14,20,20);
            }
        }
        color(link) translate([ankle_offset,0,0]) hull() {
            section(-shin+0.5,24,44,-9);
            section(-shin+8,24,44,-9);
            section(-shin+19,21,22);
        }
    }
}

module chain(angles, first) {
    translate([yaw_x,yaw_y,yaw_z]) rotate([0,0,angles[0]])
    translate([roll_x-yaw_x,-yaw_y,-yaw_above_roll]) {
        if(!part || part==first) roll_stage();
        rotate([0,-angles[1],0]) {
            if(!part || part==first+1) pitch_stage();
            translate([hip_x-roll_x,0,-roll_above_pitch]) rotate([-angles[2],0,0]) {
                if(!part || part==first+2) upper_leg();
                translate([knee_offset,0,-thigh]) rotate([angles[3],0,0])
                    if(!part || part==first+3) lower_leg();
            }
        }
    }
}

if(!part || part==1) torso();
chain(left,2);
mirror([1,0,0]) chain(right,6);
