"""Pack a person's paint. The body is cut into parts, every part keeps the sharpness of its source picture, and the parts fill the sheet without empty ground.
Faces that already lie below `floor` (the head) stay where they are."""
import math
import numpy as np

SHARE = {'arm': .95, 'torso': 1, 'leg': .92, 'foot': 1.15, 'hand': 1.5, 'shoe': 1.3, 'tail': .7, 'other': .9}     # wanted sharpness beside the torso
PAD = 3

def fill(tri, w, h):
    """Which pixels do these triangles cover?"""
    m = np.zeros((h, w), bool)
    for t in tri:
        x0, y0 = np.floor(t.min(0)).astype(int); x1, y1 = np.ceil(t.max(0)).astype(int)+1; x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, w), min(y1, h)
        if x1 <= x0 or y1 <= y0: continue
        X, Y = np.meshgrid(np.arange(x0, x1)+.5, np.arange(y0, y1)+.5); a, b, c = t; d = (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
        if abs(d) < 1e-6: continue
        u = ((X-a[0])*(c[1]-a[1])-(Y-a[1])*(c[0]-a[0]))/d; v = ((b[0]-a[0])*(Y-a[1])-(b[1]-a[1])*(X-a[0]))/d; m[y0:y1, x0:x1] |= (u > -.03) & (v > -.03) & (u+v < 1.03)
    return m

def grow(m, n):
    for _ in range(n): m = m | np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)
    return m

def sample(a, x, y):
    x = np.clip(x-.5, 0, a.shape[1]-1.01); y = np.clip(y-.5, 0, a.shape[0]-1.01); i, j = x.astype(int), y.astype(int); u, v = (x-i)[..., None], (y-j)[..., None]
    return (a[j, i]*(1-u)+a[j, i+1]*u)*(1-v)+(a[j+1, i]*(1-u)+a[j+1, i+1]*u)*v

