"""A head built like a scan: outlines from three painted views, high and low from their depth map.
concept/people/<name>_head.webp shows front, side (facing left) and back at one scale, <name>_head_depth.webp the same three in grey: near is white.
Each view gives one height field. The head is the space inside all three, read along rays from its middle line, so no view is stretched over another."""
import math
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector as V
from outline import figure

root = Path.cwd()
# Landmarks, one entry per head, in head_marks.py.
from head_marks import HEADS
ROUND = [0, 2.5, 5, 8, 12, 17, 23, 30, 38, 47, 57, 68, 80, 93, 107, 122, 139, 159, 180]      # directions around the middle line, dense on the face


def read(path):
    im = bpy.data.images.load(str(path)); im.colorspace_settings.name = 'Non-Color'; w, h = im.size
    p = np.array(im.pixels[:], np.float32).reshape(h, w, 4)[::-1, :, :3].copy(); bpy.data.images.remove(im); return p

def inside(poly, X, Y):
    """Points inside an outline."""
    hit = np.zeros(X.shape, bool); n = len(poly)
    for (x0, y0), (x1, y1) in zip(poly, poly[1:]+poly[:1]):
        if y0 != y1: hit ^= ((y0 > Y) != (y1 > Y)) & (X < (x1-x0)*(Y-y0)/(y1-y0)+x0)
    return hit

def apart(poly, X, Y):
    """Distance to an outline, 0 inside."""
    d = np.full(X.shape, 1e9)
    for (x0, y0), (x1, y1) in zip(poly, poly[1:]+poly[:1]):
        t = np.clip(((X-x0)*(x1-x0)+(Y-y0)*(y1-y0))/max(1, (x1-x0)**2+(y1-y0)**2), 0, 1); d = np.minimum(d, np.hypot(X-x0-t*(x1-x0), Y-y0-t*(y1-y0)))
    return np.where(inside(poly, X, Y), 0, d)

