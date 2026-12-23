"""Buildings of the island. blender -b --factory-startup --python-exit-code 1 -P scripts/models/island_houses.py -- <picture name> [...]
Each is measured from concept/buildings/<name>.webp by hull.py. Metres are its height from the ground to the highest point."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()/'scripts/models'))
from hull import *

def step_tower():
    return Hull('StepTower', 'step_tower', 'step_tower', 27).bands()

def hideout():
    return Hull('Hideout', 'hideout', 'hideout', 6).bands(eps=9)

def mahal():
    h = Hull('Mahal', 'mahal', 'mahal', 24, wall=1000)
    h.box(121, 816, 336, h.g, 0, 411, h.flat, h.front, h.side, h.back)
    h.solid(121, 816, 336, 0, 411)
    for y in (336, 525, 719):
        h.box(113, 823, y, y+18, -6, 420, h.flat, h.front, h.side, h.back)
    for y in (368, 557):
        h.box(313, 626, y, y+166, -48, 0, h.flat, h.front, h.side)
        h.box(299, 638, y-9, y+5, -57, 0, h.flat, h.front, h.side)
    h.box(118, 819, 280, 336, 0, 412, h.flat, h.front, h.side, h.front)
    h.turret(468, 206, [(291, 130), (245, 130), (244, 141), (211, 141),
        (198, 132), (159, 126), (126, 108), (102, 76), (88, 53),
        (67, 12), (51, 16), (37, 6), (13, 2)], 13)
    # Four cupolas in front elevation, two distinct depth stations at the side.
    stone = h.swatch(139, 221, 146, 269)
    for x, d in ((173, 54), (282, 357), (655, 357), (760, 54)):
        for dx in (-29, 29):
            for dd in (-24, 24):
                h.box(x+dx-5, x+dx+5, 210, 284, d+dd-5, d+dd+5, stone)
        h.turret(x, d, [(218, 40), (210, 52), (201, 42), (171, 36),
                        (152, 22), (143, 6), (120, 2)], 8, sample=173)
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

def fort_tower():
    h = Hull('FortTower', 'fort_tower', 'fort_tower', 17, wall=866)
    shaft(h, 445, 248, [(960, 273), (919, 273), (910, 264), (754, 264),
        (738, 274), (726, 264), (575, 264), (562, 274), (547, 264),
        (410, 264), (395, 274), (377, 264)], 10, 1110, 240)
    rock = h.swatch(995, 433, 1125, 528, 'side')
    for i in range(10):
        t = math.tau*i/10
        a, b = 445+225*math.sin(t), 248-225*math.cos(t)
        h.box(a-34, a+34, 281+(i%3)*10, 380, b-35, b+35, rock, h.front if i == 0 else None)
    h.turret(446, 248, [(195, 94), (179, 94), (167, 79), (126, 69), (98, 32), (89, 10), (42, 3)], 6)
    for x in (383, 509):
        for d in (195, 301): h.box(x-10, x+10, 191, 379, d-10, d+10, h.swatch(371, 207, 384, 270))
    h.solid(199, 691, 377, 2, 494)
    return h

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

# Group 1, city: helpers. Things that stand out are built, and their drawing on the wall behind is painted over in the atlas.
def iron_of(h, l, t, r, b):
    """Group 1. The dark iron of a painted rail alone: the darkest paint of this piece, without what shows through between the bars."""
    a = art(h, l, t, r, b).reshape(-1, 3); a = a[np.argsort(a.sum(1))]; q = a[len(a)//20:len(a)//5]; q = q[np.linspace(0, len(q)-1, 576).astype(int)]; rng = np.random.default_rng(1); rng.shuffle(q); spare(h, 'iron', fit(fit(q.reshape(24, 24, 3), 8, 8), 24, 24)); return wear(h, 2, 2, 22, 22, 'iron')
def fit(a, h, w):
    """Group 1. Resize a piece of picture to h rows and w columns, every source pixel counted."""
    def axis(a, n):
        m = a.shape[0]; e = np.linspace(0, m, n+1); c = np.concatenate([np.zeros((1,)+a.shape[1:]), np.cumsum(a, 0, dtype=np.float64)]); i = np.minimum(e.astype(int), m-1); f = (e-i).reshape((-1,)+(1,)*(a.ndim-1))
        return np.diff(c[i]*(1-f)+c[i+1]*f, axis=0)*n/m
    return axis(axis(a, max(1, h)).swapaxes(0, 1), max(1, w)).swapaxes(0, 1)
def art(h, l, t, r, b):
    """Group 1. A piece of the building's own picture, as painted."""
    return picture(f'buildings/{h.folder}.webp')[t:b, l:r].copy()
def cleaned(a):
    """Group 1. A piece of picture with the studio grey in it replaced by the nearest paint."""
    return spread(a, 48, np.abs(a-np.array([128, 128, 128])/255).max(2) > .03)
def place(h, view, ox, oy, axis='d'):
    """Group 1. Lay a view on upright faces by position: ox is the depth or column of its left edge, oy the row of its top."""
    return lambda pts, n=None: [h.A.uv(view, (p.y/h.s if axis == 'd' else h.cx+p.x/h.s)-ox, h.g-p.z/h.s-oy) for p in pts]
def deck(h, l, t, r, b, x0, x1, d0, d1):
    """Group 1. Roof paint: this piece of the top picture laid over the roof itself, without what stands in the street before it."""
    return lambda pts, n=None: [h.A.uv('top', l+(h.cx+p.x/h.s-x0)/(x1-x0)*(r-l), b-(p.y/h.s-d0)/(d1-d0)*(b-t)) for p in pts]
