"""Cliffs, rocks, wild trees and undergrowth, from rocks, trees_wild and plants_wild in concept/props, on one atlas with cut-out leaves.
blender -b --factory-startup --python-exit-code 1 -P scripts/models/wild.py [-- show]
The plants themselves are in trees_tall.py, trees_jungle.py and plants_small.py. A rock is solid: at every height it is as wide as the front picture and as deep as the side picture. Everything stands on z = 0."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()/'scripts/models'))
from flora import *
start()
take('rocks', [('Boulder', 'CliffTall', 'CliffWide', 'SeaRock'), ('Boulder_s', 'CliffTall_s', 'CliffWide_s', 'SeaRock_s')], 2, 1, True)
take('trees_wild', [('Coconut', 'JungleTree', 'Pine', 'Mangrove'), ('Coconut_s', 'JungleTree_s', 'Pine_s', 'Mangrove_s')], 2, .85)
take('plants_wild', [('Reed', 'Bracken', 'Banana', 'Hibiscus'), ('Reed_s', 'Bracken_s', 'Banana_s', 'Hibiscus_s')], 2, .7)
take('leaves', [('bLeaf', 'x1', 'Frond', 'x2'), ('x3', 'x4', 'x5', 'x6')], 2, .8)
for n in [q for q in pic if q[0] == 'x' or q == 'Coconut_s']: [d.pop(n) for d in (pic, crops, masks)]
sheet_done('Wild')

def rock(n, H, rings, segs=12, seed=1):
    """Rings follow the outline of both pictures. Between them the corners step in and out a little, like split stone."""
    rnd = random.Random(seed); f, g = pic[n], pic[n+'_s']; k, q = H/f.shape[0], H/g.shape[0]; cf, cg = f.shape[1]/2, g.shape[1]/2; m = new(); out = []; turn = [rnd.uniform(-.10, .10) for _ in range(segs)]; lump = [rnd.uniform(.93, 1.0) for _ in range(segs)]
    def wide(mask, v): r = np.flatnonzero(mask[min(int(v*mask.shape[0]), mask.shape[0]-1)]); return r[0], r[-1]+1
    for v in rings:
        a, b = wide(f, v); c, d = wide(g, v); z = H*(1-v); x0, x1, y0, y1 = (a-cf)*k, (b-cf)*k, (c-cg)*q, (d-cg)*q; ring = []
        for i in range(segs):
            t = TAU*i/segs+turn[i]; u, w = math.cos(t), math.sin(t); e = max(abs(u), abs(w))**.62; s = lump[i]*rnd.uniform(.95, 1.0)*(.985 if v < rings[-1] else 1)   # between a round and a box
            ring.append(V(((x0+x1)/2+u/e*(x1-x0)/2*s, (y0+y1)/2+w/e*(y1-y0)/2*s, z)))
        out.append(ring)
    out.reverse()
    def paint(pts, no):
        if abs(no.x) > abs(no.y)*1.15: return [F.A.uv(n+'_s', cg+p.y/q, (H-p.z)/q) for p in pts]
        return [F.A.uv(n, cf+(p.x if no.y < 0 else -p.x)/k, (H-p.z)/k) for p in pts]
    def top(pts, no): return [F.A.uv(n, cf+p.x/k, (rings[0]*H+(p.y-min(q.y for q in pts))*.30)/k+6) for p in pts]
    m.loft(out, paint, False); m.face(out[-1], top); done(n, m)
rock('Boulder', 1.7, (.02, .10, .26, .5, .78, .995), 12, 3)
rock('CliffTall', 17, (.006, .05, .115, .20, .31, .42, .53, .64, .76, .88, .997), 12, 5)
rock('CliffWide', 11, (.045, .10, .19, .30, .42, .52, .56, .68, .72, .85, .997), 14, 7)
rock('SeaRock', 6.5, (.01, .06, .13, .22, .32, .45, .60, .78, .997), 12, 9)

import trees_tall, trees_jungle, plants_small
for make in (trees_jungle.jungle_tree, trees_jungle.banana, trees_tall.pine, trees_tall.mangrove, trees_tall.coconut, plants_small.reed, plants_small.bracken, plants_small.hibiscus): make()
save('Wild', 'wild'); far_pictures('assets/wild/Far.json', dict(Coconut=13, JungleTree=15, Pine=13, Mangrove=6.2, Banana=3.6, CliffTall=17, CliffWide=11, SeaRock=6.5)); far_trees('wild')
if 'show' in sys.argv:
    from mathutils import Matrix
    for i, o in enumerate(made): o.scale = [4/max(o.dimensions)]*3; o.location = ((i % 6)*4.6, (i//6)*-5, 0)
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'tmp/wild.blend'))