def spread(p, m, n):
    """Carry the values n steps past the mask. The far part runs on a quarter of the size."""
    if n > 16 and min(m.shape) > 64:
        p = spread(p, m, 8); near = m.copy()
        for _ in range(8): q = np.pad(near, 1); near = near | q[:-2, 1:-1] | q[2:, 1:-1] | q[1:-1, :-2] | q[1:-1, 2:]
        h, w = m.shape; H, W = -(-h//4)*4, -(-w//4)*4; pad = ((0, H-h), (0, W-w)); c = np.pad(near, pad, mode='edge').astype(np.float32); a = np.pad(p, pad+((0, 0),)*(p.ndim-2), mode='edge')
        box = lambda q: q.reshape(H//4, 4, W//4, 4, *q.shape[2:]).mean((1, 3)); cc = box(c); aa = box(a*(c if p.ndim == 2 else c[..., None])); aa = aa/np.maximum(cc, 1e-6) if p.ndim == 2 else aa/np.maximum(cc, 1e-6)[..., None]
        aa = spread(aa.astype(np.float32), cc > .05, min(16, n//4)) if n//4 <= 16 else _run(aa.astype(np.float32), cc > .05, n//4)
        Y, X = np.mgrid[:h, :w]; return np.where(near if p.ndim == 2 else near[..., None], p, sample(aa, (X-1.5)/4, (Y-1.5)/4))
    return _run(p, m, n)

def _run(p, m, n):
    p, m = p.copy(), m.copy(); flat = p.ndim == 2; p = p[..., None] if flat else p
    for _ in range(n):
        t = np.zeros_like(p); c = np.zeros(m.shape, np.float32); q = np.pad(p*m[..., None], ((1, 1), (1, 1), (0, 0))); k = np.pad(m.astype(np.float32), 1)
        for a, b in ((0, 1), (2, 1), (1, 0), (1, 2)): t += q[a:a+m.shape[0], b:b+m.shape[1]]; c += k[a:a+m.shape[0], b:b+m.shape[1]]
        new = ~m & (c > 0); p[new] = t[new]/c[new][:, None]; m |= new
        if m.all(): break
    return p[..., 0] if flat else p

def blur(a, r):
    for ax in (0, 1):
        q = np.pad(a, [(r, r) if i == ax else (0, 0) for i in range(2)], mode='edge'); c = np.cumsum(np.insert(q, 0, 0, axis=ax), axis=ax)
        a = (np.take(c, range(2*r+1, c.shape[ax]), ax)-np.take(c, range(0, c.shape[ax]-2*r-1), ax))/(2*r+1)
    return a

def sample(a, x, y):
    x = np.clip(x, 0, a.shape[1]-1.01); y = np.clip(y, 0, a.shape[0]-1.01); i, j = x.astype(int), y.astype(int); u, v = x-i, y-j
    if a.ndim == 3: u, v = u[..., None], v[..., None]
    return (a[j, i]*(1-u)+a[j, i+1]*u)*(1-v)+(a[j+1, i]*(1-u)+a[j+1, i+1]*u)*v

def swell(m, n=150):
    """The round body an outline suggests, 0 at the edge and 1 deep inside."""
    d = np.zeros(m.shape, np.float32); e = m.copy()
    for _ in range(n): d += e; e = e & np.roll(e, 1, 0) & np.roll(e, -1, 0) & np.roll(e, 1, 1) & np.roll(e, -1, 1)
    return np.sqrt(1-(1-d/n)**2)

def rise(g, z):
    """A rising curve through pairs of grey and height."""
    o = np.argsort(g); g, z = g[o], z[o]; bins = np.array_split(np.arange(len(g)), 14); gs = np.array([g[b].mean() for b in bins]); zs = np.array([np.median(z[b]) for b in bins])
    for _ in range(40): d = np.diff(zs) < 0; m = (zs[:-1]+zs[1:])/2; zs[:-1][d] = m[d]; zs[1:][d] = m[d]
    k = max(.2, (zs[-1]-zs[0])/max(.05, gs[-1]-gs[0])); return np.r_[0, gs, 1], np.r_[zs[0]-k*gs[0], zs, zs[-1]+k*(1-gs[-1])]


def register(grey, mask, cuts, own):
    """Lay each view of the depth map over its painting: stretch and shift it until the outlines agree. A drawn depth map is always a few pixels off."""
    H, W = mask.shape; out = np.zeros_like(grey); score = []
    for (x0, x1), (u0, u1) in zip(((0, own[0]), (own[0], own[1]), (own[1], W)), ((0, cuts[0]), (cuts[0], cuts[1]), (cuts[1], W))):
        m = mask[:, x0:x1]; g = np.zeros_like(grey); g[:, u0:u1] = grey[:, u0:u1]; d = g > .06; box = lambda q, o: (np.flatnonzero(q.sum(0) > 4)[[0, -1]]+o, np.flatnonzero(q.sum(1) > 4)[[0, -1]]); (ax, ay), (bx, by) = box(m, x0), box(d, 0)
        p = np.array([(bx[1]-bx[0])/(ax[1]-ax[0]), (by[1]-by[0])/(ay[1]-ay[0]), 0, 0], float); ca, cb = (np.array([q[0].mean(), q[1].mean()]) for q in ((ax, ay), (bx, by)))
        X, Y = np.meshgrid(np.arange(x0, x1), np.arange(H)); see = lambda a, p, s: sample(a, cb[0]+p[2]+(X[::s, ::s]-ca[0])*p[0], cb[1]+p[3]+(Y[::s, ::s]-ca[1])*p[1]); f = d.astype(np.float32); small = m[::4, ::4]
        same = lambda p: (lambda q: (q & small).sum()/(q | small).sum())(see(f, p, 4) > .5); best = same(p); step = np.array([.03, .03, 10, 10.])
        while step[2] > .6:
            moved = False
            for i in range(4):
                for sg in (1, -1):
                    q = p.copy(); q[i] += sg*step[i]; v = same(q)
                    if v > best: best, p, moved = v, q, True
            if not moved: step /= 2
        out[:, x0:x1] = see(spread(g, d, 24), p, 1); score.append(round(float(best), 3))
    return out, score


def reach(m, mid, over=None):
    """From the middle column to both sides of the outline in every row. Things that hang free beside it do not count. over: places to walk across, such as an ear, that are no outline themselves."""
    H, W = m.shape; out = []; full = m if over is None else m | over
    for q, own in ((full[:, mid::-1], m[:, mid::-1]), (full[:, mid:], m[:, mid:])):
        gap = ~q & ~np.pad(q, ((0, 0), (0, 3)))[:, 1:-2] & ~np.pad(q, ((0, 0), (0, 3)))[:, 2:-1] & ~np.pad(q, ((0, 0), (0, 3)))[:, 3:]; end = np.where(gap.any(1), gap.argmax(1), q.shape[1]); own = own & (np.arange(q.shape[1]) < end[:, None]); out.append(np.where(own.any(1), q.shape[1]-own[:, ::-1].argmax(1), 0))
    hit = np.minimum(*out) > 2; r = np.arange(H); res = []
    for e in out:
        e = np.interp(r, r[hit], e[hit].astype(float)); e = np.median(np.stack([np.roll(e, d) for d in range(-5, 6)]), 0); res.append(np.convolve(np.pad(e, 4, mode='edge'), np.ones(9)/9, 'valid'))
    return res

def tube_mask(C, X, Y, nape=False):
    """Where horns, beard, beak tip and crest are, in all three views. nape: only the places behind a beard, a beak or a nose horn. It cannot be seen from there, so the paint is the real nape."""
    m = np.zeros(X.shape, bool)
    for t in C.get('tubes', []):
        for a, b in zip(t['at'], t['at'][1:]):
            for sg in ((1, -1) if t.get('pair') else (1,)):
                behind = (C['back']-sg*a[0], C['back']-sg*b[0], a[3], b[3]); views = [(C['front']+sg*a[0], C['front']+sg*b[0], a[3], b[3]), behind, (a[2], b[2], a[-1], b[-1])]
                if nape: views = [behind] if t.get('front_paint') else []
                for u, v, ra, rb in views:
                    dx, dy = v-u, b[1]-a[1]; n = math.hypot(dx, dy)
                    if n < 1: continue
                    along = ((X-u)*dx+(Y-a[1])*dy)/n; k = np.clip(along/n, 0, 1); m |= (np.abs((X-u)*dy-(Y-a[1])*dx)/n < (ra+(rb-ra)*k)*1.1+4) & (along > (-3 if a is t['at'][0] else -ra*.35)) & (along < n+rb*.35+3)
    return m


class Head:
    """All lengths are pixels of the head picture: x to the side, z forward from the middle line, y rows downward."""
    def __init__(self, name):
        C = self.C = HEADS[name]; self.paint = read(root/f'concept/people/{C["pic"]}_head.webp'); grey = read(root/f'concept/people/{C["pic"]}_head_depth.webp').mean(2); self.mask = figure(self.paint, .05)
        assert grey.shape == self.mask.shape, 'the depth map has another size'
        H, W = self.mask.shape; a, b = C['split']; grey, self.fit = register(grey, self.mask, C.get('depth_split', C['split']), C['split'])
        body = grey > .10; self.drawn = self.mask.copy()
        if not C.get('grey'):      # it may close holes, but its own outline is never exact
            size = lambda m, n, on: (lambda q: q > .5 if on else q > .999)(blur(m.astype(np.float32), n)*(1 if not on else (2*n+1)**2))
            body &= size(size(self.mask, 22, True), 22, False)
        for _ in range(3): body[1:-1, 1:-1] &= body[:-2, 1:-1] & body[2:, 1:-1] & body[1:-1, :-2] & body[1:-1, 2:]
        deep = body.copy()
        for _ in range(12): deep[1:-1, 1:-1] &= deep[:-2, 1:-1] & deep[2:, 1:-1] & deep[1:-1, :-2] & deep[1:-1, 2:]
        self.drawn |= deep; self.mask |= body      # grey fur and grey beaks look like the ground: the depth map knows better
        side_eye = C['eye_side']; pairs = sorted([(C['eye'][1], side_eye[1])]+C.get('lines', [])); at = [pairs[0][0]-150]+[f for f, _ in pairs]+[pairs[-1][0]+70]; move = np.interp(np.arange(H), at, [0]+[g-f for f, g in pairs]+[0]); move = blur(move[:, None], 6)[:, 0]; q = np.arange(H)+move      # the two drawings hold eye, nose, mouth and chin at slightly different heights
        xs_ = np.arange(a, b); gx, gy = np.meshgrid(xs_, q)      # the two drawings hold the eye at slightly different heights
        self.paint[:, a:b], grey[:, a:b], self.mask[:, a:b], self.drawn[:, a:b] = sample(self.paint, gx, gy), sample(grey, gx, gy), sample(self.mask.astype(np.float32), gx, gy) > .5, sample(self.drawn.astype(np.float32), gx, gy) > .5
        Y, X = np.mgrid[:H, :W]; ear = [(x, y) for x, y in C.get('ear', [])]; f, bk = C['front'], C['back']
        cut = np.zeros((H, W), bool); self.ears = np.zeros((H, W), bool)
        if ear:
            for mid in (f, bk):
                for sg in (1, -1): cut |= inside([(mid+sg*(x-f), y) for x, y in ear], X, Y)
            cut |= inside(C['ear_side'], X, Y)
        cut |= tube_mask(C, X, Y)
        for q in C.get('wipe', []): cut |= inside(q, X, Y)
        self.ears = cut & self.mask & ~tube_mask(C, X, Y, nape=True)
        solid = self.mask & ~cut; top = lambda m, mid: np.flatnonzero(m[:, mid-60:mid+61].sum(1) > 40)[0]
        grey = blur(grey, 3)
        for q in C.get('drop', []): solid &= ~inside(q, X, Y); self.ears |= inside(q, X, Y) & self.mask
        self.top = max(top(solid, m) for m in (f, bk))
        def view(x0, x1): m = solid[:, x0:x1].copy(); return m, grey[:, x0:x1], x0
        mf, gf, xf = view(0, a); ms, gs, xs = view(a, b); mb, gb, xb = view(b, W); ax = C['axis']
        l, r = reach(mf, f-xf); self.wide = np.minimum(l, r); self.fore, self.aft = reach(ms, ax-xs, (cut & self.mask)[:, a:b]); l, r = reach(mb, bk-xb); self.wide_back = np.minimum(l, r)
        calm = lambda e, n: np.convolve(np.pad(e, n, mode='edge'), np.ones(2*n+1)/(2*n+1), 'valid'); self.wide, self.wide_back, self.aft, self.fore = calm(self.wide, 14), calm(self.wide_back, 14), calm(calm(self.aft, 16), 10), calm(self.fore, 5)      # tufts of fur are paint, not shape
        if 'bridge' in C:      # the skull runs on behind the ear
            lo, hi = C['bridge']; q = np.arange(H)
            for n in ('wide', 'wide_back'): e = getattr(self, n); e[lo:hi] = np.interp(q[lo:hi], [lo-1, hi], [e[lo-1], e[hi]])+(q[lo:hi]-lo)*(hi-q[lo:hi])/((hi-lo)/2)**2*C.get('swell', 14)
        rows = np.arange(self.top+12, C['chin']); self.report = {}
        def field(m, g, x0, mid, goal, half, tag, lo, hi):
            """Heights of one view, set so that its middle meets the outline of the other view."""
            def fit(g): near = np.array([np.sort(g[y][m[y]])[-9:].mean() if m[y].sum() > 9 else np.nan for y in range(H)]); ok = rows[~np.isnan(near[rows])]; return spread(np.where(m, np.interp(g, *rise(near[ok], goal[ok])), 0), m, 90)
            cols = np.arange(m.shape[1])+x0-mid; body = m | (self.mask[:, x0:x0+m.shape[1]] & (cols > lo[:, None]) & (cols < hi[:, None])); m = m & (cols > lo[:, None]-3) & (cols < hi[:, None]+3)      # an ear is no edge of the skull
            plain, real = fit(swell(body)*.8+.1), fit(g); gap = np.clip(real-plain, -90, 90); soft = blur(blur(gap, 14), 14); z = plain+C.get('trust', .4)*soft+C.get('relief', .5)*24*np.tanh((gap-soft)/24)      # broad shape from both, fine shape from the depth map
            peak = np.array([np.sort(z[y][m[y]])[-9:].mean() if m[y].sum() > 9 else np.nan for y in range(H)]); hit = ~np.isnan(peak); miss = np.interp(np.arange(H), np.flatnonzero(hit), (goal-peak)[hit]); self.report[tag] = round(float(np.abs(miss[rows]).mean()), 1)
            miss = np.convolve(np.pad(miss, 9, mode='edge'), np.ones(19)/19, 'valid'); level = np.clip((z-half)/np.maximum(8, peak_fill(peak)-half)[:, None], 0, 1); return z+miss[:, None]*level, x0, mid
        def peak_fill(p): h = ~np.isnan(p); return np.interp(np.arange(H), np.flatnonzero(h), p[h])
        self.F = field(mf, gf, xf, f, self.fore, 0, 'front', -self.wide, self.wide); self.S = field(ms, gs, xs, ax, self.wide, 0, 'side', -self.fore, self.aft); self.B = field(mb, gb, xb, bk, self.aft, 0, 'back', -self.wide_back, self.wide_back)
        self.cap = np.full((H, W), 1e4)
        if 'nose' in C: poly, half = C['nose']; self.cap = half+1.6*apart(poly, X, Y)      # muzzle and beak are narrower than the cheeks behind them
    def height(self, view, across, y):
        z, x0, mid = view; return sample(z, np.abs(across)*0+across+mid-x0, y)
    def slopes(self):
        """How openly each view sees each place: 1 straight on, 0 from the edge."""
        self.open = []
        for z, _, _ in (self.F, self.S, self.B): q = blur(z.astype(np.float32), 3); gy, gx = np.gradient(q); self.open.append(1/(1+gx**2+gy**2))
    def radius(self, y, turn):
        """How far the head reaches from its middle line at this row and direction (0 front, pi back). Every view says how deep under its surface a place lies. The one that sees it openly counts most, and the skin is where they agree on zero."""
        r = np.arange(0, 700, 1.5); x, z = r*math.sin(turn), r*math.cos(turn); Y = np.full(r.shape, float(y)); row = int(min(max(y, 0), len(self.wide)-1)); t = self.C.get('band', 26); sx = np.abs(x); total = 0; sure = 0
        w = np.where(z > 0, self.wide[row], (self.wide[row]+self.wide_back[row])/2)
        for v, o, at, deep, edge in ((self.F, 0, (sx, -sx), z, w-sx), (self.B, 2, (sx, -sx), -z, w-sx), (self.S, 1, (-z,), sx, np.minimum(self.fore[row]-z, self.aft[row]+z))):
            h = sum(self.height(v, q, Y) for q in at)/len(at); face = sum(self.height((self.open[o], v[1], v[2]), q, Y) for q in at)/len(at); e = h-deep
            k = np.where(e > t, 0, np.where(e < -t, .5, face+.02)); k, e = np.where(edge < 0, .6, k), np.where(edge < 0, np.maximum(edge*2, -t), e); total = total+k*np.clip(e, -t, t); sure = sure+k
        q = np.where(sure > 0, total/np.maximum(sure, 1e-9), t); q = np.minimum(q, sample(self.cap, self.C['axis']-z, Y)-sx); out = np.flatnonzero(q[1:] < 0)
        if not len(out): return r[-1]
        i = out[0]; return r[i]+1.5*np.clip(q[i]/max(1e-6, q[i]-q[i+1]), 0, 1) if q[i] > 0 else r[i]
    def grid(self, rows, turns):
        self.slopes(); R = np.array([[self.radius(y, t) for t in turns] for y in rows]); near = np.median(np.stack([np.roll(np.pad(R, ((2, 2), (0, 0)), mode='edge'), (i, j), (0, 1))[2:-2] for i in (-2, -1, 0, 1, 2) for j in (-1, 0, 1)]), 0); R = np.where(R < near*.6, near, R)      # a ray that found a gap between two drawings
        flank = np.sin(turns)[None, 1:-1]**2; soft = self.C.get('calm', 1)
        for i in range(4):      # rows are measured one by one: calm the sides more than the profile
            w = .1*soft if i == 0 else 0; v = (.1 if i == 0 else .22*flank)*soft; Q = R.copy(); Q[1:-1, 1:-1] = (1-2*w-2*v)*R[1:-1, 1:-1]+v*(R[:-2, 1:-1]+R[2:, 1:-1])+w*(R[1:-1, :-2]+R[1:-1, 2:]); R = Q
        for mid, edge in ((0, self.fore), (math.pi, self.aft)):      # the middle line is the drawn profile itself
            d = np.abs((turns-mid+math.pi) % (2*math.pi)-math.pi); line = np.interp(rows, np.arange(len(edge)), edge)[:, None]; k = np.exp(-(d/.13)**2)[None]*np.clip(1.6-np.abs(line-R[:, [int(np.argmin(d))]])/25, 0, 1); R = R*(1-k)+line*k
        # Both views must find the eye at the same place of the surface
        C = self.C; x, z = C['eye'][0], C['axis']-C['eye_side'][0]; far = math.hypot(x, z); at = math.atan2(x, z); near = min(range(len(rows)), key=lambda i: abs(rows[i]-C['eye'][1]))
        for sg in (1, -1):
            off = (turns-sg*at+math.pi) % (2*math.pi)-math.pi; o = np.argsort(off); now = np.interp(0, off[o], R[near][o]); self.report['eye'] = round(float(far-now)); high = np.exp(-((np.asarray(rows)-C['eye'][1])/40)**2)[:, None]
            R = R+(far-now)*np.exp(-(off/.30)**2)[None]*high
            # The eye looks out at a slant, so that both drawings see it openly
            face = math.radians(C.get('look', 40)); flat = far*math.cos(at-face)/np.maximum(.3, np.cos(at+sg*off-face)); R = R+np.clip(flat[None]-R, -34, 34)*(np.exp(-(off*far/48)**4)[None]*np.exp(-((np.asarray(rows)-C['eye'][1])/30)**4)[:, None])
        return R
    def colour(self, x, y, z, n):
        """Paint at a place of the surface, from the views it faces."""
        C = self.C; side = np.abs(n[..., 0]); wf = np.clip(n[..., 2]-.15, 0, None)**1.5; wb = np.clip(-n[..., 2]-.15, 0, None)**1.5; ws = np.clip(side-.45, 0, None)**1.5*1.6; out = 0; total = 0
        by_eye = np.exp(-(np.clip(np.abs(y-C['eye'][1])-30, 0, None)/45)**2); by_eye = by_eye*np.clip((z-(C['axis']-C['eye_side'][0])+62)/24, 0, 1)
        by_side = 1. if C.get('look', 40) > 45 else 0.; middle = np.clip((np.abs(x)-C['eye'][0]*.35)/14, 0, 1); by_eye = by_eye*middle      # an eye is never a mix of two drawings
        wf, ws, wb = wf*(1-by_eye)+by_eye*(1-by_side), ws*(1-by_eye)+by_eye*by_side, wb*(1-by_eye)
        ahead = np.clip((z+10)/40, 0, 1); wf, wb, ws = wf+.02*ahead, wb*(1-ahead)+.02*(1-ahead), ws+.004      # what looks down or up belongs to the view in front of it, never to a mix
        lips = C.get('lines'); lips = 0 if not lips else np.clip((y-lips[0][0]+45)/25, 0, 1)*np.clip((lips[-1][0]+25-y)/25, 0, 1)*np.clip((z-20)/40, 0, 1); own = (wf**4/(wf**4+ws**4+1e-9)); wf, ws = wf*(1-lips)+lips*own*(wf+ws), ws*(1-lips)+lips*(1-own)*(wf+ws)      # one drawing paints a lip, never both
        clean = self.clean
        for w, X, may in ((wf, C['front']+x, ahead), (ws, C['axis']-z, 1), (wb, C['back']-x, 1-ahead)):      # the nape never paints the face, nor the face the nape
            ok = sample(self.sure, X, y); w = w*ok+1e-5*ok*may+1e-7*(may+.01); out = out+w[..., None]*sample(clean, X, y); total = total+w
        return out/total[..., None]
    def prepare(self):
        """The painted views without ears and background, and where they can be trusted."""
        near = self.ears.copy()
        for _ in range(9): near[1:-1, 1:-1] |= near[:-2, 1:-1] | near[2:, 1:-1] | near[1:-1, :-2] | near[1:-1, 2:]
        core = self.drawn & ~near; ground = np.median(self.paint[:12, :12].reshape(-1, 3), 0); core[:self.top+70] &= blur(np.abs(self.paint-ground).max(2), 3)[:self.top+70] > .07      # no ground in the crown
        for _ in range(11): core[1:-1, 1:-1] &= core[:-2, 1:-1] & core[2:, 1:-1] & core[1:-1, :-2] & core[1:-1, 2:]
        self.clean = spread(self.paint, core, 110); self.sure = blur(core.astype(np.float32), 5)**2
        if 'ear' in self.C:      # behind the ear: the colour around it with the hair of a place beside it
            Y, X = np.nonzero(near & (np.arange(core.shape[1]) > self.C['split'][0]) & (np.arange(core.shape[1]) < self.C['split'][1])); dx, dy = self.C.get('fur', (60, 230)); x0, x1, y0, y1 = max(0, X.min()-60), X.max()+61, max(0, Y.min()-60), min(core.shape[0], Y.max()+61)
            low = np.dstack([blur(blur(self.clean[y0:y1, x0:x1, c], 16), 16) for c in range(3)]); a, b = np.meshgrid(np.arange(x0, x1)+dx, np.arange(y0, y1)+dy); hair = sample(self.clean, a, b); hair = hair-np.dstack([blur(hair[..., c], 10) for c in range(3)])
            grown = blur(blur(near[y0:y1, x0:x1].astype(np.float32), 7), 4)[..., None]; grown = np.clip(grown*2.2, 0, 1); self.clean[y0:y1, x0:x1] = self.clean[y0:y1, x0:x1]*(1-grown)+np.clip(low+hair, 0, 1)*grown; self.sure[y0:y1, x0:x1] = np.maximum(self.sure[y0:y1, x0:x1], grown[..., 0]*.9)


def spans(poly, n=60):
    """Left and right edge of an outline at n heights from top to bottom."""
    P = np.array(poly, float); lo, hi = P[:, 1].min(), P[:, 1].max(); ys = np.linspace(lo+(hi-lo)*.02, hi-(hi-lo)*.02, n); out = []
    for y in ys:
        q = [a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1]) for a, b in zip(P, np.roll(P, -1, 0)) if (a[1] > y) != (b[1] > y)]; out.append((min(q), max(q)))
    return lo, hi, np.array(out)

def ear(C, sg, n=16):
    """One ear as a dish: rings of (x, y, z) in front and behind, and the middle. At every height the front view gives its place to the side and the side view its place forward."""
    P = np.array(C['ear'], float); P[:, 0] -= C['front']; e = np.linalg.norm(np.roll(P, -1, 0)-P, axis=1); s = np.r_[0, np.cumsum(e)]; q = np.linspace(0, s[-1], n, endpoint=False); W = np.vstack([P, P[:1]])
    x, y = (np.interp(q, s, W[:, k]) for k in (0, 1)); lo, hi, F = spans(P); _, _, S = spans(C['ear_side']); u = np.linspace(0, 1, len(F))
    def lean(x, y):
        t = np.clip((y-lo)/(hi-lo), 0, 1); a, b, c, d = (np.interp(t, u, w) for w in (F[:, 0], F[:, 1], S[:, 0], S[:, 1])); k = np.clip((x-a)/np.maximum(b-a, 8), 0, 1); return C['axis']-(c+(d-c)*k)
    wx, wz = np.diff(F).mean(), np.diff(S).mean(); off = np.array([wz, wx])/math.hypot(wx, wz); cx, cy = x.mean(), y.mean(); size = min(1, math.sqrt(wx*wz)/90); deep = [d*size for d in ((8, 14, -12, -8) if C.get('hang') else (-9, -22, -26, -34))]; root = F[:, 0].min()
    def ring(k, d): X = cx+(x-cx)*k; Y = cy+(y-cy)*k; Z = lean(X, Y); X = np.where((X < root+wx*.25), X-10, X); return np.stack([sg*(X+off[0]*d), Y, Z+off[1]*d], 1)
    one = lambda d: np.array([[sg*(cx+off[0]*d), cy, float(lean(cx, cy))+off[1]*d]])
    return ring(1, 0), ring(.70, deep[0]), one(deep[1]), ring(.72, deep[2]), one(deep[3])


def tubes(h, k, put, faces, uvs, atlas, ground, box):
    """Horns, beard, beak tip, crest feathers and earrings: a skin around a line, painted from the views it faces."""
    C = h.C; A = atlas.shape[0]; x0, y0, w, H = box; jobs = C.get('tubes', []); tall = [max(26, sum(math.dist(a[:3], b[:3]) for a, b in zip(t['at'], t['at'][1:]))/k*1.5) if not t.get('like') else 0 for t in jobs]; z = min(1, (H-6*len(jobs))/max(1, sum(tall))); spots = []
    core = h.mask.copy()
    for _ in range(2): core[1:-1, 1:-1] &= core[:-2, 1:-1] & core[2:, 1:-1] & core[1:-1, :-2] & core[1:-1, 2:]
    full = spread(h.paint, core & h.drawn, 30)
    for t, room in zip(jobs, tall):
        P = np.array([(q[0], q[1], C['axis']-q[2], q[3], q[3] if len(q) < 5 else q[4]) for q in t['at']], float); root = P[0].copy(); root[:3] -= (P[1, :3]-P[0, :3])/np.linalg.norm(P[1, :3]-P[0, :3])*max(P[0, 3:])*(1.3 if t.get('front_paint') else .7 if t.get('root', True) else 0); P = np.vstack([root, P]) if t.get('root', True) else P; n = t.get('sides', 8); T = np.gradient(P[:, :3], axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); m = len(P)
        U = np.cross(T, [0, 0, 1.0]) if t.get('flat') else np.cross(T, [1.0, 0, 0]); U /= np.linalg.norm(U, axis=1, keepdims=True)+1e-9
        for i in range(1, m):
            U[i] = U[i-1]-T[i]*(U[i-1]@T[i]); U[i] /= np.linalg.norm(U[i])
        W = np.cross(T, U); ang = np.arange(n+1)/n*2*np.pi; side = np.abs(U[:, 0:1]); ru, rw = P[:, 3]*side[:, 0]+P[:, 4]*(1-side[:, 0]), P[:, 4]*side[:, 0]+P[:, 3]*(1-side[:, 0])
        ring = lambda i, a: P[i, None, :3]+U[i, None]*(ru[i, None]*np.cos(a))[..., None]+W[i, None]*(rw[i, None]*np.sin(a))[..., None]
        V3 = ring(np.arange(m), ang[None]); 
        if t.get('like') is None:
            th = max(12, int(room*z)); own = np.s_[y0:y0+th, x0:x0+w]; f = np.linspace(0, m-1, th); i = np.minimum(f.astype(int), m-2); a = (f-i)[:, None, None]; g = np.linspace(0, 2*np.pi, w)
            mix = lambda q: q[i]*(1-a[..., 0])+q[i+1]*a[..., 0]; pu, pw, ps = mix(U), mix(W), mix(P); nn = pu[:, None]*np.cos(g)[None, :, None]+pw[:, None]*np.sin(g)[None, :, None]; at = ps[:, None, :3]+nn*(np.minimum(ps[:, 3], ps[:, 4])*.8)[:, None, None]
            wf, wb, ws = np.clip(nn[..., 2]-.1, 0, 1)**2+1e-4, np.clip(-nn[..., 2]-.1, 0, 1)**2+1e-4, np.abs(nn[..., 0])**2*1.4+1e-3; wf, wb = (wf*0, wb*0) if t.get('side_paint') else (wf, wb); wb = wb*0 if t.get('front_paint') else wb
            col = sum(e[..., None]*sample(full, X, at[..., 1]) for e, X in ((wf, C['front']+at[..., 0]), (wb, C['back']-at[..., 0]), (ws, C['axis']-at[..., 2])))/(wf+wb+ws)[..., None]
            atlas[own] = np.clip(col, 0, 1); ground[own] = False; spots.append((y0, th)); y0 += th+6
        else: spots.append(spots[t['like']])
        ty, th = spots[-1]; along = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, :3], axis=0), axis=1))]; along = np.arange(m)/(m-1); uv = lambda i, j: ((x0+1+j/n*(w-2))/A, 1-(ty+1+along[i]*(th-2))/A)
        for sg in ((1, -1) if t.get('pair') else (1,)):
            ids = [[put(sg*V3[i, j, 0], V3[i, j, 1], V3[i, j, 2], t.get('bone')) for j in range(n)] for i in range(m)]; mark = len(faces)
            for i in range(m-1):
                for j in range(n): faces.append([ids[i][j], ids[i][(j+1) % n], ids[i+1][(j+1) % n], ids[i+1][j]]); uvs.append([uv(i, j), uv(i, j+1), uv(i+1, j+1), uv(i+1, j)])
            for i in (0, m-1):
                if max(P[i, 3], P[i, 4]) > 1: faces.append(list(ids[i])); uvs.append([uv(i, j) for j in range(n)])
            yield mark, len(faces)


