"""Build OOBB-style catalogue sheets and READMEs from the configured STLs."""
from __future__ import annotations
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from funnel_config import load, part_id, taxonomy
from PIL import Image, ImageDraw, ImageFont
import trimesh
import yaml

WORK = ROOT / 'build' / 'presentation'
WORKER = ROOT / 'presentation' / 'scripts' / 'render_worker.py'
MANIFEST = ROOT / 'presentation' / 'catalogue.json'
SHEET_VERSION = 2
START = '<!-- oobb-presentation:start -->'
END = '<!-- oobb-presentation:end -->'

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def write_managed(path, content):
    block = f'{START}\n{content.rstrip()}\n{END}\n'
    if path.exists():
        old = path.read_text(encoding='utf-8')
        starts, ends = old.count(START), old.count(END)
        if not starts and not ends:
            block += '\n' + old
        elif starts != 1 or ends != 1 or old.index(START) > old.index(END):
            raise ValueError(f'Invalid presentation markers: {path}')
        else:
            a, b = old.index(START), old.index(END) + len(END)
            block = old[:a] + block.rstrip() + old[b:]
    path.write_text(block, encoding='utf-8')

def font(size, bold=False):
    file = Path('C:/Windows/Fonts') / ('arialbd.ttf' if bold else 'arial.ttf')
    return ImageFont.truetype(str(file), size) if file.exists() else ImageFont.load_default(size)

def build_sheet(item, dimensions, folder):
    canvas = Image.new('RGB', (1600, 1000), '#f7f5f0')
    draw = ImageDraw.Draw(canvas)
    title = part_id(item).replace('_', ' ').title()
    draw.text((60, 40), title, font=font(38, True), fill='#212c2c')
    draw.text((60, 96), 'PRODUCTION MESH  /  SATIN TEAL PLA', font=font(19), fill='#4a5b5a')
    for i, (view, label) in enumerate((('angle', 'THREE-QUARTER VIEW'), ('top', 'TOP VIEW'))):
        image = Image.open(folder / f'{view}.png').convert('RGBA')
        image.thumbnail((720, 720), Image.Resampling.LANCZOS)
        x = 40 + i * 800 + (720 - image.width)//2
        y = 160 + (720 - image.height)//2
        canvas.paste(image, (x, y), image)
        draw.text((60 + i*800, 884), label, font=font(18, True), fill='#315453')
    envelope = ' × '.join(f'{v:.1f}' for v in dimensions)
    draw.line((60, 930, 1540, 930), fill='#c4ceca', width=2)
    draw.text((60, 945), f'Overall envelope: {envelope} mm  |  Views independently scaled', font=font(18), fill='#374643')
    draw.text((1030, 945), 'AI-generated CAD illustration. Errors possible.', font=font(16), fill='#374643')
    return canvas

def part_readme(item):
    kind = item['type'].replace('_', ' ')
    identifier = part_id(item)
    category = taxonomy(item)
    rows = '\n'.join(f'| {key.replace("_", " ").capitalize()} | {value}{"" if key in ("grid_x", "grid_y") else " mm"} |' for key, value in item.items() if key not in ('name', 'type', 'taxonomy_name'))
    meta = yaml.safe_dump(item, sort_keys=False).rstrip()
    return f'''# {identifier.replace('_', ' ').title()}

AI-generated images and instructions. Errors possible.

## Summary

A 3D-printable {kind} funnel. The illustration is generated from its printable mesh.

![Generated three-quarter and top views of {identifier}](3dpr_presentation.png)

## Details

Part ID: `{identifier}`. Record name: `{item['name']}`. Taxonomy: `{category['type']}`{f" / `{category['size']}`" if category['size'] else ''}{f" / `{category['name']}`" if category['name'] else ''}. [Part folder](./) · [Funnel catalogue](../../README.md)

| Parameter | Value |
| --- | --- |
{rows}

The overall envelope on the image is measured from the mesh. Flare is the increase on each side. Physical fit has not been tested. The [A4 dimensioned drawing (PDF)](dimensioned.pdf) and [editable SVG](dimensioned.svg) give nominal dimensions.

[![Dimensioned A4 drawing of {identifier}](dimensioned.png)](dimensioned.pdf)

<details><summary>Source parameters</summary>

```yaml
{meta}
```

</details>

## Parts

One printable funnel. The STL and OpenSCAD source are in this folder.

## Assembly

No assembly is required.
'''

