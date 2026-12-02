$fn=96;
difference() {
 union() { cylinder(h=10, r=15.0); translate([0,0,10]) cylinder(h=30, r1=15.0, r2=55.0); }
 translate([0,0,-0.1]) cylinder(h=10.2, r=14.0);
 translate([0,0,9.9]) cylinder(h=30.2, r1=14.0, r2=54.0);
}
