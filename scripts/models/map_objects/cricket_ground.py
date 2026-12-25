"""Cricket outfield in metres. The pitch runs east to west, centred on the origin."""
from math import cos, sin, pi, sqrt, atan2, tau
from pathlib import Path
import sys

import numpy as np
from mathutils import Matrix
from mathutils.geometry import delaunay_2d_cdt

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from kit import Atlas, Mesh, V, material, picture, pivot, save, start


RADIUS = 87
BOUNDARY = 75
# Stripe edges in the overhead drawing, in metres from the wicket line.
STRIPES = [(x-512)*180/1024 for x in (0, 83, 166, 248, 331, 409, 481, 546, 618, 696, 778, 859, 943, 1024)]


def cricket_ground():
    start()
    field = picture('buildings/stadium_field.webp')
    pitch = picture('buildings/cricket_pitch.webp')
    crops, masks = {}, {}

    def crop(key, rgb, weight=1):
        h, w = rgb.shape[:2]
        crops[key] = (rgb, 0, 0, w, h, weight)
        masks[key] = np.ones((h, w), bool)

    # Use the close grass for detail, with the mowing colours from the overhead.
    # Blend the joins between the unmarked strips at either end of the wicket.
    turf = np.vstack((pitch[14:138, 38:518], pitch[367:491, 536:1016],
                      pitch[14:138, 992:1472], pitch[369:493, 66:546])).copy()
    for j in (0, 124, 248, 372):
        a = np.arange(-10, 10)+j
        fade = np.linspace(0, 1, 20)[:, None, None]
        turf[a] = turf[a-10]*(1-fade)+turf[a+10]*fade
    # Cross-fade the repeat at the ends of a mowing run.
    fade = np.linspace(0, 1, 24)[:, None, None]
    turf[:24] = turf[-24:]*(1-fade)+turf[:24]*fade
    turf = turf[:-24]
    detail = turf-turf.mean((0, 1))
    # Emphasise the small cut blades that survive the phone atlas downsample.
    detail += .65*(detail-sum(np.roll(detail, d, axis) for d in (-1, 1) for axis in (0, 1))/4)
    edge = (detail[2]+detail[-3])/2
    for i in range(8):
        for j in (i, -1-i): detail[j] = edge+(detail[j]-edge)*max(0, i-2)/6
    for key, x in [('light', 194), ('dark', 275)]:
        crop(key, np.clip(field[205:260, x:x+35].mean((0, 1))+detail, 0, 1))
    square = field[452:494, 447:575].mean((0, 1))
    crop('square', square+detail[:111], .95)
    # Keep the soil and crease pixels intact while matching the grass margin
    # to the paler strip that continues on either side of the pitch.
    grass = np.clip((pitch[:, :, 1]-pitch[:, :, 0])/.11, 0, 1)
    pitch += grass[:, :, None]*(square-turf.mean((0, 1)))
    crop('pitch', np.clip(pitch, 0, 1), .656)
    chalk = pitch[180:183, 205:249].mean((0, 1))
    crop('chalk', np.clip(chalk+detail[:14, :180]*.3, 0, 1))
    crop('rope', np.clip(chalk+detail[:13]*.72, 0, 1))
    atlas = Atlas(crops, 1024, masks=masks)
    mat = material('CricketGround', atlas, metal=0)
    root = pivot('CricketGround', (0, 0, 0))
    m = Mesh(None)
    m.edge = 0

    # The circle, mowing tiles, chalk dashes and pitch all share one plane.
    # Constrain the triangulation at every paint change, including dash ends.
    points, edges, faces = [], [], []

    def vertex(x, y):
        points.append(V((x, y)))
        return len(points)-1

    def polygon(coords):
        faces.append([vertex(x, y) for x, y in coords])

    angles = set()
    rows = range(-77, 78, 14)
    for axis, cuts in enumerate((STRIPES[1:-1], rows)):
        for u in cuts:
            reach = sqrt(RADIUS**2-u**2)
            def xy(v):
                return (u, v) if axis == 0 else (v, u)
            for v in (-reach, reach):
                x, y = xy(v)
                angles.add(atan2(y, x) % tau)
            stop = (12, 15)[axis] if abs(u) < (15, 12)[axis] else 0
            for a, b in ([(-reach, -stop), (stop, reach)] if stop else [(-reach, reach)]):
                edges.append((vertex(*xy(a)), vertex(*xy(b))))
    # Keep grid crossings on the circular rim without doubling its segment count.
    required = sorted(angles)
    angles = required+[a for a in np.linspace(0, tau, 96, endpoint=False)
                       if all(abs(a-b) > .034 for b in required)]
    rim = [(RADIUS*cos(a), RADIUS*sin(a)) for a in sorted(angles)]
    polygon(rim)
    polygon([(-15, -12), (15, -12), (15, 12), (-15, 12)])
    pitch_corners = [(-15, -5), (15, -5), (15, 5), (-15, 5)]
    polygon(pitch_corners)

    # Two semicircles joined by straights, as in the overhead picture.
    def dash(a, b, normal_a, normal_b):
        faces.append([vertex(*(pos+normal*offset)) for pos, normal, offset in
                      ((a, normal_a, -.15), (a, normal_a, .15), (b, normal_b, .15), (b, normal_b, -.15))])

    for sign in (1, -1):
        for j in range(23):
            a = -pi/2+(j+.15)*pi/23
            b = a+.70*pi/23
            u, v = (sign*V((cos(t), sin(t))) for t in (a, b))
            center = V((sign*13.7, 0))
            dash(center+22.9*u, center+22.9*v, u, v)
        for j in range(9):
            u = V((0, sign))
            x = -13.7+(j+.15)*27.4/9
            dash(V((-sign*x, sign*22.9)), V((-sign*(x+2.13), sign*22.9)), u, u)

    verts, _, triangles, _, _, origins = delaunay_2d_cdt(points, edges, faces, 0, .0001)

    def pitch_uv(q, n):
        return [atlas.uv('pitch', (p.x+15)*51.2, (5-p.y)*51.2) for p in q]

    m.face([(x, y, 0) for x, y in pitch_corners], pitch_uv)
    for tri, ids in zip(triangles, origins):
        if 0 not in ids or 2 in ids: continue
        q = [verts[i].to_3d() for i in tri]
        c = sum(q, V())/3
        if any(i >= 3 for i in ids):
            u = max((a-q[i-1] for i, a in enumerate(q)), key=lambda e: e.length).normalized()
            v = V((-u.y, u.x, 0))
            uv = [atlas.uv('chalk', 90+35*(a-c).dot(u), 7+16*(a-c).dot(v)) for a in q]
        elif 1 in ids:
            uv = [atlas.uv('square', (a.x+15)*16, (abs(a.y)-5)*111/7) for a in q]
        else:
            j = np.searchsorted(STRIPES, c.x)-1
            left, right = STRIPES[j:j+2]
            low = 14*((c.y+7)//14)-7
            uv = [atlas.uv('dark' if j % 2 else 'light', 2+476*(a.x-left)/(right-left),
                           470-468*(a.y-low)/14) for a in q]
        m.face(q, lambda pts, n: uv)

    def skirt(q, n):
        length = (q[1]-q[0]).length
        return [atlas.uv('dark', u, v) for u, v in ((2, 26), (2+35*length, 26), (2+35*length, 5), (2, 5))]

    lower = [(x, y, -.6) for x, y in rim]
    m.loft([lower, [(x, y, 0) for x, y in rim]], skirt, caps=False)
    m.face(lower[::-1], lambda q, n: [atlas.uv('dark', 240+2.6*a.x, 236+2.6*a.y) for a in q])

    # A closed sweep, with one continuous strip of pale braided paint per span.
    def rope(q, n):
        return [atlas.uv('rope', u, v) for u, v in ((2, 2), (2, 11), (478, 11), (478, 2))]

    rings = []
    for a in np.linspace(0, tau, 104, endpoint=False):
        rings.append([((BOUNDARY+.105*cos(b))*cos(a), (BOUNDARY+.105*cos(b))*sin(a), .105-.105*sin(b))
                      for b in np.linspace(0, tau, 6, endpoint=False)+pi/2])
    m.loft(rings+[rings[0]], rope, caps=False)
    hull = Mesh(lambda q, n: [(0, 0)]*len(q))
    hull.loft([[(x, y, z) for x, y in rim] for z in (-.6, 0)])
    hull.build('Ground-convcolonly', mat, root)
    m.build('Body', mat, root, angle=70)
    # Stand clear of the land under it. At the same height the two show through each other from the air.
    for part in root.children_recursive:
        part.data.transform(Matrix.Translation((0, 0, .2)))
    assert m.tris <= 2500, m.tris
    save('CricketGround', 'cricket_ground')


if __name__ == '__main__':
    cricket_ground()
