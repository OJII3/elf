// Packaging studies in current leg; front=-Y. Existing sole outline unchanged.
use <leg-shells.scad>
use <direct-knee.scad>
$fn=32;
variant=0; // 0 low external, 1 high internal, 2 high rear
bend=0;
show_thigh=true;
sole=-160*650/684;
h=[18,32,32][variant];
ax=sole+h;
link_x=[18,7,0][variant];
link_y=[-8,-8,8][variant];
module pin(z) { translate([4,0,z]) rotate([0,90,0]) cylinder(d=3.4,h=38,center=true); }
module beam(a,b,w=4) { hull() for(p=[a,b]) translate(p) sphere(d=w); }
module upper() { difference() { shin_shell(sole); translate([-60,-60,ax-50]) cube([120,120,50]); pin(ax); } }
module foot() { difference() { intersection() { shin_shell(sole); translate([-60,-60,sole-1]) cube([120,120,h-2]); } pin(ax); } }
// Knee case and actual thigh stay in original geometry.
if(show_thigh) translate([-4.5*650/684,0,135*650/684]) direct_thigh();
rotate([bend,0,0]) {
 color("#efcfbb") upper();
 color("#82b4d0") translate([0,0,ax]) rotate([-bend,0,0]) translate([0,0,-ax]) foot();
 // Bearing cheeks rise from existing foot, without enlarging its silhouette.
 color("#82b4d0") for(x=[-5,13]) difference() {
  hull() { translate([x,0,ax]) rotate([0,90,0]) cylinder(d=10,h=3); translate([x,-5,sole+3]) cube([3,10,3]); }
  pin(ax);
 }
 // Parallel link: thigh-fixed anchor and foot rocker both 8 mm forward.
 // In shin coordinates rotate the fixed upper anchor by -bend.
 A=[link_x,link_y*cos(bend),-link_y*sin(bend)];
 C=[link_x,link_y*cos(bend),ax-link_y*sin(bend)];
 color("orange") {
  beam(A,C);
  beam([4,0,ax],C);
 }
}
// Fixed upper pickup is tied to thigh, not shin.
color("orange") beam([link_x,link_y,0],[20,0,8]);
