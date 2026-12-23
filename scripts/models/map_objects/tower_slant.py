"""Suryanagar steel-blue tower. Run from the project root with blender -b -P scripts/models/map_objects/tower_slant.py."""
from pathlib import Path
import sys
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from kit import Atlas, Mesh, V, material, picture, pivot, save, start
import numpy as np


# The two elevations share floor levels. Coordinates run down from the high roof corner.
W, D, G = 334, 260, 994
S, Z = 22 / W, 68 / (G - 29)
BANDS = [(186, 197), (344, 361), (510, 527), (676, 693), (842, 860)]
RAILS = (236, 274, 311, 400, 438, 475, 566, 604, 641, 732, 770, 807)
BAYS = ((43, 70, 98, 125, 153, 182, 209, 237, 264, 291),
        (43, 69, 89, 115, 139, 163, 189, 217))


def tower_slant():
    start()
    front, rear, top = [picture('buildings/tower_slant'+suffix+'.webp') for suffix in ('', '_back', '_top')]
    crops, masks = {}, {}

    def crop(name, data, scale=1):
        h, w = data.shape[:2]
        crops[name] = (data, 0, 0, w, h, scale)
        masks[name] = np.ones((h, w), bool)

    # Sample inside each pane. The real jambs and transoms supply their own edges.
    for side, (src, x, width) in enumerate(((front, 334, W), (front, 940, D), (rear, 334, W), (rear, 940, D))):
        shift = int(side >= 2)
        wall = src[186-shift:G-shift, x:x+width].copy()
        for row in RAILS:
            k = row-186
            wall[k-4:k+5] = np.linspace(wall[k-5], wall[k+5], 9)
        for u in BAYS[side % 2]:
            wall[:656, u-3:u+4] = np.linspace(wall[:656, u-4], wall[:656, u+4], 7, axis=1)
        if side in (0, 2):
            leaf = wall[700:, 122:212].copy()
            if side == 0:
                for u in (41, 51): leaf[48:85, u-3:u+3] = leaf[48:85, u-10:u-4] if u == 41 else leaf[48:85, u+4:u+10]
            crop('door'+str(side), leaf, 1.35)
            start_row = 708 if side == 0 else 703
            wall[start_row:, 124:211] = wall[start_row:, 22:109]
        if side < 2:
            for u in BAYS[side]:
                if side == 0 and 125 <= u <= 211: continue
                wall[675:797, u-3:u+4] = np.linspace(wall[675:797, u-4], wall[675:797, u+4], 7, axis=1)
        crop(side, wall, .84)

    # Keep the weathering from the white concrete and the thin metal sections.
    crop('stone', front[679:691, 353:651])
    crop('silver', front[235:238, 351:650])
    crop('steel', front[197:200, 351:650])
    roof = top[72:953, 222:1314].copy()
    ribs = (175, 274, 371, 467, 563, 660, 756, 851)
    for y in ribs:
        i = y-72
        roof[i-6:i+11] = np.linspace(roof[i-7], roof[i+11], 17)
    crop('deck', roof, .30)
    # The vertical cladding has no horizontal roof seams. Remove the painted
    # panel joints before adding the narrow, standing metal strips.
    panel = front[65:184, 955:1185].copy()
    for x in (970, 989, 1009, 1031, 1055, 1078, 1099, 1119, 1143, 1168):
        u = x-955
        panel[:, u-3:u+4] = np.linspace(panel[:, u-4], panel[:, u+4], 7, axis=1)
    crop('panel', panel, 1.1)
    crop('pier', front[188:992, 337:347])
    atlas = Atlas(crops, 1024, masks=masks)
    mat = material('TowerSlant', atlas, metal=.32)
    root = pivot('TowerSlant', (0, 0, 0))
    m = Mesh(None)
    m.edge = 0

    def p(x, d, y):
        return V(((x-W/2)*S, d*S, (G-y)*Z))

    def strip(name):
        # Run the long axis of a strip down the long edge, including sloping returns.
        w, h = atlas.solid[name].shape[::-1]
        def paint(q, n):
            u = max((a-q[i-1] for i, a in enumerate(q)), key=lambda v: v.length).normalized()
            v = n.cross(u)
            xy = np.array([(a.dot(u), a.dot(v)) for a in q])
            xy -= xy.min(axis=0)
            k = min((w-2.2, h-2.2)/np.maximum(xy.max(axis=0), .0001))
            return [atlas.uv(name, 1.1+a*k, 1.1+b*k) for a, b in xy]
        return paint

    stone, silver, steel = map(strip, ('stone', 'silver', 'steel'))

    def box(x0, x1, d0, d1, t, b, paint):
        m.box(p(x0, d0, b), p(x1, d1, t), paint)

    def outward(n):
        return (0 if n.y < 0 else 2) if abs(n.y) > .5 else (1 if n.x > 0 else 3)

    def uvwall(a, side):
        x, d = a.x/S+W/2, a.y/S
        return (x, d, W-x, D-d)[side], G-a.z/Z

    def wall(q, n):
        if abs(n.z) > .5: return stone(q, n)
        side = outward(n)
        return [atlas.uv(side, x, y-186) for x, y in (uvwall(a, side) for a in q)]

    def member(side, l, r, t, b, outer, inner, paint):
        bounds = ((l, r, outer, inner), (W-inner, W-outer, l, r),
                  (W-r, W-l, D-inner, D-outer), (outer, inner, D-r, D-l))
        box(*bounds[side], t, b, paint)

    box(4, W-4, 4, D-4, 186, G, wall)
    for side in range(4):
        width = W if side % 2 == 0 else D
        for top_y, bottom in BANDS:
            member(side, 13.7, width-13.7, top_y, bottom, 1, 5, stone)
        for y in RAILS:
            member(side, 13.7, width-13.7, y-1.65, y+1.65, 2, 4.5, silver)
        for i, x in enumerate(BAYS[side % 2]):
            finish = silver if i % 3 == 0 else steel
            member(side, x-.93, x+.93, 196, 843, 2.7, 4.5, finish)
            if side == 1 or (side == 0 and (x < 125 or x > 211)):
                member(side, x-1.1, x+1.1, 859.7, 983.3, 2.5, 4.5, finish)
        for l, r in ([(14, 125), (211, width-14)] if side % 2 == 0 else [(14, width-14)]):
            member(side, l-.2, r+.2, 983, G, 1, 5, stone)

    # The leaves are set behind projecting lintels and jambs. No curb across either door.
    for side, t, l, r in ((0, 894, 125, 211), (2, 889, 125, 209)):
        def door(q, n):
            if abs(n.z) > .5 or outward(n) != side: return steel(q, n)
            return [atlas.uv('door'+str(side), x-122, y-886) for x, y in (uvwall(a, side) for a in q)]
        member(side, l+8, r-8, t+8, G, 3, 4.3, door)
        member(side, l, r, t, t+9, 0, 5, stone)
        for x in (l, r-8): member(side, x, x+8, t+9, G, .5, 5, stone)
        if side == 0:
            for x in (134, 166, 170, 201):
                member(side, x-1.3, x+1.3, 903, 989, 2.2, 3.3, silver)
            for y in (904, 987):
                member(side, 133, 203, y-1.4, y+1.4, 2.1, 3.3, silver)
            for x in (163, 173):
                member(side, x-.8, x+.8, 937, 968, .6, 1.6, silver)
                for y in (938, 966): member(side, x-.7, x+.7, y-.7, y+.7, 1.5, 3.2, steel)
        else:
            member(side, 139, 142, 946, 957, 2, 3.2, steel)
            member(side, 140, 151, 950, 952, 1, 2.1, silver)

    def slope(x):
        return 106-77*x/W

    def wedge(l, r, a, b, rise, bottom, paint):
        rings = [[p(x, d, y(x)) for x, d in ((l, a), (r, a), (r, b), (l, b))]
                 for y in (bottom, lambda x: slope(x)+rise)]
        m.loft(rings, paint, flat=True)

    def pier(q, n):
        if abs(n.z) > .5: return stone(q, n)
        coords = [uvwall(a, outward(n)) for a in q]
        first = min(x for x, y in coords)
        return [atlas.uv('pier', 1.2+(x-first)*.58, max(2, y-188)) for x, y in coords]

    for x in (1, W-14):
        for d in (1, D-14):
            wedge(x, x+13, d, d+13, 7, lambda x: 186, stone)
            box(x, x+13, d, d+13, 186, G, pier)

    def crown(q, n):
        if n.z > .9: return [atlas.uv('deck', (a.x/S+W/2-4)*1092/(W-8), (D-4-a.y/S)*881/(D-8)) for a in q]
        if n.z < -.9: return stone(q, n)
        side = outward(n)
        return [atlas.uv('panel', x*226/(W if side % 2 == 0 else D), (y-29)*.74) for x, y in (uvwall(a, side) for a in q)]

    wedge(4, W-4, 4, D-4, 6, lambda x: 187, crown)
    for d in (0, D-5): wedge(0, W, d, d+5, 0, lambda x: slope(x)+9, stone)
    for x in (0, W-5): wedge(x, x+5, 5, D-5, 0, lambda x: slope(x)+9, stone)
    for y in ribs:
        d = D-4-(y-72)*(D-8)/881
        wedge(4.8, W-4.8, d-1, d+1, 3.6, lambda x: slope(x)+6.3, silver)
    for side in range(4):
        width = W if side % 2 == 0 else D
        for x in np.linspace(14, width-14, 15 if side % 2 == 0 else 12)[1:-1]:
            y = slope((x, W, W-x, 0)[side])
            member(side, x-.65, x+.65, y+8, 186, 3, 4.5, steel)

    def solid(lo, hi, name):
        hull = Mesh(lambda q, n: [(0, 0)]*len(q))
        hull.box(lo, hi)
        hull.build(name+'-convcolonly', mat, root)

    solid(p(1, 1, G), p(W-1, D-1, 106), 'Solid1')
    m.build('Body', mat, root)
    return SimpleNamespace(m=m, s=Z, save=lambda: save('TowerSlant', 'tower_slant'))


if __name__ == '__main__':
    tower_slant().save()
