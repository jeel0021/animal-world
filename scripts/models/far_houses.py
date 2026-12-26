"""Very light far copies of every building, made from the real models, packed into one 2048 atlas (FarHouses).
blender -b --factory-startup --python-exit-code 1 -P scripts/models/far_houses.py [-- shapes [name ...] | build | check]
Without words it does all three. The shapes are the slow part and are kept in tmp/far/, so they can be made in turns.
shapes: solid pieces (boxes, roofs, prisms) are fitted to the outline and depth of assets/<name>/<Name>.glb.
build:  its paint is taken straight from the model and its texture, flat and without light, from six sides.
check:  real and far copy are drawn side by side as seen from 150 m, into tmp/far_check.png."""
import sys, math, json, struct, re
from pathlib import Path
import numpy as np
import bpy, bmesh
from mathutils import Vector as V
sys.path.insert(0, str(Path.cwd()/'scripts/models'))
import kit, food, road_far
ROOT = Path.cwd(); WORK = ROOT/'tmp/far'; SIZE = 2048; PAD = 5
BUDGET = 4420        # triangles of all copies together
SHADE = .81          # the far shader darkens red roof slopes by this on the average, so their paint is made lighter

# name -> detail: size of its paint compared with the others
DETAIL = dict(
    shop_house=.75, sweet_shop=.65, garage=.65, apartment=.9, haveli=.9, chai_tapri=.55,
    tower_glass=1.2, tower_round=1.15, tower_flats=1.1, chimney=.9, control_tower=1, step_tower=1, lighthouse=1,
    dome_hall=1.1, red_temple=1.1, round_dome=.9, mahal=1.25, fort_gate=1.1, city_gate=1.1, dam=1, fort_tower=.95, stadium=.6,
    office=.9, terminal=1.1, hangar=1, mall=.9, city_shops=.85, factory=.85, storage_tank=.8, warehouse=.8,
    beach_house=.75, watch_hut=.65, hill_lodge=.75, blue_shed=.65, lake_house=.7, farm_barn=.7, hideout=.7,
    beach_cafe=.65, village_house=.65, village_hut=.6, port_crane=1, cargo_ship=1.1, airliner=1.1, small_plane=.9,
    tile_house_a=.65, tile_house_b=.7, tile_house_low=.55, keeper_house=.6, plant_tower=.6, tower_spire=1.2,
    tower_slant=1.1, tower_fins=1.1, tower_slab=1, office_wing=.9, office_small=.75, civic_hall=.8, air_service=.6,
    air_cargo=.7, fort_ruin=.55, temple_tower=1, tile_house_c=.7, city_wall=.45, city_wall_tower=.5, plant_block=.9,
    grey_hall=.7, metro_station=.9, containers=.5)
NAMES = list(DETAIL)+list(food.spec)+list(road_far.VIEWS)
LARGE = {'airliner', 'small_plane', 'cargo_ship', 'port_crane'}
REFIT = {'port_crane'}

def camel(name): return ''.join(w.title() for w in name.split('_'))

# ---------- the real model

def glb(path):
    """Triangles (n,3,3) in Blender axes and their texture points (n,3,2), rows from the top."""
    d = path.read_bytes(); n = struct.unpack('<I', d[12:16])[0]; j = json.loads(d[20:20+n]); blob = d[28+n:]
    def read(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]
        t = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}[a['componentType']]
        k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]; size = np.dtype(t).itemsize*k
        at = v.get('byteOffset', 0)+a.get('byteOffset', 0); step = v.get('byteStride', size)
        raw = np.frombuffer(blob, np.uint8, step*(a['count']-1)+size, at)
        rows = np.lib.stride_tricks.as_strided(raw, (a['count'], size), (step, 1))
        return np.frombuffer(rows.tobytes(), t).reshape(a['count'], k)
    tris, uvs, parts = [], [], {}
    def walk(i, above):
        node = j['nodes'][i]; m = np.eye(4)
        if 'matrix' in node: m = np.array(node['matrix']).reshape(4, 4).T
        else:
            x, y, z, w = node.get('rotation', (0, 0, 0, 1))
            m[:3, :3] = np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])*node.get('scale', (1, 1, 1))
            m[:3, 3] = node.get('translation', (0, 0, 0))
        m = above @ m
        if 'mesh' in node and 'col' not in node.get('name', ''):
            for p in j['meshes'][node['mesh']]['primitives']:
                at = read(p['attributes']['POSITION']) @ m[:3, :3].T+m[:3, 3]; idx = read(p['indices']).ravel().reshape(-1, 3).astype(int)
                uv = read(p['attributes']['TEXCOORD_0']) if 'TEXCOORD_0' in p['attributes'] else np.zeros((len(at), 2))
                parts[node.get('name', str(i))] = (np.stack([at[:, 0], -at[:, 2], at[:, 1]], 1)[idx], uv[idx])
                tris.append(parts[node.get('name', str(i))][0]); uvs.append(uv[idx])
        for c in node.get('children', []): walk(c, m)
    for i in j['scenes'][j.get('scene', 0)]['nodes']: walk(i, np.eye(4))
    return np.concatenate(tris).astype(float), np.concatenate(uvs).astype(float), parts

def texture(path):
    im = bpy.data.images.load(str(path)); w, h = im.size
    px = np.empty(w*h*4, np.float32); im.pixels.foreach_get(px); bpy.data.images.remove(im)
    return px.reshape(h, w, 4)[::-1].copy()

def real(name):
    base = ROOT/f'assets/{name}/{camel(name)}'
    tris, uvs, _ = glb(base.with_suffix('.glb')); tres = base.with_suffix('.tres').read_text()
    paint = re.search(r'path="res://([^"]+)" id="%s"' % re.search(r'albedo_texture = ExtResource\("([^"]+)"\)', tres).group(1), tres).group(1)
    return tris, uvs, texture(ROOT/paint), 'cull_mode = 2' in tres

# ---------- drawing without light

