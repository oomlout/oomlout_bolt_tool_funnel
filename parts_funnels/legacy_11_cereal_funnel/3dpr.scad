$fn=48;
module slab(w,d,r,h) { linear_extrude(h) offset(r=r) square([w-2*r,d-2*r],center=true); }
module transition(w,d,r,f,h) { hull() { slab(w,d,r,0.1); translate([0,0,h-0.1]) slab(w+2*f,d+2*f,r+f,0.1); } }
difference() {
 union() { slab(100,55,3,30+0.1); translate([0,0,30]) transition(100,55,3,65.0,50); }
 translate([0,0,-0.1]) slab(99.4,54.4,2.7,30.2);
 translate([0,0,29.9]) transition(99.4,54.4,2.7,65.0,50.2);
}
