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
module faces() {
    for(s=[-1,1]) translate([s*(seat+ear),0,0]) rotate([0,90*s,0]) children();
}
module horn_bores() {
    faces() translate([0,0,-ear-1]) {
        cylinder(d=8,h=ear+2);
        horn_pattern() cylinder(d=3.4,h=ear+2);
    }
}
module horn_bolts() {
    faces() horn_pattern() fastener(3,6,5.7,1.7);
}
module thigh_shell(k) {
    rows=[[-34,0,0,30.5,32],[-54,1,0,30,31],[-80,3,0,28,28],
          [k.z+39,k.x,0,27,26],[k.z+25,k.x,0,25,23]];
    difference() {
        union() {
            difference() {
                skin(rows);
                skin(concat([[-33,0,0,30.5,32]],rows,[[k.z+24,k.x,0,25,23]]),wall);
            }
            cheeks(46);
            translate(k) for(s=[-1,1]) scale([s,1,1]) hull() {
                box([16.2,-14,25],[20,14,42]);
                box([22,-6,32],[25.8,6,39]);
            }
        }
        horn_bores();
        translate(k) {
            // Relief for the drive label and recessed access to the case screws.
            box([15,-7.5,24],[17.5,7.5,36]);
            rotate([90,0,0]) pitch_pattern() {
                translate([0,0,-5]) cylinder(d=2.4,h=6);
                cylinder(d=5.4,h=14);
            }
        }
    }
}
module calf_shell(sole) {
    x=9.5*650/684;
    rows=[[-28,1,0,25,23],[-43,2,1,24,23],[-65,4,2,21,21],
          [-97,6,1,17,17],[sole+24,x,0,14,15],[sole+17,x,0,14,15]];
    difference() {
        skin(concat(rows,[[sole+12,x,-2,14,17],[sole+8,x,-5,14,20],
                          [sole+3,x,-6,14,21],[sole,x,-6,13,20]]));
        skin(concat([[-27,1,0,25,23]],rows,[[sole+4,x,-4,11,16]]),wall);
    }
}
// The front shield turns with the shin. Keep the rear open for flexion.
module knee_cap() {
    // Wrap around the case corners, stopping short of the horn screw heads.
    module profile(inset) {
        for(s=[-1,1]) translate([s*17,-14,0]) cylinder(r=6.5-inset,h=0.1);
        scale([23.5-inset,23-inset,1]) cylinder(r=1,h=0.1);
    }
    module hood(inset) {
        hull() {
            translate([0,0,22+inset/2]) profile(inset);
            translate([0,0,-17]) profile(inset);
        }
        hull() {
            translate([0,0,-17]) profile(inset);
            translate([1,0,-28]) scale([25-inset,23-inset,1]) cylinder(r=1,h=0.1);
        }
    }
    intersection() {
        difference() {
            hood(0);
            hood(wall);
        }
        box([-28,-30,-29],[28,-8.8,24]);
    }
}
module shin_shell(sole) {
    difference() {
        union() {
            calf_shell(sole);
            knee_cap();
            for(s=[-1,1]) scale([s,1,1]) hull() {
                box([seat,-10,0],[seat+ear,6,4]);
                box([seat,-10,18],[seat+ear,-2,22]);
            }
            // Clip the roots to the tapered outer profile.
            intersection() {
                cheeks(40);
                skin([[12,0,0,27,30],[-28,1,0,25,23],[-43,2,1,24,23]]);
            }
        }
        horn_bores();
    }
}