def tiled(a, w):
    """Group 1. A piece of picture repeated to w columns, every second one turned round so the ends meet."""
    return np.concatenate([a, a[:, ::-1]]*(w//a.shape[1]//2+1), 1)[:, :w]
def stacked(a, h):
    """Group 1. A piece of picture repeated downwards to h rows, starting upside down so it carries on from itself."""
    return np.concatenate([a[::-1], a]*(h//a.shape[0]//2+1))[:h]
def frustum(h, x0, x1, d0, d1, y0, y1, grow, paint):
    """Group 1. Capital: as wide as the column at its foot y1, wider by grow at its top y0."""
    a, b = [[h.at(x, y, d) for x, d in ((x0-g, d0-g), (x1+g, d0-g), (x1+g, d1+g), (x0-g, d1+g))] for y, g in ((y0, grow), (y1, 0))]; h.m.loft([b, a], paint, True, True, True)
def fence(h, path, height, every, thick, iron, rows=2):
    """Group 1. Rail along foot points: closed hand rail, flat bars under it and flat posts."""
    handrail(h, [(x, y-height, d) for x, y, d in path], thick*1.5, iron)
    for a, b in zip(path, path[1:]):
        for i in range(rows): k = height*(i+1)/(rows+1); flatbar(h, (a[0], a[1]-k, a[2]), (b[0], b[1]-k, b[2]), thick*.7, iron)
    posts = [path[0]]
    for a, b in zip(path, path[1:]): n = max(1, round(math.dist(a, b)/every)); posts += [tuple(p+(q-p)*i/n for p, q in zip(a, b)) for i in range(1, n+1)]
    for q in posts: flatbar(h, q, (q[0], q[1]-height, q[2]), thick, iron, (1, 0, 0) if abs(path[0][0]-path[-1][0]) > abs(path[0][2]-path[-1][2]) else (0, 1, 0))
def potted(h, x, d, profile, jar, soil, solid=True):
    """Group 1. A turned jar. jar: its view, left to right and top to bottom, wrapped round it."""
    c = h.at(x, h.g, d); w, t = h.A.solid[jar].shape[::-1]; r = max(q[1] for q in profile); y0, y1 = profile[-1][0], profile[0][0]
    basin(h, x, d, profile, 8, lambda pts, n=None: [h.A.uv(jar, w/2+min(1, max(-1, (p-c).dot(V((-n.y, n.x, 0)).normalized())/h.s/r))*(w/2-3), 2+min(1, max(0, (h.g-p.z/h.s-y0)/(y1-y0)))*(t-4)) for p in pts], soil)
    if solid: h.solid(x-r*.9, x+r*.9, y0, d-r*.9, d+r*.9)
def stamp(h, a, l, t, r, b, view='front'):
    """Group 1. Paint a piece of picture over this place of a view, in the atlas."""
    x, y, sx, sy, cl, ct = h.A.at[view][:6]; x0, x1, y0, y1 = (round(q) for q in (x+(l-cl)*sx, x+(r-cl)*sx, y+(t-ct)*sy, y+(b-ct)*sy))
    h.A.rgb[y0:y1, x0:x1] = fit(a, y1-y0, x1-x0); h.A.ground[y0:y1, x0:x1] = False; h.A.solid[view][int(t-ct):int(b-ct), int(l-cl):int(r-cl)] = True
def spare(h, name, a, scale=None, free=None):
    """Group 1. Lay a piece of picture into an empty corner of the atlas as a view of its own, measured in its own pixels."""
    A = h.A; k = scale or A.at['front'][2]; hh, ww = max(2, round(a.shape[0]*k)), max(2, round(a.shape[1]*k)); H, W = hh+2*PAD, ww+2*PAD
    used = getattr(A, 'used', None)
    if used is None:
        used = A.used = np.zeros((A.size, A.size), bool)
        for x, y, sx, sy, l, t, r, b in A.at.values(): used[y-PAD:round(y+(b-t)*sy)+PAD, x-PAD:round(x+(r-l)*sx)+PAD] = True
    c = np.pad(np.cumsum(np.cumsum(used, 0), 1), ((1, 0), (1, 0))); full = c[H:, W:]-c[:-H, W:]-c[H:, :-W]+c[:-H, :-W]; at = np.argwhere(full == 0)
    if not len(at): raise SystemExit(f'no room in the atlas for {name}: {ww} x {hh}')
    y, x = at[0]; used[y:y+H, x:x+W] = True; A.rgb[y:y+H, x:x+W] = np.pad(fit(a, hh, ww), ((PAD, PAD), (PAD, PAD), (0, 0)), 'edge'); A.ground[y:y+H, x:x+W] = False
    A.at[name] = (int(x)+PAD, int(y)+PAD, ww/a.shape[1], hh/a.shape[0], 0, 0, a.shape[1], a.shape[0]); A.solid[name] = np.ones(a.shape[:2], bool)
def repaint(h):
    """Group 1. Write the mended atlas back into the pictures of the material."""
    for n, rgb in ((h.name, h.A.rgb), (h.name+'_RMA', h.A.mask(metal=.25)), (h.name+'_MASK', np.repeat(h.A.ground[..., None], 3, 2))):
        im = bpy.data.images[n]; a = np.ones((h.A.size, h.A.size, 4), np.float32); a[..., :3] = np.clip(rgb, 0, 1)[::-1]; im.pixels.foreach_set(a.ravel()); im.update(); im.pack()
def wear(h, l, t, r, b, view='front'):
    """Group 1. Lay this piece of a view exactly over a face: left to right across it, top to bottom down it. l > r turns it round."""
    def paint(pts, n=None):
        n = n or (pts[1]-pts[0]).cross(pts[-1]-pts[0]).normalized(); u = V((1, 0, 0)) if abs(n.z) > .9 else V((-n.y, n.x, 0)).normalized(); v = V((0, 1, 0)) if abs(n.z) > .9 else V((0, 0, 1))
        q = np.array([(p.dot(u), p.dot(v)) for p in pts]); lo = q.min(0); d = np.maximum(np.ptp(q, 0), 1e-6); lo_, hi_ = min(l, r)+1.2, max(l, r)-1.2
        return [h.A.uv(view, min(max(l+(x-lo[0])/d[0]*(r-l), lo_), hi_), min(max(b-(y-lo[1])/d[1]*(b-t), t+1.2), b-1.2)) for x, y in q]
    return paint
def slab(h, x0, x1, y0, y1, d0, d1, paint, front=None, side=None, back=None, skip='', top=None):
    """Group 1. A box without the faces nobody can see. skip: letters of f front, b back, l left, r right, t top, u under."""
    a, b = h.at(x0, y1, d0), h.at(x1, y0, d1); (x, y, z), (X, Y, Z) = a, b
    for k, q, p in (('f', [(x, y, z), (X, y, z), (X, y, Z), (x, y, Z)], front), ('b', [(X, Y, z), (x, Y, z), (x, Y, Z), (X, Y, Z)], back), ('l', [(x, Y, z), (x, y, z), (x, y, Z), (x, Y, Z)], side),
                    ('r', [(X, y, z), (X, Y, z), (X, Y, Z), (X, y, Z)], side), ('t', [(x, y, Z), (X, y, Z), (X, Y, Z), (x, Y, Z)], top), ('u', [(x, Y, z), (X, Y, z), (X, y, z), (x, y, z)], None)):
        if k not in skip: h.m.face(q, p or paint, True)
def backing(h, x0, x1, y0, y1, d, pieces, view='side'):
    """Group 1. Back wall from upright strips of a view, each about as wide as in the picture. pieces: (left, right), left > right turns a strip round. Seen from behind, from the building's right end."""
    total = sum(abs(r-l) for l, r in pieces); at = x1
    for l, r in pieces:
        to = at-abs(r-l)/total*(x1-x0); q = [h.at(at, y1, d), h.at(to, y1, d), h.at(to, y0, d), h.at(at, y0, d)]
        h.m.face(q, lambda pts, n, l=l, r=r, a=at, b=to: [h.A.uv(view, l+(r-l)*min(max((a-(h.cx+p.x/h.s))/(a-b), .004), .996), h.g-p.z/h.s) for p in pts], True); at = to
def crown(h, x0, x1, y0, y1, d0, d1, t, floor, front, side, back, top, inner, ground):
    """Group 1. Parapet with thickness and the roof floor behind it. y0 its top, y1 where its outside starts, floor the row of the roof. t: its thickness, or left, right, front and back."""
    l, r, f, b = t if isinstance(t, tuple) else (t,)*4; o = [(x0, d0), (x1, d0), (x1, d1), (x0, d1)]; i = [(x0+l, d0+f), (x1-r, d0+f), (x1-r, d1-b), (x0+l, d1-b)]
    for k in range(4):
        j = (k+1) % 4; P = lambda q, y: h.at(q[0], y, q[1])
        h.m.face([P(o[k], y1), P(o[j], y1), P(o[j], y0), P(o[k], y0)], (front, side, back, side)[k], True) if k != 2 or back else None; h.m.face([P(o[k], y0), P(o[j], y0), P(i[j], y0), P(i[k], y0)], top, True)
        h.m.face([P(i[j], floor), P(i[k], floor), P(i[k], y0), P(i[j], y0)], inner, True)
    h.m.face([h.at(q[0], floor, q[1]) for q in i], ground, True)
def rim(h, outer, inner, y0, y1, floor, paint, top, inside, ground, leave=()):
    """Group 1. The same for any outline: outer and inner hold as many (column, depth) points, anticlockwise from above. paint: its outside, leave: outer faces drawn elsewhere."""
    n = len(outer); P = lambda q, y: h.at(q[0], y, q[1])
    for k in range(n):
        j = (k+1) % n; k in leave or h.m.face([P(outer[k], y1), P(outer[j], y1), P(outer[j], y0), P(outer[k], y0)], paint, True); h.m.face([P(outer[k], y0), P(outer[j], y0), P(inner[j], y0), P(inner[k], y0)], top, True); h.m.face([P(inner[j], floor), P(inner[k], floor), P(inner[k], y0), P(inner[j], y0)], inside, True)
    h.m.face([P(q, floor) for q in inner], ground, True)
def rear(h, x0, x1, y0, y1, d, pieces):
    """Group 1. The back wall: the back picture when it is drawn, until then strips of the side."""
    if h.far: h.m.face([h.at(x1, y1, d), h.at(x0, y1, d), h.at(x0, y0, d), h.at(x1, y0, d)], h.back, True)
    else: backing(h, x0, x1, y0, y1, d, pieces)
def there(h, view='back'):
    """Group 1. Where a column and a row of the back or left picture lie on the building."""
    (l, t, r, b), (x0, x1, d0, d1) = h.far[view == 'left'], h.far[2]; a, c = (d0, d1) if view == 'left' else (x0, x1); k = (r-l)/(c-a); return lambda q: a+(r-q)/k, lambda y: h.g-(b-y)/k
def stuck(h, view, l, t, r, b, wall, out, skip=''):
    """Group 1. A pipe, box, cooler or ledge standing out of the back or left wall where that picture shows it. wall: depth or column of the wall, out: how far it stands out. Its edges carry on its own paint. skip: as for slab."""
    col, row = there(h, view); back = view == 'back'; R, B = h.far[not back][2:]; k = 1/(col(0)-col(1))
    def paint(pts, n):
        uv = []
        for p in pts:
            across, depth = (h.cx+p.x/h.s, p.y/h.s) if back else (p.y/h.s, h.cx+p.x/h.s); x, y = R-(across-col(R))*k, B-p.z/h.s*k; m = 1.5+.35*min(r-l, b-t)*(1-min(1, abs(depth-wall)/out))
            if abs(n.z) > .7: y += m if n.z > 0 else -m
            elif abs(n.x if back else n.y) > .7: x += m if abs(x-l) < abs(x-r) else -m
            uv.append(h.A.uv(view, min(r-1.2, max(l+1.2, x)), min(b-1.2, max(t+1.2, y))))
        return uv
    if back: slab(h, col(r), col(l), row(t), row(b), wall-.3, wall+out, paint, paint, paint, paint, skip='f'+skip, top=paint)
    else: slab(h, wall-out, wall+.3, row(t), row(b), col(r), col(l), paint, paint, paint, paint, skip='r'+skip, top=paint)
def shift(h, l, t, r, b, dx, dy, view='front'):
    """Group 1. Paint this place with what the picture shows dx to the right and dy below."""
    stamp(h, art(h, l+dx, t+dy, r+dx, b+dy), l, t, r, b, view)
def sole(h, x0, x1, d0, d1):
    """Group 1. The underside of a building on the ground."""
    slab(h, x0, x1, h.g-1, h.g, d0, d1, h.dark, skip='fblrt')
def basin(h, x, d, profile, count, paint, soil=None):
    """Group 1. A pot: sides from its foot up, the top closed with soil or left to the leaves."""
    ring = lambda y, r: [h.at(x+r*math.cos(math.tau*(i+.5)/count), y, d+r*math.sin(math.tau*(i+.5)/count)) for i in range(count)]; rs = [ring(*q) for q in profile]; ys = [q[0] for q in profile]
    for a, b in zip(rs, rs[1:]):
        for i in range(count): j = (i+1) % count; h.m.face([a[i], a[j], b[j], b[i]], paint, count < 6)
    if soil: h.m.face(rs[-1], soil, True)
def hedge(h, x0, x1, y0, y1, d0, d1, green, leaf, count):
    """Group 1. Planting in a box: a green body and leaves standing out of it."""
    slab(h, x0, x1, y0+(y1-y0)*.35, y1, d0, d1, green, skip='bu')
    for i in range(count): blades(h, x0+(x1-x0)*(i+.5)/count, y0+(y1-y0)*.75, (d0+d1)/2, (y1-y0)*1.25, 4, leaf, i*1.3, 1.1, .7, 'palm', True)
def both(h, q, paint, paint2=None):
    """Group 1. A thin sheet with its two sides three millimetres apart, so both stay when the points are welded."""
    n = (q[1]-q[0]).cross(q[2]-q[0]).normalized()*.0015; h.m.face([p+n for p in q], paint, True); h.m.face([p-n for p in q][::-1], paint2 or paint, True)
def flatbar(h, a, b, wide, paint, ref=(0, 0, 1)):
    """Group 1. Flat iron between two points, seen from both sides: four triangles. ref: the way its width runs."""
    a, b = h.at(*a), h.at(*b); w = V(ref)*h.s*wide/2; q = [a-w, b-w, b+w, a+w]; both(h, q, paint)
def handrail(h, path, thick, paint):
    """Group 1. Three-sided bar along a path, corners closed."""
    k = thick*h.s/2; pts = [h.at(*p) for p in path]; rings = []
    for i, p in enumerate(pts):
        d = ((pts[min(i+1, len(pts)-1)]-p).normalized()+(p-pts[max(i-1, 0)]).normalized()); m = d.length/2 if 0 < i < len(pts)-1 else 1; d.normalize(); w = d.cross(V((0, 0, 1))).normalized()/max(m, .4)
        rings.append([p-w*k+V((0, 0, k)), p+w*k+V((0, 0, k)), p-V((0, 0, k))])
    h.m.loft(rings, paint, caps=False, flat=True)
def blades(h, x, y, d, long, count, leaf, turn=0, rise=.75, wide=.3, view='front', slim=False):
    """Group 1. Leaves that spring from one place: pointed, seen from both sides, standing up or hanging down (negative rise). leaf: left foot, right foot and tip of one leaf in the picture."""
    c = h.at(x, y, d); uv = [h.A.uv(view, *p) for p in leaf]
    for i in range(count):
        a = turn+math.tau*i/count; up = rise*(1 if i % 2 else 1.35); out = V((math.cos(a), math.sin(a), 0)); w = V((-out.y, out.x, 0))*long*h.s*wide/2; tip = c+(out+V((0, 0, up))).normalized()*long*h.s; mid = c+out*long*h.s*.12+V((0, 0, .3*long*h.s*(1 if up > 0 else -.3)))
        if slim: mid = c
        f = [((uv[0][0]+uv[1][0])/2, (uv[0][1]+uv[1][1])/2), uv[0], uv[2], uv[1]]; k = slice(1, 4) if slim else slice(0, 4); both(h, [c, mid-w, tip, mid+w][k], lambda p, n: f[k], lambda p, n: f[k][::-1])


def tower_flats():
    h = Hull('TowerFlats', 'tower_flats', 'tower_flats', 39, wall=1087)
    plaster, stone, clay = h.swatch(1222, 460, 1242, 520, 'side'), h.swatch(1171, 204, 1233, 225, 'side'), h.swatch(4, 18, 100, 27, 'bed')
    iron, orange = iron_of(h, 330, 108, 515, 131), wear(h, 650, 443, 836, 456)
    # Clean bay: window, cooler and wall without rail and plants, painted into all 22 bays.
    wall = art(h, 641, 83, 686, 103)
    spare(h, 'cooler', art(h, 479, 82, 513, 104)); spare(h, 'pipes', art(h, 1146, 72, 1168, 1005), .8*h.A.at['front'][2])
    pane = np.concatenate([art(h, 379, 154, 470, 183), art(h, 379, 160, 470, 183)[::-1]]); spare(h, 'palm', art(h, 455, 943, 507, 1005)); spare(h, 'bed', art(h, 335, 975, 440, 1004)); spare(h, 'bloom', art(h, 760, 106, 812, 128))
    for y in (72, 146, 221, 295, 369, 455, 529, 603, 688, 762, 836):
        for a in (323, 639):
            stamp(h, np.concatenate([wall, wall[::-1], wall]), a+1, y+5, a+56, y+61); stamp(h, np.concatenate([wall, wall[::-1], wall])[:, ::-1], a+146, y+5, a+(196 if a < 400 else 199), y+61); stamp(h, pane, a+56, y+7, a+147, y+61)
    strip = art(h, 330, 283, 518, 296)
    floors = [(132, 149), (206, 223), (281, 297), (355, 371), (429, 443), (515, 531), (590, 606), (664, 677), (749, 765), (824, 840), (897, 907.3)]
    for t, b in floors:
        for a, c in ((324, 519), (640, 838)): stamp(h, strip, a, t+1, c, b-1)
    column = art(h, 1221, 72, 1242, 1005)
    stamp(h, column, 1146, 72, 1168, 1005, 'side'); stamp(h, art(h, 1094, 72, 1104, 1005), 1076, 72, 1088, 1005, 'side')
    for a, c in ((340, 434), (729, 825)): stamp(h, art(h, a, 934, c, 974), a, 934, c, 990); stamp(h, art(h, a, 926, c, 932), a-9, 990, c+9, 1004); stamp(h, art(h, 296, 940, 304, 1000), a-10, 945, a, 1004); stamp(h, art(h, 296, 940, 304, 1000), c, 945, c+9, 1004)
    for a, c in ((453, 519), (644, 712)): stamp(h, art(h, a, 936, c, 943), a, 943, c, 1000)
    # Body, middle shaft and ground floor stand at three depths, as the side view shows.
    slab(h, 291, 869, 73, 907, -8, 186, stone, h.front, h.side, skip='bt')
    slab(h, 523, 638, 73, 906.6, -35, -7.6, stone, h.front, plaster, skip='btu')
    slab(h, 291, 869, 922, h.g, -55, 186, stone, h.front, h.side, skip='bt')
    rear(h, 291, 869, 73, h.g, 186, [(1170, 1273), (1273, 1170), (1170, 1273), (1273, 1170), (1170, 1273)])
    h.solid(291, 869, 57, 0, 181); h.solid(291, 869, 906, -55, 0)
    for y0, y1 in ((56, 73), (442, 457), (675, 690), (907, 922)):
        slab(h, 286, 874, y0, y1, -59, 191, stone, h.front, h.side, h.back if h.far else orange if y0 != 56 else wear(h, 650, 57, 815, 72))
        slab(h, 520, 640, y0-(0 if y0 == 56 else 3), y1+1, -65, -58, clay, h.front, clay, skip='')
    slab(h, 288, 872, 291, 295, -11, 188, clay, clay, clay, clay, skip='')
    # Roof: parapet with floor behind it, higher blocks on the corners and in the middle.
    # The floor of the top picture fills the floor of the roof; pipes and hatch are built, so clean tiles cover them there: whole tiles from the left, seven and three away.
    sky = picture('buildings/top_1.webp'); lid = sky[227:282, 553:592].copy(); red = sky[111:138, 38:58].copy()
    stamp(h, sky[131:382, 494:518].copy(), 608, 131, 632, 382, 'top'); stamp(h, sky[220:292, 498:549].copy(), 547, 220, 598, 292, 'top'); spare(h, 'lid', lid, 1); spare(h, 'cap', red, 1); spare(h, 'coping', np.concatenate([sky[383:400, 62:326], sky[383:400, 444:708]], 1), .8)
    col, deep = lambda x: 306+(x-53)/663*548, lambda y: 172-(y-133)/247*211
    cap, coping = wear(h, 0, 0, 20, 27, 'cap'), h.swatch(2, 1, 526, 16, 'coping')
    crown(h, 290, 870, 36, 56, -55, 188, 16, 52, h.front, h.side, h.back if h.far else wear(h, 345, 37, 516, 56), coping, coping, deck(h, 53, 133, 716, 380, 306, 854, -39, 172))
    for a, b, d, e in ((288, 342, -57, -8), (818, 872, -57, -8), (288, 334, 150, 190), (826, 872, 150, 190), (520, 640, -63, -20), (560, 634, 151, 191)):
        slab(h, a, b, 29, 56, d, e, coping, h.front if d < 0 else coping, h.side if a not in (520, 560) else plaster, h.back if h.far and d > 0 else coping, skip='u', top=cap if a != 560 else coping)
    slab(h, col(553), col(592), 45, 52.4, deep(282), deep(227), h.dot(20, 25, 'lid'), skip='u', top=wear(h, 0, 0, 39, 55, 'lid'))
    pale = h.dot(15, 45, 'pipes')
    for x in (614.3, 623.7): handrail(h, [(col(x), 49, -39), (col(x), 49, 172)], 5, pale)
    for y in (179, 269): slab(h, col(608), col(630), 46, 52.4, deep(y+3.5), deep(y-3.5), h.dot(5, 45, 'pipes'), skip='u')
    # Balconies: floor, front and ends, iron rail on three sides, a pot or a hanging plant.
    leaf = ((21, 30), (31, 30), (14, 5)); pink = ((14, 15), (34, 17), (24, 3)); hue = {leaf: 'palm', pink: 'bloom'}
    for (t, b) in floors:
        for a, c in ((323, 521), (638, 839)):
            slab(h, a, c, t, b, -58, -8, stone, h.front, h.side, skip='b'); x0, x1, f = a+2, c-2, t-22
            handrail(h, [(x0, f, -8), (x0, f, -56), (x1, f, -56), (x1, f, -8)], 3.6, iron)
            for q in (6, 13): flatbar(h, (x0, t-q, -56), (x1, t-q, -56), 1.8, iron)
            for i in range(4): x = x0+(x1-x0)*i/3; flatbar(h, (x, t, -56), (x, f, -56), 2.6, iron, (1, 0, 0))
            slab(h, a+156, a+190, t-50, t-28, -18, -7.6, stone, wear(h, 0, 0, 34, 22, 'cooler'), wear(h, 25, 2, 33, 18, 'cooler'), skip='b')
    pot = wear(h, 17, 47, 36, 61, 'palm')
    def plant(x, row, long):
        t = floors[row][0]; basin(h, x, -40, [(t, 7), (t-15, 10)], 4, pot, h.dark); blades(h, x, t-13, -40, long*1.15, 5, leaf, x, wide=.62, view='palm', slim=True)
    def hang(x, row, long, paint):
        t = floors[row][0]; blades(h, x, t-19, -57, long, 5, paint, .3, .5, .8, hue[paint], True); blades(h, x, t-19, -59, long*1.7, 3, leaf, -math.pi/2-.7, -2.6, .5, 'palm', True)
    for x, r, l in ((361, 0, 36), (350, 1, 28), (360, 2, 28), (350, 3, 28), (360, 4, 26), (361, 5, 30), (356, 7, 24), (363, 8, 32), (350, 9, 26), (655, 0, 22), (819, 2, 22), (819, 4, 22), (655, 5, 18), (820, 5, 24), (670, 7, 30), (822, 8, 24)): plant(x, r, l)
    for x, r, p in ((377, 6, leaf), (347, 10, leaf), (787, 0, pink), (678, 1, leaf), (678, 3, leaf), (805, 6, pink), (787, 9, leaf)): hang(x, r, 20, p)
    # Sides: two real drain pipes and the coolers.
    for x, s in ((869, 1),) if h.far else ((291, -1), (869, 1)):
        for l, r in ((3, 10), (13, 20)):
            e = sorted((x-s*.4, x+s*4)); slab(h, *e, 72, h.g, 1146+l-1087, 1146+r-1087, wear(h, l, 100, r, 200, 'pipes'), None, wear(h, l, 0, r, 933, 'pipes'), skip='tu'+('r' if s < 0 else 'l'))
    # Back: coolers under the windows and two drain pipes, where the back picture has them.
    if h.far:
        (l, t, r, b), (x0, x1) = h.far[0], h.far[2][:2]; k = (r-l)/(x1-x0); at = lambda q: x0+(r-q)/k; row = lambda q: h.g-(b-q)/k
        for y in (91, 163, 236, 313, 386, 476, 549, 621, 708, 779, 855):
            for q in (504, 754): shell = lambda pts, n, q=q, y=y: [h.A.uv('back', q+16, y+2)]*len(pts); slab(h, at(q+33), at(q), row(y), row(y+25), 185.7, 200, shell, None, None, h.back, skip='f')
        for q in (346, 358): slab(h, at(q+7), at(q), 72, h.g, 185.7, 193, lambda pts, n, q=q: [h.A.uv('back', q+3.5, b-(p.z/h.s)*k) for p in pts], skip='ftu')
    # Street level: entrance frame, step, planters and pots.
    for a, b, y0, y1 in ((523, 541, 922, 1000), (620, 642, 922, 1000), (541, 620, 922, 935)): slab(h, a, b, y0, y1, -61, -54.6, clay, h.front, skip='b')
    slab(h, 498, 664, 1000, h.g, -78, -54.6, stone, stone, skip='')
    for a, b in ((333, 441), (722, 832)):
        slab(h, a, b, 990, h.g, -82, -54.6, clay, wear(h, 4, 17, 104, 28, 'bed'), clay, skip=''); hedge(h, a+3, b-3, 975, 990, -80, -55, wear(h, 4, 3, 100, 13, 'bed'), leaf, 4)
    for x in (481, 680): basin(h, x, -72, [(h.g, 9), (h.g-14, 12), (h.g-18, 12.5)], 6, pot, h.dark); blades(h, x, h.g-16, -72, 42, 8, leaf, .4, 1.2, .42, 'palm')
    repaint(h); return h

def tower_glass():
    h = Hull('TowerGlass', 'tower_glass', 'tower_glass', 66, wall=995); k = .8*h.A.at['front'][2]
    for n, q in (('fern', (282, 940, 346, 990)), ('flower', (246, 252, 300, 272)), ('vine', (258, 270, 276, 304)), ('hedge', (690, 256, 744, 269)), ('tub', (279, 990, 349, 1003))): spare(h, n, art(h, *q))
    # Clean paint: corners and ledges without plants.
    ledges = ((269, 285), (499, 517), (731, 747), (916, 930))
    for y0, y1 in ledges:
        for a, b in ((250, 345), (650, 745)): shift(h, a, y0-19, b, y0, 0, -43); y0 < 900 and shift(h, a, y1+1, b, y1+30, 0, 43)
        for a, b in ((245, 346), (649, 750)): stamp(h, tiled(art(h, 400, y0, 480, y1), b-a), a, y0, b, y1)
        shift(h, 996, y0-19, 1062, y0, 0, -43, 'side'); y0 < 900 and shift(h, 996, y1+1, 1062, y1+30, 0, 43, 'side'); stamp(h, tiled(art(h, 1064, y0, 1124, y1), 84), 978, y0, 1062, y1, 'side')
    stamp(h, tiled(art(h, 254, 934, 276, 1003), 73), 276, 934, 349, 1003); stamp(h, tiled(art(h, 718, 934, 740, 1003), 73), 645, 934, 718, 1003); stamp(h, tiled(art(h, 989, 932, 1014, 1003), 74), 1014, 932, 1088, 1003, 'side')
    if h.far:
        far = picture('buildings/tower_glass_back.webp')
        for y0, y1 in ledges:
            stamp(h, tiled(far[y0-43:y0-1, 1180:1208], 70), 1208, y0-43, 1278, y0-1, 'left') if y0 < 900 else stamp(h, far[y0-65:y0-22, 1200:1278], 1200, y0-43, 1278, y0, 'left')
            stamp(h, tiled(far[y0-1:y1+1, 1130:1206], 74), 1206, y0-1, 1280, y1+1, 'left'); stamp(h, tiled(far[y1+1:y1+34, 1178:1206], 40), 1206, y1+1, 1246, y1+34, 'left')
    stone, band, clay = h.swatch(1050, 300, 1125, 360, 'side'), h.swatch(1070, 736, 1200, 742, 'side'), wear(h, 3, 1, 67, 12, 'tub'); strips = [(1012, 1273), (1273, 1012)]
    # Body, with the glass bay standing before it, bars and mullions before the glass.
    slab(h, 252, 742, 60, 916.3, 15, 280, stone, h.front, h.side, skip='tbu'); slab(h, 250, 744, 929.7, h.g, -10, 280, stone, h.front, h.side, skip='tb'); rear(h, 252, 742, 60, 930, 280, strips); rear(h, 250, 744, 929.7, h.g, 280, strips)
    slab(h, 333, 661, 60, 916.3, 2, 15.3, stone, h.front, h.side, skip='tbu')
    for x in (398, 464, 530, 596): slab(h, x-2, x+2, 60, 916.3, -1, 2.3, stone, h.front, skip='tbu')
    for y in (103, 145, 187, 229, 329, 372, 415, 458, 561, 604, 647, 690, 791, 834, 876): slab(h, 333, 661, y-3, y+3, -3, 2.3, band, h.front, skip='blr')
    for y0, y1 in ledges: slab(h, 246, 748, y0, y1, -15, 282, band, h.front, h.side, skip='b'); rear(h, 246, 748, y0, y1, 282, strips)
    sole(h, 250, 744, -10, 280)
    if h.far:   # drain pipes and window bars on the back, red ribs on the left wall
        for a, b in ((453, 466), (466, 479)): stuck(h, 'back', a, 61, b, 1003, 280, 8, 'tu')
        for y in (103, 145, 187, 229, 329, 372, 415, 458, 561, 604, 647, 690, 791, 834, 876):
            for a, b in ((272, 430), (566, 722)): stuck(h, 'back', a, y-4, b, y+4, 280, 3, 'lr')
        stuck(h, 'left', 999, 61, 1033, 1003, 252, 4.5, 'tu')
    # Roof.
    slab(h, 248, 746, 45, 60, -8, 281.6, band, h.front, h.side, skip='b'); rear(h, 248, 746, 45, 60, 281.6, strips); roof = deck(h, 806, 67, 1500, 402, 248, 746, -8, 282)
    crown(h, 250, 744, 33, 45.3, -5, 280, (32, 32, 20, 38), 43.6, h.front, h.side, None, roof, stone, roof); rear(h, 250, 744, 33, 45.3, 280, strips)
    for a, b, d, e, q in ((248, 342, -7, 41, (810, 346, 866, 400)), (652, 746, -7, 41, (1440, 346, 1496, 400)), (248, 330, 210, 281.7, (810, 54, 866, 108)), (664, 746, 210, 281.7, (1440, 54, 1496, 108))): slab(h, a, b, 25, 45.3, d, e, stone, h.front, h.side, h.back if h.far else h.front, top=wear(h, *q, 'top'), skip='u')
    slab(h, 602, 639, 36, 43.9, 157, 199, stone, top=roof, skip='u')
    for x in (657, 669): handrail(h, [(x, 41, 14), (x, 41, 236)], 5, roof)
    # Entrance frame, planters on the ground and planting on the ledges.
    for a, b, y0, y1 in ((455, 465, 943, h.g), (530, 540, 943, h.g), (465, 530, 943, 952)): slab(h, a, b, y0, y1, -14, -9.7, stone, h.front, stone, skip='b')
    slab(h, 455, 540, h.g-3, h.g, -26, -9.7, stone)
    leaf, pink, vine = ((26, 34), (38, 34), (12, 10)), ((3, 14), (11, 14), (6, 8)), ((4, 4), (14, 4), (9, 32))
    for a, b in ((279, 349), (646, 716)):
        slab(h, a, b, 990, h.g, -34, -9.7, clay, clay, clay, skip='b'); hedge(h, a+2, b-2, 976, 990.3, -32, -9.7, wear(h, 4, 38, 60, 49, 'fern'), leaf, 0); blades(h, (a+b)/2, 990, -21, 46, 8, leaf, .3, 1.2, .5, 'fern', True); h.solid(a, b, 980, -34, -10)
    for x in (744,) if h.far else (250, 744):
        o = (x-22, x+.3) if x == 250 else (x-.3, x+22); slab(h, *o, 990, h.g, 22, 90, clay, clay, clay, skip='r' if x == 250 else 'l'); slab(h, *o, 981, 990.3, 24, 88, wear(h, 4, 38, 60, 49, 'fern'), skip='u'+('r' if x == 250 else 'l')); blades(h, (o[0]+o[1])/2, 990, 56, 46, 8, leaf, .3, 1.2, .5, 'fern', True); h.solid(*o, 980, 22, 90)
    for y0, y1 in ledges:
        for a, b in ((250, 342), (652, 744)):
            slab(h, a, b, y0-6, y0+.3, -12, 15.2, wear(h, 2, 2, 52, 12, 'hedge'), skip='bu')
            for x, paint, view in ((a+14 if a < 400 else b-14, pink, 'flower'), ((a+b)/2, leaf, 'fern'), (b-14 if a < 400 else a+14, leaf, 'fern')): blades(h, x, y0-3, -2, 21, 6, paint, x, .8, .75, view, True)
            blades(h, a+16 if a < 400 else b-16, y0-1, -15.6, 32, 3, vine, -math.pi/2-.3, -3, .5, 'vine', True)
    h.solid(251, 743, 25, 0, 280)
    repaint(h); return h

def tower_round():
    h = Hull('TowerRound', 'tower_round', 'tower_round', 54, wall=992); k = .8*h.A.at['front'][2]
    for n, q in (('fern', (268, 953, 350, 989)), ('tub', (270, 988, 347, 1002)), ('sun', (296, 960, 318, 980))): spare(h, n, art(h, *q))
    for a, b in ((264, 353), (564, 651)): stamp(h, stacked(art(h, a, 921, b, 951), 36), a, 951, b, 987)
    stamp(h, stacked(art(h, 1180, 921, 1276, 951), 38), 1180, 951, 1276, 989, 'side')
    if h.far: far = picture('buildings/tower_round_back.webp'); stamp(h, stacked(far[922:952, 1186:1274], 37), 1186, 952, 1274, 989, 'left'); stamp(h, tiled(far[988:1002, 1140:1180], 88), 1186, 988, 1274, 1002, 'left')
    stone, band, clay = h.swatch(1080, 240, 1130, 275, 'side'), h.swatch(1090, 891, 1170, 896, 'side'), wear(h, 3, 1, 74, 13, 'tub'); strips = [(1075, 1291), (1291, 1075), (1075, 1180)]
    def skin(pts, n):   # the round corner takes the front picture up to its middle, the side picture from there
        return h.front(pts) if -n.y > abs(n.x) else h.side(pts, n)
    def shape(lip, inset=(0, 0, 0, 0)):
        l, r, f, b = inset; q = 80+lip-max(r, f); return [(233-lip+l, -lip+f), (661, -lip+f)]+[(661+(80+lip-r)*math.sin(t), 80-(80+lip-f)*math.cos(t)) for t in (i*math.pi/12 for i in range(1, 7))]+[(741+lip-r, 301+lip-b), (233-lip+l, 301+lip-b)]
    def ends(lip, y0, y1):   # back, and the left side with its square stone corner: the drum of the side picture is only on the right
        rear(h, 233-lip, 741+lip, y0, y1, 301+lip, strips)
        for a, b in ((301+lip, 80), (80, -lip)):
            f = [h.at(233-lip, y, d) for y, d in ((y1, a), (y1, b), (y0, b), (y0, a))]
            h.m.face(f, h.side if h.far else lambda pts, n: [h.A.uv('side', min(1291, 992+(d if (d := p.y/h.s) >= 80 else 164-d)), h.g-p.z/h.s) for p in pts], True)
    # Walls between the ledges: round glass corner, pillars before the windows.
    P = lambda q, y: h.at(q[0], y, q[1]); o = shape(0)
    for k_ in range(1, len(o)):
        a, b = o[k_], o[(k_+1) % len(o)]
        if k_ < len(o)-2: h.m.face([P(a, h.g), P(b, h.g), P(b, 57), P(a, 57)], skin, k_ == len(o)-3)
    ends(0, 57, h.g)
    slab(h, 233, 661, 57, h.g, 4.3, 5, stone, h.front, skip='lrbtu')
    for a, b in ((233, 266), (348, 367), (449, 466), (548, 567), (649, 661)): slab(h, a, b, 57, 889.2, 0, 4.4, stone, h.front, skip='btu'+('l' if a == 233 else ''))
    for a, b in ((233, 266), (348, 367), (392, 413), (499, 520), (548, 567), (649, 661)): slab(h, a, b, 907.6, h.g, 0, 4.4, stone, h.front, skip='btu'+('l' if a == 233 else ''))
    h.m.face([P(e, h.g) for e in o][::-1], h.dark, True)
    def ring(y0, y1, lip, top):
        q = shape(lip); n = len(q)
        for i in range(n-2): h.m.face([P(q[i], y1), P(q[i+1], y1), P(q[i+1], y0), P(q[i], y0)], skin, i in (0, n-3))
        ends(lip, y0, y1)
        h.m.face([P(e, y1) for e in q][::-1], band, True); top and h.m.face([P(e, y0) for e in q], band, True)
    for y0, y1 in ((211, 231), (380, 401), (549, 570), (718, 739), (889, 908)): ring(y0, y1, 11, True)
    ring(37, 57, 11, False)
    # Roof with its rounded wall.
    roof = deck(h, 37, 553, 731, 984, 219, 755, -14, 315)
    rim(h, shape(14), shape(14, (33, 30, 38, 34)), 27, 37, 41, skin, roof, stone, roof, (len(o)-2, len(o)-1)); ends(14, 27, 37); u, v = shape(14), shape(11)
    for i in range(len(u)): j = (i+1) % len(u); h.m.face([P(u[j], 37), P(u[i], 37), P(v[i], 37), P(v[j], 37)], band, True)
    slab(h, 611, 652, 33, 41.3, 199, 240, stone, top=roof, skip='u')
    handrail(h, [(679, 39, 56), (679, 39, 262), (645, 39, 262), (645, 39, 278)], 5, roof)
    # Entrance and planting.
    slab(h, 413, 499, 914, h.g, -5, 4.4, band, h.front, band, skip='b'); slab(h, 408, 504, h.g-3, h.g, -20, .4, band)
    leaf, bloom = ((58, 12), (67, 12), (62, 3)), ((15, 12), (20, 12), (17, 7))
    def bed(x0, x1, d0, d1, skip):
        slab(h, x0, x1, 988, h.g, d0, d1, clay, clay, clay, skip=skip); slab(h, x0+2, x1-2, 981, 988.4, d0+2, d1, wear(h, 6, 24, 76, 35, 'fern'), skip='u'); h.solid(x0, x1, 980, d0, d1)
        for t in (.17, .5, .83):
            x, d = (x0+(x1-x0)*t, (d0+d1)/2) if x1-x0 > d1-d0 else ((x0+x1)/2, d0+(d1-d0)*t); blades(h, x, 986, d, 32, 7, leaf, t*5, 1.1, .5, 'fern', True); blades(h, x+4, 970, d-3, 9, 5, bloom, t, .4, 1, 'sun', True)
    bed(270, 347, -22, 4.4, 'b'); bed(567, 648, -22, 4.4, 'b'); bed(740.6, 763, 196, 278, 'l')
    if h.far:   # planter on the left, pipes and box on the back
        col = there(h, 'left')[0]; bed(212, 233.4, col(1272), col(1190), 'r')
        for a, b in ((361, 374), (375, 389)): stuck(h, 'back', a, 899, b, 1002, 301, 13)
        for q in ((511, 912, 606, 921), (616, 908, 625, 1002)): stuck(h, 'back', *q, 301, 6)
        stuck(h, 'back', 586, 937, 612, 969, 301, 11)
    h.solid(233, 657, 28, 0, 301); h.solid(657, 741, 28, 42, 301); h.solid(657, 717, 28, 14, 42)
    repaint(h); return h

def warehouse():
    h = Hull('Warehouse', 'warehouse', 'warehouse', 9, wall=1068)
    h.box(48, 995, 339, h.g, 0, 418, h.flat, h.front, h.side, h.back)
    h.box(38, 1006, 290, 344, -12, 430, h.flat, h.front, h.side, h.front)
    h.solid(48, 995, 339, 0, 418)
    return h

def fort_gate():
    h = Hull('FortGate', 'fort_gate', 'fort_gate', 24, wall=1210)
    masonry = h.patch(1222, 307, 1310, 370, 'side')
    for x in (157, 805):
        h.turret(x, -110, [(959, 115), (882, 110), (868, 100),
            (648, 98), (644, 108), (618, 108), (614, 98), (419, 98),
            (416, 108), (391, 108), (386, 98), (201, 98), (166, 116),
            (150, 116), (144, 99), (78, 99), (65, 13)], 12, sample=x)
        h.solid(x-90, x+90, 78, -200, -20)
    # The doors in the painting are open in play. Keep the arch and its reveals.
    for a, b in ((218, 401), (564, 742)):
        h.box(a, b, 248, h.g, -52, 274, masonry, h.front, h.side, h.front)
        h.solid(a, b, 248, -52, 274)
    h.push([(218, 249), (218, 178), (343, 226), (432, 165), (486, 165),
            (552, 228), (660, 180), (742, 182), (742, 249)], -52, 274,
           back='front', sides=masonry, top=masonry)
    h.box(401, 564, 248, 727, -52, 274, masonry, h.front, None, h.front)
    h.solid(401, 564, 248, -52, 274, 727)
    h.box(332, 632, 299, 509, -83, -52, masonry, h.front)
    return h

def city_gate():
    h = Hull('CityGate', 'city_gate', 'city_gate', 24, wall=1054)
    h.bands(y0=63, y1=506)
    for x in (107, 303, 667, 863):
        for d in (11, 355):
            h.box(x-11, x+11, 32, 65, d-10, d+10, h.patch(100, 41, 114, 61), h.front)
    stone = h.patch(1076, 464, 1148, 620, 'side')
    for a, b in ((88, 341), (632, 886)):
        h.box(a, b, 686, h.g, 0, 368, stone, h.front, h.side, h.front)
        h.solid(a, b, 686, 0, 368)
    arc = [(486, 520), (456, 542), (408, 558), (379, 594), (349, 636), (341, 686)]
    for sign in (1, -1):
        edge = 486-sign*398
        h.push([(edge, 506), (486, 506)]+[(486+sign*(x-486), y) for x, y in arc]+[(edge, 686)],
               0, 368, back='front', under=stone, sides=stone)
        h.solid(min(edge, 486-sign*145), max(edge, 486-sign*145), 506, 0, 368, 686)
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

def lake_house():
    h = Hull('LakeHouse', 'lake_house', 'lake_house', 7.4, wall=1140)
    wood = h.swatch(87, 670, 110, 800)
    boards = h.swatch(1340, 338, 1436, 392, 'side')
    h.section(30, 845, [(-115, 365), (166, 189), (366, 336), (355, 363),
        (165, 220), (-108, 390)], h.swatch(150, 239, 680, 328), h.swatch(150, 239, 680, 328))
    h.section(75, 800, [(0, 349), (166, 219), (322, 336), (322, 375), (0, 375)], boards)
    wall(h, 76, 799, 346, 621, 320, [(76, 95), (779, 799)], boards)
    h.box(66, 808, 621, 647, -120, 332, wood, h.front, h.side)
    h.solid(66, 808, 621, -120, 332, 647)
    for x in (99, 300, 577, 772):
        for d in (-85, 295):
            h.box(x-16, x+16, 647, h.g, d-16, d+16, wood, h.front)
            h.solid(x-16, x+16, 647, d-16, d+16)
    for x in (86, 787):
        h.box(x-10, x+10, 342, 621, -82, -62, wood, h.front)
    for a, b in ((76, 383), (532, 800)):
        h.box(a, b, 531, 621, -95, -82, wood, h.front, None, h.front)
    for x, offset in ((99, 59), (300, -59), (577, 59), (772, -59)):
        h.timber((x, 704, -85), (x+offset, 642, -85), 14, wood)
    ladder(h, 395, 484, 616, h.g, -120, -204, 15, 5, wood)
    return h

def watch_hut():
    h = Hull('WatchHut', 'watch_hut', 'watch_hut', 8.5, wall=1072)
    wood = h.swatch(252, 274, 263, 474)
    h.turret(517, 107, [(102, 19), (76, 22), (63, 10), (38, 3)], 6)
    for a, b in [
                 ((99, 350, 682, 36, 178), (205, 176, 857, -65, 287)),
                 ((205, 176, 857, -65, 287), (226, 191, 840, -53, 275))]:
        h.piece(a, b)
    h.box(226, 808, 492, 539, -31, 244, wood, h.front, h.side)
    h.solid(226, 808, 492, -31, 244, 539)
    for x in (258, 777):
        for d in (10, 209):
            h.box(x-12, x+12, 213, 492, d-12, d+12, wood, h.front)
            h.box(x-19, x+19, 539, 922, d-19, d+19, h.swatch(286, 678, 305, 874))
            h.box(x-34, x+34, 920, h.g, d-34, d+34, h.swatch(247, 932, 307, 976))
            h.solid(x-19, x+19, 539, d-19, d+19)
        h.box(x-9, x+9, 365, 492, 10, 209, wood, None, h.side)
    for x in (449, 591): h.box(x-10, x+10, 211, 492, 0, 20, wood, h.front)
    for a, b in ((267, 439), (601, 767)):
        h.box(a, b, 365, 492, 0, 20, wood, h.front, None, h.front)
    h.box(267, 767, 365, 492, 198, 217, wood, h.front, None, h.front)
    for d in (10, 209):
        for x, offset in ((258, 134), (777, -134)):
            h.timber((x, 658, d), (x+offset, 530, d), 21, wood)
    ladder(h, 471, 571, 486, h.g, -28, -125, 16, 9, wood)
    return h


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

def village_house():
    h = Hull('VillageHouse', 'village_house', 'village_house', 5.2, wall=1150)
    clay = h.swatch(1178, 465, 1242, 610, 'side')
    tile = h.swatch(149, 305, 700, 392)
    h.section(30, 892, [(-176, 439), (165, 270), (358, 395), (341, 418),
                         (162, 296), (-167, 459)], tile, tile)
    h.section(93, 835, [(0, 380), (163, 295), (310, 393), (310, 426), (0, 426)], clay)
    xs = (105, 338, 586, 820)
    wall(h, 93, 835, 407, 678, 310, [(x-20, x+20) for x in xs], clay)
    porch(h, xs, 15, 418, 678, -120, clay)
    base = lambda q, n: [h.A.uv('front', h.cx+p.x/h.s, min(746, h.g-p.z/h.s)) for p in q]
    h.box(66, 862, 678, h.g, -162, 322, clay, base, h.side, h.back)
    h.solid(66, 862, 678, -162, 322)
    steps(h, 360, 567, 679, -162, 46, 3)
    return h

def hill_lodge():
    h = Hull('HillLodge', 'hill_lodge', 'hill_lodge', 8.2, wall=1155)
    stone = h.swatch(266, 608, 346, 737)
    wood = h.swatch(1392, 332, 1425, 493, 'side')
    h.bands(y0=170, y1=309, eps=7)
    for x in (105, 860): h.box(x-9, x+9, 141, 177, -89, -72, wood, h.front)
    xs = (102, 342, 623, 863)
    wall(h, 90, 876, 308, 526, 290, [(x-17, x+17) for x in xs], wood)
    porch(h, xs, 13, 305, 526, -92, wood, 463)
    h.box(72, 892, 526, 545, -113, 306, wood, h.front, h.side)
    h.box(90, 875, 545, h.g, 0, 290, stone, h.front, h.side, h.back)
    h.solid(90, 875, 526, 0, 290)
    for a, b in ((70, 355), (611, 893)):
        h.box(a, b, 829, h.g, -68, 0, stone, h.front)
        h.solid(a, b, 829, -68, 0)
    steps(h, 355, 611, 824, 0, 139, 4)
    return h

def beach_house():
    h = Hull('BeachHouse', 'beach_house', 'beach_house', 8.6, wall=1201)
    clay = h.swatch(1218, 336, 1282, 518, 'side')
    h.bands(y0=161, y1=301, eps=6)
    for x in (263, 722): h.box(x-10, x+10, 135, 167, 70, 90, clay, h.front)
    xs = (269, 397, 559, 689)
    for top, foot in ((300, 534), (557, 834)):
        wall(h, 90, 854, top, foot, 255, [(x-20, x+20) for x in xs], clay)
        porch(h, xs, 16, top, foot, -108, clay, 463 if top == 300 else None)
    for y, z in ((534, 557), (834, h.g)):
        h.box(81, 862, y, z, -135, 262, clay, h.front, h.side, h.back)
        h.solid(81, 862, y, -135, 262, z)
    steps(h, 350, 608, 837, -135, 69, 3)
    return h

def farm_barn():
    h = Hull('FarmBarn', 'farm_barn', 'farm_barn', 6.4, wall=1115)
    wood = h.swatch(354, 592, 374, 734)
    brick = h.swatch(185, 589, 313, 631)
    tile = h.swatch(98, 252, 816, 361)
    h.section(30, 997, [(-36, 396), (180, 231), (391, 396), (380, 414),
                          (180, 257), (-26, 416)], tile)
    for a, b in ((68, 118), (905, 955)):
        h.box(a, b, 388, h.g, 0, 351, brick, h.front, h.side, h.back)
        h.solid(a, b, 388, 0, 351)
    h.box(118, 905, 387, h.g, 326, 351, brick, brick, None, h.back)
    for a, b in ((118, 350), (377, 642), (672, 905)):
        h.cover(a, b, 580, h.g, h.front, 325.6)
        h.box(a, b, 387, 497, 107, 326, wood, h.front)
    h.box(68, 955, 371, 389, 0, 351, wood, h.front)
    h.solid(118, 905, 387, 326, 351)
    h.box(118, 905, 549, 577, 0, 326, wood, h.front)
    h.solid(118, 905, 549, 0, 326, 577)
    porch(h, (364, 657), 11, 383, h.g, 14, wood)
    for a, b in ((118, 353), (375, 646), (668, 905)):
        h.box(a, b, 497, 549, 6, 21, wood, h.front, None, h.front)
    for x in (114, 364, 657, 911):
        h.timber((x, 395, 4), (x, 257, 180), 14, wood)
        h.timber((x, 257, 180), (x, 395, 349), 14, wood)
    return h

def beach_cafe():
    h = Hull('BeachCafe', 'beach_cafe', 'beach_cafe', 5.6, wall=1297)
    wood = h.swatch(292, 490, 307, 600)
    h.bands(y1=433, eps=8)
    h.box(74, 935, 729, 752, -240, 175, wood, h.front, h.side)
    h.solid(74, 935, 729, -240, 175, 752)
    wall(h, 108, 910, 430, 729, 163, [(279, 313), (469, 501), (690, 722), (884, 916)], wood)
    porch(h, (297, 486, 706, 901), 11, 429, 729, -192, wood)
    for a, b in ((62, 284), (720, 944)):
        h.box(a, b, 642, 729, -223, -208, wood, h.front, None, h.front)
    for x in (85, 280, 705, 922):
        for d in (-213, 142):
            h.box(x-18, x+18, 752, h.g, d-18, d+18, wood, h.front)
            h.solid(x-18, x+18, 752, d-18, d+18)
    steps(h, 460, 728, 731, -240, 55, 4)
    return h


def office():
    h = Hull('Office', 'office', 'office', 17, wall=1146)
    # Clean paint first: windows, wall and plinth without plants, pots and brackets.
    pier, red = art(h, 62, 704, 103, 846), art(h, 66, 852, 112, 878); long = np.concatenate([red, red[:, ::-1]]*3, 1)
    spare(h, 'fern', art(h, 110, 794, 168, 850)); spare(h, 'palm', art(h, 372, 770, 446, 838)); spare(h, 'jar', art(h, 392, 838, 432, 878)); spare(h, 'plinth', long, .8*h.A.at['front'][2]); spare(h, 'bloom', art(h, 204, 814, 242, 834)); spare(h, 'vine', art(h, 252, 848, 270, 870)); spare(h, 'bracket', cleaned(art(h, 1114, 717, 1146, 752)))
    for a, b in ((118, 384), (699, 962)): stamp(h, art(h, a, 766, b, 792), a, 792, b, 852); stamp(h, fit(long, 28, b-a), a, 851, b, 879)
    stamp(h, art(h, 238, 742, 254, 768), 370, 768, 386, 852); stamp(h, art(h, 829, 742, 846, 768), 697, 768, 713, 852); stamp(h, pier, 60, 720, 118, 851); stamp(h, pier[:, ::-1], 963, 720, 1017, 851)
    for a, b in ((387, 454), (627, 696)): stamp(h, pier, a, 718, b, 851); stamp(h, red, a, 851, b, 879)
    plaster, band, clay = h.swatch(1220, 660, 1250, 675, 'side'), h.swatch(1222, 676, 1410, 694, 'side'), h.swatch(4, 3, 300, 23, 'plinth')
    # Body: the windows lie back, corners, pillars and floor bands stand before them.
    slab(h, 60, 1018, 190, h.g, 7, 335, plaster, h.front, skip='lrbt')
    for x, k in ((60, 'r'), (1018, 'l')): slab(h, *((60, 61) if x == 60 else (1017, 1018)), 190, h.g, 0, 335, plaster, None, h.side, skip='ftub'+k)
    rear(h, 60, 1018, 190, h.g, 335, [(1146, 1481), (1481, 1146), (1146, 1481)])
    for a, b in ((60, 140), (935, 1018)): slab(h, a, b, 190, 700, 0, 7.4, plaster, h.front, skip='bt'+('l' if a == 60 else 'r'))
    for a, b in ((60, 118), (960, 1018)): slab(h, a, b, 700, h.g, 0, 7.4, plaster, h.front, skip='bt'+('l' if a == 60 else 'r'))
    for a, b in ((257, 283), (393, 418), (529, 554), (665, 690), (801, 826)): slab(h, a, b, 190, 672, 2, 7.4, plaster, h.front, skip='btu')
    for y0, y1 in ((293, 318), (419, 443), (545, 570), (672, 700)): slab(h, 57, 1021, y0, y1, -3, 338, band, h.front, h.side, h.back if h.far else wear(h, 1220, y0+1, 1412, y1-1, 'side'))
    for y0, y1 in ((187, 198), (314, 323), (440, 449), (565, 575)): slab(h, 140, 935, y0, y1, -10, 7.4, clay, h.front, skip='b' if y0 > 200 else '')
    for y in (193, 318, 444, 570, 717):
        tile = wear(h, 1254, y+1, 1378, y+10, 'side')
        for x in (60, 1018): slab(h, x-8 if x == 60 else x-.5, x+.5 if x == 60 else x+8, y, y+11, 107, 233, clay, clay, tile, clay)
        for k in () if h.far else (.5, 1.5, 2.5): c = 60+958*(k/3); slab(h, c-60, c+60, y, y+11, 334.5, 343, clay, None, clay, tile, skip='f')
    roof = deck(h, 805, 631, 1501, 855, 57, 1021, -3, 338)
    crown(h, 57, 1021, 148, 191, -3, 338, (50, 53, 51, 46), 172, h.front, h.side, h.back if h.far else wear(h, 240, 150, 830, 184), roof, band, roof); slab(h, 57, 1021, 190, 191, -3, 338, band, skip='flrbt')
    slab(h, 754, 820, 160, 172.4, 186, 248, plaster, top=roof)
    for x in (872, 889): handrail(h, [(x, 168, 48), (x, 168, 292)], 9, roof)
    # Back: red ledges over the windows, pipes, meters and box, on the left wall the cooler with its pipes.
    if h.far:
        for y0, y1 in ((191, 199), (318, 323.5), (443, 449.5), (570, 575)): stuck(h, 'back', 143, y0, 937, y1, 335, 9)
        for q in ((265, 706, 618, 719), (243, 720, 270, 852), (144, 702, 254, 711)): stuck(h, 'back', *q, 335, 6)
        for q in ((602, 757, 643, 815), (519, 756, 546, 796), (554, 756, 580, 796)): stuck(h, 'back', *q, 335, 12)
        stuck(h, 'left', 1313, 484, 1360, 523, 60, 16); stuck(h, 'left', 1348, 204, 1365, 484, 60, 6)
    # Entrance: frame, canopy on four brackets, two jars.
    for a, b in ((387, 456), (624, 696)): slab(h, a, b, 700, h.g, 0, 7.4, plaster, h.front, skip='bt')
    slab(h, 456, 624, 700, 746, 0, 7.4, plaster, h.front, skip='blrt')
    slab(h, 383, 697, 691, 717, -54, .5, clay, h.front, h.side, top=wear(h, 1070, 855, 1235, 902, 'top'))
    for x in (407, 427, 638, 659): h.section(x, x+15, [(.5, 716.5), (-32, 716.5), (-32, 726), (-17, 740), (-9, 752), (.5, 752)], clay, place(h, 'bracket', -32, 717))
    leaf, tall, vine, flower = ((26, 38), (36, 38), (15, 10)), ((33, 58), (41, 58), (24, 14)), ((3, 3), (15, 3), (9, 20)), ((8, 14), (28, 14), (18, 3))
    for x in (412, 669):
        potted(h, x, -42, [(h.g, 11), (864, 17), (846, 14), (838, 16)], 'jar', h.dark); blades(h, x, 842, -42, 52, 6, tall, .2, 1.1, .3, 'palm'); blades(h, x, 842, -42, 66, 5, tall, .6, 2.6, .24, 'palm')
    # Planters: box, planting, leaves, flowers and vines.
    for a, b, q in ((118, 384, (846, 866, 1006, 896)), (699, 962, (1300, 866, 1460, 896))):
        slab(h, a, b, 850, h.g, -57, 7.4, clay, wear(h, 2, 1, 322, 25, 'plinth'), clay, skip='b'); slab(h, a+4, b-4, 842, 850.4, -53, 7.4, wear(h, q[0], 878, q[2], 896, 'top'), None, None, None, skip='bu')
        h.m.face([h.at(x, 841.5, d) for x, d in ((a+4, -53), (b-4, -53), (b-4, 7.4), (a+4, 7.4))], wear(h, *q, 'top'), True)
        for x, l, kind in ((140, 44, 0), (187, 26, 0), (224, 30, 1), (264, 34, 0), (303, 28, 1), (335, 28, 1), (365, 26, 0)):
            x = x if a == 118 else 1080-x
            blades(h, x, 848, -28, l*1.15, 7, leaf, x, 1.0, .45, 'fern', True)
            if kind: blades(h, x, 831, -30, 15, 5, flower, x, .5, .9, 'bloom', True)
        for x in (135, 264, 310, 372): x = x if a == 118 else 1080-x; blades(h, x, 847, -56.5, 26, 3, vine, -math.pi/2-.8, -2.2, .6, 'vine', True)
        h.solid(a, b, 847, -57, 0)
    h.solid(60, 1018, 148, 0, 335)
    repaint(h); return h

def mall():
    h = Hull('Mall', 'mall', 'mall', 13, wall=1186); k = .8*h.A.at['front'][2]
    # Clean paint: glass, wall and plinth without plants, pots and planters.
    red = art(h, 55, 775, 95, 806); cream = art(h, 57, 655, 94, 768); spare(h, 'plinth', tiled(red, 160), k)
    for n, q in (('fern', (84, 404, 134, 470)), ('ruby', (152, 736, 196, 778)), ('palm', (333, 685, 405, 752)), ('jar', (351, 752, 391, 795)), ('box', (128, 780, 311, 806)), ('daisy', (258, 743, 296, 766))): spare(h, n, art(h, *q))
    for a, b in ((100, 332), (768, 997)): stamp(h, art(h, a, 366, b, 402)[::-1], a, 402, b, 438); stamp(h, art(h, a, 510, b, 551)[::-1], a, 551, b, 592); stamp(h, art(h, a, 682, b, 734)[::-1], a, 734, b, 800)
    for l, r, a, b in ((182, 274, 97, 334), (846, 914, 765, 1000)):
        for t, u in ((437, 486), (593, 652)): stamp(h, tiled(art(h, l, t, r, u), b-a), a, t, b, u)
    for l, a in ((58, 84), (341, 332), (1022, 1000), (751, 760)): stamp(h, art(h, l, 395, l+8, 660), a, 395, a+13 if a in (84, 1000) else a+9, 660)
    for a, b in ((336, 411), (690, 767)): stamp(h, tiled(cream, b-a), a, 666, b, 772); stamp(h, tiled(red, b-a), a, 773, b, h.g)
    for a, b in ((106, 331), (770, 992)): stamp(h, art(h, 98, 801, 104, 807), a, 801, b, 808)
    stamp(h, art(h, 1194, 334, 1202, 800), 1184, 334, 1192, 800, 'side'); strips = [(1187, 1493), (1493, 1187), (1187, 1493)]
    if h.far: stamp(h, tiled(picture('buildings/mall_back.webp')[262:809, 1370:1381], 15), 1381, 262, 1396, 809, 'left')   # its wall ends earlier; plants stood on the edge
    for a, b in ((96, 101), (995, 1001)): [stamp(h, stacked(art(h, a, t-24, b, t), u-t), a, t, b, u) for t, u in ((402, 437), (551, 592), (734, 778))]
    plaster, band, clay = h.swatch(1435, 480, 1485, 595, 'side'), h.swatch(1196, 453, 1350, 462, 'side'), h.swatch(3, 3, 156, 28, 'plinth')
    # Wings: glass lies back, corner piers, rings and planter bands stand before it.
    for a, b in ((97, 334), (766, 1000)): slab(h, a, b, 322, h.g, 7, 9, plaster, h.front, skip='lrbtu')
    for x, q in ((53, 'r'), (1042, 'l')): slab(h, x, x+1, 322, h.g, 0, 309, plaster, None, h.side, skip='ftub'+q)
    rear(h, 53, 1043, 322, h.g, 309, strips)
    for a, b in ((53, 97), (1000, 1043)): slab(h, a, b, 322, h.g, 0, 7.4, plaster, h.front, skip='bt'+('l' if a == 53 else 'r'))
    for y0, y1 in ((322, 333), (451, 464), (604, 616)): slab(h, 50, 1046, y0, y1, -4, 312, band, h.front, h.side, skip='b'); rear(h, 50, 1046, y0, y1, 312, strips)
    for a, b in ((97, 334.4), (765.6, 1000)):
        for y0, y1 in ((437, 485), (593, 651)): slab(h, a, b, y0, y1, -29, 7.4, plaster, h.front, skip='b')
    # Middle block: pillars, beam and the glass wall between them.
    for a, b in ((334, 411), (690, 767)):
        slab(h, a, b, 267, 773, -25, 7.4, plaster, h.front, skip='tu'); slab(h, a-1, b+1, 772, h.g, -28, 7.4, clay, h.front)
    slab(h, 411, 690, 267, 336, -25, -14.6, plaster, h.front, skip='bltr'); slab(h, 411, 690, 335, h.g, -15, -14, plaster, h.front, skip='lrbtu')
    slab(h, 327, 773, 242, 268, -38, 21, band, h.front, place(h, 'side', -h.w, 0), band, top=wear(h, 248, 331, 538, 351, 'top'))
    sole(h, 53, 1043, 0, 309); sole(h, 411, 690, -15, 7)
    # Roofs: low parapets round three roofs, higher corners.
    roof = deck(h, 35, 128, 733, 347, 50, 1046, -2, 311)
    crown(h, 51, 1045, 262, 322, -1, 310, (50, 50, 37, 28), 282, h.front, h.side, None, roof, plaster, roof); rear(h, 51, 1045, 262, 322, 310, strips)
    for a, b in ((345, 366), (756, 773)): slab(h, a, b, 264, 282.4, 36, 282, plaster, top=roof, skip='fbu')
    for a, b in ((49, 100), (997, 1047)): slab(h, a, b, 254, 272, -3, 45, band, h.front, h.side, top=wear(h, 37, 318, 70, 344, 'top'))
    pipe = lambda *q: handrail(h, q, 8, wear(h, 559, 170, 566, 260, 'top'))
    pipe((803, 279, 271), (803, 279, 69), (856, 279, 69))
    # Canopy of glass on two rods.
    slab(h, 358, 743, 645, 662, -97, -14.6, h.swatch(420, 648, 700, 653), h.front, place(h, 'side', -h.w, 0), top=wear(h, 262, 356, 525, 396, 'top'))
    for x, u in ((401, 376), (698, 723)): handrail(h, [(x, 588, -24), (u, 647, -78)], 7, wear(h, 560, 170, 565, 260, 'top'))
    # Back: two piers, band over the ground floor and copper pipes.
    if h.far:
        for a, b in ((337, 376), (726, 764)): stuck(h, 'back', a, 262, b, 809, 309, 5)
        for a, b in ((97, 336), (377, 725), (765, 1001)): stuck(h, 'back', a, 637, b, 649, 309, 3, 'lr')
        for q in ((148, 654, 162, 772), (163, 759, 305, 773), (934, 654, 948, 758), (934, 758, 969, 774)): stuck(h, 'back', *q, 309, 7)
    # Planting.
    leaf, tall, crimson, white = ((22, 34), (32, 34), (8, 8)), ((33, 58), (41, 58), (25, 12)), ((18, 34), (27, 34), (22, 6)), ((14, 12), (26, 12), (19, 4))
    for x in (371, 729): slab(h, x-21, x+21, 795, h.g, -66, -27.6, clay); potted(h, x, -47, [(795, 11), (778, 19), (762, 17), (752, 20)], 'jar', h.dark, False); blades(h, x, 755, -47, 58, 8, tall, .3, 1.5, .5, 'palm'); h.solid(x-21, x+21, 752, -66, -27)
    vine = lambda x, y, d, l: blades(h, x, y, d, l, 3, leaf, -math.pi/2-.8, -2.4, .55, 'fern', True)
    for x, y, red_ in ((109, 437, 0), (148, 437, 1), (308, 437, 0), (117, 593, 0), (157, 593, 1), (298, 593, 0), (791, 437, 0), (823, 437, 1), (934, 437, 0), (975, 437, 0), (793, 593, 0), (824, 593, 0), (934, 593, 0), (975, 593, 0)):
        blades(h, x, y+3, -16, 38, 7, crimson if red_ else leaf, x, 1.1, .6, 'ruby' if red_ else 'fern', True); vine(x, y+2, -28.5, 38)
    for a, b, q in ((127, 311, (82, 351, 238, 388)), (790, 969, (549, 351, 686, 388))):
        slab(h, a, b, 779, h.g, -47, 7.4, plaster, wear(h, 2, 1, 181, 25, 'box'), plaster, skip='b'); slab(h, a+4, b-4, 772, 779.4, -43, 7.4, wear(h, q[0], 372, q[2], 388, 'top'), top=wear(h, *q, 'top'), skip='bu')
        for x, kind in ((140, 0), (175, 1), (207, 0), (237, 0), (275, 2), (303, 0)): x = x if a == 127 else 1096-x; blades(h, x, 776, -22, 42 if kind == 1 else 32, 7, crimson if kind == 1 else leaf, x, 1.0, .5, 'ruby' if kind == 1 else 'fern', True); kind == 2 and blades(h, x, 760, -26, 15, 5, white, x, .4, .9, 'daisy', True)
        h.solid(a, b, 771, -47, 0)
    h.solid(53, 1043, 254, 0, 309); h.solid(334, 767, 242, -25, 0)
    repaint(h); return h

def city_shops():
    h = Hull('CityShops', 'city_shops', 'city_shops', 11, wall=1127); k = .8*h.A.at['front'][2]
    # Clean paint: glass, pillars, ledges and side without plants, pots and lamps.
    red = art(h, 598, 902, 642, 926)
    for n, q in (('fern', (106, 344, 190, 405)), ('ruby', (411, 349, 472, 405)), ('sun', (182, 368, 222, 398)), ('vine', (188, 392, 246, 478)), ('palm', (56, 811, 146, 891)), ('pot', (78, 890, 119, 931)), ('rose', (361, 831, 426, 891)), ('lamp', (85, 756, 104, 798)), ('moss', (244, 393, 318, 404))): spare(h, n, art(h, *q))
    spare(h, 'trough', tiled(art(h, 835, 406, 892, 428), 250), k); spare(h, 'plinth', tiled(red, 90), k)
    copy = lambda l, t, r, b, dx: stamp(h, art(h, l+dx, t, r+dx, b), l, t, r, b)
    for l, r, dx in ((196, 246, 58), (440, 492, 90), (765, 803, 60)): copy(l, 429, r, 449, dx)
    for l, r, dx in ((196, 246, 290), (440, 492, -290), (765, 803, -290)): copy(l, 449, r, 486, dx)
    for l, r, dx in ((196, 242, 56), (470, 520, 56), (785, 834, 58)): copy(l, 634, r, 672, dx)
    for a, b in ((119, 369), (411, 658), (698, 948)):
        stamp(h, stacked(art(h, a, 299, b, 343), 62), a, 343, b, 405); stamp(h, stacked(art(h, a, 508, b, 551), 60), a, 551, b, 611)
    stamp(h, stacked(art(h, 100, 296, 119, 342), 86), 100, 342, 119, 428); stamp(h, stacked(art(h, 100, 500, 119, 549), 82), 100, 549, 119, 631)
    for x in (366, 655, 696): stamp(h, stacked(art(h, x, 296, x+6, 342), 86), x, 342, x+6, 428); stamp(h, stacked(art(h, x, 500, x+6, 549), 82), x, 549, x+6, 631)
    for a, b, t, l, r in ((71, 118, 811, 118, 147), (948, 992, 811, 920, 948), (369, 411, 828, 358, 428), (659, 701, 828, 650, 720)):
        stamp(h, stacked(art(h, l, t-26, r, t), 893-t), l, t, r, 893); stamp(h, stacked(art(h, a, 799, b, 811), 885-(t-1)), a, t-1, b, 885); stamp(h, tiled(red, b-a), a, 885, b, 931)
        stamp(h, stacked(art(h, a, 799, b, 811), 46), a, 754, b, 800)
    stamp(h, stacked(art(h, 1139, 262, 1159, 340), 90), 1138, 340, 1159, 430, 'side'); stamp(h, stacked(art(h, 1139, 462, 1159, 545), 92), 1138, 545, 1159, 634, 'side')
    stamp(h, stacked(art(h, 1123, 690, 1159, 752), 118), 1121, 752, 1159, 870, 'side'); stamp(h, tiled(art(h, 1160, 866, 1250, 930), 38), 1121, 866, 1159, 930, 'side')
    plaster, band, clay = h.swatch(1300, 285, 1420, 360, 'side'), h.swatch(1255, 637, 1360, 653, 'side'), h.swatch(3, 3, 87, 21, 'plinth')
    strips = [(1160, 1471), (1471, 1160), (1160, 1471)]
    # Walls: glass lies back, pillars and three ledges run round.
    slab(h, 118, 948, 241, 635, 22, 24, plaster, h.front, skip='lrbtu'); slab(h, 118, 948, 655, h.g, 20, 24, plaster, h.front, skip='lrbtu')
    for x, q in ((71, 'r'), (992, 'l')): slab(h, x, x+1, 241, 634.6, 12, 345, plaster, None, h.side, skip='ftub'+q); slab(h, x, x+1, 654.6, h.g, -5, 345, plaster, None, h.side, skip='ftub'+q)
    if h.far:
        # The back has the same bays: glass lies back behind planters, pillars and door walls stand before it.
        col = there(h)[0]; far = picture('buildings/city_shops_back.webp'); bays = ((112, 369), (406, 662), (700, 958)); lay = lambda a, *q: stamp(h, a, *q, 'back')
        for dy in (0, 207):
            for a, b in bays:
                lay(stacked(far[297+dy:341+dy, a:b], 43), a, 341+dy, b, 384+dy); lay(tiled(fit(far[386:393, 240:300], 22, 60), b-a), a, 385+dy, b, 407+dy)
            for a, b in ((94, 112), (369, 375), (662, 667), (958, 963)): lay(stacked(far[290+dy:340+dy, a:b], 66), a, 342+dy, b, 408+dy)
        for a, b in bays: lay(tiled(far[428:462, 262:362], b-a), a, 428, b, 462); a = max(a, 130); lay(tiled(far[634:674, 131:179], b-a), a, 634, b, 674)
        for t, u, v in ((340, 429, 255), (545, 634, 462)): stamp(h, stacked(tiled(far[v:v+82, 1379:1390], 32), u-t), 1376, t, 1408, u, 'left')
        stamp(h, stacked(tiled(far[680:718, 1380:1406], 48), 205), 1376, 681, 1424, 886, 'left'); stamp(h, tiled(far[888:930, 1330:1372], 48), 1376, 886, 1424, 931, 'left')
        shade, post = wear(h, 374, 242, 402, 330, 'back'), wear(h, 354, 175, 396, 212, 'back')
        for a, dx in ((205, 32), (448, 44), (784, 31)): lay(far[462:484, a+dx:a+dx+30], a, 462, a+30, 484)
        slab(h, col(958), col(112), 241, 635, 330, 331, plaster, None, None, h.back, skip='flrtu'); slab(h, 71, 993, 655, h.g, 341, 342, plaster, None, None, h.back, skip='flrtu')
        for a, b, e in ((1004, 958, 'l'), (700, 662, ''), (406, 369, ''), (112, 60, 'r')): slab(h, max(71, col(a)), min(993, col(b)), 240.6, 634.6, 331, 345, shade, None, None, h.back, skip='ftu'+e)
        for a, b, e in ((1004, 956, 'l'), (706, 659, ''), (410, 366, ''), (112, 60, 'r')): slab(h, max(71, col(a)), min(993, col(b)), 654.6, h.g, 341.7, 345, shade, None, None, h.back, skip='ftu'+e)
        for q in ((113, 657, 128, 930), (129, 704, 366, 713), (453, 704, 659, 713), (706, 704, 955, 713)): stuck(h, 'back', *q, 342, 7)
        for q in ((136, 808, 171, 864), (422, 803, 472, 847), (717, 802, 754, 864)): stuck(h, 'back', *q, 342, 11)
    else: backing(h, 71, 993, 241, h.g, 345, strips)
    sole(h, 71, 993, -5, 342 if h.far else 345); slab(h, 118, 948, h.g-3, h.g, -5, 20.4, band, skip='blr')
    for a, b in ((71, 118), (369, 411), (658, 698), (948, 993)): e = 'l' if a == 71 else 'r' if a == 948 else ''; slab(h, a, b, 241, 634.6, 12, 22.4, plaster, h.front, skip='btu'+e)
    for a, b in ((71, 118), (368, 412), (658, 702), (948, 993)): e = 'l' if a == 71 else 'r' if a == 948 else ''; slab(h, a, b, 654.6, h.g, -5, 20.4, plaster, h.front, skip='btu'+e)
    for y0, y1, d in ((222, 241, 0), (429, 448, -14), (634, 655, -14)): slab(h, 65, 998, y0, y1, d, 350, band, h.front, lambda q, n: h.side([V((p.x, max(p.y, 16*h.s), p.z)) for p in q], n) if h.far and n.x < 0 else place(h, 'side', -h.w, 0)(q, n), skip='b'); rear(h, 65, 998, y0, y1, 350, strips)
    # Roof with its wall, posts and vent.
    roof = deck(h, 811, 116, 1496, 347, 71, 993, 3, 347)
    crown(h, 71, 993, 135, 222.4, 3, 345, (50, 47, 30, 36), 158, h.front, h.side, None, roof, plaster, roof); rear(h, 71, 993, 135, 222.4, 345, strips)
    for a, b, d, e in ((68, 119, 0, 59), (306, 358, 0, 34), (737, 790, 0, 34), (946, 995, 0, 59), *(((68, 106.4, 312, 349), (952.8, 995, 312, 349)) if h.far else ((68, 119, 312, 349), (946, 995, 312, 349)))):
        slab(h, a, b, 129, 222.4, d, e, plaster, h.front, place(h, 'side', -h.w, 0) if e > 40 else plaster, h.back if h.far and d > 300 else wear(h, 72, 129, 118, 222), top=wear(h, 808, 325, 846, 350, 'top'))
    for a, b in ((397.4, 349.6), (712.4, 666.6)) if h.far else (): slab(h, col(a), col(b), 129, 222.4, 312, 349, post, post, post, h.back, top=wear(h, 808, 325, 846, 350, 'top'))
    slab(h, 782, 830, 149, 158.4, 206, 247, plaster, top=wear(h, 1341, 184, 1374, 209, 'top'))
    # Shops: sign boards, awnings with a scalloped edge, lamps and pots.
    for a, b, q in ((118, 368, 116), (412, 658, 412), (702, 948, 702)):
        slab(h, a, b, 660, 720, 5, 20.4, clay, h.front, skip='b')
        cloth = wear(h, *{116: (850, 358, 1046, 388), 412: (1056, 358, 1252, 388), 702: (1262, 358, 1458, 388)}[q], 'top'); l, r = q, q+(252 if q == 116 else 246); hem = h.swatch(l+8, 747, r-8, 756)
        P = lambda x, y, d: h.at(x, y, d); both(h, [P(l, 750, -57), P(r, 750, -57), P(r, 719, 5.4), P(l, 719, 5.4)], cloth, hem); both(h, [P(l, 757, -58), P(r, 757, -58), P(r, 750, -57), P(l, 750, -57)], hem)
        for x in (l, r): both(h, [P(x, 757, -58), P(x, 750, -57), P(x, 719, 5.4), P(x, 728, 5.4)], hem)
        for i in range(8): x = l+(r-l)*i/8; w = (r-l)/8; both(h, [P(x+w*.25, 766, -58), P(x+w*.75, 766, -58), P(x+w, 757, -58), P(x, 757, -58)], hem)
    leaf, crimson, frond, gold, vine, petal, bud = ((38, 58), (50, 58), (17, 14)), ((28, 50), (38, 50), (12, 12)), ((41, 42), (50, 42), (27, 12)), ((12, 14), (30, 14), (20, 4)), ((20, 22), (36, 22), (30, 80)), ((20, 26), (34, 28), (16, 14)), ((22, 48), (44, 48), (10, 30))
    for x in (94, 390, 680, 970):
        slab(h, x-9, x+9, 757, 798, -15, -4.6, clay, wear(h, 1, 1, 18, 41, 'lamp'), wear(h, 1, 1, 18, 41, 'lamp'), skip='b')
    for x, kind in ((97, 0), (391, 1), (681, 1), (966, 0)):
        potted(h, x, -29, [(h.g, 12), (916, 20), (899, 19), (890, 17)], 'pot', h.dark)
        if kind == 0: blades(h, x, 893, -29, 66, 7, frond, x, .8, .34, 'palm'); blades(h, x, 893, -29, 80, 5, frond, x+1, 2.4, .3, 'palm')
        else:
            potted(h, x, -29, [(889, 14), (872, 27), (850, 25), (838, 11)], 'rose', wear(h, 14, 12, 50, 40, 'rose'), False); blades(h, x, 872, -29, 40, 6, bud, x, .7, .7, 'rose', True)
    # Planter troughs under the windows.
    for y, f in ((405, 429.4), (611, 634.4)):
        for a, b in ((118, 369.4), (410.6, 658.4), (697.6, 948.4)):
            slab(h, a, b, y, f, -12, 22.4, plaster, wear(h, 1, 1, 249, 21, 'trough'), plaster, skip='bu', top=None); slab(h, a+3, b-3, y-7, y+.4, -8, 22.4, wear(h, 2, 1, 72, 10, 'moss'), skip='bu')
        for x, kind in ((147, 0), (205, 1), (345, 1), (442, 2), (522, 1), (628, 1), (752, 0), (918, 2)):
            if kind == 0: blades(h, x, y+2, 2, 62, 8, leaf, x, 1.1, .5, 'fern', True)
            if kind == 1: blades(h, x, y+2, 2, 34, 6, leaf, x, .9, .6, 'fern', True); blades(h, x, y-20, 0, 15, 5, gold, x, .4, .9, 'sun', True)
            if kind == 2: blades(h, x, y+2, 2, 50, 8, crimson, x, 1.1, .4, 'ruby', True)
        for (a, b), plants in zip(bays, (((147, 0), (207, 1), (340, 1)), ((440, 2), (503, 1), (630, 1)), ((755, 0), (860, 1), (925, 2)))) if h.far else ():
            l, r = col(b)-.4, col(a)+.4; slab(h, l, r, y, f, 330.6, 345, plaster, None, None, wear(h, 1, 1, 249, 21, 'trough'), skip='flru'); slab(h, l+3, r-3, y-7, y+.4, 330.6, 341, wear(h, 2, 1, 72, 10, 'moss'), skip='fu')
            for q, kind in plants:
                x = col(q)
                if kind == 1: blades(h, x, y+2, 338, 34, 6, leaf, x, .9, .6, 'fern', True); blades(h, x, y-20, 340, 15, 4, gold, x, .4, .9, 'sun', True)
                else: blades(h, x, y+2, 338, 58 if kind == 0 else 46, 7, crimson if kind else leaf, x, 1.1, .5, 'ruby' if kind else 'fern', True)
        for q in (217, 465, 795) if h.far else (): blades(h, col(q), y-2, 346.5, 62, 3, vine, math.pi/2-.35, -3.4, .42, 'vine', True)
        for x in ((217, 465, 787) if y == 405 else (217, 497, 806)): blades(h, x, y-2, -13.5, 62, 3, vine, -math.pi/2-.35, -3.4, .42, 'vine', True); blades(h, x+4, y, -13, 40, 3, vine, -math.pi/2-.9, -1.6, .5, 'vine', True)
    h.solid(71, 993, 133, 0, 345)
    repaint(h); return h

def village_hut():
    h = Hull('VillageHut', 'village_hut', 'village_hut', 4.6, wall=1056)
    h.bands(y1=471, eps=6)
    h.box(105, 802, 465, 753, 0, 390, h.flat, h.front, h.side, h.back)
    h.box(94, 813, 753, h.g, -51, 395, h.flat, h.front, h.side, h.back)
    h.solid(105, 802, 465, 0, 390)
    for x in (329, 580): h.box(x-14, x+14, 468, 753, -43, -14, h.flat, h.front)
    steps(h, 358, 552, 755, -51, 32, 2)
    return h

def stadium():
    h = Hull('Stadium', 'stadium', 'stadium', 17, wall=919); g = h.g
    # Clean paint: walls and gates without the painted hand hoops.
    for a, b in ((124, 257), (360, 492), (596, 729)):
        for l, r in ((a-15, a), (b, b+15)): stamp(h, tiled(art(h, a-31, 740, a-17, 868), 15), l, 740, r, 868)
        stamp(h, stacked(art(h, a, 782, a+8, 822), 46), a, 822, a+8, 868); stamp(h, stacked(art(h, b-8, 782, b, 822), 46), b-8, 822, b, 868)
    stamp(h, tiled(art(h, 950, 780, 964, 868), 27), 964, 780, 991, 868, 'side'); stamp(h, tiled(art(h, 1109, 780, 1120, 868), 25), 1084, 780, 1109, 868, 'side')
    if h.far:
        far = picture('buildings/stadium_back.webp'); stamp(h, tiled(far[780:868, 1434:1446], 28), 1407, 780, 1435, 868, 'left'); stamp(h, tiled(far[780:868, 1280:1290], 27), 1289, 780, 1316, 868, 'left')
        for y in (477, 587, 693): stamp(h, art(h, 969, y-2, 1041, y+51)[:, ::-1], 1358, y-2, 1429, y+51, 'left')   # its glass has the grey of the background
        for a, b in ((82, 288), (320, 529), (561, 767)): stamp(h, stacked(far[358:371, a:b], 14), a, 371, b, 385, 'back')
    stone, dim, steel = h.swatch(96, 440, 250, 484), h.swatch(953, 422, 998, 464, 'side'), h.swatch(63, 240, 72, 316); D = 919
    concrete = far[784:834, 62:198] if h.far else art(h, 92, 545, 284, 625); spare(h, 'floor', stacked(tiled(concrete, 750), 80), .35)
    # Outer wall: panels lie back, pillars with their heads, beam, foot and canopies stand before them.
    slab(h, 51, 800, 335, g, 10, 29, stone, h.front, h.side, h.back if h.far else stone, skip='u'); sole(h, 56, 795, 10, 585)
    for a, b in ((51, 84), (289, 322), (530, 562), (767, 800)):
        slab(h, a, b, 432.7, g, 0, 10.3, stone, h.front, h.side, skip='bt')
        h.section(a, b, [(-2, 334.7), (-2, 411), (0, 433), (10.3, 433), (10.3, 334.7)], lambda p, n: h.front(p) if n.y < -.5 else stone(p, n), h.side)
        slab(h, a-1, b+1, 325, 335, -3, 30, stone, h.front, h.side, stone)
        c = (a+b)/2; slab(h, c-7, c+7, 223, 325.3, 7, 24, steel, h.front, h.side, h.back if h.far else h.front, skip='tu')
        if h.far: slab(h, a+1, b-1, 335, 381.3, 28.7, 34, stone, None, stone, h.back, skip='fu')
    for (a, b), (l, r) in zip(((84, 289), (322, 530), (562, 767)), ((124, 257), (360, 492), (596, 729))):
        slab(h, a-.4, b+.4, 335, 402, 3, 10.3, stone, h.front, skip='blr')
        for u, v, t in ((a-.4, l, g), (r, b+.4, g), (l, r, 736)): slab(h, u, v, 678, t, 3, 10.3, stone, h.front, skip='b')
        slab(h, l-15, r+11, 717, 735, -36, 3.3, stone, h.front, h.side, skip='b'); v = (a+b)/2; slab(h, v-90, v+90, 495, 538, 6, 10.3, stone, h.front, skip='b')
        for c in (l-3, r+3): handrail(h, [(c-9, 827, -6), (c+9, 827, -6)], 4, steel); [flatbar(h, (e, g, -6), (e, 826, -6), 4, steel, (1, 0, 0)) for e in (c-8, c+8)]
    for a, b in ((32, 51.3), (799.7, 818)): slab(h, a, b, 678, g, 0, 29, stone, h.front, h.side, stone, skip='r' if a == 32 else 'l')
    # Stand: every step as in the side picture, on a sloped slab, side walls behind the frame of beams and posts.
    # Nineteen even steps, one for every row of seats; the side picture draws them uneven, up to 8 pixels off.
    steps_ = [(1002+420*k/19, 381+387*k/20) for k in range(20)]+[(1504, 768)]
    # The side of the stairs is plain concrete up to the slope under it, so no painted step shows beside the real ones.
    plain = stacked(tiled(concrete, 460), 440)
    for view in ('side', 'left') if h.far else ('side',):
        X, Y, sx, sy, cl, ct = h.A.at[view][:6]; (l, _, r, _), (d0, d1) = (h.far[1], h.far[2][2:]) if h.far else ((0,)*4, (0, 1))
        for i in range(int(X), int(X+(h.A.solid[view].shape[1])*sx)):
            x = cl+(i+.5-X)/sx; x = x if view == 'side' else D+d0+(r-x)*(d1-d0)/(r-l)
            if 985 < x < 1428:
                y = 397.5+(x-987)*.888; a, b = int(Y+(max(376, y-48)-ct)*sy), Y+(y-ct)*sy; n = int(b)
                h.A.rgb[a:n, i] = plain[((np.arange(a, n)+.5-Y)/sy+ct-376).astype(int).clip(0, 439), int(x-985)]; h.A.rgb[n, i] = h.A.rgb[n-1, i]*(b-n)+h.A.rgb[n, i]*(1-b+n); h.A.ground[a:n+1, i] = False
    outline = [(29, 381)]; last = 29
    for k, (x, y) in enumerate(steps_): outline += ([(last, y)] if k else [])+[(x-D, y)]; last = x-D
    step = tiled(concrete[10:30], 380)*np.interp(np.arange(20), (0, 1.5, 3, 19), (1.12, 1.08, .9, .74))[:, None, None]; spare(h, 'riser', np.clip(step, 0, 1), .5); riser, short = wear(h, 0, 0, 380, 20, 'riser'), wear(h, 72, 0, 124, 20, 'riser')
    def tread(pts, n): z = min(p.y for p in pts); return [h.A.uv('floor', min(max(h.cx+p.x/h.s-51, 1), 749), 79-min((p.y-z)/h.s, 82)*.94) for p in pts]
    h.section(51, 800, outline+[(585, 790), (509, 790), (69, 401), (29, 401)], lambda p, n: tread(p, n) if n.z > .5 else (h.back if h.far and min(q.y for q in p) > 584*h.s else riser)(p, n) if n.y > .9 else dim(p, n), h.side)
    for x, q in ((56, 1), (795, -1)):
        h.m.face([h.at(x, y, d) for d, y in ((29, 401), (69, 401), (509, 790), (585, 790), (585, g), (29, g))][::q], h.side, True)
        a, b, e = (51, 56.3, 'r') if q > 0 else (794.7, 800, 'l')
        for l, r, t, u in ((948, 1121, 540, 560), (948, 1271, 651, 670), (948, 1121, 755, 773), (1145, 1390, 755, 773)): slab(h, a, b, t, u, l-D, r-D, stone, None, h.side, skip='f'+e)
        slab(h, a, b, 519, g, 202, 226, stone, stone, h.side, stone, skip='t'+e); slab(h, a, b, 789.7, g, 569, 585, stone, stone, h.side, stone, skip='t'+e)
    rear(h, 56, 795, 789.7, g, 585, [(1147, 1410), (1410, 1147), (1147, 1410)])
    # Seats: 8, 7 and 8 in each of 19 rows as in the back picture, every one by itself. Two flights of stairs with half steps between the blocks.
    foot = lambda x: next(y for e, y in steps_ if x <= e); aisles = ((276, 329.5), (521.5, 575))
    pic = picture('buildings/stadium_back.webp'); sky = picture('buildings/top_2.webp')
    for n, a in (('rest', pic[397:413, 357:385]), ('rest2', pic[397:413, 440:468]), ('pan', np.clip(sky[615:641, 925:949]*1.12, 0, 1)), ('lip', np.clip(pic[407:412, 359:383]*1.1, 0, 1)), ('shell', pic[397:413, 357:385][:, ::-1]*.5)): a = a.copy(); a[(a[..., 0] > a[..., 2]-.03) & (a.max(2) > .2)] = (.07, .1, .17); spare(h, n, a, 1.5)
    top, lip, shell, edge, under = wear(h, 0, 0, 24, 26, 'pan'), wear(h, 0, 0, 24, 5, 'lip'), wear(h, 0, 0, 28, 16, 'shell'), h.dot(12, 11, 'pan'), h.dot(14, 9, 'shell')
    def face(q, to, paint): h.m.face(q if (q[1]-q[0]).cross(q[2]-q[0]).dot(V(to)) > 0 else q[::-1], paint, True)
    def seat(a, b, d, y, rest, ends):
        """Pan with a front edge, backrest leaning back with its shell, foot down to the step. ends: -1 or 1 where its side is free."""
        strip = lambda p, q: [h.at(a, p[1]+y, p[0]+d), h.at(b, p[1]+y, p[0]+d), h.at(b, q[1]+y, q[0]+d), h.at(a, q[1]+y, q[0]+d)]
        I, A, B, C, H, T = (3.4, -18), (20, -18.6), (19.7, -16.8), (19.8, -17.6), (2.5, -17.3), (-1.1, -32)   # inner corner, front edge above and below, underside, heel, top of the back
        face(strip(I, A), (0, 0, 1), top); face(strip(A, B), (0, 1, 0), lip); face(strip(C, H), (0, 0, -1), under); face(strip(I, T), (0, 1, 0), rest); face(strip(H, T), (0, -1, 0), shell)
        c = (a+b)/2; both(h, [h.at(c-1.7, y, d+10.3), h.at(c+1.7, y, d+13.7), h.at(c, y-17, d+12)], h.dark)
        for x, to in ends:
            for w in ((I, A, (19.6, -16.1), (1.8, -16.4)), (I, (1.8, -16.4), (-1.8, -32), T)): face([h.at(x, y+v, d+e) for e, v in w], (to, 0, 0), edge)
    for k, ((x, up), (e, y)) in enumerate(zip(steps_, steps_[1:-1])):
        d = x-D
        for a, b in aisles: slab(h, a, b, (up+y)/2, y+.3, d-.3, d+(e-x)/2, riser, None, dim, short, top=tread, skip='fu')
        for l, r, n in ((82, 276, 8), (329.5, 521.5, 7), (575, 769, 8)):
            w = (r-l+2.6)/n
            for i in range(n): seat(l+w*i, l+w*(i+1)-2.6, d, y, wear(h, 0, 0, 28, 16, ('rest', 'rest2')[(i*5+k*3) % 7 > 3]), ([(l, -1)] if i == 0 else [])+([(r, 1)] if i == n-1 else []))
    for x in (54, 797):
        for a, b, y, f in ((957, 995, 332, 381), (1458, 1496, 718, 768)): handrail(h, [(x, y, a-D), (x, y, b-D)], 4, steel); [flatbar(h, (x, f, e-D), (x, y, e-D), 4, steel, (0, 1, 0)) for e in (a+2, b-2)]
        for (a, t), (b, u), posts in (((1012, 340), (1165, 468), (1015, 1051, 1083, 1117, 1163)), ((1183, 488), (1442, 712), (1185, 1241, 1297, 1341, 1389, 1440))):
            handrail(h, [(x, t, a-D), (x, u, b-D)], 4, steel); [flatbar(h, (x, foot(e), e-D), (x, t+(u-t)*(e-a)/(b-a), e-D), 3, steel, (0, 1, 0)) for e in posts]
    # Gate rails before the side doors.
    for x in (47, 804):
        for a, b in ((966, 988), (1086, 1107)): handrail(h, [(x, 826, a-D), (x, 826, b-D)], 4, steel); [flatbar(h, (x, g, e-D), (x, 825, e-D), 4, steel, (0, 1, 0)) for e in (a+2, b-2)]
    # Roof: ribbed sheet inside a raised rim, thinner towards the field.
    roof = deck(h, 861, 693, 1443, 992, 29, 821, -18, 592); o = [(29, -18), (821, -18), (821, 592), (29, 592)]; i = [(44, 10), (806, 10), (806, 574), (44, 574)]; low = lambda d: 224-7*(d+18)/610
    P = lambda c, y: h.at(c[0], y, c[1])
    for k in range(4):
        j = (k+1) % 4; h.m.face([P(o[k], low(o[k][1])), P(o[j], low(o[j][1])), P(o[j], 203), P(o[k], 203)], (h.front, h.side, h.back if h.far else h.front, h.side)[k], True)
        h.m.face([P(o[k], 203), P(o[j], 203), P(i[j], 203), P(i[k], 203)], roof, True); h.m.face([P(i[j], 207), P(i[k], 207), P(i[k], 203), P(i[j], 203)], steel, True)
    h.m.face([P(c, 207) for c in i], roof, True); h.m.face([P(c, low(c[1])) for c in o][::-1], wear(h, 861, 693, 1443, 992, 'top'), True)
    # Trusses: four that carry the roof over the stand, three between the posts.
    bar = lambda a, b, w=5: handrail(h, [a, b], w, steel); under = 221
    for x in (68, 306, 546, 784):
        bar((x, 303, 24), (x, 224, 577), 8)
        for a, b, c in ((948, 1080, 0), (1085, 1180, 1), (1190, 1262, 1), (1275, 1338, 1), (1345, 1400, 1)):
            z = lambda q: 303-79*(q-943)/553
            bar((x, under if c else 300, a-D), (x, z(b) if c else under, b-D)); flatbar(h, (x, z(b+2), b+2-D), (x, under-1, b+2-D), 5, steel, (0, 1, 0))
    for a, b in ((75, 299), (313, 539), (553, 777)):
        m = (a+b)/2; slab(h, a, b, 303, 311, 12, 19, steel, steel, None, steel, skip='lr'); slab(h, a, b, 221, 236, 13, 18, dim, steel, None, dim, skip='lr'); flatbar(h, (m, 304, 15), (m, 235, 15), 5, steel, (1, 0, 0))
        for u, v in ((a+2, a+50), (a+6, m-3), (b-6, m+3), (b-2, b-50)): bar((u, 301, 15), (v, 234, 15))
    for a, b in ((62, 42), (790, 810)): bar((a, 299, 15), (b, 222, 15))
    for d in (263, 430): slab(h, 60, 792, 219, 227, d-3, d+3, steel)
    h.solid(51, 800, 326, 0, 31); h.solid(51, 800, 381, 31, 83); h.solid(51, 800, 768, 503, 585)
    for k in range(1, 20, 2): h.solid(51, 800, steps_[k][1], steps_[k-1][0]-D, steps_[min(k+1, 19)][0]-D)
    repaint(h); return h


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
    h = Hull('MetroStation', 'metro_station', 'metro_station', 20*543/1080, wall=1242); h.cx = 568; k = .8*h.A.at['front'][2]
    for n, q in (('rose', (44, 719, 123, 768)), ('palm', (352, 692, 430, 768)), ('tub', (339, 768, 436, 805)), ('small', (56, 766, 104, 805))): spare(h, n, art(h, *q))
    spare(h, 'beam', tiled(art(h, 122, 631, 200, 671), 420), k); spare(h, 'steel', fit(art(h, 452, 599, 616, 602), 24, 24)); spare(h, 'steps', cleaned(art(h, 1318, 634, 1382, 804)))
    iron, stone, dark, clay = wear(h, 2, 2, 22, 22, 'steel'), h.swatch(1405, 580, 1455, 770, 'side'), h.swatch(1262, 645, 1294, 660, 'side'), h.swatch(344, 770, 430, 774)
    # Clean paint: glass without rails, columns without plants.
    for a, b in ((118, 393), (438, 737), (782, 1022)): stamp(h, stacked(art(h, a, 406, b, 454), 33), a, 454, b, 487)
    stamp(h, stacked(art(h, 1248, 406, 1469, 453), 34), 1248, 453, 1469, 487, 'side')
    for a, b in ((397, 433), (741, 777)): stamp(h, stacked(art(h, a, 673, b, 691), 116), a, 690, b, 806)
    stamp(h, stacked(art(h, 67, 600, 118, 715), 94), 67, 712, 118, 806); stamp(h, stacked(art(h, 1020, 600, 1072, 715), 94), 1020, 712, 1072, 806)
    stamp(h, art(h, 124, 760, 134, 804), 104, 757, 124, 806); stamp(h, art(h, 1006, 768, 1012, 804), 1012, 757, 1036, 806)
    stamp(h, art(h, 356, 652, 388, 672), 322, 652, 354, 674); stamp(h, art(h, 778, 652, 804, 672), 804, 652, 834, 674)
    if h.far:
        far = picture('buildings/metro_station_back.webp')
        for v, bays in (('back', ((119, 392), (440, 736), (783, 1022))), ('left', ((1209, 1422),))):
            for a, b in bays: stamp(h, stacked(far[406:453, a:b], 34), a, 454, b, 488, v)
    # The top picture draws stairs and plants through the roof; front and side show it closed, so its clean part covers all of it.
    floor = picture('buildings/top_2.webp')[691:794, 52:717]; stamp(h, floor[38:][::-1], 52, 786, 717, 851, 'top')
    top = picture('buildings/top_2.webp')
    for a, b in ((40, 52), (717, 729)): stamp(h, top[729:790, a:b], a, 790, b, 851, 'top')
    if h.far:
        for a, b, c, t, u in ((1174, 1204, 1207, 290, 324), (1426, 1464, 1386, 300, 318)): stamp(h, far[t:u, c:c+b-a], a, t, b, u, 'left')
    stamp(h, tiled(art(h, 1247, 293, 1269, 341), 38), 1209, 293, 1247, 341, 'side'); stamp(h, tiled(art(h, 1444, 283, 1468, 341), 32), 1468, 283, 1500, 341, 'side')   # the roof edge without the caps painted on it
    spare(h, 'cap', top[844:869, 62:86].copy(), 1); cap, clay = wear(h, 0, 0, 24, 25, 'cap'), wear(h, 4, 5, 20, 15, 'cap')   # caps: the framed top of the picture, plain clay on their sides
    # Hall on its platform, columns through both.
    slab(h, 72, 1068, 341.6, 488.4, 4, 229, stone, h.front, h.side, h.back, skip='tu')
    slab(h, 30, 1107, 488, 540, -69, 258, stone, h.front, h.side, h.back)
    for a, b, top, x in ((70, 116, 281, 74), (396, 434, 266, 291), (740, 778, 266, 476), (1024, 1071, 281, 695)):
        slab(h, a, b, top, 324 if top == 281 else 316, -74, -43, clay, h.front, top=cap)
        slab(h, a, b, 316, 488.4, -31, 4.4, stone, h.front, h.side if a in (70, 1024) else stone, stone, skip='u')
        slab(h, a, b, 487, 551, -74, -40, stone, h.front, stone); h.section(a+4, b-4, [(-30.6, 341.5), (-66, 341.5), (-52, 347), (-38, 361), (-30.6, 383)], stone, stone)
    # Behind, the middle pillars stand where the back picture has them.
    for a, b, x in ((67.5, 109.3, 74), (359.2, 394.6, 291), (703.4, 738.6, 476), (1023.4, 1065.5, 695)) if h.far else ((70, 116, 74), (396, 434, 291), (740, 778, 476), (1024, 1071, 695)):
        slab(h, a, b, 317, 488.4, 228.6, 257.8, stone, h.front, (lambda q, n: h.side(q, n) if h.far and n.x < 0 else stone(q, n)) if a in (67.5, 1023.4) else stone, h.back, skip='u'); slab(h, a-2, b+2, 273, 318, 227.6, 259, clay, clay, clay, h.back, top=cap)
    for a, b in ((67, 118), (1020, 1072)):
        for d, e in ((-31, 8), (155, 223)): slab(h, a, b, 559.6, h.g, d, e, stone, h.front, (lambda q, n: wear(h, 1209, 560, 1266, 806, 'left')(q, n) if h.far and n.x < 0 else wear(h, 1405, 560, 1464, 806, 'side')(q, n)) if d > 0 else stone, h.back if h.far and d > 0 else stone, skip='t'); frustum(h, a, b, d, e, 539.6, 560, 15, stone); h.solid(a, b, 540, d, e)
    for a, b in ((397, 433), (741, 777)): slab(h, a, b, 539.6, h.g, -31, 4, stone, h.front, stone, stone, skip='t'); h.solid(a, b, 540, -31, 4)
    for a in (356, 438, 706, 783): slab(h, a, a+28, 539.6, 636.4, 71, 100, wear(h, 358, 549, 384, 596), skip='tu')
    slab(h, 117.6, 1020.4, 630, 672, 172, 206, dark, wear(h, 1, 1, 419, 39, 'beam'), None, h.back if h.far else wear(h, 1, 1, 419, 39, 'beam'), skip='lr'); h.solid(30, 1107, 287, -69, 258, 540)
    # Roof.
    roof = deck(h, 36, 672, 732, 862, 48, 1092, -69, 256)
    crown(h, 48, 1092, 295, 342, -69, 256, (25, 25, 18, 30), 311, h.front, h.side, None, roof, stone, roof)
    for a, b in ((48, 1044), (1044, 1092)): h.m.face([h.at(b, 342, 256), h.at(a, 342, 256), h.at(a, 295, 256), h.at(b, 295, 256)], h.back if a == 48 or not h.far else lambda pts, n: h.back([p-V((76*h.s, 0, 0)) for p in pts]), True)   # in two, met behind the corner pillar: the picture ends before column 1092 and would pull the whole edge along; the short end wears the clean stretch beside it
    slab(h, 48, 1092, 341, 342, -69, 256, dark, skip='flrbt')
    slab(h, 434, 740, 287, 340, -72, -50.6, stone, h.front, stone, top=wear(h, 110, 673, 260, 688, 'top')); slab(h, *((394.6, 703.4) if h.far else (434, 740)), 287, 340, 225.6, 257.2, stone, stone, stone, h.back, top=wear(h, 110, 673, 260, 688, 'top'))
    # Mezzanine, ticket hall under it and the two flights of stairs.
    slab(h, 322, 834, 636, 673, 8, 217, dark, h.front, stone, stone, top=stone); h.solid(322, 834, 636, 8, 217, 673)
    slab(h, 330, 840, 672.6, h.g, 146, 214, stone, None, None, h.back if h.far else None, skip='t')
    for a, b in ((359, 397), (703, 742)) if h.far else (): slab(h, a, b, 539.6, h.g, 205, 223, stone, wear(h, 358, 549, 384, 596), stone, h.back, skip='t'); h.solid(a, b, 540, 205, 223)
    slab(h, 463, 712, 676, h.g, 138, 146.4, stone, h.front, stone, skip='b'); h.solid(330, 840, 672, 138, 217)
    left = [(104, 757), (120, 757), (322.4, 636), (322.4, 680), (289, 699), (289, h.g), (104, h.g)]; right = [(1036, 757), (1018, 757), (833.6, 636), (833.6, 676), (876, 701), (876, h.g), (1036, h.g)]
    for shape, sign in ((left, 1), (right, -1)):
        for d in (54, 142): h.push(shape, d, d+20, back='front', sides=stone, top=stone, under=dark)
        foot, head, n = 120 if sign > 0 else 1018, 322 if sign > 0 else 834, 12; run, rise = (head-foot)/n, (h.g-636)/n
        for i in range(n):
            x, z, y = foot+run*i, foot+run*(i+1), h.g-rise*(i+1); u, v = 170*(n-1-i)/n, 170*(n-i)/n; step, tread = wear(h, 2, u+1, 62, v-1, 'steps'), h.swatch(1262, 645, 1294, 672, 'side')
            q = [h.at(x, y+rise, 73.6), h.at(x, y+rise, 142.4), h.at(x, y, 142.4), h.at(x, y, 73.6)]; h.m.face(q[::-1] if sign > 0 else q, step, True)
            q = [h.at(x, y, 73.6), h.at(x, y, 142.4), h.at(z, y, 142.4), h.at(z, y, 73.6)]; h.m.face(q[::-1] if sign > 0 else q, stone, True)
            h.solid(min(x, z), max(x, z), y, 54, 162)
        a, b = (289, 322.4) if sign > 0 else (876, 833.6); y0, y1 = (699, 680) if sign > 0 else (701, 676); q = [h.at(a, y0, 73.6), h.at(a, y0, 142.4), h.at(b, y1, 142.4), h.at(b, y1, 73.6)]; h.m.face(q if sign > 0 else q[::-1], dark, True)
        q = [h.at(a, h.g, 73.6), h.at(a, h.g, 142.4), h.at(a, y0, 142.4), h.at(a, y0, 73.6)]; h.m.face(q if sign > 0 else q[::-1], stone, True)
        e = 104 if sign > 0 else 1018; h.section(e, e+18, [(4, 767), (4, h.g), (54.4, h.g), (54.4, 740)], stone, h.side)
        for d in (64, 152): fence(h, [(foot-sign*4, 757, d), (head, 636, d)], 37, 34, 3, iron)
        fence(h, [(e+9, 767, 6), (e+9, 741, 56)], 32, 26, 3, iron, 1)
    for a, b in ((104, 289), (876, 1036)): slab(h, a, b, h.g-1, h.g, 73, 143, dark, skip='fblrt')
    fence(h, [(324, 636, 56), (324, 636, 11), (832, 636, 11), (832, 636, 56)], 37, 52, 3, iron); fence(h, [(324, 636, 150), (324, 636, 214), (832, 636, 214), (832, 636, 150)], 37, 86, 3, iron, 1)
    # Rails of the platform.
    for a, b in ((116, 396), (434, 740), (778, 1024)): fence(h, [(a, 488, -28), (b, 488, -28)], 31, 56, 3, iron)
    fence(h, [(70, 488, -31), (70, 488, -64), (34, 488, -64), (34, 488, 253), (1103, 488, 253), (1103, 488, -64), (1070, 488, -64), (1070, 488, -31)], 36, 80, 3, iron)
    # Planters.
    leaf, tall = ((30, 34), (42, 34), (17, 13)), ((44, 48), (54, 48), (30, 12))
    for a, b, v in ((56, 104, 'small'), (338, 436, 'tub'), (740, 836, 'tub'), (1036, 1084, 'small')):
        w = 96 if v == 'tub' else 47; slab(h, a, b, 766, h.g, -78, -31.4 if v == 'tub' else -20, clay, wear(h, 1, 1, w, 36 if v == 'tub' else 38, v), wear(h, 1, 1, 47, 38, 'small'), clay); h.solid(a, b, 766, -78, -31)
        for x in ((a+16, a+34) if v == 'small' else (a+14, a+80)): potted(h, x, -54, [(767, 12), (757, 23), (743, 24), (732, 15), (726, 3)], 'rose', None, False); blades(h, x, 752, -54, 33, 6, leaf, x, .8, .5, 'rose', True)
        if v == 'tub': blades(h, (a+b)/2, 768, -56, 62, 8, tall, .3, 1.1, .3, 'palm'); blades(h, (a+b)/2, 768, -56, 78, 6, tall, .7, 2.6, .24, 'palm')
    repaint(h); return h

def build(n):
    h = globals()[n](); print('SCALE', f'{h.s},{h.cx},{h.g},{h.w}')
    h.save()
    o = bpy.data.objects['Body']; print('HOUSE', n, h.m.tris, 'triangles', tuple(round(v, 1) for v in o.dimensions), 'y from', round(min(v.co.y for v in o.data.vertices), 2), 'metres per pixel', round(h.s, 5))
if __name__ == '__main__':
    for n in sys.argv[sys.argv.index('--')+1:]: build(n)