def root_readme(items):
    example = next((item for item in items if item['name'] == 'gridfinity_1x1'), items[0] if items else None)
    hero = (f"[![Generated views of {part_id(example)}](parts/{part_id(example)}/3dpr_presentation.png)](parts/{part_id(example)}/)" if example else 'No funnel definitions are configured yet.')
    return f'''# Parametric 3D-printable funnels

AI-generated images and instructions. Errors possible.

## Summary

This catalogue provides printable funnels for bottles, rectangular openings and Gridfinity-compatible storage bins. It includes OpenSCAD source and STL files, with a local editor for defining new sizes. The Gridfinity versions are inspired by [Gridfinity, created by Zack Freedman](https://github.com/gridfinity/gridfinity).

This is an entirely AI-generated coding project. The generated outputs are included as a starting point for modifying the project with your own AI tools.

{hero}

## Details

The catalogue contains {len(items)} definitions. Browse [funnels by type](navigation_oobb/), then by Gridfinity size and optional taxonomy name. Gridfinity part names include the grid size; a design's YAML record name remains stable when its dimensions change. All dimensions are in millimetres; flare is added on each side of the opening. Gridfinity flare is calculated from height for a 43° overhang from vertical, with the insert down on the build plate. The 4.75 mm insert follows the Gridfinity foot's stepped profile, with an adjustable 0.35 mm default clearance per side. Print a fit sample: the lip fit and support-free printing have not been physically verified.

Install Python dependencies, OpenSCAD and Blender, then run:

```powershell
python -m pip install -r requirements.txt
python action_make_all.py
python -m webserver.app
```

Open [the local editor](http://127.0.0.1:5701/) to create designs and edit dimensions. Generate again after edits to update the downloadable files. The editor is restricted to localhost.

The build generates production geometry, A4 SVG and PDF drawings, studio images and catalogue pages. It reuses unchanged renders. See the [build notes](presentation/README.md) for the render colour, migration and verification details.

## Parts

Choose a [Gridfinity, circular or rounded rectangular funnel](parts/). Each is a single printable part. The legacy definitions have been migrated from the previous YAML; their new standalone geometry approximates the old OOBB geometry and has not been verified as an exact match.

## Assembly

No assembly is required.
'''

def write_navigation(items):
    nav = ROOT / 'navigation_oobb'
    nav.mkdir(exist_ok=True)
    groups = sorted({item['type'] for item in items})
    links = '\n'.join(f'- [{kind.replace("_", " ").title()}]({kind}/)' for kind in groups)
    write_managed(nav / 'README.md', '# Funnel catalogue\n\nChoose a funnel type.\n\n'+links+'\n')
    for kind in groups:
        folder = nav / kind; folder.mkdir(exist_ok=True)
        choices = [item for item in items if item['type'] == kind]
        if kind == 'gridfinity':
            sizes = sorted({taxonomy(item)['size'] for item in choices}, key=lambda x: tuple(map(int, x.split('x'))))
            listing = '\n'.join(f'- [{size}]({size}/)' for size in sizes)
            (folder/'README.md').write_text('# Gridfinity funnels\n\n[All funnel types](../)\n\nChoose a grid size.\n\n'+listing+'\n', encoding='utf-8')
            groupings = [(folder/size, [item for item in choices if taxonomy(item)['size']==size], size) for size in sizes]
        else:
            groupings = [(folder, choices, kind.replace('_', ' ').title())]
        for parent, group, title in groupings:
            parent.mkdir(exist_ok=True)
            names = sorted({taxonomy(item)['name'] or '_unnamed' for item in group})
            lines = '\n'.join(f'- [{"No taxonomy name" if n == "_unnamed" else n.replace("_", " ").title()}]({n}/)' for n in names)
            back = '../' if kind == 'gridfinity' else '../'
            (parent/'README.md').write_text(f'# {title} funnels\n\n[Back]({back})\n\nChoose a taxonomy name.\n\n'+lines+'\n', encoding='utf-8')
            for n in names:
                leaf = parent/n; leaf.mkdir(exist_ok=True)
                selected = [item for item in group if (taxonomy(item)['name'] or '_unnamed') == n]
                lines = []
                for item in selected:
                    target = os.path.relpath(ROOT/'parts'/part_id(item), leaf).replace('\\','/') + '/'
                    lines.append(f'- [{part_id(item).replace("_", " ").title()}]({target})')
                (leaf/'README.md').write_text(f'# {"No taxonomy name" if n == "_unnamed" else n.replace("_", " ").title()}\n\n[Back](../)\n\n'+'\n'.join(lines)+'\n', encoding='utf-8')

