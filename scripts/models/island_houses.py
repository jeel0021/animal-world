"""Buildings of the island. blender -b --factory-startup --python-exit-code 1 -P scripts/models/island_houses.py -- <picture name> [...]
Each is measured from concept/buildings/<name>.webp by hull.py. Metres are its height from the ground to the highest point."""
import sys
from mathutils.bvhtree import BVHTree
from pathlib import Path
sys.path.insert(0, str(Path.cwd()/'scripts/models'))
from hull import *

def step_tower():
    return Hull('StepTower', 'step_tower', 'step_tower', 27).bands()

def tower_glass():
    h = Hull('TowerGlass', 'tower_glass', 'tower_glass', 66, wall=995)
    h.bands(y0=36, y1=921)
    h.box(251, 743, 917, h.g, 0, 275, h.flat, h.front, h.side, h.back)
    h.solid(251, 743, 917, 0, 275)
    for x in (286, 708): h.box(x-33, x+33, 24, 38, 0, 275, h.flat, h.front)
    return h

def shaft(h, x, d, profile, count, side_x, side_radius, front_angle=math.pi/4):
    # Only the front sector sees the entry or ladder. Wrap the blank side
    # elevation around the other sectors, with the same courses at each height.
    def paint(q, n):
        if abs(n.z) > .8: return h.flat(q, n)
        if n.y < -math.cos(front_angle) or all(h.g-p.z/h.s <= 133 for p in q): return h.front(q)
        angle = math.atan2(n.y, n.x)
        return [h.A.uv('side', side_x+side_radius*math.sin(math.atan2(p.y/h.s-d,
                p.x/h.s+h.cx-x)-angle), h.g-p.z/h.s) for p in q]
    h.m.loft([[h.at(x+r*math.sin(t), y, d-r*math.cos(t))
               for t in (i*math.tau/count for i in range(count))] for y, r in profile], paint)

def lighthouse():
    h = Hull('Lighthouse', 'lighthouse', 'lighthouse', 25, wall=937)
    shaft(h, 464, 131, [(990, 155), (912, 145), (905, 135), (322, 92),
        (291, 111), (284, 123), (269, 123), (266, 78), (215, 78),
        (211, 66), (133, 66), (128, 76), (100, 54), (76, 14), (55, 12), (12, 2)],
        14, 1009, 84)
    h.solid(354, 574, 291, 20, 242)
    h.solid(398, 530, 100, 65, 197, 291)
    return h

def chimney():
    h = Hull('Chimney', 'chimney', 'chimney', 44, wall=925)
    def base(q, n):
        if abs(n.z) > .9: return h.flat(q, n)
        return [h.A.uv('side', 1078+(p.y/h.s if abs(n.x) > .5 else p.x/h.s+107)*.21,
                       h.g-p.z/h.s) for p in q]
    h.box(388, 601, 840, h.g, 0, 205, base, h.front)
    shaft(h, 495, 102, [(845, 104), (819, 104), (816, 92), (535, 80),
        (530, 95), (499, 95), (495, 77), (293, 71), (287, 85), (253, 85),
        (249, 65), (72, 61), (67, 72), (34, 72), (26, 7)], 14, 1025, 74)
    h.solid(388, 601, 840, 0, 205)
    h.solid(425, 565, 34, 32, 172, 840)
    return h

def storage_tank():
    h = Hull('StorageTank', 'storage_tank', 'storage_tank', 11, wall=842)
    # Both elevations include the same stair. The far half uses clean steel
    # below its upper landing and above the bottom flight.
    def paint(q, n):
        if abs(n.z) > .7: return h.flat(q, n)
        def uv(p):
            y = h.g-p.z/h.s
            angle = math.atan2(p.x/h.s+h.cx-409, 296-p.y/h.s)
            if n.y < 0:
                return h.A.uv('front', 408+angle*189, max(172, y))
            local = math.sin(angle-math.atan2(n.x, -n.y))
            if upper: return h.A.uv('front', 342+local*286, max(172, y))
            return h.A.uv('side', 1120+local*286, y)
        upper = sum(h.g-p.z/h.s for p in q)/len(q) < 393
        return [uv(p) for p in q]
    h.m.loft([[h.at(409+r*math.sin(t), y, 296-r*math.cos(t))
               for t in (i*math.tau/20 for i in range(20))]
              for y, r in [(880, 310), (844, 310), (842, 299), (393, 299), (174, 299), (157, 290)]], paint)
    h.solid(154, 666, 160, 39, 552)
    return h

def control_tower():
    h = Hull('ControlTower', 'control_tower', 'control_tower', 30, wall=968)
    h.bands(y0=104, y1=835, eps=6)
    cement = h.swatch(1105, 510, 1142, 575, 'side')
    iron = h.swatch(384, 115, 605, 130)
    def base(q, n):
        return [h.A.uv('side', 976+(.91*p.y/h.s if abs(n.x) > .5 else .60*(p.x/h.s+188)),
                       min(998, max(840, h.g-p.z/h.s))) for p in q]
    def entrance(q, n):
        return [h.A.uv('front', min(681, max(316, h.cx+p.x/h.s)),
                       min(998, max(839, h.g-p.z/h.s))) for p in q]
    h.box(311, 686, 834, h.g, 0, 248, cement, entrance, base, base)
    h.solid(311, 686, 834, 0, 248)
    h.box(422, 573, 851, 869, -43, 0, iron, h.front)
    for x in (366, 632):
        h.box(x-5, x+5, 81, 105, 117, 127, iron, h.front)
    for x in (462, 538):
        h.timber((x, 41, 117), (x, 108, 117), 4, cement)
    h.timber((500, 6, 117), (500, 108, 117), 6, iron)
    for row in (38, 61): h.timber((490, row, 117), (510, row, 117), 4, iron)
    return h

def tower_flats():
    h = Hull('TowerFlats', 'tower_flats', 'tower_flats', 39, wall=1087)
    cement = h.swatch(1171, 204, 1233, 245, 'side')
    h.box(290, 868, 31, h.g, 0, 181, cement, h.front, h.side, h.back)
    h.solid(290, 868, 31, 0, 181)
    for y in (47, 122, 196, 270, 344, 439, 515, 589, 663, 757, 831, 906):
        for a, b in ((313, 519), (638, 845)):
            h.box(a, b, y, y+18, -58, 0, cement, h.front, h.side)
    for y in (30, 430, 667, 905):
        h.box(285, 874, y, y+17, -62, 188, cement,
              lambda q, n: [h.A.uv('front', h.cx+p.x/h.s, max(36, h.g-p.z/h.s)) for p in q], h.side)
    return h

def tower_round():
    h = Hull('TowerRound', 'tower_round', 'tower_round', 54, wall=981)
    roof = h.swatch(1085, 553, 1170, 601, 'side')
    def paint(q, n):
        if abs(n.z) > .8: return roof(q, n)
        if n.y < -.68: return h.front(q)
        def side(p):
            u = (p.x/h.s+254)/508 if n.y > .68 else p.y/h.s/310
            return h.A.uv('side', 997+285*u, max(39, min(997, h.g-p.z/h.s)))
        return [side(p) for p in q]
    def level(top, foot, lip):
        radius = 84+lip
        outline = [(233-lip, -lip)]+[(657+radius*math.sin(t), 84-radius*math.cos(t))
                   for t in (i*math.pi/8 for i in range(5))]+[(741+lip, 310+lip), (233-lip, 310+lip)]
        h.m.loft([[h.at(x, y, d) for x, d in outline] for y in (foot, top)], paint, flat=True)
    level(28, h.g, 0)
    for y in (28, 211, 379, 550, 718, 889): level(y, y+16, 11)
    h.solid(233, 657, 28, 0, 310)
    h.solid(657, 741, 28, 42, 310)
    return h

def warehouse():
    h = Hull('Warehouse', 'warehouse', 'warehouse', 9, wall=1068)
    h.box(48, 995, 339, h.g, 0, 418, h.flat, h.front, h.side, h.back)
    h.box(38, 1006, 290, 344, -12, 430, h.flat, h.front, h.side, h.front)
    h.solid(48, 995, 339, 0, 418)
    return h

def dam():
    h = Hull('Dam', 'dam', 'dam', 22, wall=1200)
    concrete = h.swatch(1270, 529, 1451, 614, 'side')
    steel = h.swatch(444, 440, 500, 475)
    rail = h.swatch(435, 221, 466, 239)
    for a, b in ((79, 296), (738, 944)):
        h.section(a, b, [(44, 305), (265, 305), (265, h.g), (-132, h.g),
                         (-132, 893), (44, 501)], concrete, concrete)
        h.solid(a, b, 305, 44, 265)
        h.solid(a, b, 706, -55, 44)
        h.box(a, b, 94, 291, 57, 261, concrete, h.front, h.side, h.front)
        h.box(a-6, b+6, 86, 103, 49, 271, concrete, h.front, h.side, h.front)
        h.solid(a, b, 86, 57, 261, 291)
    for a, b in ((79, 218), (217, 295), (738, 811), (811, 944)):
        h.push([(a, 309), (b, 309), (b, h.g), (a, h.g)], 41, 45,
               back='front', sides=concrete)
    for a, b in ((169, 289), (746, 863)):
        h.section(a, b, [(0, 307), (50, 307), (50, h.g), (-132, h.g),
                         (-132, 892), (0, 461)], concrete, concrete)
    h.box(51, 973, 290, 310, -13, 272, concrete, h.front, h.side, h.front)
    h.solid(51, 973, 290, -13, 272, 310)
    h.box(296, 738, 409, 671, 7, 50, steel, h.front, None, h.front)
    h.solid(296, 738, 409, 7, 50, 671)
    h.push([(295, 671), (739, 671), (739, h.g), (295, h.g)], 43, 265,
           back='front', sides=concrete)
    h.solid(295, 739, 671, 43, 265)
    for x in (338, 697):
        h.box(x-11, x+11, 289, 640, -3, 9, steel, h.front)
    h.box(429, 627, 210, 291, 45, 113, steel, h.front)
    for x in range(61, 966, 62): h.timber((x, 239, -3), (x, 291, -3), 4, rail)
    for y in (240, 264, 275): h.timber((59, y, -3), (965, y, -3), 4, rail)
    return h

def terminal():
    h = Hull('Terminal', 'terminal', 'terminal', 14.5, wall=1078)
    roof = h.patch(1060, 258, 1500, 337, 'side')
    edge = h.edge_top(26, 999, 2)
    # Keep boundary vertices inside the fascia. Each bay has a vertical UV seam.
    for (a, y), (b, z) in zip(edge, edge[1:]):
        h.push([(a, y+2), (b, z+2), (b, z+55), (a, y+55)],
               -28, 432, back='front', top=roof, under=roof, sides=roof)
    xs, ys = zip(*edge)
    bays = [65]+[x for x in xs if 65 < x < 971]+[971]
    for a, b in zip(bays, bays[1:]):
        y, z = np.interp([a, b], xs, ys)+54
        h.push([(a, y), (b, z), (b, h.g), (a, h.g)], 0, 422, back='front')
    h.solid(65, 971, 306, 0, 422)
    return h

def hangar():
    h = Hull('Hangar', 'hangar', 'hangar', 13, wall=852)
    sheet = h.swatch(887, 539, 1048, 645, 'side')
    iron = h.swatch(173, 442, 653, 474)
    for a, b in ((34, 153), (678, 790)):
        h.box(a, b, 475, h.g, 0, 655, iron, h.front, h.side, h.back)
        h.solid(a, b, 475, 0, 655)
    h.box(153, 678, 488, h.g, 646, 655, sheet, sheet, None, h.back)
    h.solid(153, 678, 488, 646, 655)
    top = h.edge_top(27, 796, 3)
    for (a, y), (b, z) in zip(top, top[1:]):
        h.push([(a, y+2), (b, z+2), (b, 489), (a, 489)], 0, 655,
               back='front', sides=iron, under=iron, top=sheet)
    h.solid(34, 790, 348, 0, 655, 488)
    return h

def factory():
    h = Hull('Factory', 'factory', 'factory', 11, wall=880)
    h.box(33, 827, 438, h.g, 0, 629, h.flat, h.front, h.side, h.back)
    roof = h.patch(904, 478, 1070, 620, 'side')
    for a, b, peak in [(27, 238, 233), (238, 431, 427), (431, 625, 621), (625, 826, 816)]:
        h.push([(a, 428), (peak, 334), (b, 440), (a, 440)], 0, 629,
               back='front', top=roof, sides=h.side)
    h.solid(33, 827, 438, 0, 629)
    return h

def blue_shed():
    h = Hull('BlueShed', 'blue_shed', 'blue_shed', 7.5, wall=1080)
    blue = h.patch(48, 338, 1010, 384)
    steel = h.patch(64, 416, 84, 650)
    h.box(42, 1015, 331, 391, -14, 414, blue, h.front, h.side, h.front)
    for d in (14, 387):
        h.box(62, 1000, 391, 411, d-12, d+12, steel, h.front)
        for x in (74, 388, 675, 990):
            h.box(x-12, x+12, 391, 665, d-12, d+12, steel, h.front, h.side, h.front)
            h.box(x-25, x+25, 665, h.g, d-25, d+25, h.patch(56, 668, 107, 689))
            h.solid(x-13, x+13, 391, d-13, d+13)
            for sign in (-1, 1):
                if 60 < x+sign*50 < 1000:
                    h.timber((x, 459, d), (x+sign*56, 403, d), 10, steel)
    return h

def ladder(h, left, right, top, foot, start, end, width, count, wood):
    for x in (left, right):
        h.timber((x, top, start), (x, foot, end), width, wood)
    for i in range(count):
        t = (i+.7)/count
        y, d = top+(foot-top)*t, start+(end-start)*t
        h.timber((left, y, d), (right, y, d), width*.7, wood)

def wall(h, a, b, top, foot, depth, posts, paint, side=None):
    # Split the front where a post obscures it. Continue the nearby wall behind it.
    h.box(a, b, top, foot, 0, depth, paint, paint, side or h.side, h.back)
    last = a
    for l, r in posts+[(b, b)]:
        if l > last: h.cover(last, l, top, foot, h.front, -.4)
        last = r
    h.solid(a, b, top, 0, depth, foot)

def steps(h, a, b, top, d, run, count):
    for i in range(count):
        y = top+(h.g-top)*i/count
        h.box(a, b, y, h.g, d-run*(i+1)/count, d-run*i/count, h.flat, h.front)
        h.solid(a, b, y, d-run*(i+1)/count, d-run*i/count)

def porch(h, xs, width, top, foot, d, paint, rails=None):
    for x in xs:
        h.box(x-width, x+width, top, foot, d-width, d+width, paint, h.front, None, h.front)
        h.solid(x-width, x+width, top, d-width, d+width, foot)
    if rails:
        for a, b in zip(xs, xs[1:]):
            h.box(a+width, b-width, rails, foot, d-8, d+8, paint, h.front, None, h.front)

def put(h, pts, paint, out):
    """Group 2. One face from (px, py, d) points, turned so that it looks towards out = (x, y, z)."""
    q = [h.at(*p) for p in pts]
    n = sum(((q[i]-q[0]).cross(q[i+1]-q[0]) for i in range(1, len(q)-1)), V())
    h.m.face(q if n.dot(V(out)) > 0 else q[::-1], paint, True)

def moved(h, dx=0, dy=0, view='front'):
    """Group 2. The paint of a neighbouring spot of the picture, to continue a wall behind a thing that stands in front of it."""
    def paint(q, n=None):
        o = V((dx*h.s, 0, -dy*h.s)) if view == 'front' else V((0, dx*h.s, -dy*h.s))
        return (h.front if view == 'front' else h.side)([p+o for p in q])
    return paint

def facade(h, view, a, b, top, foot, at, patches=(), out=None):
    """Group 2. A wall cut into a grid, so that single cells wear clean paint from beside. patches: (left, right, top, foot, dx, dy) in the
    pixels of the view. view: front at depth at, or side at column at, where a and b are depths."""
    xs = sorted({a, b, *(min(max(v, a), b) for p in patches for v in p[:2])}); ys = sorted({top, foot, *(min(max(v, top), foot) for p in patches for v in p[2:4])})
    for y, z in zip(ys, ys[1:]):
        row = []   # neighbours with the same paint stay one face
        for l, r in zip(xs, xs[1:]):
            use = next((p for p in reversed(patches) if p[0] < (l+r)/2 < p[1] and p[2] < (y+z)/2 < p[3]), None)
            if row and row[-1][2] is use: row[-1][1] = r
            else: row.append([l, r, use])
        for l, r, p in row:
            use = moved(h, view=view) if p is None else moved(h, p[4], p[5], view) if len(p) == 6 else p[4]
            if view == 'front': put(h, [(l, z, at), (r, z, at), (r, y, at), (l, y, at)], use, out or (0, -1, 0))
            else: put(h, [(at, z, l), (at, z, r), (at, y, r), (at, y, l)], use, out or (at-h.cx, 0, 0))

def rear(h, a, b, top, foot, d, count, l, r):
    """Group 2. Back wall in pieces of natural width. Each wears the side view between depths l and r, every second one mirrored. With a back picture it wears that instead."""
    if h.far: return put(h, [(a, foot, d), (b, foot, d), (b, top, d), (a, top, d)], h.back, (0, 1, 0))
    for i in range(count):
        x, z = a+(b-a)*i/count, a+(b-a)*(i+1)/count
        def paint(q, n=None):
            f = lambda p: ((h.cx+p.x/h.s)-x)/(z-x)
            return h.A.face('side', [(h.w+l+(r-l)*(f(p) if i % 2 else 1-f(p)), h.g-p.z/h.s) for p in q])
        put(h, [(x, foot, d), (z, foot, d), (z, top, d), (x, top, d)], paint, (0, 1, 0))

def tiled(h, corners, nx, ny, paint, out):
    """Group 2. A wide face in nx by ny pieces that each wear the whole sample, so the paint stays at its natural size."""
    a, b, c, d = (V(p) for p in corners); at = lambda u, v: a.lerp(b, u).lerp(d.lerp(c, u), v)
    for i in range(nx):
        for j in range(ny): put(h, [at(i/nx, j/ny), at((i+1)/nx, j/ny), at((i+1)/nx, (j+1)/ny), at(i/nx, (j+1)/ny)], paint, out)

def column(h, x, d, profile, sides=4, sample=None, view='front', caps=True, dy=0):
    """Group 2. Standing post that wears its own picture all round. profile: (row, half width) from the top down. sample: its column in the view. A square post shows it on each side, a round one from the front and mirrored at the back. dy: rows between its place in the picture and in the model."""
    c = x if sample is None else sample
    def paint(q, n):
        if abs(n.z) > .85:
            y = min(max(h.g-q[0].z/h.s, profile[0][0]), profile[-1][0]); r = max(w for _, w in profile); v = y+r+2 if n.z > 0 else y-r-2
            return [h.A.uv(view, c+p.x/h.s+h.cx-x, v+p.y/h.s-d) for p in q]
        if sides > 4:
            def across(p):
                a, b = p.x/h.s+h.cx-x, d-p.y/h.s; w = math.atan2(a, abs(b))
                return c+math.hypot(a, b)*(.45*math.sin(w)+.45*w/(math.pi/2))
            return h.A.face(view, [(across(p), h.g-p.z/h.s+dy) for p in q])
        off = (lambda p: p.x/h.s+h.cx-x) if abs(n.y) >= abs(n.x) else (lambda p: p.y/h.s-d)
        return h.A.face(view, [(c+off(p), h.g-p.z/h.s+dy) for p in q])
    k, turn = (math.sqrt(2), math.pi/4) if sides == 4 else (1, 0)
    h.m.loft([[h.at(x+r*k*math.cos(t), y, d+r*k*math.sin(t)) for t in (turn+math.tau*i/sides for i in range(sides))] for y, r in reversed(profile)], paint, caps, flat=sides == 4)

def slab(h, outline, thick, top, edge, under=None):
    """Group 2. A roof sheet: its upper outline as (px, py, d) points, its thickness in rows, and the paints."""
    low = [(x, y+thick, d) for x, y, d in outline]; mid = sum((h.at(*p) for p in outline), V())/len(outline)
    put(h, outline, top, (0, 0, 1))
    if under: put(h, low, under, (0, 0, -1))
    if edge:
        for i in range(len(outline)):
            q = [outline[i-1], outline[i], low[i], low[i-1]]; c = sum((h.at(*p) for p in q), V())/4; e = h.at(*q[1])-h.at(*q[0]); o = V((e.y, -e.x, 0))
            put(h, q, edge, o if o.dot(c-mid) > 0 else -o)

def above(h, row, view='front'):
    """Group 2. The picture, but never lower than row, so that the foot of a wall does not touch the background."""
    return lambda q, n=None: h.A.face(view, [((h.cx+p.x/h.s) if view == 'front' else h.w+p.y/h.s, min(row, h.g-p.z/h.s)) for p in q])

def aim(h, l, t, r, b, x0, x1, d0, d1):
    """Group 2. Roof paint: this box of the top sheet lies on this part of the footprint, seen from straight above. t belongs to the far depth d1, b to the near depth d0."""
    return lambda q, n=None: h.A.face('top', [(l+(h.cx+p.x/h.s-x0)/(x1-x0)*(r-l), b-(p.y/h.s-d0)/(d1-d0)*(b-t)) for p in q])

def courses(h, y0, y1, view='front'):
    """Group 2. Paint for a steep slope that front and side show well: rows y0 to y1 of the view, laid once down the face."""
    def paint(q, n):
        lo, hi = min(p.z for p in q), max(p.z for p in q)
        if hi-lo < .001: return h.overhead(q)   # the flat crown
        if view in ('back', 'left'):
            (l, t, r_, b), (x0, x1, d0, d1) = h.far[view == 'left'], h.far[2]; a, k = (d0, (r_-l)/(d1-d0)) if view == 'left' else (x0, (r_-l)/(x1-x0)); return h.A.face(view, [(r_-((p.y/h.s if view == 'left' else h.cx+p.x/h.s)-a)*k, b-(h.g-y1-(y0-y1)*(p.z-lo)/(hi-lo))*k) for p in q])
        across = (lambda p: h.cx+p.x/h.s) if view == 'front' else (lambda p: h.w+p.y/h.s)
        return h.A.face(view, [(across(p), y1+(y0-y1)*(p.z-lo)/(hi-lo)) for p in q])
    return paint

def plinth(h, x0, x1, top, foot, d0, d1, front, side, sample, nx, nd, inner=None, under=0):
    """Group 2. Base block. Its floor, its back and its ledges are laid in pieces of natural size. inner: footprint of the walls (x0, x1, d0, d1), where no floor is needed. under: boards of the underside, when it can be seen."""
    put(h, [(x0, foot, d0), (x1, foot, d0), (x1, top, d0), (x0, top, d0)], front, (0, -1, 0))
    for x, o in ((x0, -1), (x1, 1)): put(h, [(x, foot, d0), (x, foot, d1), (x, top, d1), (x, top, d0)], side, (o, 0, 0))
    tiled(h, [(x0, foot, d1), (x1, foot, d1), (x1, top, d1), (x0, top, d1)], nx, 1, sample, (0, 1, 0))
    tiled(h, [(x0, foot, d0), (x1, foot, d0), (x1, foot, d1), (x0, foot, d1)], nx if under else 1, under or 1, sample if under else h.dark, (0, 0, -1)); a, b, c, e = inner or (x0, x0, d1, d1); up = (0, 0, 1); q = lambda l, r, n, f: [(l, top, n), (r, top, n), (r, top, f), (l, top, f)]
    if c > d0: tiled(h, q(x0, x1, d0, c), nx, nd, sample, up)
    if inner:
        tiled(h, q(x0, x1, e, d1), nx, 1, sample, up)
        for l, r in ((x0, a), (b, x1)): tiled(h, q(l, r, c, e), 1, 2, sample, up)

def gable(h, ridge, near, far, thick, paints, under, rows, line, count=6, inset=0):
    """Group 2. Two roof slopes with a thick edge. ridge, near, far: (left, right, row, depth) of the upper face. paints from above: near slope, far slope, ridge tiles.
    under: sample for the boards below. rows: picture row of the tile ends at the eave. line: rows of the upper roof edge in the side view at the ridge, the near and the far eave."""
    for e, o, p, l in ((near, -1, paints[0], line[1]), (far, 1, paints[1], line[2])):
        def edge(q, n, e=e, l=l):
            k = lambda v: (v.y/h.s-ridge[3])/(e[3]-ridge[3])
            return h.A.face('side', [(h.w+v.y/h.s-inset*o*k(v), h.g-v.z/h.s+line[0]-ridge[2]+k(v)*(l-line[0]-e[2]+ridge[2])+2) for v in q])
        t = lambda a, i, y=0: (a[i], a[2]+y, a[3])
        put(h, [t(e, 0), t(e, 1), t(ridge, 1), t(ridge, 0)], p, (0, 0, 1))
        tiled(h, [t(e, 0, thick), t(e, 1, thick), t(ridge, 1, thick), t(ridge, 0, thick)], count, 1, under, (0, 0, -1))
        put(h, [t(e, 0), t(e, 1), t(e, 1, thick), t(e, 0, thick)], moved(h, 0, rows-e[2]-thick), (0, o, 0))
        for i, s in ((0, -1), (1, 1)): put(h, [t(ridge, i), t(e, i), t(e, i, thick), t(ridge, i, thick)], edge, (s, 0, 0))

def cap(h, a, b, y, d, radius, paint, sides=6):
    """Group 2. Round ridge tiles from column a to b."""
    h.m.tube([h.at(x, y, d) for x in (a, b)], radius*h.s, sides, lambda q, n: h.side(q) if abs(n.x) > .9 else paint(q) if n.z > .4 else h.front(q))

def slats(h, view, a, b, count, top, foot, at, out, wide=6, deep=5):
    """Group 2. Upright rail slats with a front and two sides, standing before something solid. at: their front plane, out: +1 or -1 along x for the side view."""
    for i in range(count):
        c = a+(b-a)*(i+.5)/count
        def paint(q, n, c=c):
            if view == 'front': return h.A.face('front', [(c+(p.x/h.s+h.cx-c if abs(n.y) > .5 else p.y/h.s-at-3), h.g-p.z/h.s) for p in q])
            return h.A.face('side', [(h.w+c+(p.y/h.s-c if abs(n.x) > .5 else p.x/h.s+h.cx-at-3*out), h.g-p.z/h.s) for p in q])
        l, r_ = c-wide/2, c+wide/2
        if view == 'front':
            put(h, [(l, foot, at), (r_, foot, at), (r_, top, at), (l, top, at)], paint, (0, -1, 0))
            for x, o in ((l, -1), (r_, 1)): put(h, [(x, foot, at), (x, foot, at+deep), (x, top, at+deep), (x, top, at)], paint, (o, 0, 0))
        else:
            put(h, [(at, foot, l), (at, foot, r_), (at, top, r_), (at, top, l)], paint, (out, 0, 0))
            for d, o in ((l, -1), (r_, 1)): put(h, [(at, foot, d), (at-out*deep, foot, d), (at-out*deep, top, d), (at, top, d)], paint, (0, o, 0))

def across(h, x, d, dy=0):
    """Group 2. Front wall that wears clean boards of the side view: column x shows depth d, rows stay or move by dy."""
    return lambda q, n=None: h.A.face('side', [(h.w+d+p.x/h.s+h.cx-x, h.g-p.z/h.s+dy) for p in q])

def cross(h, a, b, top, foot, thick, paint):
    """Group 2. Rail field between two posts: a, b as (column, depth). Hand rail, foot rail and crossed bars."""
    (x, d), (z, e) = a, b; t = thick/2
    for y in (top+t, foot-t): h.bar((x, y, d), (z, y, e), thick, paint)
    h.bar((x, top+thick, d), (z, foot-thick, e), thick*.7, paint); h.bar((x, foot-thick, d), (z, top+thick, e), thick*.7, paint)

