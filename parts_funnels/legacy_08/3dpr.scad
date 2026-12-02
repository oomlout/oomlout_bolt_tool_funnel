$fn=96;
difference() {
 union() { cylinder(h=45, r=22.5); translate([0,0,45]) cylinder(h=30, r1=22.5, r2=77.5); }
 translate([0,0,-0.1]) cylinder(h=45.2, r=21.5);
 translate([0,0,44.9]) cylinder(h=30.2, r1=21.5, r2=76.5);
}
