"""Count fixed island placements for every entry in the shared catalogue."""
from collections import Counter
from pathlib import Path
import json, struct

root = Path('assets/island')
data = json.loads((root/'island.json').read_text())
raw = (root/'things.bin').read_bytes()
cut = data['things']*24
counts = Counter(data['sorts'][int(k)] for k,*_ in struct.iter_unpack('<6f',raw[:cut]))
counts.update(data['kinds'][int(k)] for k,*_ in struct.iter_unpack('<5f',raw[cut:]))
boards = Counter(row[0] for row in data['boards'])
counts['TrafficLight'] -= boards['SignalArm']
print('asset,object,placements')
for line in Path('doc/things.md').read_text().splitlines():
    if line.startswith('## assets/'):
        asset = Path(line[3:])
        folder = asset.parent.name
    if not line.startswith('| ') or line.startswith('| Object '): continue
    name = line.split('|')[1].strip()
    if folder=='highway_bits': count = boards[name.removesuffix('Far')]
    elif folder=='far_houses': count = counts[name]
    elif folder in data['sizes']: count = counts[folder]
    else: count = counts[name]
    print(asset,name,count,sep=',')
