"""Cliffs, rocks, wild trees and undergrowth, from rocks, trees_wild and plants_wild in concept/props, on one atlas with cut-out leaves.
blender -b --factory-startup --python-exit-code 1 -P scripts/models/wild.py [-- show]
A rock is solid: at every height it is as wide as the front picture and as deep as the side picture. Everything stands on z = 0."""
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

def flare(n, H, v0, v1, steps, cap, segs=9):
    """A trunk that is as wide as the picture shows, but not wider than cap (heights in the picture, radii), where leaves hide it."""
    f = pic[n]; h, w = f.shape; s = H/h; m = new(); prof = []
    for v in np.linspace(v1, v0, steps):
        r = np.flatnonzero(f[int(v*h)-1]); half = min((r[-1]-r[0]+1)/2*s, float(np.interp(v, *cap))); prof.append(((h-v*h)*s, float(np.clip((r[0]+r[-1]+1)/2, w*.44, w*.56)), half))
    c0 = w/2; rings = [[V(((c-c0)*s+r*(1+.10*(j % 2))*math.cos(TAU*j/segs), r*(1+.10*(j % 2))*math.sin(TAU*j/segs), z)) for j in range(segs)] for z, c, r in prof]
    m.loft(rings, lambda pts, no: [px(n, (c0+p.x/s*.9)/w, 1-p.z/H) for p in pts], False); return m
def crown(m, n, H, v, mid, size, count, seed, branch=None, bh_=None, flat=.36):
    """The painted crown on three crossed cards, and small crowns or branches that point outwards."""
    rnd = random.Random(seed); h, w = pic[n].shape; W = H*w/h; z0 = H*(1-v); names = [n, n+'_s'] if n+'_s' in pic else [n]
    for i in range(3): q = names[i % len(names)]; ww = H*pic[q].shape[1]/pic[q].shape[0]; a = math.pi*i/3+.3; d = V((math.cos(a), math.sin(a), 0)); card(m, q, V((0, 0, z0))+d*ww*(.5-mid), d*ww, V((0, 0, H-z0)), (0, 1, 0, v))
    c = V((0, 0, z0+(H-z0)*.45)); b = branch or n; box = (0, 1, 0, 1) if branch else (0, 1, 0, v); bh, bw = pic[b].shape; ratio = bh*box[3]/bw
    for i in range(count):
        a = TAU*(i*.618)+rnd.random()*.3; e = rnd.uniform(-.2, .95); out = V((math.cos(a)*math.cos(e), math.sin(a)*math.cos(e), math.sin(e))); s = size*rnd.uniform(.85, 1.2); p = c+V((out.x*W*.27, out.y*W*.27, out.z*(H-z0)*flat)); side = out.cross(V((0, 0, 1))).normalized(); up = (side.cross(out)*math.cos(rnd.uniform(-.7, .7))+side*math.sin(rnd.uniform(-.7, .7))).normalized()
        if branch: card(m, b, p+out*s*.4-up*s*ratio/2, out*s, up*s*ratio, box)
        else: x = side; y = (up*.55+out*.83).normalized(); card(m, b, p-y*s*ratio*.35+out*s*.1, x*s, y*s*ratio, box)
    return tuple(c)
