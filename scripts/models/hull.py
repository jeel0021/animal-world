"""A building measured by itself: at every height it is as wide as the front view and as deep as the side view.
The rows where an outline changes become ledges, roofs and steps. House gives the paint and the special parts."""
from house import *
from cutout import runs, thin

def two_views(path):
    """The front view on the left and the side view on the right, as boxes, and the clean mask."""
    rgb = picture(path); bg = np.median(np.concatenate([rgb[0], rgb[-1], rgb[:, 0], rgb[:, -1]]), 0); m = np.abs(rgb-bg).max(2) > .06; m &= np.roll(m, 1, 0) | np.roll(m, -1, 0); r = runs(m.sum(0) > 2, 3, 1); i = max(range(1, len(r)), key=lambda i: r[i][0]-r[i-1][1]+(-9999 if not .2 < r[i][0]/m.shape[1] < .85 else 0)); out = []
    for a, b in ((r[0][0], r[i-1][1]), (r[i][0], r[-1][1])): y = np.flatnonzero(m[:, a:b].sum(1) > 1); out.append((a, y[0], b, y[-1]+1))
    return rgb, m, out
def middle(a, k): p = np.pad(a, k, 'edge'); return np.median(np.stack([p[i:i+len(a)] for i in range(2*k+1)]), 0)
class Hull(House):
    def __init__(self, name, folder, pic, H, wall=None, size=1024, detail=.8, dark=None):
        """H: metres from the ground to the highest point. wall: column of the front wall in the side view, when it is not the usual left edge."""
        rgb, m, (f, s) = two_views(f'buildings/{pic}.webp'); self.mask, self.f, self.s_ = m, f, s; g = max(f[3], s[3]); k = H/(g-min(f[1], s[1])); self.top = min(f[1], s[1])
        ex = lambda b: np.array([(lambda r: (r[0]+b[0], r[-1]+b[0]+1) if len(r) else (np.nan, np.nan))(np.flatnonzero(m[y, b[0]:b[2]])) for y in range(m.shape[0])], float)
        self.fx, self.sx = ex(f), ex(s); w = wall or float(np.nanmedian(self.sx[:, 0])); x0, x1 = np.nanmedian(self.fx, 0); d1 = float(np.nanmedian(self.sx[:, 1]))
        lum = rgb.mean(2); best = None; q = max(24, int((s[2]-s[0])*.16))   # the calmest patch of the side view is the plain wall and roof
        for y in range(s[1]+4, s[3]-q-4, max(4, q//4)):
            for x in range(s[0]+4, s[2]-q-4, max(4, q//4)):
                if m[y:y+q, x:x+q].all(): v = lum[y:y+q, x:x+q]; c = v.std()+max(0, .42-v.mean()); best = min(best or (9, 0, 0), (c, x, y))
        _, px_, py_ = best or (0, s[0]+4, s[1]+4); l = lum[f[1]:f[3], f[0]:f[2]].copy(); l[~m[f[1]:f[3], f[0]:f[2]]] = 9; j, i = np.unravel_index(np.argmin(np.abs(l-.16)), l.shape)
        super().__init__(name, folder, f'buildings/{pic}.webp', k, (max(f[0]-2, 0), max(f[1]-2, 0), f[2]+2, f[3]+2), (max(s[0]-2, 0), max(s[1]-2, 0), min(s[2]+2, m.shape[1]), s[3]+2), (x0+x1)/2, g, w, (px_, py_, px_+q, py_+q), dark or (f[0]+i, f[1]+j), (x0, x1, d1-w), detail, size, (f[0], f[2], s[0]-w, s[2]-w))
    def bands(self, y0=None, y1=None, eps=4.5, x=None, d=None, k=3, round=0, squash=1.0, back=True, solid=True):
        """Skin between two rows. x, d: (left, right) in picture pixels where the outline should not be used. round: number of sides of a round tower."""
        y0 = self.top if y0 is None else y0; y1 = self.g if y1 is None else y1; ys = np.arange(int(y0), int(y1)); lim = lambda e: np.stack([middle(np.interp(ys, np.flatnonzero(~np.isnan(e[:, i])), e[~np.isnan(e[:, i]), i]), k) for i in (0, 1)], 1)
        fx, sx = lim(self.fx), lim(self.sx)-self.w
        if x: fx = np.stack([np.maximum(fx[:, 0], x[0]) if x[0] is not None else fx[:, 0], np.minimum(fx[:, 1], x[1]) if x[1] is not None else fx[:, 1]], 1)
        if d: sx = np.stack([np.maximum(sx[:, 0], d[0]) if d[0] is not None else sx[:, 0], np.minimum(sx[:, 1], d[1]) if d[1] is not None else sx[:, 1]], 1)
        if round: self.axis = float(np.median(sx.mean(1))) if d is None else sum(d)/2; sx = np.repeat([[self.axis]*2], len(ys), 0)
        curve = np.column_stack([ys, fx, sx]).astype(float)
        def cut(i, j):   # keep the rows where any of the four edges bends
            if j-i < 2: return [i, j]
            t = ((ys[i:j+1]-ys[i])/(ys[j]-ys[i]))[:, None]; off = np.abs(curve[i:j+1, 1:]-(curve[i, 1:]*(1-t)+curve[j, 1:]*t)).max(1); n = int(off.argmax())
            return [i, j] if off[n] <= eps else cut(i, i+n)[:-1]+cut(i+n, j) if 0 < n < j-i else [i, j]
        rows = cut(0, len(ys)-1); C = curve.copy(); C[-1, 0] = y1; C[0, 0] = y0
        # A one-pixel colour change at the foundation must not lift the wall.
        if y1 == self.g:
            while len(rows) > 2 and y1-C[rows[-2], 0] < 3:
                C[-1, 1:] = C[rows.pop(-2), 1:]
        for a, b in zip(rows, rows[1:]):
            t, u = C[a], C[b]
            if u[0]-t[0] < 3: continue
            self.piece(t, u, round, a == rows[0] or abs(C[max(a-3, 0), 1:]-t[1:]).max() > 1, b == rows[-1] or abs(C[min(b+3, len(C)-1), 1:]-u[1:]).max() > 1)
        self.rows = [int(ys[i]) for i in rows]; q = np.nanmedian(fx, 0); e = np.nanmedian(sx, 0) if not round else (self.axis-(q[1]-q[0])/2, self.axis+(q[1]-q[0])/2)
        if solid: self.solid(q[0], q[1], y0, e[0], e[1], y1)
        return self
    def piece(self, t, u, round=0, top=True, foot=True):
        """One band. t, u: (row, left, right, front, back) at its top and at its foot."""
        a = [self.at(x, t[0], d) for x, d in ((t[1], t[3]), (t[2], t[3]), (t[2], t[4]), (t[1], t[4]))]; b = [self.at(x, u[0], d) for x, d in ((u[1], u[3]), (u[2], u[3]), (u[2], u[4]), (u[1], u[4]))]
        if round:
            ring = lambda q: [self.at((q[1]+q[2])/2+math.cos(w)*(q[2]-q[1])/2, q[0], (q[3]+q[4])/2+math.sin(w)*(q[2]-q[1])/2) for w in (2*math.pi*(i+.5)/round-math.pi/2 for i in range(round))]
            a, b = ring(t), ring(u)
        n = len(a)
        for i in range(n):
            j = (i+1) % n; q = [b[i], b[j], a[j], a[i]]; o = V((b[j].y-b[i].y, -(b[j].x-b[i].x), 0)); o = o.normalized() if o.length else V((0, -1, 0))
            if round: p = (lambda pts, no: self.front(pts)) if abs(o.y) >= abs(o.x) else (lambda pts, no: self.turned(pts))
            else: p = (lambda pts, no: self.front(pts), lambda pts, no: self.side(pts), lambda pts, no: self.front(pts) if no.z > .25 else self.back(pts), lambda pts, no: self.side(pts, no))[i]
            self.m.face(q, p, not round)
        if top: self.m.face(a, self.flat, True)
        if foot: self.m.face(b[::-1], self.dark, True)
    def turned(self, pts):
        """The front picture seen from the side, for round towers."""
        mid = sum((p.y for p in pts), 0)/len(pts); c = getattr(self, 'axis', None)
        c = (self.span[2]/2) if c is None else c; return self.A.face('front', [(self.cx+(p.y/self.s-c), self.g-p.z/self.s) for p in pts])
    def copy(self, start, dx=0.0, dd=0.0):
        """Repeat the faces made since start, moved by picture pixels."""
        o = V((dx*self.s, dd*self.s, 0)); m = self.m
        for f in range(start, len(m.f)): q = m.f[f]; k = len(m.v); m.v += [m.v[i]+o for i in q]; m.uv += [m.uv[i] for i in q]; m.f.append(tuple(range(k, k+len(q)))); m.flat.append(m.flat[f])
    def edge_top(self, x0, x1, eps=3):
        """The upper outline of the front view between two columns."""
        xs = np.arange(int(x0), int(x1)); y = middle(np.array([np.flatnonzero(self.mask[:, x])[0] for x in xs], float), 4); p = list(zip(xs.astype(float), y)); return [(float(p[i][0]), float(p[i][1])) for i in thin(p, eps)]
    def posts(self, xs, ds, half, y0, y1=None):
        for x in xs:
            for d in ds: self.block(x-half, x+half, y0, y1 or self.g, d-half, d+half, top=self.dark); self.solid(x-half, x+half, y0, d-half, d+half, y1 or self.g)
    def push(self, outline, d0, d1, back=True, solid=False, **k):
        """Front-view outline of (px, py) points pushed from depth d0 to d1."""
        a = [self.at(x, y, d0) for x, y in outline]; b = [self.at(x, y, d1) for x, y in outline]; p = self.paint(**k)
        if sum(a[i-1].x*a[i].z-a[i].x*a[i-1].z for i in range(len(a))) < 0: a.reverse(); b.reverse()
        self.m.face(a, lambda q, n: self.front(q), True)
        if back: self.m.face(b[::-1], (lambda q, n: self.front(q)) if back == 'front' else p, True)
        for i in range(len(a)): self.m.face([a[i], a[i-1], b[i-1], b[i]], p, True)

    def patch(self, l, t, r, b, view='front'):
        """Lay a clean sample on a face in its own plane, with uniform texel scale."""
        def paint(pts, n=None):
            u = (pts[1]-pts[0]).normalized()
            v = (pts[-1]-pts[0]).cross(u).normalized().cross(u)
            xy = np.array([(p.dot(u), p.dot(v)) for p in pts])
            xy -= xy.min(0)
            k = min(np.array([r-l, b-t])/np.maximum(xy.max(0), .0001))
            return [self.A.uv(view, l+x*k, t+y*k) for x, y in xy]
        return paint

    def swatch(self, l, t, r, b, view='front'):
        """Lay a clean sample on a face in its own plane, with uniform texel scale."""
        def paint(pts, n=None):
            u = max((p-pts[i-1] for i, p in enumerate(pts)), key=lambda e: e.length).normalized()
            normal = (pts[1]-pts[0]).cross(pts[-1]-pts[0]).normalized()
            v = normal.cross(u)
            if b-t > r-l: u, v = v, u
            xy = np.array([(p.dot(u), p.dot(v)) for p in pts])
            xy -= xy.min(0)
            k = min(np.array([r-l, b-t])/np.maximum(xy.max(0), .0001))
            return [self.A.uv(view, l+x*k, t+y*k) for x, y in xy]
        return paint

    def timber(self, a, b, width, paint, depth=None):
        """Square or rectangular beam between two measured centres, including ends."""
        a, b = self.at(*a), self.at(*b)
        axis = (b-a).normalized()
        ref = V((0, 1, 0)) if abs(axis.y) < .95 else V((1, 0, 0))
        u = axis.cross(ref).normalized()*self.s*width/2
        v = axis.cross(u).normalized()*self.s*(depth or width)/2
        rings = [[p-u-v, p+u-v, p+u+v, p-u+v] for p in (a, b)]
        for p, ring in zip((a, b), rings):
            if p.z == 0:
                for q in ring: q.z = 0
        self.m.loft(rings, paint, flat=True)

    def box(self, x0, x1, y0, y1, d0, d1, paint, front=None, side=None, back=None):
        def face(q, n):
            if front and n.y < -.9: return front(q, n)
            if back and n.y > .9: return back(q, n)
            if side and abs(n.x) > .9: return side(q, n)
            return paint(q, n)
        self.m.box(self.at(x0, y1, d0), self.at(x1, y0, d1), face)

    def section(self, a, b, profile, paint, side=None):
        """Extrude a side profile. Use a material sample on the returns."""
        rings = [[self.at(x, y, d) for d, y in profile] for x in (a, b)]
        if sum(p.y*q.z-p.z*q.y for p, q in zip(rings[0], rings[0][1:]+rings[0][:1])) < 0:
            for ring in rings: ring.reverse()
        self.m.loft(rings, lambda q, n: (side or self.side)(q, n) if abs(n.x) > .9 else paint(q, n), flat=True)

    def turret(self, x, d, profile, count, sample=None):
        """Keep each quadrant on the same local tower, including offset cupolas."""
        centre = x if sample is None else sample
        def paint(q, n):
            if abs(n.z) > .96: return self.flat(q, n)
            return [self.A.uv('front', centre+(p.x/self.s+self.cx-x if abs(n.y) >= abs(n.x)
                    else p.y/self.s-d), self.g-p.z/self.s) for p in q]
        rings = [[self.at(x+r*math.cos(t), y, d+r*math.sin(t))
                  for t in (2*math.pi*i/count for i in range(count))] for y, r in profile]
        self.m.loft(rings, paint)

    # Real parts. Everything a body could climb, hold or bump into is built, never only painted. Points are (px, py, d).
    def bar(self, a, b, thick, paint):
        """Thin square bar with open ends, for rails and rungs that end inside something else."""
        a, b = self.at(*a), self.at(*b); axis = (b-a).normalized(); ref = V((0, 0, 1)) if abs(axis.z) < .95 else V((0, 1, 0)); u = axis.cross(ref).normalized()*self.s*thick/2; v = axis.cross(u).normalized()*self.s*thick/2
        self.m.loft([[p-u-v, p+u-v, p+u+v, p-u+v] for p in (a, b)], paint, caps=False, flat=True)
    def rail(self, path, height, every, thick, paint, bars=2):
        """Railing along the foot points of path: posts, a hand rail and level bars under it."""
        for a, b in zip(path, path[1:]):
            for i in range(bars): h = height*(i+1)/bars; self.bar((a[0], a[1]-h, a[2]), (b[0], b[1]-h, b[2]), thick, paint)
        at = 0; ends = []
        for k, (a, b) in enumerate(zip(path, path[1:])):
            long = math.dist(a, b); n = max(1, round(long/every)); ends += [tuple(p+(q-p)*i/n for p, q in zip(a, b)) for i in range(n)]
        for p in ends+[path[-1]]: self.bar(p, (p[0], p[1]-height-thick/2, p[2]), thick, paint)
    def ladder(self, foot, top, width, every, thick, paint, along='x'):
        """Two poles and rungs. along: the direction of the rungs, x across the front or d into the depth."""
        w = (width/2, 0, 0) if along == 'x' else (0, 0, width/2); move = lambda p, s: tuple(q+s*e for q, e in zip(p, w)); n = max(1, round(math.dist(foot, top)/every))
        for s in (1, -1): self.bar(move(foot, s), move(top, s), thick, paint)
        for i in range(1, n): p = tuple(a+(b-a)*i/n for a, b in zip(foot, top)); self.bar(move(p, 1), move(p, -1), thick*.8, paint)
    def spiral(self, x, d, r0, r1, a0, a1, y0, y1, steps, tread, side, rail=None, height=0, thick=4):
        """Stair round a tower, from angle a0 to a1 in degrees: 0 is the building's right side, 90 its back, -90 its front. tread, side, rail: paints."""
        p = lambda r, i: (x+r*math.cos(math.radians(a0+(a1-a0)*i/steps)), d+r*math.sin(math.radians(a0+(a1-a0)*i/steps))); rise = (y1-y0)/steps; turn = 1 if a1 > a0 else -1
        def put(q, paint): q = [self.at(*e) for e in q]; self.m.face(q if turn > 0 else q[::-1], paint, True)
        for i in range(steps):
            y, z = y0+rise*(i+1), y0+rise*(i+1)-rise*1.6; (ax, ad), (bx, bd), (cx, cd), (ex, ed) = p(r0, i), p(r1, i), p(r1, i+1), p(r0, i+1)
            put([(ax, y, ad), (bx, y, bd), (cx, y, cd), (ex, y, ed)], tread); put([(ex, z, ed), (cx, z, cd), (bx, z-rise, bd), (ax, z-rise, ad)], self.dark); put([(bx, z-rise, bd), (cx, z, cd), (cx, y, cd), (bx, y, bd)], side); put([(ax, z-rise, ad), (bx, z-rise, bd), (bx, y, bd), (ax, y, ad)], tread)
        c, e, y = p(r1, steps), p(r0, steps), y1; put([(e[0], y, e[1]), (c[0], y, c[1]), (c[0], y-rise*1.6, c[1]), (e[0], y-rise*1.6, e[1])], tread)
        if rail:
            k = max(1, steps//10); path = [(p(r1, i)[0], y0+rise*max(i, .5), p(r1, i)[1]) for i in [*range(0, steps, k), steps]]
            for a, b in zip(path, path[1:]):
                for h in (height, height/2): self.bar((a[0], a[1]-h, a[2]), (b[0], b[1]-h, b[2]), thick, rail)
            for q in path: self.bar(q, (q[0], q[1]-height, q[2]), thick, rail)
