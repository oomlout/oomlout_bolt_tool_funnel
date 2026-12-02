import tempfile
import math
import time
import json
import re
import unittest
from pathlib import Path
from unittest.mock import patch
import yaml
import funnel_config
import working
import working_svg
from webserver.app import app
import webserver.app as webapp

class FunnelTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / 'funnels.yaml'
        self.items = [dict(name='test_grid', type='gridfinity', **funnel_config.SCHEMAS['gridfinity'])]
        funnel_config.save(self.items, self.path)
    def tearDown(self): self.temp.cleanup()
    def test_populate_and_generate(self):
        working.run(config=self.path, output=Path(self.temp.name)/'parts', generate_stl=False)
        folder = Path(self.temp.name)/'parts'/'gridfinity_1x1_test_grid'
        self.assertEqual(yaml.safe_load((folder/'working.yaml').read_text())['grid_x'], 1)
        self.assertEqual(yaml.safe_load((folder/'working.yaml').read_text())['taxonomy']['size'], '1x1')
        source = (folder/'3dpr.scad').read_text()
        self.assertIn('loft(34.9,34.9,0.8,0.8,0.8)', source)
        self.assertIn('loft(36.5,36.5,1.6,2.15,2.151)', source)
        self.assertTrue((folder/'dimensioned.png').is_file())
        before = (folder/'dimensioned.pdf').read_bytes()
        working.run(config=self.path, output=Path(self.temp.name)/'parts', generate_stl=False)
        self.assertEqual((folder/'dimensioned.pdf').read_bytes(), before)
        (folder/'dimensioned.pdf').write_bytes(b'%PDF-1.7\n')
        (folder/'dimensioned.png').write_bytes(b'not a PNG')
        working.run(config=self.path, output=Path(self.temp.name)/'parts', generate_stl=False)
        self.assertIn(b'%%EOF', (folder/'dimensioned.pdf').read_bytes()[-2048:])
        from PIL import Image
        with Image.open(folder/'dimensioned.png') as image:
            self.assertEqual(image.size, (1654, 2339))
            image.verify()
    def test_validation_and_duplicate_names(self):
        with self.assertRaises(ValueError): funnel_config.validate({**self.items[0], 'grid_x': -1})
        with self.assertRaises(ValueError): funnel_config.save(self.items * 2, self.path)
        with self.assertRaises(ValueError): funnel_config.validate({**self.items[0], 'name': '../escape'})
        with self.assertRaises(ValueError): funnel_config.validate({**self.items[0], 'name': 'con'})
        with self.assertRaises(ValueError): funnel_config.validate({**self.items[0], 'taxonomy_name': '../unsafe'})
        with self.assertRaises(ValueError): funnel_config.save([self.items[0], {**self.items[0], 'name':'gridfinity_1x1_test_grid'}], self.path)
    def test_saving_preserves_yaml_comments(self):
        self.path.write_text('# catalogue note\nfunnels:\n  # funnel note\n  - name: test_grid # identity note\n    type: gridfinity\n    grid_x: 1\n    grid_y: 1\n    height: 25 # height note\n    wall: 1.6\n    clearance: 0.35\n', encoding='utf-8')
        items = funnel_config.load(self.path)
        items[0]['height'] = 31
        items.append({**items[0], 'name':'second'})
        funnel_config.save(items, self.path)
        text = self.path.read_text(encoding='utf-8')
        for note in ('# catalogue note', '# funnel note', '# identity note', '# height note'):
            self.assertIn(note, text)
        self.assertEqual([x['name'] for x in funnel_config.load(self.path)], ['test_grid', 'second'])
        self.assertEqual(funnel_config.load(self.path)[0]['height'], 31)
    def test_build_exit_reports_error_and_releases_lock(self):
        import working
        client = app.test_client()
        client.get('/')
        with client.session_transaction() as session: token = session['csrf']
        with patch.object(working, 'run', side_effect=SystemExit('Blender is missing')), patch.object(app.logger, 'exception'):
            response = client.post('/api/build', headers={'X-CSRF-Token':token})
            self.assertEqual(response.status_code, 202)
            deadline = time.monotonic() + 3
            while webapp.build_lock.locked() and time.monotonic() < deadline:
                time.sleep(.01)
            self.assertFalse(webapp.build_lock.locked())
            self.assertEqual(client.get('/api/build').get_json(), {'state':'error', 'message':'Blender is missing'})
    def test_form_schema_and_save_errors(self):
        client = app.test_client()
        with patch('webserver.app.load', side_effect=lambda: funnel_config.load(self.path)):
            page = client.get('/')
            embedded = re.search(r'<script id="schemas" type="application/json">(.*?)</script>', page.get_data(as_text=True)).group(1)
            self.assertEqual(set(json.loads(embedded)['gridfinity']), set(funnel_config.SCHEMAS['gridfinity']))
            with client.session_transaction() as session: token = session['csrf']
            with patch('webserver.app.save', side_effect=PermissionError('file is locked')):
                response = client.patch('/api/funnels/test_grid', headers={'X-CSRF-Token':token}, json={'field':'height','value':35})
            self.assertEqual(response.status_code, 500)
            self.assertIn('file is locked', response.get_json()['error'])
    def test_edits_are_rejected_while_generation_is_running(self):
        client = app.test_client()
        with patch('webserver.app.load', side_effect=lambda: funnel_config.load(self.path)), patch('webserver.app.save', side_effect=lambda items: funnel_config.save(items, self.path)):
            client.get('/')
            with client.session_transaction() as session: token = session['csrf']
            self.assertTrue(webapp.build_lock.acquire(blocking=False))
            try:
                headers = {'X-CSRF-Token':token}
                self.assertEqual(client.patch('/api/funnels/test_grid', headers=headers, json={'field':'height','value':35}).status_code, 409)
                self.assertEqual(client.post('/api/funnels', headers=headers, json={**self.items[0], 'name':'second'}).status_code, 409)
            finally:
                webapp.build_lock.release()
            self.assertEqual(funnel_config.load(self.path)[0]['height'], 25)
    def test_size_aware_name_and_taxonomy(self):
        item = {**self.items[0], 'taxonomy_name': 'coffee'}
        self.assertEqual(funnel_config.part_id(item), 'gridfinity_1x1_test_grid')
        self.assertEqual(funnel_config.part_id({**item, 'grid_x':2}), 'gridfinity_2x1_test_grid')
        self.assertEqual(funnel_config.part_id({**item, 'name':'gridfinity_1x1_tall', 'grid_x':2}), 'gridfinity_2x1_tall')
        self.assertEqual(funnel_config.taxonomy(item), {'type':'gridfinity','size':'1x1','name':'coffee'})
    def test_dimensioned_drawing_matches_model_dimensions(self):
        d = working_svg.dimensions({**self.items[0], 'grid_x':2})
        self.assertAlmostEqual(d['top_width'], 129.22)
        self.assertAlmostEqual(d['top_depth'], 87.22)
        self.assertEqual(d['total_height'], 29.75)
        svg = working_svg.drawing(self.items[0])
        self.assertIn('width="210mm" height="297mm"', svg)
        self.assertIn('CENTRE SECTION', svg)
        self.assertIn('FOOT PROFILE / ENLARGED', svg)
    def test_gridfinity_flare_is_moderate_and_derived(self):
        for height in (25, 30, 45, 50):
            item = funnel_config.validate({**self.items[0], 'height':height, 'flare':1})
            angle = math.degrees(math.atan(item['flare'] / (height - 0.1)))
            self.assertLessEqual(angle, 43)
            self.assertGreater(angle, 42.97)
        self.assertEqual(funnel_config.validate({k:v for k,v in self.items[0].items() if k != 'flare'})['flare'], 23.21)
    def test_web_csrf_create_edit_and_failure(self):
        # The app imports load/save directly, so bind both to a temporary file.
        with patch('webserver.app.load', side_effect=lambda: funnel_config.load(self.path)), patch('webserver.app.save', side_effect=lambda items: funnel_config.save(items, self.path)):
            client = app.test_client()
            self.assertEqual(client.get('/').status_code, 200)
            self.assertEqual(client.patch('/api/funnels/test_grid', json={'field':'height','value':35}).status_code, 403)
            with client.session_transaction() as session: token = session['csrf']
            headers = {'X-CSRF-Token': token}
            response = client.patch('/api/funnels/test_grid', headers=headers, json={'field':'height','value':35})
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.get_json()['flare'], funnel_config.gridfinity_flare(35))
            self.assertEqual(funnel_config.load(self.path)[0]['height'], 35)
            self.assertEqual(client.patch('/api/funnels/test_grid', headers=headers, json={'field':'flare','value':5}).status_code, 400)
            response = client.patch('/api/funnels/test_grid', headers=headers, json={'field':'height','value':-1})
            self.assertEqual(response.status_code, 400)
            self.assertEqual(funnel_config.load(self.path)[0]['height'], 35)
            self.assertEqual(client.post('/api/funnels', headers=headers, json={**self.items[0], 'name':'second'}).status_code, 201)
            self.assertEqual(client.post('/api/funnels', headers=headers, json=self.items[0]).status_code, 400)
            response = client.patch('/api/funnels/test_grid', headers=headers, json={'field':'taxonomy_name','value':'coffee'})
            self.assertEqual(response.status_code, 200)
            self.assertEqual(funnel_config.load(self.path)[0]['taxonomy_name'], 'coffee')
            response = client.patch('/api/funnels/test_grid', headers=headers, json={'field':'grid_x','value':2})
            self.assertEqual(response.get_json()['part_id'], 'gridfinity_2x1_test_grid')
            self.assertEqual(funnel_config.load(self.path)[0]['name'], 'test_grid')

if __name__ == '__main__': unittest.main()
