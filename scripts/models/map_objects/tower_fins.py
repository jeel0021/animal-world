"""Suryanagar corner tower with continuous curved glazing and projecting limestone fins."""
from pathlib import Path
import sys
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from kit import Atlas, Mesh, V, material, picture, pivot, save, start
import numpy as np



W = D = 340
G = 992
S, Z = 20/W, 55/(G-30)
BANDS = (108, 167, 226, 284, 343, 402, 461, 519, 578, 637, 695, 754, 812, 872)
FINS = ((16, 82, 146, 210, 276), (58, 124, 191, 257, 322),
        (7, 79, 145, 209, 275, 334), (7, 66, 131, 197, 262, 334))


def tower_fins():
    start()
    front, rear, top = [picture('buildings/tower_fins'+suffix+'.webp') for suffix in ('', '_back', '_top')]
    crops, masks = {}, {}

    def crop(name, data, scale=1):
        h, w = data.shape[:2]
        crops[name] = (data, 0, 0, w, h, scale)
        masks[name] = np.ones((h, w), bool)


    # Remove the concrete from the curtain wall, including the drawn perspective
    # on the round return. Use a continuous strip of glass around that corner.
    for side, (src, x) in enumerate(((front, 293), (front, 904), (rear, 294), (rear, 901))):
        wall = src[53:G, x:x+W].copy()
        if side in (0, 2):
            l, r, t = (130, 206, 914) if side == 0 else (158, 195, 922)
            leaf = wall[t-53:, l:r].copy()
            if side == 0:
                leaf[24:62, 30:37] = leaf[24:62, 21:28]
                leaf[24:62, 41:48] = leaf[24:62, 50:57]
            else:
                leaf[34:47, 4:14] = leaf[34:47, 15:25]
            crop('door'+str(side), leaf, 1.6)
            wall[t-55:, l:r] = wall[t-55:, l-(r-l):l]
        for u in FINS[side]:
            a, b = max(0, u-7), min(W, u+8)
            wall[:, a:b] = np.linspace(wall[:, max(15, a-1)], wall[:, min(W-16, b)], b-a, axis=1)
        for y in BANDS:
            k = y-53
            wall[k-2:k+15] = np.linspace(wall[k-3], wall[k+15], 17)
        if side == 0:
            wall[:, 284:] = wall[:, 285:300].mean(axis=1, keepdims=True)
            crop('curve', wall[:, 285:299], 1)
        if side == 1: wall[:, :51] = wall[:, 38:49].mean(axis=1, keepdims=True)
        crop(side, wall, .76)
    crop('deck', top[51:975, 301:1234], .45)
    crop('stone', front[32:52, 296:596], 1.4)
    crop('silver', front[112:119, 328:358], 2)
    crop('steel', front[55:59, 318:365], 2)
    crop('fin', rear[54:991, 434:442], 1)
    atlas = Atlas(crops, 1024, masks=masks)
    mat = material('TowerFins', atlas, metal=.32)
    root = pivot('TowerFins', (0, 0, 0))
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


    def ring(inset, y):
        radius = 66-inset
        arc = [(W-66+radius*np.sin(a), 66-radius*np.cos(a)) for a in np.linspace(0, np.pi/2, 13)]
        return [p(x, d, y) for x, d in [(inset, inset), *arc, (W-inset, D-inset), (inset, D-inset)]]

    def wall(q, n):
        if abs(n.z) > .5: return stone(q, n)
        if n.x > .01 and n.y < -.01:
            return [atlas.uv('curve', 2+10*(i in (1, 2)), G-a.z/Z-53) for i, a in enumerate(q)]
        side = outward(n)
        return [atlas.uv(side, x, y-53) for x, y in (uvwall(a, side) for a in q)]

    m.loft([ring(6, G), ring(6, 52)], wall)
    for y in BANDS:
        m.loft([ring(3, y+13), ring(3, y+3), ring(2.4, y+2), ring(2.4, y)], silver)

    def fin(q, n):
        if abs(n.z) > .5: return stone(q, n)
        coords = [uvwall(a, outward(n)) for a in q]
        left = min(x for x, y in coords)
        return [atlas.uv('fin', 1.2+(x-left)*.43, y-54) for x, y in coords]

    for side, posts in enumerate(FINS):
        for x in posts:
            bottom = 885 if side == 0 and x == 146 else G
            member(side, x-5, x+5, 52.5, bottom, .25, 7, fin)
        centers = ((49, 114, 179, 243), (91, 156, 224, 288),
                   (45, 111, 176, 241, 305), (36, 99, 164, 229, 295))
        for x in centers[side]:
            member(side, x-.55, x+.55, 53, 874, 5, 6.2, steel)
        for l, r in ([(6, 130), (206, W-66)] if side == 0 else
                     [(66, D-6)] if side == 1 else [(6, 158), (195, W-6)] if side == 2 else [(6, D-6)]):
            member(side, l, r, 983, G, 2, 7, stone)
    for x, d in ((2, 2), (2, D-11), (W-11, D-11)):
        box(x, x+9, d, d+9, 53, G, stone)
    curb = [r[1:14] for r in (ring(2, G), ring(2, 983), ring(7, 983), ring(7, G))]
    m.loft(curb+[curb[0]], stone, caps=False, closed=False)
    m.face([r[0] for r in curb], stone)
    m.face([r[-1] for r in reversed(curb)], stone)

    # Slender glazing bars follow the radius, between the taller concrete fins.
    for a in np.linspace(0, np.pi/2, 5):
        u, v = np.sin(a), np.cos(a)
        m.loft([[p(W-66+r*u+t*v, 66-r*v+t*u, y) for r, t in
                 ((59.7, -.7), (61.2, -.7), (61.2, .7), (59.7, .7))] for y in (983, 53)], steel)

    for side, l, r, t in ((0, 130, 206, 914), (2, 158, 195, 922)):
        def door(q, n):
            if abs(n.z) > .5 or outward(n) != side: return steel(q, n)
            return [atlas.uv('door'+str(side), x-l, y-t) for x, y in (uvwall(a, side) for a in q)]
        member(side, l, r, t, G, 4.6, 6.2, door)
        for x in ([l+1.5, 167, 170, r-1.5] if side == 0 else [l+1.5, r-1.5]):
            member(side, x-1.3, x+1.3, t, G, 3, 5, silver)
        for y in (t, G-3): member(side, l, r, y, y+3, 2.8, 5, silver)
        if side == 0:
            for x in (164, 174):
                member(side, x-1, x+1, 941, 973, .5, 2, silver)
                for y in (942, 971): member(side, x-.8, x+.8, y, y+1.4, 1.9, 5, steel)
        else:
            member(side, 163, 165, 957, 967, 3, 5, steel)
            member(side, 164, 171, 960, 962, 2, 3.2, silver)

    def roof(q, n):
        if n.z < .9 or q[0].z > 54.9: return stone(q, n)
        return [atlas.uv('deck', (a.x/S+W/2-4)*933/(W-8), (D-4-a.y/S)*924/(D-8)) for a in q]

    m.loft([ring(0, 53), ring(0, 30), ring(4, 30), ring(4, 41)], roof)
    hull = Mesh(lambda q, n: [(0, 0)]*len(q))
    hull.loft([ring(2, G), ring(2, 30)])
    hull.build('Solid1-convcolonly', mat, root)
    m.build('Body', mat, root)
    return SimpleNamespace(m=m, s=Z, save=lambda: save('TowerFins', 'tower_fins'))


if __name__ == '__main__':
    tower_fins().save()