def raster(xy, depth, w, h, keep):
    """xy: (n,3,2) in pixels, depth (n,3), smaller is nearer. Gives per pixel the triangle (-1 none), its weights and depth."""
    best = np.full(w*h, -1); zbuf = np.full(w*h, np.inf); bary = np.zeros((w*h, 3))
    ids = np.flatnonzero(keep)
    lo = np.clip(np.floor(xy[ids].min(1)-.5).astype(int), 0, [w, h]); hi = np.clip(np.ceil(xy[ids].max(1)+.5).astype(int), 0, [w, h])
    size = np.maximum(hi-lo, 0); count = size[:, 0]*size[:, 1]; total = np.cumsum(count)
    start = 0
    while start < len(ids):
        base = total[start]-count[start]; end = max(start+1, int(np.searchsorted(total, base+3_000_000)))
        c = count[start:end]; which = np.repeat(np.arange(start, end), c)
        if len(which):
            off = np.arange(c.sum())-np.repeat(np.cumsum(c)-c, c)
            x = lo[which, 0]+off % size[which, 0]; y = lo[which, 1]+off//size[which, 0]
            t = ids[which]; a, b, q = xy[t, 0], xy[t, 1], xy[t, 2]
            det = (b[:, 0]-a[:, 0])*(q[:, 1]-a[:, 1])-(q[:, 0]-a[:, 0])*(b[:, 1]-a[:, 1])
            ok = np.abs(det) > 1e-9; det = np.where(ok, det, 1)
            px, py = x+.5-a[:, 0], y+.5-a[:, 1]
            u = (px*(q[:, 1]-a[:, 1])-(q[:, 0]-a[:, 0])*py)/det; v = ((b[:, 0]-a[:, 0])*py-px*(b[:, 1]-a[:, 1]))/det
            ok &= (u >= -1e-6) & (v >= -1e-6) & (u+v <= 1+1e-6)
            x, y, t, u, v = x[ok], y[ok], t[ok], u[ok], v[ok]
            z = depth[t, 0]*(1-u-v)+depth[t, 1]*u+depth[t, 2]*v
            at = y*w+x; order = np.argsort(-z, kind='stable'); at, z, t, u, v = at[order], z[order], t[order], u[order], v[order]
            near = z < zbuf[at]; at, z, t, u, v = at[near], z[near], t[near], u[near], v[near]
            zbuf[at] = z; best[at] = t; bary[at] = np.stack([1-u-v, u, v], 1)
        start = end
    return best.reshape(h, w), bary.reshape(h, w, 3), zbuf.reshape(h, w)

def sample(tex, uv):
    """Bilinear, rows from the top."""
    h, w = tex.shape[:2]; x = np.clip(uv[:, 0]*w-.5, 0, w-1.001); y = np.clip(uv[:, 1]*h-.5, 0, h-1.001)
    i, j = x.astype(int), y.astype(int); fx, fy = (x-i)[:, None], (y-j)[:, None]
    return (tex[j, i]*(1-fx)+tex[j, i+1]*fx)*(1-fy)+(tex[j+1, i]*(1-fx)+tex[j+1, i+1]*fx)*fy

def normals(tris):
    n = np.cross(tris[:, 1]-tris[:, 0], tris[:, 2]-tris[:, 0]); return n/np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]

class Camera:
    """At 150 m from the middle of the thing, on a screen of 480 rows with a 60 degree view."""
    def __init__(self, tris, turn, up=1.6, fine=1, far=150.0):
        lo, hi = tris.min((0, 1)), tris.max((0, 1)); self.mid = (lo+hi)/2
        t, u = math.radians(turn), math.radians(up)
        self.eye = self.mid+far*np.array([math.sin(t)*math.cos(u), -math.cos(t)*math.cos(u), math.sin(u)])
        self.d = (self.mid-self.eye)/far; self.x = np.cross(self.d, (0, 0, 1)); self.x /= np.linalg.norm(self.x); self.y = np.cross(self.x, self.d)
        self.f = 240/math.tan(math.radians(30))*fine
        corner = np.array([(a, b, c) for a in (lo[0], hi[0]) for b in (lo[1], hi[1]) for c in (lo[2], hi[2])])
        p = self.flat(corner)[0]; self.off = np.floor(p.min(0)/fine)*fine-2*fine; size = np.ceil((p.max(0)-self.off)/fine+2).astype(int)*fine; self.w, self.h = size
    def flat(self, p):
        r = p-self.eye; z = r @ self.d
        return np.stack([(r @ self.x)*self.f/z, -(r @ self.y)*self.f/z], -1), z
    def project(self, p):
        xy, z = self.flat(p); return xy-self.off, z
    def rays(self):
        x = (np.arange(self.w)+.5+self.off[0])/self.f; y = -(np.arange(self.h)+.5+self.off[1])/self.f
        return self.d[None, None]+x[None, :, None]*self.x+y[:, None, None]*self.y

def draw(cam, tris, uvs, tex, two, shader=False):
    """Colour and cover per pixel of the camera, without light. shader: as the far shader does on red roof slopes."""
    xy, z = cam.project(tris); n = normals(tris)
    front = np.ones(len(tris), bool) if two else (n*(tris[:, 0]-cam.eye)).sum(1) < 0
    best, bary, _ = raster(xy, -1/z, cam.w, cam.h, front)
    hit = best >= 0; rgb = np.zeros((cam.h, cam.w, 3)); t = best[hit]
    near = bary[hit]/z[t]; near /= near.sum(1)[:, None]     # in true perspective, as the phone draws it
    c = sample(tex, (uvs[t]*near[:, :, None]).sum(1))
    if shader:
        roof = (n[t, 2] > .5) & (n[t, 2] < .95) & (c[:, 0] > c[:, 2]*2.2); c[roof, :3] *= SHADE
    rgb[hit] = c[:, :3]
    if tex.shape[2] == 4 and two: hit[hit] = c[:, 3] > .45
    return rgb, hit

