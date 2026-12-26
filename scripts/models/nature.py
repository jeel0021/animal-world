"""Trees, plants, pots and things that lie on the ground, from the four nature sheets in concept/props, on one atlas with cut-out leaves.
blender -b --factory-startup --python-exit-code 1 -P scripts/models/nature.py [-- show]
The plants themselves are in trees_broad.py, trees_tall.py and plants_small.py. Everything stands on z = 0."""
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
import trees_broad, trees_tall, plants_small
for make in (trees_broad.banyan, trees_broad.neem, trees_broad.gulmohar, trees_tall.palm, plants_small.tulsi_pot, plants_small.marigold_pot, plants_small.leaf_pot, plants_small.bush_pot, plants_small.grass, plants_small.fern, plants_small.bougainvillea, plants_small.vine): make()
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
save('Nature', 'nature'); far_pictures('assets/nature/Far.json', dict(Banyan=11, Neem=8.5, Palm=9.5, Gulmohar=7.5)); far_trees('nature')
if 'show' in sys.argv:
    for i, o in enumerate(made): k = (2.2 if i < 4 else 1)/max(o.dimensions); o.scale = (k, k, k); o.location = (i*2.4 if i < 4 else (i-4) % 8*1.25, 2.6 if i < 4 else (i-4)//8*-1.7, 0 if o.name not in ('Vine', 'Bougainvillea') else 1)
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'tmp/nature.blend'))
