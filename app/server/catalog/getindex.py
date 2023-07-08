import re
from pathlib import Path

import yaml


fence_pattern = re.compile(r"^-{3,}$")


def get_front_matter(file: Path):
    if not file.exists():
        return None
    
    front_matter = ''

    fences = 0
    for line in file.open():
        if fence_pattern.match(line.strip()):
            fences += 1
        else:
            front_matter += line
        
        # fences == 0: the file does not start with ---
        # fences >= 2: have read all the front matter
        if fences != 1:
            break 

    if fences == 0 or front_matter.strip() == '':
        return {}

    return yaml.safe_load(front_matter)


def load_index(layer_dir: Path, sub_catalog: dict):
    loaded_catalog = get_front_matter(layer_dir / 'index.md')

    if not loaded_catalog:
        sub_catalog.clear()
        return False

    for key in [
        'branch', 'index_type', 'lang', 'title', 'navigators'
    ]:
        if key in loaded_catalog:
            sub_catalog[key] = loaded_catalog[key]
        elif key in sub_catalog:
            del sub_catalog[key]

    return True