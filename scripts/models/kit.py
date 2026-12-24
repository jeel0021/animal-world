"""Build light game models straight from the approved pictures.
A model is simple solid shapes whose size is measured on the picture. Every face takes its paint from the picture it
faces, so nothing is painted by hand and the model always matches the concept. All crops share one atlas and one material.
Metres, z up, front towards -y, right side at -x. Runs inside Blender."""
import bpy, math
import numpy as np
from pathlib import Path
from mathutils import Vector as V
ROOT = Path.cwd(); PAD = 5; ATLAS = None

def picture(path):
    """Rows from the top, RGB 0..1 as painted."""
    im = bpy.data.images.load(str(ROOT/'concept'/path), check_existing=True); w, h = im.size
    px = np.empty(w*h*4, np.float32); im.pixels.foreach_get(px); return px.reshape(h, w, 4)[::-1, :, :3].copy()
def studio(rgb): return np.median(np.concatenate([rgb[0], rgb[-1], rgb[:, 0], rgb[:, -1]]), 0)
def near(m): return m | np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)
def painted(rgb, grey):
    """True on every painted pixel, also blue-grey steel and glass. The studio background is one perfectly flat colour, so only flat spots of exactly that colour are background, with the blurred pixel round them. Openings stay open."""
    flat = np.abs(rgb-grey).max(2) <= .001
    for _ in range(3): flat = ~near(~flat)
    for _ in range(4): flat = near(flat)
    return ~flat
def object_mask(rgb, grey=None):
    """True where the picture shows the thing itself, False on the grey studio background. Closed gaps inside it count as the thing."""
    m = np.abs(rgb-(studio(rgb) if grey is None else grey)).max(2) > .055; run = lambda q, a: np.maximum.accumulate(q, a) & np.flip(np.maximum.accumulate(np.flip(q, a), a), a); return m | (run(m, 0) & run(m, 1))
def spread(rgb, steps=48, solid=None):
    """Replace the grey studio background by the nearest paint, so no grey edge shows on the model."""
    if solid is None: solid = np.abs(rgb-np.median(np.concatenate([rgb[0], rgb[-1], rgb[:, 0], rgb[:, -1]]), 0)).max(2) > .055
    for _ in range(2):   # one pixel in from the edge, where paint and background mix
        s = solid; solid = s & np.roll(s, 1, 0) & np.roll(s, -1, 0) & np.roll(s, 1, 1) & np.roll(s, -1, 1)
    if not solid.any(): return rgb
    out = rgb*solid[..., None]; w = solid.astype(np.float32)
    for _ in range(steps):
        n = sum(np.roll(w, d, a) for d in (1, -1) for a in (0, 1)); c = sum(np.roll(out*w[..., None], d, a) for d in (1, -1) for a in (0, 1)); new = (w == 0) & (n > 0)
        out[new] = c[new]/n[new][:, None]; w[new] = 1
    out[w == 0] = rgb[solid].mean(0); return out
def shrink(a, k):
    """Resize with every source pixel counted."""
    def axis(a, n):
        m = a.shape[0]; e = np.linspace(0, m, n+1); c = np.concatenate([np.zeros((1,)+a.shape[1:], np.float64), np.cumsum(a, 0, dtype=np.float64)]); i = np.minimum(e.astype(int), m-1); f = (e-i).reshape((-1,)+(1,)*(a.ndim-1))
        at = c[i]*(1-f)+c[i+1]*f; return np.diff(at, axis=0)*n/m
    h, w = max(2, round(a.shape[0]*k)), max(2, round(a.shape[1]*k)); return axis(axis(a, h).swapaxes(0, 1), w).swapaxes(0, 1)

