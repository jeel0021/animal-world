"""Find faces that lie on each other and face the same way: the depth test cannot order them, so they flicker.
Usage: <Blender's python, it has numpy> scripts/models/flicker.py assets/<folder>/<Name>.glb [more]
It also counts faces buried inside a thing, which nobody sees, so look at where a pair is before fixing it."""
import json, struct, sys, glob, collections
import numpy as np

GAP, AREA = .002, 4e-4   # metres apart, and shared square metres that can be seen

def load(path):
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20+n]); blob = b[28+n:]
    def acc(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t = {5126: '<f4', 5125: '<u4', 5123: '<u2', 5121: 'u1'}[a['componentType']]
        k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]; size = np.dtype(t).itemsize*k; step = v.get('byteStride', size)
        raw = np.frombuffer(blob, np.uint8, step*(a['count']-1)+size, v.get('byteOffset', 0)+a.get('byteOffset', 0))
        return np.stack([raw[i*step:i*step+size] for i in range(a['count'])]).view(t).reshape(a['count'], k)
    def local(node):
        if 'matrix' in node: return np.array(node['matrix']).reshape(4, 4).T
        x, y, z, w = node.get('rotation', (0, 0, 0, 1)); m = np.eye(4)
        m[:3, :3] = np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]]) * np.array(node.get('scale', (1, 1, 1)))
        m[:3, 3] = node.get('translation', (0, 0, 0)); return m
    out = []
    def walk(i, parent):
        node = j['nodes'][i]; m = parent @ local(node)
        if 'mesh' in node:
            skin = 'skin' in node
            for p in j['meshes'][node['mesh']]['primitives']:
                P = acc(p['attributes']['POSITION']).astype(float)
                if not skin: P = P @ m[:3, :3].T + m[:3, 3]
                I = acc(p['indices']).ravel() if 'indices' in p else np.arange(len(P))
                out.extend((node.get('name'), t) for t in P[I.reshape(-1, 3)])
        for c in node.get('children', []): walk(c, m)
    for r in j['scenes'][j.get('scene', 0)]['nodes']: walk(r, np.eye(4))
    return out

def shared(a, b):
    """Area two triangles share, in the plane both lie in (2D, both anticlockwise)."""
    poly = list(a)
    for i in range(3):
        p, q = b[i], b[(i+1) % 3]; side = lambda v: (q[0]-p[0])*(v[1]-p[1])-(q[1]-p[1])*(v[0]-p[0])
        new = []
        for k, v in enumerate(poly):
            u = poly[k-1]; su, sv = side(u), side(v)
            if (su >= 0) != (sv >= 0): new.append(u+(v-u)*(su/(su-sv)))
            if sv >= 0: new.append(v)
        poly = new
        if not poly: return 0.0
    return abs(sum(poly[i-1][0]*v[1]-v[0]*poly[i-1][1] for i, v in enumerate(poly)))/2

def check(path):
    tris = load(path)
    if not tris: return []
    T = np.array([t for _, t in tris]); N = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); L = np.linalg.norm(N, axis=1)
    keep = L > 2*AREA; N[keep] /= L[keep, None]
    buckets = collections.defaultdict(list); found = []
    for i in np.nonzero(keep)[0]:
        key = tuple(np.round(N[i]*20).astype(int)); buckets[key].append(i)
    for ids in buckets.values():
        ids = np.array(ids); lo, hi = T[ids].min(1)-GAP, T[ids].max(1)+GAP
        for a, i in enumerate(ids[:-1]):
            near = ids[a+1:][np.all((lo[a+1:] < hi[a]) & (hi[a+1:] > lo[a]), axis=1)]
            for j in near:
                n = N[i]
                if tris[i][0] != tris[j][0] or n @ N[j] < .9995 or np.abs((T[j]-T[i][0]) @ n).max() > GAP: continue
                u = T[i][1]-T[i][0]; u /= np.linalg.norm(u); v = np.cross(n, u)
                flat = lambda t: np.stack(((t-T[i][0]) @ u, (t-T[i][0]) @ v), 1)
                area = shared(flat(T[i]), flat(T[j]))
                if area > AREA: found.append((area, tris[i][0], tris[j][0], T[i].mean(0).round(2).tolist(), n.round(1).tolist()))
    return sorted(found, reverse=True, key=lambda f: f[0])

if __name__ == '__main__':
    total = []
    for path in sys.argv[1:]:
        try: found = check(path)
        except Exception as e: print('ERR', path, repr(e)[:100]); continue
        if found: total.append((sum(f[0] for f in found), len(found), path, found))
    total.sort(reverse=True)
    print(len(total), 'of', len(sys.argv)-1, 'models have flickering faces')
    for area, count, path, found in total: print(f'{area:8.3f} m2 {count:5d} pairs  {path}')
    for _, _, path, found in total:
        if 'AutoRickshaw' in path:
            for f in found[:12]: print('   ', round(f[0], 4), f[1], f[2], f[3], f[4])
