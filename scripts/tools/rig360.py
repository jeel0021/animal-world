"""A photo rig without a camera. It looks at a finished model from many sides, and wraps the paintings and depth maps made from those sides back round it.
The points keep their number, bones and place on the sheet, so every animation goes on working.
Points are metres: x to the model's left, y backwards, z up. One entry per view: turn in degrees round the model (0 front, 90 its left side), height in degrees."""
import json, math
from pathlib import Path
import numpy as np

TWELVE = [(0, 0), (90, 0), (180, 0), (270, 0), (45, 0), (135, 0), (225, 0), (315, 0), (0, 90), (0, -90), (45, 40), (225, 40)]
TWENTY = [(a, 0) for a in range(0, 360, 45)]+[(a, 35) for a in range(0, 360, 45)]+[(0, 90), (0, -90), (45, -35), (225, -35)]


def turned(turn, high):
    """Rows: to the right of the picture, away from the eye, up in the picture."""
    a, h = math.radians(-turn), math.radians(high); z = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]); x = np.array([[1, 0, 0], [0, math.cos(h), -math.sin(h)], [0, math.sin(h), math.cos(h)]]); return x @ z

def blur(a, r):
    for ax in (0, 1):
        q = np.pad(a, [(r+1, r) if i == ax else (0, 0) for i in range(a.ndim)], mode='edge'); c = np.cumsum(q, axis=ax, dtype=np.float64); n = a.shape[ax]; a = (np.take(c, range(2*r+1, 2*r+1+n), ax)-np.take(c, range(n), ax))/(2*r+1)
    return a

def sample(a, x, y):
    x = np.clip(x, 0, a.shape[1]-1.01); y = np.clip(y, 0, a.shape[0]-1.01); i, j = x.astype(int), y.astype(int); u, v = x-i, y-j
    if a.ndim == 3: u, v = u[..., None], v[..., None]
    return (a[j, i]*(1-u)+a[j, i+1]*u)*(1-v)+(a[j+1, i]*(1-u)+a[j+1, i+1]*u)*v

def grow(p, m, n):
    """Carry paint n steps past its edge."""
    p, m = p.copy(), m.copy()
    for _ in range(n):
        q = np.pad(p*m[..., None], ((1, 1), (1, 1), (0, 0))); k = np.pad(m.astype(np.float32), 1); t = q[:-2, 1:-1]+q[2:, 1:-1]+q[1:-1, :-2]+q[1:-1, 2:]; c = k[:-2, 1:-1]+k[2:, 1:-1]+k[1:-1, :-2]+k[1:-1, 2:]; new = ~m & (c > 0); p[new] = t[new]/c[new][:, None]; m |= new
    return p