m = flare('JungleTree', 15, .30, .997, 7, ((.3, .5, .8, .9, 1), (.45, .75, 1.1, 2.2, 3.6)), 10); done('JungleTree', m, crown(m, 'JungleTree', 15, .50, .5, 4.6, 16, 4, 'bLeaf'))
m = new(); H = 13; trunk(m, 'Pine', [(0, 0, 0, .34), (0, 0, .5, .25), (0, 0, 4, .21), (0, 0, 8.5, .14), (0, 0, 12, .05)], (.475, .525, .66, .95))
for i in range(4): n = ('Pine', 'Pine_s')[i % 2]; W = H*pic[n].shape[1]/pic[n].shape[0]; a = math.pi*i/4+.2; d = V((math.cos(a), math.sin(a), 0)); card(m, n, V((0, 0, H*.38)), d*W, V((0, 0, H*.62)), (0, 1, 0, .62))
for v0, v1 in ((.0, .13), (.12, .26), (.26, .40), (.40, .55)):   # every storey of branches also lies nearly flat, so it is full from above
    W = H*pic['Pine'].shape[1]/pic['Pine'].shape[0]; z = H*(1-(v0+v1)/2)
    for a in (0, 1.57): d = V((math.cos(a), math.sin(a), 0)); o = V((-math.sin(a), math.cos(a), .25)).normalized(); s = H*(v1-v0)*1.9; card(m, 'Pine', V((0, 0, z))-o*s/2, d*W, o*s, (0, 1, v0, v1))
done('Pine', m, (0, 0, 7.6))
m = new(); H = 6.2
for i in range(4): n = ('Mangrove', 'Mangrove_s')[i % 2]; W = H*pic[n].shape[1]/pic[n].shape[0]; a = math.pi*i/4+.15; d = V((math.cos(a), math.sin(a), 0)); card(m, n, V((0, 0, 0)), d*W, V((0, 0, H*.5)), (0, 1, .5, 1))
done('Mangrove', m, crown(m, 'Mangrove', H, .56, .5, 2.6, 14, 6))
H = 12; m = new(); trunk(m, 'Coconut', [(0, 0, 0, .34), (0, 0, .4, .22), (.18, 0, 3.4, .17), (.5, .05, 6.6, .155), (.95, .1, 9.4, .14), (1.05, .1, 9.9, .13)], (.49, .555, .5, .9)); top = V((1.05, .1, 9.8)); rnd = random.Random(12)
for i in range(16):   # fronds bend over in three pieces
    a = TAU*i/16+rnd.uniform(-.12, .12); e = (1.05, .5, .1, .75)[i % 4]; L = 3.9*rnd.uniform(.9, 1.08); p = top.copy(); side = V((-math.sin(a), math.cos(a), 0))*1.4
    for k in range(3): d = V((math.cos(a)*math.cos(e), math.sin(a)*math.cos(e), math.sin(e))); q = p+d*L/3; g = [p-side/2, p+side/2, q+side/2, q-side/2]; v = (1-k/3, 1-(k+1)/3); m.face(g, lambda pts, _, v=v: [px('Frond', c, r) for c, r in ((0, v[0]), (1, v[0]), (1, v[1]), (0, v[1]))]); p = q; e -= .6
for i in range(4): a = TAU*i/4+.4; m.lathe(top+V((math.cos(a)*.19, math.sin(a)*.19, -.36)), (0, 0, 1), [(0, .001), (.05, .12), (.15, .15), (.25, .10), (.30, .001)], 6, lambda pts, _: [px('Coconut', .50, .345)]*len(pts))
done('Coconut', m, (1.05, .1, 9.4))
for n, H, c in (('Reed', 2.3, 3), ('Bracken', 1.0, 3), ('Banana', 3.6, 4), ('Hibiscus', 1.8, 3)):
    m = new()
    for i in range(c): q = (n, n+'_s')[i % 2]; h, w = pic[q].shape; a = math.pi*i/c+.1; card(m, q, V((0, 0, -.03)), V((math.cos(a), math.sin(a), 0))*H*w/h, V((0, 0, H)))
    done(n, m, (0, 0, H*.35))
save('Wild', 'wild'); far_pictures('assets/wild/Far.json', dict(Coconut=13, JungleTree=15, Pine=13, Mangrove=6.2, Banana=3.6, CliffTall=17, CliffWide=11, SeaRock=6.5))
if 'show' in sys.argv:
    from mathutils import Matrix
    for i, o in enumerate(made): o.scale = [4/max(o.dimensions)]*3; o.location = ((i % 6)*4.6, (i//6)*-5, 0)
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'tmp/wild.blend'))