# ---------- shapes

def pieces_of(tris):
    """Connected parts of the mesh."""
    key = np.round(tris.reshape(-1, 3)*200).astype(np.int64); _, ids = np.unique(key, axis=0, return_inverse=True); ids = ids.reshape(-1, 3)
    root = np.arange(ids.max()+1)
    def find(a):
        while root[a] != a: root[a] = root[root[a]]; a = root[a]
        return a
    for a, b, c in ids:
        a, b, c = find(a), find(b), find(c); root[b] = a; root[find(c)] = a
    got = {}
    for i, t in enumerate(ids): got.setdefault(find(t[0]), []).append(i)
    return [np.array(v) for v in got.values()]

def clip(tris, axis, lo, hi):
    """Corner points of the mesh between two planes across one axis."""
    p = tris.reshape(-1, 3); c = p[:, axis]; out = [p[(c >= lo-1e-4) & (c <= hi+1e-4)]]
    a = tris.reshape(-1, 3); b = tris[:, [1, 2, 0]].reshape(-1, 3)
    for q in (lo, hi):
        cut = (a[:, axis]-q)*(b[:, axis]-q) < 0
        if cut.any():
            f = ((q-a[cut, axis])/(b[cut, axis]-a[cut, axis]))[:, None]; out.append(a[cut]+(b[cut]-a[cut])*f)
    return np.concatenate(out)

def levels(tris, most):
    """Planes across each axis that carry the most surface."""
    n = normals(tris); area = np.linalg.norm(np.cross(tris[:, 1]-tris[:, 0], tris[:, 2]-tris[:, 0]), axis=1)/2
    lo, hi = tris.min((0, 1)), tris.max((0, 1)); out = []
    for k in range(3):
        flat = np.abs(n[:, k]) > .95; span = hi[k]-lo[k]; chosen = [lo[k], hi[k]]
        bins = np.round((tris[flat, 0, k]-lo[k])/max(span, 1e-6)*200).astype(int); weight = np.bincount(bins, area[flat], 201) if flat.any() else np.zeros(201)
        for i in np.argsort(-weight):
            q = lo[k]+i/200*span
            if weight[i] > 0 and all(abs(q-c) > span*.04 for c in chosen): chosen.append(q)
            if len(chosen) >= most: break
        for f in (.25, .5, .75):
            q = lo[k]+f*span
            if all(abs(q-c) > span*.08 for c in chosen): chosen.append(q)
        out.append(sorted(chosen))
    return out

def hull(points):
    """Closed convex solid: points (v,3) and triangles that face outwards."""
    b = bmesh.new(); vs = [b.verts.new(p) for p in points]
    got = bmesh.ops.convex_hull(b, input=vs)
    bmesh.ops.delete(b, geom=[g for g in set(got['geom_interior']+got['geom_unused']) if isinstance(g, bmesh.types.BMVert) and g.is_valid], context='VERTS')
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    bmesh.ops.dissolve_limit(b, angle_limit=.02, verts=b.verts, edges=b.edges)
    bmesh.ops.triangulate(b, faces=b.faces)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    b.verts.index_update(); v = np.array([p.co[:] for p in b.verts]); f = np.array([[p.index for p in q.verts] for q in b.faces], int); b.free()
    return (v, f) if len(f) >= 4 else None

def thick(p):
    """A flat set of points gets a few centimetres of thickness."""
    size = np.ptp(p, axis=0)
    for k in range(3):
        if size[k] < .06:
            a, b = p.copy(), p.copy(); a[:, k] -= .03; b[:, k] += .03; p = np.concatenate([a, b])
    return p

def support(p, dirs): return np.unique(np.argmax(p @ np.array(dirs, float).T, axis=0))

def shapes(p):
    """Light solids round one set of points."""
    p = thick(p); lo, hi = p.min(0), p.max(0); size = np.maximum(hi-lo, 1e-6)
    yield np.array([(a, b, c) for a in (lo[0], hi[0]) for b in (lo[1], hi[1]) for c in (lo[2], hi[2])])
    q = (p-lo)/size*2-1
    corners = [(a, b, c) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]
    yield p[support(q, corners)]                                                       # sloped and leaning solids
    yield p[support(q, corners+[(2.5, 0, 0), (-2.5, 0, 0), (0, 2.5, 0), (0, -2.5, 0), (0, 0, 2.5), (0, 0, -2.5)])]
    for axis in range(3):                                                              # prisms: gables, wedges, round towers
        a, b = [k for k in range(3) if k != axis]
        for turns in ((-.7, -.7), (.7, -.7), (0, 1)), ((-.7, .7), (.7, .7), (0, -1)), None:
            if turns is None:
                turns = [(math.cos(t), math.sin(t)) for t in (np.arange(6 if axis == 2 else 5)*2*math.pi/(6 if axis == 2 else 5)+(0 if axis == 2 else math.pi/2))]
                if np.ptp(q[:, axis]) <= 0: continue
            pick = support(q[:, [a, b]], turns)
            ring = p[pick][:, [a, b]]
            if len(pick) < 3: continue
            out = np.zeros((len(ring)*2, 3)); out[:, a] = np.tile(ring[:, 0], 2); out[:, b] = np.tile(ring[:, 1], 2); out[:, axis] = np.repeat([lo[axis], hi[axis]], len(ring))
            yield out

