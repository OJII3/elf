// Layout study in mm, not print parts. +X left, -Y forward, +Z up.
layout = "A"; // [A,B,C]
flex = 0;
spread = 0;
yaw = 0;
pair = true;
frames = true;
group = 0; // [0:all,1:pelvis,2:yaw carrier,3:crosspiece,4:thigh]
$fn = 48;
assert(layout=="A" || layout=="B" || layout=="C");
side = 27.8;
first_pitch = layout=="C";
upper = layout=="B" ? [0,36,0] : [0,0,32];
lower = first_pitch ? [12,0,0] : [0,0,0];
yaw_offset = [18-side,layout=="B" ? 0 : 9,0];
knee = first_pitch ? 26 : 43;
end_z = (first_pitch ? upper.z : 0) - 98.7;
roll = "#0c9c94";
pitch = "#4572cf";
torso = "#9570b5";
leg = "#db8837";

module box(a,b) { translate(a) cube(b-a); }
// Local Z: driven side. Y: long end. Both horn faces simplified to ±19.2.
module servo(c) {
    color("#324153") box([-12.365,-10.115,-16],[12.365,35.115,16]);
    color(c) for(s=[-1,1]) scale([1,1,s]) translate([0,0,16]) cylinder(d=20,h=3.2);
    color(c) box([-12.38,25,-16.01],[12.38,28,16.01]);
}
module axis_frame(x_axis) {
    if(x_axis) rotate([0,0,-90]) children(); else children();
}
// Fork plates on both horn faces, joining the crosspiece below the shaft.
module fork(x_axis,drop) {
    axis_frame(x_axis) for(s=[-1,1]) scale([1,s,1]) hull() {
        translate([0,19.2,0]) rotate([-90,0,0]) cylinder(d=21,h=3);
        box([-10,19.2,-drop],[10,22.2,1-drop]);
    }
}
module carrier() {
    translate(upper) {
        if(frames) color("#becdd9") {
            hull() {
                translate(yaw_offset+[0,0,37]) cylinder(d=21,h=3);
                axis_frame(first_pitch) box([-13,-19,37],[13,19,40]);
            }
            axis_frame(first_pitch) for(s=[-1,1]) scale([1,s,1])
                box([-13,16.01,20],[13,19,37]);
        }
        axis_frame(first_pitch) rotate([90,0,0]) servo(first_pitch ? pitch : roll);
    }
}
module crosspiece() {
    if(frames) color("#83b2c6") {
        translate(upper) fork(first_pitch,layout=="B" ? 19 : 19.6);
        if(layout=="B") {
            box([-10,-9,-19],[10,58.2,-16]);
            box([-10,-9,-16],[10,10,-10.115]);
        }
        if(layout=="A") box([-18.5,-22.2,12.38],[18.5,26,15.4]);
        if(layout=="C") box([-22.2,-18.5,12.38],[22.2,18.5,15.4]);
        for(s=[-1,1]) {
            if(layout=="A") scale([s,1,1]) difference() {
                box([16.01,5,-13],[18.5,26,13]);
                rotate([0,90,0]) cylinder(d=22,h=20);
            }
            if(layout=="B") scale([s,1,1]) {
                box([9,-13,-15],[18.5,9,-11]);
                difference() {
                    box([16.01,-14,-12],[18.5,12,26]);
                    rotate([0,90,0]) cylinder(d=22,h=20);
                }
            }
            if(layout=="C") scale([1,s,1]) box([-22,16.01,-11],[-4,18.5,13]);
        }
    }
    translate(lower) if(first_pitch) rotate([90,0,0]) rotate(90) servo(roll);
    else rotate([0,90,0]) rotate(layout=="B" ? 90 : 0) servo(pitch);
}
module thigh() {
    if(frames) color("#e2b579") {
        translate(lower) fork(!first_pitch,knee+22);
        for(s=[-1,1]) scale([s,1,1]) {
            box([16.01,-10,-knee-32],[19.2,10,-knee-12]);
            if(first_pitch) box([16.01,-21,-knee-22],[19.2,21,-knee-12]);
            hull() {
                box([16.01,-8,-knee-36],[19.2,8,-knee-30]);
                box([11,-6,end_z-2],[14,6,end_z+2]);
            }
        }
        if(first_pitch) for(s=[-1,1]) scale([1,s,1]) {
            box([-18,19.2,-knee-22],[15,22.2,-knee+5]);
        }
    }
    translate([0,0,-knee]) rotate([0,90,0]) rotate(-90) servo(leg);
    color(leg) translate([-14,0,end_z]) rotate([0,90,0]) cylinder(d=8,h=28);
}
module pivot(p,a) { translate(p) rotate(a) translate(-p) children(); }
module hip() {
    if(!group || group==1) translate(upper+yaw_offset+[0,0,59.2]) rotate([180,0,0]) servo(torso);
    pivot(upper+yaw_offset,[0,0,yaw]) {
        if(!group || group==2) carrier();
        pivot(upper,first_pitch ? [-flex,0,0] : [0,-spread,0]) {
            if(!group || group==3) crosspiece();
            pivot(lower,first_pitch ? [0,-spread,0] : [-flex,0,0])
                if(!group || group==4) thigh();
        }
    }
}
for(s=pair ? [-1,1] : [1]) scale([s,1,1]) translate([side,0,0]) hip();
