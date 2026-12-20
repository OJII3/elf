// Hip Pitch at Z=0. Both halves share the two rows of pelvis through-bolts.
use <hip-layouts.scad>
use <pelvis.scad>
$fn=64;
function shell_top() = 32+yaw_height()+38.2+3;

// Interpolate waist, hip and hem along each meridian. Keep the front above
// the thigh sweep; the rear continues down behind the Pitch case.
function shell_point(a,t,back,d) = let(
    s=sin(a), c=cos(a), u=abs(s),
    hem=back ? 37-76*c^3+19*c^28 : 37-26*c^16,
    z=shell_top()*(1-t)+hem*t,
    h=min(1,(shell_top()-z)/100), swell=h*h*(3-2*h),
    lower=max(0,(23-z)/48),
    rx=56+19*swell-4*lower^2-d,
    tuck=min(1,max(0,(83-z)/60)),
    under=max(0,(-z-11)/16),
    ry=(back ? 36+23*swell-5*lower^2-10*under^2 : 43-11*tuck^2*(3-2*tuck))-d,
    cleft=back ? (6+9*lower)*swell*c^40 : 0)
    [rx*s*(1+0.27*c*c),(back ? 1 : -1)*(0.2+ry*c*(1+0.36*s*s)-cleft),z];

module pelvis_skin(back) {
    n=64;
    m=32;
    stride=2*(n+1);
    points=[for(i=[0:m],j=[0:stride-1]) let(inner=j>n,k=inner ? stride-1-j : j)
        shell_point(180*k/n-90,i/m,back,inner ? 2.4 : 0)];
    sides=[for(i=[0:m-1],j=[0:stride-1]) let(a=i*stride+j,b=i*stride+(j+1)%stride)
        each [[a,a+stride,b],[b,a+stride,b+stride]]];
    ends=[for(i=[0,m],j=[0:n-1]) let(a=i*stride+j,b=i*stride+stride-1-j)
        each (i==0 ? [[a,a+1,b],[a+1,b-1,b]] : [[b,a+1,a],[b,b-1,a+1]])];
    faces=concat(sides,ends);
    polyhedron(points,back ? faces : [for(f=faces) [f[2],f[1],f[0]]],convexity=8);
}
module pelvis_shell(back) {
    y=back ? 6 : -24;
    z=shell_top()-3;
    difference() {
        union() {
            pelvis_skin(back);
            if(back) translate([0,0,32+yaw_height()]) rear_shell_axis() bore(12,44,52);
            translate([0,0,32+yaw_height()]) waist_side_axes(back) bore(10,51,61);
            box([-12,back ? 1 : -42,z],[12,back ? 35 : -19,z+3]);
        }
        if(back) translate([0,0,32+yaw_height()]) rear_shell_axis() {
            bore(3.4,43,50);
            bore(6.6,49,60);
        }
        translate([0,0,32+yaw_height()]) waist_side_axes(back) {
            bore(3.4,50,57);
            bore(6.6,56,64);
        }
        for(x=[-6.5,6.5]) translate([x,y,z-1]) cylinder(d=3.4,h=5);
    }
}