def candidates(tris, parts):
    lo, hi = tris.min((0, 1)), tris.max((0, 1)); sets = [tris.reshape(-1, 3)]
    pc = sorted(pieces_of(tris), key=lambda i: -np.prod(np.maximum(np.ptp(tris[i].reshape(-1, 3), axis=0), .3)))
    sets += [tris[i].reshape(-1, 3) for i in pc[:60]]
    for part, most, n in [(tris, 7, 0)]+[(tris[i], 3, k+1) for k, i in enumerate(pc[:8]) if len(i) > 12]:
        planes = levels(part, most)
        for k in range(3):
            for a in range(len(planes[k])):
                for b in range(a+1, len(planes[k])):
                    q = clip(part, k, planes[k][a], planes[k][b])
                    if len(q) >= 4: sets.append(q)
    for z0, z1 in zip(levels(tris, 6)[2], levels(tris, 6)[2][1:]):                    # storeys cut again across
        for k in (0, 1):
            cut = tris[(tris[:, :, 2].max(1) > z0+1e-3) & (tris[:, :, 2].min(1) < z1-1e-3)]
            if not len(cut): continue
            mid = (lo[k]+hi[k])/2
            for a, b in ((lo[k], mid), (mid, hi[k]), (lo[k], lo[k]+(hi[k]-lo[k])*.2), (hi[k]-(hi[k]-lo[k])*.2, hi[k])):
                q = clip(cut, k, a, b); q = q[(q[:, 2] >= z0-1e-3) & (q[:, 2] <= z1+1e-3)]
                if len(q) >= 4: sets.append(q)
    got, seen = [], set()
    for p in sets:
        for s in shapes(p):
            key = tuple(sorted(map(tuple, np.round(s*10).astype(int))))
            if key in seen or len(s) < 4: continue
            seen.add(key); h = hull(s)
            if h: got.append(h)
    return got

VIEWS = [(45, 1.6), (135, 1.6), (225, 1.6), (315, 1.6), (0, 1.6), (90, 1.6), (180, 1.6), (270, 1.6), (30, 35), (210, 35)]
WEIGHT = [1, 1, 1, 1, .5, .5, .5, .5, .35, .35]

def target_views(tris, two):
    out = []
    for turn, up in VIEWS:
        cam = Camera(tris, turn, up)
        small = max(cam.w, cam.h); fine = 1 if small > 90 else 2 if small > 45 else 3
        cam = Camera(tris, turn, up, fine=fine)
        if max(cam.w, cam.h) > 130: cam = Camera(tris, turn, up, fine=130/max(cam.w, cam.h)*fine)
        cam.w, cam.h = int(cam.w), int(cam.h)
        xy, z = cam.project(tris); n = normals(tris)
        front = np.ones(len(tris), bool) if two else (n*(tris[:, 0]-cam.eye)).sum(1) < 0
        best, _, zb = raster(xy, -1/z, cam.w, cam.h, front)
        out.append((cam, best >= 0, np.where(best >= 0, -1/np.where(np.isfinite(zb), zb, -1), np.inf)))
    return out

def depth_of(cam, rays, v, f):
    """Distance along the view axis to the near side of a convex solid, inf beside it."""
    xy, z = cam.project(v); best = np.full(cam.w*cam.h, np.inf)
    lo = np.clip(np.floor(xy.min(0)).astype(int), 0, [cam.w, cam.h]); hi = np.clip(np.ceil(xy.max(0)).astype(int)+1, 0, [cam.w, cam.h])
    if (hi <= lo).any(): return best
    r = rays[lo[1]:hi[1], lo[0]:hi[0]].reshape(-1, 3)
    n = normals(v[f]); d = (n*v[f[:, 0]]).sum(1)-n @ cam.eye      # inside: n.p <= d
    s = r @ n.T; t = d/np.where(np.abs(s) < 1e-9, 1e-9, s)
    enter = np.where(s < 0, t, -np.inf).max(1); leave = np.where(s >= 0, t, np.inf).min(1)
    z = np.where(enter <= leave, enter, np.inf)
    box = best.reshape(cam.h, cam.w); box[lo[1]:hi[1], lo[0]:hi[0]] = z.reshape(hi[1]-lo[1], hi[0]-lo[0])
    return best

def fit(name):
    """Greedy: add the solid that brings outline and depth closest, per triangle. Keeps every step, for the budget."""
    tris, uvs, tex, two = real(name)
    lo, hi = tris.min((0, 1)), tris.max((0, 1)); tol = max(.6, float(np.linalg.norm(hi-lo))*.05)
    views = target_views(tris, two); cands = candidates(tris, None)
    rays = [c.rays() for c, _, _ in views]
    sizes = [c.w*c.h for c, _, _ in views]; off = np.cumsum([0]+sizes)
    D = np.full((len(cands), off[-1]), np.inf, np.float32)
    for i, (v, f) in enumerate(cands):
        for k, (cam, mask, _) in enumerate(views): D[i, off[k]:off[k+1]] = depth_of(cam, rays[k], v, f)
    T = np.concatenate([z.ravel() for _, _, z in views]).astype(np.float32); on = np.isfinite(T)
    W = np.concatenate([np.full(sizes[k], WEIGHT[k]/max(views[k][1].sum(), 1)) for k in range(len(views))]).astype(np.float32)
    want = np.where(on, T, 0)
    def error(z, at=slice(None)):
        cover = np.isfinite(z); t = on[at]
        off_ = np.minimum(np.abs(np.where(cover, z, 0)-want[at])/tol, 1)
        return np.where(t, np.where(cover, .55*off_, 1.0), np.where(cover, 1.5, 0.0)).astype(np.float32)
    E = np.empty_like(D)
    for i in range(0, len(cands), 200): E[i:i+200] = error(D[i:i+200])
    cost = np.array([len(f) for _, f in cands]); empty = np.full(off[-1], np.inf, np.float32)
    most = 215
    def state(chosen): return D[chosen].min(0) if chosen else empty
    def overlap(z):
        got = []
        for k in range(4):
            a, b = np.isfinite(z[off[k]:off[k+1]]), on[off[k]:off[k+1]]; got.append((a & b).sum()/max((a | b).sum(), 1))
        return float(np.mean(got))
    chosen, steps, z = [], [], empty.copy()
    for turn in range(60):
        now = error(z); used = int(cost[chosen].sum()) if chosen else 0
        # the error of the union: where the new solid is nearer, its error holds, elsewhere the old one stays
        gain = np.empty(len(cands))
        for i in range(0, len(cands), 200):
            nearer = D[i:i+200] < z; gain[i:i+200] = ((now-E[i:i+200])*nearer) @ W
        gain[cost > most-used] = -1
        i = int(np.argmax(gain/cost**.6))
        if gain[i] <= .004: break
        chosen.append(i); z = np.minimum(z, D[i])
        for j in list(chosen) if len(chosen) <= 5 else []:   # trade an early choice for a better one, or drop it
            if j not in chosen: continue
            rest = [c for c in chosen if c != j]; zr = state(rest); now = error(zr); base = float(now @ W); room = most-int(cost[rest].sum())
            gain = np.empty(len(cands))
            for i in range(0, len(cands), 200): gain[i:i+200] = ((now-E[i:i+200])*(D[i:i+200] < zr)) @ W
            after = base-gain+.0015*cost; after[cost > room] = np.inf
            i = int(np.argmin(after)); kept = float(error(z) @ W)+.0015*cost[j]
            if rest and base <= kept-.0005 and base <= after[i]: chosen = rest; z = zr
            elif i != j and after[i] < kept-.002: chosen = rest+[i]; z = np.minimum(zr, D[i])
        steps.append(dict(tris=int(cost[chosen].sum()), overlap=overlap(z), error=float(error(z) @ W), use=list(chosen)))
    used = sorted({i for s in steps for i in s['use']}); where = {i: n for n, i in enumerate(used)}
    for s in steps: s['use'] = [where[i] for i in s['use']]
    (WORK/f'{name}.json').write_text(json.dumps(dict(steps=steps, solids=[[cands[i][0].tolist(), cands[i][1].tolist()] for i in used])))
    best = max(steps, key=lambda s: s['overlap'])
    print(f'SHAPE {name:15s} {len(cands):4d} tried, {best["overlap"]*100:.1f} % at {best["tris"]} tris', flush=True)