def lake_house():
    h = Hull('LakeHouse', 'lake_house', 'lake_house', 7.4, wall=1140)
    wood, plank = h.swatch(87, 670, 112, 772), h.swatch(502, 627, 800, 643)
    gable(h, (31, 846, 214, 167), (31, 846, 346, -115), (31, 846, 334, 366), 14, (aim(h, 848, 734, 1459, 909, 31, 846, -115, 167), aim(h, 848, 547, 1455, 708, 31, 846, 167, 366)), plank, 341, (212, 362, 331), 4, inset=6)
    ridge = aim(h, 866, 707, 1438, 733, 43, 834, 155, 179)
    def clay(q, n):
        if abs(n.x) > .9: return h.side(q, n)
        if n.z > .4: return ridge(q)
        return h.A.face('front', [(124+(h.cx+p.x/h.s-43)*.79, h.g-p.z/h.s) for p in q])
    h.m.tube([h.at(x, 214, 167) for x in (43, 834)], 11*h.s, 6, clay)
    for x, sample in ((43, 112), (834, 767)):
        end = moved(h, sample-x)
        h.box(x-11, x+11, 207, 226, 156, 178, end, end, h.side)
        column(h, x, 167, [(190, 5), (199, 12), (209, 8)], 6, sample)
    for x in (54, 823):
        for y, d in ((353, -100), (343, 352)): h.bar((x, 236, 167), (x, y+6, d), 12, wood)
    for y, d in ((282, 56), (229, 167), (292, 273), (319, 318)): h.box(54, 823, y, y+20, d-7, d+7, wood)
    # Walls of painted boards. Behind posts, rails and baskets the boards of the side view go on.
    # Continue the boards behind the brackets from the neighbouring bay.
    def boards(q, n):
        return h.A.face('back', [(h.cx+p.x/h.s, h.g-p.z/h.s+230) for p in q])
    def corner(q, n):
        return h.A.face('front', [(141+(h.cx+p.x/h.s-104)*.47 if p.x < 0 else 717+(h.cx+p.x/h.s-724)*.47, h.g-p.z/h.s) for p in q])
    lower = lambda q, n: h.A.face('back', [(h.cx+p.x/h.s, 534+(h.g-p.z/h.s-518)*.81) for p in q])
    clean = [(104, 775, 305, 367, boards), (104, 151, 367, 412, corner), (724, 775, 367, 412, corner),
             (104, 168, 412, 518, across(h, 104, 20)), (104, 354, 518, 624, lower), (527, 775, 518, 624, lower), (700, 775, 490, 518, across(h, 700, 232))]
    facade(h, 'front', 104, 775, 305, 624, 0, clean)
    for x in (104, 775): put(h, [(x, 624, 0), (x, 624, 325), (x, 321, 325), (x, 228, 167), (x, 304, 0)], h.side, (x-439, 0, 0))
    rear(h, 104, 775, 321, 624, 325, 2, 14, 311)
    for a, b, y, z, o in ((167, 286, 385, 395, 6), (169, 291, 497, 511, 8), (594, 713, 385, 395, 6), (588, 712, 497, 511, 8), (349, 531, 376, 391, 7)): h.box(a, b, y, z, -o, 1, wood, h.front)
    for a, b, y, z in ((355, 371, 390, 624), (512, 526, 390, 624)): h.box(a, b, y, z, -5, 1, wood, h.front)
    for x, o in ((104, -1), (775, 1)):
        for c, d, y, z in ((102, 222, 386, 397), (97, 227, 503, 514)): h.box(*sorted((x, x+7*o)), y, z, c, d, wood, None, h.side)
    for a, b in ((183, 324), (552, 688)): h.box(a, b, 505, 517, 324, 333, wood, None, None, h.back); h.box(a+4, b-4, 387, 398, 324, 330, wood, None, None, h.back)
    # Deck on piles with braces both ways, each pile in its own paint.
    plinth(h, 66, 808, 622, 646, -117, 333, h.front, h.side, plank, 2, 5, (104, 775, 0, 325), 6)
    xs, ds = (100, 302, 579, 773), (-86, 105, 295)
    for x in xs:
        for d in ds: column(h, x, d, [(644, 17), (h.g, 17)], sample=x, caps=False); h.m.face([h.at(x+a, h.g, d+b) for a, b in ((-17, -17), (-17, 17), (17, 17), (17, -17))], h.dark, True)
        for d in (ds[0], ds[2]): h.solid(x-16, x+16, 647, d-16, d+16)
    for d in (ds[0], ds[2]):
        for x, o in ((100, 1), (302, -1), (302, 1), (579, -1), (579, 1), (773, -1)): h.bar((x+10*o, 706, d), (x+72*o, 642, d), 11, wood)
    for x in (100, 773):
        for d, o in ((-86, 1), (105, -1), (105, 1), (295, -1)): h.bar((x, 706, d+10*o), (x, 642, d+72*o), 11, wood)
    # Porch: posts with carved brackets, rails with crossed bars, the net and the baskets.
    h.box(58, 818, 346, 360, -76, -60, wood, h.front)
    for x, o in ((86, 1), (787, -1)):
        column(h, x, -68, [(350, 10), (404, 10), (406, 12), (414, 12), (416, 10), (622, 10)], sample=x); h.box(x-7, x+7, 362, 378, -68, 2, wood)
        a = [(x+o*p, y) for p, y in ((8, 358), (54, 358), (44, 372), (28, 382), (24, 398), (8, 406))]; h.push(a, -71, -65, back='front', sides=wood, top=wood, under=wood)
        h.section(x-3, x+3, [(-60, 376), (-24, 376), (-33, 388), (-44, 398), (-50, 414), (-60, 420)], wood, wood)
    for x in (82, 338, 548, 657, 792):
        for d in ((-98, 4) if x in (82, 792) else (-98,)): column(h, x, d, [(527, 11), (538, 9), (622, 9)], sample=x)
    for a, b in ((82, 210), (210, 338), (548, 657), (657, 792)): cross(h, (a, -98), (b, -98), 541, 613, 10, wood)
    h.bar((722, 545, -98), (722, 620, -98), 9, wood)
    for x in (82, 792): cross(h, (x, -98), (x, 4), 541, 613, 10, wood)
    # The net is open between cords. The top turns over the handrail and
    # the bottom gathers around two cork floats in front of the deck edge.
    twine, rope = h.dot(214, 563), h.dot(154, 546)
    def knot(i, j):
        u, v = i/6, j/4
        sag = 4*u*(1-u)
        return h.at(228+(u-.5)*(103-17*v)+3*math.sin(i*3+v*4)*v, 538+v*(53+41*sag)+2*v*math.sin(i*4), -107-17*v-5*sag*v)
    def cord(path, r=1.15, paint=twine):
        h.m.tube(path, r*h.s, 3, paint, caps=False)
    for sign in (-1, 1):
        for k in range(-4, 11):
            points = [knot(k+sign*j, j) for j in range(5) if 0 <= k+sign*j <= 6]
            if len(points) > 1: cord(points)
    for j in (0, 4): cord([knot(i, j) for i in range(7)], 1.8, rope)
    for i in range(7):
        x = 228+(i-3)*103/6
        path = [h.at(x, 551, -90), h.at(x, 538, -92), knot(i, 0)]
        if i in (0, 6): path.extend(knot(i, j) for j in range(1, 5))
        cord(path, 1.6, rope)
    # A second loose line curves down from the ties across the mesh.
    cord([knot(i, 3.6*(1-((i-3)/3)**2))-V((0, 2*h.s, 0)) for i in range(7)], 1.4, rope)
    for i, sample in ((1, 203), (4, 242)):
        p = knot(i, 4)
        x, y, d = h.cx+p.x/h.s, h.g-p.z/h.s, p.y/h.s-1
        column(h, x, d, [(y-8, 3), (y, 8), (y+8, 3)], 6, sample, dy=(606 if i == 1 else 619)-y)
    cane, weave, box = h.swatch(118, 500, 168, 534), h.swatch(694, 508, 748, 536), h.swatch(692, 626, 800, 642)
    lath = lambda x, d, rings, paint, n=8: h.m.loft([[h.at(x+r*math.cos(t), y, d+r*math.sin(t)) for t in (math.tau*i/n for i in range(n))] for y, r in rings[::-1]], paint)
    lath(139, -45, [(537, 33), (621, 34)], cane); column(h, 139, -45, [(466, 4), (478, 11), (500, 24), (520, 31), (538, 33)], 8, 139, caps=False)
    lath(207, -45, [(521, 21), (621, 20)], cane)
    column(h, 720, -45, [(497, 19), (504, 19), (516, 29), (538, 34)], 8, 720, caps=False); lath(720, -45, [(537, 34), (585, 33), (621, 24)], weave); h.m.face([h.at(720+18*math.cos(i*math.tau/8), 500, -45+18*math.sin(i*math.tau/8)) for i in range(8)], h.dark, True)
    # Ladder.
    for x in (395, 485):
        h.timber((x, 612, -121), (x, h.g, -199), 15, wood)
    for y in (650, 686, 722, 758, 796): d = -121-78*(y-612)/(h.g-612); h.bar((390, y, d-7), (490, y, d-7), 13, wood)
    h.solid(76, 799, 346, 0, 320, 621); h.solid(66, 808, 621, -120, 332, 647)
    return h

def hip(h, eave, ridge, lip, paints, soffit, rows, tiles, radius=8, cells=(4, 3)):
    """Group 2. Hipped tile roof. eave: (left, right, front, back, row), ridge: (left, right, depth, row). paints from above for front, right, back, left.
    lip: rows of the edge under the tiles, rows: the picture rows it wears in front and side view, tiles: sample for the round tiles on ridge and hips."""
    x0, x1, d0, d1, y = eave; a, b, d, z = ridge; E = [(x0, y, d0), (x1, y, d0), (x1, y, d1), (x0, y, d1)]; A, B = (a, z, d), (b, z, d)
    for q, p in zip(([E[0], E[1], B, A], [E[1], E[2], B], [E[2], E[3], A, B], [E[3], E[0], A]), paints): put(h, q, p, (0, 0, 1))
    for i, o in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0))):
        p, q = E[i], E[(i+1) % 4]; put(h, [p, q, (q[0], y+lip, q[2]), (p[0], y+lip, p[2])], moved(h, 0, rows[i % 2]-y-lip, 'side' if i % 2 else 'front'), (*o, 0))
    tiled(h, [(p[0], y+lip, p[2]) for p in E], *cells, soffit, (0, 0, -1))
    for p, q in [(A, B)]+[(A if e[0] == x0 else B, e) for e in E]: h.m.tube([h.at(p[0], p[1]-1, p[2]), h.at(q[0], q[1]-1, q[2])], radius*h.s, 5, tiles)

def wedge(h, x, d, o, top, foot, wide, reach, paint):
    """Group 2. Bracket under an eave or a ledge: it stands on the wall at x, d and leans out along o = (x, depth)."""
    s, w = (o[1], o[0]), wide/2; p = lambda k, y, e: (x+s[0]*w*k+o[0]*e, y, d+s[1]*w*k+o[1]*e)
    put(h, [p(-1, top, reach), p(1, top, reach), p(1, foot, .25*reach), p(-1, foot, .25*reach)], paint, (*o, 0)); put(h, [p(-1, foot, .25*reach), p(1, foot, .25*reach), p(1, foot, 0), p(-1, foot, 0)], paint, (0, 0, -1))
    for k in (-1, 1): put(h, [p(k, top, 0), p(k, top, reach), p(k, foot, .25*reach), p(k, foot, 0)], paint, (s[0]*k, s[1]*k, 0))

def leaves(h, x, y, d, count, long, high, paint, droop=.05, turn=0):
    """Group 2. A plant of real leaves round one root. Each leaf is seen from both sides."""
    for i in range(count):
        t = math.tau*(i+turn)/count; k = (.7, 1, .85)[i % 3]; c, s = math.cos(t)*long*k, math.sin(t)*long*k; w = long*.2; u = high*(1.25-.45*k)
        a, m, e = (x, y, d), (x+.5*c, y-.8*u, d+.5*s), (x+c, y-u*(1-droop), d+s); l, r_ = (m[0]-math.sin(t)*w, m[1]+w*.3, m[2]+math.cos(t)*w), (m[0]+math.sin(t)*w, m[1]+w*.3, m[2]-math.cos(t)*w)
        for up in (1, -1):
            if up < 0: m = (m[0], m[1]+3, m[2])   # the lower side lies a little deeper, so both sides stay
            for q in ([a, r_, m], [a, m, l], [r_, e, m], [m, e, l]): put(h, q, paint, (-c*.2*up, -s*.2*up, up))

def arch(l, r, spring, top, foils=((0, 0), (.02, .35), (.16, .52), (.3, .8), (.5, 1))):
    """Group 2. Points of a scalloped arch from left to right: (column, row)."""
    half = [(f, spring+(top-spring)*g) for f, g in foils]; return [(l+(r-l)*f, y) for f, y in half]+[(r-(r-l)*f, y) for f, y in half[-2::-1]]

def beach_house():
    h = Hull('BeachHouse', 'beach_house', 'beach_house', 8.6, wall=1201)
    lime, clay, shade, red = h.swatch(276, 460, 284, 530), h.swatch(1222, 565, 1290, 640, 'side'), h.swatch(1222, 575, 1288, 636, 'side'), h.swatch(1212, 756, 1300, 826, 'side')
    beam, stone, band = h.swatch(391, 299, 404, 327), h.swatch(90, 836, 238, 886), h.swatch(255, 537, 705, 556)
    hip(h, (30, 915, -176, 305, 280), (265, 722, 94, 166), 14, (aim(h, 37, 233, 733, 417, 30, 915, -176, 94), aim(h, 585, 90, 733, 417, 722, 915, -176, 305), aim(h, 37, 57, 733, 233, 30, 915, 94, 305), aim(h, 37, 90, 184, 417, 30, 265, -176, 305)), beam, (294, 294), h.swatch(280, 163, 712, 172), 7, (3, 2))
    for x in (265, 722): column(h, x, 94, [(135, 4), (143, 10), (151, 5), (156, 13), (170, 14)], 6, x)
    # Walls: two wings in front, the recess of porch and balcony between them, two sides and the back.
    for a, b in ((91, 256), (706, 853)):
        for y, z in ((293, 534), (557, 835)): put(h, [(a, z, 0), (b, z, 0), (b, y, 0), (a, y, 0)], h.front, (0, -1, 0))
    tiled(h, [(254, 534, 0), (708, 534, 0), (708, 293, 0), (254, 293, 0)], 7, 3, shade, (0, -1, 0)); tiled(h, [(254, 750, 0), (708, 750, 0), (708, 557, 0), (254, 557, 0)], 7, 3, shade, (0, -1, 0)); tiled(h, [(254, 835, 0), (708, 835, 0), (708, 748, 0), (254, 748, 0)], 4, 1, red, (0, -1, 0))
    for a, b, y in ((305, 376, 364), (434, 520, 359), (585, 655, 364)):
        put(h, [(a, 458, -2), (b, 458, -2), (b, y, -2), (a, y, -2)], h.front, (0, -1, 0)); put(h, [(a, 533, -2), (b, 533, -2), (b, 458, -2), (a, 458, -2)], moved(h, 0, -75), (0, -1, 0))
    h.box(428, 534, 641, 833, -6, 0, h.swatch(430, 650, 434, 820), above(h, 827))
    for x in (91, 853): put(h, [(x, 835, 0), (x, 835, 255), (x, 293, 255), (x, 293, 0)], h.side, (x-472, 0, 0))
    rear(h, 91, 853, 293, 835, 255, 3, 4, 253)
    for a, b, y, z in ((126, 234, 491, 503), (147, 237, 762, 772), (724, 830, 491, 503), (723, 813, 762, 772)): h.box(a, b, y, z, -9, 1, lime, h.front)
    for x, o in ((91, -1), (853, 1)): h.box(*sorted((x, x+8*o)), 491, 503, 80, 188, lime, None, h.side)
    if h.far:   # ledges, door frame and plinth of the back picture
        for a, b, y, z in ((656, 767, 493, 505), (414, 525, 493, 505), (175, 286, 493, 505), (639, 740, 759, 771), (205, 306, 759, 771)): h.box(a, b, y, z, 254, 264, lime, None, None, h.back)
        for a, b, y, z in ((419, 428, 658, 834), (516, 525, 658, 834), (419, 525, 649, 659)): h.box(a, b, y, z, 254, 260, lime, None, None, h.back)
        put(h, [(82, h.g, 262), (861, h.g, 262), (861, 833, 262), (82, 833, 262)], h.back, (0, 1, 0)); put(h, [(82, 833, 261), (861, 833, 261), (861, 833, 262), (82, 833, 262)], stone, (0, 0, 1))
    # Red band round the house and the balcony floor.
    h.box(81, 862, 533, 558, -8, 262, band, h.front, h.side, h.back if h.far else h.front); h.box(248, 711, 533, 558, -134, 2, band, h.front, h.side)
    tiled(h, [(268, 558.3, -116), (695, 558.3, -116), (695, 558.3, 0), (268, 558.3, 0)], 4, 1, shade, (0, 0, -1))
    # Porch below and balcony above: scalloped arches on real columns, one more arch at each side.
    for top, spring, d, bays in ((293, 360, -121, ((284, 385, 333), (414, 544, 331), (574, 675, 333))), (556, 636, -127, ((284, 385, 582), (414, 546, 576), (576, 677, 582)))):
        line = [(254, top), (254, spring)]
        for l, r_, y in bays: line += arch(l, r_, spring, y)
        h.push(line+[(708, spring), (708, top)], d, d+14, back='front', sides=h.side, under=clay, top=clay)
        for x in (254, 694): h.section(x, x+14, [(d+13, top), (d+13, spring)]+[(p, y) for p, y in arch(-98, -4, spring, bays[0][2])]+[(1, spring), (1, top)], clay)
    for x in (269, 399, 558, 689):
        column(h, x, -112, [(358, 16), (368, 12), (444, 11), (457, 15)], 6, x, caps=False); column(h, x, -112, [(456, 15), (534, 15)], 4, x, caps=False); h.m.face([h.at(x+a, 456, -112+b) for a, b in ((-15, -15), (15, -15), (15, 15), (-15, 15))], lime, True)
        column(h, x, -112, [(634, 20), (658, 15), (790, 14), (812, 20)], 6, x, caps=False); column(h, x, -112, [(810, 19), (834, 19)], 4, x)
        h.solid(x-16, x+16, 300, -124, -92, 534); h.solid(x-16, x+16, 557, -124, -92, 834)
    def rail(a, b, count):
        (x, d), (z, e) = a, b
        for y, t in ((463, 13), (525, 14)): h.bar((x, y, d), (z, y, e), t, lime)
        for i in range(count): k = (i+.5)/count; h.bar((x+(z-x)*k, 468, d+(e-d)*k), (x+(z-x)*k, 520, d+(e-d)*k), 10, lime)
    for a, b, n in ((283, 385, 5), (413, 544, 6), (572, 675, 5)): rail((a, -112), (b, -112), n)
    for x in (264, 694): rail((x, -98), (x, 0), 5)
    # Brackets under the eaves and the two small ledges of the wings.
    for x in (264, 326, 396, 477, 556, 629, 696): wedge(h, x, -121, (0, -1), 293, 329, 14, 20, beam)
    for x in (101, 177, 239, 725, 781, 844): wedge(h, x, 0, (0, -1), 293, 331, 14, 20, beam)
    for x in (848, 776, 701, 624, 548, 472, 392, 318, 239, 162, 98) if h.far else (101, 177, 239, 725, 781, 844): wedge(h, x, 255, (0, 1), 293, 331, 14, 20, beam)
    for x, o in ((91, -1), (853, 1)):
        for d in (8, 69, 139, 199, 248): wedge(h, x, d, (o, 0), 293, 328, 14, 20, beam)
        for d in (-108, -50): wedge(h, 254 if o < 0 else 708, d, (o, 0), 293, 328, 14, 20, beam)
    for a, b, xs in ((98, 250, (125, 179, 228)), (710, 850, (735, 780, 824))):
        h.box(a, b, 557, 571, -30, 1, h.swatch(102, 561, 246, 570), h.front)
        for x in xs: wedge(h, x, 0, (0, -1), 570, 608, 15, 20, beam)
    # Pots with real leaves.
    green = h.swatch(345, 700, 362, 712)
    for x in (334, 627): column(h, x, -44, [(769, 21), (786, 28), (802, 26), (833, 18)], 8, x, caps=False, dy=-4); h.m.face([h.at(x+20*math.cos(i*math.tau/8), 771, -44+20*math.sin(i*math.tau/8)) for i in range(8)], h.dark, True); leaves(h, x, 774, -44, 9, 50, 72, green)
    plinth(h, 82, 861, 833, h.g, -138, 261, h.front, h.side, stone, 4, 2, (91, 853, 0, 255))
    for i, (a, b, y, d) in enumerate(((376, 584, 833, -156), (366, 592, 850, -181), (351, 607, 869, -203))): h.box(a, b, y, h.g, d, -137, stone, above(h, 886)); h.solid(351, 607, y, d, d+25)
    for y, z in ((534, 557), (834, h.g)): h.solid(81, 862, y, -135, 262, z)
    for y, z in ((300, 534), (557, 834)): h.solid(90, 854, y, 0, 255, z)
    return h

