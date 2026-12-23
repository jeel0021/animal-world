"""Every street prop from the twelve sheets in concept/props, on one atlas. blender -b --factory-startup --python-exit-code 1 -P scripts/models/props.py
A prop is a height in metres and a few shapes. Places are parts of its picture: u left to right and v top to bottom in the front view, w front to back in the side view.
turn: round, read from the outline. loft: squarish, read from both outlines. cut: the flat front outline made thick. slab: the side outline pulled sideways. box, tube: placed by hand."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()/'scripts/models'))
from cutout import *
start(); ALL = (0, 1, 0, 1)
turn = lambda u0=0, u1=1, v0=0, v1=1, w=.5, segs=12: ('turn', (u0, u1, v0, v1), w, segs)
loft = lambda u0=0, u1=1, v0=0, v1=1, w0=0, w1=1: ('loft', (u0, u1, v0, v1), w0, w1)
cut = lambda u0=0, u1=1, v0=0, v1=1, w0=0, w1=1: ('cut', (u0, u1, v0, v1), w0, w1)
slab = lambda u0=0, u1=1: ('slab', u0, u1)
box = lambda u0, u1, v0, v1, w0=0, w1=1: ('box', u0, u1, v0, v1, w0, w1)
tube = lambda r, pick, *pts: ('tube', r, pick, pts)   # r: metres. pick: where in the front view its colour is
legs = lambda u, v, w, a=.09, b=.18: [box(x, x+a, v, 1, z, z+b) for x in (u, 1-u-a) for z in (w, 1-w-b)]
glass = lambda i: turn((13+49.7*i)/317, (57+49.7*i)/317, 0, .76, .5, 8)
SHEETS = {
 'chai': [('Kettle', .5, [loft(0, .77, .745, 1), turn(.08, .66, .216, .42), turn(0, .76, .42, .745), tube(.012, (.36, .012), (.04, .41, .5), (.03, .2, .5), (.12, .05, .5), (.36, .01, .5), (.62, .05, .5), (.73, .2, .5), (.72, .41, .5)), tube(.028, (.86, .5), (.73, .62, .5), (.84, .52, .5), (.9, .39, .5), (.98, .34, .5))]),
   ('GlassTray', .16, [loft(0, 1, .74, 1)]+[glass(i) for i in range(6)]), ('BiscuitJar', .36, [turn()]), ('Bench', .5, [box(0, 1, 0, .17), box(.1, .9, .17, .28, .2, .8), box(.12, .88, .66, .75, .42, .58)]+legs(.03, .17, .02))],
 'road': [('Bin', 1.0, [turn()]), ('Barrier', .95, [slab()]), ('Cone', .8, [turn(.1, .9, 0, .92), box(0, 1, .92, 1)]), ('Barricade', 1.2, [box(.07, .93, .22, .71, .42, .58), tube(.028, (.3, .02), (.05, .95, .5), (.05, .12, .5), (.09, .03, .5), (.91, .03, .5), (.95, .12, .5), (.95, .95, .5)), box(0, .1, .94, 1), box(.9, 1, .94, 1)]+[box(q-.012, q+.012, .03, .22, .46, .54) for q in (.24, .5, .76)])],
 'power': [('PowerPole', 8.0, [turn(.38, .64, 0, 1, .5, 8), box(0, 1, .07, .095, .3, .7), box(0, 1, .175, .2, .3, .7)]+[turn(a, a+.24, b, b+.045, .5, 6) for a in (.02, .76) for b in (.027, .13)]),
   ('Transformer', 1.3, [loft(.1, .9, .25, .93, 0, .81)]+[turn(a-.08, a+.08, 0, .25, .42, 8) for a in (.234, .5, .76)]+[box(a, a+.1, .56, 1, .85, 1) for a in (0, .9)]+[box(0, 1, .81, .85, .4, .9)]), ('MeterBox', .7, [loft(.02, .98, .06, .6, .08, .85), tube(.018, (.42, .8), (.4, .6, .5), (.4, .82, .5), (.25, .98, .6)), tube(.018, (.7, .8), (.66, .6, .5), (.66, .82, .5), (.5, .98, .6))]),
   ('StreetLamp', 6.0, [turn(0, 1, .13, 1, .87, 8), tube(.045, (.5, .3), (.5, .14, .87), (.5, .05, .85), (.5, .02, .76), (.5, .017, .2), (.5, .04, .16)), ('cone', .5, .16, ((.035, .02), (.05, .07), (.07, .20), (.082, .22), (.084, .1), (.105, .08), (.11, .01)), (.2, .04))])],
 'water': [('Drum', 1.0, [turn()]), ('Bucket', .5, [turn(.08, .92, .36, 1), tube(.008, (.5, .012), (.05, .37, .5), (.1, .18, .5), (.28, .04, .5), (.5, .01, .5), (.72, .04, .5), (.9, .18, .5), (.95, .37, .5))]),
   ('HandPump', 1.35, [turn(.33, .6, .2, .94, .5, 8), box(.26, .66, .93, 1, .05, .95), tube(.05, (.2, .37), (.36, .37, .5), (.12, .37, .5), (.05, .42, .5), (.05, .47, .5)), tube(.024, (.75, .3), (.45, .2, .5), (.45, .03, .5), (.56, .03, .5), (.68, .15, .5), (.8, .45, .5), (.97, .58, .5))]), ('WaterPot', 1.1, [turn(0, 1, 0, .615), box(.12, .88, .615, .665, .12, .88), box(.26, .74, .84, .89, .2, .3), box(.26, .74, .84, .89, .7, .8)]+legs(.12, .665, .14, .11, .13))],
 'roof': [('RoofTank', 1.5, [turn(0, 1, .12, 1, .5, 14), turn(.3, .7, 0, .16)]), ('Dish', .95, [cut(0, 1, 0, .77, .52, .66), tube(.018, (.5, .8), (.5, .8, .6), (.5, .7, .2), (.5, .52, .1)), ('cone', .5, .1, ((.44, .03), (.46, .05), (.53, .05), (.54, .01)), (.48, .48)), box(.38, .62, .77, 1, .88, 1)]),
   ('ClothesLine', .85, [cut(.045, .39, .12, 1, .3, .45), cut(.4, .635, .12, 1, .4, .5), cut(.66, .91, .12, 1, .45, .6), tube(.009, (.5, .13), (.03, .1, .45), (.5, .135, .45), (.97, .1, .45)), box(0, .055, 0, .23, .75, 1), box(.945, 1, 0, .23, .75, 1)]), ('AirCooler', 1.05, [loft(0, 1, 0, .95, .12, 1)]+legs(.05, .94, .15, .1, .12))],
 'seats': [('PlasticChair', .95, [cut(.08, .92, 0, .56, .82, .87), box(.1, .9, .52, .6, .05, .88), box(0, .12, .29, .34, .2, .88), box(.88, 1, .29, .34, .2, .88), box(.01, .1, .34, .55, .2, .3), box(.9, .99, .34, .55, .2, .3)]+legs(.02, .56, .03, .1, .13)), ('Stool', .5, [box(.1, .9, 0, .15, .1, .9), box(.1, .9, .72, .8, .1, .2), box(.1, .9, .72, .8, .8, .9)]+legs(.03, .14, .05, .14, .16)),
   ('Charpoy', .55, [box(.05, .95, .14, .37, .06, .94)]+[turn(a, a+.09, 0, 1, z, 8) for a in (0, .91) for z in (.08, .92)]), ('FoldingTable', .8, [box(0, 1, 0, .07), tube(.02, (.5, .53), (.17, .98, .82), (.5, .9, .82), (.83, .98, .82))]+[tube(.024, (.42, .42), (a, .98, w), (1-a, .07, w)) for a, w in ((.17, .16), (.83, .2), (.17, .84), (.83, .8))])],
 'shop': [('FruitStand', 1.7, [slab(.04, .96), box(0, .09, 0, 1, .74, 1), box(.91, 1, 0, 1, .74, 1)]), ('Garlands', 1.1, [turn(q-.1, q+.1, .15, 1, .3, 8) for q in (.236, .5, .764)]+[tube(.012, (.5, .07), (.03, .07, .3), (.97, .07, .3)), box(.03, .09, 0, .16, .3, 1), box(.91, .97, 0, .16, .3, 1)]), ('SignBoard', .9, [box(0, 1, .18, 1, .1, .9), box(.1, .14, 0, .22, .3, .7), box(.86, .9, 0, .22, .3, .7)]), ('Scales', .45, [turn(0, 1, 0, .24), loft(.1, .92, .24, 1)])],
 'garage': [('TyreStack', .8, [turn(segs=16)]), ('ToolBox', .5, [box(0, 1, .68, 1, 0, .88), box(.05, .95, .43, .68, .6, .86), box(.03, .97, .04, .42, .87, .99)]), ('Jack', .4, [cut(0, 1, 0, 1, .32, .68), box(.18, .74, .95, 1)]), ('OilDrum', 1.05, [turn(segs=16)])],
 'tools': [('Wrench', .36, [cut()]), ('CricketBat', .95, [cut(0, 1, .28, 1, .1, .9), turn(.2, .8, 0, .32, .5, 8)]), ('JerryCan', .52, [cut()]), ('OldPhone', .19, [loft()])],
 'carry': [('HandCart', .95, [box(0, 1, 0, .24, 0, .74), box(.18, .26, .24, .62, .12, .6), box(.74, .82, .24, .62, .12, .6), tube(.022, (.5, .59), (.03, .6, .386), (.97, .6, .386)), ('wheel', .1, .17, .386, .6, .4), ('wheel', .83, .9, .386, .6, .4), tube(.026, (.3, .1), (.1, .1, .7), (.1, .06, .99)), tube(.026, (.3, .1), (.9, .1, .7), (.9, .06, .99))]), ('VegCrate', .62, [loft(0, 1, .35, 1), loft(.02, .98, 0, .37)]), ('Sacks', .8, [loft()]), ('GasCylinder', .9, [turn(0, 1, .2, 1), turn(.08, .92, 0, .05), box(.12, .24, .03, .24, .4, .6), box(.76, .88, .03, .24, .4, .6), turn(.36, .64, .07, .24, .5, 6)])],
 'breakable': [('ClayPots', .8, [turn(0, .555, 0, 1, .4), turn(.53, 1, .455, 1, .55)]), ('Boxes', .85, [loft()]), ('WoodCrate', .8, [box(.02, .98, .03, .98, .02, .98)]+[box(a, a+.17, 0, 1, z, z+.2) for a in (0, .83) for z in (0, .8)]), ('BambooFrame', 2.4, [turn(0, .13, 0, 1, .5, 6), turn(.87, 1, 0, 1, .5, 6), tube(.04, (.5, .115), (.05, .115, .5), (.95, .115, .5)), tube(.04, (.5, .565), (.05, .565, .5), (.95, .565, .5))])],
 'pickups': [('Coins', .3, [turn()]), ('Cash', .24, [loft()]), ('ChaiGlass', .3, [turn()]), ('MedicBox', .42, [loft(0, 1, .25, 1, .08, 1), tube(.022, (.5, .03), (.3, .26, .55), (.3, .06, .55), (.36, .03, .55), (.64, .03, .55), (.7, .06, .55), (.7, .26, .55))])]}
OPEN = {'Barricade', 'FoldingTable', 'BambooFrame', 'Jack', 'Bench', 'Stool', 'HandCart', 'WaterPot', 'ClothesLine', 'PlasticChair', 'Garlands', 'Kettle', 'WoodCrate', 'GasCylinder', 'Charpoy', 'Bucket', 'HandPump', 'PowerPole'}   # the background shows through these
DEEP = {'WoodCrate', 'HandCart', 'PlasticChair', 'FruitStand', 'Jack', 'Transformer'}   # gaps in these are dark inside
# the clean patch of the front view that a flat top wears: left, right, top, bottom
TOPS = dict(ClayPots=(.12, .42, .3, .6), WaterPot=(.2, .8, .2, .45), Bench=(.05, .95, .02, .14), Boxes=(.08, .45, .55, .95), OilDrum=(.12, .5, .3, .5), Coins=(.1, .9, .01, .06), FoldingTable=(.05, .95, .005, .055), PlasticChair=(.15, .85, .56, .62), Charpoy=(.1, .9, .16, .32), HandCart=(.1, .9, .01, .12), WoodCrate=(.12, .88, .02, .15), Sacks=(.12, .42, .06, .24),
            Scales=(.2, .8, .06, .18), MedicBox=(.1, .9, .62, .92), ToolBox=(.1, .4, .72, .92), VegCrate=(.1, .9, .05, .33), RoofTank=(.15, .85, .42, .56), SignBoard=(.1, .9, .3, .5), GlassTray=(.1, .9, .8, .95), ChaiGlass=(.2, .8, .3, .5), Bin=(.15, .85, .12, .2), Barrier=(.05, .95, .1, .5), AirCooler=(.1, .9, .02, .08), Stool=(.1, .9, .02, .12))
items, crops = {}, {}
for name, row in SHEETS.items():
    s = Sheet(f'props/props_{name}.webp'); assert [len(q) for q in s.boxes] == [4, 4], (name, s.boxes)
    for i, (n, height, shapes) in enumerate(row):
        f, d = s.boxes[0][i], s.boxes[1][i]
        if n == 'HandCart': f = (f[0], f[1]+134, f[2], f[3])   # the handles stand up in the front view
        items[n] = (height, shapes, *(s.cut(q, n in OPEN) for q in (f, d)))
        if n in DEEP:
            for rgb, m in items[n][2:]: rgb[~m] = (.13, .09, .06)
        for k, (rgb, m) in zip('FS', items[n][2:]): crops[n+k] = (rgb, 0, 0, m.shape[1], m.shape[0], .5 if n in ('Wrench', 'OldPhone', 'Jack', 'Coins', 'Cash') else .75 if k == 'S' else 1)
A = Atlas(crops, 2048, masks={n+k: v | (n in DEEP) for n, q in items.items() for k, v in (('F', q[2][1]), ('S', q[3][1]))}); M = material('Props', A, metal=.4); root = pivot('Props', (0, 0, 0)); total = 0
for n, (H, shapes, (fr, fm), (sr, sm)) in items.items():
    fh, fw = fm.shape; sh, sw = sm.shape; k = H/fh; W, D = fw*k, sw*H/sh   # the side view is scaled to the same height
    at = lambda u, v, w: V(((u-.5)*W, (w-.5)*D, (1-v)*H)); m = Mesh(None)
    front = lambda pts, n_=None: [A.uv(n+'F', (p.x/W+.5)*fw, (1-p.z/H)*fh) for p in pts]; side = lambda pts, n_=None: [A.uv(n+'S', (p.y/D+.5)*sw, (1-p.z/H)*sh) for p in pts]
    def paint(pts, q):
        if abs(q.z) > .75:   # no picture from above, so a top wears the front paint just below it, at one even scale
            u0, u1, v0, v1 = TOPS.get(n) or (.3, .7, min((1-p.z/H) for p in pts)+.03, min((1-p.z/H) for p in pts)+.1); v1 = min(v1, .99); v0 = min(v0, v1-.02); kv = min(1, (v1-v0)*H/D); ku = min((u1-u0), 3*kv, 1)   # wood may run three times longer than wide, that reads as grain
            return [A.uv(n+'F', ((u0+u1)/2+p.x/W*ku)*fw, ((v0+v1)/2+p.y/H*kv)*fh) for p in pts]
        return side(pts) if abs(q.x) > .72 else front(pts)
    pick = lambda uv: lambda pts, n_=None: [A.uv(n+'F', uv[0]*fw, uv[1]*fh)]*len(pts)
    def spans(mask, a0, a1, v0, v1):   # left and right edge of every picture row inside a window, 0..1
        h, w = mask.shape; c = mask[int(v0*h):max(int(v0*h)+2, round(v1*h)), int(a0*w):max(int(a0*w)+2, round(a1*w))]; out = []
        for i, r in enumerate(c):
            q = np.flatnonzero(r); out.append((q[0]/w+int(a0*w)/w, (q[-1]+1)/w+int(a0*w)/w) if len(q) else out[-1] if out else (a0, a1))
        return out
    for shape in shapes:
        kind = shape[0]
        if kind in ('turn', 'loft'):
            (u0, u1, v0, v1) = shape[1]; f = spans(fm, u0, u1, v0, v1); N = len(f); vs = [v0+(v1-v0)*(i+.5)/N for i in range(N)]
            if kind == 'turn': table = [(v*H, (b-a)/2*W) for v, (a, b) in zip(vs, f)]
            else: g = spans(sm, shape[2], shape[3], v0, v1); g = [g[min(len(g)-1, int(i/N*len(g)))] for i in range(N)]; table = [(v*H, a*W, b*W, c*D, d*D) for v, (a, b), (c, d) in zip(vs, f, g)]
            keep = thin(table, max(.006*H, .004)); c = (min(a for a, b in f)+max(b for a, b in f))/2; rings = []
            for i in keep[::-1]:   # from the ground up
                v = v0 if i == 0 else v1 if i == N-1 else vs[i]
                if kind == 'turn': r = table[i][1]; rings.append([at(c, v, shape[2])+V((r*math.cos(t), r*math.sin(t), 0)) for t in (2*math.pi*j/shape[3] for j in range(shape[3]))])
                else:
                    (a, b), (y0, y1) = f[i], g[i]; e = min((b-a)*W, (y1-y0)*D)*.16; ex, ey = e/W, e/D; rings.append([at(x, v, y) for x, y in ((a+ex, y0), (b-ex, y0), (b, y0+ey), (b, y1-ey), (b-ex, y1), (a+ex, y1), (a, y1-ey), (a, y0+ey))])
            m.loft(rings, paint)
        elif kind == 'cut':
            (u0, u1, v0, v1), w0, w1 = shape[1:]; c = fm[int(v0*fh):round(v1*fh), int(u0*fw):round(u1*fw)]; o = [(u0+x/fw, v0+y/fh) for x, y in outline(c, max(1.2, .006*fh))][::-1]
            m.face([at(u, v, w0) for u, v in o], front, True); m.face([at(u, v, w1) for u, v in o[::-1]], front, True)
            for a, b in zip(o, o[1:]+o[:1]): m.face([at(*a, w0), at(*a, w1), at(*b, w1), at(*b, w0)], lambda pts, q: front([V((p.x*.985, p.y, p.z)) for p in pts]), False)
        elif kind == 'slab':
            u0, u1 = shape[1:]; o = [(x/sw, y/sh) for x, y in outline(sm, .008*sh)][::-1]; l, r = [at(u0, v, w) for w, v in o], [at(u1, v, w) for w, v in o]; m.face(l[::-1], side, True); m.face(r, side, True)
            for i in range(len(o)): m.face([l[i-1], l[i], r[i], r[i-1]], paint, True)
        elif kind == 'box': u0, u1, v0, v1, w0, w1 = shape[1:]; m.box(at(u0, v1, w0), at(u1, v0, w1), paint)
        elif kind == 'tube': m.tube([at(*p) for p in shape[3]], shape[1], 6, pick(shape[2]))
        elif kind == 'cone': m.lathe(at(shape[1], shape[3][0][0], shape[2]), (0, 0, -1), [((v-shape[3][0][0])*H, r) for v, r in shape[3]], 10, pick(shape[4]))
        elif kind == 'wheel': u0, u1, w, v, r = shape[1:]; m.lathe(at(u0, v, w), (1, 0, 0), [(0, .001), (0, r*H), ((u1-u0)*W, r*H), ((u1-u0)*W, .001)], 16, lambda pts, q: side(pts) if abs(q.x) > .7 else pick((.03, .5))(pts))
    ob = m.build(n, M, root, (0, 0, 0)); total += m.tris; print(f'PROP {n} {m.tris} triangles, {W:.2f} x {D:.2f} x {H:.2f} m')
save('Props', 'props')
# a look at all of them side by side
if 'show' in sys.argv:
    for i, ob in enumerate(root.children): s = 1/max(ob.dimensions); ob.scale = (s, s, s); ob.location = (i % 12*1.25, i//12*-1.6, 0)
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'tmp/props.blend'))