class Atlas:
    """crops: name -> (picture, left, top, right, bottom, detail). detail is the size kept compared with the others."""
    def __init__(self, crops, size=1024, keep=(), masks={}):
        self.size, self.at = size, {}; k = 2.0
        while True:   # largest scale at which every crop fits on shelves
            k *= .97; x = y = row = 0; ok = True; place = {}
            for n, (f, l, t, r, b, d) in sorted(crops.items(), key=lambda q: -(q[1][4]-q[1][2])*q[1][5]):
                w, h = round((r-l)*k*d)+2*PAD, round((b-t)*k*d)+2*PAD
                if x+w > size: x, y, row = 0, y+row, 0
                if w > size or y+h > size: ok = False; break
                place[n] = (x, y); x += w; row = max(row, h)
            if ok: break
        self.rgb = np.full((size, size, 3), .3); src = {}; self.solid = {}; self.ground = np.zeros((size, size), bool); self.alpha = False
        for n, (f, l, t, r, b, d) in crops.items():
            if isinstance(f, np.ndarray): c = shrink(f, k*d); m = masks[n]   # already cut out and cleaned
            else:
                if f not in src: src[f] = picture(f)
                c = src[f][t:b, l:r]; grey = studio(src[f]); real = painted(c, grey); m = np.ones(c.shape[:2], bool) if n in keep else object_mask(c, grey) | real; c = shrink(c if n in keep else spread(c, 48, real), k*d)
            x, y = place[n]; h, w = c.shape[:2]
            self.rgb[y:y+h+2*PAD, x:x+w+2*PAD] = np.pad(c, ((PAD, PAD), (PAD, PAD), (0, 0)), 'edge'); self.at[n] = (x+PAD, y+PAD, w/(r-l), h/(b-t), l, t, r, b); self.solid[n] = m; g = m[np.minimum((np.arange(h)*m.shape[0]/h).astype(int), m.shape[0]-1)][:, np.minimum((np.arange(w)*m.shape[1]/w).astype(int), m.shape[1]-1)]; self.ground[y+PAD:y+PAD+h, x+PAD:x+PAD+w] = ~g
        for d in range(3): g = self.ground; self.ground = g & np.roll(g, 1, 0) & np.roll(g, -1, 0) & np.roll(g, 1, 1) & np.roll(g, -1, 1)   # a bleed of three pixels round every shape is safe to touch
        global ATLAS; ATLAS = self; print(f'ATLAS {len(crops)} crops at {k:.2f}')
    def uv(self, name, px, py):
        """Picture pixel to texture coordinate, held inside the painted thing: a point on the background moves to the nearest paint in its row, or in its column."""
        x, y, sx, sy, l, t, r, b = self.at[name]; px, py = min(max(px, l+1), r-1), min(max(py, t+1), b-1); m = self.solid[name]; i, j = int(py-t), int(px-l)
        if not m[i, j]:
            row, col = np.flatnonzero(m[i]), np.flatnonzero(m[:, j]); a = row[np.abs(row-j).argmin()] if len(row) else None; c = col[np.abs(col-i).argmin()] if len(col) else None
            if a is not None and (c is None or abs(a-j) <= abs(c-i)): px = l+a+(2 if a > j else -1)
            elif c is not None: py = t+c+(2 if c > i else -1)
        return (x+(px-l)*sx)/self.size, 1-(y+(py-t)*sy)/self.size
    def face(self, name, pts):
        """Coordinates of a whole face. When one corner lies beside the thing and moves to the paint, every corner of the same column or row moves with it, so upright lines stay upright."""
        x, y, sx, sy, l, t, r, b = self.at[name]; got = [self.uv(name, *p) for p in pts]; new = [[(u*self.size-x)/sx+l, ((1-v)*self.size-y)/sy+t] for u, v in got]
        for a in (0, 1):
            mid = sum(p[a] for p in pts)/len(pts)
            for i, p in enumerate(pts):
                same = [new[j][a] for j, q in enumerate(pts) if abs(q[a]-p[a]) < 1.5]; got[i] = (*got[i][:a], (min(same) if p[a] > mid else max(same)), *got[i][a+1:])
        return [((x+(px-l)*sx)/self.size, 1-(y+(py-t)*sy)/self.size) for px, py in got]
    def image(self, name, rgb, srgb):
        im = bpy.data.images.new(name, self.size, self.size, alpha=self.alpha and srgb); im.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'
        a = np.ones((self.size, self.size, 4), np.float32); a[..., :3] = np.clip(rgb, 0, 1)[::-1]; a[..., 3] = 1 if not (self.alpha and srgb) else self.clear[::-1]; im.pixels.foreach_set(a.ravel()); im.pack(); return im
    def mask(self, metal=.55):
        """Roughness and metal guessed from the paint: pale grey is steel, strong colour is lacquer, the rest is dull."""
        c = self.rgb; hi, lo = c.max(2), c.min(2); sat = (hi-lo)/np.maximum(hi, .02); steel = np.clip((.30-sat)/.14, 0, 1)*np.clip((hi-.42)/.15, 0, 1); lacquer = np.clip((sat-.55)/.2, 0, 1)*np.clip((hi-.15)/.15, 0, 1)
        return np.stack([.88-.48*steel-.42*lacquer*(1-steel), metal*steel, np.ones_like(hi)], 2)   # like the heroes: roughness, metal, occlusion

