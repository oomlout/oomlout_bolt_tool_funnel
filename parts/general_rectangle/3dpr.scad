$fn=48;
module slab(w,d,r,h) { linear_extrude(h) offset(r=r) square([w-2*r,d-2*r],center=true); }
module transition(w,d,r,f,h) { hull() { slab(w,d,r,0.1); translate([0,0,h-0.1]) slab(w+2*f,d+2*f,r+f,0.1); } }
difference() {
 union() { slab(40,30,3,15+0.1); translate([0,0,15]) transition(40,30,3,25,30); }
 translate([0,0,-0.1]) slab(36.8,26.8,1.4,15.2);
 translate([0,0,14.9]) transition(36.8,26.8,1.4,25,30.2);
}
