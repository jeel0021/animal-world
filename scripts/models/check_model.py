"""Inspect the paint, mask, UV and corners of a finished model. Nothing is done until this passes and its sheet was looked at.
blender -b --factory-startup --python-exit-code 1 -P scripts/models/check_model.py -- <folder>/<Name>
Opens the .blend when there is one, otherwise the game model itself (heroes and old imports, which have no mask to compare). The result is stamped in quality.json.
Writes tmp/check_<Name>.png: the UV layout on the atlas, then every corner in its paint and again with bad faces marked.
Red: paint taken from the studio background. Orange: paint pulled long in one direction. Violet: paint that leans on an upright wall. Blue: an open edge with nothing behind it. Green: a wall that faces inwards, in the game it is a hole. Pink: a visible face in one plain colour, without any of the drawing."""
import bpy, math, sys
import numpy as np
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
root = Path.cwd(); sys.path.insert(0, str(root/'scripts/models')); import quality, inside_out
PLAIN = 20   # percent of what can be seen of one thing
folder, name = sys.argv[-1].split('/'); src = root/f'blender/{folder}/{name}.blend'; built = folder != 'heroes' and src.exists()
if built: bpy.ops.wm.open_mainfile(filepath=str(src)); built = name+'_MASK' in bpy.data.images
if not built:
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    bpy.ops.import_scene.gltf(filepath=str(root/f'assets/{folder}/{name}.glb'))
sc = bpy.context.scene
for o in list(bpy.data.objects):
    if 'col' in o.name: bpy.data.objects.remove(o)
obs = [o for o in bpy.data.objects if o.type == 'MESH' and o.name != 'Glass' and o.data.uv_layers and not o.name.startswith('Icosphere')]; bpy.context.view_layer.update()
if built: im = bpy.data.images[name]
else:
    atlas = quality.paint_name(name)
    paint = next(p for p in (root/f'assets/{folder}/textures/{atlas}.webp', root/f'assets/{folder}/{atlas}.webp', *sorted((root/f'assets/{folder}/textures').glob('*.webp')), *sorted((root/f'assets/{folder}').glob('*.png'))) if p.exists()); im = bpy.data.images.load(str(paint))
    for o in obs:
        m = bpy.data.materials.new('Paint'); m.use_nodes = True; c = m.node_tree.nodes.new('ShaderNodeTexImage'); c.image = im; m.node_tree.links.new(c.outputs[0], m.node_tree.nodes['Principled BSDF'].inputs['Base Color']); o.data.materials.clear(); o.data.materials.append(m)
