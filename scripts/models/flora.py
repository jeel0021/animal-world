"""What every set of plants shares: cut-out pictures on one atlas, flat pictures. Used by nature.py and wild.py."""
import json, random, subprocess
from cutout import *
pic, crops, masks, solids, made, TAU = {}, {}, {}, set(), [], 2*math.pi
class F: A = M = root = None
def take(sheet, names, rows=2, k=1, solid=False):
    """solid: stone, without any see-through place."""
    s = Sheet(f'props/{sheet}.webp', rows, .06)
    if rows == 1: boxes = [s.boxes[0]]
    else: boxes = s.boxes
    for n, b in zip([q for r in names for q in r], [q for r in boxes for q in r]):
        rgb, m = s.cut(b, not solid); solids.update([n] if solid else []); pic[n] = m; crops[n] = (rgb, 0, 0, m.shape[1], m.shape[0], k); masks[n] = m
def sheet_done(name, size=2048):
    """Pack everything taken so far. The leaf edge comes from the mask at atlas size."""
    A = F.A = Atlas(crops, size, masks=masks); A.alpha = True; A.clear = np.ones((size, size), np.float32)
    for n, m in pic.items():
        x, y, sx, sy, l, t, r, b = A.at[n]; a = shrink(np.pad(m, 0).astype(np.float64)[..., None], sx)[..., 0]; h, w = a.shape; A.clear[y-PAD:y+h+PAD, x-PAD:x+w+PAD] = n in solids; A.clear[y:y+h, x:x+w] = np.clip((a-.5)*1.6+.5, 0, 1) if n not in solids else 1
    F.M = material(name, A, metal=.0); F.root = pivot(name, (0, 0, 0))
def far_pictures(path, tall):
    """Where the whole drawing of a thing lies on the atlas: left, top, right, bottom, width and height in metres. far_trees() then replaces the entries of the trees that are flat pictures in the game."""
    out = {n: [round(v, 5) for v in (*px(n, 0, 0), *px(n, 1, 1), H*pic[n].shape[1]/pic[n].shape[0], H)] for n, H in tall.items()}
    for q in out.values(): q[1], q[3] = round(1-q[1], 5), round(1-q[3], 5)
    (ROOT/path).write_text(json.dumps(out))
def far_trees(folder):
    """Paint the pictures of the far trees again, from the light models just saved. Its own Blender, because it reads the .glb."""
    subprocess.run([bpy.app.binary_path, '-b', '--factory-startup', '--python-exit-code', '1', '-P', str(ROOT/'scripts/models/far_trees.py'), '--', folder], check=True, cwd=ROOT)
def px(n, u, v):   # straight to the atlas, because the cut-away background is wanted here
    x, y, sx, sy, l, t, r, b = F.A.at[n]; return ((x+min(max(u, 0), 1)*r*sx)/F.A.size, 1-(y+min(max(v, 0), 1)*b*sy)/F.A.size)
def card(m, n, at, right, up, box=(0, 1, 0, 1), normal=None):
    """A flat picture. at: middle of its lower edge. right and up: full width and height as vectors."""
    u0, u1, v0, v1 = box; q = [at-right/2, at+right/2, at+right/2+up, at-right/2+up]; m.face(q, lambda p, k: [px(n, *c) for c in ((u0, v1), (u1, v1), (u1, v0), (u0, v0))], True)
def done(n, m, soft=None):
    m.edge = 0; o = m.build(n, F.M, F.root); made.append(o)
    if soft:   # leaves are lit as one round crown, not as flat cards
        me = o.data; c = V(soft); no = []
        for l in me.loops: q = me.vertices[l.vertex_index].co; d = q-c; no.append((d+V((0, 0, .6*max(d.length, .1)))).normalized() if q.z > soft[2]*.45 else me.vertices[l.vertex_index].normal.copy())
        me.normals_split_custom_set(no)
    print('NATURE', n, m.tris, 'triangles', tuple(round(q, 2) for q in o.dimensions))
def new(): m = Mesh(None); m.edge = 0; return m
