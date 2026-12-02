$fn=96;
difference() {
 union() { cylinder(h=15, r=15); translate([0,0,15]) cylinder(h=30, r1=15, r2=45); }
 translate([0,0,-0.1]) cylinder(h=15.2, r=13.4);
 translate([0,0,14.9]) cylinder(h=30.2, r1=13.4, r2=43.4);
}
