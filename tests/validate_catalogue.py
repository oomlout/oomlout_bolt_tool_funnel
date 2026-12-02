"""Audit the active catalogue, generated mesh envelopes, drawing and image links."""
import hashlib
import json
import math
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET
from urllib.parse import unquote
from PIL import Image
import trimesh
import yaml
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from funnel_config import load, part_id, taxonomy
from working_svg import dimensions

def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    items=load()
    manifest=json.loads((ROOT/'presentation/catalogue.json').read_text(encoding='utf-8'))
    entries={entry['id']:entry for entry in manifest['renders']}
    assert set(entries)=={part_id(item) for item in items}
    documents=[ROOT/'README.md',ROOT/'navigation_oobb/README.md']
    for item in items:
        folder=ROOT/'parts'/part_id(item); entry=entries[part_id(item)]
        source=folder/'3dpr.stl'; image=folder/'3dpr_presentation.png'
        assert digest(source)==entry['source_sha256'] and digest(image)==entry['image_sha256']
        assert yaml.safe_load((folder/'working.yaml').read_text(encoding='utf-8'))=={**item, 'part_id':part_id(item), 'taxonomy':taxonomy(item)}
        mesh=trimesh.load_mesh(source); d=dimensions(item)
        assert mesh.is_watertight and len(mesh.split())==1 and mesh.volume>0, item['name']
        assert all(abs(a-b)<0.05 for a,b in zip(mesh.extents,(d['top_width'],d['top_depth'],d['total_height']))), item['name']
        if item['type']=='gridfinity':
            overhangs=[math.degrees(math.asin(-float(n[2]))) for n, centre in zip(mesh.face_normals, mesh.triangles_center) if centre[2] > 4.8 and -0.999 < n[2] < -0.001]
            assert overhangs and 42.9 < max(overhangs) <= 43.01, (item['name'], max(overhangs, default=None))
            for z, offset in ((0.2, 0.4), (1.7, 1.6), (3.6, 3.6)):
                section=mesh.section(plane_origin=[0,0,z],plane_normal=[0,0,1])
                assert section is not None
                width=float(section.vertices[:,0].max()-section.vertices[:,0].min())
                assert abs(width-(d['bottom_width']+offset))<0.03, (item['name'], z, width)
        root=ET.parse(folder/'dimensioned.svg').getroot()
        assert root.attrib['width']=='210mm' and root.attrib['height']=='297mm'
        assert (folder/'dimensioned.pdf').read_bytes().startswith(b'%PDF-')
        with Image.open(folder/'dimensioned.png') as drawing: assert drawing.size==(1654,2339)
        with Image.open(image) as im: assert im.size==(1600,1000)
        documents.append(folder/'README.md')
    documents += list((ROOT/'navigation_oobb').rglob('README.md'))
    for doc in documents:
        for link in re.findall(r'\]\(([^)]+)\)',doc.read_text(encoding='utf-8')):
            if '://' in link or link.startswith('#'): continue
            target=unquote(link.split('#')[0])
            assert (doc.parent/target).exists(), f'{doc}: missing {link}'
    print(f'Validated {len(items)} meshes, A4 drawings, render hashes and documentation links.')

if __name__ == '__main__': main()