def fold(pts, uv, normal, limit):
    """A face seen edge-on in its picture would get one line of paint pulled long. Fold the paint around the edge instead: same place, same scale, running on over the thing."""
    n = ATLAS.size; x = max((pts[i]-pts[i-1] for i in range(len(pts))), key=lambda e: e.length).normalized(); y = normal.cross(x); P = np.array([[(p-pts[0]).dot(x), (p-pts[0]).dot(y)] for p in pts]); U = np.array(uv)*n
    if np.ptp(U, 0).max() < 3: return uv   # one plain colour on purpose
    c, d = P.mean(0), U.mean(0); u, s, v = np.linalg.svd(np.linalg.lstsq(P-c, U-d, rcond=None)[0].T)
    if s[1] >= s[0]/5: return uv
    q = (P-c) @ v.T
    if np.ptp(q[:, 1]) > limit: return uv   # too wide for an edge: it needs its own paint, and the inspection will say so
    w = np.array([-u[1, 0], u[0, 0]]); box = next((b for b in ATLAS.at.values() if b[0] <= d[0]+1 and d[0]-1 <= b[0]+(b[6]-b[4])*b[2] and b[1] <= n-d[1]+1 and n-d[1]-1 <= b[1]+(b[7]-b[5])*b[3]), None)
    if box is None: return uv
    l, t = box[0], box[1]; r, b = l+(box[6]-box[4])*box[2]-1, t+(box[7]-box[5])*box[3]-1
    for k in (1, .7, .45, .25):
        best = None
        for side in (1, -1):
            far = q[:, 1]-q[:, 1].min() if side > 0 else q[:, 1]-q[:, 1].max(); o = d+np.outer(q[:, 0]*s[0], u[:, 0])+np.outer(far*s[0]*k, w); grid = [(o[i]*(1-f)+o[j]*f) for i in range(len(o)) for j in range(i) for f in (0, .25, .5, .75, 1)]
            bad = sum(not (l <= g[0] <= r and t <= n-g[1] <= b) or ATLAS.ground[int(min(max(n-g[1], 0), n-1)), int(min(max(g[0], 0), n-1))] for g in grid)/len(grid)
            if best is None or bad < best[0]: best = (bad, o)
        if best[0] < .04: return [tuple(g/n) for g in best[1]]
    return uv