def pack(verts, wts, faces, uvs, atlas, rma, ground, picture, REC, spots, floor, width=1024):
    """picture is the full painting, REC its two body views in the sheet, spots the small patches {name: (x, y, w, h)}. Returns the new sheets and where each patch went."""
    A = atlas.shape[0]; own = [max(w, key=w.get) for w in wts]; parts = {}
    px = [np.array([(u*A, (1-v)*A) for u, v in f]) for f in uvs]
    def kind(f, c):
        for n, (x, y, w, h) in spots.items():
            if x-1 <= c[0] <= x+w+1 and y-1 <= c[1] <= y+h+1: return n
        view = 1 if c[0] < 512 else 0; names = [own[i] for i in f]; n = max(set(names), key=names.count); sd = n[-1] if n[-1] in 'LR' else ''
        t = 'arm' if n.startswith(('UpperArm', 'LowerArm', 'Hand')) else 'foot' if n.startswith(('Foot', 'Toes')) else 'leg' if n.startswith(('UpperLeg', 'LowerLeg')) else 'torso'
        return t+(sd if t != 'torso' else '')+str(view)
    for k, f in enumerate(faces):
        c = px[k].mean(0)
        if c[1] < floor: parts.setdefault(kind(f, c), []).append(k)
    made = []
    for n, ids in parts.items():
        spot = n in spots; view = None if spot else int(n[-1]); src = atlas if spot else picture; ax, ay, z, x0, y0 = (0, 0, 1, 0, 0) if spot else REC['body', view]
        q = [np.column_stack((x0+(px[k][:, 0]-ax)/z, y0+(px[k][:, 1]-ay)/z)) for k in ids]; tri = [(p[0], p[i], p[i+1]) for p in q for i in range(1, len(p)-1)]; tri = np.array(tri)
        flat = np.abs((tri[:, 1, 0]-tri[:, 0, 0])*(tri[:, 2, 1]-tri[:, 0, 1])-(tri[:, 1, 1]-tri[:, 0, 1])*(tri[:, 2, 0]-tri[:, 0, 0]))/2; solid = sum((verts[f[i]]-verts[f[0]]).cross(verts[f[i+1]]-verts[f[0]]).length/2 for f in (faces[k] for k in ids) for i in range(1, len(f)-1))
        dense = math.sqrt(flat.sum()/max(solid, 1e-6))/100; turn = 0
        pts = np.concatenate(q)
        if not spot:      # lay the part so that it needs the least room
            best = None
            for a in np.radians(np.arange(0, 90, 7.5)):
                r = pts @ np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]); s = np.ptp(r, 0); g = s[0]*s[1]*(1 if a == 0 else 1.12); best = min(best or (9e9, 0), (g, a)); 
            turn = best[1]
        M = np.array([[math.cos(turn), -math.sin(turn)], [math.sin(turn), math.cos(turn)]]); share = next((v for w, v in SHARE.items() if n.startswith(w)), .9)
        made.append(dict(n=n, ids=ids, src=src, q=q, tri=tri @ M, M=M, dense=dense, share=share, spot=spot, view=view))
    F = 2      # places are searched on half the pixels
    def attempt(g):
        W, H = width//F, floor//F; used = np.zeros((H, W), bool); out = []
        jobs = []
        for p in made:
            k = min(g*p['share']/p['dense'], 1.0 if p['spot'] else 1.12); t = p['tri']*k; lo = t.reshape(-1, 2).min(0)-PAD-1; t = t-lo; w, h = np.ceil(t.reshape(-1, 2).max(0)).astype(int)+PAD+2; jobs.append((p, k, lo, t, int(w), int(h)))
        for p, k, lo, t, w, h in sorted(jobs, key=lambda j: -j[4]*j[5]):
            small = grow(fill(t/F, w//F+1, h//F+1), 2); best = None
            for flip in (0, 1, 2, 3):
                m = np.rot90(small, flip); a, b = m.shape
                if a > H or b > W: continue
                S = (H+a, W+b); hit = np.fft.irfft2(np.fft.rfft2(used, S)*np.fft.rfft2(m[::-1, ::-1], S), S)[a-1:H, b-1:W]; ok = np.argwhere(hit < .5)
                if not len(ok): continue
                e = ok[np.argmin((ok[:, 0]+a)*4+ok[:, 1]*.6)]; score = (e[0]+a)*4+e[1]*.6
                if best is None or score < best[0]: best = (score, flip, e, m)
            if best is None: return None
            _, flip, e, m = best; used[e[0]:e[0]+m.shape[0], e[1]:e[1]+m.shape[1]] |= m; out.append((p, k, lo, w, h, flip, e*F, small.shape))
        return out, used.mean()
    lo, hi, done = 1.0, 14.0, None
    for _ in range(9):
        g = (lo+hi)/2; r = attempt(g)
        if r: lo, done, best = g, r, g
        else: hi = g
    assert done, 'the parts do not fit'
    new = np.zeros_like(atlas); mask = np.ones_like(ground); shine = np.zeros_like(rma); shine[...] = (.88, 0, 1); new[floor:], mask[floor:], shine[floor:] = atlas[floor:], ground[floor:], rma[floor:]; moved = {}
    paint = np.zeros((floor, width), bool)
    for p, k, lo_, w, h, flip, (ty, tx), (sh, sw) in done[0]:
        W, H = sw*F, sh*F      # size before turning
        def place(q, p=p, k=k, lo_=lo_, flip=flip, tx=tx, ty=ty, W=W, H=H):
            q = (q @ p['M'])*k-lo_; x, y = q[..., 0], q[..., 1]
            for _ in range(flip): x, y = (y, W-x); W, H = H, W
            return np.stack([x+tx, y+ty], -1)
        for i, q in zip(p['ids'], p['q']): uvs[i] = [(x/A, 1-y/A) for x, y in place(q)]
        bw, bh = (W, H) if flip % 2 == 0 else (H, W); X, Y = np.meshgrid(np.arange(tx, min(tx+bw, width))+.5, np.arange(ty, min(ty+bh, floor))+.5)
        x, y = X-tx, Y-ty; a, b = W, H
        sizes = [(W, H)]
        for _ in range(flip): sizes.append(sizes[-1][::-1])
        for s in sizes[:-1][::-1]: x, y = s[0]-y, x
        back = (np.stack([x, y], -1)+lo_)/k @ p['M'].T; area = grow(fill(np.array([[place(c) for c in t] for t in p['tri'] @ p['M'].T])-np.array([tx, ty]), X.shape[1], X.shape[0]), PAD)
        n = max(1, math.ceil(1/k-.15)); out = 0; step = p['M'].T/k
        for i in range(n):
            for j in range(n): out = out+sample(p['src'], back[..., 0]+((i+.5)/n-.5)/k, back[..., 1]+((j+.5)/n-.5)/k)
        out = out/(n*n); s = np.s_[ty:ty+X.shape[0], tx:tx+X.shape[1]]; new[s][area] = out[area]; paint[s] |= area
        if p['spot']: ox, oy = back[..., 0], back[..., 1]
        else: ax, ay, z, x0, y0 = REC['body', p['view']]; ox, oy = ax+(back[..., 0]-x0)*z, ay+(back[..., 1]-y0)*z
        ox, oy = (np.clip(o.astype(int), 0, A-1) for o in (ox, oy)); mask[s][area] = ground[oy, ox][area]; shine[s][area] = rma[oy, ox][area]; moved[p['n']] = (place, k)
    # a little crisper, then colour runs on under the edges so that far away nothing dark shines through
    t = new[:floor]; soft = sum(np.roll(np.roll(t, i, 0), j, 1) for i in (-1, 0, 1) for j in (-1, 0, 1))/9; inner = ~grow(~paint, 1); t[inner] = np.clip(t+.45*(t-soft), 0, 1)[inner]
    m = paint.copy()
    for _ in range(14):
        c = np.zeros_like(t); q = np.zeros(m.shape, np.float32)
        for ax, d in ((0, 1), (0, -1), (1, 1), (1, -1)): c += np.roll(t*m[..., None], d, ax); q += np.roll(m, d, ax)
        e = ~m & (q > 0); t[e] = c[e]/q[e][:, None]; m |= e
    t[~m] = np.median(t[paint], 0)
    print('SHEET', round(best, 1), 'px/cm, filled', round(100*done[1]), '%', {p[0]['n']: round(p[0]['dense']*p[1], 1) for p in done[0]}); return new, shine, mask, moved
