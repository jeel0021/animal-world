"""Buildings of the island. blender -b --factory-startup --python-exit-code 1 -P scripts/models/island_houses.py -- <picture name> [...]
Each is measured from concept/buildings/<name>.webp by hull.py. Metres are its height from the ground to the highest point."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()/'scripts/models'))
from hull import *

def hideout():
    return Hull('Hideout', 'hideout', 'hideout', 6).bands(eps=9)

def tower_glass():
    h = Hull('TowerGlass', 'tower_glass', 'tower_glass', 66, wall=995)
    h.bands(y0=36, y1=921)
    h.box(251, 743, 917, h.g, 0, 275, h.flat, h.front, h.side, h.back)
    h.solid(251, 743, 917, 0, 275)
    for x in (286, 708): h.box(x-33, x+33, 24, 38, 0, 275, h.flat, h.front)
    return h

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

def area(shape, poly):
    """Group 3. Pixels of a picture inside a polygon of (px, py) points."""
    ys, xs = np.mgrid[0:shape[0], 0:shape[1]]; m = np.zeros(shape[:2], bool)
    for (a, b), (c, d) in zip(poly, poly[1:]+poly[:1]):
        if b != d: m ^= ((ys < b) != (ys < d)) & (xs < (c-a)*(ys-b)/(d-b)+a)
    return m

def heal(rgb, poly, move, src=None, rows=None, soft=4, flip=None):
    """Group 3. Clean wall paint over a part that is now real: the same courses taken from a clean place `move` pixels aside, of the same picture or of the other view.
    poly may be a box (left, top, right, bottom). rows: a function from the rows here to the rows there. flip: mirror about this column first."""
    if not isinstance(poly[0], tuple): l, t, r, b = poly; poly = [(l, t), (r, t), (r, b), (l, b)]
    dx, dy = move if isinstance(move, tuple) else (move, 0); m = area(rgb.shape, poly).astype(np.float32); src = rgb.copy() if src is None else src
    for _ in range(soft): m = (m+np.roll(m, 1, 0)+np.roll(m, -1, 0)+np.roll(m, 1, 1)+np.roll(m, -1, 1))/5
    ys, xs = np.nonzero(m > .01); to = (rows(ys) if rows else ys)+dy; w = np.minimum(m[ys, xs]*1.6, 1)[:, None]; rgb[ys, xs] = rgb[ys, xs]*(1-w)+sample(src, (xs if flip is None else 2*flip-xs)+dx, to)*w

def sample(rgb, x, y):
    """Group 3. Colours between the pixels."""
    x, y = np.clip(x, 0, rgb.shape[1]-1.001), np.clip(y, 0, rgb.shape[0]-1.001); i, j = np.asarray(x).astype(int), np.asarray(y).astype(int); u, v = (x-i)[..., None], (y-j)[..., None]
    return rgb[j, i]*(1-u)*(1-v)+rgb[j, i+1]*u*(1-v)+rgb[j+1, i]*(1-u)*v+rgb[j+1, i+1]*u*v

def straight(rgb, path, width):
    """Group 3. A bent or leaning beam of the picture laid out as a straight strip, left to right."""
    p = np.array(path, float); long = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); t = np.arange(int(long[-1])); c = np.stack([np.interp(t, long, p[:, i]) for i in (0, 1)], 1)
    g = np.gradient(c, axis=0); g = np.stack([np.convolve(np.pad(g[:, i], 6, 'edge'), np.ones(13)/13, 'valid') for i in (0, 1)], 1); g /= np.linalg.norm(g, axis=1)[:, None]; o = np.arange(int(width))-(width-1)/2
    return sample(rgb, c[None, :, 0]-g[None, :, 1]*o[:, None], c[None, :, 1]+g[None, :, 0]*o[:, None])

def rolled(rgb, views, y0, y1, R, wide, soft=16, start=0):
    """Group 3. The wall of a round tower rolled out flat. views: the middle column of each picture of it, a quarter of the round each, from 45 degrees left of the front. R(rows): its radius. soft: width of the seams, 0 for none. start: degrees to turn the sheet, so its ends fall on an edge of the wall."""
    y = np.arange(y0, y1+1.)[:, None]; q = wide//len(views); out = []
    for x in views: p = np.radians((np.arange(-soft, q+soft)+.5)/q*90-45); out.append(sample(rgb, x+R(y)*np.sin(p)[None], y+0*p))
    if soft:
        for c in out: k = c.mean((0, 2)); k = np.convolve(np.pad(k, 12, 'edge'), np.ones(25)/25, 'valid'); c *= (k.mean()/k)[None, :, None]
        f = np.linspace(0, 1, 2*soft)[None, :, None]; old = [c.copy() for c in out]
        for i, c in enumerate(out): j, k = old[i-1], old[(i+1) % len(out)]; c[:, :2*soft] = old[i][:, :2*soft]*f+j[:, -2*soft:]*(1-f); c[:, -2*soft:] = old[i][:, -2*soft:]*(1-f)+k[:, :2*soft]*f
        out = [c[:, soft:-soft] for c in out]
    return np.roll(np.clip(np.concatenate(out, 1), 0, 1), -round(q*start/90), 1)

def drum(views, y0, y1, wide, soft=20):
    """Group 3. The whole wall of a round tower rolled out from 45 degrees left of the front, a quarter from each view. views: front, right, back and left as (picture, middle column, radius(rows), rows there, how far courses hang at the edge)."""
    y = np.arange(y0, y1+1.)[:, None]; a = (np.arange(wide)+.5)/wide*360-45; out = 0
    for i, (rgb, x, R, rows, sag) in enumerate(views):
        d = (a-i*90+180) % 360-180; w = np.clip((45-np.abs(d))/(soft/wide*360)+.5, 0, 1); p = np.radians(np.clip(d, -60, 60)); out = out+sample(rgb, x+R(y)*np.sin(p)[None], rows(y)+sag(y)*np.sin(p)**2)*w[None, :, None]
    k = np.median(out.mean(2), 0); k = np.convolve(np.pad(k, 12, 'wrap'), np.ones(25)/25, 'valid'); return np.clip(out*(k.mean()/k)[None, :, None], 0, 1)

class Works(Hull):
    """Group 3. A building whose stairs, rails and pipes are real. ready(rgb) gets the picture in memory before it goes on the atlas: it heals the places where such a part was drawn and may return
    more sheets of paint cut out of the same picture, name -> (rows of colour, detail). views: size of the two plain views on the atlas, small when the sheets carry the wall. roof(rgb): the same healing for the top picture, over: its size. rear(rgb): for the back and left picture, behind: its size."""
    def __init__(self, *a, ready=None, roof=None, rear=None, views=1, over=1, behind=1, **k):
        import house; plain = house.Atlas
        def atlas(crops, size):
            rgb = picture(crops['front'][0]); grey = studio(rgb); real = painted(rgb, grey); more = (ready(rgb) if ready else None) or {}; new, masks = {}, {}; far = {}
            for n, (f, l, t, r, b, d) in crops.items():
                if n == 'top':
                    sky = picture(f); g = studio(sky); q = painted(sky, g)[t:b, l:r]; masks[n] = q | object_mask(sky[t:b, l:r], g)
                    if roof: roof(sky)
                    new[n] = (spread(sky[t:b, l:r], 48, q), l, t, r, b, d*over); continue
                if n in ('back', 'left'):
                    if not far: v = picture(f); far.update(rgb=v, grey=studio(v), real=painted(v, studio(v))); rear and rear(v)
                    q = far['real'][t:b, l:r]; masks[n] = object_mask(far['rgb'][t:b, l:r], far['grey']) | q; new[n] = (spread(far['rgb'][t:b, l:r], 48, q), l, t, r, b, d*behind); continue
                q = real[t:b, l:r]; masks[n] = object_mask(rgb[t:b, l:r], grey) | q; new[n] = (spread(rgb[t:b, l:r], 48, q), l, t, r, b, d*views)
            for n, (c, d) in more.items(): masks[n] = np.ones(c.shape[:2], bool); new[n] = (c, 0, 0, c.shape[1], c.shape[0], d)
            return plain(new, size, masks=masks)
        house.Atlas = atlas
        try: super().__init__(*a, **k)
        finally: house.Atlas = plain
    def save(self): self.m.build('Body', self.M, self.root, angle=55); save(self.name, self.folder)   # pipes with few sides still look round
    def quad(self, pts, name, uv):
        """A face with its own place on a sheet of paint."""
        self.m.face(pts, lambda q, n: [self.A.uv(name, *p) for p in uv], True)
    def grain(self, name, box=None, turn=False):
        """Paint for beams, pipes and boards: the strip runs along the longest edge at its own scale, starting anywhere in it."""
        l, t, r, b = box or self.A.at[name][4:]
        def paint(pts, n=None):
            u = max((p-pts[i-1] for i, p in enumerate(pts)), key=lambda e: e.length).normalized(); no = (pts[1]-pts[0]).cross(pts[-1]-pts[0]).normalized(); v = no.cross(u)
            if turn: u, v = v, u
            if u.x+u.y+u.z*.5 < 0: u, v = -u, -v
            q = np.array([(p.dot(u), p.dot(v)) for p in pts])/self.s; q -= q.min(0); w, h = q.max(0); k, j = min(1, (r-l-2)/max(w, .01)), min(1, (b-t-2)/max(h, .01)); j = min(j, 2*k); seed = abs(math.sin(pts[0].x*12.9+pts[0].y*78.2+pts[0].z*37.7)*43758.5) % 1
            x, y = l+1+(r-l-2-w*k)*seed, t+1+(b-t-2-h*j)/2; return [self.A.uv(name, x+a*k, y+c*j) for a, c in q]
        return paint
    def rod(self, a, b, thick, paint, sides=4):
        """A straight round bar without ends."""
        self.pipe([a, b], thick/2, sides, paint)
    def pipe(self, path, r, sides, paint, caps=False): self.m.tube([self.at(*p) for p in path], [q*self.s for q in r] if isinstance(r, list) else r*self.s, sides, paint, caps)
    def skin(self, r, phi, n):
        """Radius of a wall of n flat sides at an angle, so parts end inside it."""
        return r*math.cos(math.pi/n)/math.cos(math.radians((phi % (360/n))-180/n))
    def ring(self, x, d, r, phi, y): return (x+r*math.sin(math.radians(phi)), y, d-r*math.cos(math.radians(phi)))
    def chip(self, x, d, r, phi, w, y0, y1, t, face, edge):
        """A plate or clamp on a round wall. phi: 0 is the front, 90 the right side."""
        q = math.radians(phi); out, along = V((math.sin(q), -math.cos(q), 0)), V((math.cos(q), math.sin(q), 0)); c = self.at(x, 0, d); c.z = 0
        a, b = [[c+(out*k+along*e)*self.s+V((0, 0, (self.g-y)*self.s)) for e, y in ((-w/2, y1), (w/2, y1), (w/2, y0), (-w/2, y0))] for k in (r, r+t)]
        self.m.face(b, face, True)
        for i in range(4): j = (i+1) % 4; self.m.face([a[i], a[j], b[j], b[i]], edge, True)
    def apron(self, x, d, r, w, l, y0, y1, n, top, edge):
        """Group 3. The square walk round the foot of a tower of n sides, cut into stones that meet its wall. w, l: half its width and half its depth."""
        def out(p): u, v = math.sin(math.radians(p)), -math.cos(math.radians(p)); k = min(w/max(abs(u), 1e-9), l/max(abs(v), 1e-9)); return (x+u*k, d+v*k)
        for i in range(n):
            a, b = i*360/n-180, (i+1)*360/n-180; rim = [out(a), out(b)]
            for u, v in ((-w, -l), (w, -l), (w, l), (-w, l)):
                if a+.1 < math.degrees(math.atan2(u, -v)) < b-.1: rim.insert(1, (x+u, d+v))
            f = [self.at(u, y0, v) for u, v in rim]; self.m.face(f+[self.at(*self.ring(x, d, r, b, y0)), self.at(*self.ring(x, d, r, a, y0))], top, True)
            for p, q in zip(rim, rim[1:]): self.m.face([self.at(p[0], y1, p[1]), self.at(q[0], y1, q[1]), self.at(q[0], y0, q[1]), self.at(p[0], y0, p[1])], edge, True)
        self.m.face([self.at(x+u, y1, d+v) for u, v in ((-w, l), (w, l), (w, -l), (-w, -l))], self.dark, True)
    def disc(self, x, d, px, py, zones, squash=1.0):
        """Group 3. The top picture laid on round floors: (px, py) is its centre there, zones: (radius here, radius there) from the middle outwards, squash: how much flatter the picture is than a circle."""
        a, b = zip(*zones)
        def paint(pts, n=None):
            out = []
            for p in pts: u, v = p.x/self.s+self.cx-x, p.y/self.s-d; r = math.hypot(u, v); k = float(np.interp(r, a, b))/max(r, 1e-6); out.append(self.A.uv('top', px+u*k, py-v*k*squash))
            return out
        return paint
    def ribbon(self, path, wide, paint, both=True, upright=False):
        """Group 3. A flat iron band along points, level or upright, seen from both sides."""
        P = [self.at(*p) for p in path]
        for a, b in zip(P, P[1:]):
            o = V((0, 0, 1)) if not upright else (b-a).cross(V((0, 1, 0))).normalized(); o = o*self.s*wide/2; q = [a-o, b-o, b+o, a+o]; self.m.face(q, paint, True)
            k = (q[1]-q[0]).cross(q[3]-q[0]).normalized()*-.004
            if both: self.m.face([p+k for p in q[::-1]], paint, True)
    def gallery(self, x, d, r0, r1, y0, y1, high, sides, posts, floor, edge, strut, rail, wall, top=None, gap=9, drop=26, thick=2.6):
        """Group 3. A walk round a tower: floor and rim, slanting brackets, posts, hand rail and a middle bar, open at the front over `gap` degrees each way for the ladder. wall: radius of the tower below."""
        R = lambda r, p, y: self.at(*self.ring(x, d, r, p, y)); ph = [i*360/sides-180 for i in range(sides+1)]; face = self.m.face
        for a, b in zip(ph, ph[1:]):
            face([R(r1, a, y0), R(r1, b, y0), R(r0, b, y0), R(r0, a, y0)], top or floor, True); face([R(r1, a, y1), R(r1, b, y1), R(r1, b, y0), R(r1, a, y0)], edge); face([R(wall, a, y1), R(wall, b, y1), R(r1, b, y1), R(r1, a, y1)], self.dark, True)
        k = [gap+(360-2*gap)*i/sides for i in range(sides+1)]; q = r1*math.cos(math.pi/sides)
        self.pipe([self.ring(x, d, q, p, y0-high) for p in k], thick*.6, 3, rail); self.ribbon([self.ring(x, d, q, p, y0-high*.5) for p in k], thick*.8, rail)
        for i in range(posts): p = k[round(i*sides/(posts-1))]; self.rod(self.ring(x, d, q, p, y0+1), self.ring(x, d, q, p, y0-high), thick, rail, 3)
        for i in range(8): p = 22.5+45*i; self.rod(self.ring(x, d, r1*.94, p, y1-1), self.ring(x, d, wall-2, p, y1+drop), 4, strut, 3)
    def pierced(self, look, at, a0, a1, y0, y1, holes, paint, edge):
        """Group 3. An upright wall with holes, so windows and doors lie back in it. look: the side it faces, front, back, right or left; at: its plane; a: columns in front, depths at the sides. holes: (a0, a1, y0, y1, how far back, paint of what is in it)."""
        put = {'front': lambda a, y, t: self.at(a, y, at+t), 'back': lambda a, y, t: self.at(a, y, at-t), 'right': lambda a, y, t: self.at(at-t, y, a), 'left': lambda a, y, t: self.at(at+t, y, a)}[look]; turn = 1 if look in ('front', 'right') else -1
        def face(q, p): self.m.face([put(*e) for e in q[::turn]], p, True)
        rows = sorted({y0, y1, *(h[2] for h in holes), *(min(h[3], y1) for h in holes)}); old = None; bands = []
        for a, b in zip(rows, rows[1:]):
            cut = sorted((h[0], h[1]) for h in holes if h[2] <= a and h[3] >= b); free = tuple(zip([a0]+[c[1] for c in cut], [c[0] for c in cut]+[a1]))
            if bands and bands[-1][2] == free: bands[-1][1] = b
            else: bands.append([a, b, free])
        for a, b, free in bands: [face([(l, b, 0), (r, b, 0), (r, a, 0), (l, a, 0)], paint) for l, r in free if r-l > .1]
        for l, r, a, b, t, p in holes:
            face([(l, b, t), (r, b, t), (r, a, t), (l, a, t)], p); ring = [(l, b), (l, a), (r, a), (r, b)]
            for e, f in zip(ring, ring[1:]+([ring[0]] if b < self.g else [])): face([(*f, 0), (*e, 0), (*e, t), (*f, t)], edge)
    def wedge(self, pts):
        """A sloped or round thing you can walk on or against: the convex shape round the points."""
        import bmesh; b = bmesh.new(); [b.verts.new(self.at(*p)) for p in pts]; bmesh.ops.convex_hull(b, input=b.verts); bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context='VERTS')
        c = Mesh(lambda q, n: [(0, 0)]*len(q)); [c.face([v.co.copy() for v in f.verts]) for f in b.faces]; b.free(); self.cols += 1; c.build(f'Solid{self.cols}-convcolonly', self.M, self.root)
    def flight(self, x, d, r0, r1, path, steps, tread, riser, side, rail, high, post, thick=6, band=20, sides=24):
        """Stair round a tower. path: (phi, py) of the treads, phi 0 at the front, 90 at the right side. side: paint of the outer cheek, rail: of the bars."""
        phis, rows = map(np.array, zip(*path)); at = lambda y: float(np.interp(-y, -rows, phis)); R = lambda r, p, y: self.at(*self.ring(x, d, r, p, y)); face = self.m.face; y = [rows[0]+(rows[-1]-rows[0])*i/steps for i in range(steps+1)]
        o = r1-4
        for i in range(steps):
            a, b = at(y[i]), at(y[i+1]); m, k = self.skin(r0, a, sides)-1, self.skin(r0, b, sides)-1
            face([R(m, a, y[i]), R(r1, a, y[i]), R(r1, a, y[i+1]), R(m, a, y[i+1])], riser, True); face([R(m, a, y[i+1]), R(r1, a, y[i+1]), R(r1, b, y[i+1]), R(k, b, y[i+1])], tread, True)
            face([R(k, b, y[i+1]+5), R(o, b, y[i+1]+5), R(o, a, y[i+1]+5), R(m, a, y[i+1]+5)], riser, True); face([R(o, a, y[i]+5), R(m, a, y[i]+5), R(m, a, y[i+1]+5), R(o, a, y[i+1]+5)], riser, True)
        n = max(2, round((phis[-1]-phis[0])/9)); p = np.linspace(phis[0], phis[-1], n+1); q = np.interp(p, phis, rows)
        for (a, u), (b, v) in zip(zip(p, q), zip(p[1:], q[1:])):
            lo, hi = band*.55, -band*.45
            face([R(r1, a, u+lo), R(r1, b, v+lo), R(r1, b, v+hi), R(r1, a, u+hi)], side, True); face([R(o, a, u+hi), R(r1, a, u+hi), R(r1, b, v+hi), R(o, b, v+hi)], side, True)
            face([R(o, b, v+lo), R(o, a, u+lo), R(o, a, u+hi), R(o, b, v+hi)], side, True); face([R(o, a, u+lo), R(o, b, v+lo), R(r1, b, v+lo), R(r1, a, u+lo)], side, True)
            m = (a+b)/2; w = (u+v)/2; self.wedge([(*self.ring(x, d, r, e, z),) for r in (r0-6, r1) for e, z in ((a, u), (b, v), (a, u+26), (b, v+26))])
        self.pipe([self.ring(x, d, r1-3, a, u-high) for a, u in zip(p, q)], thick*.62, 4, rail)
        for a in np.linspace(phis[0]+.5, phis[-1], post): u = float(np.interp(a, phis, rows)); self.rod(self.ring(x, d, r1-3, a, u), self.ring(x, d, r1-3, a, u-high), thick, rail, 3)

def step_tower():
    """Seven storeys. Each has a cornice, a frieze, corner piers with capitals and a wall set back behind them; the lowest also a carved base and the portal."""
    def ready(rgb): raw = rgb.copy(); heal(rgb, (402, 838, 550, 1003), 584, None, None, 2); return dict(stone=(raw[868:905, 300:342], 1), gate=(raw[840:1001, 402:548], 1.4))
    h = Works('StepTower', 'step_tower', 'step_tower', 27, ready=ready)
    X, D = 473.5, 1056-h.w; stone = h.grain('stone'); row = lambda e, y: (e[int(y), 1]-e[int(y), 0])/2; W = lambda y, k=0: (row(h.fx, y)+k, row(h.sx, y)+k)
    side = lambda q, n: h.front(q) if n.y < -.6 else h.back(q) if n.y > .6 else h.side(q, n)
    def tube(rings, close=False):
        """rings: (row, half width, half depth) from below."""
        P = [[h.at(X+a*w, y, D+b*l) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w, l in rings]
        for a, b in zip(P, P[1:]):
            for i in range(4): j = (i+1) % 4; h.m.face([a[i], a[j], b[j], b[i]], lambda q, n: h.dark(q) if n.z < -.6 else stone(q) if n.z > .6 else side(q, n), True)
    def corner(w, rings, t, foot=False, head=False):
        """The same block on all four corners, w wide, standing t in front of the wall behind it. rings: (row, half width, half depth, t if it differs)."""
        for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            put = lambda pts, paint: h.m.face(pts if a*b > 0 else pts[::-1], paint, True)
            P = [[h.at(X+a*u, y, D+b*v) for u, v in ((x-w, l-t), (x-w, l), (x, l), (x, l-w), (x-t, l-w), (x-t, l-t))] for y, x, l, t in [(*q, t)[:4] for q in rings]]
            for p, q in zip(P, P[1:]):
                for i in range(4): put([p[i], q[i], q[i+1], p[i+1]], side)
            for p, on, up in ((P[0], foot, 0), (P[-1], head, 1)):
                if on:
                    for f in ((p[0], p[1], p[2], p[5]), (p[5], p[2], p[3], p[4])): put(f[::-1] if up else f, stone)
    # Ledges in the top picture: middle and the outer half width and half depth of every ring there
    rings = [(57.5, 54.5), (76, 73), (96.5, 92.5), (121, 115.5), (150.5, 139.5), (187.5, 175), (234.5, 218)]; storeys = [(22, 30, 41, 52, 112, 19), (113, 122, 135, 148, 214, 21), (215, 225, 239, 255, 322, 27), (323, 334, 350, 369, 438, 31), (439, 451, 468, 488, 558, 35), (559, 571, 590, 614, 696, 38), (697, 710, 735, 763, 912, 43)]
    foot = (0, 0)
    for i, (a, b, c, d, e, w) in enumerate(storeys):
        S = W(a+4); F = W((b+c)/2); T, U = W(d+4), W(e-6); q, r = rings[i], rings[i-1] if i else (0, 0); B = W(storeys[i-1][4]-2) if i else (0, 0)
        def ledge(pts, n=None): return [h.A.uv('top', *[m+s*g*math.copysign(np.interp(abs(v), [lo, hi], [ro, rq]), v) for m, g, v, lo, hi, ro, rq, s in ((383.5, 1, p.x/h.s+h.cx-X, B[0], S[0], r[0], q[0], 1), (250.5, -1, p.y/h.s-D, B[1], S[1], r[1], q[1], 1))]) for p in pts]
        o, k = [[h.at(X+g*x, a, D+j*l) for g, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for x, l in (S, foot)]
        if i: [h.m.face([o[j], o[(j+1) % 4], k[(j+1) % 4], k[j]], ledge, True) for j in range(4)]
        else: h.m.face(o, ledge, True)
        e = storeys[i+1][0] if i < 6 else e; foot = (U[0]-5, U[1]-5); z = (d-c)/(e-6-d); tube([(e, *foot), (c, T[0]-5-(U[0]-T[0])*z, T[1]-5-(U[1]-T[1])*z), (c, *F), (b, *F), (b, *S), (a, *S)])
        corner(w, [(e, *U), (d-.4, *T)], 5.4); C = (T[0]+5, T[1]+5); corner(w+9, [(d, *C), (c-.3, *C)], 10.4, True, i in (0, 1))
    U = W(960); V = W(985); M = W(930); tube([(h.g, V[0]-6, V[1]-6), (977, V[0]-6, V[1]-6), (975, U[0]-6, U[1]-6), (918, M[0]-6, M[1]-6), (912, W(906)[0]-5, W(906)[1]-5)])
    corner(92, [(h.g, *V), (978, *V)], 6.4, True, True); corner(60, [(976, U[0]+4, U[1]+4, 10.4), (952, *M, 6.4-(U[0]-M[0])*34/57), (941, M[0]-3, M[1]-3, 3.4-(U[0]-M[0])*23/57), (912.5, *M, 6.4)], 6.4, True, True)
    h.m.face([h.at(X+a*(V[0]-6), h.g, D+b*(V[1]-6)) for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1))], h.dark, True)
    # The portal
    f = D-V[1]; gate = lambda q, n: [h.A.uv('gate', h.cx+p.x/h.s-402, h.g-p.z/h.s-840) for p in q]; box = lambda x0, x1, y0, y1, d0, d1: h.box(x0, x1, y0, y1, d0, d1, stone, gate)
    for a, b, c, d in ((414, 433, 404, 440), (516, 535, 510, 546)): box(a, b, 861, 980, f-5, f+40); box(c, d, 978, h.g, f-9, f+20)
    box(406, 544, 843, 853, f-9, f+45); box(409, 541, 853, 863, f-6, f+45); box(440, 510, 994, h.g, f-14, f-1)
    arch = [(446, 995), (446, 912), (454, 893), (474.5, 877), (496, 893), (504, 912), (504, 995)]; A = [h.at(x, y, f-2) for x, y in arch]; B = [h.at(x, y, f+4) for x, y in arch]
    h.m.face([h.at(432.8, 995, f-2), A[0], A[1], A[2], A[3], h.at(474.5, 862.6, f-2), h.at(432.8, 862.6, f-2)], gate, True); h.m.face([A[6], h.at(516.2, 995, f-2), h.at(516.2, 862.6, f-2), h.at(474.5, 862.6, f-2), A[3], A[4], A[5]], gate, True)
    for i in range(6): h.m.face([A[i+1], A[i], B[i], B[i+1]], stone, True)
    h.m.face(B[::-1] if (B[1]-B[0]).cross(B[2]-B[0]).y > 0 else B, gate, True)
    for i, (a, b, c, d, e, w) in enumerate(storeys): x, l = W(d+4); h.solid(X-x, X+x, a, D-l, D+l, e if i < 6 else 999)
    return h

def lighthouse():
    X, D = 464, 133; r = lambda y: float(np.interp(y, [315, 909], [91.5, 136.5])); base = [(990, 155), (966, 154), (964, 150), (938, 149), (936, 146), (914, 144.5), (909, 136.5)]; R = lambda y: np.interp(y, [315, 909, 914, 936, 938, 964, 966, 990], [91.5, 136.5, 144.5, 146, 149, 150, 154, 155])
    def ready(rgb):
        raw = rgb.copy(); more = dict(stone=(raw[978:989, 428:500], 1), red=(raw[596:650, 370:436], 1), step=(raw[965:976, 432:498], 1), gate=(raw[805:991, 396:534], 1), pane=(raw[318:782, 437:492], 1), cap=(raw[36:320, 380:548], 1.3))
        # Sample the paving between two posts. Repeat the radial joints without the railing.
        plan = picture('buildings/top_6.webp')
        v, u = np.mgrid[-150:150, -150:150]
        theta = np.arctan2(u, v) % (math.pi/12) + math.pi/24
        radius = np.interp(np.hypot(u, v), (84, 146), (121, 143))
        joints = sample(plan, 1153+radius*np.sin(theta), 243-.96*radius*np.cos(theta))
        stone = tiles(raw, 925, 858, 937, 937, 300, 300)
        # Keep the dark mortar lines while using the jamb's finer stone grain across each slab.
        mortar = np.minimum(1., joints.mean(2, keepdims=True)/.48)
        more['paving'] = ((stone*.58+joints*.42)*mortar, 1.4)
        more['jamb'] = (stone[:106, :48], 2)
        more['moulding'] = (raw[117:135, 441:488], 3)
        heal(rgb, (396, 800, 533, 992), 606, raw, None, 2)
        for x in (464, 1070):
            for a, b in ((318, 410), (434, 528), (556, 648), (686, 780)): heal(rgb, (x-28, a, x+28, b), -54, None, None, 3)
        for a, b, k in ((221, 230, 9), (242, 252, 9)): heal(rgb, (440, a, 492, b), (0, k), None, None, 1)
        far = picture('buildings/lighthouse_back.webp')
        for x in (465, 1049):
            for a, b in ((318, 410), (434, 528), (556, 648), (686, 780)): heal(far, (x-28, a, x+28, b), -54, None, None, 3)
        w = round(math.pi*280); c = drum([(p, x, R, lambda y: y, lambda y: 0*y) for p, x in ((rgb, 464), (rgb, 1070), (far, 465), (far, 1049))], 316, 990, w, 16); more['wall'] = (np.roll(c, -round(w/32), 1), .85); more['glass'] = (rolled(raw, (464,), 121, 211, lambda y: 68+0*y, 106, 0), 1.5); more['rim'] = (rolled(raw, (464,), 267, 287, lambda y: 122+0*y, 190, 4, 11.25), 1)
        p = np.radians(np.linspace(-15, 15, 38)); y = np.arange(211, 266.)[:, None]; more['drum'] = (sample(rgb, 464+73*np.sin(p)[None], y+0*p), 1.2); return more
    h = Works('Lighthouse', 'lighthouse', 'lighthouse', 25, wall=937, ready=ready, views=.12, over=.8); n = 16; ph = [i*360/n-180+11.25 for i in range(n+1)]; P = lambda q, p, y: h.at(*h.ring(X, D, q, p, y)); stone, red, step = h.grain('stone'), h.grain('red'), h.grain('step')
    def band(q, y, r1, z, name, y0, per=360, n=n, off=11.25):
        """One course of the round wall, painted from a rolled sheet that repeats every `per` degrees."""
        w, hi = h.A.at[name][6:8]
        for i in range(n): a, b = i*360/n-180+off, (i+1)*360/n-180+off; u = ((a+45-off) % per)/per*w; v = u+w*(360/n)/per; h.quad([P(q, a, y), P(q, b, y), P(r1, b, z), P(r1, a, z)], name, [(u, y-y0), (v, y-y0), (v, z-y0), (u, z-y0)])
    for (y, q), (z, e) in zip(base, base[1:]): band(q, y, e, z, 'wall', 316)
    for y, z in ((909, 618), (618, 316)): band(r(y), y, r(z), z, 'wall', 316)
    h.m.face([P(155, p, 990) for p in ph[:0:-1]], h.dark, True)
    # The gallery on its brackets
    band(r(316), 316, 92, 287, 'wall', 316+0) if False else [h.m.face([P(r(316), a, 316), P(r(316), b, 316), P(92, b, 287), P(92, a, 287)], red) for a, b in zip(ph, ph[1:])]
    under = [h.m.face([P(92, a, 287), P(92, b, 287), P(118, b, 287), P(118, a, 287)], step, True) for a, b in zip(ph, ph[1:])]
    band(118, 287, 119, 281, 'rim', 267, 90); band(119, 281, 122, 280, 'rim', 267, 90); band(122, 280, 122, 267, 'rim', 267, 90)
    def floor(q, n):
        return [h.A.uv('paving', 150+1.2*(p.x/h.s+h.cx-X), 150-1.2*(p.y/h.s-D)) for p in q]
    # Bridge the sixteen rim panels to the twelve faces of the lantern without gaps.
    for quadrant in range(4):
        start = 90*quadrant
        outside = [P(122, start-11.25+22.5*i, 267) for i in range(5)]
        inside = [P(73, start-15+30*i, 267) for i in range(4)]
        for i, j, k, l in ((0, 1, 0, 1), (1, 2, 1, 2), (2, 3, 2, 2), (3, 4, 2, 3)):
            h.m.face([outside[i], outside[j], inside[l]]+([inside[k]] if k != l else []), floor, True)
    for i in range(16):
        p = i*22.5; w = 8; q = math.radians(p); o, t = V((math.sin(q), -math.cos(q), 0)), V((math.cos(q), math.sin(q), 0)); c = h.at(X, 0, D); c.z = 0; pt = lambda e, k, y: c+(o*k+t*e)*h.s+V((0, 0, (h.g-y)*h.s))
        prof = [(116, 286.5), (112, 297), (101, 305), (99, 317)]
        for (k, y), (l, z) in zip(prof, prof[1:]): h.m.face([pt(-w, l, z), pt(w, l, z), pt(w, k, y), pt(-w, k, y)], lambda q, n, y=y, z=z: [h.A.uv('cap', X+e-380, v-38) for e, v in ((-w, z), (w, z), (w, y), (-w, y))], True)
        for e in (-w, w): f = [pt(e, k, y) for k, y in prof]+[pt(e, 89.6, 317), pt(e, 89.6, 286.5)]; h.m.face(f if e > 0 else f[::-1], stone, True)
        h.m.face([pt(-w, 89.6, 317), pt(w, 89.6, 317), pt(w, 99, 317), pt(-w, 99, 317)][::-1], stone, True)
    k = [15+30*i for i in range(13)]
    for i in range(12):
        x, y, d = h.ring(X, D, 114, k[i], 268); h.rod((x, y, d), (x, 221, d), 6, red); h.m.lathe(h.at(x, 223, d), (0, 0, 1), [(0, .02), (6*h.s, 5.5*h.s), (11*h.s, .001)], 4, red)
    for y in (228, 248): h.pipe([h.ring(X, D, 114, p, y) for p in k], 1.9, 3, red)
    # Lantern, dome, ball and spike
    band(73, 267, 73, 217, 'drum', 211, 30, 12, -15); band(73, 217, 75, 215, 'drum', 211, 30, 12, -15); [h.m.face([P(q, a*30-15, y), P(q, a*30+15, y), P(e, a*30+15, z), P(e, a*30-15, z)], red, True) for q, y, e, z in ((75, 215, 75, 209), (75, 209, 68, 209)) for a in range(12)]
    # Project the stepped metal lip from its own narrow strip above the lantern glass.
    for i in range(12):
        a, b = i*30-15, i*30+15
        for q, y, e, z in ((68, 135, 74, 134), (74, 134, 74, 130), (74, 130, 76, 129), (76, 129, 76, 122)):
            h.quad([P(q, a, y), P(q, b, y), P(e, b, z), P(e, a, z)], 'moulding',
                   [(3, y-118), (43, y-118), (43, z-118), (3, z-118)])
    for i in range(12):   # each pane is a 30 degree slice of the picture, the lamp stands in the middle one
        a = i*30-15; j = (i % 3)-1; j = j if i % 3 != 2 else 1; u = [(math.sin(math.radians(v))*68+464) for v in ((-16.5, 17.5) if i % 3 == 0 else (17.5, 48) if i % 3 == 1 else (-47, -16.5))]; h.m.face([P(68, a, 209), P(68, a+30, 209), P(68, a+30, 135), P(68, a, 135)], lambda q, n: [h.A.uv('cap', e[0]-380, e[1]-36) for e in ((u[0], 206), (u[1], 206), (u[1], 134), (u[0], 134))], True)
    dome = h.disc(X, D, 1153, 242, [(0, 0), (15, 28), (38, 62), (56, 92), (68, 110), (76, 114)]); prof = [(76, 122), (68, 121), (62, 108), (49, 93), (31, 82), (15, 77)]
    for (q, y), (e, z) in zip(prof, prof[1:]): [h.m.face([P(q, i*30-15, y), P(q, i*30+15, y), P(e, i*30+15, z), P(e, i*30-15, z)], dome) for i in range(12)]
    h.m.lathe(h.at(X, h.g, D), (0, 0, 1), [((h.g-y)*h.s, q*h.s) for y, q in ((78, 16), (73, 15), (71, 8), (65, 8), (60, 12), (53, 13), (46, 10), (41, 3))], 8, lambda q, n: [h.A.uv('cap', 84+max(-12, min(12, ((p.x/h.s) if abs(n.y) >= abs(n.x) else (p.y/h.s-D)))), h.g-p.z/h.s-36) for p in q]); h.pipe([(X, 42, D), (X, 12, D)], [2.4, .5], 4, red)
    # Windows with their stone frames on all four sides
    for p in (0, 90, 180, 270):
        q = math.radians(p); o, t = V((math.sin(q), -math.cos(q), 0)), V((math.cos(q), math.sin(q), 0)); c = h.at(X, 0, D); c.z = 0
        for top, foot in ((323, 403), (441, 523), (562, 643), (692, 775)):
            if p == 0 and foot > 800: continue
            line = [(-24, foot), (24, foot), (24, foot-10), (22, foot-12), (22, top+17), (11, top+2), (-11, top+2), (-22, top+17), (-22, foot-12), (-24, foot-10)]; line = [line[i] for i in (0, 1, 2, 4, 5, 6, 7, 9)]
            f, b = [[c+(o*(r(foot)*.9808+(4 if a else -.1-max(0, abs(e)-r(y)*.195)*.4))+t*e)*h.s+V((0, 0, (h.g-y)*h.s))-o*h.s*(foot-y)*.0757 for e, y in line] for a in (1, 0)]
            h.m.face(f, lambda q, n: [h.A.uv('pane', 27.5+e*.96, y+(1 if y < foot-30 else -1)-318) for e, y in line], True)
            for i in range(8):
                j = (i+1) % 8
                # On the narrow courses the sill spans three wall facets. Follow the two corners.
                back = [b[i]]
                if i == 0 and 24-r(foot)*.195 > 2:
                    back.extend(h.at(*h.ring(X, D, r(foot)-.1, p+angle, foot)) for angle in (-11.25, 11.25))
                h.m.face(back+[b[j], f[j], f[i]], stone, True)
    jamb = h.swatch(1, 1, 47, 105, 'jamb')
    # The portal: steps, jambs, arch, keystone and the door set back
    face = lambda q, n: [h.A.uv('gate', h.cx+p.x/h.s-396, h.g-p.z/h.s-805) for p in q]; box = lambda x0, x1, y0, y1, d0, d1: h.box(x0, x1, y0, y1, d0, d1, jamb, face)
    box(399, 530, 977, 990, -48, 0); box(405, 523, 964, 978, -35, 0)
    for a, b, s in ((413, 432, 0), (498, 517, 0)): box(a, b, 850, 943, -24, 14); box(a-3, b+2, 942, 965, -27, 14); box(a-(6 if a < 464 else 1), b+(1 if a < 464 else 5), 834, 856, -29, 14)
    outer, inner = [(417, 835), (434, 821), (453, 815), (476, 815), (495, 821), (512, 835)], [(431, 853), (440, 845), (455, 839), (473, 839), (489, 845), (498, 853)]
    for i in range(5): g = [inner[i], inner[i+1], outer[i+1], outer[i]]; f, k = [[h.at(*p, d) for p in g] for d in (-24, 10)]; h.m.face(f, face, True); h.m.face(k[::-1], jamb, True); [h.m.face([f[(j+1) % 4], f[j], k[j], k[(j+1) % 4]], jamb, True) for j in range(4)]
    box(453, 476, 809, 830, -29, 14); h.m.face([h.at(x, y, -18.5) for x, y in [(431.4, 964.5), (498.6, 964.5), (498.6, 852.5), (489.3, 844.4), (473, 838.4), (455, 838.4), (439.7, 844.4), (431.4, 852.5)]], face, True)
    h.solid(354, 574, 291, 20, 242); h.solid(398, 530, 100, 65, 197, 291); h.solid(399, 530, 964, -35, 10); h.solid(399, 530, 977, -48, -35)
    return h

def chimney():
    X, D, r = 495, 104, lambda y: float(np.interp(y, [66, 290, 530, 845], [61, 69, 80, 92])); rows = [0, 66, 148, 243, 357, 458, 605, 717, 1024]; there = [0, 64, 143, 238, 352, 455, 602, 716, 1024]
    back = lambda a, b: lambda y: a+np.abs((y-a+4*(b-a)) % (2*(b-a))-(b-a))   # rows to and fro between two courses
    def ready(rgb):
        # Unroll a clean sector of the outer grating between two stanchions.
        plan = picture('buildings/top_8.webp')
        v, u = np.mgrid[0:22, 0:56]
        angle = (u+13)/214
        mesh = sample(plan, 1152+(221-v)*np.sin(angle), 765-.962*(221-v)*np.cos(angle))
        # Repeat a quarter of the brick lip opposite the ladder.
        v, u = np.mgrid[0:18, 0:148]
        angle = (u-74)*math.pi/294
        lip = sample(plan, 1152+(100-v)*np.sin(angle), 765-.96*(100-v)*np.cos(angle))
        raw_rim = rgb[519:530, 440:478]
        rim = .28*raw_rim + .72*raw_rim.mean(2, keepdims=True)
        raw = rgb.copy(); more = dict(grate=(tiles(mesh, 0, 0, 56, 22, 108, 60), 2.4),
            rim=(tiles(rim, 0, 0, 38, 11, 68, 11), 2),
            lip=(lip, 2), apron=(tiles(raw, 983, 885, 1073, 918, 224, 224), 2), gold=(np.repeat(raw[817:819, 398:480], 4, 0), 1), slab=(raw[841:849, 392:598], 1), iron=(straight(raw, [(433, 853), (439, 876)], 5), 1), stone=(raw[876:960, 1056:1085], 1), red=(raw[894:901, 443:550], 1))
        for x, t, c in ((495, 0, 0), (1031, -4, 1)):   # behind rails, brackets and the ladder: the courses beside them
            for a, b, p, q in ((60, 95, 98, 142), (243, 314, 316, 352), (486, 559, 561, 601), (806, 850, 760, 803)): heal(rgb, (x-100, a+t, x+(92 if c else 100), b+t), 0, None if c else raw, lambda y, p=p+t, q=q+t: back(p, q)(y), 2)
        side = rgb.copy(); heal(rgb, (476, 60, 524, 850), 536, side, lambda y: np.interp(y, rows, there), 3); w = 584
        far = picture('buildings/chimney_back.webp')
        for x in (497, 1032):
            for a, b, p, q in ((56, 90, 95, 138), (236, 310, 312, 348), (482, 555, 557, 597), (802, 846, 756, 799)): heal(far, (x-104, a, x+(104 if x < 600 else 74), b), 0, None, lambda y, p=p, q=q: back(p, q)(y), 2)
        radius = lambda y: np.interp(y, [66, 290, 530, 845], [61, 69, 80, 92]); sag = lambda y: np.interp(y, [66, 300, 600, 720], [4.5, 4, 1.5, 0]); to = lambda *q: lambda y: np.interp(y, rows, q); rear = to(0, 62, 146, 237, 354, 455, 603, 714, 1024)
        c = drum([(rgb, X, radius, lambda y: y, sag), (side, 1031, radius, to(*there), sag), (far, 497, radius, rear, sag), (far, 1032, radius, rear, sag)], 64, 844, w, 14); more['wall'] = (np.roll(c, -round(w*.625), 1), 1); return more
    h = Works('Chimney', 'chimney', 'chimney', 44, wall=924, ready=ready, dark=(458, 940)); n = 12; ph = [i*360/n-180 for i in range(n+1)]; P = lambda q, p, y: h.at(*h.ring(X, D, q, p, y))
    gold, iron, stone = (h.grain(k) for k in ('gold', 'iron', 'stone'))
    # Keep the rolled lip on top, even where the longest edge reverses direction.
    def floor(q, n):
        return [h.A.uv('rim', u, v) for u, v in ((2, 9), (53, 9), (53, 2), (2, 2))]
    for y, z in ((840.3, 690), (690, 530), (530, 290), (290, 67)):
        for i in range(n): a, b = ph[i], ph[i+1]; u, v = (a+180)/360*584, (b+180)/360*584; h.quad([P(r(y), a, y), P(r(y), b, y), P(r(z), b, z), P(r(z), a, z)], 'wall', [(u, y-64), (v, y-64), (v, z-64), (u, z-64)])
    # The mouth of the flue is open and black inside
    soot = h.disc(X, D, 1153, 757, [(0, 0), (900, 30)])
    mesh = h.swatch(2, 2, 106, 58, 'grate')
    for i, (a, b) in enumerate(zip(ph, ph[1:])):
        u = 1+48*(i % 3)
        h.quad([P(53, a, 56), P(53, b, 56), P(42, b, 56), P(42, a, 56)],
               'lip', [(u, 1), (u+48, 1), (u+43, 17), (u+5, 17)])
    for i in range(12): a, b = i*30-180, i*30-150; h.m.face([P(42, b, 125), P(42, a, 125), P(42, a, 56), P(42, b, 56)], soot)
    h.m.face([P(42, i*30, 125) for i in range(12)], soot, True)
    for y, q, inner, high, top in ((56, 71, 53, 27, mesh), (277, 88, r(277), 27, mesh), (520, 98, r(520), 27, mesh)): h.gallery(X, D, inner, q, y, y+11, high, 12, 9, floor, floor, iron, gold, r(y+11), top)
    # The caged ladder on the front
    def pole(p, y, out): q = r(y)+out; return (X+p, y, D-math.sqrt(q*q-p*p))
    for s in (-11, 11): h.pipe([pole(s, y, 6) for y in (840, 530, 290, 28)], 1.6, 3, gold)
    for y in range(828, 34, -15): a, b = pole(-11, y, 6), pole(11, y, 6); h.ribbon([a, b], 2.4, gold)
    for hoops in ((816, 745, 683, 620, 557, 492), (466, 430, 378, 318, 250), (223, 162, 101, 31)):
        lo, hi = hoops[0], hoops[-1]
        arc = lambda y: [(X+15*math.sin(t), y, D-r(y)-3-31*math.cos(t)) for t in (math.pi*k/4 for k in (-2, -1, 0, 1, 2))]
        for y in hoops: h.ribbon([pole(-11, y, 6), *arc(y), pole(11, y, 6)], 4, gold)
        for k in (1, 2, 3): h.rod(arc(lo)[k], arc(hi)[k], 2.6, gold, 3)
    # The house at the foot: piers, plinth, cornice and the hood over the door
    side = lambda q, n: h.side(q, n) if abs(n.x) > .5 else h.back(q)
    def block(x0, x1, y0, y1, d0, d1, front=h.front): h.m.box(h.at(x0, y1, d0), h.at(x1, y0, d1), lambda q, n: stone(q, n) if n.z > .5 else h.dark(q, n) if n.z < -.5 else front(q) if n.y < -.5 else side(q, n))
    block(396, 594, 850, 999, 6, 202); [block(x0, x1, 963, 999, d0, d1) for x0, x1 in ((386, 441), (553, 604)) for d0, d1 in ((0, 90), (128, 208))]
    def walk(q, n):
        return [h.A.uv('apron', 112+p.x/h.s+h.cx-X, 112+p.y/h.s-D) for p in q]
    h.apron(X, D, r(840), 107, 106, 840, 851, n, walk, h.grain('slab'))
    for x0, x1 in ((391, 410), (580, 599)):
        for d0, d1 in ((2, 21), (187, 206)): block(x0, x1, 866, 965, d0, d1); block(x0-3, x1+3, 862, 872, d0-3, d1+3)
    for d0, d1 in ((21, 51), (163, 187)):
        for x0, x1 in ((391, 398), (592, 599)): block(x0, x1, 866, 965, d0, d1)
    red = h.grain('red'); h.box(471, 519, 926, 959, 201, 206, red, None, None, h.back); h.box(392, 397, 926, 959, 77, 125, red, None, h.side)
    for x0, x1 in ((441, 457), (537, 553)): block(x0, x1, 902, 999, -4, 8); block(x0, x1, 980, 999, -6, 8)
    h.box(439, 554, 892, 902, -20, 8, red, h.front)
    for x in (448, 545): h.bar((x, 902, -16), (x, 922, -3), 4, iron)
    for x in (428, 565):
        for d, e in ((-1, 6), (209, 202)): h.bar((x, 851, d), (x, 880, e), 5, iron)
    for d in (61, 156):
        for x, e in ((389, 396), (601, 594)): h.bar((x, 851, d), (e, 880, d), 5, iron)
    h.rail([(390, 840, 0), (600, 840, 0), (600, 840, 208), (390, 840, 208), (390, 840, 0)], 23, 34, 2.6, gold)
    h.solid(388, 601, 840, 0, 205); h.solid(425, 565, 34, 32, 172, 840)
    return h

def storage_tank():
    X, D, R = 409, 296, 299; rows = [0, 156, 291, 455, 625, 844, 880, 1024]; there = [0, 172, 308, 461, 629, 842, 878, 1024]
    def ready(rgb):
        raw = rgb.copy(); more = dict(beam=(straight(raw, [(150, 765), (201, 715), (242, 685), (285, 657), (335, 625), (387, 597), (420, 577), (525, 520)], 19), 1),
            bar=(raw[861:875, 110:164], 1), plate=(raw[646:697, 309:341], 1), pipe=(raw[242:412, 203:217].swapaxes(0, 1), 1), thin=(raw[352:486, 245:256].swapaxes(0, 1), 1),
            clamp=(raw[223:237, 180:232], 1), tread=(raw[616:624, 292:311], 1), riser=(raw[616:624, 292:311]*.72, 1), sill=(raw[859:877, 108:165], 1))
        heal(rgb, [(170, 600), (240, 543), (300, 512), (400, 462), (500, 412), (620, 347), (650, 325), (650, 545), (550, 625), (500, 640), (440, 675), (345, 735), (300, 745), (240, 795), (170, 840)], 700, raw, lambda y: np.interp(y, rows, there), 8)
        heal(rgb, (176, 150, 274, 882), 92)
        heal(rgb, [(870, 310), (905, 270), (975, 222), (1030, 188), (1080, 160), (1120, 135), (1204, 140), (1204, 278), (1150, 290), (1100, 325), (1010, 392), (975, 420), (926, 475), (880, 530)], -651, raw, lambda y: np.interp(y, there, rows), 8); heal(rgb, (1322, 160, 1445, 884), -118)
        far = picture('buildings/storage_tank_back.webp'); heal(far, (90, 138, 218, 414), 122); heal(far, (1262, 140, 1445, 884), -185)
        sag = lambda y: 9*np.clip((455-y)/300, 0, 1); to = lambda *q: lambda y: np.interp(y, rows, q); w = round(math.pi*R)
        c = drum([(rgb, X, lambda y: R, lambda y: y, sag), (rgb, 1137, lambda y: 297, to(*there), sag), (far, 433, lambda y: 304, to(0, 157, 297, 452, 623, 842, 878, 1024), sag), (far, 1115, lambda y: 302, to(0, 154, 311, 463, 629, 842, 878, 1024), sag)], 156, 880, 2*w, 40)
        more.update(wall=(c[:, :w], .8), rear=(c[:, w:], .8)); return more
    h = Works('StorageTank', 'storage_tank', 'storage_tank', 11, wall=842, ready=ready, views=.12, over=.75,
        roof=lambda sky: heal(sky, [(1008, 815), (1050, 850), (1050, 922), (975, 900), (970, 825)], 0, flip=1129.5))
    lid = h.disc(X, D, 1129.5, 742, [(0, 0), (292, 186)], 1.0)
    n = 24; w = round(math.pi*R); ph = [i*360/n-180 for i in range(n+1)]; ring = lambda r, y: [h.at(*h.ring(X, D, r, p, y)) for p in ph]
    def band(r, y, q, z, v0, v1):
        a, b = ring(r, y), ring(q, z)
        for i in range(n): u = ((ph[i]+45) % 180)/180*w; e = u+w/n*2; h.quad([a[i], a[i+1], b[i+1], b[i]], 'wall' if -45 <= ph[i] < 134 else 'rear', [(u, v0-156), (e, v0-156), (e, v1-156), (u, v1-156)])
    band(310, 880, 310, 844, 879, 846); band(310, 844, R, 842, 847, 842); band(R, 842, R, 182, 842, 183); band(R, 182, 304, 180, 184, 181); band(304, 180, 304, 158, 181, 160); band(304, 158, 292, 158, 162, 157); band(292, 158, 292, 170, 157, 168)
    h.m.face(ring(292, 170)[:-1], lid, True); h.m.face(ring(310, 880)[:0:-1], h.dark, True)
    hatch = [[h.at(X+122+47*math.cos(t), y, D+158+47*math.sin(t)) for t in (math.tau*i/10 for i in range(10))] for y in (171, 163)]; h.m.loft(hatch, lambda q, n: lid(q))
    beam, bar, pipe, thin = (h.grain(k) for k in ('beam', 'bar', 'pipe', 'thin')); clamp = h.grain('clamp'); plate = lambda q, n: [h.A.uv('plate', *p) for p in ((1, 50), (31, 50), (31, 1), (1, 1))]
    h.flight(X, D, R, 339, [(-62, 866), (-38, 705), (0, 566), (45, 432), (66, 338), (90, 246), (92, 233)], 34, h.grain('tread'), h.grain('riser'), beam, bar, 90, 18)
    # The landing at the top and the foot plate
    P = lambda r, p, y: h.at(*h.ring(X, D, r, p, y))
    for a, b, y, z, k in ((92, 104, 232, 250, 'beam'), (-68, -62, 858, 880, 'sill')):
        g = h.grain(k); h.m.loft([[P(R-2, a, v), P(339, a, v), P(339, b, v), P(R-2, b, v)] for v in (z, y)], g, True, True, True)
    end = [h.ring(X, D, 336, 92, 142), h.ring(X, D, 336, 103, 142), h.ring(X, D, 303, 103, 142)]; h.pipe(end, 3.7, 4, bar)
    for r, p in ((336, 103), (320, 103), (303, 103), (336, 97)): h.rod(h.ring(X, D, r, p, 233), h.ring(X, D, r, p, 142), 6, bar, 3)
    h.rod(h.ring(X, D, 336, -61.5, 870), h.ring(X, D, 336, -61.5, 776), 7, bar)
    for p, y in ((-16.5, 646), (22, 533), (55, 398), (97, 252)): h.chip(X, D, h.skin(R, p, n)-1.2, p, 32, y, y+50, 6, plate, beam); h.rod(h.ring(X, D, 302, p, y+40), h.ring(X, D, 336, p, y-(18 if p < 90 else 6)), 9, beam)
    # The pipes beside the front, as in the front, top, back and left pictures
    for p, q, e, top, foot, turn in ((-39, -30.5, 0, 165, 832, -9),):
        a = lambda r, v, y: h.ring(X, D, r, v, y)
        over = [a(256, p, 172), a(256, p, 164), a(268, p, 161), a(293, p, 158), a(306, p, 163)] if p < 0 else [a(306, p-turn*.75, top-2), a(308, p-turn*.35, top-1), a(310, p-turn*.08, top+5)]
        h.pipe([*over, a(310, p, top+17), a(310, p, foot-12), a(312, p+turn*.3, foot+3), a(322, p+turn*.8, foot+4), a(328, p+turn, foot+18), a(328, p+turn, 880)], 18, 7, pipe, True); h.pipe([a(306, p-turn*.62, top-2), a(306, p-turn*.76, top-2)] if p > 0 else [a(256, p, 171), a(256, p, 165)], 21, 8, clamp, True)
        low = 632 if p < 0 else foot+4
        h.pipe([a(296, q, top+34), a(304, q, top+34), a(306, q, top+44), a(306, q, low)], 7.5, 5, thin)
        for y in (229+e, 425+e*.8, *((644,) if p > 0 else ())): h.chip(X, D, h.skin(R, p, n)-1.2, p, 52, y-7, y+7, 33, clamp, clamp)
        for y in (340+e*.8, 495+e*.3, *((721,) if p > 0 else ())): h.chip(X, D, h.skin(R, q, n)-1.2, q, 28, y-6, y+6, 18, clamp, clamp)
    h.wedge([h.ring(X, D, r, p, y) for p in ph[:-1:2] for r, y in ((302, 880), (302, 160))])
    return h

def control_tower():
    """A shaft with ledges, hoods and pipes on a low hall; on eight brackets a walk with a rail and a cab whose glass leans outwards, twelve sides so that front and side view both fit."""
    def ready(rgb):
        raw = rgb.copy(); more = dict(cement=(raw[322:374, 438:564], 1), soffit=(raw[303:314, 446:560], 1), red=(np.concatenate([raw[284:298, 452:548], raw[297:283:-1, 452:548]]*2), 1), gold=(raw[244:248, 505:555], 1.5), iron=(raw[455:560, 400:405].transpose(1, 0, 2), 1.5), lamp=(raw[78:106, 360:377], 2), mast=(raw[5:104, 494:510], 1.5), light=(raw[897:933, 417:434], 1.5), rust=(raw[880:905, 437:441].transpose(1, 0, 2), 1.5))
        for l, r, m in ((376, 436, 64), (566, 626, -62), (1003, 1056, 74), (1174, 1216, -44), (1056, 1078, 30)): heal(rgb, (l, 302, r, 379), m, raw, None, 1)
        for l, r, m in ((395, 410, 15), (595, 610, -15), (1057, 1073, -16)): heal(rgb, (l, 355, r, 775), m, None, None, 1)
        for l, r in ((432, 446), (549, 564)): heal(rgb, (l, 874, r, 913), (0, 40), None, None, 1)
        heal(rgb, (328, 239, 672, 262), (0, -23), None, None, 1); heal(rgb, (950, 239, 1275, 262), (0, -23), None, None, 1); return more
    def behind(rgb):
        raw = rgb.copy()
        for b, m in (((384, 302, 434, 383), 48), ((544, 302, 612, 383), -66), ((544, 383, 568, 778), -22), ((536, 776, 577, 828), -30), ((998, 302, 1044, 383), 50), ((1164, 302, 1212, 383), -90), ((1000, 383, 1026, 778), 26), ((1000, 776, 1040, 828), 40), ((470, 390, 522, 405), -55), ((470, 511, 522, 525), -55), ((470, 630, 522, 645), -55), ((470, 749, 522, 763), -55)): heal(rgb, b, m, raw, None, 1)
    def roof(rgb):
        # Feather the patches past the shadows without copying the rail around the edge.
        raw = rgb.copy()
        y, x = np.mgrid[154:345, 965:1340]
        roof = rgb[154:345, 965:1340]
        def patch(cx, cy, w, d, dx, dy):
            dist = np.hypot(np.maximum(0, abs(x-cx)-w), np.maximum(0, abs(y-cy)-d))
            mix = np.clip(1-dist/18, 0, 1)[..., None]
            roof[:] += mix*(raw[y+dy, x+dx]-roof)
        patch(1152, 255, 103, 6, 0, -85)
        # The mast shadow extends below the foot. Fold a clear strip above the mast
        # over the entire footprint, staying inside the octagonal parapet.
        patch(1152, 252, 32, 60, -5, 104+np.abs(y-247)-y)
        for x0, dx in ((994, 76), (1310, -76)):
            patch(x0, 259, 20, 22, dx, -61)
    h = Works('ControlTower', 'control_tower', 'control_tower', 30, wall=968, ready=ready, roof=roof, rear=behind); X, D = 499.5, 143; cement, soffit, red, gold, iron, rust = [h.grain(n) for n in ('cement', 'soffit', 'red', 'gold', 'iron', 'rust')]
    def ring(y, a, b): return [h.at(X+x, y, D+d) for x, d in ((-a[0], -b[2]), (a[0], -b[2]), (a[1], -b[1]), (a[2], -b[0]), (a[2], b[0]), (a[1], b[1]), (a[0], b[2]), (-a[0], b[2]), (-a[1], b[1]), (-a[2], b[0]), (-a[2], -b[0]), (-a[1], -b[1]))]
    def look(i, lean):
        """The view that shows face i. lean: how far its picture hangs down at the outer edge of the head, which is drawn from below."""
        def paint(q, n):
            p = []
            for v in q:
                x, d = v.x/h.s+h.cx-X, v.y/h.s-D; e = abs(x)/177 if i in (11, 0, 1, 5, 6, 7) else abs(d)/166; o = v.copy(); o.z -= h.s*lean*float(np.interp(e, [.36, .81, 1], [0, 2.5, 12]))
                if i == 4: o.y = (D-d)*h.s
                p.append(o)
            return h.front(p) if i in (11, 0, 1) else h.back(p, V((0, 1, 0))) if i in (5, 6, 7) else h.side(p, V((1 if i < 5 else -1, 0, 0)))
        return paint
    def band(lo, hi, paint=None, lean=0):
        for i in range(12): j = (i+1) % 12; h.m.face([lo[i], lo[j], hi[j], hi[i]], paint or look(i, lean), True)
    big, small, step = [((61.5*k, 140*k, 177*k), (57*k, 134*k, 166*k)) for k in (1, .9, .87)]; head, waist, foot = ((52, 131, 167), (54, 126, 156)), ((43, 101, 132), (42, 101, 121)), ((45, 104, 135), (44, 104, 124)); deck = ((56, 134, 186.5), (52, 122, 172))
    # Roof: the red rim, its upper step and the floor
    there = [(-94, -222), (94, -222), (230, -93), (230, 92), (94, 222), (-94, 222), (-230, 92), (-230, -93)]; here = [(p.x/h.s+h.cx-X, p.y/h.s-D) for p in ring(0, *big)]
    def far(shape, u, v):
        for (a, b), (c, d) in zip(shape, shape[1:]+shape[:1]):
            k = a*d-b*c; m = (u*(d-b)-v*(c-a)); s, t = (k/m if m else 0), (a*v-b*u)
            if s > 0 and t <= 1e-6 and (c*v-d*u) >= -1e-6: return s
            if s > 0 and t >= -1e-6 and (c*v-d*u) <= 1e-6 and a*u+b*v > 0: return s
        return 1
    def top(q, n=None):
        out = []
        for p in q: u, v = p.x/h.s+h.cx-X, p.y/h.s-D; k = 1/far(here, u, v); w = float(np.interp(k, [0, .87, .9, 1], [0, .915, .935, .995]))/max(k, 1e-6)*far(there, u, v)/far(here, u, v); out.append(h.A.uv('top', 1152+u*w, 256-v*w))
        return out
    a, b, c, d = ring(144, *big), ring(125, *big), ring(125, *small), ring(104, *small); e = ring(104, *step); band(a, b, None, 1); band(b, c, top); band(c, d, None, 1); band(d, e, top); h.m.face(e, lambda q, n: [h.A.uv('top', 1152+(p.x/h.s+h.cx-X)*.9, 256-(p.y/h.s-D)*.9) for p in q], True)
    plaster = lambda q, n: [h.A.uv('top', 1152+(p.x/h.s+h.cx-X)*.76, 256-(p.y/h.s-D)*.76) for p in q]
    # Cab: beam under the roof, leaning glass between posts, sill
    f, g, w, s = ring(144, *head), ring(154, *head), ring(262, *waist), ring(262, *foot); z = ring(281, *foot); band(f, a, soffit); band(g, f, cement); band(s, w, cement); band(z, s, cement)
    panes = {0: ('front', (456, 157), (549, 157), (541, 260), (461, 260)), 1: ('front', (565, 158), (627, 160), (607, 260), (556, 260)), 11: ('front', (377, 160), (440, 158), (448, 260), (398, 260)), 2: ('side', (1053, 158), (996, 160), (1014, 260), (1064, 260)), 3: ('side', (1069, 157), (1169, 157), (1165, 260), (1077, 260)), 4: ('side', (996, 160), (1053, 158), (1064, 260), (1014, 260))}
    for i in range(12):
        j = (i+1) % 12; v = panes[{5: 11, 6: 0, 7: 1, 8: 2, 9: 3, 10: 4}.get(i, i)]; t = v[1:] if i != 2 else (v[2], v[1], v[4], v[3]); h.quad([w[i], w[j], g[j], g[i]], v[0], [t[3], t[2], t[1], t[0]])
    for i in range(12):   # a post on every corner
        for j, m in ((i-1, -1), ((i+1) % 12, 1)):
            lo, hi = (w[j]-w[i]).normalized()*h.s*5, (g[j]-g[i]).normalized()*h.s*7; o = (w[j]-w[i]).cross(g[i]-w[i]).normalized()*m*h.s*1.15; q = [w[i]+o, w[i]+lo+o, g[i]+hi+o, g[i]+o]; h.m.face(q[::m], cement, True); q = [w[i]+lo+o, w[i]+lo, g[i]+hi, g[i]+hi+o]; h.m.face(q[::m], cement, True)
    # The walk, its rail and the eight brackets
    p, q, r = ring(281, *deck), ring(300, *deck), ring(281, *foot); band(q, p); band(p, r, plaster); h.m.face(q[::-1], cement, True)
    t = [(v.x/h.s+h.cx, v.y/h.s) for v in ring(0, *[[k*.982 for k in v] for v in deck])]; t += t[:1]
    h.pipe([(x, 246, d) for x, d in t], 1.7, 3, gold); h.pipe([(x, 263, d) for x, d in t], 1.2, 3, gold)
    for i in range(12):
        for k in ((0, .5) if i % 3 == 0 else (0,)): x, d = [u+(v-u)*k for u, v in zip(t[i], t[i+1])]; h.rod((x, 282, d), (x, 246, d), 3, gold, 3)
    for u, v, half, reach, at in ((0, -1, 105, 157, 86), (0, 1, 102, 157, 86), (1, 0, 126.5, 173, 71), (-1, 0, 125.5, 173, 71)):
        for m in (-at, at):
            prof = [(half-.5, 299.6), (reach, 299.6), (reach-1, 306), (reach-9, 317), (half+4, 383), (half-.5, 383)]; C = [[h.at(X+u*k+(m+g if v else 0), y, D+v*k+(m+g if u else 0)) for k, y in prof] for g in (-11, 11)]; C = C if u-v > 0 else C[::-1]
            # Seat each bracket against the sloping outer edge of the gallery.
            if v:
                for cheek in C:
                    limit = 172-(abs(cheek[1].x/h.s+h.cx-X)-56)*50/78
                    for vertex in cheek[1:3]:
                        vertex.y = (D+v*min(abs(vertex.y/h.s-D), limit-.5))*h.s
            h.m.face(C[0][::-1], cement, True); h.m.face(C[1], cement, True)
            for i in range(1, 5): h.m.face([C[0][i], C[1][i], C[1][i+1], C[0][i+1]][::-1], cement, True)
    # The shaft with slanting corners, its ledges, hoods, pipes and vents
    rear = lambda q, n: h.back(q, n) if h.far else h.front(q)
    def oct(y, k=0): l, r, f, b, u, v = 374-k, 626+k, 38-k, 245+k, 8, 20; return [h.at(x, y, d) for x, d in ((l+u, f), (r-u, f), (r, f+v), (r, b-v), (r-u, b), (l+u, b), (l, b-v), (l, f+v))]
    wall = lambda q, n: h.front(q) if n.y < -.95 else rear(q, n) if n.y > .95 else red(q) if abs(n.z) > .5 else h.side(q, n)
    def collar(lo, hi, paint=wall): [h.m.face([lo[i], lo[(i+1) % 8], hi[(i+1) % 8], hi[i]], paint, True) for i in range(8)]
    collar(oct(835.5), oct(299.6))
    for a, b in ((380, 388), (493, 505), (612, 625), (731, 743)): collar(oct(b, 3.6), oct(a, 3.6)); collar(oct(a, 3.6), oct(a)); collar(oct(b), oct(b, 3.6))
    for y in (386, 504.5, 624, 743):
        for m in (1, -1):
            if m > 0:
                h.section(430, 573, [(39, y+17), (21, y+17), (21, y+8), (29, y+8), (29, y), (39, y)], lambda q, n: h.front(q, n) if abs(n.y) > .9 else red(q), red)
                for x in (446, 557): h.ribbon([(x, y+16, 23), (x, y+30, 38)], 5, rust)
            else:
                h.box(479, 527, y+7, y+17, 244, 262, red)
                for x in (486, 520): h.ribbon([(x, y+16, 260), (x, y+30, 245)], 5, rust)
            l, r = sorted((X+m*125.5, X+m*143)); h.box(l, r, y+7, y+17, 139, 185, red, red, h.side, red); [h.ribbon([(X+m*141, y+16, d), (X+m*126, y+30, d)], 5, rust) for d in (146, 178)]
    vent = lambda *b: h.box(*b, iron, h.front, h.side, rear); slats = lambda q, n: [h.A.uv('front', a, b) for a, b in ((587, 822), (616, 822), (616, 781), (587, 781))]
    x = 443; h.pipe([(x, 345, 244), (x, 341, 250), (x, 768, 250), (x, 772, 244)], 2.8, 4, iron); [h.pipe([(x, y-3, 250), (x, y+3, 250)], 5, 4, iron) for y in (441, 564, 683)]; h.box(426, 460, 780, 823, 244, 249, iron, None, None, slats)
    k = X-126.5; h.pipe([(k+2, 352, 221), (k-4, 348, 221), (k-4, 768, 221), (k+2, 772, 221)], 2.8, 4, iron); [h.pipe([(k-4, y-3, 221), (k-4, y+3, 221)], 5, 4, iron) for y in (437, 564, 683)]
    for a, b, c, d in ((190, 224, 780, 823), (83, 117, 335, 376)): h.box(k-4, k+1, c, d, a, b, iron, None, lambda q, n: slats(q, n) if n.x < 0 else iron(q))
    for m in (1, -1):
        for x in (402, 602):
            if m > 0: h.pipe([(x, 357, 39), (x, 360, 33), (x, 768, 33), (x, 772, 39)], 2.8, 4, iron); [h.pipe([(x, y-3, 33), (x, y+3, 33)], 5, 4, iron) for y in (445, 566, 684)]; vent(x-15.5, x+14.5, 780, 823, 34, 39)
        if m < 0: break
        k = X+m*126.5; h.pipe([(k-m*2, 345, 101), (k+m*4, 341, 101), (k+m*4, 341, 97), (k+m*4, 768, 97), (k-m*2, 772, 97)], 2.8, 4, iron); [h.pipe([(k+m*4, y-3, 97), (k+m*4, y+3, 97)], 5, 4, iron) for y in (443, 565, 683)]; vent(*sorted((k-m, k+m*4)), 780, 823, 76, 112)
    # The hall: cornice, walls, the bay with its door set back, the canopy and the lamps
    view = lambda name, k, m, l, r: lambda q, n: [h.A.uv(name, min(r, max(l, k+m*p.x/h.s)), min(1001, max(837, h.g-p.z/h.s))) for p in q]; side = lambda q, n: h.side(q, n); hall = view('front', h.cx, 1, 314, 683); end = h.back if h.far else view('side', 1105, -.6, 993, 1216); L, R, F, B = 313, 685, 22, 250
    h.box(L, R, 853.5, h.g, F, B, cement, hall, side, end); h.box(310.5, 686.5, 835, 854, F-3, B+3, lambda q, n: (plaster if n.z > .5 else cement)(q, n), hall, side, end)
    for a, b in ((411, 443), (552, 585)): h.box(a, b, 849, h.g, 0, F+1, cement, h.front, side)
    h.box(443, 552, 849, 902, 5, F+1, cement, h.front); h.box(443, 459, 902, h.g, 5, F+1, cement, h.front); h.box(537, 552, 902, h.g, 5, F+1, cement, h.front); h.box(459, 537, 902, h.g, 13, F+1, cement, h.front); h.box(407, 588, 835, 850, F-6, F, cement, h.front)
    h.section(424, 571, [(6, 875), (-43, 873), (-43, 856), (6, 852)], lambda q, n: h.front(q) if n.y < -.9 else red(q), side)
    for x in (439, 556): h.pipe([(x, 873, -30), (x, 904, 2)], 4, 4, red)
    for x in (425, 570.5): h.box(x-6, x+6, 899, 931, -6, 1, iron, lambda q, n: [h.A.uv('light', 8.5+(p.x/h.s+h.cx-x)*1.2, 18-((p.z/h.s)-(h.g-915))) for p in q])
    h.box(385, 395, 344, 373, 32, 39, iron, h.front)
    # On the roof: two red lamps, the mast and the frame of the aerial, parallel to the front parapet
    cap = lambda name, x, y: lambda q, n: [h.A.uv(name, x+max(-x+1, min(x-1, (v.x/h.s+h.cx-c0) if abs(n.y) >= abs(n.x) else (v.y/h.s-d0))), h.g-v.z/h.s-y) for v in q]
    for c0, d0 in ((X-132, D), (X+132, D)): h.m.lathe(h.at(c0, h.g, d0), (0, 0, 1), [((h.g-y)*h.s, k*h.s) for y, k in ((105, 5), (97, 6.5), (94, 4.5), (85, 4.5), (81, 1.5))], 8, cap('lamp', 8.5, 78), True)
    c0, d0 = X, D; h.m.lathe(h.at(X, h.g, D), (0, 0, 1), [((h.g-y)*h.s, k*h.s) for y, k in ((105, 5), (99, 3.2), (65, 3.2), (62, 6.5), (57, 3), (50, 6.5), (45, 3), (38, 6), (34, 2), (6, 1.2))], 5, cap('mast', 8, 5), True)
    A = lambda u, y: (X-37+101*u, y, D)
    for u, y in ((0, 38), (1, 38), (.6, 83)): h.pipe([A(u, 105), A(u, y)], 1.3, 3, iron, True)
    h.pipe([A(0, 83), A(1, 83)], 1.4, 3, iron, True)
    h.solid(311, 686, 834, 0, 248); h.solid(374, 626, 300, 38, 245, 834); h.solid(X-160, X+160, 104, D-150, D+150, 300); return h

def warehouse():
    """A hall with a sunk tin roof behind a blue rim, two roller doors and two window bands set back in the wall, pilasters, a plinth and three lamps on their pipes."""
    def ready(rgb):
        raw = rgb.copy(); more = dict(blue=(raw[300:343, 90:300], 1), steel=(raw[485:496, 165:450], 1), plaster=(raw[480:570, 1130:1330], 1), stone=(raw[640:722, 1090:1290], 1), lamp=(raw[344:404, 266:326], 1.3), pole=(raw[350:366, 522:528], 1.3))
        for b, m in (((262, 346, 330, 402), (80, 0)), ((500, 346, 552, 403), (0, 62)), ((730, 346, 798, 402), (-80, 0))): heal(rgb, b, m, None, None, 2)
        return more
    h = Works('Warehouse', 'warehouse', 'warehouse', 9, wall=1068, ready=ready); blue, steel, plaster, stone, pole = [h.grain(n) for n in ('blue', 'steel', 'plaster', 'stone', 'pole')]; side = lambda q, n: h.side(q, n); L, R, B = 48.5, 996.5, 421
    pick = lambda p: lambda q, n: h.front(q) if n.y < -.9 else h.back(q, n) if n.y > .9 else h.side(q, n) if abs(n.x) > .9 else p(q, n)
    # Walls: plinth 0, pilasters 1.5 and wall 6 pixels behind the front line
    doors, panes = ((159, 456), (593, 891)), ((128, 479), (571, 922))
    h.pierced('front', 6, L+4, R-4, 345, h.g, [(a, b, 498, h.g, 9, h.front) for a, b in doors]+[(a, b, 404, 468, 7, h.front) for a, b in panes], h.front, plaster)
    for look, x, s in (('right', R-4, 1), ('left', L+4, -1)):
        h.pierced(look, x, 6, B-4, 345, h.g, [], side, plaster)
        for a, b in ((1.5, 33), (B-33, B-1.5))[:1 if s < 0 else 2]: h.box(*sorted((x, x+s*2.5)), 343, 629, a, b, plaster, None, side)
        h.box(*sorted((x, x+s*4)), 628, h.g, 0, B, stone, h.front, side, h.back)
    h.pierced('back', B-4, L+4, R-4, 345, h.g, [(569, 917, 404, 469, 7, h.back), (123, 473, 404, 469, 7, h.back), (228, 321, 517, h.g, 8, h.back)], h.back, plaster)
    for a, b in ((L, 228), (321, R)): h.box(a, b, 628, h.g, B-5, B, stone, None, side, h.back)
    for a, b in ((L+1.5, 87), (501, 536), (956, R-1.5)): h.box(a, b, 343, 629, B-5, B-1.5, plaster, None, plaster, h.back)
    # Meter with its pipes at the back, round vent on the left
    h.box(144, 188, 546, 602, B-5, B+8, steel, None, steel, h.back); h.m.lathe(h.at(166, 568, B+8), (0, 1, 0), [(0, 13*h.s), (4*h.s, 12*h.s), (4*h.s, .001)], 8, h.back)
    for x in (159, 173): h.pipe([(x, 601, B-1), (x, 629, B-1)], 3.5, 4, h.back)
    h.m.lathe(h.at(L+4, 408, 119), (-1, 0, 0), [(0, 23*h.s), (4*h.s, 22*h.s), (4*h.s, 17*h.s), (.6*h.s, 16*h.s), (.6*h.s, .001)], 12, lambda q, n: h.behind('left', q))
    for a, b in ((L+1.5, 89), (508, 543), (957, R-1.5)): h.box(a, b, 343, 629, 1.5, 7, plaster, h.front, side)
    for a, b in ((L, 147), (468, 582), (904, R)): h.box(a, b, 628, h.g, 0, 7, stone, h.front, side)
    for a, b in doors:
        for l, r in ((a-12, a+.5), (b-.5, b+12)): h.box(l, r, 497, h.g, -2, 8, steel, h.front)
        h.box(a-13, b+13, 482, 498.5, -5, 8, steel, h.front)
    # The rim and the sunk roof with its seams, hatch and drains
    ring = lambda y, x0, x1, d0, d1: [h.at(x, y, d) for x, d in ((x0, d0), (x1, d0), (x1, d1), (x0, d1))]
    def band(a, b, p): [h.m.face([a[i], a[(i+1) % 4], b[(i+1) % 4], b[i]], p, True) for i in range(4)]
    out, lip, inn = (39.5, 1004.5, -10.5, 427.5), (38, 1006, -12, 429), (62, 982, 14, 403); band(ring(345, L+4, R-4, 6, B-4), ring(345, *out), blue); band(ring(345, *out), ring(298, *out), pick(blue)); band(ring(298, *out), ring(298, *lip), blue); band(ring(298, *lip), ring(290, *lip), pick(blue)); band(ring(290, *lip), ring(290, *inn), h.flat); band(ring(290, *inn), ring(303, *inn), blue); h.m.face(ring(303, *inn), h.flat, True)
    for x in (374, 671): h.section(x-3, x+3, [(13, 303), (13, 300.5), (404, 300.5), (404, 303)], lambda q, n: h.flat(q, n) if n.z > .5 else blue(q, n), blue)
    h.section(61, 983, [(196, 303), (197, 300.5), (201, 300.5), (202, 303)], lambda q, n: h.flat(q, n) if n.z > .3 else blue(q, n), blue); h.box(781, 888, 292, 303.5, 255, 357, lambda q, n: h.flat(q, n) if n.z > .5 else blue(q, n))
    for x in (142, 900): h.m.lathe(h.at(x, 303.5, 85), (0, 0, 1), [(0, 19*h.s), (3*h.s, 18*h.s), (3*h.s, 13*h.s), (1.5*h.s, 12*h.s), (1.5*h.s, .001)], 10, lambda q, n: h.overhead(q))
    # Lamps: a pipe out of the wall and a tin shade
    for x in (296, 525, 764):
        shade = lambda q, n, x=x: [h.A.uv('lamp', 30+max(-23, min(23, (p.x/h.s+h.cx-x) if abs(n.y) >= abs(n.x) else p.y/h.s+22)), h.g-p.z/h.s-344) for p in q]
        h.pipe([(x, 351, 6), (x, 349, -16), (x, 353, -22), (x, 368, -22)], 3, 5, pole); h.m.lathe(h.at(x, h.g, -22), (0, 0, 1), [((h.g-y)*h.s, r*h.s) for y, r in ((396, 14), (398, 24.5), (392, 25), (380, 15), (369, 8), (366, 3))], 10, shade); h.m.lathe(h.at(x, h.g, -22), (0, 0, 1), [((h.g-396)*h.s, .001), ((h.g-396)*h.s, 24.5*h.s)], 10, lambda q, n: [h.A.uv('lamp', 30+max(-20, min(20, p.x/h.s+h.cx-x)), 52) for p in q])
    h.solid(48, 995, 339, 0, 418); return h

def factory():
    """Four saw teeth: tin roofs that rise to the right and end in a steep wall of glass. Steel posts and a beam stand in front of the plaster, windows and the gate lie back in it."""
    def ready(rgb): raw = rgb.copy(); return dict(steel=(np.concatenate([raw[457:470, 60:220], raw[469:456:-1, 60:220]]*2), 1), red=(raw[667:688, 252:412], 1), plaster=(raw[474:560, 905:1080], 1), tin=(raw[334:343, 900:1100], 1))
    h = Works('Factory', 'factory', 'factory', 11, wall=880, ready=ready); steel, red, plaster, tin = [h.grain(n) for n in ('steel', 'red', 'plaster', 'tin')]; L, R, B = 31, 829, 631
    def level(pts, a=445, b=464):   # the beam lies a little higher in the side pictures
        out = [p.copy() for p in pts]
        for p in out: p.z = (h.g-float(np.interp(h.g-p.z/h.s, [333, 345, 454, 472, 661, 692], [333, 345, a, b, 661, 692])))*h.s
        return out
    side = lambda q, n: h.side(level(q, 441, 460) if h.far and n.x < 0 else level(q), n); gable = lambda q, n: h.back([p-V((4.5*h.s, 0, 0)) for p in q]); rear = lambda q, n: h.back(q if h.far else level(q), n)
    pick = lambda p: lambda q, n: h.front(q) if n.y < -.9 else rear(q, n) if n.y > .9 else side(q, n) if abs(n.x) > .9 else p(q, n)
    peaks = (237, 431, 625, 820); starts = (27, 230, 424, 618)
    h.pierced('front', 6, L+6, R-6, 453, h.g, [(a, b, 514, 601, 6, h.front) for a, b in ((75, 207), (268, 400), (658, 789))]+[(443, 611, 540, h.g, 9, h.front)], h.front, plaster)
    for look, x in (('right', R-6), ('left', L+6)): h.pierced(look, x, 6, B-6, 454, h.g, [], side, plaster)
    h.pierced('back', B-6, L+6, R-6, 454, h.g, [(449, 586, 514, 602, 6, rear), (64, 203, 514, 602, 6, rear), (287, 357, 559, h.g, 9, rear)], rear, plaster)
    for a, b in ((446, 592), (59, 208)): h.box(a, b, 602, 610, B-7, B-1, plaster, None, plaster, rear)
    h.box(277, 368, 549, 560, B-7, B+5, steel, None, steel, rear)
    for a, b in ((494, 541), (88, 133)): h.box(L+2.5, L+7, 496.5, 532, a, b, steel, None, side)
    for a, b in ((69, 211), (262, 404), (652, 794)): h.box(a, b, 601, 609, 1, 7, plaster, h.front)
    h.box(418, 637, 527, 538, -5, 7, steel, h.front, side)
    h.m.face([h.at(L+6, y, d) for y, d in ((454, B-6), (454, 6), (433.6, 6), (433.6, B-6))], steel, True)
    # Beam all round, posts, their feet and the plinth
    ring = lambda y, k: [h.at(x, y, d) for x, d in ((L+k, k), (R-k, k), (R-k, B-k), (L+k, B-k))]
    def band(a, b, p): [h.m.face([a[i], a[(i+1) % 4], b[(i+1) % 4], b[i]], p, True) for i in range(4)]
    band(ring(472, 6), ring(472, 3), steel); band(ring(472, 3), ring(454, 3), pick(steel)); h.m.face(ring(454, 3), steel, True)
    cols = ((L, 52, 33, 49), (225, 247, 228, 245), (418, 440, 421, 437), (615, 637, 617, 635), (808, R, 810, 827))
    for d0, d1, e0, e1 in ((0, 7, 2, 7), (B-7, B, B-7, B-2)):
        for a, b, l, r in cols if d0 < 9 else ((L, 52, 33, 49), (219, 242, 221, 240), (412, 434, 414, 432), (607, 629, 609, 626), (808, R, 810, 827)): h.box(l, r, 453, 662, e0, e1, steel, h.front if d0 < 9 else None, side, rear if d0 > 9 else None); h.box(a, b, 661, h.g, d0, d1, red, h.front if d0 < 9 else None, side, rear if d0 > 9 else None)
    for x0, x1, s in ((L, L+7, 0), (R-7, R, 0)):
        o = 2 if x0 < 99 else 0
        for a, b in ((2, 18), (207, 224), (407, 424), (613, 629)): h.box(x0+o, x1-2+o, 453, 662, a, b, steel, None, side); h.box(x0, x1, 661, h.g, a-2, b+2, red, None, side)
        h.box(x0+(1.5 if x0 < 99 else 0), x1-(0 if x0 < 99 else 1.5), 663, h.g, 2, B-2, red, None, side)
    for a, b in ((L+2, 441), (613, R-2)): h.box(a, b, 663, h.g, 1.5, 7, red, h.front)
    for a, b in ((L+2, 287), (357, R-2)): h.box(a, b, 663, h.g, B-7, B-1.5, red, None, None, rear)
    # The teeth
    there = ((100, 214), (256, 352), (394, 491), (532, 629))
    for k, (a, p) in enumerate(zip(starts, peaks)):
        t0, t1 = there[k]; top = lambda q, n: [h.A.uv('top', t0+(e.x/h.s+h.cx-a)/(p-a)*(t1-t0), 476-(e.y/h.s+2)/634*439) for e in q]
        low = lambda x: 437+(344.5-437)*(x-a-3)/(p-a-3); slab = [(a+3, 437), (p, 344.5), (p, 332), (a-1, 424)]; F, K = [[h.at(x, y, d) for x, y in slab] for d in (-2, 632)]; h.m.face(F, h.front, True); h.m.face(K[::-1], gable, True)
        for i, paint in enumerate((steel, side, top, tin)): j = (i+1) % 4; h.m.face([F[j], F[i], K[i], K[j]], paint, True)
        l, r = a+(10 if k == 0 else 6.5), p-7; I = [(l+28 if k == 0 else l+22, 447), (p-19, 447), (p-19, 364), (l+28 if k == 0 else l+22, 429)]; O = [(l, 454), (r+7, 454), (r, low(r)), (l, low(l))]
        for look, d, s in ((h.front, 6, 1), (gable, B-6, -1)):
            P = [[h.at(x, y, d+t*s) for x, y in e] for e, t in ((O, 0), (I, 0), (I, 5))]
            for i in range(4): j = (i+1) % 4; h.m.face([P[0][i], P[0][j], P[1][j], P[1][i]][::s], look, True); h.m.face([P[1][i], P[1][j], P[2][j], P[2][i]][::s], plaster, True)
            h.m.face(P[2][::s], look, True)
        # Steep glass behind steel posts
        lean = lambda y, o: p-7+(y-344.5)*.065+o; S = lambda d, y, o: h.at(lean(y, o), y+(3 if y < 400 else 0)-(o*.44 if y < 400 else 0), d); h.m.face([S(6, 454, 0), S(B-6, 454, 0), S(B-6, 344, 0), S(6, 344, 0)], lambda q, n: h.side(level(q)), True)
        for d0, d1 in ((5.5, 20), (208, 224), (408, 424), (611, B-5.5)):
            for q, paint in (([(d0, 454, 5), (d1, 454, 5), (d1, 344, 5), (d0, 344, 5)], lambda q, n: h.side(level(q))), ([(d0, 454, 0), (d0, 454, 5), (d0, 344, 5), (d0, 344, 0)], h.front if d0 < 9 else steel), ([(d1, 454, 5), (d1, 454, 0), (d1, 344, 0), (d1, 344, 5)], steel)): h.m.face([S(*e) for e in q], paint, True)
    h.solid(33, 827, 438, 0, 629); return h

def blue_shed():
    """An open shed: eight steel posts on stone feet, beams, purlins and knee braces that carry a blue tin roof."""
    def ready(rgb): raw = rgb.copy(); return dict(web=(tiles(raw, 145, 410, 322, 421, 956, 34), 1), flange=(tiles(raw, 145, 421, 322, 431, 956, 10), 1), steel=(raw[466:642, 378:398].transpose(1, 0, 2), 1), beam=(raw[391:408, 140:328], 1), blue=(raw[338:383, 90:470], 1), under=(raw[338:383, 90:470]*np.array([.45, .45, .5]), .6), stone=(raw[666:690, 55:99], 1), lip=(raw[331:337, 100:400], 1), knee=(straight(raw, [(92, 451), (130, 412)], 9), 1.3))
    h = Works('BlueShed', 'blue_shed', 'blue_shed', 7.5, wall=1080, ready=ready); steel, beam, blue, stone, lip, knee = [h.grain(n) for n in ('steel', 'beam', 'blue', 'stone', 'lip', 'knee')]; side = lambda q, n: h.side(q, n); L, R, F, B = 43, 1014, -13, 413
    rear = lambda q, n: h.back(q, n) if h.far else h.front(q); pick = lambda p: lambda q, n: h.front(q) if n.y < -.9 else rear(q, n) if n.y > .9 else side(q, n) if abs(n.x) > .9 else p(q, n)
    # Roof: tin with a turned-down skirt, open below, and a raised strip along the front and the back
    ring = lambda y, k: [h.at(x, y, d) for x, d in ((L-k, F-k), (R+k, F-k), (R+k, B+k), (L-k, B+k))]
    def band(a, b, p): [h.m.face([a[i], a[(i+1) % 4], b[(i+1) % 4], b[i]], p, True) for i in range(4)]
    under = lambda q, n: h.A.face('under', [(1+(p.x/h.s+h.cx-L)/(R-L)*377, 1+(p.y/h.s-F)/(B-F)*42) for p in q])
    band(ring(392, 0), ring(337, 0), pick(blue)); band(ring(337, 0), ring(337, 1), lip); band(ring(337, 1), ring(334, 1), pick(lip)); h.m.face(ring(334, 1), h.flat, True); band(ring(392, -4), ring(392, 0), lip); band(ring(341, -4), ring(392, -4), lambda q, n: [h.A.uv('under', 1+(p.y/h.s-F if abs(n.x) > .5 else p.x/h.s+h.cx-L)*.38, 1+(h.g-p.z/h.s-340)*.8) for p in q]); h.m.face(ring(341, -4)[::-1], under, True)
    for a, b in ((F-1, F+20), (B-20, B+1)): h.box(L-1, R+1, 331, 334.6, a, b, lambda q, n: h.flat(q, n) if n.z > .5 else lip(q, n), h.front, side)
    # Posts, feet, beams, purlins and braces
    behind = lambda q, n: h.back([p-V((7*h.s, 0, 0)) for p in q]) if h.far else h.front(q)   # the back picture has its posts 7 pixels aside
    posts, rows = (75.5, 388, 677, 991.5), (13, 387)
    for d in rows:
        look = h.front if d < 99 else None
        h.box(posts[0]-10, posts[3]+10, 391, 408, d-8, d+8, beam, h.front, None, behind)
        for i, x in enumerate(posts):
            h.box(x-12, x+12, 391, 664, d-11.5, d+11.5, steel, h.front, side, behind)
            for y0, y1 in ((390, 407), (443, 463), (645, 663)): h.box(x-13.5, x+13.5, y0, y1, d-13, d+13, steel, h.front, side if i in (0, 3) else lambda q, n: [h.A.uv('front', 388+p.y/h.s-d, h.g-p.z/h.s) for p in q], behind)
            foot = lambda q, n, x=x: [h.A.uv('front', x+(p.x/h.s+h.cx-x)*.9, min(689, max(666, h.g-p.z/h.s))) for p in q]; h.box(x-25.5, x+25.5, 663, h.g, d-25.5, d+25.5, stone, foot, side, behind if h.far else foot); h.solid(x-13, x+13, 391, d-13, d+13)
            for m in (-1, 1):
                if (i or m > 0) and (i < 3 or m < 0): h.rod((x+m*10, 457, d), (x+m*61, 402, d), 13, knee, 4)
            m = 1 if d < 99 else -1; h.rod((x, 457, d+m*10), (x, 402, d+m*61), 13, knee, 4)
    # Long purlins bear on four transverse girders. Their webs reach the roof sheet.
    web, flange = h.grain('web'), h.grain('flange')
    for x in posts:
        h.box(x-4, x+4, 374, 403, rows[0], rows[1], web)
        h.box(x-10, x+10, 403, 407, rows[0]+7, rows[1]-7, flange)
    for d in (13, 106, 200, 294, 387):
        h.box(L+3, R-3, 340.5, 370, d-3, d+3, web)
        h.box(L+3, R-3, 370, 374.5, d-9, d+9, flange)
    return h

def hangar():
    """A hall for aeroplanes under a round tin roof with four steel ribs. Both gates open into the same passage."""
    X, Y, Q = 412, 870, 553; top = lambda x, k=0: Y-math.sqrt((Q-k)**2-(x-X)**2); n = 12; ang = [math.radians(-44.1+88.2*i/n) for i in range(n+1)]
    def ready(rgb):
        # Retain the wear from the plinth, without its red pigment or the wall ribs.
        raw = rgb.copy(); dim = np.array([.30, .33, .40])
        wear = tiles(raw, 1096, 683, 1268, 701, 192, 240).mean(2, keepdims=True)
        slab = np.array([.46, .45, .43]) + .21*(wear-wear.mean())
        return dict(slab=(slab, 1), steel=(raw[476:488, 180:660], 1), post=(raw[492:670, 36:52].transpose(1, 0, 2), 1), tin=(raw[536:600, 1092:1284], 1), inner=(raw[536:600, 1092:1284]*dim, .7), red=(raw[664:704, 1088:1284], 1), cap=(raw[317:321, 900:1200], 1), knee=(straight(raw, [(330, 412), (400, 345)], 7), 1.3))
    h = Works('Hangar', 'hangar', 'hangar', 13, wall=852, ready=ready); steel, post, tin, inner, red, cap, knee = [h.grain(k) for k in ('steel', 'post', 'tin', 'inner', 'red', 'cap', 'knee')]; F, B = -3, 659; P = lambda a, k, d: h.at(X+(Q-k)*math.sin(a), Y-(Q-k)*math.cos(a), d); face = lambda q, p: h.m.face(q, p, True)
    def rear(q, n):
        # The gate is offset from the ridge. Fit the jambs and both outside posts separately.
        cols = (25, 34, 53, 128, 146, 153, 678, 686, 704, 772, 790, 799)
        return h.A.face('back', [(float(np.interp(h.cx+p.x/h.s, cols, cols[::-1])), h.g-p.z/h.s) for p in q])
    def side(q, n):
        # The side drawing flattens the roof. Fit its truss, glazing and plinth below the curved eave.
        rows = (474, 489, 529, 538, 546, 552, 615, 621, 676, h.g)
        def uv(p):
            d = p.y/h.s
            u = float(np.interp(d, (0, 16, 215, 231, 433, 448, 640, 656), (1507, 1491, 1300, 1285, 1083, 1068, 868, 852))) if n.x < 0 else h.w+d
            return u, float(np.interp(h.g-p.z/h.s, rows, (319, 341, 394, 407, 450, 457, 524, 531, 664, 708)))
        return h.A.face('left' if n.x < 0 else 'side', [uv(p) for p in q])
    # The roof: sheet, ribs that stand above it, its edge and the ceiling
    ribs = ((F, 28), (207, 240), (424, 457), (628, B))
    for a, b in zip(ang, ang[1:]):
        for (c, d), (e, f) in zip(ribs, ribs[1:]): face([P(a, 4, d), P(b, 4, d), P(b, 4, e), P(a, 4, e)], h.flat)
        for i, (c, d) in enumerate(ribs):
            face([P(a, 0, c), P(b, 0, c), P(b, 0, d), P(a, 0, d)], h.flat)
            if i: face([P(a, 4.4, c), P(b, 4.4, c), P(b, 0, c), P(a, 0, c)], steel)
            if i < 3: face([P(b, 4.4, d), P(a, 4.4, d), P(a, 0, d), P(b, 0, d)], steel)
        for d, m, look, e in ((F, 1, h.front, 0), (B, -1, rear, B-3)):
            face([P(a, 7, d), P(b, 7, d), P(b, 0, d), P(a, 0, d)][::m], look); face([P(a, 7, e), P(b, 7, e), P(b, 7, d), P(a, 7, d)][::m], cap)
            face([P(a, 27, e), P(b, 27, e), P(b, 7, e), P(a, 7, e)][::m], look); face([P(a, 27, e+5*m), P(b, 27, e+5*m), P(b, 27, e), P(a, 27, e)][::m], steel)
        # the gable behind the frame, down to the lower beam
        xs = [X+(Q-26.5)*math.sin(q) for q in (a, b)]
        for d, m, look in ((5, 1, h.front), (B-8, -1, rear)): face([h.at(xs[0], 489, d), h.at(xs[1], 489, d), P(b, 26.5, d), P(a, 26.5, d)][::m], look)
    for m in (-1, 1): e = [P(m*ang[-1], k, d) for k, d in ((4, F), (4, B), (12, B), (12, F))]; face(e[::-m], cap); [face([P(m*ang[-1], k, d) for k, d in ((0, c), (0, d), (4, d), (4, c))][::-m], steel) for c, d in ribs]; w = 412+m*373; face([e[3], e[2], h.at(w, 481, B), h.at(w, 481, F)][::m], steel)
    # Frame of the gables: beams, struts and corner irons
    def strip(a, b, w, d, m, look, t=4):
        u = ((b[0]-a[0])/math.dist(a, b), (b[1]-a[1])/math.dist(a, b)); o = (-u[1]*w/2, u[0]*w/2); q = [(a[0]+o[0], a[1]+o[1]), (b[0]+o[0], b[1]+o[1]), (b[0]-o[0], b[1]-o[1]), (a[0]-o[0], a[1]-o[1])]
        f, g = [h.at(*p, d) for p in q], [h.at(*p, d+t*m) for p in q]; face(f[::m], look); [face([g[i], g[j], f[j], f[i]][::m], knee) for i, j in ((0, 1), (2, 3))]
    for d, m, look in ((0, 1, h.front), (B-3, -1, rear)):
        for y0, y1, l, r in ((429, 441, 128, 704), (474, 489.5, 34, 790)): h.box(l, r, y0, y1, *sorted((d, d+m*6)), steel, h.front if m > 0 else None, None, rear if m < 0 else None)
        for x in (415.5,): strip((x, 429), (x, 344), 12, d+m, m, look)
        for x in (243, 316, 514, 586): strip((x, 429), (x, top(x, 26)), 8, d+m, m, look)
        for s in (1, -1): x = lambda v: 415.5+s*(v-415.5); strip((x(320), 425), (x(408), 343), 8, d+m*2, m, look, 3); strip((x(313), 425), (x(248), top(x(248), 28)), 8, d+m*2, m, look, 3)
        for l, r in ((53, 128), (704, 772)):
            strip((l, 498), (r, 600), 7, d+2*m, m, look, 3)
            strip((l, 600), (r, 498), 7, d+m, m, look, 4)
            strip((l-2, 604), (r+2, 604), 7, d+m, m, look)
    # Both side trusses stand proud of the cladding. Only the outer web and its two returns show.
    for l, r, s in ((34, 146, -1), (686, 790, 1)):
        x, y = (l+5, r) if s < 0 else (r-5, l); look = 'left' if s < 0 else 'right'
        bays = ((16, 215), (231, 433), (448, 640))
        holes = [(a+3, b-2, 552, 615, 5, side) for a, b in bays]
        for a, b in ((489, 529), (529, 538), (538, 546), (546, 621), (621, 676), (676, h.g)):
            h.pierced(look, x, 5, B-8, a, b, holes if a == 546 else [], side, tin)
        def raised(corners, depth, paint, edge, returns):
            # Each piece sits against the side wall. Its bed and buried ends are inside the cladding.
            f, g = [[h.at(x+t*s, z, d) for d, z in corners] for t in (depth, 0)]
            face(f[::s], paint)
            for i in returns:
                j = (i+1) % 4
                face([g[i], g[j], f[j], f[i]][::s], edge)
        for a, b in bays:
            c = (a+b)/2
            for u, v in ((a, c), (b, c), (c, c)):
                # Offset across the bar in the depth/height plane. Positive winding faces right.
                length = math.hypot(43, v-u)
                dd, dz = 4.4*43/length, 4.4*(v-u)/length
                raised([(u-dd, 531-dz), (u+dd, 531+dz), (v+dd, 488+dz), (v-dd, 488-dz)], 3.5 if u != v else 4, side, steel, (1, 3))
        h.box(*sorted((x, x+5*s)), 474, 489.5, 0, B-3, steel, None, side)
        h.box(*sorted((x, x+6*s)), 676, h.g, 2, B-5, red, None, side)
        for a, b, t in ((529, 538, 4.4), (546, 552, 2.5), (615, 621, 2.5)):
            raised([(2, b), (B-5, b), (B-5, a), (2, a)], t, side, steel, (0, 2))
        for a, b in ((0, 16), (215, 231), (433, 448), (640, 656)):
            # Split at the tie so the riveted joints sit on it, including on the reversed left view.
            for top, foot in ((488, 529), (529, 538), (538, 676)):
                raised([(a, foot), (b, foot), (b, top), (a, top)], 5, side, post, (1,) if a == 0 else (3,) if b == 656 else (1, 3))
            h.box(*sorted((x, x+8*s)), 675, h.g, a-2.7, b+2.7, red, None, side)
        q = 153 if s < 0 else 678
        for d, m, paint in ((0, 1, h.front), (B-3, -1, rear)):
            h.pierced('front' if m > 0 else 'back', d+5*m, min(x, y), max(x, y), 489, h.g, [], paint, tin)
            def jamb(a, b, top, foot, start, end, edge):
                h.box(a, b, top, foot, *sorted((d+m*start, d+m*end)), edge, paint if m > 0 else None, None, paint if m < 0 else None)
            for a, b in ((34, 53), (128, 146)) if s < 0 else ((686, 704), (772, 790)):
                jamb(max(a, 34.2), min(b, 789.8), 488, 676, 0, 6, post)
                jamb(a-2.8, b+2.8, 675, h.g, -3, 6, red)
            jamb(min(x, y), max(x, y), 676, h.g, 0, 6, red)
            jamb(*sorted((y, q)), 488, h.g, 1, 12, post)
            c = [(q, 489), (q-s*52, 489), (q-s*50, 498), (q-s*30, 506), (q-s*14, 524), (q-s*7, 548), (q, 548)]
            f, g = [[h.at(*p, d+t*m) for p in c] for t in (2, 6)]
            k = -s*m; face(f[::-k], paint); face(g[::k], steel)
            for i in range(1, 6): face([f[i], f[i+1], g[i+1], g[i]][::k], steel)
        face([h.at(q, z, d) for d, z in ((12, h.g), (B-15, h.g), (B-15, 489), (12, 489))][::-s], inner)
        h.solid(l if s < 0 else 678, 153 if s < 0 else r, 475, 0, 655)
    def lining(q, n):
        return [h.A.uv('inner', 1+(p.x/h.s+h.cx-153)/525*190, 1+p.y/h.s/B*62) for p in q]
    face([h.at(x, 489, d) for x, d in ((153, B-8), (678, B-8), (678, 5), (153, 5))], lining)
    face([h.at(x, h.g-.6, d) for x, d in ((153, 1), (678, 1), (678, B-4), (153, B-4))], h.swatch(2, 2, 190, 238, 'slab'))
    for d, m in ((1, 1), (B-4, -1)):
        face([h.at(x, z, d) for x, z in ((153, h.g), (678, h.g), (678, h.g-.6), (153, h.g-.6))][::m], steel)
    for d in (223, 440): h.box(150, 681, 488, 500, d-7, d+7, steel)
    h.solid(34, 790, 348, 0, 655, 488); return h

def terminal():
    """A glass hall under a wavy roof slab with standing seams. Columns, mullions, beams and the two door frames stand in front of the glass, lamps hang under the eaves."""
    def ready(rgb): raw = rgb.copy(); a = raw[377:389, 1122:1490]; return dict(soffit=(np.concatenate([a, a[::-1]]*2), .8), shell=(raw[262:300, 1230:1500], 1), stone=(raw[430:560, 66:96].transpose(1, 0, 2), 1), bar=(raw[577:588, 110:490], 1), red=(raw[743:772, 64:99], 1), lamp=(raw[366:376, 1159:1192], 1))
    h = Works('Terminal', 'terminal', 'terminal', 14.5, wall=1078, ready=ready); soffit, shell, stone, bar, red = [h.grain(k) for k in ('soffit', 'shell', 'stone', 'bar', 'red')]; F, B = -28, 433; face = lambda q, p: h.m.face(q, p, True)
    def level(pts):   # the side picture shows its beam a little higher
        out = [p.copy() for p in pts]
        for p in out: p.z = (h.g-float(np.interp(h.g-p.z/h.s, [340, 402, 575, 590, 740, 774], [352, 390, 556, 572, 737, 774])))*h.s
        return out
    side = lambda q, n: h.side(level(q), n); rear = lambda q, n: h.back([p-V((11.5*h.s, 0, 0)) for p in q])   # the walls stand 11 pixels aside in the back picture
    # The roof slab and its seams
    edge = [(x, y+1) for x, y in h.edge_top(26, 999, 1.6)]; edge[0], edge[-1] = (25, edge[0][1]+3), (1000, edge[-1][1]+3); xs, ys = zip(*edge); top = lambda x: float(np.interp(x, xs, ys)); T = 57
    for (a, y), (b, z) in zip(edge, edge[1:]):
        face([h.at(a, y+T, F), h.at(b, z+T, F), h.at(b, z, F), h.at(a, y, F)], h.front); face([h.at(b, z+T, B), h.at(a, y+T, B), h.at(a, y, B), h.at(b, z, B)], h.back if h.far else h.front)
        face([h.at(a, y, F), h.at(b, z, F), h.at(b, z, B), h.at(a, y, B)], h.overhead); face([h.at(b, z+T, F), h.at(a, y+T, F), h.at(a, y+T, B), h.at(b, z+T, B)], soffit)
    for x, m in ((1000, 1), (25, -1)): y = top(x); face([h.at(x, y+T, F), h.at(x, y+T, B), h.at(x, y, B), h.at(x, y, F)][::m], lambda q, n: [h.A.uv('left' if n.x < 0 else 'side', 1482-p.y/h.s if n.x < 0 else 1050+(p.y/h.s-F)/(B-F)*460, 256+(h.g-p.z/h.s-y)/T*90) for p in q])
    for p in (77, 116, 152, 189, 226, 264, 303, 343, 383, 424, 466, 504, 544, 580, 614, 651, 690):
        x = 25+(p-35)/698*975; y, z = top(x-2), top(x+2); a, b, c, d = [[h.at(x+e, v, w) for w in (F+3, B-3)] for e, v in ((-2.2, y+.5), (-1.2, y-2.5), (1.2, z-2.5), (2.2, z+.5))]
        for u, v in ((a, b), (b, c), (c, d)): face([u[0], v[0], v[1], u[1]], h.overhead)
        face([a[0], d[0], c[0], b[0]], shell); face([d[1], a[1], b[1], c[1]], shell)
    lamp = lambda c, u, v: h.quad([c-u-v, c+u-v, c+u+v, c-u+v], 'lamp', [(1, 1), (32, 1), (32, 9), (1, 9)])
    for x in (174, 293, 417, 613, 742, 863):
        for d in (-12,) if not h.far else (-12, 427): y, z = top(x-14)+T+.7, top(x+14)+T+.7; lamp((h.at(x-14, y, d)+h.at(x+14, z, d))/2, (h.at(x-14, y, d)-h.at(x+14, z, d))/2, V((0, 4.5*h.s, 0)))
    for d in (97, 222, 350):
        for x in (984, 45): lamp(h.at(x, top(x)+T+.7, d), V((0, 14*h.s, 0)), V((4.5*h.s, 0, 0)))
    # Glass walls, eight pixels behind the columns
    L, R, D0, D1 = 72, 964, 14, 414; cut = [L]+[x for x in xs if L < x < R]+[R]; low = lambda x: top(x)+T
    for a, b in zip(cut, cut[1:]):
        face([h.at(a, h.g, D0), h.at(b, h.g, D0), h.at(b, low(b), D0), h.at(a, low(a), D0)], h.front); face([h.at(b, h.g, D1), h.at(a, h.g, D1), h.at(a, low(a), D1), h.at(b, low(b), D1)], rear)
    face([h.at(L, h.g, D1), h.at(R, h.g, D1), h.at(R, h.g, D0), h.at(L, h.g, D0)], h.dark)
    for x, m in ((R, 1), (L, -1)):
        for y, z in ((low(x), 575), (575, 590), (590, h.g)): face([h.at(x, z, D0), h.at(x, z, D1), h.at(x, y, D1), h.at(x, y, D0)][::m], side)
    for a, b, l, r in ((65, 99, 61, 102), (500, 533, 497, 538), (941, 971, 934, 975)):
        for d, e, k in ((1, 37, 3),) if a != 500 else ((1, 20, 3),):
            y, z = low(a), low(b); P, Q = [[h.at(x, v, w) for w in (d, e)] for x, v in ((a, y), (b, z))]; p, q = [[h.at(x, 740.4, w) for w in (d, e)] for x in (a, b)]
            face([p[0], q[0], Q[0], P[0]], h.front if d < 9 else stone); face([q[0], q[1], Q[1], Q[0]], side if a != 500 else stone); face([q[1], p[1], P[1], Q[1]], rear if d > 9 else stone); face([p[1], p[0], P[0], P[1]], side if a != 500 else stone)
            h.box(l, r, 740, h.g, d-2, e+3, red, h.front if d < 9 else None, side if a != 500 else None, rear if d > 9 else None)
    for a, b, l, r in ((64, 95, 61, 100), (502.5, 536.5, 499, 540), (938.5, 971, 934.5, 975)):   # columns at the back, slim as both side pictures show them
        y, z = low(a), low(b); P, Q = [[h.at(x, v, w) for w in (D1-6, D1+8)] for x, v in ((a, y), (b, z))]; p, q = [[h.at(x, 740.4, w) for w in (D1-6, D1+8)] for x in (a, b)]
        face([q[1], p[1], P[1], Q[1]], rear); face([p[1], p[0], P[0], P[1]], stone); face([q[0], q[1], Q[1], Q[0]], stone); face([p[0], q[0], Q[0], P[0]], stone); h.box(l, r, 740, h.g, D1-6, D1+11, red, None, None, rear)
    def fin(look, a, y0, y1, w=3, t=5):   # an upright bar in front of the glass
        at = {'front': lambda o, k: (a+o, D0-k), 'back': lambda o, k: (a-o, D1+k), 'right': lambda o, k: (R+k, a+o), 'left': lambda o, k: (L-k, a-o)}[look]; g = [[h.at(at(o, k)[0], y, at(o, k)[1]) for y in (y1, y0)] for o, k in ((-w, 0), (-w, t), (w, t), (w, 0))]; paint = {'front': h.front, 'back': rear, 'left': side, 'right': side}[look]
        for i in range(3): face([g[i][0], g[i+1][0], g[i+1][1], g[i][1]], paint if i == 1 else bar)
    for x in (171, 241, 305, 372, 440, 597, 664, 732, 799, 867): [fin('back', x, y, z) for y, z in ((low(x)-.3, 575.4), (589.6, 765.4))]; fin('front', x, low(x)-.3, 646 if 244 < x < 437 or 599 < x < 796 else h.g)
    for d in (108, 186, 264, 342): [fin(k, d, y, z) for k, x in (('right', R), ('left', L)) for y, z in ((low(x)-.3, 575.4), (589.6, 765.4))]
    for a, b in ((98, 501), (532, 942)): h.box(a, b, 575, 590, D0-8, D0+1, bar, h.front); h.box(a, b, 450, 455, D0-3, D0+1, bar, h.front); [h.box(a, b, y, z, D1-1, D1+k, bar, None, None, rear) for y, z, k in ((575, 590, 6), (451, 456, 3))]
    for a, b in ((98, 245), (436, 501), (532, 600), (795, 942)): h.box(a, b, 765, h.g, D0-6, D0+1, bar, h.front)
    h.box(L, R, 765, h.g, D1-1, D1+6, bar, None, None, rear)
    for a, b in ((R-1, R+6), (L-6, L+1)): h.box(a, b, 575, 590, 36, D1-5, bar, None, side); h.box(a, b, 765, h.g, 36, D1-5, bar, None, side)
    for a, b in ((244, 437), (599, 796)):
        h.box(a, b, 644, 663, -6, D0+1, bar, h.front); [h.box(l, r, 662, h.g, -5, D0+1, bar, h.front) for l, r in ((a, a+9), (b-9, b))]
        for i in range(1, 4): x = a+(b-a)*i/4; h.box(x-(4 if i == 2 else 2), x+(4 if i == 2 else 2), 663, h.g, 5, D0+1, bar, h.front)
    h.solid(65, 971, 306, 0, 422); return h

def dam():
    """A weir between two piers: sloping buttresses, a spillway, a ribbed steel gate in its rails, a bridge with railings, the winch and two gate houses."""
    def ready(rgb): raw = rgb.copy(); return dict(stone=(raw[625:745, 1230:1460], 1), steel=(raw[583:626, 360:436], 1), gold=(raw[238:240, 290:425].repeat(2, 0), 1.3), rust=(raw[238:288, 600:622].transpose(1, 0, 2), 1), red=(raw[292:304, 60:290], 1), wall=(np.concatenate([raw[212:232, 1270:1455], raw[231:211:-1, 1270:1455]]*2), 1), rail=(raw[330:405, 342:350].transpose(1, 0, 2), 1.3), lamp=(raw[158:190, 276:315], 1.3), slab=(raw[292:305, 370:680], 1))
    def roof(rgb): [heal(rgb, b, m, None, None, 3) for b, m in (((1052, 650, 1118, 714), (-68, 0)), ((1114, 650, 1182, 714), (-130, 0)), ((1178, 650, 1248, 714), (78, 0)))]
    def behind(rgb):   # the railing before the houses and the rails that cross the slab are real
        for a, b in ((82, 276), (753, 943), (1081, 1287)): heal(rgb, (a, 235, b, 291), 0, None, lambda y: 215+np.abs((y-235) % 36-18), 1)
        for b, m in (((314, 293, 364, 329), 56), ((672, 293, 718, 329), -50)): heal(rgb, b, m, None, None, 1)
    h = Works('Dam', 'dam', 'dam', 22, wall=1200, ready=ready, roof=roof, rear=behind); stone, steel, gold, rust, red, wall, bar, slab = [h.grain(k) for k in ('stone', 'steel', 'gold', 'rust', 'red', 'wall', 'rail', 'slab')]; face = lambda q, p: h.m.face(q, p, True); side = lambda q, n: h.side(q, n)
    rear = lambda q, n: h.back(q, n) if h.far else stone(q, n); room = lambda q, n: h.back(q, n) if h.far else h.front(q)
    def over(x0, x1, d0, d1, box):   # a place of the top picture laid on a floor
        l, t, r, b = box; return lambda q, n=None: [h.A.uv('top', l+(p.x/h.s+h.cx-x0)/(x1-x0)*(r-l), b-(p.y/h.s-d0)/(d1-d0)*(b-t)) for p in q]
    def loft(rows, back=None):   # rows from the top: (y, left, right, front, back)
        P = [[h.at(x, y, d) for x, d in ((l, f), (r, f), (r, b), (l, b))] for y, l, r, f, b in rows]
        def cheek(q, n):   # sides that lean two ways: level courses, drawn square to the face
            if abs(n.z) < .02 and abs(n.y) < .02: return side(q, n)
            u = V((-n.y, n.x, 0)).normalized()*(1 if n.x > 0 else -1); v = n.cross(u)*(1 if n.x > 0 else -1); return [h.A.uv('side', h.w+p.dot(u)/h.s, h.g-abs(p.dot(v))/h.s) for p in q]
        for u, v in zip(P, P[1:]):
            for i in range(4): j = (i+1) % 4; face([v[i], v[j], u[j], u[i]], (h.front, cheek, back or rear, cheek)[i])
        face(P[0], stone); face(P[-1][::-1], h.dark)
    # Piers and their buttresses, the spillway between them
    for l, r, s in ((80, 296, 1), (738, 944, -1)):
        loft([(306, l, r, 51, 265), (503, l, r, 51, 265), (884, l, r, -116, 265)]); loft([(884, l-6*(s > 0), r+6*(s < 0), -120, 266), (h.g, l-6*(s > 0), r+7*(s < 0), -124, 266)])
        q = lambda *v: v if s > 0 else (v[0], 1029-v[2], 1029-v[1], *v[3:])
        loft([q(306, 218, 290, 39, 60), q(503, 214, 289.5, 39, 60), q(884, 176, 288, -129, 60)], h.front); loft([q(884, 168, 295, -131, 60), q(h.g, 166.5, 295.5, -132.5, 60)], h.front)
        h.solid(l-1, r, 305, 44, 265); h.solid(l-1, r, 706, -55, 44)
    e, f = 296.3, 737.7; face([h.at(e, h.g, -120), h.at(f, h.g, -120), h.at(f, 671, 35), h.at(e, 671, 35)], h.front); face([h.at(e, 671, 35), h.at(f, 671, 35), h.at(f, 671, 265), h.at(e, 671, 265)], stone); face([h.at(f, h.g, 265), h.at(e, h.g, 265), h.at(e, 671, 265), h.at(f, 671, 265)], rear); face([h.at(e, h.g, 265), h.at(f, h.g, 265), h.at(f, h.g, -120), h.at(e, h.g, -120)], h.dark)
    for a, b in ((295, 318), (716, 739)): h.box(a, b, 408, 672, 30, 56, stone, h.front, None, rear)
    # Gate: plate, ribs, rails and clamps
    h.box(317, 717, 409, 672, 28, 45, steel, h.front, None, rear if h.far else steel)
    for y0, y1 in ((409, 417), (484, 497), (567, 580), (628, 640)): h.box(317, 717, y0, y1, 19, 29, bar, h.front)
    for x in (321, 355, 440, 516, 592, 677, 713): h.box(x-2.8, x+2.8, 416, 671, 22.5, 29, bar, h.front)
    for m in (0, 1):
        k = lambda x: 1033-x if m else x
        for x in (326.5, 346): h.box(*sorted((k(x-4.5), k(x+4.5))), 306.5, 636, 7, 19.5, bar, h.front)
        for y0, y1 in ((414, 435), (579, 609)): h.box(*sorted((k(319.5), k(354))), y0, y1, 3, 20, rust, h.front)
        h.pipe([(k(336.5), 306, 14), (k(336.5), 636, 14)], 2, 4, bar)
    for y0, y1 in ((409, 417), (485, 497), (568, 580), (629, 641)): h.box(317, 717, y0, y1, 45, 53, bar, None, None, rear)
    for x in (324.5, 344.5, 689.5, 709.5): h.box(x-4.5, x+4.5, 328, 636, 53, 64, bar, None, None, rear)
    for a, b in ((319.5, 354), (679, 713.5)):
        for y0, y1 in ((415, 437), (581, 610)): h.box(a, b, y0, y1, 53, 68, rust, None, None, rear)
    # Bridge: slab, red ledges, corbels
    def deck(l, r, y0, y1, d0, d1, edge):   # a slab whose tread plate is laid in three strips
        P = [[h.at(x, y, d) for x, d in ((l, d0), (r, d0), (r, d1), (l, d1))] for y in (y1, y0)]; face(P[0][::-1], stone)
        for i in range(4): j = (i+1) % 4; face([P[0][i], P[0][j], P[1][j], P[1][i]], (h.front, side, rear if h.far else edge, side)[i])
        for i in range(3): a, b = d0+(d1-d0)*i/3, d0+(d1-d0)*(i+1)/3; u, v = (711, 652) if i % 2 else (652, 711); h.quad([h.at(l, y0, a), h.at(r, y0, a), h.at(r, y0, b), h.at(l, y0, b)], 'top', [(968, v), (968+(r-l)*.82, v), (968+(r-l)*.82, u), (968, u)])
    deck(294, 739, 290.5, 306, -9, 271, slab); h.box(294, 739, 305.5, 328, 0, 262, stone, h.front, None, rear)
    for l, r in ((51, 295), (737, 973)): deck(l, r, 290, 307, -13, 273, red); h.solid(l, r, 290, -13, 272, 310)
    h.solid(290, 740, 290, -13, 272, 310)
    def corbel(x, w, k=1.0, t0=8): h.section(x-w/2, x+w/2, [(51, 307), (3, 307), (3, 314), (14, 324), (32, 331), (39, 356), (51, 364)], lambda q, n: h.front(q) if n.y < -.4 else red(q, n), side)
    for x in (96, 929): corbel(x, 20)
    for x in (96, 928): h.box(x-10, x+10, 307, 356, 264, 272, red, None, red, rear)
    for x, s in ((80, -1), (944, 1)):
        for d in (75, 240):
            p = [(0, 307), (17, 307), (15, 318), (6, 330), (3, 343), (0, 343)]; f, g = [[h.at(x+s*a, y, d+w) for a, y in p] for w in (-9, 9)]; face(f[::-s], stone); face(g[::s], stone); [face([f[i], f[i+1], g[i+1], g[i]][::s], stone) for i in range(1, 4)]
    for x, s in ((296, 1), (738, -1)): p = [(0, 327), (21, 327), (12, 340), (3, 362), (0, 362)]; f, g = [[h.at(x+s*a, y, w) for a, y in p] for w in (42, 60)]; face(f[::-s], h.front); face(g[::s], stone); [face([f[i], f[i+1], g[i+1], g[i]][::s], stone) for i in (1, 2)]
    for x in (130, 158, 187, 843, 870, 897): h.box(x-4, x+4, 306.5, 330, 38, 52, stone, h.front)
    # Gate houses: walls with door and windows set back, frieze, cornice and a sunk roof
    for l, r, win, door, o in ((80.5, 276, (107, 175), (202, 252), 0), (751, 943.5, (850, 918), (776, 826), 1)):
        F, B = 59, 262; h.pierced('front', F, l, r, 143, 290.5, [(*win, 161, 210, 5, h.front), (*door, 181, 290.5, 6, h.front)], h.front, wall); h.pierced('back', B, l, r, 143, 290.5, [((119, 235) if not o else (791, 905))+(162, 212, 5, room)], room if h.far else wall, wall)
        for look, x in (('right', r), ('left', l)): h.pierced(look, x, F, B, 143, 290.5, [(102, 223, 161, 210, 5, side)], side, wall)
        rows = [(143, 3), (135, 3), (134.9, 0), (104, 0), (103.9, 4), (97, 5), (96, 7), (86.5, 7)]; P = [[h.at(x, y, d) for x, d in ((l-e, F-e), (r+e, F-e), (r+e, B+e), (l-e, B+e))] for y, e in [(143, 0)]+rows]
        for (u, v) in zip(P, P[1:]):
            for i in range(4): j = (i+1) % 4; face([u[i], u[j], v[j], v[i]], (h.front, side, room, side)[i] if abs(u[0].z-v[0].z) > .02 else red)
        cap = over(l-7, r+7, F-7, B+7, (815, 617, 963, 736) if not o else (1343, 617, 1491, 735)); I = [[h.at(x, y, d) for x, d in ((l+8, F+9), (r-8, F+9), (r-8, B-9), (l+8, B-9))] for y in (86.5, 93)]
        for i in range(4): j = (i+1) % 4; face([P[-1][i], P[-1][j], I[0][j], I[0][i]], cap); face([I[0][i], I[0][j], I[1][j], I[1][i]], red)
        face(I[1], cap); h.solid(l-7, r+7, 86, 57, 261, 291); a, b = win; h.box(a-3, b+3, 209, 213, F-3, F+1, wall, h.front)
        light = lambda c, e, ax: lambda q, n: [h.A.uv('lamp', 25+max(-11, min(11, (p.x/h.s+h.cx-c) if abs(n.y) >= abs(n.x) else p.y/h.s-e)), h.g-p.z/h.s-158) for p in q]
        x, s = (r, 1) if not o else (l, -1); dx = (door[0]+door[1])/2
        for path, c, e in (([(x-s, 173, 95), (x+s*10, 164, 95), (x+s*19, 163, 95), (x+s*25, 170, 95), (x+s*25, 177, 95)], x+s*25, 95), ([(dx, 173, 60), (dx, 164, 48), (dx, 163, 39), (dx, 170, 31), (dx, 177, 31)], dx, 31)): h.pipe(path, 1.8, 4, rust); h.m.lathe(h.at(c, h.g, e), (0, 0, 1), [((h.g-y)*h.s, w*h.s) for y, w in ((187, .1), (187, 12.5), (183, 11.5), (178, 6), (174, 2))], 8, light(c, e, 0))
    # Railings along the bridge and round the houses
    def rail(path):
        for y, w in ((240, 1.9), (264, 1.4), (276, 1.2)): h.pipe([(x, y, d) for x, d in path], w, 3, gold)
        for (x, d), (u, e) in zip(path, path[1:]):
            m = max(1, round(math.dist((x, d), (u, e))/88))
            for i in range(m): t = i/m; h.rod((x+(u-x)*t, 291, d+(e-d)*t), (x+(u-x)*t, 239, d+(e-d)*t), 4.4, gold, 4)
        x, d = path[-1]; h.rod((x, 291, d), (x, 239, d), 4.4, gold, 4)
    rail([(60, 269), (60, -4), (965, -4), (965, 269), (60, 269)])
    # The winch: drum with cable between flanges, bearings on pedestals
    def turn(q, n): return [h.A.uv('front', h.cx+p.x/h.s, 226-min(1, max(-1, math.atan2(p.z/h.s-(h.g-224), abs(p.y/h.s-105)+.01)/1.4))*max(3, .92*math.hypot(p.z/h.s-(h.g-224), p.y/h.s-105))) for p in q]
    prof = [(428, .1), (428, 11), (453, 11), (453, 19), (472, 19), (472, 24), (481, 24), (481, 15), (565, 15), (565, 24), (575, 24), (575, 19), (597, 19), (597, 11), (627, 11), (627, .1)]; h.m.lathe(h.at(h.cx, 224, 105), (1, 0, 0), [((x-h.cx)*h.s, w*h.s) for x, w in prof], 8, lambda q, n: turn(q, n) if abs(n.x) < .7 else rust(q, n))
    for a, b in ((430, 452), (598, 624)): h.box(a, b, 234, 291, 92, 118, rust, h.front); h.box(a-4, b+4, 283, 291, 86, 124, rust, h.front)
    h.solid(296, 738, 409, 7, 50, 671); h.solid(295, 739, 671, 43, 265); return h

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
    """Group 3. Portal, turntable, engine house and a lattice jib, every bar on its own; the drum lies across as the front and the top picture show it."""
    def ready(rgb):
        raw = rgb.copy(); heal(rgb, (226, 519, 250, 590), -20, raw); heal(rgb, (248, 519, 273, 590), 23, raw); heal(rgb, (229, 434, 265, 494), -60, raw, None, 2)
        # Keep a full-detail repeat of the narrow diamond grating outside the machinery.
        plan = picture('buildings/port_crane_top.webp')
        mesh = tiles(plan, 337, 331, 365, 431, 112, 200)
        far = picture('buildings/port_crane_back.webp')
        # Only the narrow plaster strips between the two vents are clear of ladder and louvres.
        far[311:442, 225:268] = tiles(far, 212, 311, 225, 442, 43, 131)
        far[442:474, 144:349] = far[440:408:-1, 144:349]
        p = raw[312:363, 1307:1342]; p = np.concatenate([p, p[:, ::-1]]*4, 1); return dict(steel=(raw[247:259, 640:760], 1.3), plaster=(np.concatenate([p, p[::-1]]*2), .5), stone=(raw[938:965, 85:140], 1), hook=(raw[529:583, 231:268], 1), rope=(straight(raw, [(600, 208), (1100, 85)], 4), 1.6), coil=(raw[166:234, 1242:1306], 1.2), rearwall=(far[311:474, 144:349], 1.72), hood=(plan[146:218, 465:558], 1.8), grate=(mesh, 1.9))
    def roof(rgb):
        a = rgb[235:340, 373:403].copy(); a = np.concatenate([a, a[:, ::-1]], 1); a = np.concatenate([a, a[::-1]], 0); heal(rgb, (405, 234, 620, 436), 0, np.tile(a, (9, 18, 1))[:rgb.shape[0], :rgb.shape[1]])
    def behind(rgb):
        # Continue the cornice, balustrade and ties behind the real ladder.
        raw = rgb.copy()
        for t, b, dx in ((293, 311, 54), (442, 493, 46), (532, 579, 48), (687, 705, 48)):
            heal(rgb, (226, t, 266, b), dx, raw, soft=1)
    h = Works('PortCrane', 'port_crane', 'port_crane', 30, wall=1040, ready=ready, roof=roof, rear=behind, over=.58, behind=1.06)
    h.cx = 248; s, m = h.s, h.m
    gold, wall, stone, cable, coil = [h.grain(k) for k in ('steel', 'plaster', 'stone', 'rope', 'coil')]
    def rear(q, n):
        # Register the different cornice, vent and railing heights on the rear drawing.
        rows = (51, 282, 299, 307, 353, 421, 435, 473, 493, 532, 576, h.g)
        paint = (52, 294, 307, 313, 358, 410, 442, 480, 499, 535, 578, 973)
        return h.A.face('back', [(494-(p.x/s+h.cx), float(np.interp(h.g-p.z/s, rows, paint))) for p in q])
    def wall_back(q, n):
        if min(h.g-p.z/s for p in q) < 307.4: return rear(q, n)
        return h.A.face('rearwall', [(350-(p.x/s+h.cx), 2+160*(h.g-p.z/s-307.5)/165.5) for p in q])
    def elevation(q, n):
        if n.x >= 0: return h.side(q, n)
        # Register the left view at the jib tip, cab, window centres, drum and hood.
        cols = (468, 532, 608, 694, 785, 867, 938, 1015, 1065, 1122, 1168, 1223.5, 1279, 1337, 1406, 1462)
        paint = (1461, 1397, 1321, 1236, 1145, 1063, 993, 915, 866, 808, 753, 698, 643, 594, 524, 468)
        return h.A.face('left', [(float(np.interp(h.w+p.y/s, cols, paint)), h.g-p.z/s) for p in q])
    X, Y = V((1, 0, 0)), V((0, 1, 0))
    def cube(x0, x1, y0, y1, d0, d1, paint, front=None, side=None, back=None, no='u'):   # a box without its hidden faces: u under, t top, f front, b back, l left, r right
        a, b, c, d, e, f = x0, x1, y0, y1, d0, d1; F = dict(f=(((a, d, e), (b, d, e), (b, c, e), (a, c, e)), front), b=(((b, d, f), (a, d, f), (a, c, f), (b, c, f)), back), r=(((b, d, e), (b, d, f), (b, c, f), (b, c, e)), side), l=(((a, d, f), (a, d, e), (a, c, e), (a, c, f)), side), t=(((a, c, e), (b, c, e), (b, c, f), (a, c, f)), None), u=(((a, d, f), (b, d, f), (b, d, e), (a, d, e)), None))
        for k, (q, p) in F.items(): k in no or m.face([h.at(*e) for e in q], p or paint, True)
    def plate(q, paint):   # sheet iron, seen from both sides
        q = [h.at(*e) for e in q]; m.face(q, paint, True); k = (q[1]-q[0]).cross(q[3]-q[0]).normalized()*-.006; m.face([p+k for p in q[::-1]], paint, True)
    def look(q, n): return elevation(q, n) if abs(n.x) > .8 else h.front(q) if n.y < -.8 else gold(q, n)
    def side(q, n): return elevation(q, n) if abs(n.x) > .8 else gold(q, n)
    def skin(q, n): return elevation(q, n) if abs(n.x) > .6 else h.front(q) if n.y < -.4 else rear(q, n) if n.y > .4 else gold(q, n)
    def over(xs, us, ds, vs): return lambda q, n=None: [h.A.uv('top', float(np.interp(p.x/s+h.cx, xs, us)), float(np.interp(p.y/s, ds, vs))) for p in q]
    deck = over((139, 354), (369, 655), (68, 369), (437, 128)); lane = over((213, 228, 279, 294), (461, 479, 546, 564), (-572, -38, 100), (1494, 505, 376))
    def bar(a, b, w, t, paint, o=X, ends=False):
        a, b = h.at(*a), h.at(*b); v = o.cross((b-a).normalized()).normalized()*s*w/2; k = o*s*t/2; m.loft([[p-v-k, p+v-k, p+v+k, p-v+k] for p in (a, b)], paint, ends, flat=True)
    def rings(rows, paint, cap=None, foot=None):   # rows from the top: (y, left, right, front, back)
        R = [[h.at(x, y, d) for x, d in ((l, f), (r, f), (r, b), (l, b))] for y, l, r, f, b in rows]
        for a, b in zip(R, R[1:]): [m.face([b[i], b[(i+1) % 4], a[(i+1) % 4], a[i]], paint, True) for i in range(4)]
        if cap: m.face(R[0], cap, True)
        if foot: m.face(R[-1][::-1], foot, True)
    # the four legs on their stones, leaning inwards
    for x, t, w in ((114, 135, 1), (379, 361, 1)):
        for d, e in ((-2, 25), (318, 310)):
            c = lambda y: x+(t-x)*(885-y)/305 if y < 885 else x; k = lambda y: d+(e-d)*(885-y)/305 if y < 885 else d; z = lambda y: 19.7-4.2*(885-y)/305 if y < 885 else 0
            rows = [(y, c(y)-z(y)-o, c(y)+z(y)+o, k(y)-z(y)-o, k(y)+z(y)+o) for y, o in ((576, 0), (690, 0), (690.5, 3), (710, 3), (710.5, 0), (883, 0))]+[(y, x-q, x+q, d-q, d+q) for y, q in ((890, 22), (911, 31.5), (931, 31.5))]
            rings(rows, skin); rings([(931, x-39.5, x+39.5, d-41, d+41), (h.g, x-39.5, x+39.5, d-41, d+41)], skin, stone, stone)
    for x in (119, 375):
        for d in (11, 310): h.solid(x-27, x+27, 568, d-27, d+27)
    # The diagonal faces need the same scale across and along the worn steel strip.
    strap = h.swatch(1, 1, 119, 11, 'steel')
    # ties, crossed braces and their plates on the four sides of the portal
    for d, o, p in ((14, -1, look), (315, 1, lambda q, n: rear(q, n) if n.y > .8 else gold(q, n))):
        g = lambda q, n, p=p: p(q, n) if abs(n.y) > .8 else gold(q, n)
        bar((138, 696, d), (356, 696, d), 15, 8, g, Y, True); bar((148, 703, d), (350, 872, d), 8, 5, strap, Y); bar((350, 703, d), (148, 872, d), 8, 5, strap, Y)
        for a, b, u, v in ((230, 266, 768, 799), (147, 173, 692, 718), (322, 348, 692, 718), (137, 166, 855, 881), (330, 358, 855, 881)):
            if a == 230: cube(a, b, u, v, d-5, d+5, gold, h.front, None, rear, '')
            else: plate([(a, v, d+4.6*o), (b, v, d+4.6*o), (b, u, d+4.6*o), (a, u, d+4.6*o)][::-o], p)
    for x in (128, 367):
        bar((x, 696, 30), (x, 696, 311), 15, 8, side, X, True); bar((x, 702, 48), (x, 872, 284), 8, 5, strap); bar((x, 702, 284), (x, 872, 48), 8, 5, strap)
        for a, b, u, v in ((146, 186, 770, 801), (38, 66, 690, 714), (264, 292, 690, 714), (24, 59, 856, 880), (265, 295, 856, 880)):
            z = x+(4.6 if x > 200 else -4.6)
            if a == 146: cube(x-5, x+5, u, v, a, b, gold, None, elevation, None, '')
            else: plate([(z, v, a), (z, v, b), (z, u, b), (z, u, a)][::1 if x > 200 else -1], elevation)
    # the scalloped corners under the portal beam
    arch = [(575, 218), (590, 213), (593, 201), (608, 193), (611, 184), (630, 172), (650, 152)]
    for d in (8, 326):
        for turn in (0, 1):
            p = [(150, 575)]+[(150, 650)]+[(x, y) for y, x in arch[::-1]]; p = [(496-x, y) for x, y in p] if turn else p; p = p[:1]+p[2:]
            h.push(p, d, d+9, 'front' if d == 8 else True, top=gold, sides=gold, under=gold)
    for x in (120, 367):
        for turn in (0, 1):
            p = [(1085, 575), (1085, 644), (1099, 632), (1104, 612), (1123, 604), (1127, 593), (1148, 587), (1160, 575)]; p = [((2415-c if turn else c)-1040, y) for c, y in p]
            h.section(x, x+9, p, gold, elevation)
    rings([(532, 124, 371, 15, 316), (540, 117, 377, 9, 323), (566, 118, 376, 11, 321), (567, 114, 380, 4, 326), (576, 114, 380, 4, 326)], skin, wall, wall); h.solid(115, 381, 530, 5, 327, 574)
    # turntable
    def turn(q, n): return [h.A.uv('side', 1206+93*max(-1, min(1, math.atan2(p.x/s, abs(p.y/s-166)+.01)/1.5708)), h.g-p.z/s) for p in q]
    m.lathe(h.at(248, 532.4, 166), (0, 0, 1), [(a*s, b*s) for a, b in ((0, 88), (9, 88), (9.5, 97), (22, 97), (22.5, 92), (39.2, 92))], 12, turn, False)
    # Lay the steel grating in panels around the house. Keep one texel scale along both axes.
    def grating(q, n):
        return [h.A.uv('grate', 2+(p.x/s+h.cx-x0)*.98, 2+(p.y/s-d0)*.98) for p in q]
    for x0, x1, d0, d1 in ((106, 147, -38, 115), (106, 147, 115, 268), (106, 147, 268, 421),
                           (348, 389, -38, 115), (348, 389, 115, 268), (348, 389, 268, 421),
                           (147, 248, -38, 82), (248, 348, -38, 82), (147, 229, 365, 421), (229, 267, 365, 388), (267, 348, 365, 421)):
        m.face([h.at(x, 473, d) for x, d in ((x0, d0), (x1, d0), (x1, d1), (x0, d1))], grating, True)
    # platform, lattice parapet and its balls
    # Recess the fascia at the rail opening so the continuous ladder clears the walk.
    def platform(y, l, r, f, b):
        outline = ((l, f), (r, f), (r, b), (267, b), (267, 388), (229, 388), (229, b), (l, b))
        return [h.at(x, y, d) for x, d in outline]
    decks = [platform(*row) for row in ((473, 106, 389, -38, 421), (485, 106, 389, -38, 421),
                                       (485.5, 110, 385, -33, 414), (493, 110, 385, -33, 414))]
    for a, b in zip(decks, decks[1:]):
        for i in range(8):
            j = (i+1) % 8
            m.face([b[i], b[j], a[j], a[i]], gold if 3 <= i <= 5 else skin, True)
    m.face(decks[-1][::-1], h.dark, True)
    R = [[h.at(x, y, d) for x, d in ((l, f), (r, f), (r, b), (l, b))] for y, l, r, f, b in ((473, 107, 388, -37, 420), (435, 107, 388, -37, 420), (435, 115, 380, -29, 412), (473, 115, 380, -29, 412))]
    for a, b in zip(R, R[1:]):
        for i in (0, 1, 3):
            j = (i+1) % 4
            m.face([a[i], a[j], b[j], b[i]], skin, True)
        for j, x in ((2, 267), (3, 229)):
            u, v = a[j].copy(), b[j].copy()
            u.x = v.x = (x-h.cx)*s
            m.face([a[j], u, v, b[j]][::1 if j == 2 else -1], skin, True)
    for x, turn in ((229, 1), (267, -1)):
        m.face([h.at(x, y, d) for y, d in ((473, 412), (473, 420), (435, 420), (435, 412))][::turn], gold, True)
    for x, d in [(x, d) for d in (-33, 416) for x in (111, 209, 291, 384)]+[(x, d) for x in (111, 384) for d in (67, 296)]:
        R = [[h.at(x+u*math.cos(t), y, d+u*math.sin(t)) for t in (2*math.pi*(i+.25)/5 for i in range(5))] for y, u in ((436, 3), (428.5, 5.6))]; p = h.front if d < 0 else elevation if d in (67, 296) else gold
        for i in range(5): e = (i+1) % 5; m.face([R[0][i], R[0][e], R[1][e], R[1][i]], p); m.face([R[1][i], R[1][e], h.at(x, 421.5, d)], p)
    h.solid(106, 389, 279, -38, 420, 491)
    # engine house with two glazed bays, raised window arches and sills
    def cabin(q, n):
        if n.y < -.5: return wall(q, n)
        if n.y > .5: return wall_back(q, n)
        # The bottom course is hidden in the drawing by the freestanding parapet.
        if min(h.g-p.z/s for p in q) > 428:
            return h.A.face('rearwall', [(4+(p.y/s-82)*.69, 6+(h.g-p.z/s-429)*.8) for p in q])
        return elevation(q, n)
    rings([(299, 145, 350, 78, 367), (307, 145, 350, 78, 367), (307.5, 147, 348, 82, 365),
           (429, 147, 348, 82, 365), (473, 147, 348, 82, 365)], cabin)
    rings([(282, 139, 354, 68, 369), (299, 139, 354, 68, 369)], skin, deck, h.dark)
    for a, b, u, v in ((147, 208, 163, 200), (293, 348, 298, 334)):
        h.pierced('front', 26, a, b, 341, 473, [(u, v, 353, 421, 4, h.front)], h.front, gold); o = a if a < 200 else b; i = b if a < 200 else a; z = 1 if a < 200 else -1
        for x, p, w in ((o, elevation, -z), (i, wall, z)):
            q = [h.at(x, 473, 26), h.at(x, 473, 82), h.at(x, 308, 82), h.at(x, 341, 26)]; m.face(q if w > 0 else q[::-1], p, True)
        m.face([h.at(a, 341, 26), h.at(b, 341, 26), h.at(b, 308, 82), h.at(a, 308, 82)], h.front, True); cube(a-1, b+1, 340.6, 346, 22, 25.6, gold, h.front, None, None, 'b')
    for x, o in ((348, 1), (147, -1)):
        for c in (1168, 1223.5, 1279):
            e = [(-23, 418), (23, 418), (23, 349), (13, 330), (0, 321), (-13, 330), (-23, 349)]; e = [(c+u-1040, y) for u, y in e][::o]; m.face([h.at(x+3*o, y, d) for d, y in e], elevation, True)
            for a, b in zip(e, e[1:]+e[:1]): m.face([h.at(x, a[1], a[0]), h.at(x, b[1], b[0]), h.at(x+3*o, b[1], b[0]), h.at(x+3*o, a[1], a[0])], gold, True)
            cube(min(x, x+6*o), max(x, x+6*o), 415, 421, c-1065, c-1015, gold, None, elevation, None, 'l' if o > 0 else 'r')
        cube(min(x, x+3*o), max(x, x+3*o), 322, 373, 312, 347, gold, None, elevation, None, 'l' if o > 0 else 'r')
    # things on the roof: motor, drum in its frame, engine hood, rails
    for x0, x1 in ((186, 214), (293, 321)):
        m.lathe(h.at(x0, 215, 135), X, [(0, 26*s), ((x1-x0)*s, 26*s)], 10, side, True); cube(x0+3, x1-3, 228, 282.4, 107, 163, gold, None, elevation)
    m.lathe(h.at(226, 199, 233), X, [(0, 37*s), (55*s, 37*s)], 14, lambda q, n: elevation(q, n) if abs(n.x) > .8 else [h.A.uv('coil', 2+60*(p.x/s+h.cx-226)/55, 2+64*(.5+.5*max(-1, min(1, (p.y/s-233)/37)))) for p in q], True)
    for x in (222, 285): cube(x-4, x+4, 156, 282.4, 193, 201, side, None, elevation); cube(x-4, x+4, 147, 282.4, 272, 282, side, None, elevation); cube(x-4, x+4, 238, 282.4, 201, 272, gold, None, elevation)
    def hood_paint(q, n):
        if n.z < -.98: return h.swatch(1, 1, 92, 71, 'hood')(q, n)
        if n.z > .98: return h.A.face('hood', [(1+(p.x/s+h.cx-206)*.95, 1+(354-p.y/s)*1.52) for p in q])
        if abs(n.y) > .98: return h.A.face('hood', [(1+(p.x/s+h.cx-206)*.95, 1+(h.g-p.z/s-203)*.86) for p in q])
        return gold(q, n)
    hood = [(297, 283), (297, 203), (301, 193), (309, 189), (354, 189), (362, 193), (366, 203), (366, 283)]
    h.section(206, 301, hood, hood_paint, elevation)
    for x in (143, 350):
        for y in (240, 260): h.rod((x, y, 74), (x, y, 299), 3, gold, 3)
        for d in (74, 113, 157, 202, 246, 299): h.rod((x, 282.4, d), (x, 239, d), 3.2, gold, 3)
        o = 195.5 if x < 200 else 310.5
        for y in (252, 271):
            h.pipe([(x, y, 74), (o, y, 74), (o, y, 91)], 1.5, 3, gold)
    # mast, slanting legs, pulleys
    for x, o in ((220.5, -1), (285.5, 1)):
        bar((x, 92, 178), (x, 282.4, 178), 21, 14, look, X, True); cube(x-9, x+9, 183, 222, 165, 191, gold, h.front, elevation, None, ''); bar((x, 230, -14), (x, 86, 166), 19, 14, look, X, True); cube(x-8, x+8, 217, 244, -35, 2, gold, h.front, elevation, None, ''); bar((x, 217, 1), (x, 246, 96), 8, 6, side); bar((x, 160, 96), (x, 282.4, 96), 10, 9, side)
        y = x+o*25; cube(y-4.5, y+4.5, 209, 282.4, 91, 101, gold, h.front, elevation); m.lathe(h.at(x+(-15 if o < 0 else 8), 79.5, 174), X, [(0, 30*s), (7*s, 30*s)], 10, side, True); h.rod((x+o*11, 95, 178), (y, 212, 100), 3, cable, 3)
        h.box(x-8, x+8, 63, 112, 161, 187, gold, h.front, elevation)
    m.lathe(h.at(226, 94, 174), X, [(0, 17*s), (54*s, 17*s)], 8, lambda q, n: [h.A.uv('coil', 2+60*(p.x/s+h.cx-226)/54, 2+64*(.5+.5*max(-1, min(1, (p.y/s-174)/17)))) for p in q])
    for y, w, d in ((65.5, 5, 174), (116, 6, 128), (140, 18, 96), (165, 24, 65)): bar((227, y, d), (279, y, d), w, 6, look, Y)
    h.box(228, 279, 232, 262, -33, -22, gold, h.front)
    # the jib: two girders, bar for bar, tied and braced on top
    for x in (220.5, 285.5):
        for path in ([(498, 262, 13), (590, 258, 15), (880, 251.5, 15), (1097, 250, 15), (1132, 279, 15)], [(526, 305, 13), (672, 320, 13), (866, 337, 15), (1012, 350, 16), (1070, 378, 24), (1124, 398, 24)]):
            R = [[h.at(x+a, y+b*w/2, c-1040) for a, b in ((-7.5, 1), (7.5, 1), (7.5, -1), (-7.5, -1))] for c, y, w in path]
            m.face(R[0], gold, True); m.face(R[-1][::-1], gold, True)
            for a, b in zip(R, R[1:]): [m.face([b[i], b[(i+1) % 4], a[(i+1) % 4], a[i]], lambda q, n: elevation(q, n) if abs(n.x) > .8 else lane(q) if n.z > .7 else h.front(q) if n.y < -.4 else gold(q, n), True) for i in range(4)]
        bar((x, 356, -36), (x, 404, 30), 14, 10, side, X, True)
        for c, a, b in ((608, 264, 310), (694, 262, 314), (785, 260, 325), (867, 258, 331), (938, 257, 336), (1015, 256, 342)): bar((x, a, c-1040), (x, b, c-1040), 13, 7, side)
        for a, b, c, e in ((556, 304, 598, 264), (620, 264, 680, 312), (708, 312, 768, 264), (800, 264, 853, 326), (878, 326, 924, 262), (950, 262, 1002, 342), (1028, 342, 1084, 258)): bar((x, b, a-1040), (x, e, c-1040), 11, 6, side)
        for a, b, u, v in ((589, 629, 250, 269), (763, 809, 246, 271), (918, 956, 246, 267), (672, 716, 306, 330), (847, 884, 316, 344), (994, 1035, 330, 358)):
            z, o = (x+8, 1) if x > 250 else (x-8, -1); plate([(z, v, a-1040), (z, v, b-1040), (z, u, b-1040), (z, u, a-1040)][::o], elevation)
    # Flat straps span the actual sloping chords on both faces of the jib.
    stations = (-507, -432, -346, -255, -173, -102, -25)
    for heights in ((260, 258, 256, 254, 252, 251, 251), (306, 314, 322, 330, 337, 343, 350)):
        for d, y in zip(stations[1:], heights[1:]):
            bar((227, y, d), (279, y, d), 10, 5, gold, V((0, 0, 1)))
        for a, b, u, v in zip(stations, stations[1:], heights, heights[1:]):
            for x0, x1 in ((226, 280), (280, 226)):
                w = 3.5/math.hypot(b-a, x1-x0)
                dx, dd = (b-a)*w, (x0-x1)*w
                lift = -.4 if x0 < x1 else .4
                plate([(x+o*dx, y+lift+o*dd*(v-u)/(b-a), d+o*dd)
                       for x, y, d, o in ((x0, u, a, 1), (x1, v, b, 1), (x1, v, b, -1), (x0, u, a, -1))], gold)
    # The tip block is wider than the pulley in the plan. Fit its riveted cheeks separately.
    def tip(q, n):
        if abs(n.x) > .8: return elevation(q, n)
        return h.A.face('front', [(p.x/s+h.cx, 234+24*(302-(h.g-p.z/s))/42) for p in q])
    rings([(260, 222, 284, -572, -502), (302, 222, 284, -572, -502)], tip,
          over((222, 284), (469, 553), (-572, -502), (1440, 1352)), gold)
    for x in (232, 266): h.section(x-3, x+3, [(-524, 262), (-524, 232), (-518, 222), (-500, 222), (-493, 232), (-493, 262)], gold, elevation)
    m.lathe(h.at(238, 238, -509), X, [(0, 29*s), (22*s, 29*s)], 10, lambda q, n: elevation(q, n) if abs(n.x) > .8 else coil(q, n), True); m.lathe(h.at(238, 301, -536), X, [(0, 21*s), (22*s, 21*s)], 8, side, True)
    # ropes, hook block and hook
    for x, a, b, c, e in ((241, 545, 218, 1210, 80), (251, 551, 227, 1201, 87), (259, 557, 242, 1199, 97), (254, 553, 250, 1209, 106)): h.rod((x, b, a-1040), (x, e, c-1040), 3.6, cable, 3)
    for x, a, b in ((244, 1229, 1262), (262, 1227, 1259)): h.rod((x, 95, a-1040), (x, 171, b-1040), 3.6, cable, 3)
    for x, c in ((238, 488), (248, 496), (248, 511), (258, 521)): h.rod((x, 301, c-1040), (x, 474, c-1040), 3.2, cable, 3)
    block = [(482, 484), (492, 463), (518, 463), (530, 482), (520, 521), (490, 521)]; e = [(c-1040, y) for c, y in block]; m.face([h.at(267, y, d) for d, y in e[::-1]], elevation, True); m.face([h.at(231, y, d) for d, y in e], elevation, True)
    for i, (a, b) in enumerate(zip(e, e[1:]+e[:1])): m.face([h.at(231, a[1], a[0]), h.at(231, b[1], b[0]), h.at(267, b[1], b[0]), h.at(267, a[1], a[0])][::-1], (lambda q, n: [h.A.uv('hook', p.x/s+h.cx-231, min(54, max(0, 54-(521-(h.g-p.z/s))*54/58))) for p in q]) if i in (0, 2, 3, 5) else gold, True)
    h.pipe([(248, y, c-1040) for c, y in ((505, 519), (505, 532), (518, 543), (523, 557), (514, 570), (499, 571), (490, 559), (494, 547))], [4, 5, 5, 6, 6.5, 6, 5, 2], 4, elevation, True)
    # The rotating house carries its own ladder. The fixed ladder runs beside the rear portal.
    for x in (234, 262):
        h.pipe([(x, 282, 368), (x, 251, 368), (x, 251, 399), (x, 481, 399)], 2.8, 4, gold, True)
        for y, d in ((280, 366), (336, 365), (404, 365), (481, 388)):
            h.rod((x, y, d), (x, y, 399), 4, gold, 3)
        h.pipe([(x, 492, 345), (x, h.g, 345)], 2.8, 4, gold, True)
        for y, d in ((569, 326), (696, 319), (783, 320)):
            h.rod((x, y, d), (x, y, 345), 4, gold, 3)
    for d, start, end, count in ((399, 252, 463, 11), (345, 504, h.g-12, 21)):
        for y in np.linspace(start, end, count):
            h.rod((234, y, d), (262, y, d), 4.5, gold, 3)
    for y, support, depth in ((597, 574, 325), (755, 783, 319)):
        # Leave the rung bay clear between the two side strips of each landing.
        for x, sign in ((234, -1), (262, 1)):
            h.box(*sorted((x, x+sign*6)), y-4, y+4, 325, 351, gold)
            h.rod((x, support, depth), (x, y, 337), 5, gold, 3)
            u = x+sign*4
            h.pipe([(u, y-3, 327), (u, y-43, 327), (u, y-43, 378), (u, y-3, 378)], 2.4, 3, gold)
            h.rod((u, y-23, 327), (u, y-23, 378), 3, gold, 3)
        h.box(228, 268, y-4, y+4, 351, 380, gold)
        h.rod((230, y-43, 378), (266, y-43, 378), 3, gold, 3)
        h.solid(340, 376, y-4, 318, 380, y+4)
    return h

def cargo_ship():
    """Group 3. Hull from its water lines, a rim round the deck, containers, two deck cranes and the bridge with all its masts, pipes and rails."""
    def tiled(rgb, l, t, r, b): p = rgb[t:b, l:r].copy(); p = np.concatenate([p, p[:, ::-1]], 1); p = np.concatenate([p, p[::-1]], 0); return np.tile(p, (rgb.shape[0]//p.shape[0]+1, rgb.shape[1]//p.shape[1]+1, 1))[:rgb.shape[0], :rgb.shape[1]]
    def ready(rgb):
        raw = rgb.copy(); white = tiled(raw, 1216, 552, 1262, 576); W = np.concatenate([raw[552:576, 1216:1262], raw[575:551:-1, 1216:1262]]*2); W = np.concatenate([W, W[:, ::-1]]*3, 1)
        heal(rgb, (134, 473, 187, 552), 0, white, None, 2); heal(rgb, (1250, 463, 1297, 478), 0, white, None, 1); heal(rgb, (1382, 536, 1404, 604), 0, white, None, 1); heal(rgb, (398, 612, 438, 670), 42, raw, None, 2); heal(rgb, (78, 610, 111, 664), 34, raw, None, 2); heal(rgb, (212, 610, 246, 664), -34, raw, None, 2)
        plate = tiled(picture('buildings/cargo_ship_top.webp'), 464, 727, 560, 784)[:228, :384]
        return dict(deck=(plate, .7), gold=(raw[455:466, 640:705], 1.3), white=(W, .8), pipe=(raw[412:455, 1323:1333].transpose(1, 0, 2), 1.3), post=(raw[450:505, 719:736].transpose(1, 0, 2), 1), red=(raw[696:740, 546:640], .8), rust=(raw[634:654, 413:421].transpose(1, 0, 2), 1.5))
    def roof(rgb):
        deck, white = tiled(rgb, 464, 727, 560, 784), tiled(rgb, 431, 236, 447, 320)
        for b in ((468, 72, 556, 172), (376, 120, 417, 240), (412, 120, 444, 194), (580, 120, 612, 194), (606, 120, 648, 240), (371, 318, 402, 362), (620, 318, 652, 362), (456, 366, 568, 1114), (369, 368, 463, 410), (561, 368, 654, 410), (369, 1090, 463, 1114), (561, 1090, 654, 1114), (388, 1132, 424, 1182), (598, 1132, 634, 1182), (408, 1178, 494, 1250), (530, 1178, 614, 1250), (490, 1236, 532, 1300), (455, 1312, 495, 1360), (527, 1312, 568, 1360)): heal(rgb, b, 0, deck, None, 2)
        heal(rgb, (426, 205, 596, 350), 0, white, None, 2)
    h = Works('CargoShip', 'cargo_ship', 'cargo_ship', 80*479/1169, wall=336, ready=ready, roof=roof); h.cx = 160; s, m = h.s, h.m; gold, white, pipe, post, red, rust = [h.grain(k) for k in ('gold', 'white', 'pipe', 'post', 'red', 'rust')]
    X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))
    def top(q, n=None, by=0): return [h.A.uv('top', 512+min(155, max(-155, (p.x/s+h.cx-160)*1.245)), min(1490, max(44, 1494-p.y/s*1.245+by))) for p in q]
    low = h.grain('deck')
    def cube(x0, x1, y0, y1, d0, d1, paint, front=None, side=None, over=None, back=None, no='u'):   # a box without its hidden faces: u under, t top, f front, b back, l left, r right
        a, b, c, d, e, f = x0, x1, y0, y1, d0, d1; F = dict(f=(((a, d, e), (b, d, e), (b, c, e), (a, c, e)), front), b=(((b, d, f), (a, d, f), (a, c, f), (b, c, f)), back), r=(((b, d, e), (b, d, f), (b, c, f), (b, c, e)), side), l=(((a, d, f), (a, d, e), (a, c, e), (a, c, f)), side), t=(((a, c, e), (b, c, e), (b, c, f), (a, c, f)), over), u=(((a, d, f), (b, d, f), (b, d, e), (a, d, e)), h.dark))
        for k, (q, p) in F.items(): k in no or m.face([h.at(*e) for e in q], p or paint, True)
    def bar(a, b, w, t, paint, o=X, ends=False):
        a, b = h.at(*a), h.at(*b); v = o.cross((b-a).normalized()).normalized()*s*w/2; k = o*s*t/2; m.loft([[p-v-k, p+v-k, p+v+k, p-v+k] for p in (a, b)], paint, ends, flat=True)
    def spin(x, y, d, rows, n, paint, caps=True, axis=Z): m.lathe(h.at(x, y, d), axis, [(a*s, b*s) for a, b in rows], n, paint, caps)
    # hull: stations along the rim, four water lines each
    line = lambda d: float(np.interp(d, (0, 81, 166, 186, 874, 891), (577, 588, 597.5, 617.5, 617.5, 601.5))); half = lambda d: float(np.interp(d, (0, 40, 87, 130, 181, 240, 1138, 1160, 1168), (1.5, 40, 76, 101, 119, 126, 126, 115, 98)))
    grid = []
    for d in (0, 40, 87, 130, 166, 186, 240, 874, 891, 1100, 1138, 1160, 1168):
        g = min(1, .62+.38*d/240); u = min(1, d/240); w = half(d); a = max(0, (d-1100)/68); grid.append([(w, line(d), d), (w*g*.965, 640, max(d, 27*(1-u)+d*u) if d < 240 else d), (w*g*.905, 672, 44*(1-u)+d*u-4*a), (w*g*.86, 715, 37*(1-u)+d*u-43*a), (max(1, w*g*(.68-.3*a)), 749.5, 60*(1-u)+d*u-46*a)])
    def skin(q, n): return h.side(q, n) if abs(n.x) > .3 else stern(q) if n.y > .3 else red(q, n)
    def stern(q): return h.back(q) if h.far else [h.A.uv('side', 1240+(p.x/s+126)*.9, h.g-p.z/s) for p in q]
    def bow(q, n): return [h.A.uv('front', h.cx+p.x/s, float(np.interp(h.g-p.z/s, (600, 674, 750), (600, 668, 746)))) for p in q] if -n.y > abs(n.x)*.75 else h.side(q, n)
    P = lambda e, k: h.at(160+k*e[0], e[1], e[2])
    for a, b in zip(grid, grid[1:]):
        for i in range(4): m.face([P(a[i+1], 1), P(b[i+1], 1), P(b[i], 1), P(a[i], 1)], bow if a[0][2] < 87 else h.side); m.face([P(b[i+1], -1), P(a[i+1], -1), P(a[i], -1), P(b[i], -1)], bow if a[0][2] < 87 else lambda q, n: h.side(q, V((-1, 0, 0))))
        m.face([P(a[4], -1), P(b[4], -1), P(b[4], 1), P(a[4], 1)], red, True)
    e = grid[-1]; [m.face([P(e[i+1], 1), P(e[i+1], -1), P(e[i], -1), P(e[i], 1)], lambda q, n: stern(q), True) for i in range(4)]
    e = grid[0]; [m.face([P(e[i+1], -1), P(e[i+1], 1), P(e[i], 1), P(e[i], -1)], h.side, True) for i in range(4)]
    # deck inside a raised rim
    inner = [(max(.5, w[0][0]-10), w[0][1]+4, min(1158, max(w[0][2], 12)), w[0]) for w in grid]
    for (a, y, d, o), (b, z, e, u) in zip(inner, inner[1:]):
        for l, r, w in ((-1, -.4, 64), (-.4, .4, 0), (.4, 1, -64)) if 186 <= d < 874 else ((-1, 1, 0),):   # under the containers the picture shows no deck, so its middle lane is laid there
            m.face([h.at(160+l*a, y, d), h.at(160+r*a, y, d), h.at(160+r*b, z, e), h.at(160+l*b, z, e)], lambda q, n, w=w: top([p+X*w*1.35*s for p in q]), True)
        for k in (1, -1):
            for q in ([h.at(160+k*o[0], o[1], o[2]), h.at(160+k*u[0], u[1], u[2]), h.at(160+k*b, z-4, e), h.at(160+k*a, y-4, d)], [h.at(160+k*a, y-4, d), h.at(160+k*b, z-4, e), h.at(160+k*b, z, e), h.at(160+k*a, y, d)]): m.face(q[::k], top if abs((q[1]-q[0]).cross(q[2]-q[0]).normalized().z) > .5 else h.side, True)
    a, y, d, o = inner[-1]; m.face([h.at(160-o[0], y-4, 1168), h.at(160-a, y-4, d), h.at(160+a, y-4, d), h.at(160+o[0], y-4, 1168)], top, True); m.face([h.at(160-a, y-4, d), h.at(160+a, y-4, d), h.at(160+a, y, d), h.at(160-a, y, d)][::-1], top, True)
    h.wedge([(160+k*half(d), y, d) for d in (0, 87, 181) for k in (1, -1) for y in (611, 700)]); h.solid(41, 279, 611, 181, 1119); h.solid(60, 260, 611, 1119, 1168)
    # anchors in their hawse rings, bollards and winches on the foredeck
    for k in (1, -1):
        c = h.at(160+k*66, 634, 86); o = V((k*.8, -.6, 0)); m.lathe(c-o*s*3, o, [(0, 14*s), (6*s, 13*s)], 8, rust, True); c = c+o*s*5; w = V((.6, .8*k, 0))*k
        for a, b, t in (((0, 6), (0, -28), 5), ((-15, -19), (0, -29), 5), ((0, -29), (15, -19), 5)):
            p, q = [c+(w*u+Z*v)*s for u, v in (a, b)]; m.tube([p, q], t*s/2*1.3, 4, rust, True)
    for x, y, d, r, t in ((74, 594, 132, 6.5, 30), (246, 594, 132, 6.5, 30), (128, 588, 64, 6, 24), (192, 588, 64, 6, 24), (160, 597, 116, 6, 28), (54, 619, 860, 4.5, 40), (266, 619, 860, 4.5, 40)):
        y = line(d)+4; spin(x, y, d, [(0, r), (t-5, r), (t-5, r+2.5), (t, r+2)], 5, post)
    for x in (112, 208):
        y = line(158)+4
        for u in (-20, 20): cube(x+u-2, x+u+2, y-24, y, 146, 170, post)
        spin(x-24, y-13, 158, [(0, 8), (48, 8)], 6, lambda q, n: [h.A.uv('top', 438+30*min(1, max(0, (p.x/s+160-x+18)/36)), 1195+34*(.5+.5*max(-1, min(1, (p.z/s-(h.g-y+13))/9)))) for p in q], True, X)
    # containers: seven a side, coloured as in the pictures
    tint = dict(t=(522, 609), r=(624, 703), y=(770, 848), t2=(865, 934), r2=(948, 1020), t3=(1086, 1134), y3=(1140, 1187)); lid = dict(t=(1000, 1086), r=(894, 987), y=(790, 880), t2=(690, 778), r2=(587, 676), t3=(486, 574), y3=(790, 880))
    for x0, row in ((203, 't r y t2 r2 t3 y3'), (51, 't r t2 y r2 t3 y3')):
        for (a, b, y), k in zip(((517, 613, 552), (619, 707, 560), (765, 852, 552), (860, 938, 560), (943, 1024, 552), (1082, 1136, 552.5), (1137, 1190, 552.5)), row.split()):
            u, v = tint[k]; e, f = lid[k]; wall = lambda q, n, u=u, v=v, a=a, b=b, y=y: [h.A.uv('side', u+(v-u)*min(1, max(0, (p.y/s-a+336)/(b-a))), y+3+(593-y)*min(1, max(0, (h.g-p.z/s-y)/(621.5-y)))) for p in q]
            end = lambda q, n, u=u, v=v, x0=x0, y=y: [h.A.uv('side', u+(v-u)*(p.x/s+160-x0)/65, y+3+(593-y)*(h.g-p.z/s-y)/(621.5-y)) for p in q]; hat = lambda q, n, e=e, f=f, a=a, b=b, x0=x0: [h.A.uv('top', 378+77*(p.x/s+160-x0)/65, f-(f-e)*(p.y/s-a+336)/(b-a)) for p in q]
            if k in ('y', 't2') and x0 == 51: hat = lambda q, n, k=k, a=a, b=b, x0=x0: [h.A.uv('top', 378+77*(p.x/s+160-x0)/65, (880-90*(p.y/s-a+336)/(b-a)) if k == 'y' else (778-88*(p.y/s-a+336)/(b-a))) for p in q]
            cube(x0, x0+65, y, 621.5, a-336, b-336, wall, end, wall, hat, end, '' if a == 517 else 'u')
        for a, b in ((181, 371), (429, 688), (746, 854)): h.solid(x0, x0+65, 556, a, b, 618)
    # deck cranes
    for d in (392, 714):
        C = d+336; col = lambda q, n: [h.A.uv('side', C+(p.y/s-d if abs(n.x) > .5 else p.x/s), min(590, h.g-p.z/s)) for p in q]
        spin(160, 621.5, d, [(0, 14.5), (91, 14.5), (91.5, 21), (100, 21), (105, 16), (189, 12)], 8, col); spin(152, 426, d+2, [(0, 8), (16, 8)], 8, lambda q, n: h.side(q, n) if abs(n.x) > .8 else gold(q, n), True, X); h.solid(146, 174, 430, d-14, d+14, 618)
        R = [[h.at(160+a*w, y, d-e) for a, y in ((-1, t), (1, t), (1, z), (-1, z))] for e, w, t, z in ((213, 4, 453, 464), (12, 9, 451.5, 473.5))]; m.loft(R, lambda q, n: h.side(q, n) if abs(n.x) > .7 else [h.A.uv('top', 512+(p.x/s)*1.2, 1040-190*min(1, max(0, (p.y/s-d+213)/200))) for p in q] if n.z > .7 else gold(q, n), True, flat=True)
        bar((160, 471, d-60), (160, 512, d-12), 7, 7, gold); h.rod((160, 424, d-2), (160, 453, d-190), 2, pipe, 3); spin(155, 468, d-207, [(0, 6), (10, 6)], 6, gold, True, X)
        for u in (-210, -203): h.rod((160, 468, d+u), (160, 510, d+u), 1.8, pipe, 3)
        spin(156, 514, d-206.5, [(0, 7), (8, 7)], 6, lambda q, n: h.side(q, n) if abs(n.x) > .8 else pipe(q, n), True, X); h.pipe([(160, 519, d-206), (160, 527, d-205), (160, 533, d-202), (160, 536, d-207), (160, 531, d-212)], [1.6, 2, 2.4, 2.2, 1], 4, pipe, True)
    # deck house
    face = lambda q, n: [h.A.uv('front', min(252, max(67, h.cx+p.x/s)), h.g-p.z/s) for p in q]
    cube(65, 254, 482, 548, 871, 1045, white, face, lambda q, n: h.side(q, n), low, None, 'u'); cube(65, 254, 548, 621.5, 871, 1045, white, None, None, None, None, 't')
    for x, o in ((254, 1), (65, -1)): m.face([h.at(x+.3*o, 580, 873), h.at(x+.3*o, 580, 1043), h.at(x+.3*o, 547.5, 1043), h.at(x+.3*o, 547.5, 873)][::o], h.side, True)
    cube(65, 254, 538, 580, 1045, 1119, white, None, lambda q, n: h.side(q, n), None, None, 'fu'); cube(65, 254, 580, 605.5, 1045, 1119, white, None, None, None, None, 'ftu'); cube(58, 261, 532, 539, 1043, 1128, white, None, lambda q, n: h.side(q, n), low, None, ''); cube(56, 263, 476, 483, 912, 1050, white, None, lambda q, n: h.side(q, n), low, None, '')
    cube(44, 276, 465, 473, 854, 892, white, lambda q, n: h.front(q), lambda q, n: h.side(q, n), low, None, '')
    for x, y, k in ((66, 45, 1), (253, 275, 1)):
        for d in (872, 890): m.face([h.at(x, 473, d), h.at(y, 473, d), h.at(x, 489, d)][::1 if y < x else -1][::-1], white, True); m.face([h.at(x, 473, d+.3), h.at(y, 473, d+.3), h.at(x, 489, d+.3)][::1 if y < x else -1], white, True)
    B = [[h.at(x, y, d) for x, d in ((l, f), (r, f), (r, 959), (l, 959))] for y, l, r, f in ((431, 99, 221, 855.5), (483, 102, 219, 865.5))]
    for i in range(4): j = (i+1) % 4; m.face([B[1][i], B[1][j], B[0][j], B[0][i]], (lambda q, n: [h.A.uv('front', h.cx+p.x/s, min(463, h.g-p.z/s)) for p in q], lambda q, n: h.side(q, n), white, lambda q, n: h.side(q, n))[i], True)
    m.face(B[1][::-1], white, True); lidd = lambda q, n=None: [h.A.uv('top', 420+182*(p.x/s+160-89)/142, 358-160*(p.y/s-845)/125) for p in q]; cube(89, 231, 418, 431, 845, 970, white, lambda q, n: h.front(q), lambda q, n: h.side(q, n), lidd, None, ''); cube(134, 186, 454, 476.2, 959, 978, white, None, lambda q, n: h.side(q, n))
    h.solid(63, 257, 476, 863, 1042, 604); h.solid(63, 257, 530, 1042, 1125, 604); h.solid(63, 257, 428, 854, 961, 478)
    for x, o in ((254, 1), (65, -1)):   # little balconies at the front corners, and the life rings
        cube(min(x, x+12*o), max(x, x+12*o), 532, 539, 857, 872, white, lambda q, n: h.front(q), None, None, None, ''); h.pipe([(x+11*o, 532, 871), (x+11*o, 513, 871), (x+11*o, 513, 858), (x, 513, 858)], 1.4, 3, gold); h.rod((x+11*o, 532, 858), (x+11*o, 513, 858), 2.6, gold, 3); h.ribbon([(x+11*o, 522, 871), (x+11*o, 522, 858), (x, 522, 858)], 1.8, gold)
        spin(x if o > 0 else x-4, 540.5, 935.5, [(0, 13), (4, 12)], 8, lambda q, n: h.side(q, n) if abs(n.x) > .7 else [h.A.uv('side', 1272, 529.5)]*len(q), True, X); a = 226.5 if o > 0 else 91.5; m.lathe(h.at(a, 530.5, 871.5), -Y, [(0, 13*s), (4*s, 12*s)], 8, lambda q, n: h.front(q) if n.y < -.7 else [h.A.uv('front', a, 519.5)]*len(q), True)
    # funnel, open at the top
    def stack(q, n):
        i = 0 if abs(n.x) > .7071 else 1; return [h.A.uv('side', 1386+max(-1, min(1, ((p.y/s-1050) if i == 0 else p.x/s)/r_(h.g-p.z/s)))*(r_(h.g-p.z/s)-1.5), min(476, h.g-p.z/s) if h.g-p.z/s < 482 else 482+(h.g-p.z/s-482)*.45) for p in q]
    r_ = lambda y: float(np.interp(y, (380, 478, 535), (24.5, 31, 34)))
    spin(160, 532.3, 1050, [(0, 34), (54.3, 31), (126.3, 26.2), (127.3, 27), (129.3, 27), (130.3, 25.8), (152.3, 24.5)], 12, stack, False)
    ring = lambda y, r: [h.at(160+r*math.cos(t), y, 1050+r*math.sin(t)) for t in (2*math.pi*i/12 for i in range(12))]; A, B, C = ring(380, 24.5), ring(380, 21), ring(400, 20)
    for i in range(12): j = (i+1) % 12; m.face([A[i], A[j], B[j], B[i]], h.dark, True); m.face([B[i], B[j], C[j], C[i]], h.dark, True)
    m.face(C, h.dark, True)
    # vent pipes
    for x in (92, 228): h.pipe([(x, 478, 992), (x, 415, 992), (x, 404, 996), (x, 400, 1006)], 6.6, 6, pipe, True)
    for x in (72, 248): h.pipe([(x, 533, 1108), (x, 498, 1108), (x, 490, 1111), (x, 486, 1119)], 5, 5, pipe, True)
    h.pipe([(160, 606, 1130), (160, 570, 1130), (160, 562, 1125), (160, 562, 1118)], 6, 6, pipe, True)
    for x, d in ((132, 419), (188, 419), (132, 740), (188, 740)): spin(x, 621.5, d, [(0, 5.5), (46, 5.5)], 6, pipe)
    # masts and lamps
    def glass(x, y, d, t, r): return lambda q, n: [h.A.uv('side', 1270+max(-1, min(1, ((p.x/s+160-x)+(p.y/s-d))/r))*5, 288-14.5*min(1, max(0, (y-h.g+p.z/s)/t))) for p in q]
    def light(x, y, d, r, t=16): spin(x, y, d, [(0, r), (t*.55, r), (t*.8, r*.9), (t, .5)], 6, glass(x, y, d, t, r))
    spin(160, 418.5, 933, [(0, 7), (128, 4)], 6, post); light(160, 291, 933, 6.5); bar((142, 302, 929), (178, 302, 929), 5, 5, gold, Z, True); bar((160, 302, 913), (160, 302, 944), 4, 4, gold, X, True); bar((123, 342, 927), (197, 342, 927), 5, 5, gold, Z, True); bar((160, 343, 890), (160, 343, 928), 5, 5, gold, X, True); bar((160, 356, 938), (160, 356, 965), 3, 3, gold, X, True); h.rod((160, 332, 963), (160, 419, 963), 2, pipe, 3)
    for x in (133, 191): light(x, 340, 927, 3.5, 9)
    for x in (107, 213): h.rod((x, 418.5, 884), (x, 374, 884), 4, gold, 4); spin(x, 374, 884, [(0, 8), (1.5, 8)], 5, gold); light(x, 373, 884, 6.5, 17)
    y = line(88)+4; spin(160, y, 88, [(0, 5), (86, 2.8)], 6, post); light(160, y-85, 88, 5); bar((144, 532, 85), (176, 532, 85), 4, 4, gold, Z, True)
    # rails: round the hull, on the bridge, its wings and the upper decks
    def stake(x, y, d, high):   # a flat post, turned half way so it shows from every side
        a, b = h.at(x, y+.4, d), h.at(x, y-high, d); o = V((.7, .7 if x < 160 else -.7, 0))*s*1.5; k = V((-o.y, o.x, 0))*.15; q = [a-o, a+o, b+o, b-o]; m.face([p+k for p in q[::-1]], gold, True); m.face(q, gold, True)
    def rail(path, posts, high=22, w=1.7, mid=True):
        up = [(x, y-high, d) for x, y, d in path]; h.pipe(up, w, 3, gold); mid and h.ribbon([(x, y-high*.52, d) for x, y, d in path], 2, gold, True, abs(path[0][2]-path[-1][2]) < 1)
        L = np.concatenate([[0], np.cumsum([math.dist(a, b) for a, b in zip(path, path[1:])])])
        for t in np.linspace(0, L[-1], posts): x, y, d = [float(np.interp(t, L, [p[i] for p in path])) for i in range(3)]; stake(x, y, d, high)
    edge = lambda k, ds: [(160+k*max(1, half(d)-4), line(d), d) for d in ds]
    for k in (1, -1):
        rail(edge(k, (6, 40, 87, 130, 166)), 8, 19); rail(edge(k, (188, 240, 868)), 20, 22); rail([(160+k*122, 601.5, 896), (160+k*122, 601.5, 1138), (160+k*101, 601.5, 1164), (160, 601.5, 1164)], 14, 21); h.rod((160+k*122, 595, 868), (160+k*122, 580.5, 896), 3.4, gold, 3)
        for c in (427, 620, 717, 768, 874, 1002, 1082, 1204):
            d = c-336; x = 160+k*(half(d)-5); y = line(d); cube(x-5, x+5, y-24.5, y, d-5, d+5, post)
        rail([(160+k*97, 476, 914), (160+k*97, 476, 1048)], 6, 17); rail([(160+k*97, 532.5, 1052), (160+k*97, 532.5, 1125), (160, 532.5, 1125)], 6, 18)
        rail([(160+k*62, 465, 857), (160+k*113, 465, 857), (160+k*113, 465, 890)], 5, 17); rail([(160, 418.5, 850), (160+k*67, 418.5, 850), (160+k*67, 418.5, 964), (160, 418.5, 964)], 9, 18)
    for d in (1054, 1063): h.rod((257, 604, d), (257, 498, d), 2.6, gold, 3)
    for i in range(10): h.rod((257, 600-10*i, d-9), (257, 600-10*i, d), 2.2, gold, 3)
    return h


def tiles(rgb, l, t, r, b, w, k):
    """Group 3. A clean patch of a picture mirrored into a sheet of w by k pixels."""
    p = rgb[t:b, l:r].copy(); p = np.concatenate([p, p[:, ::-1]], 1); p = np.concatenate([p, p[::-1]], 0); return np.tile(p, (k//p.shape[0]+1, w//p.shape[1]+1, 1))[:k, :w]

def outward(h, rings, paint, first=True, last=True, smooth=False):
    """Group 3. Skin over closed rings, every face turned out of its ring, also where the outline bends inwards."""
    mid = [sum(r, V((0, 0, 0)))/len(r) for r in rings]; n = len(rings[0])
    def face(q, away, flat):
        k = sum(((q[i]-q[0]).cross(q[i+1]-q[0]) for i in range(1, len(q)-1)), V((0, 0, 0)))
        if k.length > 1e-7: h.m.face(q if k.dot(away) > 0 else q[::-1], paint, flat)
    turn = lambda r: sum(((r[i]-r[0]).cross(r[i+1]-r[0]) for i in range(1, n-1)), V((0, 0, 0)))
    for a, b in zip(rings, rings[1:]):
        big = max((a, b), key=lambda r: turn(r).length); no = turn(big)
        for i in range(n): j = (i+1) % n; face([a[i], a[j], b[j], b[i]], (big[j]-big[i]).cross(no), not smooth)
    if first: face(list(rings[0]), mid[0]-mid[1], True)
    if last: face(list(rings[-1]), mid[-1]-mid[-2], True)

def hull_rings(h, stations, n):
    """Group 3. Rings of a fuselage: (column of the side view, top, bottom, half the width, how square)."""
    out = []
    for c, a, b, r, e in stations:
        k = 2/e; f = lambda v: math.copysign(abs(v)**k, v); out.append([h.at(h.cx+r*f(math.cos(t)), (a+b)/2-(b-a)/2*f(math.sin(t)), c-h.w) for t in (math.tau*(i+.5)/n for i in range(n))])
    return out

def roller(h, x, d, r, half, px, py, tread, n=10, size=None):
    """Group 3. A wheel whose sides wear the wheel of the side picture round (px, py)."""
    k = (size or r)/r*.96; y = h.g-r
    h.m.lathe(h.at(x-half, y, d), (1, 0, 0), [(0, r*.86*h.s), (half*.4*h.s, r*h.s), (half*1.6*h.s, r*h.s), (2*half*h.s, r*.86*h.s)], n, lambda q, nn: [h.A.uv('side', px+(p.y/h.s-d)*k, py-(p.z/h.s-h.g+y)*k) for p in q] if abs(nn.x) > .8 else tread(q, nn), True)
    h.solid(x-half, x+half, y-r, d-r, d+r)

def airliner():
    """Group 3. Round fuselage, swept wings with winglets, flap fairings, open engines on pylons, tail and landing gear."""
    def ready(rgb):
        raw = rgb.copy(); heal(rgb, (1163, 524, 1242, 551), -147, raw, None, 1); clean = rgb.copy(); xs = np.arange(rgb.shape[1]); clean = clean[:, np.where((xs > 767) & (xs < 1260), 767+(xs-767) % 145, xs)]
        heal(rgb, (912, 547, 1246, 606), 0, clean, None, 1); heal(rgb, (1384, 510, 1500, 548), 0, np.repeat(raw[:, 1376:1377], rgb.shape[1], 1), None, 2)
        return dict(skin=(tiles(raw, 815, 506, 1000, 523, 370, 136), .6), belly=(tiles(raw, 800, 576, 925, 598, 375, 132), .6), cowl=(raw[573:635, 929:1017], 1), orange=(raw[547:557, 800:900], 1), dark=(raw[626:650, 209:219].transpose(1, 0, 2), 1), metal=(raw[590:618, 1020:1044], 1))
    h = Works('Airliner', 'airliner', 'airliner', 36*284/875, wall=637, ready=ready); h.cx = 307; s, m = h.s, h.m; skin, belly, orange, dark, metal = [h.grain(k) for k in ('skin', 'belly', 'orange', 'dark', 'metal')]; X, Y = V((1, 0, 0)), V((0, 1, 0))
    U = lambda x: 513+(x-307)*.9; W = lambda d: 1494-d*1.662
    def above(q, n=None): return [h.A.uv('top', U(p.x/s+h.cx), min(1488, W(p.y/s))) for p in q]
    def nose(q): return [h.A.uv('front', h.cx+p.x/s*1.02, float(np.interp(h.g-p.z/s, (499, 546, 558, 605), (477, 543, 556, 601)))) for p in q]
    def body(q, n):
        y = sum(p.y for p in q)/len(q)/s
        if y < 72 and n.y < -.3 and abs(n.x) < .72: return nose(q)
        if abs(n.x) > .6 or n.y > .8 or y < 69: return h.side(q, n)
        return (above(q) if 87 < y < 660 else skin(q, n)) if n.z > 0 else belly(q, n)
    st = [(637.5, 562, 572, 5, 2), (643, 550, 583, 17, 2), (658, 536, 592, 30, 2), (680, 519, 598, 40, 2), (706, 505, 602, 48, 2), (742, 499.5, 604.5, 52, 2), (1236, 499.5, 604.5, 52, 2), (1300, 499.5, 597, 49, 2), (1370, 501, 582, 40, 2), (1440, 507, 562, 26, 2), (1489, 515, 540, 11, 2)]
    outward(h, hull_rings(h, st, 16), body, smooth=True)
    for (a, y, z, r, _), (b, yy, zz, rr, _) in zip(st, st[1:]): h.solid(h.cx-r, h.cx+r, min(y, yy), a-h.w, b-h.w, max(z, zz))
    # the belly fairing between the wings
    outward(h, [[h.at(307+x*k, 562+(y-562)*u, d) for x, y in ((-51, 562), (-50.5, 590), (-38, 607), (38, 607), (50.5, 590), (51, 562))] for d, k, u in ((258, .7, .4), (278, .9, .8), (302, 1, 1), (490, 1, 1), (514, .9, .8), (532, .7, .4))], lambda q, n: h.side(q, n) if abs(n.x) > .5 else belly(q, n))
    # wings and tail planes, painted by the top picture along their own chord
    def foil(rows, pu, pl, pt, tip=True):
        for o in (1, -1):
            def paint(q, n):
                out = []
                for p in q:
                    x = abs(p.x/s); a, b = [float(np.interp(x, [r[0] for r in rows], [r[i] for r in rows])) for i in (2, 3)]; k = min(.97, max(.03, (p.y/s-a)/(b-a))); u = float(np.interp(x, *pu)); v = float(np.interp(x, *pl)); w = float(np.interp(x, *pt)); out.append(h.A.uv('top', 513+u*o, v+(w-v)*k))
                return out
            outward(h, [[h.at(307+o*x, y-t*e, a+(b-a)*c) for c, e in ((0, 0), (.1, .5), (.4, .6), (1, 0), (.4, -.4), (.1, -.36))] for x, y, a, b, t in rows], paint, True, tip)
            for (x, y, a, b, t), (xx, yy, aa, bb, tt) in zip(rows, rows[1:]): l, r = sorted((307+o*x, 307+o*xx)); h.solid(l, r, min(y, yy)-6, (a+aa)/2, (b+bb)/2, max(y, yy)+6)
    foil([(40, 566, 318, 488, 22), (129, 557, 403, 526, 14), (272, 545.5, 541, 592, 6)], ((40, 51, 272), (84, 88, 440)), ((40, 51, 272), (972, 966, 742)), ((40, 51, 272), (787, 787, 699)))
    foil([(16, 519, 735, 836, 10), (117, 508.5, 840, 874, 4)], ((16, 117), (38, 234)), ((16, 117), (294, 198)), ((16, 117), (189, 149)))
    for o in (1, -1):
        outward(h, [[h.at(307+o*(x+a*w), y, d) for d, a in ((e, 0), ((e+f)/2, 1), (f, 0), ((e+f)/2, -1))] for x, y, e, f, w in ((271, 546, 541, 592, 2.5), (276, 542, 553, 596, 2.4), (279, 532, 572, 599, 1.8), (282, 519, 588, 602, 1.2))], orange)
        for x, y, d, l in ((177, 556, 462, 66), (232, 551, 520, 56), (92, 566, 432, 56)): h.pipe([(307+o*x, y+1, d), (307+o*x, y+4, d+l*.35), (307+o*x, y-2, d+l)], [2, 5, .8], 4, belly, True)
        # engine: cowl with a lip, fan, core and pylon
        x = 307+o*129.5; c = 600; at = h.at(x, c, 293)
        def cowl(q, n, x=x, o=o):
            out = []
            for p in q: a = math.atan2(p.z/s-(h.g-c), abs(p.x/s+h.cx-x)+.01)/1.5708; out.append(h.A.uv('cowl', max(2, p.y/s-292), 31-27*a))
            return out
        m.lathe(at, Y, [(0, 26.5*s), (2*s, 29.5*s), (13*s, 31*s), (45*s, 32*s), (82*s, 28*s)], 14, cowl, False)
        fan = lambda q, n, o=o, x=x: [h.A.uv('front', 177.5+(p.x/s+h.cx-x), 596.5-(p.z/s-(h.g-c))) for p in q]; ring = lambda r, d: [h.at(x+r*math.sin(t), c-r*math.cos(t), d) for t in (math.tau*i/14 for i in range(14))]
        A, B, C = ring(26.5, 293), ring(22.5, 296), ring(21.5, 306)
        for i in range(14): j = (i+1) % 14; m.face([A[j], A[i], B[i], B[j]], fan, True); m.face([B[j], B[i], C[i], C[j]], metal, True)
        m.face(C[::-1], fan, True); m.lathe(h.at(x, c, 306), -Y, [(0, 6*s), (8*s, .5*s)], 8, fan)
        E, F = ring(28, 375), ring(20, 375.5)
        for i in range(14): j = (i+1) % 14; m.face([F[j], F[i], E[i], E[j]], metal, True)
        m.lathe(h.at(x, c, 374), Y, [(0, 20*s), (12*s, 19*s), (38*s, 13*s), (39*s, 6*s), (50*s, .5*s)], 10, metal)
        h.section(x-4.5, x+4.5, [(312, 570), (330, 565), (400, 552), (440, 554), (455, 566), (418, 580), (376, 580)], belly, belly); h.solid(x-30, x+30, 566, 291, 410, 626)
        # main gear: leg, brace, door and four wheels
        x = 307+o*81; h.pipe([(x, 562, 446), (x, 604, 449), (x, 638, 449)], [5, 4.5, 3], 6, metal); h.rod((x-o*2, 612, 449), (x-o*34, 574, 449), 4, metal, 4); h.box(x-8, x+8, 635, 642, 446, 452, metal); h.box(x-2.2, x+2.2, 636, 641, 434, 463, metal); h.box(x+o*6-1, x+o*6+1, 580, 614, 432, 458, metal)
        for d, px in ((436, 1073.5), (461, 1098)):
            for w in (-12, 12): roller(h, x+w, d, 14.5, 6.5, px, 639, dark)
    # fin
    F = [(1330, 499.5), (1365, 484), (1384, 468), (1449, 377), (1458, 371.5), (1493, 371.5), (1458, 512), (1340, 508)]; half = lambda y: float(np.interp(y, (371, 500), (1.6, 6)))
    outward(h, [[h.at(307+o*half(y), y, c-637) for c, y in F] for o in (-1, 1)], lambda q, n: h.side(q, n) if abs(n.x) > .6 else [h.A.uv('front', h.cx+p.x/s*.8, 373+(h.g-p.z/s-371)*.78) for p in q] if n.y < 0 and n.z < .9 else skin(q, n))
    # nose gear with its two doors
    h.pipe([(307, 598, 109), (307, 642, 109)], [4, 2.6], 6, metal); h.box(299, 315, 640, 644, 107, 111, metal); h.rod((307, 622, 109), (307, 602, 128), 3, metal, 4)
    for o in (1, -1): roller(h, 307+o*8.5, 109, 11.5, 4.5, 746, 642, dark); h.box(307+o*11-1, 307+o*11+1, 600, 614, 97, 122, skin, None, h.side)
    return h

def small_plane():
    """Group 3. High wing over a square cabin, struts, a turning propeller before the engine, tail and wheels."""
    def ready(rgb):
        raw = rgb.copy()
        for b, u in (((395, 390, 419, 487), 24), ((395, 554, 419, 642), 24), ((396, 484, 418, 510), 17), ((396, 536, 418, 558), 17)): heal(rgb, b, u, raw, None, 1)
        heal(rgb, [(1034, 446), (1062, 446), (1024, 584), (997, 584)], 22, raw, None, 2); heal(rgb, (988, 568, 1028, 596), 42, raw, None, 2)
        return dict(cream=(tiles(raw, 1226, 482, 1290, 506, 256, 96), .7), teal=(tiles(raw, 1040, 552, 1140, 578, 200, 104), .7), dark=(raw[614:660, 283:301].transpose(1, 0, 2), 1.2), metal=(raw[510:533, 846:862], 1.5), wood=(raw[430:500, 402:412].transpose(1, 0, 2), 1.3), blade=(raw[392:508, 396:418], 1.3), tube=(straight(raw, [(190, 471), (312, 551)], 8), 1.3))
    h = Works('SmallPlane', 'small_plane', 'small_plane', 8*312/675, wall=837, ready=ready); h.cx = 406; s, m = h.s, h.m; cream, teal, dark, metal, wood, tube = [h.grain(k) for k in ('cream', 'teal', 'dark', 'metal', 'wood', 'tube')]; X, Y = V((1, 0, 0)), V((0, 1, 0))
    def above(q, n=None, k=1.2): return [h.A.uv('top', 512+p.x/s*k, 1182-p.y/s*1.227) for p in q]
    row = lambda y: float(np.interp(y, (441, 483, 540, 592), (438, 489, 535, 604)))
    def body(q, n):
        y = sum(p.y for p in q)/len(q)/s
        if n.y < -.55 and abs(n.x) < .7: return [h.A.uv('front', 406+p.x/s, row(h.g-p.z/s)) for p in q]
        if abs(n.x) > .55 or n.y > .8: return h.side(q, n)
        return (above(q, n, .95) if y > 316 else cream(q, n)) if n.z > 0 else teal(q, n)
    st = [(868, 489, 556, 37, 2), (873, 486, 566, 52, 2.1), (888, 485, 575, 64, 2.3), (915, 484, 582, 73, 2.5), (957, 482.5, 590, 78, 2.7), (1000, 443, 594, 78, 3.2), (1150, 446, 589, 73, 3), (1220, 457, 580, 60, 2.6), (1300, 469, 569, 45, 2.3), (1400, 479, 555, 27, 2.1), (1491, 492, 534, 11, 2)]
    outward(h, hull_rings(h, st, 14), body, True, True, True)
    for (a, y, z, r, _), (b, yy, zz, rr, _) in zip(st, st[1:]): h.solid(h.cx-r, h.cx+r, min(y, yy), a-h.w, b-h.w, max(z, zz))
    # wing with round tips and the raised roof piece in the middle
    P = [(163, 428), (171, 414), (196, 408.5), (246, 412), (313, 438), (312, 446), (205, 448), (172, 442)]; rows = [(0, 1), (331, 1), (358, .88), (374, .62), (382, .25)]
    for o in (1, -1):
        def wing(q, n, o=o):
            if n.y < -.55: return [h.A.uv('front', 406+o*float(np.interp(abs(p.x/s), (0, 331, 382), (84, 331, 381))), float(np.interp(h.g-p.z/s, (410, 446), (430, 459)))) for p in q]
            return [h.A.uv('top', 512+min(468, abs(p.x/s)*1.233)*o, 954-115*min(.99, max(.01, (p.y/s-163)/150))) for p in q]
        outward(h, [[h.at(406+o*x, 427+(y-427)*k**.6, 236+(d-236)*k) for d, y in P] for x, k in rows], wing, False, True)
        for (x, _), (xx, _) in zip(rows, rows[1:]): l, r = sorted((406+o*x, 406+o*xx)); h.solid(l, r, 409, 166, 312, 448)
        # strut, hinges under the wing, leg and wheel
        h.pipe([(406+o*238, 444, 208), (406+o*78, 566, 172)], 5, 6, tube); h.box(406+o*238-9, 406+o*238+9, 440, 449, 197, 222, cream, None, None)
        for x in (168, 280): h.rod((406+o*x, 445, 262), (406+o*x, 455, 262), 4, dark, 4)
        h.pipe([(406+o*60, 578, 172), (406+o*102, 636, 150)], [8.5, 5], 6, tube); h.pipe([(406+o*98, 636, 147), (406+o*118, 636, 147)], 3.5, 6, metal, True); roller(h, 406+o*114, 147, 31, 13, 984, 636.5, dark, 14)
    hump = [(162, 429), (164, 419), (172, 410), (193, 404.5), (225, 405), (262, 413), (313, 438), (312, 442), (164, 442)]
    outward(h, [[h.at(406+o*(44 if y < 430 else 47), y, d) for d, y in hump] for o in (-1, 1)], lambda q, n: h.side(q, n) if abs(n.x) > .6 else cream(q, n) if n.y < -.55 else [h.A.uv('top', 512+p.x/s*1.15, 1020-212*min(1, max(0, (p.y/s-162)/151))) for p in q])
    # tail plane and fin
    T = [(0, 554, 660), (90, 562, 668), (112, 572, 666), (126, 590, 652), (131, 606, 634)]
    for o in (1, -1):
        paint = lambda q, n, o=o: [h.A.uv('top', 512+min(158, abs(p.x/s)*1.233)*o, float(np.interp((p.y/s-554)/114, (0, 1), (504, 397)))) for p in q]
        outward(h, [[h.at(406+o*x, 507-e*(6 if x < 120 else 3), a+(b-a)*c) for c, e in ((0, 0), (.25, 1), (1, .15), (.25, -1))] for x, a, b in T], paint, False, True)
        for (x, a, b), (xx, aa, bb) in zip(T[:2], T[1:3]): l, r = sorted((406+o*x, 406+o*xx)); h.solid(l, r, 500, (a+aa)/2, (b+bb)/2, 514)
    F = [(1300, 472), (1362, 467), (1382, 456), (1418, 371), (1428, 360), (1440, 356.5), (1472, 358.5), (1484, 368), (1493, 500), (1488, 520), (1330, 500)]; half = lambda y: float(np.interp(y, (357, 500), (2.5, 6)))
    outward(h, [[h.at(406+o*half(y), y, c-837) for c, y in F] for o in (-1, 1)], lambda q, n: h.side(q, n) if abs(n.x) > .6 else cream(q, n))
    # propeller: two twisted blades with yellow tips, and the spinner
    m.lathe(h.at(406, 521, 0), Y, [(0, .6*s), (7*s, 9*s), (17*s, 14*s), (31*s, 15.5*s)], 10, lambda q, n: [h.A.uv('side', 838+max(1.5, p.y/s*.92), 521.5-math.atan2(p.z/s-(h.g-521), abs(p.x/s)+.01)/1.5708*.8*math.hypot(p.x/s, p.z/s-(h.g-521))) for p in q], True)
    for o in (1, -1):
        B = [[h.at(406+a*w*math.cos(t)-b*2*math.sin(t), 519-o*z, 22+a*w*math.sin(t)*o+b*2*math.cos(t)) for a, b in ((-1, 0), (0, 1), (1, 0), (0, -1))] for z, w, t in ((12, 5, .7), (40, 8.5, .55), (75, 9, .4), (101, 7, .3), (121, 4, .25), (127, 1.5, .2))]
        outward(h, B, lambda q, n, o=o: [h.A.uv('blade', 11.5+max(-8, min(8, p.x/s*.9)), 2+(127-abs(p.z/s-(h.g-519)))*.95) for p in q], False, True)
    # tail wheel
    h.pipe([(406, 548, 575), (406, 590, 606)], 3, 5, tube); h.rod((406, 548, 596), (406, 575, 597), 3, tube, 4)
    for o in (1, -1): h.rod((406+o*6, 586, 604), (406+o*6, 598, 609), 2.5, metal, 4)
    h.pipe([(399, 598, 609), (413, 598, 609)], 2.5, 5, metal, True)
    m.lathe(h.at(401.5, 598, 609), X, [(0, 13*s), (2*s, 15*s), (7*s, 15*s), (9*s, 13*s)], 10, lambda q, n: h.side(q, n) if abs(n.x) > .8 else dark(q, n), True)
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
