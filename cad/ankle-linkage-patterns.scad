// Kinematic concepts only: front=-Y; dimensions mm. No printable joint design.
// Knee input rotates shin; thigh anchor is fixed in this comparison.
use <leg-shells.scad>
$fn=48;
pattern=0; // 0 parallel, 1 shorter foot rocker, 2 longer foot rocker
knee=30;
layout=true;
L=128; // knee to ankle: sole remains at -152 in neutral
r=12;
function add(a,b)=[a[0]+b[0],a[1]+b[1]];
function sub(a,b)=[a[0]-b[0],a[1]-b[1]];
function mul(a,s)=[a[0]*s,a[1]*s];
function dot(a,b)=a[0]*b[0]+a[1]*b[1];
function pin(a,b,ra,rb)=let(v=sub(b,a),d=norm(v),u=mul(v,1/d),x=(ra*ra-rb*rb+d*d)/(2*d),h=sqrt(max(0,ra*ra-x*x))) add(add(a,mul(u,x)),mul([-u[1],u[0]],h));
module rod(a,b,x,w=3) { color("orange") hull() for(p=[a,b]) translate([x,p[0],p[1]]) rotate([0,90,0]) cylinder(d=w,h=3,center=true); }
module concept(p,q) {
    rocker=[12,11,15][p];
    A=[-r,0]; B=[L*sin(q),-L*cos(q)];
    link=sqrt(L*L+pow(rocker-r,2));
    C=pin(B,A,rocker,link);
    angle=atan2(C[1]-B[1],-(C[0]-B[0]));
    echo(pattern=p,knee=q,foot_pitch=angle,closure=norm(sub(C,A))-link);
    color("silver") rod([0,0],B,4,8);
    rod([0,0],A,22); rod(A,C,22); rod(B,C,22);
    color("steelblue") translate([0,B[0],B[1]]) rotate([-angle,0,0]) translate([0,0,128])
        intersection() { calf_shell(-152); translate([-40,-45,-152]) cube([80,90,24]); }
    for(v=[[0,0],A,B,C]) color("red") translate([22,v[0],v[1]]) rotate([0,90,0]) cylinder(d=5,h=5,center=true);
}
if(layout) for(p=[0:2],j=[0:2]) translate([p*75,j*85,0]) concept(p,[0,20,40][j]);
else concept(pattern,knee);
