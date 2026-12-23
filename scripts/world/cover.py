"""What hides things behind it. For every building the largest plain box that lies fully inside its walls, written to assets/island/cover.json.
blender -b --factory-startup --python-exit-code 1 -P scripts/world/cover.py
The game draws nothing that stands completely behind these boxes, so a box must never be larger than what is really seen.
Proof for each point of a box: looking out of it to the left, right, front, back and up always meets a wall. Open sheds and gates get no box."""
import bpy, json
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
root = Path.cwd(); out = {}; sizes = json.loads((root/'assets/island/island.json').read_text())['sizes']
def grid(a, b, n): return [a+(b-a)*i/n for i in range(n+1)]
for kind in sorted({*sizes, 'shop_house', 'sweet_shop', 'garage', 'apartment', 'haveli'}):   # the island and the hand-built Old City
    path = next(iter(sorted((root/'assets'/kind).glob('*.glb'))), None)
    if path is None or kind in ('cargo_ship', 'airliner', 'small_plane', 'port_crane'): continue
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    bpy.ops.import_scene.gltf(filepath=str(path)); bpy.context.view_layer.update(); verts, faces, boxes = [], [], []
    for o in bpy.data.objects:
        if o.type != 'MESH': continue
        pts = [o.matrix_world @ v.co for v in o.data.vertices]
        if 'col' in o.name: boxes.append([f(p[i] for p in pts) for i in range(3) for f in (min, max)])
        else: k = len(verts); verts += pts; faces += [tuple(k+i for i in f.vertices) for f in o.data.polygons]
    tree = BVHTree.FromPolygons(verts, faces); walled = lambda p: all(tree.ray_cast(p, V(d))[0] is not None for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1))); best = None
    for x0, x1, y0, y1, z0, z1 in sorted(boxes, key=lambda b: -(b[1]-b[0])*(b[3]-b[2])*(b[5]-b[4]))[:3]:
        if z0 > 1: continue   # only what stands on the ground
        for inset in (.3, .6, 1, 1.6, 2.4):
            a, b, c, d = x0+inset, x1-inset, y0+inset, y1-inset
            if b-a < 2 or d-c < 2: continue
            for part in (.98, .9, .8, .7, .6, .5):
                h = z1*part-.2; volume = (b-a)*(d-c)*h
                if h < 2.5 or (best and volume <= best[0]): break
                if all(walled(V((x, y, z))) for z in grid(.4, h, 6) for x in grid(a, b, 8) for y in grid(c, d, 5)): best = (volume, a, b, c, d, h); break
    if best: _, a, b, c, d, h = best; out[kind] = [round(v, 2) for v in (a, b, h, -d, -c)]   # left, right, height, back and front as the game sees them (z = -y)
    print('COVER', kind, out.get(kind, 'open or too small'), 'of', sizes.get(kind, 'Old City'))
(root/'assets/island/cover.json').write_text(json.dumps(out, indent=1)+'\n')
