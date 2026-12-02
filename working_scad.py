"""Generate hollow, parametric funnels as standalone OpenSCAD models."""
from pathlib import Path
import shutil
import subprocess
from funnel_config import ROOT, validate, part_id, gridfinity_profile

def scad(item):
    p = validate(item)
    wall, height, flare = p['wall'], p['height'], p['flare']
    if p['type'] == 'circle':
        r, tube = p['bottom_radius'], p['tube_height']
        return f'''$fn=96;
difference() {{
 union() {{ cylinder(h={tube}, r={r}); translate([0,0,{tube}]) cylinder(h={height}, r1={r}, r2={r+flare}); }}
 translate([0,0,-0.1]) cylinder(h={tube+0.2}, r={r-wall});
 translate([0,0,{tube-0.1}]) cylinder(h={height+0.2}, r1={r-wall}, r2={r+flare-wall});
}}
'''
    if p['type'] == 'gridfinity':
        profile = gridfinity_profile(p)
        w, d, tube = profile['top_width'], profile['top_depth'], profile['height']
        inner_w = profile['bottom_width'] - 2*wall
        inner_d = profile['bottom_depth'] - 2*wall
        inner_radius = min(0.2, min(inner_w, inner_d)*0.45)
        inner_flare = flare + 2.95
        return f'''$fn=48;
module slab(w,d,r,h) {{ linear_extrude(h) offset(r=r) square([w-2*r,d-2*r],center=true); }}
module loft(w,d,r,spread,h) {{ hull() {{ slab(w,d,r,0.001); translate([0,0,h-0.001]) slab(w+2*spread,d+2*spread,r+spread,0.001); }} }}
module transition(w,d,r,f,h) {{ hull() {{ slab(w,d,r,0.1); translate([0,0,h-0.1]) slab(w+2*f,d+2*f,r+f,0.1); }} }}
difference() {{
 union() {{
  loft({profile['bottom_width']},{profile['bottom_depth']},0.8,0.8,0.8);
  translate([0,0,0.799]) slab({profile['bottom_width']+1.6},{profile['bottom_depth']+1.6},1.6,1.802);
  translate([0,0,2.599]) loft({profile['bottom_width']+1.6},{profile['bottom_depth']+1.6},1.6,2.15,2.151);
  translate([0,0,{tube-0.001}]) transition({w},{d},3.75,{flare},{height});
 }}
 translate([0,0,-0.1]) slab({inner_w},{inner_d},{inner_radius},{tube+0.2});
 translate([0,0,{tube-0.1}]) transition({inner_w},{inner_d},{inner_radius},{inner_flare},{height+0.2});
}}
'''
    else:
        w, d, tube = p['bottom_width'], p['bottom_length'], p['tube_height']
    inner_radius = min(max(0.001, 3-wall), (min(w, d)-2*wall)*0.45)
    return f'''$fn=48;
module slab(w,d,r,h) {{ linear_extrude(h) offset(r=r) square([w-2*r,d-2*r],center=true); }}
module transition(w,d,r,f,h) {{ hull() {{ slab(w,d,r,0.1); translate([0,0,h-0.1]) slab(w+2*f,d+2*f,r+f,0.1); }} }}
difference() {{
 union() {{ slab({w},{d},3,{tube}+0.1); translate([0,0,{tube}]) transition({w},{d},3,{flare},{height}); }}
 translate([0,0,-0.1]) slab({w-2*wall},{d-2*wall},{inner_radius},{tube+0.2});
 translate([0,0,{tube-0.1}]) transition({w-2*wall},{d-2*wall},{inner_radius},{flare},{height+0.2});
}}
'''

def main(items=None, output=None, generate_stl=True, **kwargs):
    from funnel_config import load
    root = Path(output) if output else ROOT / 'parts'
    if generate_stl and not shutil.which('openscad'):
        raise RuntimeError('OpenSCAD is required for STL generation; install it or use action_make_all_no_stl.py')
    for item in items if items is not None else load():
        folder = root / part_id(item)
        folder.mkdir(parents=True, exist_ok=True)
        target = folder / '3dpr.scad'
        target.write_text(scad(item), encoding='utf-8')
        if generate_stl:
            subprocess.run(['openscad', '-o', str(folder / '3dpr.stl'), str(target)], check=True)

if __name__ == '__main__': main()
