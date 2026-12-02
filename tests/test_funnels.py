import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import yaml
import funnel_config
import working
import working_svg
from webserver.app import app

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
        self.assertIn('slab(36.5,36.5,3,4+0.1)', (folder/'3dpr.scad').read_text())
        before = (folder/'dimensioned.pdf').read_bytes()
        working.run(config=self.path, output=Path(self.temp.name)/'parts', generate_stl=False)
        self.assertEqual((folder/'dimensioned.pdf').read_bytes(), before)
    def test_validation_and_duplicate_names(self):
        with self.assertRaises(ValueError): funnel_config.validate({**self.items[0], 'grid_x': -1})
        with self.assertRaises(ValueError): funnel_config.save(self.items * 2, self.path)
        with self.assertRaises(ValueError): funnel_config.validate({**self.items[0], 'name': '../escape'})
        with self.assertRaises(ValueError): funnel_config.validate({**self.items[0], 'name': 'con'})
        with self.assertRaises(ValueError): funnel_config.validate({**self.items[0], 'taxonomy_name': '../unsafe'})
        with self.assertRaises(ValueError): funnel_config.save([self.items[0], {**self.items[0], 'name':'gridfinity_1x1_test_grid'}], self.path)
    def test_size_aware_name_and_taxonomy(self):
        item = {**self.items[0], 'taxonomy_name': 'coffee'}
        self.assertEqual(funnel_config.part_id(item), 'gridfinity_1x1_test_grid')
        self.assertEqual(funnel_config.part_id({**item, 'grid_x':2}), 'gridfinity_2x1_test_grid')
        self.assertEqual(funnel_config.part_id({**item, 'name':'gridfinity_1x1_tall', 'grid_x':2}), 'gridfinity_2x1_tall')
        self.assertEqual(funnel_config.taxonomy(item), {'type':'gridfinity','size':'1x1','name':'coffee'})
    def test_dimensioned_drawing_matches_model_dimensions(self):
        d = working_svg.dimensions({**self.items[0], 'grid_x':2})
        self.assertAlmostEqual(d['top_width'], 102.5)
        self.assertAlmostEqual(d['top_depth'], 60.5)
        self.assertEqual(d['total_height'], 29)
        svg = working_svg.drawing(self.items[0])
        self.assertIn('width="210mm" height="297mm"', svg)
        self.assertIn('CENTRE SECTION', svg)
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
            self.assertEqual(funnel_config.load(self.path)[0]['height'], 35)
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