def match(name, front, eye, low):
    """How many times larger the head picture is than the head in the full picture, and the row of the eye there: laid over each other by their outlines."""
    C = HEADS[name]; big = figure(read(root/f'concept/people/{C["pic"]}_head.webp'), .05)[:, :C['split'][0]].astype(np.float32); rows = np.flatnonzero(front.any(1)); cols = np.arange(eye[0]-90, eye[0]+91); top = max(0, rows[0]-6); Y, X = np.mgrid[top:low, cols[0]:cols[-1]+1]; small = front[top:low, cols[0]:cols[-1]+1]
    def same(k, x, y): q = sample(big, C['front']+(X-x)*k, C['eye'][1]+(Y-y)*k) > .5; q &= C['eye'][1]+(Y-y)*k > 0; return (q & small).sum()/(q | small).sum()
    k = C['eye'][0]/eye[1]; best = max((same(a, eye[0]+b, eye[2]+c), a, eye[0]+b, eye[2]+c) for a in np.arange(k*.7, k*1.35, .1) for b in (-2, 0, 2) for c in range(-10, 11, 2)); best = max((same(a, best[2]+b, best[3]+c), a, best[2]+b, best[3]+c) for a in np.arange(best[1]-.1, best[1]+.11, .03) for b in (-1, 0, 1) for c in (-1.5, -1, -.5, 0, .5, 1, 1.5))
    print('MATCH', name, 'heads agree', round(float(best[0]), 3), 'size', round(float(best[1]), 2), 'eye row', eye[2], '->', round(best[3], 1)); return best[1], best[3], best[2]