def watch_hut():
    h = Hull('WatchHut', 'watch_hut', 'watch_hut', 8.5, wall=1072)
    plank, wood = h.swatch(235, 492, 445, 504), h.swatch(270, 364, 438, 373); leaf = h.swatch(486, 713, 555, 724); fore, rear_, ends = aim(h, 805, 716, 1500, 900, 176, 858, -65, 111), aim(h, 805, 560, 1500, 716, 176, 858, 111, 289), aim(h, 805, 560, 1500, 871, 176, 858, -65, 289)
    side, tile = (lambda q, n: ends(q)), (lambda q, n: (fore if sum(p.y for p in q)/len(q) < 111*h.s else rear_)(q))
    hip(h, (178, 856, -63, 287, 205), (352, 698, 111, 99), 7, (fore, side, rear_, side), plank, (212, 212), tile, 9, (3, 3))
    # The top view places the finial on the ridge. Continue the neighbouring
    # four tile pitches underneath its square foot, without a second roof skin.
    x, y, sx, sy, l, t, *_ = h.A.at['top']
    i, j = round(x+(1118-l)*sx), round(y+(680-t)*sy)
    w, v, shift = round(69*sx), round(63*sy), round(113*sx)
    h.A.rgb[j:j+v, i:i+w] = h.A.rgb[j:j+v, i-shift:i-shift+w]
    for name, rgb in ((h.name, h.A.rgb), (h.name+'_RMA', h.A.mask(metal=.25))):
        im = bpy.data.images[name]
        pixels = np.ones((h.A.size, h.A.size, 4), np.float32)
        pixels[:, :, :3] = rgb[::-1]
        im.pixels.foreach_set(pixels.ravel())
        im.update()
        im.pack()
    column(h, 523, 111, [(37, 1), (48, 7), (57, 12), (66, 11), (74, 6)], 8, 523)
    column(h, 523, 111, [(73, 17), (83, 17)], sample=523)
    cap = h.swatch(499, 84, 546, 94)
    # A saddle underneath the foot follows both slopes of the roof.
    h.section(497, 549, [(85, 82), (137, 82), (137, 116), (111, 98), (85, 116)],
              lambda q, n: h.A.face('front', [(h.cx+p.x/h.s, 82+(h.g-p.z/h.s-82)*.42) for p in q]) if abs(n.y) > .8 else cap(q, n), cap)
    X, D = (254, 450, 594.5, 779), (13, 217)
    # Cabin: posts, boarded header, corner brackets, rails with lattice over boards. The door stays open to the ladder.
    for x in X:
        for d in D: w = 12 if x in (254, 779) else 8; column(h, x, d, [(210, w), (492, w)], sample=x, caps=False); h.solid(x-w, x+w, 211, d-w, d+w, 491)
    curl = [(0, 259), (46, 259), (39, 268), (26, 275), (20, 290), (7, 299), (0, 299)]; small = [(0, 259), (12, 259), (8, 270), (0, 275)]
    clean = [(a, b, 210, 230, dx, 0) for a, b, dx in ((324, 346, 24), (418, 440, -24), (505, 527, 24), (590, 608, 0), (659, 683, 26))]
    for d, o in ((6, -1), (224, 1)):
        facade(h, 'front', 266, 767, 210, 260, d, [(266, 767, 210, 260, lambda q, n: h.back(q))] if h.far and o > 0 else clean, (0, o, 0)); facade(h, 'front', 266, 767, 210, 260, d-14*o, clean, (0, -o, 0)); m = d+7 if o < 0 else d-7
        put(h, [(266, 260, m-7), (767, 260, m-7), (767, 260, m+7), (266, 260, m+7)], plank, (0, 0, -1))
        for x, s in ((266, 1), (442, -1), (602, 1), (767, -1)): h.push([(x+s*u, y) for u, y in curl], m-4, m+4, back='front', sides=wood, top=wood, under=wood)
        for x, s, m_ in ((458, 1, -192), (587, -1, 180)) if h.far and o > 0 else ():   # the back has whole brackets here, painted like those of the outer bays
            pane(h, [(x+s*u, y, m+4) for u, y in curl], (0, -8), moved(h, m_), wood, (0, 1, 0))
        for x, s in () if h.far and o > 0 else ((458, 1), (587, -1)): h.push([(x+s*u, y) for u, y in small], m-4, m+4, back='front', sides=wood, top=wood, under=wood)
        for a, b in ((266, 442), (602, 767)) if o < 0 else ((266, 442), (458, 587), (602, 767)):
            for e, k in ((m-5, -1), (m+5, 1)):
                if h.far and o > 0 and k > 0: put(h, [(a, 491, e), (b, 491, e), (b, 364.5, e), (a, 364.5, e)], h.back, (0, 1, 0))
                elif a != 458: put(h, [(a, 491, e), (b, 491, e), (b, 364.5, e), (a, 364.5, e)], h.front, (0, k, 0))
                elif k > 0: tiled(h, [(a, 491, e), (b, 491, e), (b, 364.5, e), (a, 364.5, e)], 1, 2, h.swatch(285, 437, 425, 489), (0, k, 0))
                else: facade(h, 'front', a, b, 364.5, 491, e, [(a, b, 468, 491, 0, -34), (a, b, 364, 384, 0, 20)], (0, k, 0))
            for y, z in ((363, 374), (424, 435)) if a != 458 or h.far else ((363, 374),): h.box(a, b, y, z, m-9, m+9, wood)
            h.solid(a, b, 363, m-9, m+9, 491)
    for x, o in ((254, -1), (779, 1)):
        spots = [(100, 122, 210, 232, 24, 0)]
        for e, k in ((x+7*o, o), (x-7*o, -o)):
            facade(h, 'side', 25, 205, 210, 261, e, spots, (k, 0, 0)); put(h, [(x+5*k, 491, 25), (x+5*k, 491, 205), (x+5*k, 367.5, 205), (x+5*k, 367.5, 25)], h.side, (k, 0, 0))
        put(h, [(x-7, 261, 25), (x+7, 261, 25), (x+7, 261, 205), (x-7, 261, 205)], plank, (0, 0, -1))
        for d, s in ((25, 1), (205, -1)): h.section(x-4, x+4, [(d+s*u, y+1) for u, y in curl], wood)
        for y, z in ((366, 377), (424, 435)): h.box(x-9, x+9, y, z, 25, 205, wood, None, h.side)
        h.solid(x-9, x+9, 363, 25, 205, 491)
    # Short exposed tails sit in one course, tucked behind the tiled edge.
    for x in (253, 334, 429, 515, 595, 670, 778):
        for d, e in ((-40, 8), (222, 264)):
            h.box(x-9, x+9, 211, 229, d, e, wood, h.front, None, h.back)
    for d in (13, 111, 217):
        for a, b in ((207, 250), (783, 826)):
            h.box(a, b, 211, 229, d-9, d+9, wood, None, h.side)
    # Deck on a beam frame with beam ends.
    plinth(h, 226, 807, 491, 506, -22, 246, h.front, h.side, plank, 2, 10); h.box(246, 788, 505, 541, -9, 231, plank, h.front, h.side, h.back if h.far else h.front)
    for x, y in ((259, 535), (312, 524), (403, 524), (611, 524), (723, 524), (773, 535)):
        for d, e in ((-19, -8),)+(() if h.far else ((230, 241),)): h.box(x-9, x+9, 506, y, d, e, wood, h.front, None, h.front)
    for x, y in ((775, 535), (719, 526), (629, 526), (558, 526), (469, 526), (393, 526), (308, 526), (258, 535)) if h.far else (): h.box(x-9, x+9, 506, y, 230, 241, wood, None, None, h.back)
    for d in (41, 187):
        for a, b in ((236, 247), (787, 798)): h.box(a, b, 507, 526, d-9, d+9, wood, None, h.side)
    # Leaning legs on stones, tied with rope to their braces.
    for x, foot, stone, s in ((292, 275, 269, 1), (740, 757, 761, -1)):
        for d, low, base, t in ((17, 12, 8, 1), (206, 214, 217, -1)):
            rings = [[h.at(c+a*w, y, e+b*w) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for c, y, e, w in ((foot, 920, low, 21), (x, 540, d, 16.5))]
            h.m.loft(rings, lambda q, n: h.front(q) if abs(n.y) > abs(n.x) else h.side(q), False, flat=True)
            h.m.loft([[h.at(stone+a*w, y, base+b*w) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w in ((h.g, 35), (918, 28))], h.swatch(242, 924, 296, 978), flat=True); k = (648-540)/380; c, e = x+(foot-x)*k, d+(low-d)*k
            column(h, c, e, [(631, 21), (637, 25), (664, 25), (671, 21)], 8, 289 if s > 0 else 743, caps=False)
            for y, u in ((631, 1), (671, -1)): put(h, [(c+21*math.cos(i*math.tau/8), y, e+21*math.sin(i*math.tau/8)) for i in range(8)], h.swatch(275, 640, 305, 648), (0, 0, u))
            h.bar((c+s*4, 652, e), (c+s*126, 530, e), 22, lambda q, n: h.front(q) if abs(n.y) > .8 else wood(q, n)); h.bar((c, 650, e+t*4), (c, 530, e+t*86), 20, lambda q, n: h.side(q) if abs(n.x) > .8 else wood(q, n))
            h.solid(c-22, c+22, 541, e-22, e+22, 918); h.solid(stone-33, stone+33, 918, base-33, base+33)
    # Ladder: round poles, rungs, each joint tied with rope.
    lean = lambda y: -13-108*(y-470)/(h.g-470)
    for x in (473, 569):
        def pole(q, n, x=x): return h.A.face('front', [(x+(p.x/h.s+h.cx-x if abs(n.y) >= abs(n.x) else p.y/h.s-lean(h.g-p.z/h.s)), h.g-p.z/h.s) for p in q])
        rows = (h.g, 860, 740, 600, 470); h.m.loft([[h.at(x+9.5*math.cos(t), y, lean(y)+9.5*math.sin(t)) for t in (i*math.tau/6 for i in range(6))] for y in rows], lambda q, n: pole(q, n) if abs(n.z) < .9 else wood(q, n))
    for y in (518, 566, 618, 669, 719, 773, 828, 884, 937):
        h.bar((478, y, lean(y)), (564, y, lean(y)), 11, lambda q, n: h.front(q) if n.y < -.8 else leaf(q, n))
        for x in (473, 569): h.timber((x, y-9, lean(y-9)), (x, y+9, lean(y+9)), 25, h.swatch(275, 640, 305, 660))
    h.solid(226, 808, 491, -22, 246, 541)
    return h

def drum(h, x, d, profile, top, under):
    """Group 2. Gate tower, using its front, exposed flank and rear elevation in
    order round the wall. Stop short of the next window at the curtain wall."""
    left = x < h.cx
    front = [78, 119, 161, 199, 232] if left else [732, 771, 810, 849, 883]
    flank = [1284, 1325, 1381, 1418, 1452] if left else [1017, 1040, 1085, 1140, 1189]
    # Only the crown rises above the curtain on the inside. Follow the rear
    # elevation all the way around it, clear of the broken middle parapet.
    rear = [716, 736, 758, 781, 805, 829, 851, 874, 896] if left else [64, 86, 109, 132, 155, 178, 201, 224, 247]
    elevations = [('front', front), ('back', rear), ('left', flank)] if left else [
        ('front', front), ('side', flank), ('back', rear)]
    spans = [(view, l, r) for view, cols in elevations for l, r in zip(cols, cols[1:])]
    rings = [ring(h, x, d, r, y, 16, -135) for y, r in profile]
    for a, b in zip(rings, rings[1:]):
        for i, (view, l, r) in enumerate(spans):
            j = (i+1) % 16
            # The inside corner meets the front wall.
            # Use its narrow plaster return, clear of the rear loopholes.
            if i == (4 if left else 15):
                view, l, r = ('front', 232, 253) if left else ('front', 711, 732)
            def paint(q, n):
                if abs(n.z) > .75: return (top if n.z > 0 else under)(q, n)
                return h.A.face(view, [(u, min(956, h.g-p.z/h.s)) for u, p in zip((l, r, r, l), q)])
            h.m.face([a[i], a[j], b[j], b[i]], paint)
    h.m.face(rings[0][::-1], h.dark, True)

def facet(h, x, d, sample, top, under, view='front'):
    """Group 2. Paint for a tower with flat sides or a turned part round x, d: every side wears the picture straight from the front, round its middle column sample."""
    def paint(q, n):
        if abs(n.z) > .8: return (top if n.z > 0 else under)(q, n)
        k = math.hypot(n.x, n.y); return h.A.face(view, [(sample+((p.x/h.s+h.cx-x)*-n.y+(p.y/h.s-d)*n.x)/k, h.g-p.z/h.s) for p in q])
    return paint

def ring(h, x, d, radius, y, count, turn=0.0):
    """Group 2. Corner points of a level ring, turn in degrees."""
    return [h.at(x+radius*math.cos(t), y, d+radius*math.sin(t)) for t in (math.tau*i/count+math.radians(turn) for i in range(count))]

def merlon(h, x, d, angle, radius, thick, outline, centre, stone, back=None):
    """Group 2. Battlement on a round wall. outline: (column, row) as in the front picture round its middle column centre. angle: 0 looks to the front, 90 to the right."""
    s, c = math.sin(math.radians(angle)), math.cos(math.radians(angle)); at = lambda u, y, r: (x+s*r+c*u, y, d-c*r+s*u)
    def paint(q, n): return h.A.face('front', [(centre+((p.x/h.s+h.cx-x)*c+(p.y/h.s-d)*s), h.g-p.z/h.s) for p in q])
    near, far = [at(u-centre, y, radius) for u, y in outline], [at(u-centre, y, radius-thick) for u, y in outline]
    put(h, near, paint, (s, -c, 0)); put(h, far, back or paint, (-s, c, 0))
    for i in range(1, len(near)):
        q = [near[i-1], near[i], far[i], far[i-1]]
        # A recess in a broken stone can face towards its own centre. Follow
        # the edge of the outline, reversing the winding for a closed arch.
        du, dy = (a-b for a, b in zip(outline[i], outline[i-1]))
        put(h, q, stone, V((c*dy, s*dy, du)) * (-1 if outline[0] == outline[-1] else 1))

def fort_gate():
    h = Hull('FortGate', 'fort_gate', 'fort_gate', 24, wall=1210, size=2048)
    stone, rubble = h.swatch(268, 236, 330, 250), h.swatch(1160, 335, 1204, 383, 'side'); block = h.swatch(1222, 892, 1470, 955, 'side'); pale = h.swatch(335, 575, 341, 700); plaster = h.swatch(1225, 440, 1300, 560, 'side')
    roof = aim(h, 812, 62, 1492, 449, 42, 918, -226, 273); top = lambda q, n: roof(q)
    # The diagonal between front and flank cuts through the chipped plaster.
    # Fade between the overlapping margins in picture space, before wrapping.
    source = h.A.rgb.copy()
    for flank, edge, col, sign in (('left', 1452, 78, -1), ('side', 1017, 883, 1)):
        for view, u, other, v, direction in ((flank, edge, 'front', col, sign), ('front', col, flank, edge, -sign)):
            x, y, sx, sy, l, t, *_ = h.A.at[view]
            nx, ny, kx, ky, nl, nt, *_ = h.A.at[other]
            c = x+(u-l)*sx
            j, i = np.mgrid[int(y+(127-t)*sy):int(y+(958-t)*sy), int(c-16*sx):int(c+16*sx)]
            off = (i+.5-c)/sx
            ii = (nx+(v+off-nl)*kx).astype(int)
            jj = (ny+(t+(j+.5-y)/sy-nt)*ky).astype(int)
            w = np.clip(.5-direction*off/30, 0, 1)
            w = np.where(h.A.ground[jj, ii] | h.A.ground[j, i], 0, w*w*(3-2*w))
            h.A.rgb[j, i] += w[..., None]*(source[jj, ii]-source[j, i])
    for name, rgb in ((h.name, h.A.rgb), (h.name+'_RMA', h.A.mask(metal=.25))):
        im = bpy.data.images[name]
        pixels = np.ones((h.A.size, h.A.size, 4), np.float32)
        pixels[:, :, :3] = rgb[::-1]
        im.pixels.foreach_set(pixels.ravel())
        im.update()
        im.pack()

    # Long lintels and the balcony have their own runs of sandstone in plan.
    coping = h.swatch(979, 63, 1220, 86, 'top')
    balcony = aim(h, 993, 383, 1311, 423, 329, 641, -222, -160)
    sill = lambda q, n: coping(q, n) if n.z > .5 else stone(q, n)
    # Two round towers, open at the top, with a floor and a ring of battlements, some of them broken.
    whole = [(124, 128.5), (124, 86), (134, 72), (151, 61), (168, 72), (180, 86), (180, 128.5)]; broken = [(124, 128.5), (124, 92), (139, 98), (150, 84), (163, 97), (180, 104), (180, 128.5)]; low = [(124, 128.5), (124, 111), (143, 104), (160, 116), (180, 112), (180, 128.5)]
    for x, first in ((157, 0), (805, 1)):
        deck = (lambda q, n, l=803 if x == 157 else 1326, x=x: aim(h, l, 273, l+175, 449, x-116, x+116, -227, 5)(q))
        drum(h, x, -111, [(h.g, 114), (892, 111), (878, 109), (872, 102), (648, 101), (643, 104), (628, 108), (615, 108), (613, 101), (419, 101), (414, 104), (402, 108), (389, 108), (387, 101), (214, 101), (202, 104), (166, 104), (163, 116), (151, 116), (150, 99), (128, 99)], deck, stone)
        ring = lambda r, y: [h.at(x+r*math.cos(i*math.tau/16), y, -111+r*math.sin(i*math.tau/16)) for i in range(16)]
        h.m.loft([ring(99, 128), ring(83, 128), ring(83, 150)], stone, caps=False, flat=True); h.m.face(ring(83, 150), deck, True)
        for i in range(10): merlon(h, x, -111, 36*i, 98, 13, (whole, broken, whole, low, whole, whole, broken, whole, whole, broken)[(i+4*first) % 10], 152, stone)
        h.solid(x-90, x+90, 128, -200, -20)
    # Curtain wall between the towers, with an open passage behind a scalloped stone arch.
    F, I, B, N, J = -160, -125, 261, -45, -101
    side = [(284, 308, 650, 960, -22, 0), (308, 331, 650, 960, -46, 0), (337, 360, 735, 960, -75, 0), (360, 384, 735, 960, -98, 0)]; other = [(640, 662, 650, 960, 45, 0), (662, 686, 650, 960, 22, 0), (586, 612, 735, 960, 97, 0), (612, 637, 735, 960, 72, 0)]
    facade(h, 'front', 240, 383, 248, h.g, F, side+[(346, 362, 322, 500, -16, 0), (362, 383, 322, 384, 0, 72), (362, 383, 446, 500, 0, -52)])
    facade(h, 'front', 587, 722, 248, h.g, F, other+[(607, 623, 322, 500, -277, 0), (623, 641, 322, 500, -293, 0), (587, 607, 322, 384, 0, 72), (587, 607, 446, 500, 0, -52)])
    facade(h, 'front', 383, 587, 248, 603, F, [(383, 431, 322, 384, 0, 72), (383, 431, 446, 500, 0, -52), (431, 447, 322, 500, -101, 0), (447, 518, 322, 384, 0, 72), (447, 518, 446, 500, 0, -52), (518, 534, 322, 500, -188, 0), (534, 587, 322, 384, 0, 72), (534, 587, 446, 500, 0, -52)])
    half = [(383, 736), (381, 703), (397, 677), (408, 656), (423, 651), (432, 633), (455, 630), (464, 615), (485, 604)]; hole = half+[(970-x, y) for x, y in half[-2::-1]]
    h.push([(329, 736), (329, 555), (642, 555), (642, 736)]+hole[::-1], F-12, I, back='front', sides=block, top=h.swatch(990, 181, 1303, 228, 'top'), under=block)
    for a, b, y, z in ((380, 590, 600, 727), (383, 401, 727, h.g), (564, 587, 727, h.g)): put(h, [(a, z, I), (b, z, I), (b, y, I), (a, y, I)], h.front, (0, -1, 0))
    for x, o in ((383, 1), (587, -1)): put(h, [(x, h.g, F), (x, h.g, I), (x, 735, I), (x, 735, F)], block, (o, 0, 0)); put(h, [(x, 735, F), (x, 735, I), (x, 603, I), (x, 603, F)], block, (o, 0, 0))
    for x, o in ((401, 1), (564, -1)):
        tiled(h, [(x, h.g, I), (x, h.g, B), (x, 727, B), (x, 727, I)], 2, 3, block, (o, 0, 0))
        leaf = lambda q, n, x=x, o=o: h.A.face('front', [((484 if o > 0 else 486)-o*(p.y/h.s-I-4), h.g-p.z/h.s+(727-735)*0) for p in q])   # the two doors stand open against the walls
        h.box(*sorted((x, x+5*o)), 737, h.g, I+4, I+84, pale, None, leaf)
    tiled(h, [(401, 727, I), (564, 727, I), (564, 727, B), (401, 727, B)], 2, 4, plaster, (0, 0, -1))
    for x, o in ((240, -1), (722, 1)): put(h, [(x, h.g, F), (x, h.g, J), (x, 246, J), (x, 246, F)], h.dark, (o, 0, 0))
    put(h, [(383, 603, F), (587, 603, F), (587, 603, I), (383, 603, I)], coping, (0, 0, -1))
    # One run of paving, with continuous joints through the wider entry.
    def passage(q, n):
        if n.z < .5: return block(q, n)
        return h.A.face('top', [(982+(p.y/h.s-F)*.76, 171+(h.cx+p.x/h.s-484)*.76) for p in q])
    for a, b, d, e in ((383, 587, F, I), (401, 564, I, B)):
        h.box(a, b, h.g-.4, h.g+4, d, e, passage)
    for a, b, d, e in ((240, 402, F, N), (563, 722, F, N), (62, 401, N, B), (564, 899, N, B)): z = h.g+.7; put(h, [(a, z, d), (b, z, d), (b, z, e), (a, z, e)], h.dark, (0, 0, -1))   # closed below the ground
    # Columns beside the arch.
    for x, c in ((307, 307), (663, 663)):
        column(h, x, F-17, [(650, 21), (658, 21), (672, 17), (683, 15), (692, 13), (780, 17), (805, 16), (816, 20), (830, 15), (843, 21), (852, 20)], 8, c)
        for y, z, w in ((850, 886, 21), (884, 907, 24), (905, h.g, 27)): h.box(x-w, x+w, y, z, F-17-w, F, stone, h.front)
    for x in (356, 616):
        column(h, x, F-22, [(736, 19), (746, 19), (764, 15), (772, 14), (845, 16), (860, 13), (876, 18), (889, 14), (902, 19), (908, 19)], 8, x); h.box(x-23, x+23, 906, h.g, F-44, F, stone, h.front)
    # Broken battlement over a cornice on corbels.
    crest = [(240, 252), (240, 166), (275, 167), (303, 170), (304, 204), (319, 217), (336, 214), (338, 183), (364, 183), (367, 176), (390, 173), (400, 180), (415, 167), (430, 160), (447, 163), (457, 173), (472, 167), (489, 158), (510, 171), (526, 183), (529, 201), (547, 209), (566, 219), (590, 224), (606, 214), (613, 189), (627, 177), (648, 168), (671, 173), (690, 167), (722, 167), (722, 252)]
    h.push(crest, F, F+26, back='front', sides=rubble, top=rubble, under=stone)
    h.box(258, 706, 251, 267, F-15, F, sill, h.front)
    for x in (269, 298, 327, 389, 423, 455, 485, 516, 547, 581, 614, 643, 673): wedge(h, x, F, (0, -1), 266, 290, 11, 13, h.front)
    for a, b, y, z in ((258, 338, 506, 521), (632, 706, 506, 521), (250, 328, 615, 630), (643, 712, 615, 630)): h.box(a, b, y, z, F-8, F, stone, h.front)
    # Wrap the balcony mouldings around both ends at the same scale.
    def moulding(q, n):
        return h.A.face('front', [(417+p.y/h.s-F, h.g-p.z/h.s) for p in q])
    h.box(345, 625, 290, 309, F-40, F, lambda q, n: balcony(q) if n.z > .5 else stone(q, n), h.front, moulding)
    h.section(329, 641, [(F, 305), (F-40, 305), (F-62, 311), (F-62, 319), (F-52, 325), (F, 325)], lambda q, n: balcony(q) if n.z > .5 else h.front(q) if n.y < -.3 else coping(q, n), moulding)
    for x in (354, 439, 526, 616):
        column(h, x, F-48, [(323, 7.5), (382, 7.5), (384, 11), (389, 10), (397, 7), (484, 7.5), (486, 9), (498, 9)], sample=x)
        h.section(x-11, x+11, [(F-56, 514), (F, 514), (F, 555), (F-12, 553), (F-26, 535), (F-48, 527)], h.front, stone)
    for a, b in ((361, 432), (446, 519), (533, 609)):
        h.push([(a, 323)]+arch(a, b, 382, 346)+[(b, 323)], F-52, F-44, back='front', sides=stone, top=stone, under=stone); h.box(a, b, 447, 498, F-52, F-45, stone, h.front, None, h.front)
    for x in (354, 616):
        h.box(x-4, x+4, 447, 498, F-41, F, stone, None, lambda q, n: h.A.face('front', [(364+(p.y/h.s-F+41), h.g-p.z/h.s) for p in q])); h.box(x-5, x+5, 323, 345, F-41, F, stone)
    h.box(338, 632, 497, 515, F-60, F, h.swatch(1006, 238, 1300, 294, 'top'), h.front, moulding)
    # Body behind the towers: a terrace, and the ruined part that steps down to the back as rubble.
    # The side returns finish inside the drums. Carry each cornice round to
    # the same joint, instead of leaving a strip of plain plaster in front.
    L, R = 62, 899
    crown = [(J, 158), (32, 158), (36, 178), (52, 190), (58, 203), (80, 208), (93, 213), (120, 215), (122, 248), (131, 257), (149, 263), (170, 266), (188, 278), (217, 280), (219, 298), (238, 306), (251, 330), (253, 357), (B, 392)]
    ruin = [(J, 158), (16, 168), (33, 184), (55, 212), (106, 218), (109, 251), (131, 265), (143, 281), (198, 287), (203, 309), (224, 320), (241, 354), (253, 388), (B, 392)]   # the left wall steps down as the left picture shows it
    for q in ([(240, 246, F+26), (722, 246, F+26), (722, 246, N), (240, 246, N)], [(L, 246, N), (R, 246, N), (R, 246, 122), (L, 246, 122)]): put(h, q, top, (0, 0, 1))
    # The upper storey ends in an upright wall with three windows. Behind it lies a terrace between the ruined side walls.
    put(h, [(L, 392, 122), (R, 392, 122), (R, 246, 122), (L, 246, 122)], h.back, (0, 1, 0)); put(h, [(L, 392, 122), (R, 392, 122), (R, 392, B), (L, 392, B)], top, (0, 0, 1))
    # The upper roof lip covers the sills of the three rear loopholes.
    h.box(L+27, R-27, 246, 253, 122, 132, lambda q, n: top(q, n) if n.z > .5 else h.back(q) if n.y > .5 else coping(q, n))
    def slit(l, r, y, z, at, o):   # loophole in a pointed stone frame with a sill. at: depth of the back wall or column of a side wall
        spot = (lambda u, v: (u, v, at+5)) if o == 0 else (lambda u, v: (at+5*o, v, u)); paint = (lambda q, n: h.back(q)) if o == 0 else (lambda q, n: h.side(q, n)); out = (0, 1, 0) if o == 0 else (o, 0, 0)
        pane(h, [spot(*p) for p in ((l+2, z-7), (l+2, y+12), ((l+r)/2, y), (r-2, y+12), (r-2, z-7))], (0, -5.5) if o == 0 else (-5.5*o, 0), paint, stone, out, False, (0,))
        h.box(l-1, r+1, z-7, z, at-1, at+8, stone, None, None, paint) if o == 0 else h.box(*sorted((at-o, at+8*o)), z-7, z, l-1, r+1, stone, None, paint)
    for x in (207, 461, 712):
        slit(935-x, 961-x, 304, 361, 122, 0); slit(935-x, 961-x, 482, 546, B, 0)
        if x != 461: slit(936-x, 961-x, 691, 736, B, 0)
    (_, _, e, _), (_, _, f, d) = h.far[1], h.far[2]; k = (e-h.far[1][0])/(d-f); there = lambda c: f+(e-c)/k   # column of the left picture to depth
    for y, z, a, c in ((296, 354, 1310, 1156), (484, 546, 1310, 1148), (711, 773, 1310, 1154)): slit(a-1210, a-1184, y, z, R, 1); slit(there(c+25), there(c), y+1, z+1, L, -1)
    def broken_edge(q, n):
        if n.y > .6: return h.back(q)
        if n.z > .5 and max(p.y for p in q)-min(p.y for p in q) > 80*h.s:
            return h.A.face('top', [(1050+p.y/h.s, 68+(p.x-min(v.x for v in q))/h.s) for p in q])
        return rubble(q, n)
    for x, o in ((L, -1), (R, 1)):
        a, b = sorted((x, x-28*o))
        h.section(a, b, (crown if o > 0 else ruin)+[(J, 392)], broken_edge, lambda q, n: h.side(q, n))
        put(h, [(x, h.g, J), (x, 392, J), (x, 392, B), (x, h.g, B)], h.side, (o, 0, 0))
        for y, z, w, e, m in ((392, 419, 7, 7, stone), (615, 645, 7, 7, stone), (878, h.g, 13, 16, block)): h.box(*sorted((x, x+w*o)), y, z, J, B+e, sill if m == stone else block, block, h.side)
        e, f = (L, 240) if o < 0 else (722, R)
        put(h, [(e, h.g, J), (f, h.g, J), (f, 246, J), (e, 246, J)], h.front, (0, -1, 0))
        put(h, [(e, 246, J), (f, 246, J), (f, 246, N), (e, 246, N)], top, (0, 0, 1))
        put(h, [(e, h.g, J), (f, h.g, J), (f, h.g, N), (e, h.g, N)], h.dark, (0, 0, -1))
        e, f = (L, 401) if o < 0 else (564, R); rear(h, e, f, 392, h.g, B, 1, 4, 258); e, f = (L, 366) if o < 0 else (625, R); h.box(e, f, 878, h.g, B-1, B+16, block, None, None, lambda q, n: h.back(q))
        leaf = lambda q, n, o=o: h.A.face('back', [((468+o*2)+o*(B-4-p.y/h.s), h.g-p.z/h.s) for p in q]); x = 401 if o < 0 else 564; h.box(*sorted((x, x-5*o)), 739, h.g, B-86, B-4, pale, None, leaf)   # both leaves of the back door stand open too
    rear(h, 401, 564, 392, 727, B, 1, 30, 193); aside = lambda q, n: h.back([p+V((14*h.s, 0, 0)) for p in q])
    h.box(364, 402, 735, h.g, B-1, B+18, block, None, block, lambda q, n: h.back(q)); h.box(563, 579, 735, h.g, B-1, B+18, block, None, block, aside); h.box(578, 626, 735, h.g, B-1, B+18, block, None, block, lambda q, n: h.back(q)); h.box(360, 630, 719, 737, B-1, B+21, sill, None, None, lambda q, n: h.back(q))
    for y, z in ((392, 419), (615, 645)): h.box(L, R, y, z, B-1, B+6, lambda q, n: top(q, n) if n.z > .5 else h.dark(q, n)); rear(h, L, R, y, z, B+6.4, 3, 4, 258)
    for a, b in ((L, 401), (564, R)): h.solid(a, b, 246, N, 120); h.solid(a, b, 392, 120, B)
    for a, b in ((240, 401), (564, 722)): h.solid(a, b, 246, F, N)
    h.solid(401, 564, 246, F, 120, 727); h.solid(401, 564, 392, 120, B, 727); h.solid(338, 632, 497, F-60, F, 515)
    return h

def fort_tower():
    h = Hull('FortTower', 'fort_tower', 'fort_tower', 17, wall=866, size=2048)
    X, D, M = 445, 248, 24
    rock, moss, warm = h.swatch(400, 612, 545, 640), h.swatch(400, 551, 540, 562), h.swatch(420, 179, 480, 186)
    # Match each scar to just one elevation. The joints move between storeys,
    # where the projecting courses hide the change of picture. Each column
    # below is one vertex of the drum, starting 60 degrees left of the door.
    upper = (('front', [196, 250, 309, 377, 445, 513, 577, 638]),
             ('side', [939, 991, 1048, 1112, 1176, 1232, 1284, 1330]),
             ('back', [364, 404, 447, 508, 570, 616, 649]),
             ('left', [1030, 1066, 1102, 1140, 1172]))
    middle = (('front', [193, 249, 309, 377, 445, 513, 577, 638, 697]),
              ('side', [984, 1048, 1112, 1176, 1232, 1316]),
              ('back', [260, 318, 379, 445, 511, 577, 647]),
              ('left', [1029, 1079, 1130, 1181, 1233, 1284]))
    lower = (('front', [197, 248, 309, 377, 445, 513, 577, 638, 697]),
             ('side', [984, 1036, 1088, 1142]),
             ('back', [209, 260, 312, 366, 421, 477, 531, 582, 636]),
             ('left', [1002, 1061, 1115, 1169, 1226, 1290]))
    def strip(views):
        return [(view, a, b) for view, xs in views for a, b in zip(xs, xs[1:])]
    # The elevations show the end of each course curving downwards. Follow
    # that curve in UV space so each mortar joint stays level on the drum.
    def course(view, u, y):
        side, rear = view in ('side', 'left'), view in ('back', 'left')
        t = abs(u-(1112 if side else 445))/(240 if side else 260)
        curve = np.interp(y, [341, 373, 407, 548, 570, 728, 748, 905, 958],
                          [14, 16, 13, 11, 10, 6, 6, 2, 0])
        offset = np.interp(y, [341, 407, 548, 748, 875, 958], [1, 2, 2, 2, 4, 0]) if rear else 0
        return u, np.minimum(956, y+offset+curve*t**2.65)
    # Feather matching rows across each join in the colour atlas. Only sample
    # actual stone on both sides of the seam, leaving the source mask intact.
    source = h.A.rgb.copy()
    for views, start, end in ((upper, 341, 554), (middle, 554, 734), (lower, 734, 956)):
        for (left, a), (right, b) in zip(views[-1:]+views[:-1], views):
            for view, edge, neighbour, other, direction in ((left, a[-1], right, b[0], -1), (right, b[0], left, a[-1], 1)):
                x, y, sx, sy, l, t, *_ = h.A.at[view]
                nx, ny, kx, ky, nl, nt, *_ = h.A.at[neighbour]
                u = x+(edge-l)*sx
                j, i = np.mgrid[int(y+(start-t)*sy):int(y+(end+16-t)*sy), int(u-24*sx):int(u+24*sx)]
                delta = (i+.5-u)/sx
                row = t+(j+.5-y)/sy
                v = row-(course(view, edge+delta, row)[1]-row)
                # Both projections extend a few pixels past their boundary.
                # Match their scales across the join, including the atlas downsampling.
                vv = course(neighbour, other+delta, v)[1]
                ii, jj = (nx+(other+delta-nl)*kx).astype(int), (ny+(vv-nt)*ky).astype(int)
                w = np.clip(.5-direction*delta/38, 0, 1)
                w = np.where((v >= start) & (v < end) & ~h.A.ground[jj, ii] & ~h.A.ground[j, i], w*w*(3-2*w), 0)
                h.A.rgb[j, i] = source[j, i]+w[..., None]*(source[jj, ii]-source[j, i])
    for name, rgb in ((h.name, h.A.rgb), (h.name+'_RMA', h.A.mask(metal=.25))):
        im = bpy.data.images[name]
        pixels = np.ones((h.A.size, h.A.size, 4), np.float32)
        pixels[:, :, :3] = rgb[::-1]
        im.pixels.foreach_set(pixels.ravel())
        im.update()
        im.pack()

    # Wall with its three ledges. The two front pieces of the lowest floor are left open for the door.
    rows = [(h.g, 273), (912, 272), (905, 264), (748, 264), (742, 273), (734, 273), (728, 264), (570, 264), (564, 273), (554, 273), (548, 264), (407, 264), (400, 273), (377, 273), (373, 268), (341, 268)]
    rings = [ring(h, X, D, r, y, M) for y, r in rows]
    for k, (a, b) in enumerate(zip(rings, rings[1:])):
        spans = strip(lower if k < 5 else middle if k < 9 else upper)
        for i in range(M):
            if k < 3 and i in (17, 18): continue
            view, l, r = spans[(i-14) % M]
            def wall(q, n):
                return h.A.face(view, [course(view, u, h.g-p.z/h.s) for p, u in zip(q, (l, r, r, l))])
            h.m.face([a[i], a[(i+1) % M], b[(i+1) % M], b[i]], wall)
    inner, foot = (ring(h, X, D, 226, y, M) for y in (341, 370))
    # Darker stone between the freestanding caps, sampled clear of the caps.
    coping = [h.swatch(a, b, a+58, b+31, 'top') for a, b in ((310, 620), (387, 625), (232, 717), (482, 755))]
    for i in range(M):
        j = (i+1) % M
        h.m.face([rings[-1][i], rings[-1][j], inner[j], inner[i]], coping[i % 4], True)
    h.m.loft([inner, foot], h.swatch(389, 449, 477, 507), caps=False, flat=True)
    # Keep the paving square. Cut at the mortar joints around the pavilion
    # and continue the courses across its footprint from the front of the plan.
    plan = [(386+.765*(p.x/h.s+h.cx-X), 768-.785*(p.y/h.s-D)) for p in foot]
    def cut(poly, axis, line, sign):
        out = []
        for p, q in zip(poly[-1:]+poly[:-1], poly):
            a, b = sign*(p[axis]-line), sign*(q[axis]-line)
            if a*b < 0: out.append(tuple(x+(y-x)*a/(a-b) for x, y in zip(p, q)))
            if b >= 0: out.append(q)
        return out
    def pave(poly, dy=0):
        pts = [h.at(X+(u-386)/.765, 370, D+(768-v)/.785) for u, v in poly]
        h.m.face(pts, lambda q, n: h.A.face('top', [(u, v+dy) for u, v in poly]), True)
    pave(cut(plan, 1, 657, -1))
    pave(cut(plan, 1, 858, 1))
    band = cut(cut(plan, 1, 657, 1), 1, 858, -1)
    pave(cut(band, 0, 294, -1))
    pave(cut(band, 0, 477, 1))
    centre = cut(cut(band, 0, 294, 1), 0, 477, -1)
    for a, b, start in ((657, 714, 856), (714, 765, 862), (765, 810, 865), (810, 858, 863)):
        pave(cut(cut(centre, 1, a, 1), 1, b, -1), start-a)
    h.m.face(rings[0][::-1], h.dark, True)
    # Door in its stone frame with a dark room behind it.
    room = h.swatch(410, 850, 485, 940)
    for a, o in ((-1, 1), (1, -1)): x, d = X+a*264*math.sin(math.radians(15)), D-264*math.cos(math.radians(15)); put(h, [(x, h.g, d), (x, h.g, 60), (x, 748, 60), (x, 748, d)], rock, (o, 0, 0)); put(h, [(x, 748, d), (X, 748, D-264), (X, 748, 60), (x, 748, 60)], rock, (0, 0, -1))
    put(h, [(377, 770, 60), (513, 770, 60), (513, 748, 60), (377, 748, 60)], rock, (0, 1, 0))
    door = [(402, h.g), (402, 838), (406, 820), (420, 805), (434, 799), (447, 793), (460, 799), (474, 805), (488, 820), (492, 838), (492, h.g)]
    # Wrap each return in its own jamb stone, including the impost and foot.
    def jamb(q, n):
        if abs(n.z) > .55: return rock(q, n)
        x = sum(h.cx+p.x/h.s for p in q)/len(q)
        if 400 < x < 494: return room(q, n)
        near = min(p.y/h.s for p in q)
        scale = 34/(max(p.y/h.s for p in q)-near)
        return h.A.face('front', [((363 if x < X else 532)+(1 if x < X else -1)*(p.y/h.s-near)*scale,
                                   min(956, h.g-p.z/h.s)) for p in q])
    frame = [(357, h.g), (357, 842), (362, 840), (362, 768), (533, 768), (533, 840), (538, 842), (538, h.g)]+door[::-1]
    sides = (1, 3, 5, 7)
    pane(h, [(x, y, -24) for x, y in frame], (0, 84), h.front, jamb, (0, -1, 0), open_=sides)
    for i in sides:
        x, y = frame[i]
        z = frame[i-1][1]
        for a, b in ((-24, 7), (7, 60)):
            put(h, [(x, y, a), (x, z, a), (x, z, b), (x, y, b)], jamb, (x-X, 0, 0))
    put(h, [(402, h.g, 60), (492, h.g, 60), (492, 790, 60), (402, 790, 60)], h.front, (0, -1, 0))
    threshold = h.swatch(291, 862, 349, 912, 'top')
    for y, n in ((h.g-1, 1), (h.g, -1)):
        d = 60 if n > 0 else -12
        put(h, [(402, y, -24), (492, y, -24), (492, y, d), (402, y, d)], threshold, (0, 0, n))
    put(h, [(402, h.g, -24), (492, h.g, -24), (492, h.g-1, -24), (402, h.g-1, -24)], rock, (0, -1, 0))
    for a, b in ((354, 404), (490, 541)):
        h.box(a, b, 840, 851, -30, 20, moss, h.front, jamb)
        h.box(a, b, 931, h.g, -30, 20, rock, h.front, jamb)
    # Thirteen separate blocks. Plan centre, direction of the long edge,
    # width and depth in the top picture, then the surviving height in front.
    caps = [(389, 559, 0, 49, 25, 275), (478, 581, 26, 46, 26, 289),
            (544, 649, 58, 47, 27, 303), (577, 741, 85, 44, 28, 291),
            (563, 834, 111, 45, 29, 307), (506, 915, 142, 47, 26, 278),
            (429, 957, 166, 44, 26, 282), (346, 955, 192, 43, 26, 289),
            (273, 916, 219, 44, 27, 270), (204, 835, 249, 49, 28, 306),
            (193, 740, 275, 44, 28, 293), (228, 649, 303, 46, 28, 302),
            (299, 581, 334, 48, 26, 276)]
    for i, (u, v, angle, width, depth, y) in enumerate(caps):
        t = math.atan2(u-386, v-768)
        c, s = math.cos(t), math.sin(t)
        def at(a, b, row): return h.at(X+s*(247+b)+c*a, row, D-c*(247+b)+s*a)
        def lid(q, n):
            r = math.radians(angle)
            def uv(p):
                dx, dd = h.cx+p.x/h.s-X, p.y/h.s-D
                a, b = (c*dx+s*dd)*.78, (s*dx-c*dd-247)*.78
                return u+math.cos(r)*a+math.sin(r)*b, v+math.sin(r)*a-math.cos(r)*b
            return h.A.face('top', [uv(p) for p in q])
        w, d = width/1.56, depth/1.56
        chip = (4, 8, 11, 5, 9)[i % 5]
        corners = [(-w, -d), (w-chip, -d), (w, -d+chip), (w, d), (-w, d)]
        bottom = [at(a, b, 341.6) for a, b in corners]
        crown = [at(a*.95, b*.97, y+(i % 3-1)*a*.09) for a, b in corners]
        def stones(q, n):
            along = V((-n.y, n.x, 0)).normalized()
            centre = sum(q, V())/len(q)
            return h.A.face('front', [(393+23*(i % 6)+(p-centre).dot(along)/h.s, 512+h.g-p.z/h.s-341) for p in q])
        h.m.loft([bottom[::-1], crown[::-1]], stones, caps=False, flat=True)
        h.m.face(crown[::-1], lid, True)
    # Pavilion: base, eight columns, eight scalloped arches, eave and dome.
    O = 22.5; low = lambda y0, y1, r, s: h.m.loft([ring(h, X, D, r, y, 8, O) for y in (y1, y0)], facet(h, X, D, s, warm, h.dark), flat=True)
    low(312, 371, 92, 487); low(288, 313, 86, 487)
    for i in range(8):
        t = math.radians(O+45*i); x, d = X+79*math.cos(t), D+79*math.sin(t); column(h, x, d, [(230, 11), (241, 10.5), (245, 7.5), (280, 7.5), (289, 10)], 6, 415)
    vault = arch(424, 474, 234, 203, ((0, 0), (.05, .3), (.18, .55), (.33, .8), (.5, 1))); vault += [(479, 236), (479, 191), (416, 191), (416, 236), vault[0]]
    for i in range(8): merlon(h, X, D, 45*i, 77, 8, vault, 448, warm)
    h.m.loft([ring(h, X, D, r, y, 8, O) for y, r in ((192, 78), (194, 107), (187, 108), (176, 90), (156, 91), (153, 84))], facet(h, X, D, 447, warm, warm), caps=False, flat=True); h.m.face(ring(h, X, D, 84, 153, 8, O), warm, True); h.m.face(ring(h, X, D, 80, 192.5, 8, O)[::-1], warm, True)
    crown = aim(h, 313, 683, 461, 837, X-79, X+79, D-79, D+79)
    def dome(q, n):
        if n.z > .75 and q[0].z/h.s < h.g-96: return crown(q)
        off = (lambda p: (p.x/h.s+h.cx-X)*(1 if n.y < 0 else -1)) if abs(n.y) >= abs(n.x) else (lambda p: (p.y/h.s-D)*(-1 if n.x > 0 else 1)); return h.A.face('front', [(447+off(p), h.g-p.z/h.s) for p in q])
    h.m.loft([ring(h, X, D, r, y, 16) for y, r in ((154, 79), (140, 78), (125, 71), (111, 58), (101, 40), (97, 32), (93, 31), (85, 15), (79, 7))], dome, caps=False)
    column(h, X, D, [(41, 1), (50, 4), (55, 4), (59, 6), (67, 10.5), (75, 6), (80, 7)], 8, 447)
    h.solid(199, 691, 370, 2, 494); h.solid(375, 515, 288, 178, 318, 370)
    return h

def pane(h, pts, thick, paint, stone, out, back=True, open_=()):
    """Group 2. A flat part of any outline, for example a frame with an arch: pts as (px, py, d), thick as (x, depth) towards its back side, out: where it looks. open_: numbers of the edges that stay without a rim, because something covers them."""
    far = [(x+thick[0], y, d+thick[1]) for x, y, d in pts]; put(h, pts, paint, out)
    if back: put(h, far, paint, tuple(-v for v in out))
    n = len(pts); a = [h.at(*p) for p in pts]; b = [h.at(*p) for p in far]; turn = sum(((a[i]-a[0]).cross(a[i+1]-a[0]) for i in range(1, n-1)), V()).dot(V(out)) > 0
    for i in range(n):
        if i in open_: continue
        q = [a[i-1], b[i-1], b[i], a[i]]; h.m.face(q if turn else q[::-1], stone, True)

def girth(h, body, rows, paint, caps=False, l=1, r=1):
    """Group 2. Ledge round a block. body: (left, right, front, back), rows from the foot up: (row, how far it stands out). l, r: 0 keeps the left or right side flat."""
    a, b, c, e = body; h.m.loft([[h.at(x, y, d) for x, d in ((a-o*l, c-o), (b+o*r, c-o), (b+o*r, e+o), (a-o*l, e+o))] for y, o in rows], paint, caps, flat=True)

def quarter(h, x, d, sample, top, under, level=.85):
    """Group 2. Paint for something round at x, d: each quarter wears the front picture round its middle column sample, mirrored where two quarters meet. Faces flatter than level wear top or under."""
    def paint(q, n):
        if abs(n.z) > level: return (top if n.z > 0 else under)(q, n)
        off = (lambda p: p.x/h.s+h.cx-x) if abs(n.y) >= abs(n.x) else (lambda p: p.y/h.s-d); return h.A.face('front', [(sample+off(p), h.g-p.z/h.s) for p in q])
    return paint

def ledge(h, rows, under, back):
    """Group 2. Paint for a ledge round a building. Seen from above it goes on with rows of its own edge, laid along its length. under, back: paints for below and for the back."""
    def paint(q, n):
        if n.z > .6:
            u, v = [h.cx+p.x/h.s for p in q], [p.y/h.s for p in q]; along = max(u)-min(u) > max(v)-min(v); w, k = (v, u) if along else (u, v)
            return h.A.face('front' if along else 'side', [((0 if along else h.w)+a, rows[0]+(rows[1]-rows[0])*(b-min(w))/(max(w)-min(w))) for a, b in zip(k, w)])
        return under(q, n) if n.z < -.6 else h.front(q) if n.y < -.5 else h.side(q, n) if abs(n.x) > .5 else back(q)
    return paint

def casement(h, place, l, r, top, spring, apex, foot, paint, stone, thick, out, box, foils):
    """Group 2. Window or door frame with a scalloped arch on small columns, and its sill. place: (column, row) to a point. box: builds the sill from left, right, top and foot."""
    a, b = l+11, r-11; pts = [(l, foot), (l, top), (r, top), (r, foot), (b, foot)]+arch(a, b, spring, apex, foils)[::-1]+[(a, foot)]
    pane(h, [place(u, y) for u, y in pts], thick, paint, stone, out, False)
    if box: box(l-4, r+4, foot-.5, foot+9)

def coping_ring(h, body, y, outer, inner, sample):
    """Mitred stone courses. Keep the paving joints at the scale of the plan."""
    a, b, c, d = body
    def corners(w): return [(a-w, y, c-w), (b+w, y, c-w), (b+w, y, d+w), (a-w, y, d+w)]
    outside, inside = corners(outer), corners(-inner)
    l, t, r, z = sample
    for i in range(4):
        q = [outside[i-1], outside[i], inside[i], inside[i-1]]
        count = max(1, round((V(q[1])-V(q[0])).length/(r-l)))
        axis = (V(q[1])-V(q[0])).normalized()
        width = (V(q[1])-V(q[0])).length/count
        for j in range(count):
            # Only the two corner cuts are diagonal. Interior joints are square.
            def at(u, inset):
                delta = min(max(u*width, inset), width*count-inset)
                return V(q[0])+axis*delta+V((-axis.z, 0, axis.x))*inset
            w = outer+inner
            pts = [at(j, 0), at(j+1, 0), at(j+1, w), at(j, w)]
            def paint(points, n):
                return h.A.face('top', [(l+(p-pts[0]).dot(axis)*(r-l)/width, z if i < 2 else t) for i, p in enumerate(pts)])
            put(h, pts, paint, (0, 0, 1))

def mahal():
    h = Hull('Mahal', 'mahal', 'mahal', 24, wall=1000, size=2048)
    stone, dark = h.swatch(318, 516, 620, 521), h.swatch(434, 730, 500, 738); X0, X1, D0, D1 = 125, 811, 9, 407; body = (X0, X1, D0, D1); P = (252, 466.5, 679.5) if h.far else (296.5, 639.5)
    def behind(q, n=None):
        """Without a back picture the back wears the side view twice, each time round its window."""
        if h.far: return h.back(q)
        m = sum(h.cx+p.x/h.s for p in q)/len(q); c = P[int(m > 468)]; return h.A.face('side', [(1205-(h.cx+p.x/h.s-c)*(1 if c < 468 else -1), h.g-p.z/h.s) for p in q])
    skin = ledge(h, (338, 347), dark, behind)
    # Walls. Behind the balconies plaster and shutters go on where posts, arches and rails cover them.
    gone = []
    for o in (0, 192):
        gone += [(317, 622, 376+o, 515+o, -47, 0)]
        for a, b in ((351, 415), (436, 501), (522, 587)):
            gone += [(a, b, 395+o, 412+o), (a, a+22, 395+o, 412+o, 22, 0), (b-22, b, 395+o, 412+o, -22, 0), (a, b, 412+o, 467+o), (a, a+6, 412+o, 467+o, 8, 0), (b-6, b, 412+o, 467+o, -8, 0), (a, b, 467+o, 515+o, 0, -50), (a, a+6, 467+o, 515+o, 8, -50), (b-6, b, 467+o, 515+o, -8, -50)]
    gone = [p if len(p) > 4 else (*p, 0, 0) for p in gone]
    gone = [(*p[:4], h.swatch(397, 850, 405, 930)) if p[:2] == (317, 622) else p for p in gone]+[(317, 622, 376+o, 396+o, dark) for o in (0, 192)]   # stone between the balcony doors
    facade(h, 'front', X0, 397, 375, 944, D0, gone); facade(h, 'front', 397, 541, 375, 976, D0, gone); facade(h, 'front', 541, X1, 375, 944, D0, gone)
    for x, o in ((X0, -1), (X1, 1)): put(h, [(x, 944, D0), (x, 944, D1), (x, 375, D1), (x, 375, D0)], h.side, (o, 0, 0))
    for a, b in ((X0, 468), (468, X1)): put(h, [(a, 944, D1), (b, 944, D1), (b, 375, D1), (a, 375, D1)], behind, (0, 1, 0))
    for y in (522, 714): girth(h, body, [(y+22, 0), (y+21, 4), (y+11, 4), (y+9, 10), (y, 10), (y-1, 0)], skin)
    girth(h, body, [(376, 0), (375, 3), (368, 3), (367, 1), (350, 1), (348, 14), (346, 24), (336, 24)], skin)
    coping_ring(h, body, 336, 24, 5, (259, 438, 511, 465))
    # Pilasters on the four corners with their caps and bases, brackets under the cornice.
    for a, b, k in ((122, 144, 1), (792, 814, -1)):
        for c, d in ((6, 26), (390, 410)):
            h.box(a, b, 368, 944, c, d, stone, h.front, h.side, h.front)
            for y, z in ((375, 394), (512, 522), (543, 556), (706, 715), (737, 757), (924, 944)): h.box(a-4, b+4, y, z, c-3, d+3, stone, h.front, h.side, behind)
    for x in (150, 194, 229, 262, 292, 653, 676, 700, 736, 780): wedge(h, x, D0, (0, -1), 349, 366, 9, 13, h.front)
    for x in (150, 185, 220, 255, 290, 326, 362, 397, 433, 468, 503, 539, 574, 610, 646, 681, 716, 751, 786): wedge(h, x, D1, (0, 1), 349, 366, 9, 13, stone)
    for d in (36, 72, 106, 140, 173, 205, 238, 271, 304, 339, 375):
        for x, o in ((X0, -1), (X1, 1)): wedge(h, x, d, (o, 0), 349, 366, 9, 13, lambda q, n: h.side(q) if abs(n.x) > .5 else stone(q, n))
    # Windows: carved frame with a scalloped arch on small columns, and a sill.
    foils = ((0, 0), (.08, .42), (.24, .78), (.5, 1))
    for top, spring, apex, foot, xs in ((380, 425, 387, 501, ((168, 265), (672, 768))), (563, 617, 575, 692, ((168, 265), (672, 768))), (768, 822, 778, 907, ((157, 245), (269, 355), (582, 668), (695, 780)))):
        rows = (top, spring, apex, foot)
        for l, r in xs: casement(h, lambda u, y: (u, y, D0-5), l, r, *rows, h.front, stone, (0, 5), (0, -1, 0), lambda a, b, y, z: h.box(a, b, y, z, D0-11, D0, stone, h.front), foils)
        for c in P:
            if c == 466.5 and top == 768: continue   # a door stands there
            casement(h, lambda u, y: (u, y, D1+5), c-48, c+48, *rows, behind, stone, (0, -5), (0, 1, 0), lambda a, b, y, z: h.box(a, b, y, z, D1, D1+11, stone, None, None, behind), foils)
        for x, o in ((X0, -1), (X1, 1)): casement(h, lambda u, y: (x+5*o, y, u), *((163, 261) if h.far and o < 0 else (156, 253)), *rows, h.side, stone, (-5*o, 0), (o, 0, 0), lambda a, b, y, z: h.box(*sorted((x, x+11*o)), y, z, a, b, stone, None, h.side), foils)
    if h.far:
        for a, b, y, z, o in ((418, 432, 824, 944, 6), (499, 513, 824, 944, 6), (415, 516, 801, 812, 10), (418, 513, 811, 826, 6), (418, 432, 943, 978, 12), (499, 513, 943, 978, 12), (415, 516, 976, h.g, 16)): h.box(a, b, y, z, D1, D1+o+(8 if y > 940 else 0), stone, None, None, h.back)
        put(h, [(432, 978, 416), (499, 978, 416), (499, 943, 416), (432, 943, 416)], h.back, (0, 1, 0))
    # Balconies: slab on four scrolled brackets, six columns, scalloped arches, lattice rails and a moulded roof.
    wear = lambda k: lambda q, n=None: h.A.face('side', [(h.w+p.y/h.s, h.g-p.z/h.s+k) for p in q])
    cover = aim(h, 243, 428, 528, 478, 299, 638, -57, 0)
    for o in (0, 192):
        def deck(q, n, o=o): return cover(q) if n.z > .3 else (dark if n.z < -.75 else h.front if n.y < -.5 else wear(9 if o == 0 else 8))(q, n)
        h.m.loft([[h.at(x, y+o, d) for x, d in ((a, c), (b, c), (b, D0), (a, D0))] for y, a, b, c in ((376, 317, 622, -41), (373, 301, 636, -55), (366, 299, 638, -57), (363, 314, 624, -44), (355, 314, 624, -44))], deck, True, flat=True)
        h.box(313, 625, 515+o, 524+o, -48, D0, stone, h.front, h.side); h.box(317, 621, 523+o, 528+o, -45, D0, stone, h.front, h.side)
        for x in (342, 426, 512, 597): h.section(x-8, x+8, [(D0, 527+o), (-38, 527+o), (-38, 533+o), (-22, 546+o), (-5, 550+o), (D0, 550+o)], h.front, stone)
        for x in (324, 342, 426, 512, 597, 614): column(h, x, -33.5, [(418+o, 7.8), (436+o, 5), (495+o, 5.6), (501+o, 7.3), (516+o, 7.3)], 5, x, caps=False)
        head = [(317, 420)]+arch(351, 415, 420, 394)+arch(436, 501, 420, 394)+arch(522, 587, 420, 394)+[(622, 420), (622, 374), (317, 374)]
        pane(h, [(x, y+o, -40) for x, y in head], (0, 12), h.front, stone, (0, -1, 0), True)
        for x, s in ((317, -1), (622, 1)):
            pane(h, [(x, y+o, d) for d, y in [(-28, 420)]+arch(-25, 1, 420, 396, foils)+[(D0, 420), (D0, 374), (-28, 374)]], (-10*s, 0), wear(6), stone, (s, 0, 0))
            h.box(*sorted((x-1*s, x-8*s)), 469+o, 516+o, -30, D0, stone, None, wear(4), None)
        for a, b in ((347, 422), (430, 508), (516, 593)): h.box(a, b, 469+o, 516+o, -38, -30, stone, h.front, None, h.front)
    # Portal: engaged columns on blocks, scalloped arch, the door behind it, one step.
    pane(h, [(366, 830, -1), (366, 752, -1), (572, 752, -1), (572, 830, -1)]+[(x, y, -1) for x, y in arch(396, 542, 830, 764)[::-1]], (0, 10), h.front, stone, (0, -1, 0), False)
    h.box(361, 577, 737, 753, -5, D0, stone, h.front)
    for x, c in ((380.5, 380.5), (557.5, 557.5)):
        column(h, x, 7, [(828, 15.5), (836, 15), (846, 11), (853, 10.5), (905, 13), (918, 9.5), (926, 13.5), (936, 11), (943, 12)], 8, c, caps=False)
        h.box(x-15.5, x+15.5, 829, 833, -9, D0, stone, h.front); h.box(x-15.5, x+15.5, 942, 970, -9, 23, stone, h.front); h.box(x-20, x+20, 968, h.g, -14, 23, stone, h.front)
    jamb = h.swatch(398, 860, 404, 930)
    for x, o in ((396, 1), (542, -1)): put(h, [(x, 976, -1), (x, 976, D0), (x, 829, D0), (x, 829, -1)], jamb, (o, 0, 0)); put(h, [(x, 976, -1), (x-14*o, 976, -1), (x-14*o, 829, -1), (x, 829, -1)], jamb, (0, -1, 0)); put(h, [(x-14*o, 976, -1), (x-14*o, 976, D0), (x-14*o, 829, D0), (x-14*o, 829, -1)], jamb, (-o, 0, 0))
    h.box(399, 539, 975, h.g, -6, 24, stone, h.front)
    base = h.swatch(1040, 945, 1140, 985, 'side')
    for a, b in ((115, 398), (540, 820)): h.box(a, b, 943, h.g, -2, 60, base, h.front, h.side)
    h.box(115, 820, 943, h.g, 24, 415, base, None, h.side, behind)
    # Terrace: tiled floor, lattice parapet, posts with balls.
    # Take two full courses between joints, avoiding the cupola shadows.
    F = 322
    slabs = lambda q, n: h.A.face('top', [(526, 273), (639, 273), (639, 215), (526, 215)])
    tiled(h, [(129, F, 14), (807, F, 14), (807, F, 397), (129, F, 397)], 5, 6, slabs, (0, 0, 1))
    rail = lambda q, n: stone(q, n) if abs(n.z) > .5 else h.front(q) if abs(n.y) > .5 else h.side(q)
    for a, b, c, d in ((X0, X1, 6, 14), (X0, X1, 397, 405), (121, 129, 10, 401), (807, 815, 10, 401)): h.box(a, b, 290, 337, c, d, rail)
    for x, d in [(x, 10) for x in (125.5, 228.5, 363, 574, 710, 811)]+[(x, 401) for x in ((125.5, 228.5, 363, 574, 710, 811) if h.far else (125.5, 320, 607, 811))]+[(x, d) for x in (125.5, 811) for d in (108, 303)]:
        s = x if x in (125.5, 228.5, 363, 574, 710, 811) else 363
        column(h, x, d, [(281, 8.7), (326, 8.7), (326.5, 11), (337, 11)], 4, s); column(h, x, d, [(267, 1), (271, 5.5), (277, 6.5), (282, 3)], 5, s, caps=False)
    # Great dome on its drum.
    X, D = 467.5, 204
    # Carry the carved drum down to the terrace without repeating its arches.
    dome = quarter(h, X, D, X, stone, dark, .96)
    def drum_paint(q, n):
        return dome([h.at(h.cx+p.x/h.s, 252+(h.g-p.z/h.s-252)*30/(F-252), p.y/h.s) for p in q], n) if min(p.z for p in q) < (h.g-282)*h.s else dome(q, n)
    N = 16
    h.m.loft([ring(h, X, D, r, y, N) for y, r in ((F, 139), (252, 138), (250, 148), (246, 148), (238, 141), (237, 133), (219, 133), (216, 136), (207, 131), (195, 131.5), (183, 130), (167, 127), (150, 119), (133, 108), (117, 94), (105, 76), (96, 57), (93, 61), (80, 33), (68, 17))], drum_paint, caps=False)
    column(h, X, D, [(10, .8), (23, 4), (30, 9.5), (37, 4), (41, 6), (52, 16), (61, 9), (68, 17)], 8, X, caps=False)
    # Four open cupolas on eight posts each, with arches, rails and a ribbed dome.
    for x, d, k, tip, foot in ((173, 55, 1, 116, 290), (760, 55, 1, 116, 290), (282, 350, .88, 123, 283), (655.5, 350, .88, 123, 283)):
        Y = lambda y: y+(tip-116)*(1-(y-116)/96) if y < 212 else y
        O = 22.5; face = facet(h, x, d, x, stone, dark); R = 40*k; warm = h.swatch(150, 201, 196, 206)
        h.m.loft([ring(h, x, d, r*k, y, 8, O) for y, r in ((F, 44), (foot, 44))], facet(h, x, d, 363, stone, dark), flat=True)
        for i in range(8): t = math.radians(O+45*i); column(h, x+R*math.cos(t), d+R*math.sin(t), [(235, 5*k), (244, 3.6*k), (foot+1, 4*k)], 4, x-18*k, caps=False)
        u = 13*k; hole = arch(x-u, x+u, 238, 219, ((0, 0), (.16, .6), (.5, 1))); high = R*math.cos(math.radians(22.5)); w = (high+2)*math.tan(math.radians(22.5))
        for i in range(8):
            a = math.radians(45*i); s, c = math.sin(a), math.cos(a); place = lambda v, y, r: (x+s*r+c*(v-x), y, d-c*r+s*(v-x))
            look = lambda q, n, s=s, c=c: h.A.face('front', [(x+(p.x/h.s+h.cx-x)*c+(p.y/h.s-d)*s, h.g-p.z/h.s) for p in q])
            pane(h, [place(v, y, high+2) for v, y in [(x-w, 238)]+hole+[(x+w, 238), (x+w, 212), (x-w, 212)]], (-3*s, 3*c), look, stone, (s, -c, 0), True, (0, len(hole)+1, len(hole)+2, len(hole)+3))
            pane(h, [place(v, y, high+2) for v, y in ((x-w, foot+1), (x-w, 267 if k == 1 else 262), (x+w, 267 if k == 1 else 262), (x+w, foot+1))], (-3*s, 3*c), lambda q, n, look=look: h.A.face('front', [(x+(p.x/h.s+h.cx-x)*c+(p.y/h.s-d)*s, min(287, h.g-p.z/h.s)) for p in q]), stone, (s, -c, 0), True, (0, 1, 3))
        h.m.loft([ring(h, x, d, r*k, Y(y), 8, O) for y, r in ((212, 44), (212, 57), (207, 59), (200, 46), (199, 44), (187, 45))], face, flat=True)
        h.m.loft([ring(h, x, d, r*k, Y(y), 10) for y, r in ((187, 40), (177, 40.5), (165, 36), (156, 28), (149, 16), (141, 5))], quarter(h, x, d, x, stone, dark, .97), caps=False)
        column(h, x, d, [(Y(116), .5), (Y(122), 3.5*k), (Y(127), 2*k), (Y(134), 7.5*k), (Y(142), 4*k)], 5, x, caps=False)
    h.solid(121, 816, 336, 0, 411); h.solid(337, 598, 200, 74, 334, 336)
    for o in (0, 192): h.solid(313, 625, 355+o, -48, 0, 528+o)
    return h

def city_gate():
    h = Hull('CityGate', 'city_gate', 'city_gate', 24, wall=1054, size=2048)
    stone, dark = h.swatch(275, 431, 700, 450), h.swatch(345, 407, 418, 419); block = h.swatch(1150, 942, 1350, 985, 'side'); X0, X1, D0, D1 = 91, 883, 3, 368; body = (X0, X1, D0, D1); foils = ((0, 0), (.08, .42), (.24, .78), (.5, 1))
    P = ((91, 203), (338, 487), (636, 771)) if h.far else ((91, 210), (338, 487), (636, 764))   # left end and middle of the three fields of the back
    def behind(q, n=None):
        """Without a back picture the back wears the side view three times, each time round its window."""
        if h.far: return h.back(q)
        m = sum(h.cx+p.x/h.s for p in q)/len(q); c = [c for a, c in P if a <= m][-1] if m >= 91 else 210; return h.A.face('side', [(min(1424, max(1056, 1246-(h.cx+p.x/h.s-c)*(1 if c < 700 else -1))), h.g-p.z/h.s) for p in q])
    skin = ledge(h, (134, 142), dark, behind)
    # Walls. Behind balcony and columns clean stone, shutters and plaster go on.
    hall = h.swatch(1066, 460, 1082, 610, 'side'); gone = [(318, 655, 180, 364, hall)]
    for a, b in ((343, 426), (444, 526), (549, 631)): gone += [(a, b, 222, 250, 0, 0), (a, a+26, 222, 250, 24, 0), (b-26, b, 222, 250, -24, 0), (a, b, 250, 309, 0, 0), (a, a+8, 250, 309, 9, 0), (b-8, b, 250, 309, -9, 0), (a, b, 309, 364, 0, -56), (a, a+8, 309, 364, 9, -56), (b-8, b, 309, 364, -9, -56)]
    facade(h, 'front', X0, X1, 179, 465, D0, gone)
    facade(h, 'front', X0, 300, 465, 957.4, D0, [(256, 300, 676, 958, across(h, 256, 60))]); facade(h, 'front', 674, X1, 465, 957.4, D0, [(674, 718, 676, 958, across(h, 674, 60))])
    for x, o in ((X0, -1), (X1, 1)): put(h, [(x, 934.4, D0), (x, 934.4, D1), (x, 179, D1), (x, 179, D0)], h.side, (o, 0, 0))
    for a, b, y, z in ((X0, 338, 179, 466), (338, 636, 179, 466), (636, X1, 179, 466), (X0, 281.5, 466, 700), (692.5, X1, 466, 700), (X0, 338, 700, 934.4), (636, X1, 700, 934.4)): put(h, [(a, z, D1), (b, z, D1), (b, y, D1), (a, y, D1)], behind, (0, 1, 0))
    put(h, [(300, 465, D0), (674, 465, D0), (674, 465, 14), (300, 465, 14)], dark, (0, 0, -1))
    for x, o in ((300, 1), (674, -1)): put(h, [(x, 958, D0), (x, 958, 14), (x, 465, 14), (x, 465, D0)], dark, (o, 0, 0))
    girth(h, body, [(180, 0), (179, 3), (171, 3), (170, 1), (150, 1), (148, 12), (145, 19), (133, 19)], skin)
    coping_ring(h, body, 133, 19, 14, (1010, 918, 1292, 951))
    girth(h, body, [(420, 0), (419, 4), (404, 4), (402, 8), (388, 8), (387, 0)], skin)
    for a, b, l in ((X0, 337.5, 1), (636.5, X1, 0)): girth(h, (a, b, D0, D1), [(675, 0), (674, 4), (659, 4), (657, 8), (643, 8), (642, 0)], skin, l=l, r=1-l)
    # Pilasters on the four corners, brackets under the cornice, base.
    for a, b in ((91, 121), (853, 883)):
        for c, d in ((0, 36), (345, 371)):
            h.box(a, b, 175, 936, c, d, stone, h.front, h.side, behind)
            for y, z in ((180, 204), (372, 389), (419, 438), (626, 644), (673, 701), (911, 936)): h.box(a-3, b+(8 if a == 91 and y == 180 else 3), y, z, c-3, d+3, stone, h.front, h.side, behind)
    for x in (138, 181, 225, 269, 705, 749, 793, 836): wedge(h, x, D0-1, (0, -1), 149, 171, 12, 11, h.front)
    for x in range(135, 850, 44): wedge(h, x, D1+1, (0, 1), 149, 171, 12, 11, h.back if h.far else stone)
    for d in (52, 90, 128, 163, 206, 241, 278, 321):
        for x, o in ((X0, -1), (X1, 1)): wedge(h, x+o, d, (o, 0), 149, 171, 12, 11, lambda q, n: h.side(q, n) if abs(n.x) > .5 else stone(q, n))
    for a, b, c, d in ((83, 135, 135, 337), (839, 889, 637, 839)):
        h.box(a, b, 934, h.g, -5, 50, block, h.front, h.side); h.box(c, d, 957, h.g, -3, 50, block, h.front)
        a, b = (83, 338) if a == 83 else (636, 889); put(h, [(a, h.g, 50), (b, h.g, 50), (b, h.g, 377), (a, h.g, 377)], h.dark, (0, 0, -1)); put(h, [(a, h.g, 377), (b, h.g, 377), (b, 934, 377), (a, 934, 377)], behind, (0, 1, 0)); tiled(h, [(a, 934, 377), (b, 934, 377), (b, 934, D1), (a, 934, D1)], 2, 1, block, (0, 0, 1))
        x, o = (a, -1) if a == 83 else (b, 1); put(h, [(x, h.g, 50), (x, h.g, 377), (x, 934, 377), (x, 934, 50)], h.side, (o, 0, 0)); k = X0 if o < 0 else X1; put(h, [(x, 934, 50), (x, 934, 377), (k, 934, 377), (k, 934, 50)], block, (0, 0, 1))
    # Windows, and the two side doors with a carved field above them.
    for rows in ((190, 250, 199, 357), (441, 500, 456, 614)):
        for l, r in ((149, 257), (717, 825)): casement(h, lambda u, y: (u, y, D0-5), l, r, *rows, h.front, stone, (0, 5), (0, -1, 0), lambda a, b, y, z: h.box(a, b, y, z, D0-12, D0, stone, h.front), foils)
    for rows in ((190, 250, 199, 357), (441, 500, 456, 614), (714, 775, 728, 888)):
        for a, c in P:
            if a == 338 and rows[0] > 190 or h.far and rows[0] > 700: continue
            casement(h, lambda u, y: (u, y, D1+5), c-54, c+54, *rows, behind, stone, (0, -5), (0, 1, 0), lambda a, b, y, z: h.box(a, b, y, z, D1, D1+12, stone, None, None, behind), foils)
        for x, o in ((X0, -1), (X1, 1)): casement(h, lambda u, y: (x+5*o, y, u), *((131, 238) if h.far and o < 0 else (140, 245)), *rows, h.side, stone, (-5*o, 0), (o, 0, 0), lambda a, b, y, z: h.box(*sorted((x, x+12*o)), y, z, a, b, stone, None, h.side), foils)
    for l, r in ((148, 250), (724, 826)): casement(h, lambda u, y: (u, y, D0-5), l, r, 695, 806, 759, 957.5, h.front, stone, (0, 5), (0, -1, 0), None, foils); h.box(l+15, r-13, 703, 750, D0-9, D0-5, stone, h.front)
    # Balcony: moulded roof, four columns, three arches, lattice rails, scrolled brackets.
    cover = aim(h, 990, 903, 1310, 963, 303, 671, -75, 3); inside = lambda q, n: h.side(q)
    def deck(q, n): return cover(q) if n.z > .3 else (dark if n.z < -.75 else h.front if n.y < -.5 else h.side)(q, n)
    h.m.loft([[h.at(x, y, d) for x, d in ((a, c), (b, c), (b, D0), (a, D0))] for y, a, b, c in ((194, 318, 655, -60), (190, 304, 669, -73), (182, 303, 671, -75), (176, 318, 655, -62), (161, 318, 655, -62))], deck, True, flat=True)
    h.box(314, 658, 363, 377, -67, D0, stone, h.front, h.side); h.box(319, 653, 376, 384, -61, D0, stone, h.front, h.side)
    for x in (338, 435, 536, 634): h.section(x-11, x+11, [(D0, 383), (-55, 383), (-54, 397), (-42, 405), (-30, 415), (-8, 420), (D0, 420)], h.front, stone)
    for x in (330, 435, 537, 642): column(h, x, -49, [(249, 11.5), (262, 9.5), (270, 8), (343, 8.6), (349, 10.5), (364, 10.5)], 6, x, caps=False)
    A = ((343, 426), (444, 526), (549, 631)); pane(h, [(x, y, -58) for x, y in [(318, 250)]+[p for a, b in A for p in arch(a, b, 250, 205)]+[(655, 250), (655, 192), (318, 192)]], (0, 16), h.front, stone, (0, -1, 0))
    for x, s in ((318, -1), (655, 1)):
        pane(h, [(x, y, d) for d, y in [(-42, 250)]+arch(-39, -1, 250, 219, foils)+[(D0, 250), (D0, 192), (-42, 192)]], (-12*s, 0), h.side, stone, (s, 0, 0)); h.box(*sorted((x-2*s, x-10*s)), 311, 364, -43, D0, stone, None, inside)
    for a, b in ((336, 429), (441, 531), (543, 636)): h.box(a, b, 311, 364, -54, -45, stone, h.front, None, h.front)
    # Portal: hood on two long scrolls, which stand on the great columns, and the carved field with the outer arch.
    hood = aim(h, 991, 903, 1309, 962, 270, 703, -69, D0)
    h.box(270, 703, 429, 452, -69, D0, lambda q, n: hood(q) if n.z > .5 else stone(q, n), h.front, h.side); h.box(277, 697, 451, 466, -62, D0, stone, h.front, h.side)
    for a, b in ((281, 307), (667, 693)): h.section(a, b, [(D0, 465), (-56, 465), (-54, 492), (-43, 508), (-32, 524), (-27, 565), (-26, 681), (D0, 681)], h.front, h.side)
    outer = [(334, 680), (330, 670), (340, 630), (352, 622), (358, 595), (374, 582), (384, 565), (411, 552), (420, 535), (450, 521), (470, 513), (487, 500)]; outer += [(974-x, y) for x, y in outer[-2::-1]]
    inner = [(343, 688), (345, 660), (360, 633), (361, 618), (375, 603), (389, 583), (419, 573), (429, 557), (456, 548), (475, 540), (487, 529)]; inner += [(974-x, y) for x, y in inner[-2::-1]]
    pane(h, [(307, 680, -8), (307, 465, -8), (667, 465, -8), (667, 680, -8)]+[(x, y, -8) for x, y in outer[::-1]], (0, 22), h.front, h.swatch(1066, 460, 1082, 610, 'side'), (0, -1, 0), False)
    # Passage: inner arch, jambs of stone blocks, the same arch on the back in its carved field.
    hole = [(338, h.g), (338, 700)]+inner+[(636, 700), (636, h.g)]
    put(h, [(300, h.g, 14), (300, 465, 14), (674, 465, 14), (674, h.g, 14)]+[(x, y, 14) for x, y in hole[::-1]], h.front, (0, -1, 0))
    for (a, y), (b, z) in zip(hole, hole[1:]):
        mid = h.at(487, 760, 0)-(h.at(a, y, 0)+h.at(b, z, 0))/2
        if abs(z-y) < 200: tiled(h, [(a, y, 14), (a, y, D1+12), (b, z, D1+12), (b, z, 14)], 3, 1, block, mid)
        else:
            for t, u, d, n in ((h.g, 934, 377, 1), (934, 700, D1, 5)): tiled(h, [(a, t, 14), (a, t, d), (a, u, d), (a, u, 14)], 2, n, block, mid)
    pane(h, [(281, 700, D1+12), (281, 465, D1+12), (693, 465, D1+12), (693, 700, D1+12)]+[(x, y, D1+12) for x, y in hole[-2:0:-1]], (0, -12), behind if h.far else h.front, stone, (0, 1, 0), False); h.box(270, 703, 429, 452, D1, D1+20, lambda q, n: aim(h, 1010, 922, 1292, 941, 270, 703, D1, D1+20)(q) if n.z > .5 else stone(q, n), None, None, behind); h.box(277, 697, 451, 466, D1, D1+16, stone, None, None, behind)
    if h.far:   # the back has no doors: half columns beside the arch, and a framed field with a carved flower on each side
        for x in (298, 676):
            column(h, x, D1-10, [(701.5, 27), (716, 21), (731, 23), (739, 19), (790, 21), (833, 24), (846, 19), (863, 25), (878, 21), (902, 26)], 10, x, caps=False)
            for w, y, z, e in ((31, 680, 702, 17), (29, 901, 950, 17), (31, 949, 959, 19), (35.5, 958, h.g, 22)): h.box(x-w, min(x+w, 700), y, z, D1-38, D1+e, stone, None, None, behind)
        for l, r in ((145, 251), (722, 829)):
            for a, b, y, z in ((l, r, 697, 706), (l, r, 745, 753), (l, r, 919, 928), (l, l+8, 706, 919), (r-8, r, 706, 919)): h.box(a, b, y, z, D1-2, D1+5, stone, None, None, behind)
            h.box(l+8, r-8, 706, 745, D1-2, D1+3, stone, None, None, behind)
    for x in (299, 675):
        column(h, x, -5, [(701.5, 27), (716, 21), (722, 20), (731, 23), (739, 19), (790, 21), (833, 24), (846, 19), (850, 21), (863, 25), (878, 21), (888, 25), (902, 26)], 10, x, caps=False)
        for w, y, z in ((31, 680, 702), (29, 901, 950), (31, 949, 959), (35.5, 958, h.g)): h.box(x-w, x+w, y, z, -5-w, 16, stone, h.front, lambda q, n, x=x: h.A.face('front', [(x+min(24, max(-24, p.y/h.s+5)), h.g-p.z/h.s) for p in q]))
        h.solid(x-35, x+35, 680, -40, 3)
    # Terrace: stone floor with its hatch, lattice parapet, posts with balls.
    floor = aim(h, 837, 620, 1468, 861, 113, 858, 21, 350); put(h, [(113, 122, 20), (859, 122, 20), (859, 122, 351), (113, 122, 351)], floor, (0, 0, 1)); h.box(160, 231, 115, 122.5, 229, 317, lambda q, n: floor(q) if n.z > .5 else h.swatch(884, 651, 930, 656, 'top')(q, n))
    rail = lambda q, n: ledge(h, (64, 69), dark, behind)(q, n) if abs(n.z) > .5 else behind(q) if n.y > .5 else h.front(q) if n.y < -.5 else h.side(q, n)
    for a, b, c, d in ((107, 866, 10, 20), (107, 866, 351, 361), (103, 113, 15, 356), (859, 870, 15, 356)): h.box(a, b, 62, 133.4, c, d, rail)
    for x in (107.5, 304.5, 666, 864):
        for d in (15, 356): column(h, x, d, [(54, 14.5), (61, 14.5), (62, 13), (119, 13), (120, 16), (134, 16)], 4, x); column(h, x, d, [(32, 1), (35, 6), (41, 8.5), (47, 6), (50, 5), (55, 10)], 7, x, caps=False)
    for a, b in ((88, 341), (632, 886)): h.solid(a, b, 506, 0, 368)
    h.solid(88, 886, 133, 0, 368, 506); h.solid(314, 658, 161, -67, 0, 384); h.solid(270, 703, 429, -69, 0, 466)
    return h

def hideout():
    h = Hull('Hideout', 'hideout', 'hideout', 6, wall=1200, size=2048)
    wood, dark, rock, moss = h.swatch(168, 640, 183, 760), h.swatch(205, 386, 300, 404), h.swatch(1360, 620, 1450, 690, 'side'), h.swatch(500, 520, 570, 531); rust, beam = h.swatch(195, 610, 235, 720), h.swatch(170, 545, 340, 554)
    X = lambda t, pts: float(np.interp(t, *zip(*pts)))
    # Rock: an uneven shell round the shed. Its outline follows both views row by row.
    left = ((180, 440), (190, 330), (215, 245), (262, 215), (300, 152), (350, 130), (400, 97), (450, 83), (500, 82), (550, 86), (600, 69), (650, 66), (725, 74), (750, 51), (800, 39), (848, 31))
    right = ((180, 642), (190, 660), (215, 766), (240, 788), (290, 834), (340, 878), (385, 902), (400, 934), (450, 949), (500, 956), (545, 976), (600, 982), (700, 979), (780, 987), (848, 994))
    fore = ((180, 150), (190, 125), (215, 104), (262, 92), (300, 88), (340, 88), (352, 108), (400, 125), (450, 126), (480, 122), (540, 150), (600, 136), (700, 130), (760, 104), (800, 68), (848, 58)); hind = ((180, 203), (240, 214), (290, 219), (304, 242), (330, 248), (430, 257), (500, 264), (590, 272), (720, 289), (848, 305))
    rows = (848, 800, 750, 705, 650, 592, 545, 500, 440, 400, 345, 300, 262, 215, 190, 180); n = 32; rings = []
    for k, y in enumerate(rows):
        a, b, c, e = (X(y, p) for p in (left, right, fore, hind)); ring_ = []
        for i in range(n):
            t = math.tau*(i+.5)/n; u, v = math.cos(t), math.sin(t); p = 2/3.5; u, v = math.copysign(abs(u)**p, u), math.copysign(abs(v)**p, v); g = 1-.026*(math.sin(i*1.2+k*.78)+1)*(0 < k < len(rows)-1)
            ring_.append(h.at((a+b)/2+u*(b-a)/2*(g if abs(v) > .9 else 1), y, (c+e)/2+v*(e-c)/2*(g if abs(u) < .97 else 1)))
        rings.append(ring_)
    # Reserve one continuous strip beside the top picture. Carry the front
    # foliage over the lip, then fade it into stone from the back elevation.
    atlas = h.A
    sx, sy, kx, ky, l, t, r, end = atlas.at['top']
    i, j = int(sx+(r-l)*kx)+14, sy
    width = atlas.size-i-5
    assert width >= 700 and j+325 < atlas.size
    d, x = np.mgrid[:320, :width]
    x = x*(1024/width)
    def sample(view, u, v):
        ox, oy, k, m, a, b, *_ = atlas.at[view]
        return atlas.rgb[(oy+(v-b)*m).astype(int), (ox+(u-a)*k).astype(int)]
    cap = sample('back', 112+x*.78, 668-d*.82)
    # Follow the outline of the arch rather than a straight line through the flowers.
    ridge = np.argmax(h.mask[:, :1024], axis=0)
    lip = np.interp(x, [96, 160, 300, 460, 580, 662, 710, 800, 876], [100, 68, 60, 64, 82, 108, 86, 94, 108])
    crest = np.interp(x, [96, 119, 146, 203, 248, 324, 443, 520, 630, 662, 740, 800, 876],
                      [426, 391, 310, 267, 219, 190, 196, 180, 184, 213, 214, 262, 346])
    edge = sample('front', np.clip(x, 93, 921), np.maximum(crest, ridge[x.astype(int)]+5)+np.abs(d-lip)*.64)
    mix = np.clip((d-lip)/40, 0, 1)[..., None]
    atlas.rgb[j:j+320, i:i+width] = edge+(cap-edge)*mix
    for name, rgb in ((h.name, h.A.rgb), (h.name+'_RMA', h.A.mask(metal=.25))):
        im = bpy.data.images[name]
        pixels = np.ones((h.A.size, h.A.size, 4), np.float32)
        pixels[:, :, :3] = rgb[::-1]
        im.pixels.foreach_set(pixels.ravel())
        im.update()
        im.pack()
    def top(q, n=None, i=i, j=j):
        return [((i+(h.cx+p.x/h.s)*width/1024)/atlas.size, 1-(j+p.y/h.s)/atlas.size) for p in q]
    h.m.edge = 0
    def flank(q, n):
        # Both the ends of the overhanging stones and the cliff behind them
        # share the elevation of the exposed side, clear of the tin shed.
        return h.A.face('side', [(1300+p.y/h.s*.61, 298+(h.g-p.z/h.s-180)*.78) for p in q])
    def stone(q, n):
        m = sum(q, V())/len(q)/h.s
        if n.z > .58 and m.y < 223: return top(q)
        if abs(n.x) > .56 and n.z < .56: return flank(q, n)
        if m.y > (X(h.g-m.z, fore)+X(h.g-m.z, hind))/2: return h.back(q)
        if h.g-m.z < 370: return top(q) if n.z > .4 else h.A.face('back', [(125+(p.x/h.s+h.cx)*.74, 283+(h.g-p.z/h.s)*.67) for p in q])
        return h.front(q)
    h.m.loft(rings, stone, caps=False)
    h.m.face(rings[0][::-1], h.dark, True)
    h.m.face(rings[-1], top)
    h.m.edge = .45
    # The back is a heap of big round boulders: each stands out of the shell where the back picture draws it.
    shell = BVHTree.FromPolygons(h.m.v, h.m.f)
    def skin(x, y): hit = shell.ray_cast(h.at(x, y, 2000), V((0, -1, 0)))[0]; return 200 if hit is None else (hit.y-h.at(x, y, 0).y)/h.s
    for x, y, w, z, t in ((474, 310, 172, 88, -14), (278, 465, 136, 100, -12), (668, 384, 118, 78, -28), (738, 468, 96, 86, -40), (464, 588, 172, 134, -22), (810, 596, 118, 108, -20), (214, 700, 104, 94, 6), (654, 740, 112, 72, 10), (372, 772, 96, 74, -8), (488, 798, 122, 50, 0), (248, 334, 62, 60, 0), (850, 812, 88, 34, 0), (152, 812, 54, 34, 0)):
        x = 1025-x; t = math.radians(-t); loop = []
        for k, o in ((1, -6), (.82, 9), (.5, 17)):
            loop.append([(lambda u, v: h.at(u, v, skin(u, v)+o))(x+k*(w*math.cos(a)*math.cos(t)-z*math.sin(a)*math.sin(t)), min(h.g, max(186, y-k*(w*math.cos(a)*math.sin(t)+z*math.sin(a)*math.cos(t))))) for a in (math.tau*i/10 for i in range(10))])
        for a, b in zip(loop, loop[1:]):
            for i in range(10): j = (i+1) % 10; f = [a[i], b[i], b[j], a[j]]; h.m.face(f if (f[1]-f[0]).cross(f[2]-f[0]).y > 0 else f[::-1], lambda q, n: h.back(q), False)
        put(h, [((p.x/h.s+h.cx), h.g-p.z/h.s, p.y/h.s) for p in loop[0]], h.dark, (0, -1, 0)); f = loop[-1]; h.m.face(f if (f[1]-f[0]).cross(f[2]-f[0]).y > 0 else f[::-1], lambda q, n: h.back(q), False)
    cliff = lambda q, n: h.side([p+V((0, 110*h.s, 0)) for p in q], n)   # rock further back, where the side views do not show the shed
    h.m.edge = 0
    # Long boulder that hangs over the shed like an arch, and three smaller ones on the right.
    def boulder(spans, near, far, view='front'):   # spans: (column, upper row, lower row)
        loop = []
        for x, y, z in spans:
            m, w = z-y, X(x, near); loop.append([h.at(x, r_, d) for d, r_ in ((far, y+10), (w+60, y+2), (w+34, y), (w+16, y+.07*m), (w+5, y+.21*m), (w, y+.44*m), (w+3, y+.72*m), (w+10, y+.90*m), (w+24, z), (far, z))])
        def wrap(q, n):
            if abs(n.x) > .999: return flank(q, n)
            if abs(n.x) > .55 and n.y > -.36 and max(p.y/h.s for p in q) > 135:
                return flank(q, n)
            if n.z < -.6 or n.y > .5: return rock(q, n)
            if all(p.y/h.s >= X(h.cx+p.x/h.s, near)+33 for p in q): return top(q)
            return [h.A.uv('front', h.cx+p.x/h.s, max(h.g-p.z/h.s, ridge[round(h.cx+p.x/h.s)]+5)) for p in q]
        h.m.loft(loop, wrap)
    boulder([(96, 426, 452), (104, 407, 459), (119, 391, 457), (130, 343, 453), (146, 310, 449), (161, 295, 445), (203, 267, 428), (228, 250, 415), (248, 219, 404), (280, 201, 391), (324, 190, 376), (360, 189, 362), (400, 192, 346), (443, 196, 331), (483, 183, 315), (520, 180, 302), (552, 187, 296), (604, 181, 284), (630, 184, 277), (651, 196, 268), (662, 213, 256)], ((101, 66), (160, 34), (300, 26), (460, 30), (580, 48), (662, 74)), 170)
    boulder([(652, 212, 270), (690, 207, 273), (740, 214, 272), (772, 240, 262)], ((652, 66), (700, 52), (772, 70)), 170)
    boulder([(714, 276, 354), (760, 262, 352), (800, 262, 340), (822, 296, 322)], ((714, 66), (770, 54), (822, 76)), 170)
    boulder([(752, 352, 386), (790, 322, 416), (840, 318, 446), (876, 346, 452)], ((752, 74), (820, 58), (876, 74)), 180)
    h.m.edge = .45
    # Boulders at the foot of both wings.
    def lump(x0, x1, y, d0, d1):
        a, b, c, e = (x0+x1)/2, (x1-x0)/2, (d0+d1)/2, (d1-d0)/2; h.m.loft([[h.at(a+b*r_*math.cos(t), z, c+e*r_*math.sin(t)) for t in (math.tau*(i+.5)/8 for i in range(8))] for z, r_ in ((h.g, 1.05), (y+.55*(h.g-y), 1), (y+.18*(h.g-y), .8), (y, .42))], lambda q, n: rock(q, n) if n.z > .7 or n.y > .5 else cliff(q, n) if abs(n.x) > .7 else h.front(q), flat=False)
    for v in ((36, 112, 742, 20, 110), (64, 132, 812, -6, 60), (98, 170, 768, 4, 70), (892, 948, 742, 18, 100), (905, 986, 768, 30, 140)): lump(*v)
    # Shed: front wall of tin and boards, side walls, stone base. Behind posts and braces the tin goes on.
    clean = [(340, 382, 535, 592, 0, 92), (382, 414, 535, 770, -30, 0), (382, 414, 535, 592, -30, 92), (414, 458, 530, 558, 48, 0), (596, 641, 530, 558, -48, 0), (641, 668, 535, 770, 24, 0), (641, 668, 535, 592, 24, 90), (668, 708, 535, 586, 0, 66)]
    facade(h, 'front', 166, 886, 534, 792, 12, [p for p in clean])
    for x, o, u, v in ((166, -1, 541, 507), (886, 1, 521, 497)):
        for (d, y), (e, z) in (((2, u), (70, v)), ((70, v), (136, 474)), ((136, 474), (185, 474))): put(h, [(x, 800, d), (x, 800, e), (x, z, e), (x, y, d)], h.side, (o, 0, 0))
    put(h, [(166, 800, 185), (886, 800, 185), (886, 474, 185), (166, 474, 185)], dark, (0, 1, 0)); put(h, [(346, 545, 175), (700, 545, 175), (700, 285, 175), (346, 285, 175)], dark, (0, 1, 0))   # inside the rock
    for a, b, y, d, e, z, o in ((166, 886, 536, 12, 136, 474, 1), (166, 886, 474, 136, 185, 474, 1), (346, 700, 545, 11, 175, 545, -1), (346, 700, 344, 5.5, 112, 285, 1), (346, 700, 285, 112, 175, 285, 1)): put(h, [(a, y, d), (b, y, d), (b, z, e), (a, z, e)], h.dark if a == 166 or o < 0 or d >= 112 else (lambda q, n: h.A.face('top', [(227+(h.cx+p.x/h.s-345)/367*304, 778-min(100, max(0, p.y/h.s+24))/132*74) for p in q])), (0, 0, o))
    put(h, [(346, 358, 6), (700, 358, 6), (700, 344, 6), (346, 344, 6)], dark, (0, -1, 0))
    for a, b, y in ((160, 217, 787), (217, 383, 792), (667, 838, 795), (836, 906, 787)): h.box(a, b, y, h.g, -16 if y == 787 else -8, 130, h.swatch(230, 800, 290, 840), h.front, h.side)
    for x in (176, 876): h.box(x-11, x+11, 536, 788, 0, 21, wood, h.front, h.side)
    h.box(164, 347, 543, 556, -7, 12, beam, h.front); h.box(745, 868, 524, 541, -7, 12, beam, h.front); h.box(665, 866, 721, 735, 3, 13, beam, h.front); h.box(739, 754, 735, 796, 4, 13, wood, h.front)
    # Wing roofs of tin sheets that rise to the rock, with boards above them.
    sheets = lambda l, t, r_, b, x0, x1: aim(h, l, 512+t, r_, 512+b, x0, x1, -12, 134)
    for x0, x1, a, b, paint in ((160, 348, 478, 412, sheets(82, 275, 208, 376, 160, 348)), (700, 890, 440, 474, sheets(530, 282, 658, 376, 700, 890))):
        f = 541 if x0 == 160 else 523; near, far = [(x0, f, -12), (x1, f, -12)], [(x1, b, 134), (x0, a, 134)]; put(h, near+far, paint, (0, -.5, 1)); low = [(x, y+5, d) for x, y, d in near+far]; put(h, low, dark, (0, .5, -1))
        for i, o in enumerate(((0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0))): put(h, [(near+far)[i], (near+far)[(i+1) % 4], low[(i+1) % 4], low[i]], beam, o)
    h.timber((144, 462, 108), (347, 403, 108), 15, lambda q, n: h.front(q) if n.y < -.5 else beam(q, n)); pane(h, [(164, 483, 121), (346, 425, 121), (346, 320, 121), (200, 392, 121)], (0, 6), h.front, dark, (0, -1, 0))
    pane(h, [(698, 447, 120), (850, 470, 120), (850, 440, 120), (760, 325, 120), (698, 262, 120)], (0, 6), h.front, dark, (0, -1, 0)); h.box(711, 830, 449, 458, 111, 122, beam, h.front)
    # Loft with lattice windows under its own tin roof.
    put(h, [(346, 466, 6), (700, 466, 6), (700, 358, 6), (346, 358, 6)], h.front, (0, -1, 0)); tiled(h, [(346, 532, 11), (700, 532, 11), (700, 466, 6), (346, 466, 6)], 3, 1, dark, (0, -1, 0))
    for x, o in ((346, -1), (700, 1)): put(h, [(x, 545, 6), (x, 545, 175), (x, 285, 175), (x, 285, 112), (x, 344, 6)], lambda q, n: h.A.face('side', [(h.w+min(104, p.y/h.s), max(392, h.g-p.z/h.s)) for p in q]), (o, 0, 0))
    for a, b, y, z in ((346, 368, 372, 466), (418, 436, 358, 469), (606, 625, 358, 469), (677, 700, 372, 466)): h.box(a, b, y, z, -8, 7, wood, h.front, h.side)
    h.box(346, 712, 359, 376, -5, 7, beam, h.front); h.box(346, 700, 446, 461, -5, 7, beam, h.front); h.box(316, 354, 359, 374, -12, 40, beam, h.front); h.box(640, 715, 346, 360, -26, 0, beam, h.front)
    lid, slope = aim(h, 227, 512+192, 531, 512+266, 345, 712, -24, 108), lambda y: -24+(357-y)*124/70
    line = [(346, 357), (712, 357), (712, 283), (650, 283), (540, 301), (430, 326), (346, 349)]; put(h, [(x, y, slope(y)) for x, y in line], lambda q, n: lid(q), (0, -.4, 1)); put(h, [(x, y+5, slope(y)) for x, y in line], dark, (0, .4, -1))
    for i in range(len(line)): (x, y), (z, w) = line[i-1], line[i]; m = V((536*h.s, 40*h.s, 0)); put(h, [(x, y, slope(y)), (z, w, slope(w)), (z, w+5, slope(w)), (x, y+5, slope(y))], rust, h.at((x+z)/2, 0, (slope(y)+slope(w))/2)-h.at(560, 0, 40))
    # Canopy of three sheets over the door, on two posts with braces and stone feet.
    fall = lambda y: -(y-462)*122/65; roof = aim(h, 222, 848, 518, 921, 318, 742, -122, 0)
    for a, b, c, e, y in ((340, 474, 317, 476, 523), (474, 572, 476, 573, 511), (572, 726, 573, 742, 527)):
        q = [(c, y, fall(y)), (e, y, fall(y)), (b, 462, 0), (a, 462, 0)]; put(h, q, lambda p, n: roof(p), (0, -.4, 1)); u = [(x, z+5, d) for x, z, d in q]; put(h, u, dark, (0, .4, -1))
        for i, o in enumerate(((0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0))): put(h, [q[i], q[(i+1) % 4], u[(i+1) % 4], u[i]], rust, o)
    h.box(328, 735, 511, 526, -90, -76, beam, h.front); h.box(330, 735, 484, 500, -36, -22, beam)
    for x in (345, 395, 525, 654, 716): h.timber((x, 481, 0), (x, 534, -100) if x != 525 else (x, 521, -78), 9, wood)
    for x, k in ((395, 1), (654, -1)):
        h.box(x-8, x+8, 494, 774, -37, -21, wood, h.front, lambda q, n: h.A.face('side', [(1172+p.y/h.s+29, max(632, h.g-p.z/h.s)) for p in q])); h.box(x-10, x+10, 598, 618, -39, -19, wood, h.front)
        h.box(x-14, x+15, 771, 812, -46, -14, h.swatch(230, 800, 290, 840), h.front, h.side); h.box(x-20, x+20, 810, h.g, -53, -8, h.swatch(230, 800, 290, 840), h.front, h.side)
        for o in (-1, 1): h.timber((x+6*o, 592, -29), (x+58*o, 496, -29), 14, lambda q, n: wood(q, n))
        h.timber((x, 622, -32), (x, 520, -84), 12, wood); h.timber((x, 592, 4), (x, 530, -30), 11, wood)
        h.solid(x-15, x+15, 512, -45, -14, h.g)
    # Close the soffits of the shed, the loft and the narrow lean-to.
    put(h, [(346, 532, 11), (700, 532, 11), (700, 545, 11), (346, 545, 11)], dark, (0, -1, 0))
    for d0, d1 in ((2, 70), (70, 136), (136, 185)):
        put(h, [(166, 800, d0), (886, 800, d0), (886, 800, d1), (166, 800, d1)], h.dark, (0, 0, -1))
    put(h, [(166, 800, 2), (886, 800, 2), (886, 792, 12), (166, 792, 12)], dark, (0, -1, 0))
    put(h, [(112, 592, 24), (166, 566, 24), (166, 592, 160), (112, 592, 160)], beam, (0, 0, 1))
    # Door with its frame and step, two shuttered windows.
    for a, b, y, z in ((405, 428, 574, 828), (622, 645, 574, 828), (405, 645, 556, 576)): h.box(a, b, y, z, 2, 13, wood, h.front)
    h.box(520, 533, 577, 827, 7, 13, wood, h.front); h.box(413, 638, 827, h.g, -12, 14, h.swatch(425, 830, 520, 846), h.front); put(h, [(383, h.g, 12), (667, h.g, 12), (667, 792, 12), (383, 792, 12)], lambda q, n: h.A.face('front', [(min(622, max(430, h.cx+p.x/h.s)), min(824, h.g-p.z/h.s)) for p in q]), (0, -1, 0))
    for y in (604, 687, 774):
        for a, b in ((428, 519), (534, 623)): h.box(a, b, y, y+13, 8, 13, h.swatch(450, 606, 500, 614), h.front)
    for l, r_, y, z in ((237, 350, 581, 671), (697, 810, 585, 673)):
        for a, b, c, e, o in ((l, r_, y, y+9, 0), (l, r_, z, z+9, 0), (l+5, l+16, y+9, z, 4), (r_-17, r_-6, y+9, z, 4)): h.box(a, b, c, e, o, 13, wood, h.front)
        for i in range(7): c = y+15+i*(z-y-14)/7; put(h, [(l+16, c+7, 6), (r_-17, c+7, 6), (r_-17, c, 11), (l+16, c, 11)], h.front, (0, -1, .5)); put(h, [(l+16, c+7, 6), (r_-17, c+7, 6), (r_-17, c+7, 12), (l+16, c+7, 12)], dark, (0, 0, -1))
    # Lean-to on the left: boards, posts, a brace and its sloping plank.
    put(h, [(112, 802, 24), (166, 802, 24), (166, 566, 24), (112, 592, 24)], h.front, (0, -1, 0)); tiled(h, [(112, 802, 24), (112, 802, 160), (112, 592, 160), (112, 592, 24)], 2, 4, h.swatch(668, 742, 735, 790), (-1, 0, 0)); put(h, [(112, 802, 160), (166, 802, 160), (166, 592, 160), (112, 592, 160)], dark, (0, 1, 0)); put(h, [(112, 802, 24), (166, 802, 24), (166, 802, 160), (112, 802, 160)], dark, (0, 0, -1))
    h.box(112, 126, 592, 774, 6, 24, wood, h.front); h.box(126, 166, 627, 641, 12, 24, beam, h.front); h.box(126, 166, 743, 757, 12, 24, beam, h.front); h.timber((127, 736, 16), (166, 654, 16), 11, wood)
    h.push([(102, 594), (172, 559), (172, 570), (104, 606)], 0, 160, back=True, sides=beam, top=lambda q, n: [h.A.uv('front', 668+min(160, max(0, p.y/h.s))*70/160, 740+(p.x/h.s+h.cx-102)*50/72) for p in q] if n.z > .5 else beam(q, n), under=dark)
    # The climbing flowers follow the rock surface itself. Tufts use deep green leaves.
    leaf = h.swatch(390, 245, 399, 254)
    for x, y, d, r_, z in ((303, 806, -10, 26, 34), (140, 838, -8, 30, 24), (98, 782, 16, 24, 32), (697, 838, -12, 24, 20), (827, 798, -10, 18, 16), (912, 812, 14, 26, 50), (910, 716, 115, 22, 44), (122, 560, 134, 34, 40), (941, 625, 155, 30, 24)): leaves(h, x, y, d, 6, r_, z, leaf, .5, x*.37)
    for d, y, r_, z in ((198, 440, 44, 50), (118, 838, 38, 44), (143, 700, 26, 44)): leaves(h, X(y, right)-6, y, d, 7, r_, z, leaf, .4)
    h.solid(166, 886, 460, 0, 120); h.solid(346, 700, 290, 0, 110, 460); h.solid(60, 975, 300, 100, 285); h.solid(200, 800, 180, 100, 240, 300)
    for a, b in ((40, 166), (886, 985)): h.solid(a, b, 620, 20, 110)
    return h

def village_house():
    h = Hull('VillageHouse', 'village_house', 'village_house', 5.2, wall=1150)
    wood, dark = h.swatch(331, 492, 350, 632), h.swatch(150, 421, 215, 429); stone = h.swatch(76, 684, 304, 746); lime = h.swatch(196, 453, 296, 470); plaster = h.swatch(1246, 378, 1390, 440, 'side'); xs = (105, 338, 586, 820)
    front, far, cap = aim(h, 48, 188, 720, 408, 32, 892, -176, 165), aim(h, 48, 33, 720, 166, 32, 892, 165, 357), aim(h, 44, 163, 726, 191, 32, 892, 152, 180)
    # Roof: parallel gable ends, with a gentler slope over the porch.
    ridge, bend, eave, rear_eave = (32, 892, 282, 165), (32, 892, 366, 28), (32, 892, 431, -176), (32, 892, 398, 357)
    edge = lambda q, n: h.side(q) if abs(n.x) > .3 else moved(h, 0, -43 if n.y < 0 else -10)(q)
    grain = h.swatch(1040, 442, 1149, 461, 'side')
    def boards(q, n):
        return h.A.face('side', [(1040, 442), (1149, 442), (1149, 461), (1040, 461)])
    for a, b in ((ridge, bend), (bend, eave), (ridge, rear_eave)):
        o = (0, -1, 0) if b is not rear_eave else (0, 1, 0)
        put(h, [(b[0], b[2], b[3]), (b[1], b[2], b[3]), (a[1], a[2], a[3]), (a[0], a[2], a[3])], front if o[1] < 0 else far, (0, 0, 1))
        low = [(p[0], p[2]+18, p[3]) for p in (a, b)], [(p[1], p[2]+18, p[3]) for p in (a, b)]
        if b is eave:
            tiled(h, [low[0][1], low[1][1], low[1][0], low[0][0]], 6, 5, boards, (0, 0, -1))
        else:
            for l, r in ((32, 112), (806, 892)):
                tiled(h, [(l, b[2]+18, b[3]), (r, b[2]+18, b[3]), (r, a[2]+18, a[3]), (l, a[2]+18, a[3])], 1, 7, boards, (0, 0, -1))
            put(h, [(112, b[2]+18, b[3]), (806, b[2]+18, b[3]), (806, a[2]+18, a[3]), (112, a[2]+18, a[3])], wood, (0, 0, -1))
        for i, side in ((0, -1), (1, 1)): put(h, [(a[i], a[2], a[3]), (b[i], b[2], b[3]), (b[i], b[2]+18, b[3]), (a[i], a[2]+18, a[3])], moved(h, 0, 9 if b is eave else 0, 'side'), (side, 0, 0))
        if b is not bend: put(h, [(b[0], b[2], b[3]), (b[1], b[2], b[3]), (b[1], b[2]+18, b[3]), (b[0], b[2]+18, b[3])], (lambda q, n: h.back(q)) if h.far and b is rear_eave else edge, o)
    h.m.tube([h.at(x, 284, 167) for x in (32, 892)], 13*h.s, 6, lambda q, n: h.side(q, n) if abs(n.x) > .9 else cap(q) if n.z > .4 else h.A.face('front', [(112+(h.cx+p.x/h.s-32)*.8, h.g-p.z/h.s) for p in q]))
    # A solid verge rafter on each end follows the change of pitch at the porch.
    path = [(-171, 446), (28, 381), (165, 297), (352, 410)]
    def verge(q, n):
        return h.A.face('side', [(1150+p.y/h.s, h.g-p.z/h.s+(10 if p.y < 28*h.s else 0)) for p in q])
    for x in (53, 871):
        h.section(x-8, x+8, path+[(d, y+16) for d, y in reversed(path)], grain, verge)
    # Walls. The spots behind posts and pots go on with the wall beside them.
    facade(h, 'front', 112, 806, 392, 680, 0, [(112, 125, 441, 680, 14, 0), (112, 212, 600, 680, 100, 0), (314, 338, 441, 680, 47, 0), (338, 362, 441, 680, 23, 0), (560, 586, 441, 680, -19, 0), (586, 612, 441, 680, -45, 0), (672, 732, 592, 680, -60, 0), (732, 806, 592, 680, -121, 0), (792, 806, 441, 592, -14, 0),
        (112, 806, 392, 441, plaster), *((x-26, x+26, 441, 484, plaster) for x in xs)])
    for x in (112, 806):
        facade(h, 'side', 0, 310, 412, 680, x)
        put(h, [(x, 412, 0), (x, 412, 310), (x, 387, 310), (x, 299, 165), (x, 392, 0)], h.side, (x-459, 0, 0))
    rear(h, 112, 806, 387, 680, 310, 2, 6, 306)
    for a, b, y, z, d in ((190, 299, 450, 470, -7), (194, 296, 578, 590, -7), (628, 737, 450, 470, -7), (631, 733, 578, 590, -7), (386, 541, 443, 466, -8)): h.box(a, b, y, z, d, 1, lime, h.front)
    for a, b in ((389, 411), (516, 538)): h.box(a, b, 466, 680, -6, 1, h.swatch(391, 500, 409, 640), h.front)
    for x, o in ((112, -1), (806, 1)):
        for y, z in ((446, 467), (583, 596)): h.box(min(x, x+7*o), max(x, x+7*o), y, z, 90, 208, lime, None, h.side)
    for a, b in ((225, 354), (572, 704)) if h.far else ():
        for y, z in ((444, 463), (567, 580)): h.box(a, b, y, z, 309, 317, lime, None, None, h.back)
    # Beams and purlins reach out under the tiles.
    h.box(46, 878, 426, 447, -132, -108, dark, moved(h, 0, -15))
    for y, d in ((351, 80), (310, 165), (350, 238), (388, 300)): h.box(53, 871, y, y+18, d-8, d+8, grain)
    for x in xs:
        h.box(x-7, x+7, 432, 450, -112, 2, grain)
        column(h, x, -120, [(441, 26), (460, 24), (464, 16), (636, 15), (652, 20), (680, 24)], sample=x)
        h.solid(x-15, x+15, 418, -135, -105, 678)
    # Water jars on the porch.
    for x, d, top, r, neck in ((173, -52, 601, 34, 21), (697, -62, 628, 22, 15), (753, -50, 595, 35, 22)):
        z = 678-top; column(h, x, d, [(top, neck), (top+.08*z, neck), (top+.36*z, r), (top+.62*z, r*.92), (680, r*.55)], 6 if r < 30 else 8, x, caps=False)
        h.m.face([h.at(x+neck*math.cos(t), top+3, d+neck*math.sin(t)) for t in (i*math.tau/6 for i in range(6))], h.dark, True)
    plinth(h, 66, 862, 678, h.g, -162, 322, above(h, 746), h.side, stone, 4, 1, (112, 806, 0, 310))
    h.solid(93, 835, 407, 0, 310, 678); h.solid(66, 862, 678, -162, 322)
    for i in range(3):
        y, a, b = 679+i*24.7, (369, 366, 360)[i], (556, 561, 567)[i]
        h.box(a, b, y, h.g, -162-46*(i+1)/3, -160, stone, h.front)
        h.solid(360, 567, y, -162-46*(i+1)/3, -162-46*i/3)
    return h

def hill_lodge():
    h = Hull('HillLodge', 'hill_lodge', 'hill_lodge', 8.2, wall=1155)
    wood, plank = h.swatch(92, 452, 111, 512), h.swatch(75, 531, 600, 544); tile, stone = h.swatch(124, 176, 800, 183), h.swatch(75, 838, 350, 882); sand = h.swatch(170, 749, 296, 758)
    # Tiles on four slopes, steep to the front and long to the back, on a wooden fascia.
    hip(h, (31, 936, -133, 350, 297), (97, 868, -80, 180), 9, (h.front, h.side, aim(h, 37, 580, 733, 852, 31, 936, -80, 350), h.side), plank, (306, 306), tile, 9, (4, 8))
    for x in (105, 859):
        h.box(x-15, x+15, 172, 190, -94, -66, h.front, h.front, h.side); column(h, x, -80, [(141, 2), (152, 8), (160, 4), (166, 9), (173, 9)], 7, x)
    def tail(c, wide, foot, view):   # end of a rafter under the eave, with its longer corbel at the posts
        w = wide/2; f = h.front if view == 'front' else h.side
        for o in ((0,) if view == 'front' else (1, -1)):
            p = (lambda k, y, e: (c+w*k, y, -128+e)) if view == 'front' else (lambda k, y, e: (483.5+o*(446-e), y, c+w*k)); n = (0, -1, 0) if view == 'front' else (o, 0, 0)
            put(h, [p(-1, 305, 0), p(1, 305, 0), p(1, foot, 0), p(-1, foot, 0)], f, n); put(h, [p(-1, foot, 0), p(1, foot, 0), p(1, foot, 32), p(-1, foot, 32)], wood, (0, 0, -1))
            for k in (-1, 1): put(h, [p(k, 305, 0), p(k, 305, 32), p(k, foot, 32), p(k, foot, 0)], wood, (0, k, 0) if view == 'side' else (k, 0, 0))
    for x in (44, 69, 128, 148, 180, 225, 266, 301, 383, 405, 436, 482, 517, 562, 583, 665, 699, 738, 784, 816, 838, 895, 920): tail(x, 10, 317, 'front')
    for d in (-122, -65, -30, 38, 62, 95, 133, 206, 231, 258): tail(d, 10, 317, 'side')
    # Upper room of painted boards. Boards and shutters go on behind posts, arches and rail.
    up, low = 76, -67
    near = [(90, 876, 304, 378, 0, up), (90, 876, 458, 528, 0, low)]
    for a, b, dx in ((179, 233, -60), (233, 287, -114), (412, 460, -50), (460, 508, -98), (508, 552, -146), (680, 716, -40), (716, 752, -76), (752, 788, -112)): near.append((a, b, 304, 357, dx, up))
    for a, b, dx in ((179, 233, -60), (233, 287, -114), (680, 716, -40), (716, 752, -76), (752, 788, -112)): near.append((a, b, 490, 528, dx, low))
    for a, b in ((179, 287), (680, 788)): near.append((a, b, 458, 490, 0, -32))
    for a, b, dx in ((90, 116, 29), (328, 358, -35), (608, 638, 30), (849, 876, -32)): near += [(a, b, 304, 378, dx, up), (a, b, 378, 458, dx, 0), (a, b, 458, 528, dx, low)]
    facade(h, 'front', 90, 876, 304, 528, 0, near)
    for x in (90, 876): facade(h, 'side', 0, 290, 304, 528, x, [(20, 96, 304, 333, 0, 28), (96, 151, 304, 333, -75, 28), (151, 207, 304, 333, 62, 28), (207, 268, 304, 333, 0, 28), (268, 290, 304, 333, 0, 30)])
    rear(h, 90, 876, 304, 528, 290, 3, 21, 289)
    for a, b in ((174, 292), (675, 793)): h.box(a, b, 489, 497, -8, 1, plank)
    for x, o in ((90, -1), (876, 1)): h.box(*sorted((x, x+8*o)), 476, 486, 93, 210, plank, None, h.side)
    if h.far:   # ledges, brackets, door frame and bushes of the back picture
        for a, b, y, z in ((670, 794, 477, 488), (422, 546, 477, 488), (174, 298, 477, 488)): h.box(a, b, y, z, 289, 298, plank, None, None, h.back)
        for a, b in ((669, 799), (170, 300)): h.box(a, b, 749, 762, 289, 299, sand, None, None, h.back)
        for a, b, y, z, o in ((412, 558, 632, 652, 10), (415, 438, 651, 835, 7), (531, 554, 651, 835, 7)): h.box(a, b, y, z, 289, 290+o, sand, None, None, h.back)
        for x in (105, 865): wedge(h, x, 290, (0, 1), 306, 378, 14, 46, wood)
        for x in (170, 217, 260, 302, 345, 387, 430, 470, 512, 554, 597, 640, 682, 725, 767, 810): wedge(h, x, 290, (0, 1), 306, 318, 10, 40, wood)
        for x in (105, 182, 272, 347, 430, 541, 624, 700, 785, 865): wedge(h, x, 290, (0, 1), 544, 584, 20, 14, wood)
        for spans in ([(752, 826, 842), (775, 792, 859), (800, 752, 865), (836, 732, 867)], [(768, 642, 662), (790, 622, 687), (815, 602, 702), (836, 582, 705)], [(768, 319, 337), (790, 297, 362), (815, 262, 377), (836, 257, 377)], [(775, 127, 192), (800, 105, 232), (836, 101, 257)]): bush(h, 'back', spans, [(700, 290), (900, 290)], 13, 1)
    # Balcony: posts with turned middles, arches, rails with lattice.
    for x in (102, 342, 623, 863):
        column(h, x, -93, [(305, 12), (378, 12)], sample=x, caps=False); column(h, x, -93, [(377, 12), (386, 12), (393, 8), (396, 10), (418, 9), (440, 11), (450, 11)], 6, x, caps=False)
        column(h, x, -93, [(449, 12), (516, 12), (517, 15), (528, 15)], sample=x)
        put(h, [(x-9, 333, -106), (x+9, 333, -106), (x+9, 305, -114), (x-9, 305, -114)], h.front, (0, -1, 0)); put(h, [(x-9, 333, -106), (x+9, 333, -106), (x+9, 333, -95), (x-9, 333, -95)], wood, (0, 0, -1))
        for k in (-9, 9): put(h, [(x+k, 305, -114), (x+k, 305, -95), (x+k, 333, -95), (x+k, 333, -106)], wood, (k, 0, 0))
    foils = ((0, 0), (.06, 0), (.09, .22), (.17, .5), (.27, .62), (.35, .82), (.43, .84), (.5, 1)); curve = lambda l, r_, y, z: [(l, 317)]+arch(l, r_, y, z, foils)+[(r_, 317)]
    h.box(90, 876, 304, 318, -101, -85, plank)
    for a, b in ((113, 332), (354, 612), (634, 852)): h.push(curve(a, b, 374, 329), -97, -89, back='front', sides=wood, top=wood, under=wood)
    for x in (102, 863):
        h.box(x-8, x+8, 304, 318, -86, 0, plank); h.section(x-4, x+4, curve(-82, 0, 374, 330), wood)
        h.box(x-6, x+6, 458, 469, -82, 0, plank, None, h.side); h.box(x-3, x+3, 469, 516, -82, 0, wood, None, h.side); h.box(x-6, x+6, 515, 528, -82, 0, plank, None, h.side)
    for a, b in ((113, 331), (353, 612), (634, 852)):
        h.box(a, b, 458, 469, -99, -87, plank, h.front, None, h.front); h.box(a, b, 469, 516, -96, -90, wood, h.front, None, h.front); h.box(a, b, 515, 528, -99, -87, plank, h.front, None, h.front)
    plinth(h, 72, 892, 527, 546, -113, 306, h.front, h.side, plank, 2, 6, (90, 876, 0, 290), 14)
    # Stone house. Stones go on behind brackets, columns and arch.
    big, small = (104, 343, 621, 859), (181, 267, 427, 538, 697, 784)
    clean = [(x-16, x+16, 544, 611, 34 if x < 800 else -34, 0) for x in big]+[(x-13, x+13, 544, 585, 28, 0) for x in small]+[(369, 410, 666, 828, -42, -28), (558, 598, 666, 828, 42, -28), (369, 598, 576, 600, h.dark)]
    facade(h, 'front', 90, 876, 544, 836, -54, clean)
    for x in (90, 876): facade(h, 'side', -54, 290, 544, 836, x, [(-54, -40, 544, 612, 14, 60)]+[(d-13, d+13, 544, 584, 28 if d < 260 else -28, 0) for d in (8, 85, 174, 266)])
    rear(h, 90, 876, 544, 836, 290, 2, -38, 289); put(h, [(90, 544, -54), (876, 544, -54), (876, 544, 290), (90, 544, 290)], h.dark, (0, 0, 1))
    for x in big: h.section(x-12, x+12, [(-104, 544), (-53, 544), (-53, 608), (-66, 607), (-76, 588), (-92, 571), (-104, 558)], h.front, h.side)
    for x in small: wedge(h, x, -54, (0, -1), 544, 582, 20, 30, h.front)
    for d in (8, 85, 174, 266):
        for x, o in ((90, -1), (876, 1)): wedge(h, x, d, (o, 0), 544, 582, 20, 13, wood)
    for a, b in ((168, 298), (668, 798)): h.box(a, b, 747, 759, -64, -53, sand, h.front)
    for x, o in ((90, -1), (876, 1)): h.box(*sorted((x, x+8*o)), 747, 759, 77, 200, sand, None, h.side)
    # Door with its stone arch on two columns, planters round the house, steps.
    gate = [(375, 668), (375, 586), (593, 586), (593, 668), (560, 668), (555, 658), (549, 640), (533, 624), (516, 615), (499, 608), (484, 596), (469, 608), (452, 615), (435, 624), (419, 640), (413, 658), (408, 668)]
    h.push(gate, -72, -53, back=False, sides=sand, top=sand, under=sand); h.box(371, 595, 578, 587, -77, -53, sand, h.front)
    for x in (389, 577): column(h, x, -69, [(666, 18), (674, 18), (684, 13), (694, 11), (772, 13), (788, 13), (797, 17)], 8, x, caps=False); h.box(x-18, x+18, 796, 827, -86, -53, sand, h.front); h.solid(x-15, x+15, 578, -84, -54, 826)
    for a, b, e, f in ((70, 352, -68, -54), (614, 893, -68, -54)): h.box(a, b, 834, h.g, e, f, stone, h.front, None if a == 70 else None)
    for a, b in ((70, 90), (876, 893)): h.box(a, b, 834, h.g, -68 if a == 0 else -67.9, 306, stone, h.front, h.side, stone)
    h.box(70, 893, 834, h.g, 290, 305, stone); tiled(h, [(70, h.g, 306), (893, h.g, 306), (893, 834, 306), (70, 834, 306)], *((1, 1, h.back) if h.far else (3, 1, stone)), (0, 1, 0)); h.solid(70, 893, 834, -68, 306)
    for spans in ([(757, 138, 150), (775, 118, 172), (795, 105, 188), (815, 98, 190), (836, 100, 190)], [(790, 215, 240), (800, 195, 265), (818, 185, 285), (836, 185, 285)], [(773, 312, 320), (790, 293, 340), (810, 282, 352), (836, 283, 352)],
                  [(768, 648, 658), (785, 628, 678), (805, 615, 690), (836, 614, 690)], [(785, 740, 765), (800, 705, 785), (818, 692, 790), (836, 692, 790)], [(757, 818, 832), (775, 800, 855), (800, 788, 862), (836, 785, 868)]): bush(h, 'front', spans, [(700, -54), (900, -54)], 13)
    for spans in ([(778, 43, 51), (795, 20, 75), (815, 0, 90), (836, -15, 95)], [(785, 155, 178), (800, 135, 200), (818, 100, 205), (836, 95, 205)], [(757, 236, 246), (775, 212, 262), (800, 203, 275), (836, 200, 282)]):
        for x, o in ((90, -1), (876, 1)): bush(h, 'side', spans, [(700, x), (900, x)], 13, o)
    for a, b, y, d in ((362, 605, 826, -94), (359, 609, 845, -116), (354, 614, 865, -138)): h.box(a, b, y, h.g, d, d+(40 if y == 826 else 24), stone, h.front, h.side); h.solid(a, b, y, d, -54)
    h.solid(90, 876, 545, -54, 290); h.solid(72, 892, 527, -113, 306, 546); h.solid(90, 876, 304, 0, 290, 527); h.solid(88, 878, 459, -99, -87, 527)
    for a, b in ((88, 116), (849, 878)): h.solid(a, b, 459, -99, 0, 527)
    return h

def farm_barn():
    h = Hull('FarmBarn', 'farm_barn', 'farm_barn', 6.4, wall=1115)
    wood, dark = h.swatch(356, 592, 372, 730), h.swatch(428, 398, 588, 438); brick = h.swatch(542, 676, 640, 742); hay = h.swatch(160, 732, 224, 770)
    red, stone = h.swatch(1166, 577, 1420, 618, 'side'), h.swatch(1168, 753, 1412, 788, 'side'); base = above(h, 788)
    gable(h, (60, 962, 247, 178), (30, 997, 384, -36), (30, 997, 384, 391), 16, (aim(h, 40, 768, 728, 917, 30, 997, -36, 178), aim(h, 40, 619, 728, 745, 30, 997, 178, 391)), dark, 387, (249, 391, 391))
    for x, z in ((74, 48), (950, 979)):
        for d in (-26, 382): h.bar((x, 271, 178), (z, 398, d), 15, wood)
    cap(h, 58, 962, 247, 178, 14, aim(h, 35, 742, 733, 771, 58, 962, 164, 192))
    # Four brick pillars, low side walls and a closed back wall.
    for a, b, o in ((69, 118, -1), (906, 955, 1)):
        for c, d in ((3, 43), (315, 354)):
            h.box(a, b, 374, 752, c, d, brick, h.front if c == 3 else brick, h.side, h.front)
            h.box(a-8, b+(13 if o < 0 else 9), 750, h.g, c-8, d+8, stone, base, above(h, 788, 'side'), stone)
        out, inn = (a+6, b-6) if o < 0 else (b-6, a+6)
        put(h, [(out, 752, 43), (out, 752, 315), (out, 566, 315), (out, 566, 43)], h.side, (o, 0, 0)); put(h, [(out+3*o, h.g, 51), (out+3*o, h.g, 307), (out+3*o, 750, 307), (out+3*o, 750, 51)], above(h, 788, 'side'), (o, 0, 0))
        put(h, [(out, 750, 51), (out, 750, 307), (out+3*o, 750, 307), (out+3*o, 750, 51)], stone, (0, 0, 1)); tiled(h, [(inn, h.g, 43), (inn, h.g, 326), (inn, 566, 326), (inn, 566, 43)], 3, 3, brick, (-o, 0, 0))
        # Open gable: sill beam, king post, tie beam, braces and a slatted rail before the hay.
        l, m = sorted((out, out-16*o)); side = lambda q, n: h.side(q)
        h.box(l, m, 552, 570, 40, 318, wood, None, side); h.box(l, m, 365, 384, 40, 318, wood, None, side); h.box(l, m, 256, 554, 168, 188, wood, None, side)
        for c, d in ((41, 168), (188, 317)): h.box(l, m, 493, 503, c, d, wood, None, side)
        for c, d in ((44, 112), (314, 246)): h.bar(((l+m)/2, 450, c), ((l+m)/2, 376, d), 11, wood)
        slats(h, 'side', 48, 164, 5, 502, 553, out, o, deep=10); slats(h, 'side', 194, 313, 5, 502, 553, out, o, deep=10)
    if h.far:   # brick panels between the timbers, which stand out in front of them: two posts on stone feet, a rail, braces and the wall plate
        spot = lambda x: lambda q, n=None: h.back([p+V((x*h.s, 0, 0)) for p in q])
        for a, b, m in ((116, 356, 0), (356, 382, 30), (382, 645, 0), (645, 672, -30), (672, 908, 0)):
            for y, z, k in ((374, 402, 30), (402, 543, 0), (543, 567, 26), (567, 751, 0), (751, h.g, 0)): put(h, [(a, z, 346), (b, z, 346), (b, y, 346), (a, y, 346)], lambda q, n, m=m, k=k: h.back([p+V((m*h.s, 0, -k*h.s)) for p in q]), (0, 1, 0))
        for x in (369, 660): h.box(x-11, x+11, 378, 752, 345, 358, wood, None, None, h.back); h.box(x-14, x+14, 734, 752, 345, 361, wood, None, None, h.back); h.box(x-23, x+23, 750, h.g, 345, 366, stone, None, None, h.back)
        h.box(116, 908, 546, 563, 345, 354, wood, None, None, h.back); h.box(66, 958, 376, 402, 345, 360, wood, None, None, h.back)
        for a, b in ((118, 173), (358, 298), (380, 434), (649, 592), (671, 725), (906, 852)): h.bar((a, 458, 350), (b, 398, 350), 12, wood)
    else: rear(h, 116, 908, 568, h.g, 352, 3, 51, 307); tiled(h, [(116, 568, 352), (908, 568, 352), (908, 374, 352), (116, 374, 352)], 3, 4, red, (0, 1, 0))
    tiled(h, [(112, 746, 326), (912, 746, 326), (912, 577, 326), (112, 577, 326)], 7, 2, brick, (0, -1, 0)); tiled(h, [(112, h.g, 326), (912, h.g, 326), (912, 746, 326), (112, 746, 326)], 7, 1, h.swatch(540, 744, 638, 770), (0, -1, 0))
    for a, b in ((204, 314), (451, 580), (713, 826)): h.cover(a, b, 634, 669, h.front, 325)
    tiled(h, [(116, 507, 325), (908, 507, 325), (908, 355, 325), (116, 355, 325)], 5, 1, dark, (0, -1, 0))
    tiled(h, [(72, h.g-2, 2), (952, h.g-2, 2), (952, h.g-2, 346), (72, h.g-2, 346)], 3, 6, stone, (0, 0, 1)); put(h, [(114, h.g, 2), (912, h.g, 2), (912, h.g-2, 2), (114, h.g-2, 2)], stone, (0, -1, 0))
    # Front frame.
    h.box(113, 911, 549, 577, 6, 328, dark, h.front); h.box(66, 958, 376, 403, 4, 24, wood, h.front, None, h.front)
    for x in (364, 657):
        column(h, x, 14, [(394, 12), (732, 12), (733, 16), (749, 16), (751, 22), (h.g, 22)], sample=x)
    for a, b, n in ((118, 353, 11), (375, 646, 14), (668, 906, 11)):
        h.box(a, b, 493, 503, 4, 15, wood, h.front, None, wood); slats(h, 'front', a+3, b-3, n, 502, 550, 8, 0, deep=14)
        for x, o in ((a, 1), (b, -1)):
            h.bar((x-3*o, 455, 14), (x+56*o, 396, 14), 11, wood); h.bar((x-3*o, 628, 14), (x+50*o, 572, 14), 11, wood)
    # Hay in the loft: a bed that fills it behind the slats, and one heap in each bay.
    front_hay = [(113+794*i/12, 113+794*(i+1)/12) for i in range(12)]
    for a, b in front_hay: put(h, [(a, 549, 22), (b, 549, 22), (b, 506, 22), (a, 506, 22)], hay, (0, -1, 0))
    for x, o in ((85, -1), (939, 1)): tiled(h, [(x, 553, 43), (x, 553, 315), (x, 506, 315), (x, 506, 43)], 4, 1, hay, (o, 0, 0))
    tiled(h, [(85, 506, 22), (939, 506, 22), (939, 506, 325), (85, 506, 325)], 10, 3, hay, (0, 0, 1))
    for a, b, y in ((160, 312, 462), (392, 634, 449), (733, 872, 467)):
        c, w = (a+b)/2, (b-a)/2; rings = [[h.at(c+w*k*math.cos(t), row, 186+e*math.sin(t)) for t in ((i+.5)*math.tau/10 for i in range(10))] for row, k, e in ((507, 1.25, 145), (490, 1, 116), (y+.32*(490-y), .78, 84), (y+1, .36, 40))]
        def heap(q, n, c=c, y=y): return h.A.face('front', [(c+(p.x/h.s+h.cx-c)*.9, min(491, max(y+5, h.g-p.z/h.s+3))) for p in q]) if n.y < -.35 and n.z < .75 else hay(q, n)
        h.m.loft(rings, heap, caps=False); h.m.face(rings[-1], hay)
    # Bales, baskets, sacks and a crate on the floor.
    for a, b, y, z, d in ((152, 228, 727, 790, 228), (230, 309, 727, 790, 225), (182, 273, 686, 728, 230)): h.box(a, b, y, z, d, d+58, hay, moved(h, 0, -14 if z == 790 else 0), hay)
    for x, d, y, z, t, f in ((429, 235, 701, 774, 38, 30), (498, 215, 722, 774, 32, 25)):
        column(h, x, d, [(y+16, t), (h.g-1, f)], 8, x, caps=False, dy=-17); h.m.face([h.at(x+t*math.cos(i*math.tau/8), y+20, d+t*math.sin(i*math.tau/8)) for i in range(8)], h.dark, True)
    for x, d, y, w in ((723, 230, 713, 22), (767, 238, 698, 23)): column(h, x, d, [(y+14, 10), (y+28, 6), (y+48, w*.85), (h.g-1, w)], 6, x, dy=-15)
    h.box(795, 877, 743, 790, 215, 262, h.swatch(797, 730, 875, 774), moved(h, 0, -14), h.swatch(797, 730, 875, 774))
    for a, b in ((68, 118), (905, 955)): h.solid(a, b, 388, 0, 351)
    h.solid(118, 905, 387, 326, 351); h.solid(118, 905, 549, 0, 326, 577)
    for x in (364, 657): h.solid(x-11, x+11, 383, 3, 25, h.g)
    return h

def stick(h, a, b, thick, paint):
    """Group 2. Thin three-sided bar for rungs, stool legs and crossed rails."""
    h.m.tube([h.at(*a), h.at(*b)], thick*.62*h.s, 3, paint, False)

def straight(paint):
    """Group 2. Paint for rough rock: where a slanted face would lean the picture, the face is laid out along its own level lines round its middle."""
    def lay(q, n):
        t = V((-n.y, n.x, 0)); m = sum(q, V())/len(q)
        if t.length < .3 or abs(n.x*n.y*n.z) < .02: return paint(q, n)
        t.normalize(); a = abs(n.y) >= abs(n.x); k = 1 if (t.x if a else t.y) > 0 else -1; return paint([V((m.x+k*(p-m).dot(t), p.y, p.z)) if a else V((p.x, m.y+k*(p-m).dot(t), p.z)) for p in q], n)
    return lay

def evenly(paint):
    """Group 2. Paint for leaves and rough rock from front or back: every face is laid flat round its middle, so slanted faces are as sharp as straight ones."""
    def lay(q, n):
        if abs(n.y) > .85: return paint(q, n)
        m = sum(q, V())/len(q); t = V((-n.y, n.x, 0)); t = t.normalized() if t.length > .05 else V((1, 0, 0)); u = n.cross(t); t = -t if t.x < 0 else t; u = -u if u.z < 0 or abs(u.z) < .05 and u.y < 0 else u
        r_ = [V((m.x+(p-m).dot(t), p.y, m.z+(p-m).dot(u))) for p in q]; over = max(p.z for p in r_)-max(p.z for p in q)+.12*(1-abs(n.y)); return paint([p-V((0, 0, max(0, over))) for p in r_], n)   # never above the outline
    return lay

def cling(h, view, spans, bulge, sink=1.5):
    """Group 2. Climbing plant that lies on whatever has been built below it. spans: (row, left, right) in model columns. Its rim goes into the surface."""
    leaf = evenly(lambda q, n: h.front(q) if view == 'front' else h.back(q))
    tree = BVHTree.FromPolygons(h.m.v, h.m.f); o = -1 if view == 'front' else 1; rows = []; last = 0
    for k, (y, l, r_) in enumerate(spans):
        row = []
        for x, b in ((l, -sink), (l*.7+r_*.3, bulge), (l*.3+r_*.7, bulge), (r_, -sink)):
            p = h.at(x, y, o*2000); hit = tree.ray_cast(p, V((0, -o, 0)))[0]; row.append([x, y, None if hit is None else (hit.y-h.at(x, y, 0).y)/h.s, -sink if k in (0, len(spans)-1) else b])
        known = [c[2] for c in row if c[2] is not None] or [last]; last = known[len(known)//2]
        near = (max if o > 0 else min)([*known, *([last] if rows else [])]); rows.append([(x, y, (near if d is None else max(d, near-22) if o > 0 else min(d, near+22))+o*b) for x, y, d, b in row])
    for a, b in zip(rows, rows[1:]):
        for i in range(3): put(h, [b[i], b[i+1], a[i+1], a[i]], leaf, (0, o, .1))
        put(h, [b[0], b[3], a[3], a[0]], leaf, (0, -o, 0))
    for q, u in ((rows[0], 1), (rows[-1], -1)): put(h, q, leaf, (0, o*.1, u))

def bush(h, view, spans, face, bulge, out=None):
    """Group 2. Climbing plant as a rounded relief over the place where the picture shows it. spans: (row, left, right), with depths as left and right for the side view.
    face: rows with the place of the surface below, a depth for front and back and a column for the side view. bulge: how far its middle stands out. out: -1 on the left side."""
    at = lambda y: float(np.interp(y, *zip(*face))); out = out or (-1 if view == 'front' else 1)
    def ring(y, l, r):
        q = [(l, 2), (l*.7+r*.3, bulge), (l*.3+r*.7, bulge), (r, 2)]
        return [(c, y, at(y)+out*b) if view != 'side' else (at(y)+out*b, y, c) for c, b in q]
    rows = [ring(*s) for s in spans]; o = (out, 0, .1) if view == 'side' else (0, out, .1)
    for a, b in zip(rows, rows[1:]):
        for i in range(3): put(h, [b[i], b[i+1], a[i+1], a[i]], {'front': h.front, 'back': h.back, 'side': h.side}[view], o)

def stool(h, x, d, top, foot, half, paint):
    """Group 2. Stool with four slanting legs and crossed rungs."""
    h.box(x-half, x+half, top, top+7, d-half*.8, d+half*.8, paint)
    for a in (-1, 1):
        for b in (-1, 1): stick(h, (x+a*half*.6, top+6, d+b*half*.5), (x+a*half*.9, foot, d+b*half*.75), 7, paint)
    y = top+(foot-top)*.68
    for a in (-1, 1): stick(h, (x-a*half*.8, y, d-half*.68), (x+a*half*.8, y, d+half*.68), 5, paint)

def beach_cafe():
    h = Hull('BeachCafe', 'beach_cafe', 'beach_cafe', 5.6, wall=1297, size=2048)
    wood, plank, dark = h.swatch(684, 648, 703, 714), h.swatch(90, 731, 455, 748), h.swatch(622, 442, 643, 490); straw = h.swatch(400, 385, 640, 420)
    plaster, green = h.swatch(1303, 598, 1392, 728, 'side'), h.swatch(784, 498, 828, 580)
    # Fade the plaster behind the pots into the surrounding wall. Preserve the
    # door jambs, shutters and the tendrils in the upper part of each view.
    src = h.A.rgb.copy()
    # Keep the original jar for the three pots in the unused side railing.
    x, y, sx, sy, x0, y0, *_ = h.A.at['side']
    i, j = round(x+(1080-x0)*sx), round(y+(641-y0)*sy)
    w, off = round(74*sx), round(326*sx)
    h.A.rgb[j:j+round(91*sy), i:i+w] = src[j:j+round(91*sy), i+off:i+off+w]
    px, py, k, v, l, t, *_ = h.A.at['back']
    for view, a, b, upper, lower in (('front', 89, 175, 527, 731), ('front', 89, 288, 620, 731),
                                    ('back', 88, 192, 529, 731), ('back', 824, 916, 532, 731),
                                    ('side', 1409, 1464, 556, 731), ('left', 1075, 1131, 550, 731)):
        x, y, sx, sy, x0, y0, *_ = h.A.at[view]
        j, i = np.mgrid[int(y+(upper-y0)*sy):int(y+(lower-y0)*sy), int(x+(a-x0)*sx):int(x+(b-x0)*sx)]
        dx, dy = (i-x)/sx+x0-a, (j-y)/sy+y0-upper
        ii = (px+((403 if a < 800 else 579)-l+56*dx/(b-a))*k).astype(int)
        jj = (py+(459-t+181*dy/(lower-upper))*v).astype(int)
        w = np.clip(np.minimum(dy/16, (b-a-dx)/10 if a < 800 or view == "left" else dx/10), 0, 1)
        if view in ('side', 'left'):
            # Leave the sill and the lattice whole.
            w *= np.clip((dy-44)/9, 0, 1) + np.clip((dx-9 if view == 'side' else 45-dx)/8, 0, 1)*np.clip((53-dy)/9, 0, 1)
        h.A.rgb[j, i] += w[..., None]*(src[jj, ii]-h.A.rgb[j, i])
    for name, rgb in ((h.name, h.A.rgb), (h.name+'_RMA', h.A.mask(metal=.25))):
        im = bpy.data.images[name]
        pixels = np.ones((h.A.size, h.A.size, 4), np.float32)
        pixels[:, :, :3] = rgb[::-1]
        im.pixels.foreach_set(pixels.ravel())
        im.update()
        im.pack()
    # One overhead projection keeps both sprays of flowers continuous across the hips.
    def sky(q, n=None):
        # Align the ridge in the sheet with the real bamboo pole.
        return h.A.face('top', [(806+(h.cx+p.x/h.s-32)*692/934,
                               float(np.interp(p.y/h.s, (-247, -8, 38, 209), (400, 241, 209, 80)))) for p in q])
    thatch(h, [((190, 803, -8, 38, 243), (121, 875, -112, 112, 306), (sky,)*4, 318, 325),
               ((134, 862, -98, 96, 306), (68, 928, -186, 164, 358), (sky,)*4, 371, 376),
               ((78, 918, -176, 153, 358), (33, 965, -246, 208, 414), (sky,)*4, 421, 428)], 13, straw, wrap=sky)
    pole = aim(h, 907, 210, 1387, 238, 187, 805, 0, 30); h.m.tube([h.at(x, 234, 15) for x in (187, 805)], 12*h.s, 8, lambda q, n: h.side(q) if abs(n.x) > .9 else pole(q) if n.z > .5 else h.front(q))
    h.bar((97, 550, -5), (97, 731, -5), 12, wood)
    # Room: plastered walls, a counter towards the porch and shelves behind it.
    facade(h, 'front', 90, 306, 426, 731, 0)
    for x in (90, 910):
        put(h, [(x, 731, 0), (x, 731, 163), (x, 426, 163), (x, 426, 0)], h.side, (x-h.cx, 0, 0))
    if h.far:
        rear(h, 90, 910, 426, 731, 163, 1, 0, 163)
        for a, b in ((420, 538), (173, 289)): h.box(a, b, 611, 624, 162, 172, h.swatch(180, 609, 264, 617), None, None, h.back)
        for a, b, y, z, o in ((664, 803, 503, 524, 9), (669, 683, 523, 731, 6), (781, 795, 523, 731, 6), (599, 617, 426, 731, 6), (339, 357, 426, 731, 6), (597, 619, 480, 502, 9), (337, 359, 480, 502, 9)): h.box(a, b, y, z, 162, 163+o, wood, None, None, h.back)
        for x in (919, 664, 321, 68): column(h, x, 172, [(640, 11), (646, 10), (731, 11)], sample=76); column(h, x, 172, [(621, 4), (628, 9), (640, 5)], 6, 76)
        for a, b in ((321, 664), (68, 321)):
            n = 3 if b == 664 else 2; h.bar((a, 652, 172), (b, 652, 172), 9, wood); h.bar((a, 722, 172), (b, 722, 172), 7, wood)
            for i in range(n):
                p, q = a+(b-a)*i/n, a+(b-a)*(i+1)/n; stick(h, (p, 657, 172), (q, 718, 172), 7, wood); stick(h, (p, 718, 172), (q, 657, 172), 7, wood)
                if i: stick(h, (p, 652, 172), (p, 731, 172), 10, wood)
    else: tiled(h, [(90, 731, 163), (910, 731, 163), (910, 426, 163), (90, 426, 163)], 5, 2, plaster, (0, 1, 0))
    for x in () if h.far else (300, 700): put(h, [(x+53, 594, 165), (x-53, 594, 165), (x-53, 455, 165), (x+53, 455, 165)], lambda q, n, x=x: h.A.face('side', [(1358-(h.cx+p.x/h.s-x), h.g-p.z/h.s) for p in q]), (0, 1, 0))
    facade(h, 'front', 306, 910, 585, 731, 0, [(306, 494, 592, 731, 188, 0), (494, 500, 592, 731, 12, 0), (682, 910, 592, 731, -180, 0), (680, 714, 592, 731, -40, 0), (890, 910, 585, 731, across(h, 890, 6))])
    h.box(306, 894, 585, 592, -7, 60, plank, h.front)
    facade(h, 'front', 306, 890, 426, 586, 60, [(306, 890, 420, 497, dark), (318, 447, 464, 586, green), (752, 880, 464, 586, green), (476, 492, 497, 586, -17, 0), (698, 714, 497, 586, 18, 0), (660, 698, 545, 586, -60, 0), (738, 752, 545, 586, -20, -30), (500, 650, 512, 557, dark)])
    for x, o in ((306, 1), (890, -1)): put(h, [(x, 586, 0), (x, 586, 60), (x, 426, 60), (x, 426, 0)], dark, (o, 0, 0))
    h.box(306, 890, 426, 441, 0, 12, plank); h.box(500, 652, 556, 563, 38, 60, dark, h.front); h.box(492, 745, 495, 503, 46, 60, dark, h.front); h.box(650, 657, 503, 586, 46, 60, dark, h.front); h.box(890, 910, 420, 731, -19, 0, h.side, dark, h.side)
    for x, w, y in ((518, 13, 526), (545, 12, 528), (573, 13, 517), (606, 13, 520), (635, 12, 523)): column(h, x, 49, [(y+2, w-3), (y+13, w), (556, w-1)], 5, x)
    for x, y, w in ((397, 546, 15), (677, 558, 15), (762, 551, 16)): column(h, x, 26, [(y, 3), (y+5, w), (585, w)], 6, x)
    column(h, 354, 26, [(541, 4), (549, 17), (560, 20), (585, 19)], 7, 354)
    for a, b in (((338, 549), (341, 531)), ((340, 530), (369, 530)), ((368, 531), (370, 549)), ((338, 566), (329, 554))): stick(h, (*a, 26), (*b, 26), 5, h.swatch(340, 550, 370, 575))
    h.box(414, 465, 571, 585, 20, 32, h.swatch(420, 573, 460, 583), h.front); h.box(421, 458, 558, 571, 20, 32, h.swatch(420, 573, 460, 583), h.front)
    column(h, 860, 26, [(550, 8), (566, 26), (568, 30), (585, 19)], 7, 860)
    h.box(175, 269, 608, 618, -9, 1, h.swatch(180, 609, 264, 617), h.front)
    for x, o in ((90, -1), (910, 1)): h.box(*sorted((x, x+8*o)), 581, 591, 42, 113, h.swatch(1342, 582, 1408, 590, 'side'), None, h.side)
    # Porch: posts, beams, brackets, lamps.
    post = [(420, 8), (478, 8), (479, 11.5), (487, 11), (497, 9), (498, 8), (640, 8)]
    for x in (297, 484, 706, 902): column(h, x, -194, post, sample=x, caps=False); column(h, x, -194, [(640, 8), (731, 8)], sample=x, caps=False, dy=-110)
    h.box(287, 913, 420, 439, -202, -186, plank, h.front)
    for x in (297, 902): h.box(x-7, x+7, 420, 440, -186, 0, plank, None, h.side)
    curl = [(0, 438), (42, 438), (36, 447), (25, 451), (20, 463), (8, 468), (4, 478), (0, 478)]
    for x, o in ((305, 1), (476, -1), (492, 1), (698, -1), (714, 1), (894, -1)): h.push([(x+o*u, y) for u, y in curl], -198, -191, back='front', sides=wood, top=wood, under=wood)
    for x in (297, 902):
        for d, o in ((-186, 1), (-19 if x == 902 else 0, -1)): h.section(x-3, x+3, [(d+o*u, y+1) for u, y in curl], wood)
    lamp = [(470, 6), (481, 12), (494, 25)]
    for x in (387, 592, 809): stick(h, (x, 426, -95), (x, 472, -95), 4, h.swatch(383, 471, 391, 476)); column(h, x, -95, lamp, 7, x, caps=False); h.m.face([h.at(x+25*math.cos(-i*math.tau/7), 493, -95+25*math.sin(-i*math.tau/7)) for i in range(7)], h.dot(x, 492), True)
    # Tables with flowers and four stools each.
    for x, sample in ((379, 379), (805, 805)):
        h.box(x-59, x+59, 632, 642, -146, -39, h.swatch(330, 633, 430, 641), h.front, h.side); h.box(x-45, x+45, 642, 652, -130, -55, wood)
        for a in (-37, 37):
            for d in (-122, -63): column(h, x+a, d, [(650, 6), (731, 6)], sample=x-31, caps=False)
        column(h, x, -92, [(608, 9), (623, 10), (633, 6)], 6, x, caps=False); leaves(h, x, 614, -92, 4, 24, 9, h.swatch(80, 563, 88, 575), .6); leaves(h, x, 612, -92, 5, 19, 24, h.swatch(365, 595, 376, 606), .1, .5)
        for a, d in ((-65, -92), (8, -165), (70, -92), (0, -25)): stool(h, x+a, d, 667, 731, 23, wood)
    # Rail with ball posts, open at the steps.
    for x, d in ((76, -224), (274, -224), (487, -224), (692, -224), (934, -224), (76, 8), (934, 8)):
        column(h, x, d, [(640, 11), (646, 10), (731, 11)], sample=76 if x == 274 else x); column(h, x, d, [(621, 4), (628, 9), (640, 5)], 6, 76 if x == 274 else x)
    for a, b in (((76, -224), (274, -224)), ((274, -224), (487, -224)), ((692, -224), (934, -224)), ((76, -224), (76, 8)), ((934, -224), (934, 8))):
        m = ((a[0]+b[0])/2, (a[1]+b[1])/2); stick(h, (m[0], 650, m[1]), (m[0], 732, m[1]), 9, wood)
        for y, t in ((650, 9), (719, 6)): h.bar((a[0], y, a[1]), (b[0], y, b[1]), t, wood)
        for p, q in ((a, m), (m, b)): stick(h, (p[0], 655, p[1]), (q[0], 716, q[1]), 6, wood); stick(h, (p[0], 716, p[1]), (q[0], 655, q[1]), 6, wood)
    # Plants in jars.
    leaf = h.swatch(80, 563, 88, 575)
    for x, d, sample, view, k in ((112, -70, 113, 'front', 1), (936, 140, 146, 'side', .85), *(((66, 140, 146, 'side', .85),) if h.far else ())):
        if view == 'front': column(h, x, d, [(660, 23), (666, 22), (672, 18), (690, 26), (728, 17)][:3]+[(672, 18), (690, 25), (731, 17)], 8, 1117, 'side'); leaves(h, x, 664, d, 7, 62, 112, leaf)
        else: column(h, x, d, [(657, 16), (665, 16), (684, 23), (731, 14)], 8, 1117, 'side'); leaves(h, x, 662, d, 7, 48, 90, leaf, turn=.4)
    # Deck on short posts and stones, dark joists below it, three real steps with cheeks.
    plinth(h, 57, 951, 731, 749, -240, 178, h.front, h.side, plank, 2, 10, (90, 910, 0, 163))
    h.box(66, 944, 748, 767, -232, 171, plank, h.front, h.side, plank); h.box(100, 908, 766, 788, -200, 140, dark, h.front, h.side, dark)
    for x, ds in ((87, (-217, -16)), (274, (-217, -16)), (922, (-217, -16)), (76, (152,)), (323, (152,)), (666, (152,)), (911, (152,))) if h.far else ((87, (-217, -16, 152)), (274, (-217, -16, 152)), (922, (-217, -16, 152))):
        for d in ds:
            column(h, x, d, [(748, 14), (782, 14)], sample=min((87, 274, 922), key=lambda v: abs(v-x)), caps=False); h.box(x-22, x+22, 781, h.g, d-22, d+22, h.swatch(68, 783, 106, 801), h.front if d < 0 else None, h.side if d != -16 else None, h.back if h.far and d > 0 else None)
            h.solid(x-22, x+22, 749, d-22, d+22)
    for a, b, y, d in ((480, 708, 751, -261), (463, 725, 772, -281), (460, 729, 794, -301)): h.box(a, b, y, h.g, d, d+22, plank, above(h, 801), plank); h.solid(a, b, y, d, d+20)
    for a, b in ((467, 481), (707, 720)): h.section(a, b, [(-239, 736), (-239, 774), (-280, 774), (-272, 758)], wood, wood)
    h.solid(57, 951, 731, -240, 178, 749); h.solid(90, 910, 420, 0, 163, 731)
    for x in (297, 484, 706, 902): h.solid(x-9, x+9, 420, -203, -185, 731)
    for x, e in ((76, 487), (692, 934)): h.solid(x, e, 645, -228, -220, 731)
    for x in (76, 934): h.solid(x-4, x+4, 645, -224, 8, 731)
    return h

def office():
    h = Hull('Office', 'office', 'office', 17, wall=1146)
    h.bands(d=(0, None))
    clay = h.swatch(1180, 727, 1241, 837, 'side')
    h.box(385, 694, 694, 718, -53, 0, clay, h.front, h.side)
    for a, b in ((121, 385), (699, 963)):
        h.box(a, b, 847, h.g, -57, 0, clay, h.front, h.side)
        h.solid(a, b, 847, -57, 0)
    return h

def mall():
    h = Hull('Mall', 'mall', 'mall', 13, wall=1186)
    h.bands(y0=254, d=(0, None), eps=6)
    clay = h.swatch(1419, 480, 1482, 584, 'side')
    h.box(327, 774, 242, 256, -36, 311, clay, h.front)
    h.box(359, 743, 645, 662, -96, 0, clay, h.front, h.side)
    for x in (372, 728): h.timber((x, 650, -82), (x, 548, 0), 5, clay)
    for a, b in ((126, 309), (786, 966)):
        h.box(a, b, 771, h.g, -42, 0, clay, h.front)
        h.solid(a, b, 771, -42, 0)
    for y in (446, 598):
        for a, b in ((54, 331), (766, 1042)):
            h.box(a, b, y, y+16, -34, 0, clay, h.front)
    return h

def city_shops():
    h = Hull('CityShops', 'city_shops', 'city_shops', 11, wall=1127)
    h.bands(d=(0, None), eps=6)
    for a, b in ((113, 367), (411, 658), (697, 948)):
        cloth = h.swatch(a+10, 724, b-10, 753)
        h.section(a, b, [(0, 718), (-57, 750), (-57, 770), (-49, 770),
                         (-49, 754), (0, 725)], cloth, cloth)
    for a, b in ((111, 367), (410, 660), (699, 946)):
        for y in (402, 608):
            h.box(a, b, y, y+28, -30, 0, h.flat, h.front)
    return h

def thatch(h, layers, lip, under, clean=None, wrap=None):
    """Group 2. Thatched hip roof in layers that overlap like steps. layers: upper and lower rectangle as (left, right, front, back, row), then its paints from above for front, right, back and left, then the last picture row of its fringe in the front and in the side view. clean: columns of the front and of the side view whose fringe the back and the left side wear, when flowers cover the rest."""
    for k, (a, b, paints, fr, sr) in enumerate(layers):
        ring = lambda q, y=0: [(q[0], q[4]+y, q[2]), (q[1], q[4]+y, q[2]), (q[1], q[4]+y, q[3]), (q[0], q[4]+y, q[3])]
        a = (*a[:4], layers[k-1][1][4]-2) if k else a; t, u, w = ring(a), ring(b), ring(b, lip); last = k == len(layers)-1; n = w if last else ring((*layers[k+1][0][:4], b[4]-2))
        for i, o in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0))):
            j = (i+1) % 4; view, row = ('front', fr) if i % 2 == 0 else ('side', sr)
            put(h, [u[i], u[j], t[j], t[i]], paints[i], (0, 0, 1))
            fringe = moved(h, 0, row-b[4]-lip, view)
            if clean and i > 1 and h.far: fringe = lambda q, n, i=i, row=row, b=b: h.behind('back' if i == 2 else 'left', [p-V((0, 0, (row-b[4]-lip)*h.s)) for p in q])
            elif clean and i > 1:
                l, r_ = clean[i-2]; s0, s1 = (b[0], b[1]) if i == 2 else (b[2], b[3])
                fringe = lambda q, n, view=view, row=row, l=l, r_=r_, s0=s0, s1=s1: h.A.face(view, [(l+((h.cx+p.x/h.s if view == 'front' else p.y/h.s)-s0)/(s1-s0)*(r_-l), h.g-p.z/h.s+row-b[4]-lip) for p in q])
            if wrap:
                # Carry the overhead flowers over each exposed edge of the thatch.
                fringe = lambda q, n: wrap([p-n*(h.g-p.z/h.s-b[4])*.8*h.s for p in q])
            put(h, [w[i], w[j], u[j], u[i]], fringe, (*o, 0))
            if not last: put(h, [w[i], w[j], n[j], n[i]], under, (0, 0, -1))
        if last: tiled(h, w, 4, 2, under, (0, 0, -1))
    a = layers[0][0]; put(h, [(a[0], a[4], a[2]), (a[1], a[4], a[2]), (a[1], a[4], a[3]), (a[0], a[4], a[3])], layers[0][2][2], (0, 0, 1))

