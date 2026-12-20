// Coordinates relative to each proximal joint. Front is -Y.
use <roll-pitch-mount.scad>
use <hip-layouts.scad>
$fn=48;
wall=2.4;
ear=4.2;
seat=19.4;

// Sections: height, lateral centre, front/back centre, radii.
module skin(rows,inset=0) {
    for(i=[1:len(rows)-1]) hull() for(j=[i-1,i]) {
        p=rows[j];
        translate([p[1],p[2],p[0]]) scale([p[3]-inset,p[4]-inset,1]) cylinder(r=1,h=0.1);
    }
}
module cheeks(depth) {
    for(s=[-1,1]) scale([s,1,1]) {
        hull() {
            translate([seat,0,0]) rotate([0,90,0]) cylinder(d=22,h=ear);
            box([seat,-10,-depth],[seat+ear,10,-depth+2]);
        }
        hull() {
            box([seat,-8,-14],[seat+ear,8,-12]);
            box([seat,-8,-depth],[28,8,-depth+2]);
        }
    }
}
module leg_horn_face(s) {
    translate([s*seat,0,0]) rotate([0,90*s,0]) children();
}
module horn_bores() {
    for(s=[-1,1]) leg_horn_face(s) horn_mount_bores();
}
module horn_bolts() {
    // The idle side has a 1.35 mm shim allowance, versus 0.2 mm on drive.
    for(s=[-1,1]) leg_horn_face(s) horn_pattern()
        translate([0,0,horn_seat_depth()]) fastener(3,s>0 ? 5 : 6,5.7,1.7);
}
module thigh_shell(k) {
    rows=[[-34,0,0,30.5,32],[-54,1,0,30,31],[-80,3,0,28,28],
          [k.z+39,k.x,0,27,26],[k.z+29,k.x,0,25.6,23.8],
          [k.z+22,k.x,0,24,22.7],[k.z+17.5,k.x,0,22.7,22.2]];
    difference() {
        union() {
            difference() {
                skin(rows);
                skin(concat([[-33,0,0,30.5,32]],rows,[[k.z+16,k.x,0,22.7,22.2]]),wall);
            }
            cheeks(46);
            // Tie both edges of each cheek to the knee seat without narrowing the case passage.
            intersection() {
                skin(rows,0.6);
                for(s=[-1,1], front=[-1,1]) scale([s,front,1]) hull() {
                    box([21,7,-42],[31,7+wall,-35]);
                    translate([s*k.x,0,k.z]) box([18,11.5,38],[28,11.5+wall,42]);
                }
            }
            // Pitch stop tongues grow directly from both horn support plates.
            // Keep the shell skin out of the impact load path.
            for(s=[-1,1]) scale([s,1,1])
                stop_sector(176,184,9,21.3,20.4,seat+ear);
            translate(k) thigh_lip();
            translate(k) for(s=[-1,1]) scale([s,1,1]) hull() {
                box([16.2,-14,25],[20,14,42]);
                box([22,-6,32],[25.8,6,39]);
            }
        }
        horn_bores();
        translate(k) {
            box([-16.2,-12.6,16],[16.2,12.6,36]);
            // Relief for the drive label and recessed access to the case screws.
            box([15,-7.5,24],[17.5,7.5,36]);
            rotate([90,0,0]) pitch_pattern() case_screw_bore();
        }
    }
}
module calf_shell(sole) {
    x=4; // Sole centre relative to the knee axis, mm outboard.
    rows=[[-28,1,0,25,23],[-43,2,1,24,23],[-65,3,2,21,21],
          [-97,3.7,1,17,17],[sole+24,x,0,14,15],[sole+17,x,0,14,15]];
    difference() {
        skin(concat(rows,[[sole+12,x,-2,14,17],[sole+8,x,-5,14,20],
                          [sole+3,x,-6,14,21],[sole,x,-6,13,20]]));
        skin(concat([[-27,1,0,25,23]],rows,[[sole+4,x,-4,11,16]]),wall);
    }
}
// Tangents at the front and at the horn plate run along X and Y respectively.
function shin_section(u,d,r) = let(t=abs(u), v=1-t)
    [sign(u)*(3*v*v*t*(19.5-d)+t*t*(3*v+t)*(seat+ear-d)),
     (1-t^3)*(r-d)+t*t*t*8.5];

