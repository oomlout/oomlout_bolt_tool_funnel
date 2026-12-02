$fn=96;
difference() {
 union() { cylinder(h=20, r=42.5); translate([0,0,20]) cylinder(h=30, r1=42.5, r2=72.5); }
 translate([0,0,-0.1]) cylinder(h=20.2, r=40.5);
 translate([0,0,19.9]) cylinder(h=30.2, r1=40.5, r2=70.5);
}
