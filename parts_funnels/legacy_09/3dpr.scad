$fn=48;
module slab(w,d,r,h) { linear_extrude(h) offset(r=r) square([w-2*r,d-2*r],center=true); }
module transition(w,d,r,f,h) { hull() { slab(w,d,r,0.1); translate([0,0,h-0.1]) slab(w+2*f,d+2*f,r+f,0.1); } }
difference() {
 union() { slab(125,75,3,70+0.1); translate([0,0,70]) transition(125,75,3,50.0,50); }
 translate([0,0,-0.1]) slab(124.4,74.4,2.7,70.2);
 translate([0,0,69.9]) transition(124.4,74.4,2.7,50.0,50.2);
}
