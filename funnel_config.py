"""Validated, YAML-backed funnel definitions shared by generation and the UI."""
from pathlib import Path
import math
import os
import re
import tempfile
import yaml
from ruamel.yaml import YAML
from ruamel.yaml.comments import CommentedMap, CommentedSeq

ROOT = Path(__file__).resolve().parent
CONFIG = ROOT / 'config' / 'funnels.yaml'
GRIDFINITY_OVERHANG_DEGREES = 43

def gridfinity_flare(height):
    """Per-side flare at 43° from vertical, rounded down to 0.01 mm.

    The OpenSCAD hull joins 0.1 mm slabs, so its outside slope has a
    vertical run of height - 0.1 mm rather than the nominal height.
    """
    return math.floor((height - 0.1) * math.tan(math.radians(GRIDFINITY_OVERHANG_DEGREES)) * 100) / 100

def gridfinity_profile(item):
    """Continuous perimeter matching the standard Gridfinity foot profile."""
    clearance = item['clearance']
    bottom_w = 42 * item['grid_x'] - 6.4 - 2 * clearance
    bottom_d = 42 * item['grid_y'] - 6.4 - 2 * clearance
    return {'bottom_width': bottom_w, 'bottom_depth': bottom_d,
            'top_width': bottom_w + 5.9, 'top_depth': bottom_d + 5.9,
            'bottom_radius': 0.8, 'top_radius': 3.75, 'height': 4.75}

SCHEMAS = {
    'circle': {'bottom_radius': 15, 'flare': 30, 'height': 30, 'tube_height': 15, 'wall': 1.6},
    'rounded_rectangle': {'bottom_width': 40, 'bottom_length': 30, 'flare': 25, 'height': 30, 'tube_height': 15, 'wall': 1.6},
    'gridfinity': {'grid_x': 1, 'grid_y': 1, 'flare': gridfinity_flare(25), 'height': 25, 'wall': 1.6, 'clearance': 0.35},
}

def part_id(item):
    """Size-aware output identity while keeping the configured record name stable."""
    name = item['name']
    if item['type'] != 'gridfinity':
        return name
    base = f"gridfinity_{item['grid_x']}x{item['grid_y']}"
    # Existing size-prefixed names remain stable, and a size edit replaces the
    # old prefix instead of accumulating conflicting size labels.
    suffix = re.sub(r'^gridfinity_[1-6]x[1-6](?:_|$)', '', name)
    return base + ('_' + suffix if suffix else '')

def taxonomy(item):
    return {'type': item['type'],
            'size': f"{item['grid_x']}x{item['grid_y']}" if item['type'] == 'gridfinity' else None,
            'name': item.get('taxonomy_name') or None}

def validate(item):
    if not isinstance(item, dict):
        raise ValueError('Each funnel must be a mapping')
    name, kind = item.get('name'), item.get('type')
    if not isinstance(name, str) or not re.fullmatch(r'[a-z0-9]+(?:_[a-z0-9]+)*', name) or len(name) > 80:
        raise ValueError('Name must use lowercase letters, numbers and underscores')
    if name in {'con', 'prn', 'aux', 'nul', *(f'com{i}' for i in range(1, 10)), *(f'lpt{i}' for i in range(1, 10))}:
        raise ValueError('Name is reserved by Windows')
    if kind not in SCHEMAS:
        raise ValueError('Unknown funnel type')
    required = {'name', 'type', *SCHEMAS[kind]}
    if kind == 'gridfinity': required.remove('flare')
    allowed = required | {'taxonomy_name'} | ({'flare'} if kind == 'gridfinity' else set())
    if not required <= set(item) or set(item) - allowed:
        raise ValueError('Parameters do not match the selected type')
    result = {'name': name, 'type': kind}
    category = item.get('taxonomy_name', '')
    if not isinstance(category, str) or (category and (len(category) > 60 or not re.fullmatch(r'[a-z0-9]+(?:_[a-z0-9]+)*', category))):
        raise ValueError('Taxonomy name must use lowercase letters, numbers and underscores')
    if category in {'con', 'prn', 'aux', 'nul', *(f'com{i}' for i in range(1, 10)), *(f'lpt{i}' for i in range(1, 10))}:
        raise ValueError('Taxonomy name is reserved by Windows')
    if category:
        result['taxonomy_name'] = category
    for key in SCHEMAS[kind]:
        if kind == 'gridfinity' and key == 'flare':
            if key in item and (isinstance(item[key], bool) or not isinstance(item[key], (int, float)) or not math.isfinite(item[key])):
                raise ValueError('flare must be a finite number')
            continue
        value = item[key]
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
            raise ValueError(f'{key} must be a finite number')
        if key in ('grid_x', 'grid_y'):
            if int(value) != value or not 1 <= value <= 6:
                raise ValueError(f'{key} must be a whole number between 1 and 6')
            value = int(value)
        elif key == 'clearance':
            if not 0.1 <= value <= 1:
                raise ValueError('clearance must be between 0.1 and 1 mm')
        elif not 0.3 <= value <= 300:
            raise ValueError(f'{key} must be between 0.3 and 300 mm')
        result[key] = value
    if kind == 'gridfinity':
        result['flare'] = gridfinity_flare(result['height'])
    if kind == 'circle' and result['wall'] >= result['bottom_radius']:
        raise ValueError('Wall must be smaller than the bottom radius')
    if kind == 'rounded_rectangle' and 2 * result['wall'] >= min(result['bottom_width'], result['bottom_length']):
        raise ValueError('Wall is too thick for the opening')
    if kind == 'rounded_rectangle' and min(result['bottom_width'], result['bottom_length']) <= 6:
        raise ValueError('Rectangle dimensions must exceed 6 mm')
    if kind == 'gridfinity' and result['wall'] > 3:
        raise ValueError('Gridfinity wall must not exceed 3 mm')
    return result

def load(path=CONFIG):
    data = yaml.safe_load(Path(path).read_text(encoding='utf-8'))
    if not isinstance(data, dict) or not isinstance(data.get('funnels'), list):
        raise ValueError('Config must contain a funnels list')
    items = [validate(item) for item in data['funnels']]
    validate_unique(items)
    return items

def validate_unique(items):
    if len({item['name'] for item in items}) != len(items):
        raise ValueError('Funnel names must be unique')
    if len({part_id(item) for item in items}) != len(items):
        raise ValueError('Funnel part names must be unique for their size')

def save(items, path=CONFIG):
    items = [validate(item) for item in items]
    validate_unique(items)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    # Update round-trip nodes rather than dumping fresh dictionaries: a user
    # may maintain comments and formatting in this hand-editable configuration.
    roundtrip = YAML()
    roundtrip.preserve_quotes = True
    if path.exists():
        with path.open(encoding='utf-8') as stream:
            document = roundtrip.load(stream)
        if not isinstance(document, dict) or not isinstance(document.get('funnels'), list):
            raise ValueError('Config must contain a funnels list')
    else:
        document = CommentedMap({'funnels': CommentedSeq()})
    records = document['funnels']
    existing = {record.get('name'): record for record in records if isinstance(record, dict)}
    updated = []
    for item in items:
        record = existing.get(item['name'], CommentedMap())
        for key in list(record):
            if key not in item:
                del record[key]
        for key, value in item.items():
            record[key] = value
        updated.append(record)
    records[:] = updated
    fd, tmp = tempfile.mkstemp(dir=path.parent, suffix='.tmp')
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            roundtrip.dump(document, f)
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)
