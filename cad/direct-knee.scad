// 650 mm, layout A. Origin on the pelvis midline at the hip pitch height.
use <hip-layouts.scad>
$fn = 48;
// External rotation, abduction, hip flexion, knee flexion (degrees).
left = [0,0,0,0];
right = [0,0,0,0];
pair = true;
view = "mechanism"; // [mechanism,reference,overlay]
group = 0; // [0:all,1:torso,2:carrier,3:crosspiece,4:thigh,5:shin]
unit = 650/684;
hip_x = 36*unit;
yaw_x = 29;
mount = "compact"; // [original,compact,intersecting]
assert(mount=="original" || mount=="compact" || mount=="intersecting");
intersecting = mount=="intersecting";
roll_z = intersecting ? 0 : (mount=="compact" ? 29 : 32);
roll_y = intersecting ? 33.5 : 0;
yaw_y = intersecting ? 10 : 0;
thigh_length = 135*unit;
floor_z = -295*unit;
knee_center = [4.5*unit,0,-thigh_length];

module yaw_carrier() {
    color("#bdcfdb") {
        if(intersecting) hull() {
            box([-13,-19,37],[13,19,40]);
            translate([yaw_x-hip_x,yaw_y-roll_y,37]) cylinder(d=21.5,h=3);
        } else box([-16,-19,37],[13,19,40]);
        for(s=[-1,1]) scale([1,s,1]) box([-13,16.01,20],[13,19,37]);
    }
    rotate([90,0,0]) servo("#0c9c94");
}

// Keep the space under the Roll case free as the cradle swings out.
module compact_cradle() {
    color("#83b2c6") {
        translate([0,0,roll_z]) fork(false,roll_z-12.38);
        for(s=[-1,1]) {
            scale([1,s,1]) box([-18.5,19.2,12.38],[18.5,22.2,15.4]);
            scale([s,1,1]) difference() {
                union() {
                    box([16.01,-22.2,7],[18.5,22.2,15.4]);
                    box([16.01,5,-13],[18.5,26,13]);
                }
                rotate([0,90,0]) cylinder(d=22,h=20);
            }
        }
    }
    rotate([0,90,0]) servo("#4572cf");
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
    color("#e2b579") {
        fork(true,50);
        for(s=[-1,1]) {
            hull() {
                translate([s*20.7,0,-48]) cube([3,20,4],center=true);
                translate(knee_center+[s*17.51,0,39]) cube([3,24,4],center=true);
            }
            translate(knee_center+[s*17.51,0,27]) cube([3,24,22],center=true);
        }
        box([-20,-8,-60],[22,8,-55]);
    }
    translate(knee_center) rotate([0,90,0]) rotate(90) servo("#db8837");
}

module shin() {
    ankle = [9.5*unit,0,floor_z+thigh_length+13];
    color("#87afbe") {
        fork(true,39);
        box([-20,-9,-39],[20,9,-34]);
        for(s=[-1,1]) hull() {
            translate([s*20.7,0,-36]) cube([3,18,6],center=true);
            translate(ankle+[s*10,0,0]) cube([3,14,8],center=true);
        }
        translate(ankle) box([-12,-22,-13],[12,15,0]);
    }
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
    if(!reference && (!group || group==1))
        translate(yaw_origin+[0,0,roll_z+59.2]) rotate([180,0,0]) servo("#9570b5");
    pivot(yaw_origin,[0,0,a[0]]) {
        if(!reference && (!group || group==2)) translate([0,roll_y,roll_z]) yaw_carrier();
        pivot(roll_origin,[0,-a[1],0]) {
            if(!reference && (!group || group==3)) {
                if(intersecting) crossed_yoke();
                else if(mount=="compact") compact_cradle();
                else crosspiece();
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
if(view!="mechanism" && (!group || group==1)) reference_pelvis();
for(s=pair ? [-1,1] : [1]) scale([s,1,1]) translate([hip_x,0,0]) {
    if(view!="reference") leg_pose(s==1 ? left : right,false);
    if(view!="mechanism") leg_pose(s==1 ? left : right,true);
}