class Mesh:
    """Collects faces of one object. paint(points, normal) returns one texture coordinate per point."""
    edge = .3   # metres: faces thinner than this get their paint folded round the edge, 0 switches it off
    def __init__(self, paint): self.v, self.f, self.uv, self.flat, self.paint = [], [], [], [], paint
    def face(self, pts, paint=None, flat=False):
        pts = [V(p) for p in pts]; pts = [p for i, p in enumerate(pts) if (p-pts[i-1]).length > 1e-5]
        if len(pts) < 3: return
        n = sum(((pts[i]-pts[0]).cross(pts[i+1]-pts[0]) for i in range(1, len(pts)-1)), V())
        if n.length < 1e-9: return
        k = len(self.v); self.v += pts; self.f.append(tuple(range(k, k+len(pts)))); u = (paint or self.paint)(pts, n.normalized()); self.uv += fold(pts, u, n.normalized(), self.edge) if self.edge else u; self.flat.append(flat)
    def loft(self, rings, paint=None, caps=True, closed=True, flat=False):
        """Skin over rings with the same number of points. A closed body always faces outwards, whatever way its rings go round."""
        n = len(rings[0])
        if caps and closed:
            q = [[V(p) for p in r] for r in rings]; c = sum((p for r in q for p in r), V())/(n*len(q)); vol = lambda *f: sum((f[0]-c).dot((f[i]-c).cross(f[i+1]-c)) for i in range(1, len(f)-1))
            if sum(vol(a[i], a[(i+1) % n], b[(i+1) % n], b[i]) for a, b in zip(q, q[1:]) for i in range(n))+vol(*q[0][::-1])+vol(*q[-1]) < 0: rings = [list(r)[::-1] for r in rings]
        for a, b in zip(rings, rings[1:]):
            for i in range(n if closed else n-1): j = (i+1) % n; self.face([a[i], a[j], b[j], b[i]], paint, flat)
        if caps and closed: self.face(rings[0][::-1], paint, True); self.face(rings[-1], paint, True)
    def tube(self, path, r, sides=6, paint=None, caps=True):
        path = [V(p) for p in path]; r = r if isinstance(r, (list, tuple)) else [r]*len(path); rings = []; up = None
        for i, p in enumerate(path):
            d = ((path[min(i+1, len(path)-1)]-p).normalized()+(p-path[max(i-1, 0)]).normalized()).normalized()
            up = (V((0, 0, 1)) if abs(d.z) < .9 else V((0, 1, 0))) if up is None else up; up = (up-d*up.dot(d)).normalized(); w = d.cross(up)
            rings.append([p+(up*math.cos(a)+w*math.sin(a))*r[i] for a in (2*math.pi*k/sides for k in range(sides))])
        self.loft(rings, paint, caps)
    def lathe(self, at, axis, profile, segs, paint=None, caps=False):
        """profile: (distance along the axis, radius)."""
        a = V(axis).normalized(); up = V((0, 0, 1)) if abs(a.z) < .9 else V((0, 1, 0)); up = (up-a*up.dot(a)).normalized(); w = a.cross(up)
        self.loft([[V(at)+a*t+(up*math.cos(q)+w*math.sin(q))*max(r, 1e-4) for q in (2*math.pi*k/segs for k in range(segs))] for t, r in profile], paint, caps)
    def box(self, lo, hi, paint=None, bevel=0):
        """Upright box. bevel cuts the four standing edges."""
        (a, b, c), (d, e, f) = lo, hi; q = bevel; o = [(a+q, b), (d-q, b), (d, b+q), (d, e-q), (d-q, e), (a+q, e), (a, e-q), (a, b+q)] if q else [(a, b), (d, b), (d, e), (a, e)]
        self.loft([[(x, y, c) for x, y in o], [(x, y, f) for x, y in o]], paint, True, True, True)
    def plate(self, outline, thick, paint=None):
        """Flat shape in the y-z plane, given as (y, z), centred on x = at of each point's third value or 0."""
        l = [V((thick/2+(p[2] if len(p) > 2 else 0), p[0], p[1])) for p in outline]; r = [V((-thick/2+(p[2] if len(p) > 2 else 0), p[0], p[1])) for p in outline]
        if sum(l[i-1].y*l[i].z-l[i].y*l[i-1].z for i in range(len(l))) < 0: l.reverse(); r.reverse()
        self.face(l, paint, True); self.face(r[::-1], paint, True)
        for i in range(len(l)): self.face([l[i-1], r[i-1], r[i], l[i]], paint, True)
    def mirror(self, start=0):
        """Copy the faces made since `start` to the other side."""
        for f in list(range(start, len(self.f))):
            q = self.f[f][::-1]; k = len(self.v); self.v += [V((-self.v[i].x, self.v[i].y, self.v[i].z)) for i in q]; self.uv += [self.uv[i] for i in q]; self.f.append(tuple(range(k, k+len(q)))); self.flat.append(self.flat[f])
    def build(self, name, material, parent=None, at=(0, 0, 0), angle=40):
        """Weld, smooth and place. Vertices are given in model space, at is the pivot."""
        me = bpy.data.meshes.new(name); at = V(at); me.from_pydata([p-at for p in self.v], [], self.f); u = me.uv_layers.new(name='UV').data
        for i, l in enumerate(me.loops): u[i].uv = self.uv[l.vertex_index]
        me.materials.append(material); me.polygons.foreach_set('use_smooth', [True]*len(self.f)); ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
        import bmesh; b = bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b, verts=b.verts, dist=.0004); bmesh.ops.triangulate(b, faces=b.faces); b.to_mesh(me); b.free()
        me.set_sharp_from_angle(angle=math.radians(angle)); ob.parent = parent; ob.location = at-(world(parent) if parent else V()); self.tris = len(me.polygons); return ob
