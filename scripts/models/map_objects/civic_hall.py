"""Civic hall with a recessed glazed lobby, a free colonnade and a raised glazed roof."""
from pathlib import Path
import sys
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from kit import Atlas, Mesh, V, material, picture, pivot, save, start
import numpy as np



W, D, G = 946, 464, 638
S = Z = 11/(G-399)
COLUMNS = (11, 77, 143, 209, 275, 342, 407, 473, 539, 605, 672, 738, 803, 869, 935)


def civic_hall():
    start()
    front, rear, top = [picture('buildings/civic_hall'+suffix+'.webp') for suffix in ('', '_back', '_top')]
    crops, masks = {}, {}

    def crop(name, data, scale=1):
        h, w = data.shape[:2]
        crops[name] = (data, 0, 0, w, h, scale)
        masks[name] = np.ones((h, w), bool)


    # Keep the reflections in each pane but take out the drawn colonnade,
    # transoms and window bars. The two long elevations have the same glazing.
    wall = rear[453:603, 22:968].copy()
    for i, x in enumerate(COLUMNS):
        if i == 0: wall[:, :24] = wall[:, 25:49]
        elif i == 14: wall[:, -24:] = wall[:, -49:-25]
        else: wall[:, x-11:x+11] = np.linspace(wall[:, x-12], wall[:, x+11], 22, axis=1)
    for a, b in zip(COLUMNS, COLUMNS[1:]):
        x = (a+b)//2
        wall[:, x-5:x+6] = np.linspace(wall[:, x-6], wall[:, x+6], 11, axis=1)
    wall[58:67] = np.linspace(wall[57], wall[67], 9)
    crop('wall', wall, .92)
    crop('stone', front[432:443, 25:965], .95)
    crop('silver', front[517:598, 66:70], 2)
    crop('steel', front[446:452, 46:90], 2)
    crop('pier', front[452:597, 159:171], 2)
    crop('side', front[446:636, 1154:1220], 1.5)
    crop('plinth', np.tile(front[604:637, 1153:1222], (1, 14, 1)), 1)
    crop('tread', top[833:853, 460:1077], 1.3)
    crop('door', front[525:593, 461:471], 2)
    roof = top[148:806, 57:1479].copy()
    for x in (157, 258, 361, 462, 564, 666, 768, 870, 972, 1074, 1176, 1277, 1379):
        u = x-57
        roof[:, u-7:u+8] = np.linspace(roof[:, u-8], roof[:, u+8], 15, axis=1)
    for y in (240, 334, 429, 524, 619, 713):
        v = y-148
        roof[v-7:v+8] = np.linspace(roof[v-8], roof[v+8], 15)
    crop('glass', roof, .6)
    crop('beam', top[125:142, 49:1484], .58)
    atlas = Atlas(crops, 1024, masks=masks)
    mat = material('CivicHall', atlas, metal=.32)
    root = pivot('CivicHall', (0, 0, 0))
    m = Mesh(None)
    m.edge = 0

    def p(x, d, y):
        return V(((x-W/2)*S, (d-46)*S, (G-y)*Z))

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
        x, d = a.x/S+W/2, a.y/S+46
        return (x, d, W-x, D-d)[side], G-a.z/Z

    def member(side, l, r, t, b, outer, inner, paint):
        bounds = ((l, r, outer, inner), (W-inner, W-outer, l, r),
                  (W-r, W-l, D-inner, D-outer), (outer, inner, D-r, D-l))
        box(*bounds[side], t, b, paint)


    plinth, tread, beam = map(strip, ('plinth', 'tread', 'beam'))

    def curtain(q, n):
        if abs(n.z) > .5: return stone(q, n)
        side = outward(n)
        return [atlas.uv('wall', u, y-453) for u, y in (uvwall(a, side) for a in q)]

    box(22, W-22, 46, D-22, 452, 605, curtain)
    def base(q, n):
        if abs(n.z) > .5: return tread(q, n)
        return [atlas.uv('plinth', u, y-604) for u, y in (uvwall(a, outward(n)) for a in q)]

    box(2, W-2, 2, D-2, 606, G, base)
    box(1, W-1, 1, D-1, 602, 610, tread)
    box(0, W, 0, D, 426, 445, stone)
    box(4, W-4, 4, D-4, 423, 431, beam)
    box(19, W-19, 43, D-20, 444, 455, stone)

    def pillar(q, n):
        if abs(n.z) > .5: return stone(q, n)
        coords = [uvwall(a, outward(n)) for a in q]
        l = min(x for x, y in coords)
        return [atlas.uv('pier', 1.2+(x-l)*.64, y-452) for x, y in coords]

    def collision(label, lo, hi):
        hull = Mesh(lambda q, n: [(0, 0)]*len(q))
        hull.box(lo, hi)
        hull.build(label+'-convcolonly', mat, root)

    # Front piers stand clear of the window wall. Leave a double bay at the doors.
    for side in (0, 2):
        for j, x in enumerate(COLUMNS):
            if side == 0 and j == 7: continue
            member(side, x-7, x+7, 449, 599, 4, 18, pillar)
            member(side, x-8, x+8, 444, 451, 3, 19, stone)
            member(side, x-8, x+8, 597, 606, 3, 19, plinth)
            if side == 0:
                collision(f'Column{j}', p(x-7, 4, 602), p(x+7, 18, 445))
        depth = 46 if side == 0 else 22
        for a, b in zip(COLUMNS, COLUMNS[1:]):
            x = (a+b)/2
            if side == 0 and 413 < x < 533: continue
            member(side, x-1.6, x+1.6, 454, 603, depth-3, depth+1, silver)
        member(side, 21, W-21, 513, 517, depth-3.2, depth+1, silver)

    # Glazed returns enclose the ends of the porch while the central bays stay open.
    for x in (12, W-25):
        box(x, x+13, 17, 47, 445, 603, curtain)
        box(x, x+13, D-24, D-17, 445, 603, stone)
        collision(f'Return{x}', p(x, 17, 602), p(x+13, 47, 445))
    for side in (1, 3):
        spans = ((97, 167), (225, 275), (333, 391))
        if side == 3: spans = [(D-b, D-a) for a, b in reversed(spans)]
        def panel(q, n):
            if abs(n.z) > .5 or outward(n) != side: return stone(q, n)
            return [atlas.uv('side', (u-l)*66/(r-l), y-446) for u, y in (uvwall(a, side) for a in q)]
        for l, r in spans: member(side, l, r, 445, 602, 1, 24, panel)
        for x in (67, 196, 304, 418):
            if side == 3: x = D-x
            member(side, x-1.6, x+1.6, 452, 603, 19, 23, silver)
        member(side, 47 if side == 1 else 22, D-22 if side == 1 else D-47, 513, 517, 18.6, 23, silver)

    # Four glass leaves, two paired pulls, and a taller transom in the middle bay.
    def door(q, n):
        if n.y > -.9: return steel(q, n)
        return [atlas.uv('door', 1.2+7*(i in (1, 2)), (G-a.z/S-521)*.8) for i, a in enumerate(q)]

    for x in (415, 433, 453, 473, 493, 513, 531):
        box(x-1.8, x+1.8, 39, 46.5, 459 if x in (415, 531) else 518, 603, silver)
    for x in (433, 453, 473, 493): box(x+1, x+19, 42, 47, 520, 602, door)
    for y in (459, 514, 598): box(415, 531, 38.5, 46.5, y, y+6, silver)
    for x in (451, 455, 491, 495):
        box(x-.7, x+.7, 35, 37, 546, 572, silver)
        for y in (547, 570): box(x-.7, x+.7, 36.5, 42.5, y, y+1.6, steel)

    # Four treads with a continuous inclined collision face midway between the tread edges.
    for j in range(4):
        a = 271+6*j
        box(a, W-a, -59+15*j, 1, G-9*(j+1), G-9*j, tread)
        box(a-.4, W-a+.4, -59.5+15*j, -55+15*j, G-9*(j+1)-.1, G-9*(j+1)+1.6, beam)
    ramp = Mesh(lambda q, n: [(0, 0)]*len(q))
    ramp.loft([[p(x, d, y) for d, y in ((-66.5, G), (2, G), (2, 602), (-6.5, 602))]
               for x in (278, W-278)])
    ramp.build('Steps-convcolonly', mat, root)
    collision('Landing', p(2, 1, G), p(W-2, D-2, 602))
    collision('Hall', p(18, 42, 602), p(W-18, D-5, 399))

    def skylight(q, n):
        if n.z < -.9: return stone(q, n)
        if n.z > .9:
            return [atlas.uv('glass', (v.x/S+W/2-10)*1422/(W-20), (D-10-v.y/S-46)*658/(D-20)) for v in q]
        side = outward(n)
        return [atlas.uv('glass', u*1.45, (y-403)*1.5) for u, y in (uvwall(a, side) for a in q)]

    box(10, W-10, 9, D-9, 403, 426, skylight)
    for side in range(4):
        width, count = (W, 14) if side % 2 == 0 else (D, 7)
        edge = 7 if side % 2 == 0 else 20
        member(side, edge, width-edge, 399, 405, 7, 20, beam)
        for x in np.linspace(11, width-11, count+1):
            member(side, x-1.5, x+1.5, 404, 425, 7, 11, stone)
    for x in np.linspace(19, W-19, 15)[1:-1]: box(x-2, x+2, 19, D-19, 400, 404, beam)
    for d in np.linspace(20, D-20, 8)[1:-1]: box(19, W-19, d-2, d+2, 400.4, 404, beam)
    m.build('Body', mat, root)
    return SimpleNamespace(m=m, s=Z, save=lambda: save('CivicHall', 'civic_hall'))


if __name__ == '__main__':
    civic_hall().save()
