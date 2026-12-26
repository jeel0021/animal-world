"""One hand for every body: the shape, the finger marks in a painted picture, and the join to the forearm."""
import math
import numpy as np
from mathutils import Vector as V
from rig import FINGERS

NAMES = ('Thumb', 'Index', 'Middle', 'Ring', 'Pinky')


def mix(a, b, t):
    t = max(0, min(1, t))
    return {a: 1-t, b: t} if a != b else {a: 1}


def shape(S, P, sd, vert, face, paint, blunt=False):
    """Palm and five fingers as tubes. P(x, y, out) gives a place, paint(part, x, y, across, along, back) a corner of the picture.
    A blunt hand has round finger ends with nails. The others end in a claw."""
    H = S['hand']; scale = H['scale']; HN = 'Hand'+sd
    def tube(part, rows, n, weight, tip, wide):
        g = [[vert(P(x-hw*math.cos(2*math.pi*i/n), y, o+th*math.sin(2*math.pi*i/n)), weight[k]) for i in range(n)] for k, (x, y, hw, th, o, q) in enumerate(rows)]
        def corner(k, b, back):
            x, y, hw, th, o, q = rows[k]; c = -math.cos(2*math.pi*b/n); c = math.copysign(abs(c)**wide, c) if abs(c) > 1e-6 else 0
            return paint(part, x+hw*.9*c, y, c, q, back)
        for k in range(len(rows)-1):
            for i in range(n): face([g[a][b % n] for a, b in ((k, i), (k, i+1), (k+1, i+1), (k+1, i))], [corner(a, b, i < n//2) for a, b in ((k, i), (k, i+1), (k+1, i+1), (k+1, i))])
        x, y, o, py, q = tip; t = vert(P(x, y, o), weight[-1]); k = len(rows)-1
        for i in range(n): face([g[k][i], g[k][(i+1) % n], t], [corner(k, b, i < n//2) for b in (i, i+1)]+[paint(part, x, py, 0, q, i < n//2)])
    p = H['palm']; top, end = p[0][1], p[-1][1]
    tube('Palm', [(x, y, hw, th, 0, (y-top)/(end-top)) for x, y, hw, th in p], 10, [{HN: 1}]*len(p), (H['cx'], end+14, 0, end+10, 1.03), .72)
    for nm, x0, y0, x1, y1, hw, cl in H['fingers']:
        B = nm+sd; L = y1-y0; th = hw*scale*.95; curl = lambda q: -.030*q*q
        steps = [(0, .95), (.38, 1.02), (.75, .95), (.97, .80 if blunt else .62)]
        J = [nm+q+sd for q in ('', '2', '3')[:dict(FINGERS)[nm]]]
        W = [mix(HN, J[0], .45), mix(J[0], J[1], .5), mix(J[1], J[-1], .5), {J[-1]: 1}]
        rows = [(x0+(x1-x0)*q, y0+L*q, hw*k, th*k, curl(q), q) for q, k in steps]
        if nm == 'Thumb':   # the ball of the thumb grows out of the palm
            cx = np.interp(y0-95, [r[1] for r in p], [r[0]+r[2] for r in p])
            rows.insert(0, (cx-hw*1.05, y0-95, hw*.80, th*.80, 0, -.62)); W.insert(0, {HN: 1})
            rows[1] = (rows[1][0]-hw*.25, *rows[1][1:2], hw*1.12, th*1.08, *rows[1][4:]); W[1] = mix(HN, J[0], .7)
        else:               # the knuckle starts inside the palm, so no corner stands out beside it
            cx = np.interp(y0, [r[1] for r in p], [r[0] for r in p]); rows[0] = (x0+(cx-x0)*.10, y0-30, hw*.74, th*.92, 0, -.10)
        k = .28 if blunt else 1; y = y1+cl[1]*k
        tube(nm, rows, 6, W, (x1+cl[0]*k, y, curl(1)-(.002 if blunt else .008), y1+cl[1], 1.12), .72)


# ---------- the painted hand
def fingers(mask, Q, ad, centre=None):
    """Read the open hand of a picture: {finger: (root, tip, half width)}, and the wrist's half widths.
    ad points along the arm, the thumb lies on the side of (ad.y, -ad.x). centre helps when feathers hang beside the palm: along x and y from the wrist, the radius and the tip of the smallest finger."""
    side = V((ad.y, -ad.x)); h, w = mask.shape
    def inside(p): x, y = round(p.x), round(p.y); return 0 <= y < h and 0 <= x < w and mask[y, x]
    def way(p, u, start, end, gap):
        last = start
        for t in range(int(start), int(end)):
            if inside(p+u*t): last = t
            elif t-last > gap: break
        return last
    turn = lambda a: ad*math.cos(a)+side*math.sin(a)
    if centre: C = Q+V(centre[:2]); R = centre[2]
    else:
        best = None
        for t in range(14, 27, 2):
            for u in range(-8, 13, 2):
                c = Q+ad*t+side*u; r = min(way(c, turn(math.radians(a)), 0, 60, 0) for a in range(-150, 151, 25))
                if best is None or r > best[0]: best = (r, c)
        R, C = best
    ang = np.radians(np.arange(-64, 126)); far = np.array([way(C, turn(a), R*.7, 110, 5) for a in ang], float)
    s = np.convolve(np.pad(far, 2, mode='edge'), np.ones(5)/5, 'valid'); top = []
    for i in range(1, len(s)-1):
        a, b = max(0, i-7), i+8
        if s[i] == s[a:b].max() and s[i] > R*1.35 and s[i] > max(s[max(0, i-14):i+1].min(), s[i:i+15].min())+2 and (not top or i-top[-1] > 7): top.append(i)
    at = lambda i: C+turn(ang[i])*far[i]
    if len(top) > 5: top = top[-5:]
    assert len(top) == 5, f'fingers not found: {[(round(math.degrees(ang[i])), int(far[i])) for i in top]}'
    tip = dict(zip(NAMES[::-1], map(at, top))); root, half = {}, {}
    if centre: tip['Pinky'] = Q+V(centre[3])       # a feather hides behind this one
    # Every picture shows the same open hand, so the knuckles sit at fixed parts of the way from the wrist to the tips.
    long = (tip['Middle']-Q).length
    for n, part, aside in (('Thumb', .62, 0), ('Index', .60, .075), ('Middle', .60, .06), ('Ring', .60, .04), ('Pinky', .60, .02)):
        root[n] = Q+(tip[n]-Q)*part+side*(aside*long)
    size = []
    for n in ('Index', 'Middle', 'Ring'):
        d = (tip[n]-root[n]).normalized(); u = V((d.y, -d.x))
        for q in (.35, .5, .65):
            c = root[n].lerp(tip[n], q); size.append((way(c, u, 0, 14, 0)+way(c, -u, 0, 14, 0)+1)/2)
    size = float(np.median(size)); half = dict(Thumb=size*1.08, Index=size, Middle=size, Ring=size, Pinky=size*.88)
    wide = [way(Q, side*sg, 0, 30, 1) for sg in (1, -1)]; wide = [min(wide)*.94]*2 if centre else [v*.94 for v in wide]
    return {n: (root[n], tip[n], half[n]) for n in NAMES}, wide


class Painted:
    """The hand of a picture, laid out for the shared hand mesh."""
    def __init__(self, S, F, wide, Q, ad):
        self.F, self.Q, self.ad = F, Q, ad; self.side = V((ad.y, -ad.x)); self.wide = wide
        H = S['hand']; end = H['palm'][-1]; x = {n: (f-end[0])/end[2] for n, f, *_ in H['fingers']}
        r = {n: F[n][0] for n in NAMES}; step = (r['Index']-r['Middle'])*.52
        self.across = [-1.05, x['Pinky'], x['Ring'], x['Middle'], x['Index'], 1.05]
        self.row = [r['Pinky']-step*.9, r['Pinky'], r['Ring'], r['Middle'], r['Index'], r['Index']+step]
    def point(self, part, a, q):
        if part == 'Palm':
            low = V([float(np.interp(a, self.across, [p[i] for p in self.row])) for i in (0, 1)])
            high = self.Q+self.side*(a*self.wide[0 if a > 0 else 1]*.93); return high.lerp(low, q)
        root, tip, hw = self.F[part]; d = (tip-root).normalized(); n = V((d.y, -d.x))
        if part == 'Thumb': n = V((d.y, -d.x))
        L = (tip-root).length-2; return root+d*(L*(min(q, 1.12)/1.12 if q > 0 else q*.55))+n*(a*hw*.86*(1 if q < .9 else .8 if q < 1.05 else 0))


def free(ground, w, h):
    """A free place in the atlas for a w x h picture, or nothing."""
    c = np.pad(np.cumsum(np.cumsum((~ground).astype(np.int32), 0), 1), ((1, 0), (1, 0))); w, h = w+8, h+8
    n = c[h:, w:]-c[:-h, w:]-c[h:, :-w]+c[:-h, :-w]; y, x = np.nonzero(n == 0)
    return (int(x[0])+4, int(y[0])+4) if len(x) else None


def patch(picture, points, atlas, ground, studio, tone=None, vivid=False):
    """Copy the part of a picture that holds the points into the atlas, as large as fits. vivid skin cannot be mistaken for the studio's shaded grey. Returns place(point) -> uv."""
    A = atlas.shape[0]; x0, y0 = (int(min(p[i] for p in points))-5 for i in (0, 1)); x1, y1 = (int(max(p[i] for p in points))+6 for i in (0, 1))
    for k in (2, 1.75, 1.5, 1.25, 1.1, 1, .9):
        w, h = int((x1-x0)*k), int((y1-y0)*k); spot = free(ground, w, h)
        if spot: break
    assert spot, 'no room for the hands'
    # Bits of studio grey show between the fingers. Carry the skin over them.
    X0, Y0 = max(0, x0-14), max(0, y0-14); cutout = picture[Y0:y1+14, X0:x1+14].copy(); grey = (np.abs(cutout-studio).max(2) < (.12 if vivid else .03)) & (cutout.max(2)-cutout.min(2) < .06); near = grey.copy()
    for ax in (0, 1): near = np.roll(near, 1, ax) & near & np.roll(near, -1, ax)
    for _ in range(2):
        for ax in (0, 1): near = np.roll(near, 1, ax) | near | np.roll(near, -1, ax)
    keep = ~near
    for _ in range(14):
        total = np.zeros_like(cutout); count = np.zeros(keep.shape, np.float32)
        for ax in (0, 1):
            for s in (-1, 1): total += np.roll(cutout*keep[..., None], s, ax); count += np.roll(keep, s, ax)
        new = ~keep & (count > 0); cutout[new] = total[new]/count[new][:, None]; keep |= new
    picture = picture.copy(); picture[Y0:y1+14, X0:x1+14] = cutout
    X = np.clip(x0+(np.arange(w+6)-3+.5)/k-.5, 0, picture.shape[1]-2.01); Y = np.clip(y0+(np.arange(h+6)-3+.5)/k-.5, 0, picture.shape[0]-2.01)
    a, b = X.astype(int), Y.astype(int); u, v = (X-a)[None, :, None], (Y-b)[:, None, None]; g = lambda i, j: picture[np.ix_(b+j, a+i)]
    out = (g(0, 0)*(1-u)+g(1, 0)*u)*(1-v)+(g(0, 1)*(1-u)+g(1, 1)*u)*v
    if tone is not None: out = out*tone
    x, y = spot; atlas[y-3:y+h+3, x-3:x+w+3] = np.clip(out, 0, 1); ground[y-3:y+h+3, x-3:x+w+3] = False
    return (lambda p: ((x+(p.x-x0)*k)/A, 1-(y+(p.y-y0)*k)/A)), k, (x, y, w, h)


# ---------- the join
def join(verts, wts, faces, uvs, part, arm, E, M, cut, section, where, paint, steps=(0, .30, .58, .82, 1), bones=None):
    """Cut the ragged end of the forearm off at cut (0 elbow, 1 wrist) and carry the clean edge on to the hand in smooth rings.
    part holds the ids of the faces that may be cut, arm names their bones. section is the cross-section to meet (centre, half width, half thickness towards the back view).
    where(uv, point) gives the view (1 front, 0 back) and the place across it. paint(uv, k, across, point) moves a corner along the picture. k runs from 0 to 1."""
    d = (M-E).normalized(); c = E.lerp(M, cut); at, W, N = section
    mine = [max(w, key=w.get) in arm for w in wts]; over = [(v-c).dot(d) for v in verts]; made = {}; kept, paints, line = [], [], []
    def split(a, b):
        t = over[a]/(over[a]-over[b])
        if (a, b) not in made:
            w = {n: wts[a].get(n, 0)*(1-t)+wts[b].get(n, 0)*t for n in {*wts[a], *wts[b]}}
            made[a, b] = len(verts); verts.append(verts[a].lerp(verts[b], t)); wts.append(w)
        return made[a, b], t
    for f, u in zip(faces, uvs):
        if id(f) not in part or not any(mine[v] and over[v] > 0 for v in f): kept.append(f); paints.append(u); continue
        ids, us, edge = [], [], []
        for i in range(len(f)):
            j = (i+1) % len(f); a, b = f[i], f[j]
            if over[a] <= 0: ids.append(a); us.append(u[i])
            if (over[a] <= 0) != (over[b] <= 0):
                (a, p), (b, q) = ((a, u[i]), (b, u[j])) if over[a] <= 0 else ((b, u[j]), (a, u[i]))
                n, t = split(a, b); ids.append(n); us.append((p[0]+(q[0]-p[0])*t, p[1]+(q[1]-p[1])*t)); edge.append((n, us[-1]))
        if len(ids) > 2: kept.append(ids); paints.append(us)
        if len(edge) == 2: line.append(edge if ids[(ids.index(edge[0][0])+1) % len(ids)] == edge[1][0] else edge[::-1])
    faces[:], uvs[:] = kept, paints
    rim = {n for e in line for n, _ in e}; mid = sum((verts[n] for n in rim), V())/len(rim); w, n_ = W.normalized(), N.normalized()
    rw, rn = (max(abs((verts[i]-mid).dot(k)) for i in rim) for k in (w, n_)); turn = {i: math.atan2((verts[i]-mid).dot(n_)/rn, (verts[i]-mid).dot(w)/rw) for i in rim}
    # Front and back paint must meet the front and back of the hand: turn each point to its own place there.
    seen = {}
    for e in line:
        for i, u in e: f, x = where(u, verts[i]); seen.setdefault(i, {})[f] = x
    lo, hi = (g(x for q in seen.values() for x in q.values()) for g in (min, max)); aim = {}
    for i, q in seen.items():
        x = sum(q.values())/len(q); a = max(-1, min(1, (2*x-lo-hi)/(hi-lo))); a = math.copysign(1, a) if len(q) > 1 else a
        aim[i] = math.acos(a)*(-1 if 1 in q else 1)
    way = {i: (aim[i]-turn[i]+math.pi) % (2*math.pi)-math.pi for i in rim}; go = d*(at-mid).dot(d); ring = [{i: i for i in rim}]
    bones = bones or [None, {arm[0]: .15, arm[1]: .85}, {arm[1]: .85, arm[2]: .15}, {arm[1]: .4, arm[2]: .6}, {arm[2]: 1}]
    for k, b in zip(steps[1:], bones[1:]):
        s = k*k*(3-2*k); ring.append({})
        for i in rim:
            v = verts[i]-mid; x, y = v.dot(w)/rw, v.dot(n_)/rn; size = 1+(math.hypot(x, y)-1)*(1-s); a = turn[i]+way[i]*s
            ring[-1][i] = len(verts); wts.append(dict(b))
            verts.append((mid+go*k).lerp(at+go*(k-1), s)+w*(math.cos(a)*size*(rw+(W.length-rw)*s))+n_*(math.sin(a)*size*(rn+(N.length-rn)*s)))
    for (a, p), (b, q) in line:
        for j in range(len(steps)-1):
            o = [(b, q, j), (a, p, j), (a, p, j+1), (b, q, j+1)]; faces.append([ring[m][i] for i, _, m in o]); uvs.append([paint(x, steps[m], math.cos(aim[i]), verts[i]) for i, x, m in o])
    loops = {}
    for (a, _), (b, _) in line: loops[a] = loops.get(a, 0)+1; loops[b] = loops.get(b, 0)+1
    return len(line), all(v == 2 for v in loops.values()), round(math.degrees(sum(way.values())/len(way)))


def outward(verts, faces, uvs, first):
    """Turn the faces of closed tubes to look out."""
    mid = sum((verts[i] for f in faces[first:] for i in f), V())/sum(len(f) for f in faces[first:])
    if sum((verts[f[0]]-mid).dot((verts[f[1]]-mid).cross(verts[f[2]]-mid)) for f in faces[first:]) < 0:
        for k in range(first, len(faces)): faces[k] = faces[k][::-1]; uvs[k] = uvs[k][::-1]


def tidy(verts, wts, faces, uvs):
    """Drop crumbs of a few faces that hang on nothing, and the points no face uses."""
    home = list(range(len(verts)))
    def top(i):
        while home[i] != i: home[i] = home[home[i]]; i = home[i]
        return i
    for f in faces:
        for i in f[1:]: home[top(i)] = top(f[0])
    count = {}
    for f in faces: k = top(f[0]); count[k] = count.get(k, 0)+1
    keep = [count[top(f[0])] > 5 for f in faces]; print('CRUMBS', keep.count(False))
    uvs[:] = [u for u, k in zip(uvs, keep) if k]; faces[:] = [f for f, k in zip(faces, keep) if k]
    used = sorted({i for f in faces for i in f}); new = {o: n for n, o in enumerate(used)}
    verts[:] = [verts[i] for i in used]; wts[:] = [wts[i] for i in used]; faces[:] = [[new[i] for i in f] for f in faces]
