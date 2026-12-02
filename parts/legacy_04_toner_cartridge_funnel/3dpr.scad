$fn=96;
difference() {
 union() { cylinder(h=20, r=25.0); translate([0,0,20]) cylinder(h=75, r1=25.0, r2=112.5); }
 translate([0,0,-0.1]) cylinder(h=20.2, r=23.0);
 translate([0,0,19.9]) cylinder(h=75.2, r1=23.0, r2=110.5);
}