def village_hut():
    h = Hull('VillageHut', 'village_hut', 'village_hut', 4.6, wall=1056)
    wood, straw, cane = h.swatch(320, 530, 340, 690), h.swatch(330, 385, 560, 425), h.swatch(420, 361, 540, 369); stone = h.swatch(362, 784, 548, 806)
    plaster, ochre, lime = h.swatch(1080, 500, 1185, 625, 'side'), h.swatch(175, 682, 300, 745), h.swatch(170, 632, 282, 641)
    inner, two = aim(h, 882, 100, 1418, 328, 180, 733, 57, 307), lambda f, s: (courses(h, *f), courses(h, *s, 'side'))*2
    thatch(h, [((250, 650, 144, 212, 236), (180, 733, 57, 307, 304), (inner,)*4, 292, 306),
               ((215, 702, 92, 274, 298), (107, 798, -11, 374, 368), two((306, 354), (320, 362)), 354, 361),
               ((143, 762, 22, 342, 361), (32, 872, -98, 449, 466), two((373, 436), (377, 456)), 444, 462)], 14, straw)
    crown = aim(h, 958, 194, 1349, 230, 260, 645, 165, 191); h.m.tube([h.at(x, 227, 178) for x in (260, 645)], 13*h.s, 8, lambda q, n: crown(q) if n.z > .5 else h.front(q))
    for x in (295, 607): h.m.tube([h.at(x+o, 228, 178) for o in (-10, 10)], 18*h.s, 8, aim(h, 1000, 190, 1030, 234, 285, 305, 160, 196) if x == 295 else aim(h, 1278, 190, 1308, 234, 597, 617, 160, 196))
    def rod(view, row, y): return lambda q, n: h.A.face(view, [(h.cx+p.x/h.s if view == 'front' else h.w+p.y/h.s, row+min(3.5, max(-3.5, h.g-p.z/h.s-y))) for p in q])
    for a, b, d, e, y, row in ((262, 652, 56, 308, 311, 298), (144, 762, -12, 375, 374, 365)):   # bamboo rods tied over the fringes
        for v in (d, e): h.timber((a, y, v), (b, y, v), 9, rod('front', row, y))
    for x in (106, 799): h.timber((x, 374, 21), (x, 374, 336), 9, rod('side', 368, 374))
    # Walls. Clean plaster goes on where the posts cover them in the picture.
    near = [(105, 802, 479, 484, 0, 6)]
    for a, b in ((300, 362), (552, 610)): near += [(a, b, 479, 671, plaster), (a, b, 671, 753, ochre)]
    facade(h, 'front', 105, 802, 479, 754, 11, near)
    for x in (105, 802): facade(h, 'side', 11, 388, 479, 754, x, [(11, 388, 479, 492, 0, 14)])
    rear(h, 105, 802, 492, 754, 388, 2, 13, 386); put(h, [(105, 492, 388), (802, 492, 388), (802, 479, 388), (105, 479, 388)], lambda q, n: h.back([p-V((0, 0, 14*h.s)) for p in q]) if h.far else plaster(q, n), (0, 1, 0))
    for a, b in ((164, 287), (624, 747)): h.box(a, b, 630, 644, -2, 12, lime, h.front)
    h.box(375, 536, 497, 512, 3, 12, lime, h.front)
    for a, b in ((375, 390), (521, 536)): h.box(a, b, 512, 754, 4, 12, h.swatch(378, 520, 387, 650), h.front)
    for x, o, a, b in ((105, -1, 133, 260), (802, 1, 139, 265)): h.box(min(x, x+12*o), max(x, x+12*o), 631, 645, a, b, lime, None, h.side)
    for a, b in ((227, 361), (535, 670)): h.box(a, b, 631, 645, 387, 399, lime, None, None, h.back)
    h.box(120, 790, 452, 472, -36, -11, wood)
    for x in (329, 580):
        column(h, x, -23, [(468, 23), (486, 22), (490, 16), (704, 14), (709, 20), (720, 22), (754, 23)], sample=x if x == 329 else 579)
        h.box(x-6, x+6, 456, 474, -14, 14, wood)
    # Base with the porch between two blocks, then one step.
    plinth(h, 93, 814, 753, h.g, 2, 396, above(h, 806), h.side, stone, 4, 1, (105, 802, 11, 388))
    if h.far: put(h, [(93, h.g, 397), (814, h.g, 397), (814, 753, 397), (93, 753, 397)], h.back, (0, 1, 0)); put(h, [(93, 753, 397), (814, 753, 397), (814, 753, 396), (93, 753, 396)], stone, (0, 0, 1))
    h.box(303, 607, 752, h.g, -51, 4, stone, above(h, 806), h.side)
    h.box(358, 552, 779, h.g, -83, -50, stone, above(h, 806), h.side)
    h.solid(105, 802, 465, 0, 390)
    for i in range(2): h.solid(358, 552, 755+28*i, -51-16*(i+1), -51-16*i)
    return h

