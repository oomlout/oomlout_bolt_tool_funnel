"""Isolated web-created funnel through the complete OpenSCAD/Blender pipeline."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
PROGRAM = r'''
import time
import threading
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright
import trimesh
import yaml
from webserver.app import app
from werkzeug.serving import make_server

client = app.test_client()
assert client.get('/').status_code == 200
with client.session_transaction() as session: token = session['csrf']
headers = {'X-CSRF-Token': token}
record = {'name':'created_from_web','type':'gridfinity','grid_x':2,'grid_y':1,'flare':12,'height':25,'wall':1.6,'clearance':0.35, 'taxonomy_name':'coffee'}
server=make_server('127.0.0.1',0,app)
threading.Thread(target=server.serve_forever,daemon=True).start()
try:
    with sync_playwright() as playwright:
        edge=Path('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe')
        browser=playwright.chromium.launch(headless=True,**({'executable_path':str(edge)} if edge.exists() else {}))
        page=browser.new_page()
        errors=[]
        page.on('pageerror',lambda error: errors.append(str(error)))
        page.goto(f'http://127.0.0.1:{server.server_port}/',wait_until='networkidle')
        page.locator('input[name=name]').fill(record['name'])
        page.locator('input[name=taxonomy_name]').fill(record['taxonomy_name'])
        page.locator('select[name=type]').select_option('gridfinity')
        assert page.locator('#create-form input[name=flare]').count()==0
        page.locator('input[name=grid_x]').fill('2')
        page.locator('#create-form button[type=submit]').click()
        page.locator('h3').filter(has_text='created from web').wait_for(timeout=240000)
        card=page.locator('.card').filter(has=page.locator('h3').filter(has_text='created from web'))
        category=card.locator('[data-field=taxonomy_name]')
        category.locator('.value').click()
        category.locator('input').fill('coffee_bins')
        category.locator('input').press('Enter')
        category.locator('.status').get_by_text('Saved',exact=True).wait_for()
        height=card.locator('[data-field=height]')
        height.locator('.value').click()
        height.locator('input').fill('30')
        height.locator('input').press('Enter')
        height.locator('.status').get_by_text('Saved',exact=True).wait_for()
        assert card.locator('[data-derived-flare]').inner_text()=='27.88'
        page.locator('#build').click()
        page.locator('#build-status').get_by_text('Models, drawings and documentation generated.',exact=False).wait_for(timeout=240000)
        assert not errors, errors
        browser.close()
finally:
    server.shutdown()
state=client.get('/api/build').get_json()
assert state['state']=='done', state
folder=Path('parts/gridfinity_2x1_created_from_web')
for filename in ('working.yaml','3dpr.scad','3dpr.stl','dimensioned.svg','dimensioned.pdf','dimensioned.png','3dpr_presentation.png','README.md'):
    assert (folder/filename).is_file(), filename
assert yaml.safe_load((folder/'working.yaml').read_text())['grid_x']==2
mesh=trimesh.load_mesh(folder/'3dpr.stl')
assert mesh.is_watertight and len(mesh.split())==1 and mesh.volume>0
assert tuple(round(v,2) for v in mesh.extents)==(138.56,96.56,34.75)
assert 'width="210mm" height="297mm"' in (folder/'dimensioned.svg').read_text()
with Image.open(folder/'3dpr_presentation.png') as image: assert image.size==(1600,1000)
assert 'gridfinity_2x1_created_from_web' in Path('navigation_oobb/gridfinity/2x1/coffee_bins/README.md').read_text()
assert yaml.safe_load((folder/'working.yaml').read_text())['taxonomy']['name']=='coffee_bins'
assert yaml.safe_load((folder/'working.yaml').read_text())['flare']==27.88
assert any(item['name']=='created_from_web' and item['taxonomy_name']=='coffee_bins' for item in yaml.safe_load(Path('config/funnels.yaml').read_text())['funnels'])
assert 'dimensioned.pdf' in (folder/'README.md').read_text()
assert client.get('/files/created_from_web/dimensioned.pdf').status_code==200
assert client.get('/preview/created_from_web').status_code==200
print('Full web-created funnel build passed')
'''

def main():
    with tempfile.TemporaryDirectory(prefix='funnel full build ') as temp:
        dest = Path(temp)
        for filename in ('funnel_config.py','working.py','working_scad.py','working_svg.py','working_oomp_populate.py'):
            shutil.copy2(ROOT/filename, dest/filename)
        shutil.copytree(ROOT/'webserver', dest/'webserver', ignore=shutil.ignore_patterns('__pycache__'))
        shutil.copytree(ROOT/'presentation', dest/'presentation', ignore=shutil.ignore_patterns('__pycache__','catalogue.json'))
        (dest/'config').mkdir()
        (dest/'config'/'funnels.yaml').write_text('funnels:\n  - {name: gridfinity_1x1, type: gridfinity, grid_x: 1, grid_y: 1, flare: 12, height: 25, wall: 1.6, clearance: 0.35}\n',encoding='utf-8')
        subprocess.run([sys.executable,'-c',PROGRAM], cwd=dest, check=True)

if __name__ == '__main__': main()
