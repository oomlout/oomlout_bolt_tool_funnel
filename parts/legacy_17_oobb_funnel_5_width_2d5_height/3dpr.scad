$fn=48;
module slab(w,d,r,h) { linear_extrude(h) offset(r=r) square([w-2*r,d-2*r],center=true); }
module transition(w,d,r,f,h) { hull() { slab(w,d,r,0.1); translate([0,0,h-0.1]) slab(w+2*f,d+2*f,r+f,0.1); } }
difference() {
 union() { slab(70,32.5,3,25+0.1); translate([0,0,25]) transition(70,32.5,3,30.0,25); }
 translate([0,0,-0.1]) slab(68,30.5,2,25.2);
 translate([0,0,24.9]) transition(68,30.5,2,30.0,25.2);
}