def allocate(all_, budget):
    """Share the triangles: first enough for a shape, then where one buys the most outline and depth."""
    large = {n for n, d in all_.items() if n in LARGE or max(v[2] for s in d['solids'] for v in s[0]) >= 19}
    curve = {}
    for n, d in all_.items():
        cap = 200 if n in large else 120; line = []
        if n == 'stadium': cap = 12       # island.gd draws its own copy of the stadium
        for s in d['steps']:
            if s['tris'] <= cap and (not line or (s['tris'] > line[-1]['tris'] and s['error'] < line[-1]['error'])): line.append(s)
        curve[n] = line or [d['steps'][0]]
    at = {n: 0 for n in all_}
    for n, line in curve.items():
        while at[n]+1 < len(line) and line[at[n]]['tris'] < 20 and line[at[n]]['overlap'] < .95: at[n] += 1
    total = sum(curve[n][at[n]]['tris'] for n in all_)
    while True:
        best = None
        for n, line in curve.items():
            a = line[at[n]]
            for k in range(at[n]+1, len(line)):
                b = line[k]; more = b['tris']-a['tris']
                if total+more > budget: continue
                gain = (min(b['overlap'], .955)-min(a['overlap'], .955))*(3 if a['overlap'] < .93 else 1)+(a['error']-b['error'])*.025
                if gain <= 0: continue
                if best is None or gain/more > best[0]: best = (gain/more, n, k, more)
        if best is None or best[0] < 2e-5: break
        at[best[1]] = best[2]; total += best[3]
    return {n: curve[n][at[n]] for n in all_}

# ---------- paint

# name of the side: right of the picture, up in the picture, the way it looks
SIDES = dict(f=((1, 0, 0), (0, 0, 1), (0, 1, 0)), b=((-1, 0, 0), (0, 0, 1), (0, -1, 0)),
             l=((0, -1, 0), (0, 0, 1), (1, 0, 0)), r=((0, 1, 0), (0, 0, 1), (-1, 0, 0)),
             t=((1, 0, 0), (0, 1, 0), (0, 0, -1)), u=((1, 0, 0), (0, -1, 0), (0, 0, 1)))
SIZE_OF = dict(f=1, b=1, l=1, r=1, t=.8, u=.3)

def spread(rgb, got):
    """Fill what is empty with the nearest paint."""
    rgb = rgb*got[..., None]; w = got.copy()
    while not w.all() and w.any():
        total = np.zeros_like(rgb); n = np.zeros(w.shape)
        for ax, d in ((0, 1), (0, -1), (1, 1), (1, -1)):
            m = np.roll(w, d, ax); c = np.roll(rgb, d, ax)
            edge = [slice(None)]*2; edge[ax] = 0 if d == 1 else -1; m[tuple(edge)] = False
            total += c*m[..., None]; n += m
        new = ~w & (n > 0); rgb[new] = total[new]/n[new][:, None]; w |= new
    return rgb

def stilts(name, solids):
    """A roof must not float. Where no solid reaches across a height the model does, its posts are put there."""
    span = sorted((v[:, 2].min(), v[:, 2].max()) for v, _ in solids); got = []; top = span[0][1]; gaps = []
    for lo, hi in span[1:]:
        if lo > top+.3: gaps.append((top, lo))
        top = max(top, hi)
    if not gaps: return got
    tris = real(name)[0]
    for lo, hi in gaps:
        cut = tris[(tris[:, :, 2].max(1) > lo+.05) & (tris[:, :, 2].min(1) < hi-.05)]
        if not len(cut): continue
        posts = []
        for i in pieces_of(cut):
            q = clip(cut[i], 2, lo, hi); size = np.ptp(q, axis=0) if len(q) >= 4 else np.zeros(3)
            if size[2] > (hi-lo)*.6 and size[:2].max() < .7: posts.append(q)
        middle = cut.reshape(-1, 3).mean(0)
        for q in sorted(posts, key=lambda q: -np.linalg.norm((q.mean(0)-middle)[:2]))[:4]:      # the corner ones
            a, b = q.min(0), q.max(0); a[2], b[2] = lo-.1, hi+.1
            a[:2], b[:2] = np.minimum(a[:2], (a[:2]+b[:2])/2-.12), np.maximum(b[:2], (a[:2]+b[:2])/2+.12)
            got.append(hull(np.array([(x, y, z) for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])])))
    return got

