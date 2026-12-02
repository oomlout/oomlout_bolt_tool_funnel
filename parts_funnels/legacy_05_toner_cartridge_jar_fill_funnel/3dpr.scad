$fn=96;
difference() {
 union() { cylinder(h=20, r=37.5); translate([0,0,20]) cylinder(h=75, r1=37.5, r2=110.0); }
 translate([0,0,-0.1]) cylinder(h=20.2, r=35.5);
 translate([0,0,19.9]) cylinder(h=75.2, r1=35.5, r2=108.0);
}
