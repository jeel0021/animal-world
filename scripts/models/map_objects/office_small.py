"""Four-storey office with a stair enclosure and twin rooftop coolers."""
from pathlib import Path
import sys
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from kit import Atlas, Mesh, V, material, picture, pivot, save, start
import numpy as np



W, D, G = 676, 658, 934
S = Z = 15/(G-135)


def office_small():
    start()
    front, rear, top = [picture('buildings/office_small'+suffix+'.webp') for suffix in ('', '_back', '_top')]
    crops, masks = {}, {}

    def crop(name, data, scale=1):
        h, w = data.shape[:2]
        crops[name] = (data, 0, 0, w, h, scale)
        masks[name] = np.ones((h, w), bool)


    # Give the frames clear glass behind them. Sample the full width of each
    # window row so the panes retain their individual weathering.
    glass = front[343:934, 85:693].copy()
    for row, bottom in ((343, 430), (491, 577), (641, 728), (789, 924)):
        pane = glass[row-343:bottom-343]
        if row == 789:
            pane[:, 210:390] = pane[:, 5:185]
            pane[:, 199:214] = pane[:, 12:27]
            pane[:, 389:397] = pane[:, 35:43]
            pane[22:32] = np.linspace(pane[21], pane[32], 10)
            bars = (70, 152, 275, 357, 455, 537)
        else:
            pane[:, 284:325] = pane[:, 9:50]
            bars = (49, 97, 146, 194, 243, 365, 414, 463, 510, 559)
        for x in bars:
            pane[:, x-5:x+6] = np.linspace(pane[:, x-6], pane[:, x+6], 11, axis=1)
    crop('glass', glass, .9)
    crop('blank', front[303:933, 1106:1455], .84)
    crop('other', rear[303:933, 880:1214], .84)
    crop('stone', front[305:341, 408:688])
    crop('coping', front[265:270, 89:683])
    crop('post', front[306:932, 57:82])
    crop('silver', front[346:423, 180:184], 2)
    crop('steel', front[192:197, 460:540], 2)
    crop('fan', top[438:580, 850:982], 1.25)
    crop('housing', front[183:254, 450:550], 1.35)
    stairs = rear[147:262, 487:689].copy()
    stairs[81:94, 127:144] = stairs[81:94, 148:165]
    crop('stair', stairs)
    crop('plaster', front[148:262, 96:288])
    deck = top[103:924, 346:1196].copy()
    deck[248:585, :310] = top[108:445, 652:962]
    deck[554:585, :310] = top[715:746, 672:982]
    deck[315:496, 485:810] = top[699:880, 798:1123]
    crop('roof', deck, .41)
    crop('lid', top[389:646, 369:622], .75)
    atlas = Atlas(crops, 1024, masks=masks)
    mat = material('OfficeSmall', atlas, metal=.32)
    root = pivot('OfficeSmall', (0, 0, 0))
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


    coping = strip('coping')

    def facade(side, key, l, r, t, b, depth, inside):
        h, w = atlas.solid[key].shape
        if key == "glass" and side % 2: w = r-l
        def paint(q, n):
            if abs(n.z) > .5 or outward(n) != side: return stone(q, n)
            return [atlas.uv(key, (x-l)*w/(r-l), (y-t)*h/(b-t)) for x, y in (uvwall(a, side) for a in q)]
        member(side, l, r, t, b, depth, inside, paint)

    def roof(q, n):
        if n.z < .9: return stone(q, n)
        return [atlas.uv('roof', (v.x/S+W/2-8)*850/(W-16), (D-9-v.y/S)*821/(D-18)) for v in q]

    box(8, W-8, 19, D-8, 299, G, roof)
    for side in range(4):
        wide = side % 2 == 0
        l, r = ((34, 642) if wide else (42, 256) if side == 1 else (380, 616))
        d = 14 if side == 0 else 4
        facade(side, 'glass', l, r, 343, G, d+2, d+7)
        if not wide:
            # A side shows only the front bay. Sample the uninterrupted group of panes.
            a, b = (256, 618) if side == 1 else (39, 380)
            facade(side, 'blank' if side == 1 else 'other', a, b, 302, G, d+.8, d+6)
            member(side, a if side == 1 else b-12, a+12 if side == 1 else b, 301, G, d, d+6, stone)
        for t, b in ((302, 343), (430, 491), (577, 641), (728, 789)):
            member(side, l, r, t, b, d-1, d+8, stone)
            if side == 0:
                member(side, l, r, b-40, b, 1, 16, stone)
                member(side, l, r, b-44, b-37, 0, 16, coping)

        spans = [(34, 327), (351, 642)] if wide else [(l, r)]
        if wide: member(side, 327, 351, 302, 789, d-2, d+4, stone)
        for a, b in spans:
            for x in np.linspace(a, b, 7 if wide else 6)[1:-1]:
                member(side, x-2.2, x+2.2, 343, 729, d, d+3, silver)
        member(side, l, r, 922, 926, d-.4, d+3, silver)
        member(side, l, r, 814, 819, d-1, d+3, silver)
        for a, b in ([(l, 255), (420, r)] if wide else [(l, r)]):
            member(side, a, b, 926, G, d-1, d+6, stone)
            for x in np.linspace(a, b, 4 if wide else 5)[1:-1]:
                member(side, x-2.4, x+2.4, 789, 926, d, d+3, silver)
        if wide:
            for x in (257, 420, 289, 338, 387):
                member(side, x-3, x+3, 789 if x in (257, 420) else 818, G, d-2, d+3, silver)
            member(side, 260, 417, 924, G, d-1, d+3, silver)
            for x in (332, 344):
                member(side, x-2, x+2, 859, 895, d-4, d-1, coping)
                for y in (861, 891): member(side, x-1.8, x+1.8, y, y+3, d-1.5, d+3, steel)

    def pier(q, n):
        if abs(n.z) > .5: return stone(q, n)
        coords = [uvwall(a, outward(n)) for a in q]
        left = min(x for x, y in coords)
        return [atlas.uv('post', 1.2+(x-left)*.73, y-306) for x, y in coords]

    for x in (5, W-34):
        for d in (13, D-33):
            box(x, x+29, d, d+29, 301, G, pier)
            box(x-3, x+32, d-2, d+31, 262, 303, stone)
            box(x-5, x+34, d-3, d+33, 257, 264, coping)
    for a, b, c, e in ((6, W-6, 13, 29), (6, W-6, D-23, D-6),
                       (6, 23, 29, D-23), (W-23, W-6, 29, D-23)):
        box(a, b, c, e, 267, 303, stone)
        box(a-1, b+1, c-1, e+1, 263, 271, coping)

    def stair(q, n):
        if abs(n.z) > .5: return stone(q, n)
        side = outward(n)
        key = 'stair' if side == 2 else 'plaster'
        h, w = atlas.solid[key].shape
        return [atlas.uv(key, (x-(44, 201, W-240, D-420)[side])*w/(219 if side%2 else 196),
                         (y-146)*h/152) for x, y in (uvwall(a, side) for a in q)]

    box(44, 240, 201, 420, 146, 300, stair)
    def lid(q, n):
        if n.z < .9: return stone(q, n)
        return [atlas.uv('lid', (a.x/S+W/2-41)*253/202, (423-a.y/S)*257/225) for a in q]
    def cap(a, b, c, d, y):
        return [p(a, c, y), p(b, c, y), p(b, d, y), p(a, d, y)]
    m.loft([cap(41, 243, 198, 423, 147), cap(41, 243, 198, 423, 135),
            cap(52, 232, 209, 412, 135), cap(52, 232, 209, 412, 141)], lid)
    for x in (63, 120): box(x, x+4, 419, 424, 183, 299, silver)
    box(63, 124, 419, 424, 182, 187, silver)
    box(105, 115, 419, 426, 258, 261, silver)

    for x in (400, 515):
        def housing(q, n):
            if n.z > .9:
                return [atlas.uv('fan', u, v) for u, v in ((1, 141), (131, 141), (131, 1), (1, 1))]
            if n.z < -.9: return steel(q, n)
            side = outward(n)
            return [atlas.uv('housing', a-(x, 263, W-x-100, D-363)[side], y-183)
                    for a, y in (uvwall(v, side) for v in q)]
        box(x, x+100, 263, 363, 182, 254, housing)
        for u in (x+3, x+84):
            for d in (266, 346): box(u, u+13, d, d+13, 253, 300, silver)
        def fan(q, n):
            if n.z < .9: return silver(q, n)
            return [atlas.uv('fan', (a.x/S+W/2-x)*1.32, (363-a.y/S)*1.42) for a in q]

        m.tube([p(x+50, 313, 182.5), p(x+50, 313, 173)], 40*S, 16, fan)

    for i, bounds in enumerate(((5, W-5, 13, D-4, 264, G), (44, 240, 201, 420, 135, 298)), 1):
        a, b, c, e, t, y = bounds
        hull = Mesh(lambda q, n: [(0, 0)]*len(q))
        hull.box(p(a, c, y), p(b, e, t))
        hull.build(f'Solid{i}-convcolonly', mat, root)
    m.build('Body', mat, root)
    return SimpleNamespace(m=m, s=Z, save=lambda: save('OfficeSmall', 'office_small'))


if __name__ == '__main__':
    office_small().save()
