$fn=96;
difference() {
 union() { cylinder(h=15, r=7.5); translate([0,0,15]) cylinder(h=20, r1=7.5, r2=27.5); }
 translate([0,0,-0.1]) cylinder(h=15.2, r=5.5);
 translate([0,0,14.9]) cylinder(h=20.2, r1=5.5, r2=25.5);
}