// Blend the knee into the elliptical leg shell.
module front_blend(radius,angle,height,offset,rx,ry) {
    thigh_width=18.8;
    shin=height<0;
    rise=shin ? 17 : 0;
    arc_steps=ceil((abs(angle)+rise)/3);
    rim_steps=shin ? 6 : 0;
    n=shin ? 48 : 24;
    steps=16;
    stride=2*(n+1);
    // Roll the outer and inner surfaces towards each other at the U-shaped rim.
    points=[for(i=[-arc_steps-rim_steps:steps],j=[0:stride-1]) let(
        t=max(0,i/steps), w=t*t*(3-2*t), inside=j>n,
        u=2*(inside ? stride-1-j : j)/n-1,
        roll=max(0,-i-arc_steps)*14,
        d=wall/2*(1+(inside ? 1 : -1)*cos(roll)),
        p=shin ? shin_section(u,d,radius) : [thigh_width*u,radius-3*u*u-d],
        edge=angle-rise*(p.x/(seat+ear-d))^2,
        phi=-edge*max(-1,i/arc_steps)-atan2(wall/2*sin(roll),p.y),
        side=shin ? abs(u)^6 : 0,
        x=shin ? (rx-d)*sin(80*u) : thigh_width*u,
        y=(ry-d)*sqrt(1-(x/(rx-d))^2))
        i<0 ? [p.x,-p.y*(cos(phi)*(1-side)+side),-p.y*sin(phi)+side*4*min(1,-i/arc_steps)] :
        [p.x*(1-w)+(x+offset)*w,-p.y*(1-w)-y*w,height*t]];
    last=steps+arc_steps+rim_steps;
    sides=[for(i=[0:last-1],j=[0:stride-1]) let(
        a=i*stride+j,b=i*stride+(j+1)%stride)
        each [[a,a+stride,b],[b,a+stride,b+stride]]];
    rim=[for(j=[0:n-1]) let(k=stride-1-j) each [[j,j+1,k],[j+1,k-1,k]]];
    faces=concat(sides,rim,[[for(j=[stride-1:-1:0]) last*stride+j]]);
    polyhedron(points,height>0 ? faces : [for(f=faces) [for(j=[len(f)-1:-1:0]) f[j]]],convexity=6);
}
lip_radius=22;
lip_angle=83;
function thigh_overhang() = lip_radius*sin(lip_angle);
module thigh_lip() {
    for(s=[-1,1]) scale([s,1,1])
        stop_sector(210,230,11.8,14,18,21.2);
    front_blend(lip_radius,lip_angle,19,0,23,22.3);
    for(s=[-1,1]) scale([s,1,1]) difference() {
        hull() {
            translate([16.5,0,0]) rotate([0,90,0]) cylinder(r=14,h=2.2);
            box([16.5,-18,0],[18.7,12,2]);
            box([16.5,-14,24],[18.7,12,26]);
        }
        translate([16,0,0]) rotate([0,90,0]) cylinder(r=11.5,h=4);
    }
}
module shin_lip() {
    front_blend(25.8,-9,-29,1,25,23);
}
module shin_shell(sole) {
    difference() {
        union() {
            calf_shell(sole);
            shin_lip();
            for(s=[-1,1]) scale([s,1,1]) hull() {
                translate([seat,0,0]) rotate([0,90,0]) {
                    for(a=[0:15:90]) translate([0,0,1.5*(1-cos(a))])
                        cylinder(r=14.5+1.5*sin(a),h=ear-3*(1-cos(a)));
                }
                translate([seat,-8,-26]) rotate([0,90,0]) cylinder(r=3,h=1.6);
            }
            // Clip the roots to the tapered outer profile.
            intersection() {
                cheeks(40);
                skin([[12,0,0,27,30],[-28,1,0,25,23],[-43,2,1,24,23]]);
            }
        }
        // Slide the shin on at 40° flexion through the two open entry slots.
        for(s=[-1,1]) scale([s,1,1]) {
            stop_sector(115,235,11.4,14.5,19,21.6);
            box([19,-3,12],[21.6,4.2,20]);
        }
        horn_bores();
    }
}