def stadium():
    h = Hull('Stadium', 'stadium', 'stadium', 17, wall=919)
    stone = h.patch(93, 432, 253, 484)
    steel = h.patch(38, 206, 810, 219)
    seat = h.patch(1010, 384, 1027, 389, 'side')
    h.box(51, 800, 326, h.g, 0, 31, stone, h.front, h.side)
    h.solid(51, 800, 326, 0, 31)
    profile = [(31, 381), (66, 381)]
    for i in range(18):
        d, y = 66+24*i, 401+21*i
        profile.extend([(d, y), (d+24, y)])
        h.box(54, 797, y-10, y, d+1, d+23, seat)
        h.box(54, 797, y-27, y-10, d+1, d+6, seat)
        if i % 3 == 0: h.solid(51, 800, y, d, d+72)
    h.section(51, 800, profile+[(498, 768), (585, 768), (585, h.g), (31, h.g)],
           stone)
    h.solid(51, 800, 768, 498, 585)
    h.box(29, 821, 203, 223, -18, 591, steel, h.front, h.side, h.front)
    for x in (68, 306, 546, 784):
        h.box(x-7, x+7, 223, 327, 7, 23, steel, h.front)
        h.timber((x, 308, 16), (x, 223, 572), 6, steel)
        for d in (162, 262, 356, 424):
            h.timber((x, 308-85*(d-16)/556, d), (x, 222, d-86), 4, steel)
    for a, b in ((68, 306), (306, 546), (546, 784)):
        for x in (a, b): h.timber((x, 305, 15), ((a+b)/2, 224, 15), 5, steel)
        h.timber((a, 305, 15), (b, 305, 15), 5, steel)
    return h