def box(a, b):
    return hull(np.array([(x, y, z) for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])]))

def beam(a, b, width):
    a, b = np.array(a), np.array(b); d = b-a
    side = np.cross(d, (0, 0, 1))
    if np.linalg.norm(side) < 1e-6: side = np.cross(d, (0, 1, 0))
    side /= np.linalg.norm(side)
    up = np.cross(d, side); up /= max(np.linalg.norm(up), 1e-6)
    return hull(np.array([p+width/2*(s*side+t*up) for p in (a, b) for s in (-1, 1) for t in (-1, 1)]))

def crane_solids():
    """Keep the fitted machinery and reinforce its measured long members."""
    path = WORK/'port_crane.json'
    if not path.exists(): fit('port_crane')
    data = json.loads(path.read_text())
    step = max((v for v in data['steps'] if v['tris'] <= 196), key=lambda v: v['overlap'])
    parts = [(np.array(data['solids'][i][0]), np.array(data['solids'][i][1])) for i in step['use']]
    parts.extend((beam((0, -18.61, 22.8), (0, 3.0, 23.5), .8),
                  beam((0, -18.61, 23.4), (0, 5.6, 29.1), .18),
                  beam((0, 5.6, 29.1), (0, 13.72, 23.9), .18),
                  beam((-4.4, 0, 0), (-3.35, 1.15, 12.9), 1.75),
                  beam((4.3, 10.3, 0), (3.3, 8.95, 12.9), 1.75)))
    return parts

def bake(model, side, box, w, h, behind=None):
    """The real model seen flat from one side, w by h texels that span box = (u0, u1, v0, v1)."""
    tris, uvs, tex, two = model; a, b, d = (np.array(q, float) for q in SIDES[side]); u0, u1, v0, v1 = box; fine = 4
    xy = np.stack([(tris @ a-u0)/(u1-u0)*w*fine, (v1-tris @ b)/(v1-v0)*h*fine], -1); n = normals(tris)
    front = np.ones(len(tris), bool) if two else n @ d < -1e-4
    if behind is not None: front &= (tris @ d).min(1) > behind      # only what lies past this depth
    if not front.any(): return None
    best, bary, _ = raster(xy, tris @ d, w*fine, h*fine, front)
    hit = best >= 0; rgb = np.zeros((h*fine, w*fine, 3)); c = sample(tex, (uvs[best[hit]]*bary[hit][:, :, None]).sum(1))
    rgb[hit] = c[:, :3]
    if two: hit[hit] = c[:, 3] > .45
    count = hit.reshape(h, fine, w, fine).sum((1, 3)); total = (rgb*hit[..., None]).reshape(h, fine, w, fine, 3).sum((1, 3))
    got = count > 0; out = total/np.maximum(count, 1)[..., None]
    if behind is not None and (got.mean() < .5 or out[got].mean() < .12): return None       # nothing worth painting back there
    if not got.any(): out[:] = sample(tex, uvs.mean(1))[:, :3].mean(0); got[:] = True
    return spread(out, count >= 3 if (count >= 3).any() else got)

def hidden(model, p, side):
    """Depth past which to paint this face, when the model shows something well in front of it: the inside of a shed."""
    tris, _, _, two = model; a, b, d = (np.array(q, float) for q in SIDES[side])
    pts = np.array([p.mean(0)]+[p.mean(0)*.4+c*.6 for c in p]+[(p[i]+p[i-1])*.4+p[i-2]*.2 for i in range(3)])
    q = np.stack([tris @ a, tris @ b], -1); z = tris @ d
    if not two: keep = normals(tris) @ d < -1e-4; q, z = q[keep], z[keep]
    covered = 0
    for at in pts:
        u, v = q[:, 1]-q[:, 0], q[:, 2]-q[:, 0]; r = np.array([at @ a, at @ b])-q[:, 0]
        det = u[:, 0]*v[:, 1]-u[:, 1]*v[:, 0]; ok = np.abs(det) > 1e-9; det = np.where(ok, det, 1)
        s = (r[:, 0]*v[:, 1]-r[:, 1]*v[:, 0])/det; t = (u[:, 0]*r[:, 1]-u[:, 1]*r[:, 0])/det; ok &= (s >= 0) & (t >= 0) & (s+t <= 1)
        if ok.any(): covered += (z[ok, 0]*(1-s[ok]-t[ok])+z[ok, 1]*s[ok]+z[ok, 2]*t[ok]).min() < at @ d-2.5
    return float(p.mean(0) @ d)-.8 if covered >= len(pts)*.7 else None

def side_of(n):
    if n[2] > .55: return 't'
    if n[2] < -.75: return 'u'
    return max('fblr', key=lambda s: -float(np.dot(n, SIDES[s][2])))

def pack(sizes):
    """Shelves, tallest first. sizes: key -> (w, h) with padding. None when it does not fit."""
    x = y = row = 0; at = {}
    for k, (w, h) in sorted(sizes.items(), key=lambda q: (-q[1][1], -q[1][0])):
        if x+w > SIZE: x, y, row = 0, y+row, 0
        if y+h > SIZE or w > SIZE: return None
        at[k] = (x, y); x += w; row = max(row, h)
    return at

