"""Suryanagar slab tower with a two-storey podium and continuous floor bands."""
from pathlib import Path
import sys
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from kit import Atlas, Mesh, V, material, picture, pivot, save, start
import numpy as np



W, D, G = 590, 352, 991
S, Z = 24/W, 48/(G-33)
BANDS = (110, 179, 247, 316, 384, 453, 521, 589, 657, 726, 794)
BAYS = ((75, 111, 147, 183, 219, 255, 292, 328, 365, 402, 439, 476, 513),
        (64, 100, 136, 173, 210, 248, 286))
BASE = ((73, 115, 158, 202, 247, 291, 334, 377, 417, 455, 492, 529),
        (64, 100, 136, 173, 210, 248, 286))


def tower_slab():
    start()
    front, rear, top = [picture('buildings/tower_slab'+suffix+'.webp') for suffix in ('', '_back', '_top')]
    crops, masks = {}, {}

    def crop(name, data, scale=1):
        h, w = data.shape[:2]
        crops[name] = (data, 0, 0, w, h, scale)
        masks[name] = np.ones((h, w), bool)


    # The glazing repeats on opposite walls. Keep the two entrances separate.
    for side, (x, width) in enumerate(((219, W), (959, D))):
        glass = front[61:G, x:x+width].copy()
        if side == 0: glass[918-61:, 243:339] = glass[918-61:, 113:209]
        for y, end in [(y, y+24) for y in BANDS[:-1]]+[(794, 842), (894, 919)]:
            a, b = y-63, end-59
            glass[a:b] = np.linspace(glass[a-1], glass[b], b-a)
        for rows, bars in ((glass[:750], BAYS[side]), (glass[750:], BASE[side])):
            for u in bars:
                rows[:, u-3:u+4] = np.linspace(rows[:, u-4], rows[:, u+4], 7, axis=1)
        crop(side, glass, .95)
    door = front[919:G, 464:557].copy()
    door[27:50, 38:44] = door[27:50, 29:35]
    door[27:50, 48:55] = door[27:50, 58:65]
    crop('door', door, 1.55)
    service = rear[919:G, 465:511].copy()
    service[33:46, 32:43] = service[33:46, 18:29]
    crop('service', service, 1.5)
    crop('deck', top[167:851, 158:1377], .36)
    crop('gutter', top[114:141, 124:1383], .45)
    crop('stone', front[114:132, 245:782], 1.25)
    crop('coping', top[76:104, 96:1440], .48)
    crop('steel', front[63:67, 303:475], 1.8)
    crop('silver', front[982:989, 246:459]*.76, 1.5)
    atlas = Atlas(crops, 1024, masks=masks)
    mat = material('TowerSlab', atlas, metal=.32)
    root = pivot('TowerSlab', (0, 0, 0))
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

    def member(side, l, r, t, b, outer, inner, paint):
        bounds = ((l, r, outer, inner), (W-inner, W-outer, l, r),
                  (W-r, W-l, D-inner, D-outer), (outer, inner, D-r, D-l))
        box(*bounds[side], t, b, paint)


    coping, gutter = strip('coping'), strip('gutter')

    def wall(q, n):
        if abs(n.z) > .5: return stone(q, n)
        side = outward(n)
        return [atlas.uv(side % 2, x, y-61) for x, y in (uvwall(a, side) for a in q)]

    def ring(x, d, y):
        return [p(u, v, y) for u, v in ((x, d), (W-x, d), (W-x, D-d), (x, D-d))]

    def slab(x, d, t, b, lip):
        m.loft([ring(x, d, b), ring(x, d, t+lip), ring(x-1, d-1, t+lip), ring(x-1, d-1, t)],
               lambda q, n: coping(q, n) if n.z > .9 else stone(q, n))

    box(34, W-34, 24, D-24, 60, 806, wall)
    box(9, W-9, 9, D-9, 836, G, wall)
    for y in BANDS:
        slab(25, 15, y, y+23, 4)
        if y != 794: box(29, W-29, 19, D-19, y+22, y+25, steel)
    box(29, W-29, 19, D-19, 60, 65, steel)
    for x in (27, W-40):
        for d in (17, D-29): box(x, x+13, d, d+12, 60, 802, stone)

    # Two floors share the broad corner piers. A recessed gutter separates
    # the podium coping from the narrower shaft above it.
    box(4, W-4, 4, D-4, 815, 841, stone)
    box(3, W-3, 3, D-3, 894, 918, stone)
    for x in (2, W-26):
        for d in (2, D-26):
            box(x, x+24, d, d+24, 818, G, stone)
            box(x-.5, x+24.5, d-.5, d+24.5, 818, 838, coping)

    for side in range(4):
        width = D if side % 2 else W
        inset = 34 if side % 2 else 24
        for x in BAYS[side % 2]:
            member(side, x-1.15, x+1.15, 61, 798, inset-2.6, inset+.5, silver)
        for x in BASE[side % 2]:
            bottom = 896 if side % 2 == 0 and 243 < x < 339 else 984
            member(side, x-1.25, x+1.25, 840, bottom, 6, 9.5, silver)
        for y in (841, 892, 918, 980):
            spans = [(26, 244), (338, width-26)] if side % 2 == 0 and y >= 918 else [(26, width-26)]
            for l, r in spans: member(side, l, r, y-.5, y+2, 5.7, 9.5, steel)
        for l, r in ([(26, 244), (338 if side == 0 else 292, width-26)] if side % 2 == 0 else [(26, width-26)]):
            member(side, l, r, 982, G, 4, 10, stone)

    for side, l, r, key in ((0, 245, 338, 'door'), (2, 246, 292, 'service')):
        def leaf(q, n):
            if abs(n.z) > .5 or outward(n) != side: return steel(q, n)
            return [atlas.uv(key, x-l, y-919) for x, y in (uvwall(a, side) for a in q)]
        member(side, l, r, 918, G, 6.5, 9.2, leaf)
        for x in (l, r-5): member(side, x, x+5, 918, G, 3, 7, silver)
        member(side, l+5, r-5, 918, 924, 3, 7, silver)
        if side == 0:
            member(side, 289, 294, 923, G, 3.5, 7, silver)
            member(side, l+5, r-5, 984, G, 3.3, 7, silver)
            for x in (286, 296):
                member(side, x-1, x+1, 948, 966, .5, 2.3, silver)
                for y in (949, 964): member(side, x-.8, x+.8, y, y+1.5, 2, 7, steel)
        else:
            member(side, 283, 286, 954, 963, 4, 7, steel)
            member(side, 278, 285, 956, 958, 2, 4.4, silver)
    member(2, 292, 338, 918, 983, 6.7, 10, steel)
    for x in (292, 334): member(2, x, x+4, 918, 983, 3, 7, silver)
    for y in range(921, 982, 3): member(2, 295, 335, y, y+1.5, 4, 7, silver)

    def deck(q, n):
        if n.z < .9: return stone(q, n)
        if q[0].z > 47.9: return coping(q, n)
        return [atlas.uv('deck', (a.x/S+W/2-31)*1219/(W-62), (D-21-a.y/S)*684/(D-42)) for a in q]

    m.loft([ring(0, 0, 818), ring(0, 0, 811), ring(12, 7, 811), ring(12, 7, 814)],
           lambda q, n: gutter(q, n) if n.z > .9 and q[0].z < (G-813)*Z else coping(q, n))
    m.loft([ring(24, 14, 61), ring(24, 14, 40), ring(22, 12, 40),
            ring(22, 12, 33), ring(31, 21, 33), ring(31, 21, 49)], deck)

    def solid(x, d, t, b, name):
        hull = Mesh(lambda q, n: [(0, 0)]*len(q))
        hull.box(p(x, d, b), p(W-x, D-d, t))
        hull.build(name+'-convcolonly', mat, root)

    solid(3, 3, 811, G, 'Solid1')
    solid(25, 15, 33, 811, 'Solid2')
    m.build('Body', mat, root)
    return SimpleNamespace(m=m, s=Z, save=lambda: save('TowerSlab', 'tower_slab'))


if __name__ == '__main__':
    tower_slab().save()