def build(name, old, scale, place, weight, atlas, ground, verts, wts, faces, uvs, box, socket=None):
    """Add the head to a person. old = (middle, eye row, how many times larger the head picture is) in the full picture.
    place(x, row, forward) gives the point in metres, forward still in head pixels divided by the size ratio. weight(x, row) its bones. box = free part of the atlas (x, y, w, h). socket: opening of the clothes as (row where the neck starts, row of the opening, half width, front, back), forward like place."""
    h = Head(name); h.prepare(); C = h.C; k, at_eye = old[2], old[1]; A = atlas.shape[0]; row = lambda y: at_eye+(y-C['eye'][1])/k; bx, by, bw, bh = box
    rows = np.r_[h.top+np.array([1, 5, 14, 30]), np.linspace(h.top+52, C['chin']-14, 26), C['chin']-3, C['chin']+10, np.linspace(C['chin']+10, C['low'], 2+max(1, int((C['low']-C['chin']-10)/70)))[1:]]; turns = np.radians(ROUND); turns = np.r_[turns, 2*np.pi-turns[1:-1][::-1]]
    R = h.grid(rows, turns); R[-1] *= .8; q = min(8, len(rows)-1); dome = R[q]*np.sqrt(np.clip(1-((rows[q]-rows[:q])/(rows[q]-h.top))**2, 0, 1))[:, None]; R[:q] = np.where(np.arange(q)[:, None] < 3, dome, np.maximum(R[:q], dome*.97)); X, Z, Y = R*np.sin(turns), R*np.cos(turns), np.repeat(rows[:, None], len(turns), 1)
    if socket:      # nape and sides go down into the clothes, whatever way the neck leans in the head picture. The throat stays as drawn.
        y0, y1, a, f, b = socket; at = row(rows); t = np.clip((at-y0)/(y1-y0), 0, 1)[:, None]; t = t*t*(3-2*t); X = X*(1-t)+t*np.clip(X, -a*k*.92, a*k*.92); t = t*np.clip((.1-np.cos(turns))/.5, 0, 1); deep = 1-.14*np.clip((at-y1)/12, 0, 1)[:, None]; X = X*(1-t)+t*np.sin(turns)*np.minimum(a*k, np.abs(X).max(1, keepdims=True))*deep; Z = Z*(1-t)+t*((f+b)/2+(f-b)/2*np.cos(turns)*deep)*k
    P = np.stack([X, -Y, Z], 2)
    N = np.cross(np.roll(P, -1, 1)-np.roll(P, 1, 1), np.gradient(P, axis=0)); N /= np.linalg.norm(N, axis=2, keepdims=True)+1e-9; N = N if (N[..., 0]*X+N[..., 2]*Z).mean() > 0 else -N
    n, m = R.shape; more = 84 if C.get('tubes') else 0; own = bw-(236 if 'ear' in C else 0)-more; first = len(faces)
    def put(x, y, z, w=None): verts.append(V(place(x/k, row(y), z/k))); wts.append(w or weight(x/k, row(y), z/k)); return len(verts)-1
    # The sheet gives each column and row the room its surface needs. Its cut runs down the back of the head.
    order = np.r_[np.arange(len(ROUND)-1, m), np.arange(0, len(ROUND))]; order[-1] = len(ROUND)-1; wide = np.linalg.norm(np.diff(P[:, order], axis=1), axis=2)[6:-6].mean(0); tall = np.linalg.norm(np.diff(P, axis=0), axis=2)[:, :6].mean(1)
    U, T = (np.r_[0, np.cumsum(q)]/q.sum() for q in (wide+6, tall+3)); base = len(verts)
    for i in range(n):
        for j in range(m): put(X[i, j], Y[i, j], Z[i, j])
    spot = lambda i, c: ((bx+U[c]*(own-1)+.5)/A, 1-(by+T[i]*(bh-1)+.5)/A)
    for i in range(n-1):
        for c in range(m):
            j, l = order[c], order[c+1]; q = [(i, j, c), (i+1, j, c), (i+1, l, c+1), (i, l, c+1)]; faces.append([base+a*m+b for a, b, _ in q]); uvs.append([spot(a, e) for a, _, e in q])
    put(0, h.top, float(P[0, :, 2].mean())); crown = len(verts)-1
    for c in range(m): j, l = order[c], order[c+1]; faces.append([base+j, base+l, crown]); uvs.append([spot(0, c), spot(0, c+1), spot(0, c)])
    def over(axis_pos, count):      # atlas pixel to grid cell
        q = np.linspace(0, 1, count); i = np.clip(np.searchsorted(axis_pos, q, 'right')-1, 0, len(axis_pos)-2); return i, (q-axis_pos[i])/(axis_pos[i+1]-axis_pos[i])
    i, a = over(T, bh); c, b = over(U, own); a, b = a[:, None, None], b[None, :, None]; g = lambda q: (q[i][:, order[c]]*(1-b)+q[i][:, order[c+1]]*b)*(1-a)+(q[i+1][:, order[c]]*(1-b)+q[i+1][:, order[c+1]]*b)*a
    p, nn = g(P), g(N); atlas[by:by+bh, bx:bx+own] = np.clip(h.colour(p[..., 0], -p[..., 1], p[..., 2], nn), 0, 1); ground[by:by+bh, bx:bx+own] = False
    if 'ear' in C:
        ex, ew, eh = bx+own+8, 228, bh//2-4; side = np.array(C['ear_side'], float); back = np.array(C['ear'], float); back[:, 0] = C['back']-(back[:, 0]-C['front'])       # the ear on the right in front is on the left from behind
        core = h.mask.copy()
        for _ in range(4): core[1:-1, 1:-1] &= core[:-2, 1:-1] & core[2:, 1:-1] & core[1:-1, :-2] & core[1:-1, 2:]
        full = spread(h.paint, core & h.drawn, 40); rects = []
        for u, q in enumerate((side, back)):
            lo, hi = q.min(0)-6, q.max(0)+6; ty = by+u*(eh+8); gx, gy = np.meshgrid(lo[0]+(np.arange(ew)+.5)/ew*(hi[0]-lo[0]), lo[1]+(np.arange(eh)+.5)/eh*(hi[1]-lo[1])); atlas[ty:ty+eh, ex:ex+ew] = sample(full, gx, gy); ground[ty:ty+eh, ex:ex+ew] = False; rects.append((lo, hi, ty))
        def paint(u, p, ref):       # the rim of the ear lands on the painted rim
            lo, hi, ty = rects[u]; x = C['axis']-p[2] if u == 0 else C['back']-abs(p[0]); q = (min(max(x, lo[0]+8), hi[0]-8), min(max(p[1], lo[1]+8), hi[1]-8)); return ((ex+(q[0]-lo[0])/(hi[0]-lo[0])*ew)/A, 1-(ty+(q[1]-lo[1])/(hi[1]-lo[1])*eh)/A)
        for sg, sd in ((1, 'L'), (-1, 'R')):
            rim, f1, f0, b1, b0 = ear(C, sg); start = len(verts); every = np.vstack([rim, f1, f0, b1, b0]); q = len(rim); mark = len(faces)
            for v in every: put(*v, {'Ear'+sd: 1})
            for u, ring, mid in ((0, q, 2*q), (1, 2*q+1, 3*q+1)):
                for e in range(q):
                    d = (e+1) % q
                    for f in ([e, d, ring+d, ring+e], [ring+e, ring+d, mid]):
                        f = f if (u == 0) == (sg > 0) else f[::-1]; faces.append([start+o for o in f]); uvs.append([paint(u, every[o], None) for o in f])
            c0 = sum((verts[start+o] for o in range(len(every))), V())/len(every); s0 = sum((verts[f[0]]-c0).dot((verts[f[1]]-c0).cross(verts[f[2]]-c0)) for f in faces[mark:])
            if s0 < 0:
                for o in range(mark, len(faces)): faces[o] = faces[o][::-1]; uvs[o] = uvs[o][::-1]
    if more:
        for a, b in tubes(h, k, put, faces, uvs, atlas, ground, (bx+bw-76, by, 76, bh)):
            c0 = {}; s0 = 0
            for f in faces[a:b]:
                for o in f: c0[o] = verts[o]
            c0 = sum(c0.values(), V())/len(c0)
            for f in faces[a:b]:
                for i in range(1, len(f)-1): s0 += (verts[f[0]]-c0).dot((verts[f[i]]-c0).cross(verts[f[i+1]]-c0))
            if s0 < 0:
                for o in range(a, b): faces[o] = faces[o][::-1]; uvs[o] = uvs[o][::-1]
    mid = sum((verts[base+o] for o in range(n*m)), V())/(n*m)
    if sum((verts[f[0]]-mid).dot((verts[f[1]]-mid).cross(verts[f[2]]-mid)) for f in faces[first:first+(n-1)*m]) < 0:
        for o in range(first, first+n*m): faces[o] = faces[o][::-1]; uvs[o] = uvs[o][::-1]
    print('HEAD', name, 'size', round(k, 2), 'depth map off by', h.report, 'px, outlines agree', h.fit, 'triangles', sum(len(f)-2 for f in faces[first:]))
    eye = int(np.argmin(np.abs(rows-C['eye'][1]))); return h, k, {sg: spot(eye, int(np.argmin([abs(X[eye, order[c]]-sg*C['eye'][0])+(9e9 if Z[eye, order[c]] < 0 else 0) for c in range(m+1)]))) for sg in (1, -1)}