def build():
    # The saved GLB is the source of untouched meshes when scratch fits have been cleaned.
    old = glb(ROOT/'assets/far_houses/FarHouses.glb')[2]
    chosen = {n: [(tri, np.array([[0, 1, 2]])) for tri in old[n][0]]
              for n in NAMES if n != 'port_crane'}
    chosen['port_crane'] = crane_solids()
    total = sum(len(f) for solids in chosen.values() for _, f in solids)
    assert total <= BUDGET, f'{total} triangles exceeds {BUDGET}'
    plan = {}
    for name in NAMES:
        solids, model = chosen[name], real(name)
        faces = []
        for si, (v, f) in enumerate(solids):
            for t, n in zip(f, normals(v[f])):
                if n[2] < -.9 and v[t][:, 2].max() < .05: side = 't'      # lies on the ground, nobody sees it
                else:
                    side = side_of(n)
                    mid = v[t].mean(0)
                    roofed = side == 't' and n[2] > .9 and any(j != si and (o.min(0)[:2] < mid[:2]).all() and (o.max(0)[:2] > mid[:2]).all() and o.max(0)[2] > mid[2]+2 for j, (o, _) in enumerate(solids))
                    if name in REFIT | {'hangar'} and (side in 'fblr' and abs(n[2]) < .3 or roofed):
                        past = hidden(model, v[t], side)
                        if past is not None: side = f'{side}{round(past)}'
                faces.append((v, t, n, side, si))
        boxes = {}
        for v, t, n, side, _ in faces:
            a, b, _ = (np.array(q, float) for q in SIDES[side[0]]); p = v[t]
            u, w = p @ a, p @ b; box = [u.min(), u.max(), w.min(), w.max()]
            if side in boxes: o = boxes[side]; box = [min(o[0], box[0]), max(o[1], box[1]), min(o[2], box[2]), max(o[3], box[3])]
            boxes[side] = box
        plan[name] = (solids, faces, boxes)
    detail = lambda n: DETAIL.get(n, 1.5)          # the thirteen small shops: little room, seen from closest
    def sizes(k):
        return {(name, side): (max(3, round((box[1]-box[0])*k*detail(name)*SIZE_OF[side[0]]))+2*PAD,
                               max(3, round((box[3]-box[2])*k*detail(name)*SIZE_OF[side[0]]))+2*PAD)
                for name, (_, _, boxes) in plan.items() for side, box in boxes.items()}
    k = 40.0
    while (place := pack(sizes(k))) is None: k *= .97
    size = sizes(k); print(f'ATLAS {len(size)} views at {k:.2f} texels for a metre')
    canvas = np.full((SIZE, SIZE, 3), .3); chart = {}
    for name, (_, _, boxes) in plan.items():
        model = real(name)
        for side, box in boxes.items():
            (x, y), (W, H) = place[name, side], size[name, side]; w, h = W-2*PAD, H-2*PAD
            u0, u1, v0, v1 = box
            if u1-u0 < .02: u1 = u0+.02
            if v1-v0 < .02: v1 = v0+.02
            wall_model = model
            if name == 'village_house' and side[0] in 'lr':
                tris, uvs, tex, two = model
                keep = tris[:, :, 2].max(1) < 4.0
                wall_model = tris[keep], uvs[keep], tex, two
            img = bake(wall_model, side[0], (u0, u1, v0, v1), w, h, int(side[1:]) if side[1:] else None)
            if img is None: img = bake(model, side[0], (u0, u1, v0, v1), w, h)
            canvas[y:y+H, x:x+W] = np.pad(img, ((PAD, PAD), (PAD, PAD), (0, 0)), 'edge')
            chart[name, side] = (x+PAD, y+PAD, w/(u1-u0), h/(v1-v0), u0, v1, w, h)
    # red roof slopes: lighter here, because the far shader darkens them
    lift = np.zeros((SIZE, SIZE), bool)
    out = {}
    for name, (solids, faces, _) in plan.items():
        got = []
        for v, t, n, side, si in faces:
            x, y, sx, sy, u0, v1, w, h = chart[name, side]; a, b, _ = (np.array(q, float) for q in SIDES[side[0]]); p = v[t]
            px = np.clip((p @ a-u0)*sx, .25, w-.25)+x; py = np.clip((v1-p @ b)*sy, .25, h-.25)+y
            got.append((p, np.stack([px/SIZE, 1-py/SIZE], 1), si))
            if .5 < n[2] < .95:
                xy = np.stack([px, py], 1)[None]; lo = np.floor(xy.min(1)[0]).astype(int)-1; hi = np.ceil(xy.max(1)[0]).astype(int)+1
                best, _, _ = raster(xy-lo, np.zeros((1, 3)), *(hi-lo), np.ones(1, bool))
                m = best >= 0
                for ax in (0, 1): m |= np.roll(m, 1, ax) | np.roll(m, -1, ax)
                lift[lo[1]:hi[1], lo[0]:hi[0]] |= m
        out[name] = got
    red = lift & (canvas[..., 0] > canvas[..., 2]*2.2); canvas[red] = np.minimum(canvas[red]/SHADE, 1)
    export(out, canvas)

def export(out, canvas):
    kit.start()
    A = kit.Atlas.__new__(kit.Atlas); A.size, A.rgb, A.at, A.solid, A.alpha = SIZE, canvas, {}, {}, False
    A.ground = np.zeros((SIZE, SIZE), bool)      # every texel is paint of a model, none is studio background
    kit.ATLAS = A
    M = kit.material('FarHouses', A, metal=.25); root = kit.pivot('FarHouses', (0, 0, 0)); total = 0
    for name in NAMES:
        verts, faces, uvs, known = [], [], [], {}
        for p, uv, solid in out[name]:
            face = []
            for q in p:
                key = (solid, *np.round(q, 4))   # corners are shared inside one solid only, so solids do not bend each other's light
                if key not in known: known[key] = len(verts); verts.append(q)
                face.append(known[key])
            faces.append(face); uvs += list(uv)
        me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); layer = me.uv_layers.new(name='UV').data
        for i, loop in enumerate(layer): loop.uv = uvs[i]
        me.materials.append(M); me.polygons.foreach_set('use_smooth', [True]*len(faces)); me.set_sharp_from_angle(angle=math.radians(40))
        ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); ob.parent = root; total += len(faces)
        print(f'FAR {name:15s} {len(faces):3d} tris')
    print(f'FAR TOTAL {len(NAMES)} buildings, {total} triangles')
    # This atlas is rebuilt from the real models; only the game assets are outputs.
    from trim import trim
    trim('FarHouses')
    dest = ROOT/'assets/far_houses'; settings = bpy.context.scene.render.image_settings
    for im in (bpy.data.images['FarHouses'], bpy.data.images['FarHouses_RMA']):
        settings.file_format = 'WEBP'; settings.quality = 100 if im.name == 'FarHouses' else 92
        settings.color_mode = 'RGB'
        bpy.context.scene.view_settings.view_transform = 'Raw' if im.name != 'FarHouses' else 'Standard'
        im.save_render(str(dest/f'{im.name}.webp'))
    bpy.ops.export_scene.gltf(filepath=str(dest/'FarHouses.glb'), export_format='GLB', export_yup=True,
                              export_image_format='NONE', export_animations=False, export_vertex_color='MATERIAL')
    print('BUILT FarHouses triangles', total)

