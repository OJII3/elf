// 650 mm, layout A. Origin on the pelvis midline at the hip pitch height.
use <hip-layouts.scad>
use <roll-pitch-mount.scad>
use <pelvis.scad>
use <leg-shells.scad>
use <pelvis-shell.scad>
print_part = ""; // ["",thigh,shin,waist-front,waist-back]
show_waist = true;
right_side = false;
$fn = 48;
// External rotation, abduction, hip flexion, knee flexion (degrees).
left = [0,0,0,0];
right = [0,0,0,0];
pair = true;
view = "mechanism"; // [mechanism,reference,overlay]
group = 0; // [0:all,1:torso,2:carrier,3:crosspiece,4:thigh,5:shin]
unit = 650/684;
hip_x = 36*unit;
yaw_x = yaw_location().x;
mount = "original"; // [original,intersecting]
assert(mount=="original" || mount=="intersecting");
intersecting = mount=="intersecting";
roll_z = intersecting ? 0 : 32;
roll_y = intersecting ? 33.5 : 0;
// Keep the two rear walls apart during simultaneous external rotation.
yaw_y = intersecting ? 10 : yaw_location().y;
thigh_length = 135*unit;
floor_z = -295*unit;
knee_center = [4.5*unit,0,-thigh_length];

module crossed_carrier() {
    color("#bdcfdb") {
        hull() {
            box([-13,-19,37],[13,19,40]);
            translate([yaw_x-hip_x,yaw_y-roll_y,37]) cylinder(d=21.5,h=3);
        }
        for(s=[-1,1]) scale([1,s,1]) box([-13,16.01,20],[13,19,37]);
    }
    rotate([90,0,0]) servo("#0c9c94");
}

// The long end points forward, clear of the rear Roll fork throughout flexion.
module crossed_yoke() {
    color("#83b2c6") {
        translate([0,roll_y,0]) fork(false,20);
        box([-10,-30,-20],[10,roll_y+22.2,-17]);
        box([-18.5,-33,-17],[18.5,-14,-12.38]);
        for(s=[-1,1]) scale([s,1,1])
            box([16.01,-34,-14],[18.5,-14,12]);
    }
    rotate([0,90,0]) rotate(180) servo("#4572cf");
}

module direct_thigh() {
    color("#ffdfca") thigh_shell(knee_center);
    horn_bolts();
    translate(knee_center) rotate([90,0,0]) pitch_fasteners();
    translate(knee_center) rotate([0,90,0]) rotate(90) servo("#db8837");
}

module shin() {
    color("#ffdfca") shin_shell(floor_z+thigh_length);
    horn_bolts();
}

// [SVG height, lateral center, half width, half depth]. Rounded joint ends
// are a posing assumption, not additional views from the turnaround.
module outline(sections) {
    for(i=[1:len(sections)-1]) hull() for(j=[i-1,i]) {
        p = sections[j];
        translate([(p[1]-36)*unit,0,(443-p[0])*unit])
            scale([p[2]*unit,p[3]*unit,0.15]) sphere(r=1);
    }
}
module reference_pelvis() {
    color("#d9a58d",view=="overlay" ? 0.25 : 1)
    translate([hip_x,0,0]) outline([[330,0,40,36],[363,0,44.55,34],
        [398,0,58,40],[430,0,69,44],[454,0,69.66,36]]);
}
module reference_leg(lower) {
    color("#f1cfb9",view=="overlay" ? 0.3 : 1)
    if(lower) {
        outline([[578,40.5,21.5,23.5],[615,44,21,21],[655,47,18,18],
                 [708,49,15,15],[737.85,50,13,14]]);
        translate([14*unit,-7*unit,floor_z+7]) scale([13,17,7]) sphere(r=1);
    } else {
        outline([[443,36,33,34],[485,37,32,34],[535,40,27,29],[578,40.5,21.5,23.5]]);
        translate(knee_center) scale([21.5,23.5,22]*unit) sphere(r=1);
        scale([33,34,30]*unit) sphere(r=1);
    }
}

module leg_pose(a,reference) {
    yaw_origin = reference ? [0,0,0] : [yaw_x-hip_x,yaw_y,0];
    roll_origin = [0,0,reference ? 0 : roll_z];
    if(intersecting && !reference && (!group || group==1))
        translate(yaw_origin+[0,0,roll_z+59.2]) rotate([180,0,0]) servo("#9570b5");
    pivot(yaw_origin,[0,0,a[0]]) {
        if(!reference && (!group || group==2)) {
            if(intersecting) translate([0,roll_y,roll_z]) crossed_carrier();
            else translate(yaw_origin+[0,0,roll_z+yaw_height()]) carrier_assembly();
        }
        pivot(roll_origin,[0,-a[1],0]) {
            if(!reference && (!group || group==3)) {
                if(intersecting) crossed_yoke();
                else mounted_pitch();
            }
            rotate([-a[2],0,0]) {
                if(!group || group==4) {
                    if(reference) reference_leg(false); else direct_thigh();
                }
                pivot(knee_center,[a[3],0,0]) if(!group || group==5) {
                    if(reference) reference_leg(true); else translate(knee_center) shin();
                }
            }
        }
    }
}
module assembly() {
if(view!="mechanism" && (!group || group==1)) reference_pelvis();
if(!intersecting && view!="reference" && (!group || group==1))
    intersection() {
        union() {
            translate([0,0,roll_z+yaw_height()]) frame_assembly(shell_tabs=show_waist);
            if(show_waist) color("#ffdfca") for(back=[false,true]) pelvis_shell(back);
        }
        if(!pair) box([0,-70,-40],[90,70,150]);
    }
for(s=pair ? [-1,1] : [1]) scale([s,1,1]) translate([hip_x,0,0]) {
    if(view!="reference") leg_pose(s==1 ? left : right,false);
    if(view!="mechanism") leg_pose(s==1 ? left : right,true);
}
}
if(print_part=="") assembly();
else if(print_part=="waist-front" || print_part=="waist-back")
    translate([0,0,shell_top()]) rotate([180,0,0]) pelvis_shell(print_part=="waist-back");
else scale([right_side ? -1 : 1,1,1]) {
    if(print_part=="thigh") translate([0,0,thigh_length+thigh_overhang()]) thigh_shell(knee_center);
    if(print_part=="shin") translate([0,0,-floor_z-thigh_length]) shin_shell(floor_z+thigh_length);
}
