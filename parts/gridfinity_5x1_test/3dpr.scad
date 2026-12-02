$fn=48;
module slab(w,d,r,h) { linear_extrude(h) offset(r=r) square([w-2*r,d-2*r],center=true); }
module loft(w,d,r,spread,h) { hull() { slab(w,d,r,0.001); translate([0,0,h-0.001]) slab(w+2*spread,d+2*spread,r+spread,0.001); } }
module transition(w,d,r,f,h) { hull() { slab(w,d,r,0.1); translate([0,0,h-0.1]) slab(w+2*f,d+2*f,r+f,0.1); } }
difference() {
 union() {
  loft(202.9,34.9,0.8,0.8,0.8);
  translate([0,0,0.799]) slab(204.5,36.5,1.6,1.802);
  translate([0,0,2.599]) loft(204.5,36.5,1.6,2.15,2.151);
  translate([0,0,4.749]) transition(208.8,40.8,3.75,23.21,25);
 }
 translate([0,0,-0.1]) slab(199.70000000000002,31.7,0.2,4.95);
 translate([0,0,4.65]) transition(199.70000000000002,31.7,0.2,26.16,25.2);
}