n, m_ = im.size; ground = np.zeros((m_, n), bool)
if built: mask = bpy.data.images[name+'_MASK']; px = np.empty(n*m_*4, np.float32); mask.pixels.foreach_get(px); ground = px.reshape(m_, n, 4)[..., 0] > .5
px = np.empty(n*m_*4, np.float32); im.pixels.foreach_get(px); atlas = px.reshape(m_, n, 4)[..., :3].copy()
if len(obs) > 6 and folder != 'heroes' and built and 'Body' not in bpy.data.objects:   # a set of things: stand them side by side. A vehicle has a Body and stays in one piece
    big = max(max(o.dimensions) for o in obs)
    for i, o in enumerate(obs): k = 1/max(o.dimensions); o.scale = (k, k, k); o.location = (i % 8*1.3, i//8*1.3, 0)
    bpy.context.view_layer.update()
B = [(a/7+.02, b/7+.02) for a in range(7) for b in range(7-a)]; total = back = pulled = lean = 0; clear = built and im.channels == 4 and px[3::4].min() < .5   # leaf cards show the background on purpose, because it is cut away
if clear: ground[:] = False
size_ = [max((o.matrix_world @ V(c))[i] for o in obs for c in o.bound_box)-min((o.matrix_world @ V(c))[i] for o in obs for c in o.bound_box) for i in range(3)]; worst = []; sheet = atlas*.55; marks = {}; dull = []
for o in obs:
    me = o.data; uv = me.uv_layers[0].data; mw = o.matrix_world; col = me.color_attributes.new('Mark', 'FLOAT_COLOR', 'CORNER'); flags = marks[o.name] = [0, 0]
    for f in me.polygons:
        i = f.loop_indices; p = [mw @ me.vertices[me.loops[k].vertex_index].co for k in i]; t = [uv[k].uv for k in i]; e, g = p[1]-p[0], p[2]-p[0]; area = e.cross(g).length/2; total += area; mark = None
        hit = sum(ground[min(max(int((t[0].y*(1-a-b)+t[1].y*a+t[2].y*b)*m_), 0), m_-1), min(max(int((t[0].x*(1-a-b)+t[1].x*a+t[2].x*b)*n), 0), n-1)] for a, b in B)/len(B)
        full = V((n, m_)); d1, d2 = (t[1]-t[0])*full, (t[2]-t[0])*full; det = d1.x*d2.y-d1.y*d2.x; plain = max((t[a]-t[b]).length for a, b in ((0, 1), (1, 2), (2, 0)))*n < 3
        if hit > .12: back += area*hit; mark = (1, 0, 0); flags[0] += area*hit; worst.append((area*hit, 'background', o.name, f.center))
        look = lambda: np.array([atlas[min(max(int((t[0].y*(1-a-b)+t[1].y*a+t[2].y*b)*m_), 0), m_-1), min(max(int((t[0].x*(1-a-b)+t[1].x*a+t[2].x*b)*n), 0), n-1)] for a, b in B]).std(0).max()
        if hit <= .12 and not plain:   # texture pixels per metre along the best and the worst direction
            x = e.normalized(); y = e.cross(g).normalized().cross(x); J = np.array([[d1.x, d2.x], [d1.y, d2.y]]) @ np.linalg.inv(np.array([[e.dot(x), g.dot(x)], [0, g.dot(y)]])) if area > 1e-7 else np.eye(2); s = np.linalg.svd(J, compute_uv=False)
            if s[1] < s[0]/7 and area > .0015 and look() > .02:   # stretched plain cloth cannot be seen
                pulled += area; mark = (1, .45, 0); flags[1] += area; worst.append((area*.5, 'pulled', o.name, f.center))
            if area > .15 and folder not in ('heroes', 'flora') and abs(e.cross(g).normalized().z) < .3 and size_[2] > 3 and s[0] > 0 and look() > .02:   # on a wall, level lines and upright lines of the paint stay square
                no = e.cross(g).normalized(); h_ = V((-no.y, no.x, 0)).normalized(); v_ = no.cross(h_); a_, b_ = J @ np.array([h_.dot(x), h_.dot(y)]), J @ np.array([v_.dot(x), v_.dot(y)]); q_ = abs(float(a_ @ b_))/max(float(np.linalg.norm(a_)*np.linalg.norm(b_)), 1e-9)
                if q_ > .1 and s[1] > s[0]/7: lean += area; mark = mark or (.8, 0, .9); worst.append((area*.4, 'leaning', o.name, f.center))
        dull.append(area if plain or hit <= .12 and look() < .006 else 0)
        for k in i: col.data[k].color = (*(mark or (.42, .44, .46)), 1)
        for a in range(3):   # the UV edges on the atlas
            q, r = t[a]*full, t[(a+1) % 3]*full; m = int(max(abs(r.x-q.x), abs(r.y-q.y)))+1; ys, xs = np.linspace(q.y, r.y, m).astype(int).clip(0, m_-1), np.linspace(q.x, r.x, m).astype(int).clip(0, n-1); sheet[ys, xs] = (1, .1, .1) if mark else (.2, 1, .9)
# open edges: the rim of a sheet that has nothing within a few millimetres on its open side
V_, F_ = [], []
for o in obs: k = len(V_); V_ += [o.matrix_world @ v.co for v in o.data.vertices]; F_ += [tuple(k+v for v in f.vertices) for f in o.data.polygons]
size = V((max(v[i] for v in V_)-min(v[i] for v in V_) for i in range(3))).length; count = {}
key = lambda i: tuple(round(c*2000) for c in V_[i])
for j, f in enumerate(F_):
    for a, b in zip(f, f[1:]+f[:1]): count.setdefault(frozenset((key(a), key(b))), []).append((j, a, b))
tree = BVHTree.FromPolygons(V_, F_); gaps = []; length = 0; tol = min(.025, size*.012)
for v in count.values():
    if len(v) == 1:
        j, a, b = v[0]; mid = (V_[a]+V_[b])/2; near = [q for q in tree.find_nearest_range(mid, tol) if q[2] != j]
        if not near and (V_[a]-V_[b]).length > size*.01: gaps.append((V_[a], V_[b])); length += (V_[a]-V_[b]).length
worst.sort(key=lambda q: -q[0]); a, b = back/total*100, pulled/total*100; sheets = 'transparency' in (root/f'assets/{folder}/{name}.tres').read_text() if (root/f'assets/{folder}/{name}.tres').exists() else False   # leaves and nets are open sheets
two = any('cull_mode = 2' in p.read_text() for p in (root/f'assets/{folder}').glob('*.tres')); inward, holes = (0, []) if two else inside_out.wrong(V_, tree); owner = [(o, f) for o in obs for f in o.data.polygons]
for j in holes:
    for k in owner[j][1].loop_indices: owner[j][0].data.color_attributes['Mark'].data[k].color = (0, .8, .1, 1)
# plain colour: of what can be seen of each thing from around and above, the share that carries nothing of the drawing
rays = [V((math.cos(a)*math.cos(b), math.sin(a)*math.cos(b), math.sin(b))) for b in (.1, .7) for a in (0, .785, 1.571, 2.356, 3.142, 3.927, 4.712, 5.498)]+[V((0, 0, 1))]; seen, bare = {}, {}
for j, (o, f) in enumerate(owner):
    p = [V_[i] for i in F_[j]]; no = (p[1]-p[0]).cross(p[2]-p[0]); area = no.length/2
    if area < 1e-9: continue
    no.normalize(); mid = (p[0]+p[1]+p[2])/3; out = sum(1 for d in rays if d.dot(no) > .15 and tree.ray_cast(mid+no*size*.0005, d)[0] is None)
    if out == 0: continue
    seen[o.name] = seen.get(o.name, 0)+area
    if dull[j]: bare[o.name] = bare.get(o.name, 0)+area; [setattr(o.data.color_attributes['Mark'].data[k], 'color', (1, .1, .6, 1)) for k in f.loop_indices]
whole = sum(seen.values()); bare = sorted(((q/seen[n_]*100, n_) for n_, q in bare.items() if seen[n_] > whole*.002), reverse=True); dullest = bare[0] if bare else (0, ''); fine = folder == 'far_houses' or dullest[0] < PLAIN
lean = lean/total*100; ok = fine and a < .4 and b < 4 and lean < 1 and inward < 1 and (sheets or length < 15)
print(f'CHECK {name} {"PASSED" if ok else "FAILED"}: {a:.2f}% of the surface shows background, {b:.1f}% is pulled long, {lean:.1f}% leans, {inward:.1f}% faces inwards, {length:.2f} m of open edge, {dullest[0]:.0f}% plain colour{" on "+dullest[1] if dullest[1] else ""}')
if len(bare) > 1 and bare[1][0] > 8: print('   plain colour:', ', '.join(f'{n_} {q:.0f}%' for q, n_ in bare if q > 8))
quality.stamp(name, bool(ok), f'background {a:.2f}%, pulled {b:.1f}%, leaning {lean:.1f}%, inwards {inward:.1f}%, open edge {length:.2f} m, plain {dullest[0]:.0f}%')
if len(obs) > 6 and built: print('   by object, background and pulled in cm2:', ', '.join(f'{q[0]} {q[1][0]*1e4:.0f}/{q[1][1]*1e4:.0f}' for q in sorted(marks.items(), key=lambda q: -sum(q[1]))[:14]))
for w in worst[:6]: print(f'   {w[1]:10} {w[2]:14} at {tuple(round(c, 2) for c in bpy.data.objects[w[2]].matrix_world @ w[3])} {w[0]*1e4:.0f} cm2')
# pictures
def write(rgb, path):
    h, w = rgb.shape[:2]; o = bpy.data.images.new('out', w, h); q = np.ones((h, w, 4), np.float32); q[..., :3] = rgb; o.pixels.foreach_set(q.ravel()); o.filepath_raw = str(path); o.file_format = 'PNG'; o.save()
k = max(1, n//1024); write(sheet[::k, ::k], root/f'tmp/check_{name}_uv.png')
paint = bpy.data.materials.new('Marks'); paint.use_nodes = True; t = paint.node_tree; c = t.nodes.new('ShaderNodeVertexColor'); c.layer_name = 'Mark'; t.links.new(c.outputs[0], t.nodes['Principled BSDF'].inputs['Base Color'])
if gaps:
    import bmesh; cu = bpy.data.curves.new('Gaps', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = size*.002
    for p, q in gaps: s = cu.splines.new('POLY'); s.points.add(1); s.points[0].co = (*p, 1); s.points[1].co = (*q, 1)
    go = bpy.data.objects.new('Gaps', cu); sc.collection.objects.link(go); blue = bpy.data.materials.new('Blue'); blue.use_nodes = True; blue.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0, .2, 1, 1); cu.materials.append(blue)
r = sc.render; r.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 8; r.resolution_x, r.resolution_y = 700, 520; sc.view_settings.view_transform = 'Standard'; r.image_settings.file_format = 'PNG'; sc.world = bpy.data.worlds.new('W'); sc.world.use_nodes = True; sc.world.node_tree.nodes['Background'].inputs[0].default_value = (.62, .66, .72, 1)
su = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); su.data.energy = 2.2; sc.collection.objects.link(su); cam = sc.camera = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); sc.collection.objects.link(cam); cam.data.type = 'ORTHO'
lo, hi = V((min(v[i] for v in V_) for i in range(3))), V((max(v[i] for v in V_) for i in range(3))); mid = (lo+hi)/2
for marked in (0, 1):
    if marked:
        for o in obs: o.data.materials[0] = paint
    if gaps: go.hide_render = not marked
    for i, (x, y, z) in enumerate(((-1, -1, .5), (1, -1, .5), (1, 1, .5), (-1, 1, .5))):
        d = V((x, y, z)).normalized(); cam.location = mid+d*size*2; cam.rotation_euler = su.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); cam.data.ortho_scale = size*1.3; r.filepath = str(root/f'tmp/check_{name}_{marked}{i}.png'); bpy.ops.render.render(write_still=True)
if not ok: sys.exit(1)
