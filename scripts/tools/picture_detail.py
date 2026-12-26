"""How sharp is each model? Picture pixels per centimetre of surface, from the exported files alone.
/Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 -B scripts/tools/picture_detail.py [folder ...]
A character needs about 5 on the body and 12 on the face, a vehicle about 3, a building about 0.5. Repeating wall tiles count with each repeat."""
import json, re, struct, sys
from pathlib import Path
import numpy as np

KIND = {5120: 'i1', 5121: 'u1', 5122: '<i2', 5123: '<u2', 5125: '<u4', 5126: '<f4'}
WIDE = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}


def webp(p):
    b = p.read_bytes()[:40]; k = b[12:16]
    if k == b'VP8X': return int.from_bytes(b[24:27], 'little')+1, int.from_bytes(b[27:30], 'little')+1
    if k == b'VP8L': n = int.from_bytes(b[21:25], 'little'); return (n & 0x3fff)+1, (n >> 14 & 0x3fff)+1
    return struct.unpack('<HH', b[26:30])[0] & 0x3fff, struct.unpack('<HH', b[26:30])[1] & 0x3fff


def read(j, data, i):
    a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t = np.dtype(KIND[a['componentType']]); n = WIDE[a['type']]
    step = v.get('byteStride') or t.itemsize*n; start = v.get('byteOffset', 0)+a.get('byteOffset', 0)
    raw = np.lib.stride_tricks.as_strided(np.frombuffer(data, np.uint8, offset=start), (a['count'], t.itemsize*n), (step, 1)).copy()
    q = raw.view(t).reshape(a['count'], n).astype(np.float64)
    return q/np.iinfo(t).max if a.get('normalized') else q


def measure(p):
    b = p.read_bytes(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20+n]); data = b[28+n:]; out = []
    for node in j.get('nodes', []):
        if 'mesh' not in node: continue
        scale = np.array(node.get('scale', (1, 1, 1)))
        for q in j['meshes'][node['mesh']]['primitives']:
            if 'TEXCOORD_0' not in q['attributes']: continue
            xyz = read(j, data, q['attributes']['POSITION'])*scale; uv = read(j, data, q['attributes']['TEXCOORD_0'])
            t = (read(j, data, q['indices'])[:, 0].astype(int) if 'indices' in q else np.arange(len(xyz))).reshape(-1, 3)
            a, b_, c = (xyz[t[:, k]] for k in range(3)); area = np.linalg.norm(np.cross(b_-a, c-a), axis=1)/2
            a, b_, c = (uv[t[:, k]] for k in range(3)); u, v = b_-a, c-a; flat = abs(u[:, 0]*v[:, 1]-u[:, 1]*v[:, 0])/2
            out.append((area.sum(), flat.sum()))
    return np.sum(out, axis=0) if out else None


rows = []
for p in sorted(Path('assets').rglob('*.glb')):
    if len(sys.argv) > 1 and p.parent.name not in sys.argv[1:]: continue
    s = measure(p); name = re.sub('Street$', '', p.stem)
    pics = [q for q in (p.with_name(name+'.webp'), p.parent/'textures'/f'{name}.webp', p.parent/f'{p.parent.name}.webp') if q.exists()] or [q for q in p.parent.glob('*.webp') if not re.search('RMA|ORM|MASK|_N', q.stem)]
    if s is None or not pics or not s[0]: rows.append((9999, p.stem, 'no picture beside it')); continue
    w, h = webp(pics[0]); rows.append(((s[1]*w*h/s[0])**.5/100, p.stem, f'{w}x{h}, {s[0]:.0f} m2, uses {100*s[1]:.0f}% of the sheet'))
for d, n, t in sorted(rows): print(f'{d:8.2f} {n:28} {t}')
