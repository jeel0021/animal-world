#!/usr/bin/env python3
"""Write doc/things.md: every object the game already has, to reuse before anything new is made.
python3 scripts/models/catalogue.py"""
import json, struct
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
SKIP = ('heroes', 'people', 'outfits', 'hand_bits', 'island')

def names(path):
    """Names, size in metres and triangles of the near meshes in a GLB."""
    raw = path.read_bytes()
    data = json.loads(raw[20:20 + struct.unpack('<I', raw[12:16])[0]])
    for node in data['nodes']:
        if 'mesh' not in node or node['name'].endswith(('_Far', 'col', 'colonly')):
            continue
        low, high, count = [1e9] * 3, [-1e9] * 3, 0
        for part in data['meshes'][node['mesh']]['primitives']:
            box = data['accessors'][part['attributes']['POSITION']]
            low = list(map(min, low, box['min'])); high = list(map(max, high, box['max']))
            count += data['accessors'][part['indices']]['count'] // 3
        yield node['name'], [h - l for h, l in zip(high, low)], count

rows, total = [], 0
for folder in sorted(p for p in (ROOT / 'assets').iterdir() if p.is_dir() and p.name not in SKIP):
    for path in sorted(folder.glob('*.glb')):
        found = sorted(names(path))
        total += len(found)
        rows += [f'\n## {path.relative_to(ROOT)}\n', '| Object | Width, height, depth (m) | Triangles |', '|---|---|---:|']
        rows += [f'| {n} | {s[0]:.2f}, {s[1]:.2f}, {s[2]:.2f} | {c} |' for n, s, c in found]
(ROOT / 'doc/things.md').write_text(f"""# Things we already have

{total} objects. Look here first: reuse, turn, recolour or combine these before asking for anything new.
Take one in the game with `scripts/things.gd`, `node()` for things that move and `merge()` for things that do not. Place it on the island through the data in `scripts/world/`.
Written by `python3 scripts/models/catalogue.py`. Do not edit by hand.
""" + '\n'.join(rows) + '\n')
print(total, 'objects in doc/things.md')
