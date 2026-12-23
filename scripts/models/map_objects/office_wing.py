"""Two office wings with a shared entrance ridge and a courtyard open to the rear."""
from pathlib import Path
import sys
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from kit import Atlas, Mesh, V, material, picture, pivot, save, start
import numpy as np



G = 949
S = Z = 30/725
# Plan points from the front and side elevations. The inner corner follows the roof.
PLAN = np.array(((0, 0), (441, 259), (372, 374), (0, 151), (-372, 374), (-441, 259)), float)
LEVELS = (341, 421, 500, 577, 656, 734, 812)


def office_wing():
    start()
    front, rear, top = [picture('buildings/office_wing'+suffix+'.webp') for suffix in ('', '_back', '_top')]
    crops, masks = {}, {}

    def crop(name, data, scale=1):
        h, w = data.shape[:2]
        crops[name] = (data, 0, 0, w, h, scale)
        masks[name] = np.ones((h, w), bool)


    # The two wings repeat the same bays, with different doors on the service side.
    for k, (src, x, width, centers) in enumerate((
            (front, 72, 440, (59, 95, 132, 169, 206, 243, 279, 316, 353, 391)),
            (front, 1260, 115, (32, 82)),
            (rear, 140, 372, (43, 75, 107, 140, 172, 204, 236, 268, 300, 332)))):
        glass = src[282:G, x:x+width].copy()
        if k == 1:
            glass[:, 44:68] = glass[:, 19:43]
        else:
            l, r = (166, 289) if k == 0 else (134, 239)
            glass[560:, l:r] = glass[560:, 39:39+r-l]
        for y in LEVELS:
            i = y-282
            glass[i-6:i+30] = np.linspace(glass[i-7], glass[i+30], 36)
        for u in centers:
            glass[:530, u-4:u+5] = np.linspace(glass[:530, u-5], glass[:530, u+5], 9, axis=1)
        # Reuse clear lobby panes behind the ground-floor glazing bars.
        for j in range(width):
            glass[561:652, j] = front[843:934, 116+j%35]
        if k != 1: glass[585:590] = np.linspace(glass[584], glass[590], 5)
        crop(k, glass, .89)
    for key, src, x, w, y in [('door', front, 243, 113, 844), ('service', rear, 278, 97, 844)]:
        leaf = src[y:G, x:x+w].copy()
        for u in ([52, 61] if key == 'door' else [43, 54]):
            a = 58 if key == 'door' else 39
            j = u-13 if u < w/2 else u+6
            leaf[a:a+26, u-3:u+4] = leaf[a:a+26, j:j+7]
        crop(key, leaf, 1.35)
    crop('stone', front[232:274, 76:499])
    crop('silver', front[344:358, 83:496])
    crop('steel', front[287:292, 99:496])
    crop('concrete', top[350:415, 182:245])
    crop('lid', top[643:722, 734:802])
    # Rectify a fan grille from the plan into the cooler's own axes.
    v, u = np.mgrid[-18:19, -18:19]
    crop('fan', top[np.rint(336+.515*u+.857*v).astype(int), np.rint(289+.857*u-.515*v).astype(int)], 1.8)
    crop('metal', top[655:706, 745:784])
    atlas = Atlas(crops, 1024, masks=masks)
    mat = material('OfficeWing', atlas, metal=.32)
    root = pivot('OfficeWing', (0, 0, 0))
    m = Mesh(None)
    m.edge = 0

    def p(x, d, y):
        return V((x*S, d*S, (G-y)*Z))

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


    metal, concrete = strip('metal'), strip('concrete')

    def ring(y, inset):
        out = []
        for i, a in enumerate(PLAN):
            b = PLAN[(i+1) % 6]
            directions = np.array([a-PLAN[i-1], b-a])
            normals = directions[:, ::-1]*[-1, 1]
            delta = np.linalg.solve(normals, np.linalg.norm(normals, axis=1)*inset)
            out.append(p(*(a+delta), y))
        return out

    def frame(i):
        a, b = PLAN[i], PLAN[(i+1) % 6]
        length = np.linalg.norm(b-a)
        t = (b-a)/length
        inward = np.array([-t[1], t[0]])
        return a, t, inward, length

    def wall(q, n):
        if abs(n.z) > .5: return stone(q, n)
        i = min(range(6), key=lambda j: np.dot(frame(j)[2], n[:2]))
        a, t, normal, length = frame(i)
        k = (0, 1, 2, 2, 1, 0)[i]
        return [atlas.uv(k, np.dot(np.array(v[:2])/S-a, t)/length*(440, 115, 372)[k], G-v.z/S-282) for v in q]

    m.loft([ring(G, 7), ring(282, 7)], wall)
    for y in LEVELS:
        m.loft([ring(y+27, 3.5), ring(y+20, 3.5), ring(y+20, 1), ring(y, 1)], silver)
    m.loft([ring(285, 2), ring(229, 2), ring(229, 0), ring(224, 0),
            ring(224, 7), ring(249, 7)], lambda q, n: concrete(q, n) if n.z > .9 and q[0].z < 29.9 else stone(q, n))

    for i in range(6):
        a, t, normal, length = frame(i)
        k = (0, 1, 2, 2, 1, 0)[i]
        width = (440, 115, 372)[k]

        def point(u, d, y):
            return p(*(a+t*u*length/width+normal*d), y)

        def block(l, r, outer, inner, top_y, b, paint):
            m.loft([[point(u, d, y) for u, d in ((l, outer), (r, outer), (r, inner), (l, inner))]
                    for y in (b, top_y)], paint)

        def panel(key, l, r, y, b, outer, inner):
            h, w = atlas.solid[key].shape
            def paint(q, n):
                if np.dot(n[:2], normal) > -.9: return metal(q, n)
                return [atlas.uv(key, (np.dot(np.array(v[:2])/S-a, t)*width/length-l)*w/(r-l),
                                 (G-v.z/S-y)*h/(b-y)) for v in q]
            block(l, r, outer, inner, y, b, paint)

        l, r = ((13, 420) if i == 0 else (21, 429)) if k == 0 else ((13, 101) if k == 1 else (12, 361))
        for u, v in ((1, l), (r, width-1)):
            block(u, v, 1.6, 11, 275, G, stone)
        if k == 1: block(50, 64, 2, 8, 281, 816, stone)
        for x in ([32, 82] if k == 1 else np.linspace(l, r, 12)[1:-1]):
            block(x-1, x+1, 5.5, 7.5, 282, 813, metal)
        if k == 1:
            block(l, r, 3, 8, 934, G, stone)
            block(55, 59, 4, 7.5, 838, 935, silver)
            block(l, r, 4, 8, 868, 871, silver)
            continue
        center = (218 if i == 0 else 227) if k == 0 else 186
        radius = 56 if k == 0 else 48
        for u, v in ((l, center-radius), (center+radius, r)):
            block(u, v, 3, 8, 934, G, stone)
            block(u, v, 3.6, 8, 838, 845, stone)
            block(u, v, 4, 8, 868, 871, silver)
            for x in np.linspace(u, v, 4)[1:-1]:
                block(x-1.4, x+1.4, 4.4, 7.5, 841, 935, silver)
        panel('door' if k == 0 else 'service', center-radius, center+radius, 844, G, 5, 8)
        for x in (-radius+2, 0, radius-2):
            block(center+x-2, center+x+2, 2.6, 5.5, 841 if x or k == 2 else 877, G, silver if k == 0 else metal)
        if k == 0:
            block(center-radius, center+radius, 2.4, 6, 869, 879, silver)
            for x in (center-26, center+26): block(x-1.5, x+1.5, 3, 6, 878, G, silver)
        for x in (center-5, center+5):
            y = 904 if k == 0 else 886
            block(x-1.2, x+1.2, .4, 2, y, y+19, silver)
            for j in (y+1, y+17): block(x-1, x+1, 1.9, 5.3, j, j+1.5, steel)

        if k == 2:
            def fan(q, n):
                if n.z < .9: return metal(q, n)
                return [atlas.uv('fan', u, v) for u, v in ((1, 36), (36, 36), (36, 1), (1, 1))]
            block(24, 348, 17, 21, 242, 249.4, metal)
            for u in (31, 161, 341): block(u-5, u+5, 13, 25, 239, 250, metal)
            for u in np.linspace(30, 342, 10):
                block(u-12, u+12, 31, 58, 234, 250, fan)
                block(u-2, u+2, 20, 32, 243, 247, metal)
        else:
            u, v = (45, 230) if i == 0 else (210, 395)
            for d in (13, 20): block(u, v, d, d+4, 245, 250, metal)
            m.tube([point((u+v)/2, 22, 249), point((u+v)/2, 22, 231)], 3*S, 8, metal)

    def hatch(q, n):
        if n.z < .9: return metal(q, n)
        return [atlas.uv('lid', x, y) for x, y in ((1, 78), (67, 78), (67, 1), (1, 1))]
    m.box(p(-20, 65, 250), p(20, 111, 243), hatch)
    # Split at the centre line so the inner angle stays traversable.
    for index, ids in enumerate(((0, 1, 2, 3), (3, 4, 5, 0)), 1):
        hull = Mesh(lambda q, n: [(0, 0)]*len(q))
        hull.loft([[ring(y, 2)[i] for i in ids] for y in (G, 224)])
        hull.build(f'Solid{index}-convcolonly', mat, root)
    m.build('Body', mat, root)
    return SimpleNamespace(m=m, s=Z, save=lambda: save('OfficeWing', 'office_wing'))


if __name__ == '__main__':
    office_wing().save()