def world(o): return o.location+(world(o.parent) if o.parent else V())
def pivot(name, at, parent=None):
    o = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(o); o.parent = parent; o.location = V(at)-(world(parent) if parent else V()); return o

def touch(root, seat, peg, turner, grip):
    """Where a driver touches the vehicle, for the left side, mirrored about the seat: the ball of the foot, and the middle of the bar in the fist on the part that turns."""
    for n, s in (('L', 1), ('R', -1)): pivot('Socket_Peg_'+n, V((seat.x+s*(peg.x-seat.x), peg.y, peg.z)), root); pivot('Socket_Grip_'+n, V((seat.x+s*(grip.x-seat.x), grip.y, grip.z)), turner)
def start(): [bpy.data.objects.remove(o, do_unlink=True) for o in list(bpy.data.objects)]
def material(name, atlas, **k):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; c = t.nodes.new('ShaderNodeTexImage'); c.image = atlas.image(name, atlas.rgb, True); t.links.new(c.outputs[0], b.inputs['Base Color'])
    if atlas.alpha: cut = t.nodes.new('ShaderNodeMath'); cut.operation = 'GREATER_THAN'; cut.inputs[1].default_value = .45; t.links.new(c.outputs[1], cut.inputs[0]); t.links.new(cut.outputs[0], b.inputs['Alpha'])
    o = t.nodes.new('ShaderNodeTexImage'); o.image = atlas.image(name+'_RMA', atlas.mask(**k), False); g = atlas.image(name+'_MASK', np.repeat(atlas.ground[..., None], 3, 2).astype(np.float32), False); g.use_fake_user = True; s = t.nodes.new('ShaderNodeSeparateColor'); t.links.new(o.outputs[0], s.inputs[0]); t.links.new(s.outputs[0], b.inputs['Roughness']); t.links.new(s.outputs[1], b.inputs['Metallic']); return m
IMPORT = '''[remap]

importer="texture"
type="CompressedTexture2D"

[params]

compress/mode=2
mipmaps/generate=true
detect_3d/compress_to=0
'''
TRES = '''[gd_resource type="StandardMaterial3D" load_steps=3 format=3]

[ext_resource type="Texture2D" path="res://assets/{0}/{1}.webp" id="1"]
[ext_resource type="Texture2D" path="res://assets/{0}/{1}_RMA.webp" id="2"]

[resource]
resource_name = "{1}"
albedo_texture = ExtResource("1")
metallic = 1.0
metallic_texture = ExtResource("2")
metallic_texture_channel = 1
roughness_texture = ExtResource("2")
roughness_texture_channel = 0
'''
def save(name, folder):
    """Write the game model, its two textures, the material and the Blender source."""
    from trim import trim
    trim(name)
    out = ROOT/'assets'/folder; out.mkdir(parents=True, exist_ok=True); src = ROOT/'blender'/folder; src.mkdir(parents=True, exist_ok=True); r = bpy.context.scene.render.image_settings; tris = sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH' and 'col' not in o.name)
    bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=str(src/f'{name}.blend'), compress=True)
    for im in [i for i in bpy.data.images if i.name in (name, name+'_RMA')]:
        r.file_format = 'WEBP'; r.quality = 100 if im.name == name else 92; r.color_mode = 'RGBA' if im.name == name and ATLAS.alpha else 'RGB'; bpy.context.scene.view_settings.view_transform = 'Raw' if im.name != name else 'Standard'; im.save_render(str(out/f'{im.name}.webp'))
    for t in (name, name+'_RMA'):
        i = out/f'{t}.webp.import'
        if not i.exists(): i.write_text(IMPORT)
    (out/f'{name}.tres').write_text(TRES.format(folder, name)+('transparency = 2\nalpha_scissor_threshold = 0.45\ncull_mode = 2\n' if ATLAS.alpha else ''))   # the same settings as a hero, so the phone prepares no new shader
    bpy.ops.export_scene.gltf(filepath=str(out/f'{name}.glb'), export_format='GLB', export_yup=True, export_image_format='NONE', export_animations=False, export_vertex_color='ACTIVE' if folder in ('nature', 'wild') else 'MATERIAL'); print('BUILT', name, 'triangles', tris)
