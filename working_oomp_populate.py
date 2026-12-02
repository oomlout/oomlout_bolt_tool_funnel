"""Populate one independent output directory for each configured funnel."""
from pathlib import Path
import yaml
from funnel_config import ROOT, load

def main(output=None, config=None, **kwargs):
    items = load(config) if config else load()
    root = Path(output) if output else ROOT / 'parts_funnels'
    for item in items:
        folder = root / item['name']
        folder.mkdir(parents=True, exist_ok=True)
        (folder / 'working.yaml').write_text(yaml.safe_dump(item, sort_keys=False), encoding='utf-8')
    return items

if __name__ == '__main__': main()
