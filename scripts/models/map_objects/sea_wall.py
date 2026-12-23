"""Six-metre promenade arcade. Each cut bisects a post so two copies make one pier."""
from pathlib import Path
from math import pi, cos, sin
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from kit import Atlas, Mesh, V, material, picture, pivot, save, spread, start

W, D = 1248, 110
S, Z = 6/W, 1.2/248


def sea_wall():
    start()
    front, back, top = [picture('buildings/sea_wall'+s+'.webp') for s in ('', '_back', '_top')]
    crops, masks = {}, {}

    def crop(key, rgb, scale=1):
        h, w = rgb.shape[:2]
        crops[key] = (rgb, 0, 0, w, h, scale)
        masks[key] = np.ones((h, w), bool)

    # Pad the eight openings with their surrounding stone before packing.
    for key, source in [('front', front), ('back', back)]:
        wall = source[421:635, 46:1294].copy()
        stone = wall[:, :, 0]-wall[:, :, 2] > .09
        crop(key, spread(wall, 55, stone), .805)
    crop('post', front[389:635, 1374:1480], 1.45)
    crop('cap', top[479:543, 211:1327], .88)
    crop('square', top[462:561, 150:199], 1.5)
    crop('return', front[454:594, 1384:1468], 1.5)
    crop('ledge', front[611:633, 123:1201], .88)
    atlas = Atlas(crops, 1024, masks=masks)
    mat = material('SeaWall', atlas, metal=0)
    root = pivot('SeaWall', (0, 0, 0))
    m = Mesh(None)
    m.edge = 0

    def p(x, d, y):
        return V(((x-W/2)*S, d*S, (636-y)*Z))

    def reveal(q, n):
        # Unwrap each arch return at the same density, including the keystone.
        u = V((0, 1, 0))
        v = n.cross(u)
        t = [a.dot(v)/S for a in q]
        scale = min(1, 80/max(.01, max(t)-min(t)))
        return [atlas.uv('return', 2+(val-min(t))*scale, 5+a.y/S*scale) for a, val in zip(q, t)]

    def stone(q, n):
        if abs(n.y) > .9:
            key = 'front' if n.y < 0 else 'back'
            return [atlas.uv(key, W/2+(a.x if n.y < 0 else -a.x)/S, 215-a.z/Z) for a in q]
        if abs(n.z) > .99 and max(a.x for a in q)-min(a.x for a in q) > 1:
            key = 'cap' if n.z > 0 else 'ledge'
            h, w = atlas.solid[key].shape
            return [atlas.uv(key, (a.x/S+W/2-46)*w/(W-92), (D-20-a.y/S)*h/70) for a in q]
        if abs(n.z) > .1 and max(a.x for a in q)-min(a.x for a in q) > 1:
            v = n.cross(V((1, 0, 0)))
            t = [a.dot(v)/S for a in q]
            return [atlas.uv('ledge', 539+.9*a.x/S, 2+val-min(t)) for a, val in zip(q, t)]
        return reveal(q, n)

    # One continuous crown with the arch intrados cut into its lower edge.
    outline = [(44, 447), (44, 595)]
    for x in np.linspace(135, W-135, 8):
        outline.append((x-48, 595))
        outline.extend((x-48*cos(i*pi/10), 516-39*sin(i*pi/10)) for i in range(11))
        outline.append((x+48, 595))
    outline += [(W-44, 595), (W-44, 447)]
    m.loft([[p(x, d, y) for x, y in outline] for d in (29, 81)], stone)

    def rail(profile):
        m.loft([[p(x, d, y) for x, d in ((44, inset), (W-44, inset),
                 (W-44, D-inset), (44, D-inset))] for y, inset in profile], stone)

    rail(((454, 26), (448, 26), (447, 20), (424, 20), (421, 23)))
    rail(((636, 22), (633, 20), (609, 20), (606, 26), (594.5, 26)))

    # The end grain and both outer elevations are sampled from the full end
    # elevation. Its centre pixel is shared across the join at each cut.
    def post(q, n):
        if abs(n.z) > .55:
            return [atlas.uv('square', 1.5+abs(abs(a.x/S)-W/2)*.81, 2+(D-a.y/S)*.86) for a in q]
        if abs(n.x) > .9:
            return [atlas.uv('post', 53+(a.y/S-D/2)*.92, 247-a.z/Z) for a in q]
        return [atlas.uv('post', 53+(a.x/S-np.sign(a.x)*W/2)*.91*(-n.y), 247-a.z/Z) for a in q]

    profile = ((636, 55), (613, 55), (610, 49), (602, 49), (600, 46),
               (429, 46), (418, 49), (415, 55), (402, 55), (400, 46),
               (392, 46), (388, 41))
    for end, sign in ((0, 1), (W, -1)):
        m.loft([[p(end+sign*u, D/2+v, y) for u, v in ((0, -r), (r, -r), (r, r), (0, r))]
                for y, r in profile], post)
    hull = Mesh(lambda q, n: [(0, 0)]*len(q))
    hull.box(p(0, 20, 636), p(W, D-20, 421))
    hull.build('Solid-convcolonly', mat, root)
    m.build('Body', mat, root, angle=30)
    assert m.tris <= 700, m.tris
    save('SeaWall', 'sea_wall')


if __name__ == '__main__':
    sea_wall()