# ---------- check

def check():
    _, _, parts = glb(ROOT/'assets/far_houses/FarHouses.glb'); paint = texture(ROOT/'assets/far_houses/FarHouses.webp')
    cells, rows = [], {}
    for name in NAMES:
        tris, uvs, tex, two = real(name); ft, fu = parts[name]; fine = 4; over, diff, strip = [], [], []
        for turn in (45, 135, 225, 315):
            cam = Camera(tris, turn, fine=fine); cam.w, cam.h = int(cam.w), int(cam.h)
            rgb, hit = draw(cam, tris, uvs, tex, two); frgb, fhit = draw(cam, ft, fu, paint, False, shader=True)
            h, w = cam.h//fine, cam.w//fine
            def small(c, m):
                n = m.reshape(h, fine, w, fine).sum((1, 3)); s = (c*m[..., None]).reshape(h, fine, w, fine, 3).sum((1, 3))
                return s/np.maximum(n, 1)[..., None], n >= fine*fine/2
            a, am = small(rgb, hit); b, bm = small(frgb, fhit)
            over.append((am & bm).sum()/max((am | bm).sum(), 1)); diff.append(np.abs(a-b)[am & bm].mean()*255)
            strip.append((np.where(am[..., None], a, np.array((.62, .7, .8))), np.where(bm[..., None], b, np.array((.62, .7, .8)))))
        rows[name] = (float(np.mean(over))*100, float(np.mean(diff)), len(ft))
        cells.append((name, strip))
        print(f'CHECK {name:15s} overlap {rows[name][0]:5.1f} %  colour {rows[name][1]:5.1f}  {rows[name][2]:3d} tris', flush=True)
    o = np.array([r[0] for r in rows.values()]); c = np.array([r[1] for r in rows.values()])
    print(f'CHECK ALL: overlap {o.mean():.1f} % (worst {o.min():.1f}), colour {c.mean():.1f} (worst {c.max():.1f}), under 93 %: {(o < 93).sum()}, over 10: {(c > 10).sum()}, {sum(r[2] for r in rows.values())} triangles')
    (WORK/'check.json').write_text(json.dumps(rows))
    sheet(cells, rows)

def sheet(cells, rows):
    """One row of cells for a building: four corners, real above its copy. Red bar: below the target."""
    T = 120; cols = 5; cw, ch = T*4+12, T*2+22
    out = np.full((ch*math.ceil(len(cells)/cols), cw*cols, 3), .12)
    for i, (name, strip) in enumerate(cells):
        x0, y0 = i % cols*cw+6, i//cols*ch+4
        k = min(T/max(max(a.shape[:2]) for a, _ in strip), 6)
        for n, pair in enumerate(strip):
            for j, img in enumerate(pair):
                h, w = img.shape[:2]; nh, nw = int(h*k), int(w*k)
                big = img[(np.arange(nh)/k).astype(int)][:, (np.arange(nw)/k).astype(int)]
                out[y0+14+j*T+(T-nh)//2:y0+14+j*T+(T-nh)//2+nh, x0+n*T+(T-nw)//2:x0+n*T+(T-nw)//2+nw] = big
        over, diff, tris = rows[name]
        write_text(out, x0, y0+2, f'{name} {over:.0f}% {diff:.0f} {tris}T', (1, .4, .3) if over < 93 or diff > 10 else (1, 1, 1))
    im = bpy.data.images.new('sheet', out.shape[1], out.shape[0]); q = np.ones((*out.shape[:2], 4), np.float32); q[..., :3] = out[::-1]
    im.pixels.foreach_set(q.ravel()); im.filepath_raw = str(ROOT/'tmp/far_check.png'); im.file_format = 'PNG'; im.save()

FONT = dict(zip('abcdefghijklmnopqrstuvwxyz0123456789_% T', (
    '25755 65656 34443 65556 74647 74644 34553 55755 72227 11152 55655 44447 57755 65555 25552 65644 25563 65655 34216 72222 55557 55552 55775 55255 55222 71247 '
    '75557 26227 61247 61216 55711 74616 34652 71222 25252 25316 00007 51245 00000 72222').split()))
def write_text(img, x, y, text, colour):
    for ch in text:
        for r, bits in enumerate(FONT.get(ch, FONT.get(ch.lower(), '00000'))):
            for c in range(3):
                if int(bits) & (4 >> c): img[y+r*2:y+r*2+2, x+c*2:x+c*2+2] = colour
        x += 8

def main():
    words = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    WORK.mkdir(parents=True, exist_ok=True)
    missing = [n for n in NAMES if not (ROOT/f'assets/{n}/{camel(n)}.glb').exists()]
    assert not missing, f'no real model: {missing}'
    step = words[0] if words else 'all'
    if step in ('all', 'shapes'):
        for name in words[1:] or NAMES: fit(name)
    if step in ('all', 'build'): build()
    if step in ('all', 'check'): check()

main()
