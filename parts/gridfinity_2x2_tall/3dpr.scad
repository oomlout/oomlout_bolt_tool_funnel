$fn=48;
module slab(w,d,r,h) { linear_extrude(h) offset(r=r) square([w-2*r,d-2*r],center=true); }
module loft(w,d,r,spread,h) { hull() { slab(w,d,r,0.001); translate([0,0,h-0.001]) slab(w+2*spread,d+2*spread,r+spread,0.001); } }
module transition(w,d,r,f,h) { hull() { slab(w,d,r,0.1); translate([0,0,h-0.1]) slab(w+2*f,d+2*f,r+f,0.1); } }
difference() {
 union() {
  loft(76.89999999999999,76.89999999999999,0.8,0.8,0.8);
  translate([0,0,0.799]) slab(78.49999999999999,78.49999999999999,1.6,1.802);
  translate([0,0,2.599]) loft(78.49999999999999,78.49999999999999,1.6,2.15,2.151);
  translate([0,0,4.749]) transition(82.8,82.8,3.75,46.53,50);
 }
 translate([0,0,-0.1]) slab(73.69999999999999,73.69999999999999,0.2,4.95);
 translate([0,0,4.65]) transition(73.69999999999999,73.69999999999999,0.2,49.480000000000004,50.2);
}
