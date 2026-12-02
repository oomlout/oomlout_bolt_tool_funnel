$fn=96;
difference() {
 union() { cylinder(h=20, r=15.0); translate([0,0,20]) cylinder(h=50, r1=15.0, r2=85.0); }
 translate([0,0,-0.1]) cylinder(h=20.2, r=14.0);
 translate([0,0,19.9]) cylinder(h=50.2, r1=14.0, r2=84.0);
}
