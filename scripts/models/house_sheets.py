"""Sets how large the game loads the sheets of each building. The .webp files keep their full size, only the import is smaller.
A paint is loaded at 512, or at 1024 when 512 would leave fewer than 8 dots for a metre of wall. Shine and metal are always 256.
Fine detail comes from the shared grain, see assets/shared/Houses.gdshader.
/Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 -B scripts/models/house_sheets.py   then let Godot import again"""
import glob, json, os, re, struct
import numpy as np

LEAST = 8.0


def meshes(path):
    raw = open(path, 'rb').read(); size = struct.unpack('<I', raw[12:16])[0]; doc = json.loads(raw[20:20+size]); start = 28+size
    def read(i):
        a = doc['accessors'][i]; v = doc['bufferViews'][a['bufferView']]; kind = {5126: '<f4', 5123: '<u2', 5125: '<u4', 5121: 'u1'}[a['componentType']]
        wide = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]
        q = np.frombuffer(raw, kind, a['count']*wide, start+v.get('byteOffset', 0)+a.get('byteOffset', 0)).reshape(-1, wide)
        return q.astype(float)/(np.iinfo(kind).max if a.get('normalized') else 1)
    for mesh in doc['meshes']:
        for p in mesh['primitives']:
            if 'TEXCOORD_0' in p['attributes']:
                yield read(p['attributes']['POSITION']), read(p['attributes']['TEXCOORD_0']), read(p['indices']).astype(int).reshape(-1, 3)


def dots(folder):
    """Dots for a metre at 512, from the area on the sheet and on the wall."""
    wall = sheet = 0.0
    for path in glob.glob(f'{folder}/*.glb'):
        for p, u, i in meshes(path):
            wall += np.linalg.norm(np.cross(p[i[:, 1]]-p[i[:, 0]], p[i[:, 2]]-p[i[:, 0]]), axis=1).sum()
            e, f = u[i[:, 1]]-u[i[:, 0]], u[i[:, 2]]-u[i[:, 0]]; sheet += np.abs(e[:, 0]*f[:, 1]-e[:, 1]*f[:, 0]).sum()
    return (sheet/wall)**.5*512 if wall else 0


full = []; count = 0
for kind in json.load(open('assets/island/island.json'))['kinds']:
    folder = f'assets/{kind}'
    if kind == 'cricket_ground' or not os.path.isdir(folder): continue
    limit = 512 if dots(folder) >= LEAST else 1024; count += 1
    if limit == 1024: full.append(kind)
    for path in glob.glob(f'{folder}/*.webp.import'):
        old = open(path).read(); new = re.sub(r'process/size_limit=\d+', f'process/size_limit={256 if "_RMA" in path else limit}', old)
        if new != old: open(path, 'w').write(new)
print(count, 'buildings,', len(full), 'keep 1024:', ', '.join(sorted(full)))