def port_crane():
    h = Hull('PortCrane', 'port_crane', 'port_crane', 30, wall=1040)
    h.cx = 248
    gold = h.swatch(1064, 609, 1082, 683, 'side')
    cable = h.swatch(1249, 171, 1298, 226, 'side')
    stone = h.swatch(83, 938, 141, 963)
    for x, tx in ((119, 141), (375, 355)):
        for d, td in ((11, 30), (310, 291)):
            h.box(x-43, x+43, 931, h.g, d-44, d+44, stone, h.front, h.side)
            h.box(x-34, x+34, 901, 932, d-34, d+34, gold, h.front, h.side)
            h.piece((568, tx-20, tx+20, td-21, td+21),
                    (903, x-21, x+21, d-22, d+22))
            h.solid(x-27, x+27, 568, d-27, d+27)
    for d in (22, 300):
        h.timber((130, 697, d), (365, 697, d), 13, gold)
        for y, z in ((706, 872), (872, 706)):
            h.timber((136, y, d), (357, z, d), 8, gold)
    for x in (130, 365):
        h.timber((x, 697, 22), (x, 697, 300), 13, gold)
        for y, z in ((706, 872), (872, 706)):
            h.timber((x, y, 22), (x, z, 300), 8, gold)
    h.box(115, 381, 530, 574, 5, 327, gold, side=h.side)
    h.solid(115, 381, 530, 5, 327, 574)
    h.m.lathe(h.at(248, 532, 161), (0, 0, 1), [(0, 95*h.s), (42*h.s, 95*h.s)],
              12, h.swatch(1114, 496, 1294, 521, 'side'), True)
    for d, y, radius in ((174, 81, 30), (-507, 239, 28)):
        h.m.lathe(h.at(210, y, d), (1, 0, 0), [(0, radius*h.s), (76*h.s, radius*h.s)],
                  12, lambda q, n: h.side(q) if abs(n.x) > .8 else gold(q, n), True)
    h.box(106, 389, 438, 491, -38, 420, gold, h.front, h.side, h.front)
    h.box(145, 348, 292, 438, 71, 364, gold, h.front, h.side, h.front)
    h.box(137, 356, 279, 299, 62, 370, gold, h.front, h.side)
    h.box(195, 302, 163, 280, 172, 288, gold, h.front, h.side)
    h.box(148, 191, 188, 280, 295, 361, gold, side=h.side)
    h.solid(106, 389, 279, -38, 420, 491)
    # The paired lattice girders taper to the pulley at the hook end.
    for x in (218, 278):
        def beam(a, b, w=10, paint=gold):
            h.timber((x, a[1], a[0]-1040), (x, b[1], b[0]-1040), w, paint)
        beam((474, 264), (1102, 249), 14)
        beam((474, 289), (1010, 344), 15)
        beam((1010, 344), (1115, 250), 13)
        beam((1010, 344), (1115, 422), 17)
        for i in range(12):
            a = 514+44*i
            z = lambda j: 263-.023*(j-514) if ((j-514)//44)%2 else 294+.1*(j-514)
            beam((a, z(a)), (a+44, z(a+44)))
        beam((1020, 241), (1214, 80), 20)
        beam((1214, 80), (1214, 286), 22)
        beam((1214, 80), (515, 245), 5, cable)
        beam((1214, 80), (1303, 245), 5, cable)
        beam((505, 290), (505, 474), 5, cable)
    h.box(218, 278, 263, 297, -568, -489, gold, h.front, h.side)
    h.box(215, 281, 464, 520, -558, -511, gold, h.front, h.side)
    h.m.tube([h.at(248, y, d-1040) for d, y in [(506, 519), (506, 539),
        (519, 553), (513, 568), (494, 568), (489, 549)]], 6*h.s, 5, cable)
    for d in (334, 355):
        h.timber((334, 493, d), (334, 907, d), 4, gold)
    for y in range(502, 905, 28): h.timber((334, y, 334), (334, y, 355), 4, gold)
    return h

def cargo_ship():
    h = Hull('CargoShip', 'cargo_ship', 'cargo_ship', 80*479/1169, wall=336)
    h.cx = 160
    gold = h.swatch(718, 450, 737, 504, 'side')
    white = h.swatch(1210, 497, 1249, 560, 'side')
    deck = h.swatch(572, 633, 699, 668, 'side')
    cable = h.swatch(1364, 424, 1394, 464, 'side')
    # The bow rakes forward above the waterline. Each station gives the
    # deck half-width, keel half-width, sheer and keel height.
    stations = [(0, 6, 3, 578, 584), (21, 52, 10, 582, 617),
                (44, 86, 23, 587, 741), (85, 113, 66, 594, 750),
                (177, 127, 94, 618, 751), (861, 127, 94, 618, 751),
                (898, 127, 94, 601, 751), (1118, 121, 89, 601, 751),
                (1147, 102, 64, 601, 705), (1169, 61, 30, 601, 663)]
    rings = []
    for d, r, k, y, z in stations:
        chine = min(676, y+(z-y)*.73)
        rings.append([h.at(160+x, row, d) for x, row in
                      [(-r, y), (r, y), (.91*r, chine), (k, z), (-k, z), (-.91*r, chine)]])
    def hull_paint(q, n):
        if abs(n.z) > .78: return deck(q, n) if n.z > 0 else h.swatch(546, 696, 781, 740, 'side')(q, n)
        if n.y < -.65: return h.front(q)
        return h.side(q) if abs(n.x) > .35 else deck(q, n)
    h.m.loft(rings, hull_paint, flat=True)
    for a, b, r in ((22, 86, 54), (86, 177, 101), (177, 1119, 119), (1119, 1169, 72)):
        h.solid(160-r, 160+r, 611, a, b)
    for a, b, y in [(1199, 1378, 476), (1378, 1461, 530), (1190, 1297, 428)]:
        foot = 478 if y == 428 else 604
        h.box(63, 257, y, foot, a-336, b-336, white, h.front, h.side, h.front)
        h.solid(63, 257, y, a-336, b-336, foot)
    h.box(45, 275, 451, 470, 850, 970, white, h.front, h.side)
    h.box(89, 231, 418, 431, 845, 969, white, h.front, h.side)
    h.section(120, 200, [(1008, 529), (1024, 382), (1073, 382), (1085, 529)],
              cable, h.side)
    for a, b, y in [(517, 613, 552), (619, 707, 561), (765, 852, 552),
                    (860, 938, 561), (943, 1024, 552), (1082, 1136, 553), (1137, 1190, 552)]:
        for x in (53, 164):
            h.box(x, x+103, y, 619, a-336, b-336, h.swatch(a+4, y+5, b-4, 591, 'side'),
                  side=h.side)
    for d in (392, 714):
        h.box(140, 180, 428, 618, d-14, d+14, gold, side=h.side)
        h.box(151, 169, 452, 469, d-204, d, gold, side=h.side)
        h.timber((160, 519, d), (160, 462, d-65), 8, gold)
        h.timber((160, 468, d-204), (160, 526, d-204), 3, cable)
        h.box(154, 166, 514, 535, d-210, d-198, gold)
    for d, y, foot in ((87, 494, 599), (936, 273, 419)):
        h.timber((160, y, d), (160, foot, d), 7, gold)
        for row in (y+27, y+59): h.timber((131, row, d), (189, row, d), 4, gold)
    for x in (38, 282):
        for d in range(184, 880, 68): h.timber((x, 594, d), (x, 619, d), 3, gold)
        h.timber((x, 594, 183), (x, 594, 875), 3, gold)
    return h


def aircraft(h, sections, skin, count=12):
    # Stations from nose to tail, in the side elevation. The front elevation
    # gives the breadth where the fuselage is widest.
    def paint(q, n):
        if n.y < -.72: return h.front(q)
        if abs(n.x) > .37: return h.side(q)
        return skin(q, n)
    rings = [[h.at(h.cx+r*math.cos(t), (a+b)/2+(b-a)*math.sin(t)/2, d-h.w)
              for t in (math.tau*i/count for i in range(count))] for d, a, b, r in sections]
    h.m.loft(rings, paint)
    for (a, y, z, r), (b, yy, zz, rr) in zip(sections, sections[1:]):
        h.solid(h.cx-r, h.cx+r, min(y, yy), a-h.w, b-h.w, max(z, zz))

def wings(h, stations, skin, face):
    for sign in (-1, 1):
        rings = []
        for x, y, lead, trail, thick in stations:
            rings.append([h.at(h.cx+sign*x, row, d-h.w) for row, d in
                         [(y, lead), (y+thick, lead), (y+thick, trail), (y, trail)]])
        h.m.loft(rings[::sign], lambda q, n: face(q, n) if n.y < -.65 else skin(q, n), flat=True)
        for (x, y, a, b, t), (xx, yy, aa, bb, tt) in zip(stations, stations[1:]):
            l, r = sorted((h.cx+sign*x, h.cx+sign*xx))
            h.solid(l, r, min(y, yy), (a+aa)/2-h.w, (b+bb)/2-h.w, max(y+t, yy+tt))

def wheel(h, x, d, r, half, tyre):
    h.m.loft([[h.at(x+offset, h.g-r-r*math.sin(t), d-h.w+r*math.cos(t))
               for t in (i*math.tau/8 for i in range(8))] for offset in (-half, half)],
             lambda q, n: h.side(q) if abs(n.x) > .8 else tyre(q, n))
    h.solid(x-half, x+half, h.g-2*r, d-h.w-r, d-h.w+r)

def airliner():
    h = Hull('Airliner', 'airliner', 'airliner', 36*284/875, wall=637)
    h.cx = 307
    skin = h.swatch(810, 505, 1075, 522, 'side')
    tyre = h.swatch(209, 627, 219, 648)
    aircraft(h, [(637, 563, 571, 4), (650, 544, 586, 19), (691, 513, 598, 43),
                 (742, 499, 605, 55), (1236, 499, 604, 55), (1347, 499, 586, 43),
                 (1446, 507, 554, 24), (1489, 515, 536, 10)], skin, 16)
    wings(h, [(40, 550, 929, 1150, 24), (123, 553, 1010, 1174, 16),
              (276, 542, 1182, 1231, 7), (280, 519, 1192, 1229, 6)], skin, h.front)
    wings(h, [(7, 516, 1386, 1465, 9), (116, 507, 1487, 1512, 4)], skin, h.front)
    h.section(301, 313, [(1312-637, 502), (1360-637, 480), (1455-637, 373),
                          (1492-637, 372), (1458-637, 513)], skin)
    for x in (177, 436):
        h.box(x-8, x+8, 554, 585, 366, 405, skin)
        h.m.loft([[h.at(x+r*math.cos(t), 596+r*math.sin(t), d-h.w)
                   for t in (math.tau*i/16 for i in range(16))]
                  for d, r in [(928, 29), (938, 33), (1009, 31), (1047, 17)]],
                 lambda q, n: h.front(q) if abs(n.y) > .8 else h.side(q) if abs(n.x) > .45 else skin(q, n))
        h.solid(x-30, x+30, 566, 291, 410, 626)
    for centre in (193, 420):
        h.timber((centre, 566, 442), (centre, 640, 442), 8, tyre)
        h.box(centre-7, centre+7, 635, 644, 434, 465, tyre)
        for d in (1073, 1098):
            for x in (centre-10, centre+10): wheel(h, x, d, 14, 6, tyre)
    h.timber((307, 603, 109), (307, 644, 109), 6, tyre)
    for x in (300, 314): wheel(h, x, 746, 11, 5, tyre)
    return h

def small_plane():
    h = Hull('SmallPlane', 'small_plane', 'small_plane', 8*312/675, wall=837)
    h.cx = 406
    skin = h.swatch(109, 431, 289, 446)
    teal = h.swatch(915, 545, 976, 564, 'side')
    tyre = h.swatch(284, 621, 300, 652)
    aircraft(h, [(867, 502, 554, 39), (892, 486, 570, 65), (950, 485, 584, 76),
                 (1009, 425, 594, 79), (1146, 447, 589, 74), (1294, 470, 569, 48),
                 (1452, 482, 538, 21), (1494, 493, 524, 13)], skin, 10)
    wings(h, [(0, 427, 1003, 1150, 29), (331, 429, 1008, 1144, 25),
              (371, 432, 1019, 1127, 22), (382, 441, 1043, 1103, 9)], skin, h.front)
    wings(h, [(8, 504, 1392, 1483, 13), (116, 509, 1476, 1512, 5)], teal, teal)
    h.section(400, 412, [(1320-837, 481), (1372-837, 462), (1433-837, 359),
                         (1466-837, 359), (1483-837, 370), (1494-837, 514)], skin)
    for sign in (-1, 1):
        x = 406+114*sign
        h.timber((406+55*sign, 577, 174), (x, 637, 147), 12, skin)
        h.timber((406+71*sign, 565, 156), (406+241*sign, 450, 202), 9, skin)
        wheel(h, x, 984, 31, 12, tyre)
    h.timber((406, 536, 582), (406, 598, 609), 6, skin)
    h.m.lathe(h.at(400, 598, 609), (1, 0, 0), [(0, 15*h.s), (12*h.s, 15*h.s)], 8, tyre, True)
    h.box(398, 414, 357, 640, 18, 28, tyre, h.front, h.side, h.front)
    h.m.lathe(h.at(406, 522, 0), (0, 1, 0), [(0, 4*h.s), (16*h.s, 17*h.s),
              (33*h.s, 18*h.s)], 10, skin, True)
    return h

def metro_station():
    h = Hull('MetroStation', 'metro_station', 'metro_station', 20*543/1080, wall=1242)
    h.cx = 568
    stone = h.swatch(1410, 577, 1451, 738, 'side')
    rail = h.swatch(451, 603, 617, 628)
    h.box(68, 1070, 296, 489, 0, 231, stone, h.front, h.side, h.front)
    h.box(48, 1092, 287, 341, -68, 255, stone, h.front, h.side, h.front)
    h.box(28, 1108, 488, 539, -69, 257, stone, h.front, h.side, h.front)
    h.solid(30, 1106, 287, -69, 257, 539)
    for x, width, top in ((91, 23, 281), (414, 18, 266), (760, 18, 266), (1047, 23, 281)):
        for d in (-14, 206):
            h.box(x-width, x+width, top, h.g, d-width, d+width, stone, h.front)
            h.solid(x-width, x+width, top, d-width, d+width)
    h.box(330, 840, 672, h.g, 146, 217, stone, h.front, None, h.front)
    h.solid(330, 840, 672, 146, 217)
    h.box(317, 829, 636, 674, 66, 217, stone, h.front)
    h.solid(317, 829, 636, 66, 217, 674)
    for a, b in ((55, 104), (337, 434), (741, 836), (1036, 1082)):
        h.box(a, b, 766, h.g, -49, 0, stone, h.front)
        h.solid(a, b, 766, -49, 0)
    for x, sign in ((119, 1), (1017, -1)):
        for i in range(12):
            a, b = sorted((x+sign*i*17, x+sign*(i+1)*17))
            y = 806-(i+1)*14
            h.box(a, b, y, min(h.g, y+43), 72, 144, stone, h.front, h.side)
            h.solid(a, b, y, 72, 144, min(y+43, h.g))
        for d in (70, 145):
            h.timber((x, 765, d), (x+sign*204, 599, d), 6, rail)
            for i in range(5):
                y, a = 765-i*41.5, x+sign*51*i
                h.timber((a, y, d), (a, y+42, d), 5, rail)
        a, b = sorted((x+sign*29, x+sign*171))
        h.push([(a, 802), (b, 802), (b if sign == 1 else a, 695)], 68, 145,
               back='front', sides=stone, top=stone)
    return h

def build(n):
    h = globals()[n]()
    h.save()
    o = bpy.data.objects['Body']; print('HOUSE', n, h.m.tris, 'triangles', tuple(round(v, 1) for v in o.dimensions), 'y from', round(min(v.co.y for v in o.data.vertices), 2), 'metres per pixel', round(h.s, 5))
if __name__ == '__main__':
    for n in sys.argv[sys.argv.index('--')+1:]: build(n)
