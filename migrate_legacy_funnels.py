"""Convert the previous YAML catalogue into the new, explicit schema.

The legacy rectangle flare is the total added width; the new schema uses the
addition on each side. Old OOBB geometry is approximated by standalone SCAD.
"""
import re
import yaml
from funnel_config import ROOT, load, save

def convert(records):
    result = []
    for index, old in enumerate(records, 1):
        kind = old.get('funnel_type', 'circle')
        suffix = re.sub(r'[^a-z0-9]+', '_', old.get('funnel_extra', '')).strip('_')[:54].strip('_')
        name = f'legacy_{index:02d}' + (f'_{suffix}' if suffix else '')
        item = {'name': name, 'type': kind,
                'flare': old['funnel_flare'] / 2 if kind == 'rounded_rectangle' else old['funnel_flare'],
                'height': old['funnel_height'], 'tube_height': old['funnel_height_bottom_tube'],
                'wall': old['funnel_wall_thickness']}
        if kind == 'circle':
            item['bottom_radius'] = old['funnel_bottom_radius']
        else:
            item['bottom_width'] = old['funnel_bottom_width']
            item['bottom_length'] = old['funnel_bottom_length']
        result.append(item)
    return result

def main():
    source = ROOT / 'config' / 'legacy_funnels_source.yaml'
    legacy = convert(yaml.safe_load(source.read_text(encoding='utf-8')))
    items = load()
    known = {item['name'] for item in items}
    save(items + [item for item in legacy if item['name'] not in known])

if __name__ == '__main__': main()
