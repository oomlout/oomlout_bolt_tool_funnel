"""Populate one independent output directory for each configured funnel."""
from pathlib import Path
import yaml
from funnel_config import ROOT, load, part_id, taxonomy

def main(output=None, config=None, **kwargs):
    items = load(config) if config else load()
    root = Path(output) if output else ROOT / 'parts_funnels'
    for item in items:
        folder = root / part_id(item)
        folder.mkdir(parents=True, exist_ok=True)
        previous = folder / 'working.yaml'
        if previous.exists():
            existing = yaml.safe_load(previous.read_text(encoding='utf-8'))
            if not isinstance(existing, dict) or existing.get('name') != item['name']:
                raise ValueError(f"Output folder {folder} belongs to a different funnel; choose another record name")
        metadata = {**item, 'part_id': part_id(item), 'taxonomy': taxonomy(item)}
        (folder / 'working.yaml').write_text(yaml.safe_dump(metadata, sort_keys=False), encoding='utf-8')
    return items

if __name__ == '__main__': main()
