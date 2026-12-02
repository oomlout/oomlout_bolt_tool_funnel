"""Generate hollow, parametric funnels as standalone OpenSCAD models."""
from pathlib import Path
import shutil
import subprocess
from funnel_config import ROOT, validate, part_id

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
        # The 4 mm insertion fits the lip only; no long sleeve enters the bin.
        w = 42*p['grid_x'] - 4.8 - 2*p['clearance']
        d = 42*p['grid_y'] - 4.8 - 2*p['clearance']
        tube = 4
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
    root = Path(output) if output else ROOT / 'parts_funnels'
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
