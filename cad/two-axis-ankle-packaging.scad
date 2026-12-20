// STS3215 packaging in existing leg; no actuator scaling. mm, front=-Y.
use <leg-shells.scad>
use <direct-knee.scad>
use <hip-layouts.scad>
variant=0; // 0 low direct, 1 raised direct, 2 stacked shin actuators
part="all"; // all, shell, actuators, gimbal
pitch=0; roll=0;
$fn=32;
sole=-160*650/684;
P=[4,0,sole+[74,100,32,32,32][variant]];
gap=variant<2 ? 50 : 8;
R=P+[0,0,-gap];
module actuators() {
 if(variant<2) {
  translate(P) rotate([0,90,0]) servo("blue");
  translate(P) rotate([pitch,0,0]) translate([0,0,-gap]) rotate([90,0,0]) servo("green");
 } else if(variant==2) {
  // Long case dimensions point up the shin; separated by 5 mm in Z.
  for(z=[-48,-98]) translate([4,0,z]) rotate([0,90,0]) rotate([0,0,90]) servo("blue");
 } else if(variant==3) {
  for(x=[-37,45]) translate([x,0,-48]) rotate([0,90,0]) rotate([0,0,90]) servo("blue");
 } else {
  translate([2,0,-48]) rotate([0,90,0]) rotate([0,0,90]) servo("green");
 }
}
module shell() {
 translate([-4.5*650/684,0,135*650/684]) direct_thigh();
 shin_shell(sole);
}
module gimbal() {
 // Axis and load-path envelopes, not designed bearing seats.
 translate(P) rotate([0,90,0]) cylinder(d=5,h=26,center=true);
 translate(P) rotate([pitch,0,0]) {
  translate([0,0,-gap]) rotate([90,0,0]) cylinder(d=5,h=24,center=true);
  for(x=[-10,10]) translate([x,-2,-gap]) cube([3,4,gap]);
  translate([0,0,-gap]) rotate([0,roll,0]) translate([-10,-10,-4]) cube([20,20,4]);
 }
}
if(part=="all" || part=="shell") color("tan",0.25) shell();
if(part=="all" || part=="actuators") actuators();
if(part=="all" || part=="gimbal") color("orange") gimbal();

if(part=="moving-foot") translate(P) rotate([pitch,0,0]) translate([0,0,-gap]) rotate([0,roll,0]) translate(-R)
 intersection() { shin_shell(sole); translate([-60,-60,sole-1]) cube([120,120,25]); }
