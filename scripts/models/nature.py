"""Trees, plants, pots and things that lie on the ground, from the four nature sheets in concept/props, on one atlas with cut-out leaves.
blender -b --factory-startup --python-exit-code 1 -P scripts/models/nature.py [-- show]
A tree is a solid trunk, the painted crown on crossed cards, and loose branches around it so it never looks flat. Everything stands on z = 0."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()/'scripts/models'))
from flora import *
start()
take('trees', [('Banyan', 'Neem', 'Palm', 'Gulmohar')], 1, 1.1)
take('leaves', [('bBanyan', 'bNeem', 'Frond', 'bGulmohar'), ('bBougain', 'Vine', 'Grass', 'Fern')], 2, .8)
take('plants_pots', [('TulsiPot', 'MarigoldPot', 'LeafPot', 'BushPot'), ('TulsiPot_s', 'MarigoldPot_s', 'LeafPot_s', 'BushPot_s')], 2, .75)
take('ground_bits', [('Manhole', 'Grate', 'Hump', 'Crack'), ('Puddle', 'DryLeaves', 'Rocks', 'Slab')], 2, .6)
sheet_done('Nature')
tree('Banyan', 11, .60, .5, [(0, 0, 0, 1.45), (0, 0, .5, 1.0), (.05, 0, 1.6, .75), (0, .05, 3.4, .68), (0, 0, 5.6, .5)], (.46, .57, .60, .80), 'bBanyan', 4.2, 22, 3)
tree('Neem', 8.5, .68, .5, [(0, 0, 0, .42), (0, 0, .3, .30), (.03, 0, 1.6, .25), (0, 0, 3.2, .22), (0, 0, 4.8, .14)], (.455, .52, .70, .86), 'bNeem', 3.0, 20, 5)
tree('Gulmohar', 7.5, .62, .5, [(0, 0, 0, .42), (0, 0, .25, .28), (.05, .02, 1.5, .23), (.1, 0, 2.8, .2), (0, 0, 4.0, .13)], (.475, .53, .72, .88), 'bGulmohar', 3.2, 22, 8)
m = new(); H = 9.5; trunk(m, 'Palm', [(0, 0, 0, .30), (0, 0, .3, .20), (.10, 0, 2.6, .165), (.26, .03, 5, .15), (.42, .05, 7.4, .14), (.46, .05, 8.1, .12)], (.50, .56, .55, .85)); top = V((.46, .05, 8.0)); rnd = random.Random(2)
for i in range(15):   # fronds bend over in three pieces
    a = TAU*i/15+rnd.uniform(-.12, .12); e = (1.0, .45, .05)[i % 3]; L = 3.6*rnd.uniform(.9, 1.08); p = top.copy(); side = V((-math.sin(a), math.cos(a), 0))*1.35
    for k in range(3): d = V((math.cos(a)*math.cos(e), math.sin(a)*math.cos(e), math.sin(e))); q = p+d*L/3; g = [p-side/2, p+side/2, q+side/2, q-side/2]; v = (1-k/3, 1-(k+1)/3); m.face(g, lambda pts, _, v=v: [px('Frond', c, r) for c, r in ((0, v[0]), (1, v[0]), (1, v[1]), (0, v[1]))]); p = q; e -= .55
for i in range(3): a = TAU*i/3; m.lathe(top+V((math.cos(a)*.16, math.sin(a)*.16, -.32)), (0, 0, 1), [(0, .001), (.05, .1), (.14, .13), (.22, .09), (.26, .001)], 6, lambda pts, _: [px('Palm', .53, .285)]*len(pts))
done('Palm', m, (.46, .05, 7.6))
for n, H, rim in (('TulsiPot', .95, .59), ('MarigoldPot', .7, .555), ('LeafPot', 1.05, .60), ('BushPot', 1.05, .60)):
    m = new(); f = pic[n]; h, w = f.shape; k = H/h; rows = np.linspace(h*rim, h-1, 9).astype(int); prof = []; mid = np.flatnonzero(f[int(h*.8)]); c0 = (mid[0]+mid[-1])/2; F = lambda pts, _=None, n=n, w=w, h=h, k=k, c0=c0: [px(n, (c0+p.x/k)/w, 1-p.z/k/h) for p in pts]
    for y in rows[::-1]: q = np.flatnonzero(f[y]); prof.append(((h-1-y)*k, (q[-1]-q[0]+1)/2*k*.985))
    m.lathe((0, 0, 0), (0, 0, 1), prof, 12, lambda pts, q, F=F: F([V((math.copysign(min(abs(p.x), 9), p.x), p.y, p.z)) for p in pts])); z = prof[-1][0]; m.lathe((0, 0, z-.03), (0, 0, 1), [(0, prof[-1][1]*.94), (.001, .001)], 12, lambda pts, _: [px(n, .5, rim-.015)]*len(pts))
    for name, a in ((n, 0), (n+'_s', math.pi/2), (n, math.pi/4), (n+'_s', -math.pi/4)): q = pic[name]; hh, ww = q.shape; kk = H/hh; d = V((math.cos(a), math.sin(a), 0)); card(m, name, V((0, 0, z-.05)), d*ww*kk, V((0, 0, H-z+.05)), (0, 1, 0, 1-(z-.05)/H))
    done(n, m, (0, 0, H*.7))
for n, H, c in (('Grass', .75, 3), ('Fern', .6, 3)):
    m = new(); h, w = pic[n].shape
    for i in range(c): a = math.pi*i/c; card(m, n, V((0, 0, -.02)), V((math.cos(a), math.sin(a), 0))*H*w/h, V((0, 0, H)))
    done(n, m, (0, 0, .05))
for n, W, src in (('Bougainvillea', 1.8, 'bBougain'), ('Vine', 1.3, 'Vine')):   # hangs on a wall: the wall is at y = 0, the top at z = 0
    m = new(); h, w = pic[src].shape; H = W*h/w
    for x, y, t in ((0, -.06, 0), (-.3*W, -.14, .16), (.32*W, -.12, -.14)): d = V((math.cos(t), math.sin(t), 0)); card(m, src, V((x, y, -H*(1-abs(t))-.0)), d*W, V((0, -.10, H)))
    done(n, m)
for n, W in (('Manhole', .8), ('Grate', .8), ('Crack', 1.7), ('Puddle', 2.0), ('DryLeaves', 1.1), ('Slab', 1.2)):   # lies flat, a hair above the ground
    m = new(); h, w = pic[n].shape; card(m, n, V((0, -W*h/w/2, .012)), V((W, 0, 0)), V((0, W*h/w, 0))); done(n, m)
m = new(); W = 1.0; h, w = pic['Hump'].shape   # one piece of a speed breaker, two metres of road need two
P = [(-.18, 0), (-.13, .035), (-.05, .06), (.05, .06), (.13, .035), (.18, 0)]
for (a, b), (c, d) in zip(P, P[1:]): m.face([(-W/2, a, b), (W/2, a, b), (W/2, c, d), (-W/2, c, d)], lambda pts, _: [px('Hump', .02+.96*(p.x/W+.5), .97-.94*(p.y+.18)/.36) for p in pts])
done('Hump', m)
f = pic['Rocks']; h, w = f.shape; lab = [(.27, .25, .27), (.80, .20, .17), (.74, .67, .27), (.22, .80, .10), (.41, .63, .08)]; m = new(); s = 1.5/w
for u, v, r in lab:   # each stone is a lump whose top is its own picture
    c = V(((u-.5)*w*s, (.5-v)*h*s, 0)); R = r*w*s; rings = []
    for q, z in ((1.0, 0), (.95, .3), (.72, .58), (.3, .72)): rings.append([c+V((math.cos(TAU*j/9)*R*q, math.sin(TAU*j/9)*R*q, z*R)) for j in range(9)])
    top_ = lambda pts, _: [px('Rocks', u+(p.x-c.x)/w/s*(.92-.5*p.z/R), v-(p.y-c.y)/h/s*(.92-.5*p.z/R)) for p in pts]; m.loft(rings, top_, False); m.face(rings[-1], top_)
done('Rocks', m)
save('Nature', 'nature'); far_pictures('assets/nature/Far.json', dict(Banyan=11, Neem=8.5, Palm=9.5, Gulmohar=7.5))
if 'show' in sys.argv:
    for i, o in enumerate(made): k = (2.2 if i < 4 else 1)/max(o.dimensions); o.scale = (k, k, k); o.location = (i*2.4 if i < 4 else (i-4) % 8*1.25, 2.6 if i < 4 else (i-4)//8*-1.7, 0 if o.name not in ('Vine', 'Bougainvillea') else 1)
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'tmp/nature.blend'))