def raster(tri, w, h, values=None):
    """Triangles in pixels. With one value per corner: the nearest one (largest) and which triangle it was."""
    near = np.full((h, w), -np.inf); who = np.full((h, w), -1)
    for n, t in enumerate(tri):
        x0, y0 = np.floor(t.min(0)).astype(int); x1, y1 = np.ceil(t.max(0)).astype(int)+1; x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, w), min(y1, h)
        if x1 <= x0 or y1 <= y0: continue
        a, b, c = t; d = (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
        if abs(d) < 1e-9: continue
        X, Y = np.meshgrid(np.arange(x0, x1)+.0, np.arange(y0, y1)+.0); u = ((X-a[0])*(c[1]-a[1])-(Y-a[1])*(c[0]-a[0]))/d; v = ((b[0]-a[0])*(Y-a[1])-(b[1]-a[1])*(X-a[0]))/d; z = values[n][0]*(1-u-v)+values[n][1]*u+values[n][2]*v if values is not None else 0*X
        s = np.s_[y0:y1, x0:x1]; ok = (u >= -.02) & (v >= -.02) & (u+v <= 1.02) & (z > near[s]); near[s] = np.where(ok, z, near[s]); who[s] = np.where(ok, n, who[s])
    return near, who


def figure(paint):
    """What is painted, without the studio ground: ground is all that can be reached from the edge without crossing something that differs from it. An uneven ground does no harm."""
    p = blur(paint, 1)[::2, ::2]; h, w = p.shape[:2]; Y, X = np.mgrid[:h, :w]/max(h, w); M = np.stack([X, Y, X*0+1], 2); rim = np.zeros((h, w), bool); rim[:6] = rim[-6:] = True; rim[:, :6] = rim[:, -6:] = True; top = np.median(p[:8].reshape(-1, 3), 0); use = rim & (np.abs(p-top).max(2) < .08); ground = M @ np.linalg.lstsq(M[use], p[use], rcond=None)[0]
    l = p.mean(2); rough = np.sqrt(np.maximum(blur(l*l, 2)-blur(l, 2)**2, 0)); free = (np.abs(p-ground).max(2) < .05) & (rough < .025); out = rim & free
    while True:
        q = np.pad(out, 1); new = free & (q[1:-1, 1:-1] | q[:-2, 1:-1] | q[2:, 1:-1] | q[1:-1, :-2] | q[1:-1, 2:])
        if new.sum() == out.sum(): break
        out = new
    m = np.repeat(np.repeat(blur((~out).astype(np.float32), 2) > .6, 2, 0), 2, 1); return m[:paint.shape[0], :paint.shape[1]]

def lay(mask, body, at, loose=.16):
    """Lay a drawn outline on the outline of the model: width, height and place. Returns the four numbers and how well they agree."""
    h, w = body.shape; Y, X = np.mgrid[:h, :w]*2.; m = mask.astype(np.float32)
    def ends(q): return [np.percentile(np.nonzero(q)[k], c) for k in (1, 0) for c in (.5, 99.5)]
    a, b = [2*v for v in ends(body)], ends(mask); k = [np.clip((b[2*i+1]-b[2*i])/(a[2*i+1]-a[2*i]), 1-loose, 1+loose) for i in (0, 1)]; first = np.array(k+[(b[2*i]+b[2*i+1])/2-at[i]-((a[2*i]+a[2*i+1])/2-at[i])*k[i] for i in (0, 1)])
    def same(f): q = sample(m, at[0]+f[2]+(X-at[0])*f[0], at[1]+f[3]+(Y-at[1])*f[1]) > .5; return (q & body).sum()/max(1, (q | body).sum())
    best, f = max(((same(g), g) for g in (first, np.array([1., 1., 0, 0]))), key=lambda t: t[0]); step = np.array([.03, .03, 8, 8.])
    while step[2] > .5:
        moved = False
        for i in range(4):
            for sg in (1, -1):
                g = f.copy(); g[i] += sg*step[i]; g[:2] = np.clip(g[:2], 1-loose, 1+loose); v = same(g)
                if v > best+1e-5: best, f, moved = v, g, True
        if not moved: step /= 2
    return f, float(best)

def inner(m, n):
    m = m.copy()
    for _ in range(n): m[1:-1, 1:-1] &= m[:-2, 1:-1] & m[2:, 1:-1] & m[1:-1, :-2] & m[1:-1, 2:]
    return m


class View:
    """One painted side. mid is the point of the model in the middle of the picture, px how many pixels one metre takes. The painting and its depth map are laid on the model each by itself, because they never agree exactly."""
    def __init__(self, paint, depth, turn, high, mid, px, ground=None):
        self.paint, self.grey, self.R, self.mid, self.px, self.turn, self.high = paint, depth, turned(turn, high), np.array(mid), px, turn, high; h, w = paint.shape[:2]; self.at = np.array([w/2-.5, h/2-.5]); self.mask = figure(paint); self.fit = self.fit_depth = np.array([1., 1., 0, 0]); self.bent = None
    def see(self, P):
        q = (P-self.mid) @ self.R.T; return self.at[0]+q[..., 0]*self.px, self.at[1]-q[..., 2]*self.px, -q[..., 1]
    def placed(self, x, y, depth=False):
        f = self.fit_depth if depth else self.fit
        if self.bent is not None and not depth: d = sample(self.bent, x/4, y/4); x, y = x+d[..., 0], y+d[..., 1]
        return self.at[0]+f[2]+(x-self.at[0])*f[0], self.at[1]+f[3]+(y-self.at[1])*f[1]
    def look(self, P, F):
        """What of the model this view sees, and how well the painting lies on it."""
        x, y, z = self.see(P); h, w = self.mask.shape; self.near, self.who = raster(np.stack([x, y], 1)[F]/2, w//2, h//2, z[F]); body = self.near > -np.inf; self.bent = None
        self.fit, self.same = lay(self.mask, body, self.at); self.sure = blur(inner(self.mask, 5).astype(np.float32), 4)**2; self.clean = grow(self.paint, inner(self.mask, 5), 24)
        if self.grey is not None: m = self.grey > .04; self.fit_depth, self.same_depth = lay(m, body, self.at); self.sure_depth = blur(inner(m, 5).astype(np.float32), 4)**2
    def bend(self, P, F, UV, atlas, good, far=6):
        """Pull the painting so that what is drawn lies on the same thing on the sheet: eye on eye, stripe on stripe. good: how far the sheet can be trusted at each corner of the model."""
        who = self.who[::2, ::2]; j, i = np.nonzero(who >= 0); n = who[j, i]; x, y, _ = self.see(P); t = np.stack([x, y], 1)[F[n]]; X, Y = i*4., j*4.; a, b, c = t[:, 0], t[:, 1], t[:, 2]; d = (b[:, 0]-a[:, 0])*(c[:, 1]-a[:, 1])-(b[:, 1]-a[:, 1])*(c[:, 0]-a[:, 0]); d = np.where(np.abs(d) < 1e-9, 1e-9, d)
        u = np.clip(((X-a[:, 0])*(c[:, 1]-a[:, 1])-(Y-a[:, 1])*(c[:, 0]-a[:, 0]))/d, 0, 1); v = np.clip(((b[:, 0]-a[:, 0])*(Y-a[:, 1])-(b[:, 1]-a[:, 1])*(X-a[:, 0]))/d, 0, 1); k = np.stack([1-u-v, u, v], 1); uv = (UV[n]*k[..., None]).sum(1); A = atlas.shape[0]; have = np.zeros(who.shape); trust = have.copy(); have[j, i] = sample(blur(atlas.mean(2), 3), uv[:, 0]*A-.5, (1-uv[:, 1])*A-.5); trust[j, i] = np.clip((good[F[n]]*k).sum(1), 0, 1)**2
        J, I = np.mgrid[:who.shape[0], :who.shape[1]]; ink = blur(self.clean.mean(2), 3); r = 8; mass = blur(trust, r)+1e-6; ma = blur(trust*have, r)/mass; va = blur(trust*have*have, r)/mass-ma*ma; best = np.full(who.shape, -1.); move = np.zeros(who.shape+(2,)); self_ = None
        for dy in range(-far, far+1):
            for dx in range(-far, far+1):
                q = sample(ink, *self.placed((I+dx)*4., (J+dy)*4.)); mb = blur(trust*q, r)/mass; vb = blur(trust*q*q, r)/mass-mb*mb; c = (blur(trust*have*q, r)/mass-ma*mb)/np.sqrt(np.maximum(va*vb, 1e-8))-.004*(dx*dx+dy*dy)**.5
                if dx == dy == 0: self_ = c
                new = c > best; best[new] = c[new]; move[new] = (dx*4, dy*4)
        w = np.clip((best-.35)/.3, 0, 1)*np.clip((best-self_)/.05, 0, 1)*np.clip(mass/.15, 0, 1); full = blur(w+.08, 6); self.bent = blur(move*w[..., None], 6)/full[..., None]; self.pulled = float(np.linalg.norm(self.bent, axis=2)[who >= 0].mean())
    def facing(self, P, N, slack=.012):
        """How straight this view looks at a place: 0 when it is hidden or turned away."""
        x, y, z = self.see(P); c = -(N @ self.R[1]); hw = self.near.shape; i = np.clip(np.rint(x/2).astype(int), 0, hw[1]-1); j = np.clip(np.rint(y/2).astype(int), 0, hw[0]-1); return np.where(z > self.near[j, i]-slack, np.clip(c, 0, 1), 0)


class Side(View):
    """A side without a picture: only to know what can be seen from there."""
    def __init__(self, turn, high, P, F, px=500):
        self.R, self.px = turned(turn, high), px; self.mid = (P.min(0)+P.max(0))/2; q = (P-self.mid) @ self.R.T; h, w = (int(np.abs(q[:, i]).max()*2*px)+20 for i in (2, 0)); self.at = np.array([w/2-.5, h/2-.5]); x, y, z = self.see(P); self.near, self.who = raster(np.stack([x, y], 1)[F]/2, w//2+1, h//2+1, z[F])

def normals(P, F):
    n = np.cross(P[F[:, 1]]-P[F[:, 0]], P[F[:, 2]]-P[F[:, 0]]); out = np.zeros_like(P)
    for k in range(3): np.add.at(out, F[:, k], n)
    return out/(np.linalg.norm(out, axis=1, keepdims=True)+1e-12)

def rise(g, z):
    """A rising curve from grey to nearness, through all places both know."""
    o = np.argsort(g); g, z = g[o], z[o]; b = np.array_split(np.arange(len(g)), 16); gs = np.array([g[q].mean() for q in b]); zs = np.array([np.median(z[q]) for q in b])
    for _ in range(60): d = np.diff(zs) < 0; m = (zs[:-1]+zs[1:])/2; zs[:-1][d] = m[d]; zs[1:][d] = m[d]
    return gs, zs

def shape(P, F, views, hold=None, reach=.012, rounds=2):
    """Move every point to the height the depth maps agree on, at most `reach` metres. hold: 0 moves freely, 1 stays."""
    P = P.copy(); start = P.copy(); hold = np.zeros(len(P)) if hold is None else hold; E = np.unique(np.sort(np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0); deg = np.bincount(E.ravel(), minlength=len(P))[:, None]
    key = {}; twin = np.array([key.setdefault(tuple(q), n) for n, q in enumerate(np.round(P, 5))])      # points at one place move together
    for _ in range(rounds):
        N = normals(P, F); T = np.zeros_like(N); np.add.at(T, twin, N); N = T[twin]; N /= np.linalg.norm(N, axis=1, keepdims=True)+1e-12; move = np.zeros(len(P)); sure = np.full(len(P), .15)
        for v in views:
            if v.grey is None: continue
            x, y, z = v.see(P); c = v.facing(P, N); q = v.placed(x, y, True); g = sample(v.grey, *q); ok = (c > .45) & (sample(v.sure_depth, *q) > .8)
            if ok.sum() < 60: continue
            gs, zs = rise(g[ok], z[ok]); gap = np.interp(g, gs, zs)-z; w = np.where(ok, c**3, 0); move += w*np.clip(gap, -reach, reach)*c; sure += w
        d = (move/sure)[:, None]; own = np.zeros((len(P), 1)); many = np.zeros((len(P), 1)); np.add.at(own, twin, d); np.add.at(many, twin, 1); d = (own/many)[twin]
        for _ in range(3): t = np.zeros_like(d); np.add.at(t, E[:, 0], d[E[:, 1]]); np.add.at(t, E[:, 1], d[E[:, 0]]); d = .5*d+.5*t/np.maximum(deg, 1)
        d = (np.bincount(twin, d[:, 0], len(P))/np.maximum(1, np.bincount(twin, minlength=len(P))))[twin][:, None]; P = P+N*d*(1-hold)[:, None]
    far = P-start; n = np.linalg.norm(far, axis=1, keepdims=True); return start+far*np.minimum(1, reach/np.maximum(n, 1e-9))

def cover(P, F, UV, atlas, views, known=((0, 0), (90, 0), (180, 0), (270, 0)), keep=None, only=None, better=.12, soft=.3, straight=False):
    """Paint every place of the sheet from the view that looks straightest at it.
    known: sides whose paint is on the sheet already, kept where they look better. keep(points): 1 where the old paint must stay, such as an eye or a mouth, so that nothing is drawn twice. only: faces allowed. straight: the thing has real straight lines, such as a shutter or a striped shirt, so lines are no fault."""
    A = atlas.shape[0]; pick = np.arange(len(F)) if only is None else np.flatnonzero(only); tri = np.stack([UV[pick][..., 0]*A-.5, (1-UV[pick][..., 1])*A-.5], 2); _, who = raster(tri, A, A, np.zeros((len(pick), 3))); y, x = np.nonzero(who >= 0); n = who[y, x]; t = tri[n]; f = F[pick][n]
    a, b, c = t[:, 0], t[:, 1], t[:, 2]; d = (b[:, 0]-a[:, 0])*(c[:, 1]-a[:, 1])-(b[:, 1]-a[:, 1])*(c[:, 0]-a[:, 0]); u = ((x-a[:, 0])*(c[:, 1]-a[:, 1])-(y-a[:, 1])*(c[:, 0]-a[:, 0]))/d; v = ((b[:, 0]-a[:, 0])*(y-a[:, 1])-(b[:, 1]-a[:, 1])*(x-a[:, 0]))/d; w = np.clip(np.stack([1-u-v, u, v], 1), 0, 1); w /= w.sum(1, keepdims=True)
    N = normals(P, F); at = (P[f]*w[..., None]).sum(1); nn = (N[f]*w[..., None]).sum(1); nn /= np.linalg.norm(nn, axis=1, keepdims=True)+1e-9; flatn = np.cross(P[f[:, 1]]-P[f[:, 0]], P[f[:, 2]]-P[f[:, 0]]); flatn /= np.linalg.norm(flatn, axis=1, keepdims=True)+1e-12; old = np.zeros(len(at))
    for k in known: s = Side(*k, P, F); old = np.maximum(old, np.minimum(s.facing(at, nn), s.facing(at, flatn)))      # the true slope of the face: a ledge under a jaw is drawn out even when its corners look round
    cloth = (who >= 0).astype(np.float32); have = atlas[y, x]
    held = np.minimum(1, keep(at)*4) if keep else np.zeros(len(at))
    if not straight: old *= 1-drawn(atlas)[y, x]*(1-held)      # drawn-out paint is no paint
    def flat(q, r=5):      # calm a value over the sheet, never across its empty ground
        m = np.zeros((A, A)+q.shape[1:], np.float32); m[y, x] = q; c = blur(cloth, r); return (blur(m, r)/np.maximum(c, 1e-4).reshape(A, A, *[1]*(q.ndim-1)))[y, x]
    top = np.zeros(len(at))
    for q in views: q.spot = q.placed(*q.see(at)[:2]); q.score = flat(np.minimum(q.facing(at, nn), q.facing(at, flatn))*np.minimum(1, sample(q.sure, *q.spot))); top = np.maximum(top, q.score)
    low = np.zeros((len(at), 3)); fine = low.copy(); wl = np.zeros(len(at)); wf = wl.copy()
    for q in views:
        ink = sample(q.clean, *q.spot); both = (q.score > .6) & (old > .6); gain = np.clip(have[both].mean(0)/np.maximum(ink[both].mean(0), .02), .8, 1.25) if both.sum() > 400 else 1; ink = ink*gain; soft_ = flat(ink, 9); k = np.where(q.score > SEEN, np.exp((q.score-top)/.12), 0); low += k[:, None]*soft_; wl += k; k = np.where(q.score > SEEN, np.exp((q.score-top)/.02), 0); fine += k[:, None]*(ink-soft_); wf += k      # colour flows from view to view, hair and seams come from one view alone
    part = np.clip((top-flat(old)-better)/soft, 0, 1)*(wf > 0); part = part*part*(3-2*part); part = part*(1-keep(at)) if keep else part; calm = flat(have, 9); low /= np.maximum(wl, 1e-9)[:, None]; fine /= np.maximum(wf, 1e-9)[:, None]; sharp = np.clip((part-.5)*5+.5, 0, 1); atlas = atlas.copy(); done = np.clip(calm+(low-calm)*part[:, None]+(have-calm)*(1-sharp)[:, None]+fine*sharp[:, None], 0, 1); atlas[y, x] = done
    best = np.maximum(flat(old)*(1-part), top*part); best = np.maximum(best, held); atlas = clean(atlas, who, y, x, best, held, straight); return atlas, float((part > .5).mean()), float((best < POOR).mean())

DEBUG = None
POOR = .34     # looked at flatter than 20 degrees, paint is drawn out into stripes
SEEN = .3      # a view paints only what it sees openly: at its rim it may show an eye that belongs elsewhere

def stripes(a, r=5):
    """How much a place looks like drawn-out paint: all lines run one way and nothing changes along them. 0 to 1."""
    l = a.mean(2) if a.ndim == 3 else a; gx = np.zeros_like(l); gy = gx.copy(); gx[:, 1:-1] = (l[:, 2:]-l[:, :-2])/2; gy[1:-1] = (l[2:]-l[:-2])/2; xx, yy, xy = (blur(q, r) for q in (gx*gx, gy*gy, gx*gy)); s = np.sqrt((xx-yy)**2+4*xy*xy); return np.where(xx+yy > 2e-5, s/(xx+yy+1e-9), 0)

def drawn(a):
    """0 for real paint, 1 for paint drawn out into stripes. Measured on fur: real fur stays below .93, stripes lie above .97."""
    return np.clip((stripes(a)-.94)/.03, 0, 1)

def clean(atlas, who, y, x, best, held, straight=False, tile=56):
    """The noise filter. Places no side saw openly, and drawn-out stripes, lose their false detail: colour flows in from around them, and real grain is cloned from a good place near by."""
    A = atlas.shape[0]; cloth = who >= 0; need = np.zeros((A, A)); need[y, x] = np.clip((POOR+.08-best)/.16, 0, 1); bad = np.zeros((A, A)); bad[y, x] = 0 if straight else drawn(atlas)[y, x]; hold = np.zeros((A, A)); hold[y, x] = held
    need = np.clip(blur(np.maximum(need, bad), 3)*1.8, 0, 1)*cloth*(1-hold)
    rim = np.zeros((A, A)); rim[y, x] = best < POOR; need = np.maximum(need, np.clip(blur(blur(rim, 6), 6)*3-.35, 0, 1)*cloth*(1-hold))      # the last hairs before a bare place are mixed with the ground of the studio
    good = cloth & (need < .05)
    if DEBUG: np.savez_compressed(DEBUG, atlas=atlas, line=stripes(atlas), need=need, hold=hold)
    if not good.any() or not (need > .05).any(): return atlas
    w = good.astype(np.float64); tone = np.zeros_like(atlas); mass = np.zeros((A, A))
    for r in (3, 6, 14, 30, 60): k = blur(blur(w, r), r); c = blur(blur(atlas*w[..., None], r), r); f = np.clip(1-mass, 0, 1)*np.clip(k/.3, 0, 1); tone += c/np.maximum(k, 1e-6)[..., None]*f[..., None]; mass += f
    tone = blur(tone/np.maximum(mass, 1e-6)[..., None], 3); own = np.maximum(blur(w, 5), 1e-3)[..., None]; grain = atlas-blur(atlas*w[..., None], 5)/own
    fine = blur((grain.mean(2)**2)*w, 10); plain = ~good | (hold > 0) | ~inner(cloth, 2); lack = blur(plain.astype(np.float64), tile//2); score = np.zeros((A, A)); new = np.zeros_like(atlas); h = tile//2; dip = np.minimum(np.arange(tile), np.arange(tile)[::-1])+1.; win = np.minimum.outer(dip, dip)**4; steps = [(dj, di) for dj in range(-220, 221, 11) for di in range(-220, 221, 11)]; steps = np.array(steps); soft = blur(tone, 6); used = np.zeros((A, A)); rich = max(float(np.percentile(fine[good], 60)), 1e-6)      # hair as strong as on the well painted places, and no place cloned twice
    for cy in range(h, A-h+1, h):
        for cx in range(h, A-h+1, h):
            spot = np.s_[cy-h:cy+h, cx-h:cx+h]
            if need[spot].max() < .05: continue
            q = steps+(cy, cx); q = q[((q >= h) & (q <= A-h-1)).all(1)]; cost = lack[q[:, 0], q[:, 1]]*6+np.abs(soft[q[:, 0], q[:, 1]]-soft[cy, cx]).sum(1)*1.2+np.hypot(*(q-(cy, cx)).T)*.001-np.minimum(fine[q[:, 0], q[:, 1]]/rich, 1)*1.2+used[q[:, 0], q[:, 1]]; b, a = q[np.argmin(cost)]; used[max(0, b-h):b+h, max(0, a-h):a+h] += .7; part = np.s_[b-h:b+h, a-h:a+h]; g = win*(~plain[part]*1.+1e-3); score[spot] += g; new[spot] += grain[part]*good[part][..., None]*g[..., None]
    fill = np.clip(tone+new/np.maximum(score, 1e-9)[..., None], 0, 1); k = (need*(mass > .05))[..., None]; return atlas*(1-k)+fill*k

def unseen(P, F, views, slant=.34):
    """Part of the surface that no view shows openly."""
    c = P[F].mean(1); n = np.cross(P[F[:, 1]]-P[F[:, 0]], P[F[:, 2]]-P[F[:, 0]]); area = np.linalg.norm(n, axis=1); n = n/(area[:, None]+1e-12); best = np.max([v.facing(c, n) for v in views], 0); return float(area[best < slant].sum()/area.sum())