def main(items=None):
    items = items if items is not None else load()
    if not shutil.which('blender'): raise SystemExit('Blender must be available on PATH')
    blender = subprocess.run(['blender', '--version'], capture_output=True, text=True, check=True).stdout.splitlines()[0]
    old = json.loads(MANIFEST.read_text(encoding='utf-8')) if MANIFEST.exists() else {'renders': []}
    previous = {entry['id']: entry for entry in old['renders']}
    jobs, entries = [], []
    for item in items:
        name = part_id(item)
        folder = ROOT / 'parts' / name
        source, image = folder / '3dpr.stl', folder / '3dpr_presentation.png'
        if not source.is_file(): raise SystemExit(f'Missing {source}; run python action_make_all.py first')
        mesh = trimesh.load_mesh(source)
        if not mesh.is_watertight or len(mesh.split()) != 1 or mesh.volume <= 0:
            raise SystemExit(f'Invalid mesh: {source}')
        dimensions = [round(float(x), 2) for x in mesh.extents]
        key = hashlib.sha256(json.dumps([sha(source), sha(WORKER), blender, name, SHEET_VERSION], sort_keys=True).encode()).hexdigest()
        entry = {'id':name, 'source':source.relative_to(ROOT).as_posix(), 'source_sha256':sha(source), 'image':image.relative_to(ROOT).as_posix(), 'dimensions_mm':dimensions, 'renderer_sha256':sha(WORKER), 'blender':blender, 'sheet_version':SHEET_VERSION, 'key':key}
        cached = previous.get(name, {})
        good = False
        if image.is_file() and cached.get('key') == key and cached.get('image_sha256') == sha(image):
            try:
                with Image.open(image) as im:
                    if im.size != (1600, 1000): raise ValueError('Unexpected image size')
                    im.verify()
                good = True
            except (OSError, ValueError): pass
        if not good:
            raw = WORK / name
            raw.mkdir(parents=True, exist_ok=True)
            jobs.append({'key': name, 'source':str(source), 'directory':str(raw)})
        entries.append((item, entry, image))
    if jobs:
        WORK.mkdir(parents=True, exist_ok=True)
        job_file = WORK / 'jobs.json'
        job_file.write_text(json.dumps(jobs), encoding='utf-8')
        subprocess.run(['blender', '-b', '--python', str(WORKER), '--', str(job_file)], check=True)
    for item, entry, image in entries:
        if any(job['key'] == part_id(item) for job in jobs):
            tmp = image.with_suffix('.tmp.png')
            build_sheet(item, entry['dimensions_mm'], WORK / part_id(item)).save(tmp)
            tmp.replace(image)
        entry['image_sha256'] = sha(image)
        write_managed(image.parent / 'README.md', part_readme(item))
    MANIFEST.write_text(json.dumps({'schema':1,'renders':[entry for _,entry,_ in entries]}, indent=2)+'\n', encoding='utf-8')
    write_navigation(items)
    write_managed(ROOT / 'README.md', root_readme(items))
    print(f'Documented {len(items)} funnels; rendered {len(jobs)} sheets.')

if __name__ == '__main__': main()
