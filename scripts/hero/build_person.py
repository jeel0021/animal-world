"""Build a townsperson on HeroRig from one front and back picture.
blender -b --factory-startup --python-exit-code 1 -P scripts/hero/build_person.py -- Fox [Goat TigerKurta ...]
The painted outline is cut into head, body, legs and feet. Each piece is blown up from its outline like a balloon, so ears,
horns, sleeves and fingers keep their painted shape and share one skin. The paint is the picture itself, so nothing is drawn twice.
Sleeves fit the source landmarks and the motion library stays shared by size."""
import bpy, math, sys
import numpy as np
from pathlib import Path
from mathutils import Vector as V
from mathutils.geometry import delaunay_2d_cdt
root = Path.cwd(); sys.path[:0] = [str(root/'scripts/hero'), str(root/'scripts/models')]
from specs import SPECS, SIZES
from outline import figure
from kit import IMPORT, TRES
import rig as Rig
# All numbers are picture pixels. arm: shoulder and wrist of the arm on the right of the picture. hem: rows where the cloth ends.
# head: centre x, row where it meets the neck at the side, chin row, neck half width. muzzle: row, half width, half height, length in metres. eye: distance from centre, row
PEOPLE = dict(
 Peacock=dict(shoe='talon',grid=10,leg_grid=30,pic='peacock', size='Male', cx=421, back=1248, arm=((493,247),(630,446)), aw=27, hem=[602], legs=(43,60,58), thick=.69, head=(422,204,224,26), muzzle=(101,12,14,.068), eye=(15,87), nose=(112,7)),
 Eagle=dict(under=8,shoe='talon',wings=True,grid=10,pic='eagle', size='Male', cx=395, back=1260, arm=((476,185),(614,380)), aw=36, hem=[427], legs=(50,75,86), thick=.70, head=(396,120,149,41), muzzle=(58,13,20,.094), eye=(21,44), nose=(54,8)),
 Parrot=dict(under=8,shoe='talon',wings=True,pic='parrot', size='Female', cx=398, back=1260, arm=((476,189),(615,387)), aw=27, hem=[382], legs=(51,73,84), thick=.70, head=(398,118,133,31), muzzle=(78,19,22,.091), eye=(30,56), nose=(78,14)),
 BuffaloCow=dict(shoe='cloven',grid=12,pic='buffalo_cow', size='SheBear', cx=394, back=1269, arm=((478,214),(605,395)), aw=40, hem=[412], legs=(58,78,97), thick=.79, chest=2.45, head=(394,146,161,41), muzzle=(113,31,27,.116), eye=(28,82), nose=(111,18)),
 SheGoat=dict(shoe='cloven',pic='she_goat', size='Female', cx=404, back=1253, arm=((473,207),(609,399)), aw=31, hem=[395], legs=(47,71,88), thick=.71, head=(403,132,143,27), muzzle=(117,21,24,.11), eye=(27,75), nose=(118,11)),
 LangurNurse=dict(shoe='bare',grid=10,pic='langur_nurse', size='Female', cx=391, back=1269, arm=((466,201),(596,400)), aw=29, hem=[472], legs=(50,73,82), thick=.72, head=(390,135,148,33), muzzle=(103,20,18,.048), eye=(16,74), nose=(99,9)),
 SheWolf=dict(shoe='paw',pic='she_wolf', size='Female', cx=405, back=1253, arm=((480,206),(608,399)), aw=30, tucked=True, hem=[360], legs=(46,69,85), thick=.72, head=(405,140,150,28), muzzle=(121,22,23,.109), eye=(22,90), nose=(122,10)),
 Rhino=dict(collar=170,vest=((300,500),(340,508),(360,515),(385,524),(410,535),(500,540)),shoe='boot',grid=9,pic='rhino', size='Bear', cx=383, back=1285, arm=((492,235),(620,420)), aw=51, hem=[501], legs=(62,84,110), thick=.81, chest=2.25, waist=-.04, join=.08, head=(381,157,203,57), muzzle=(152,44,43,.145), eye=(40,108), nose=(147,30)),
 Peahen=dict(shoe='slipper',pic='peahen', size='Female', cx=397, back=1272, arm=((474,215),(599,392)), aw=28, hem=[340], leg_grid=20, legs=(45,60,78), thick=.78, chest=2.42, head=(398,119,131,25), muzzle=(104,12,12,.074), eye=(21,86), nose=(102,8)),
 Macaque=dict(shoe='sandal',pic='macaque', size='Male', cx=391, back=1267, arm=((476,206),(611,398)), aw=36, hem=[365], legs=(49,77,103), thick=.72, head=(387,126,143,32), muzzle=(107,23,22,.049), eye=(15,67), nose=(94,8)),
 Nilgai=dict(shoe='hoof',pic='nilgai', size='Male', cx=381, back=1254, arm=((458,236),(603,423)), aw=31, hem=[400], legs=(44,67,87), thick=.78, head=(382,159,183,30), muzzle=(143,19,30,.106), eye=(20,108), nose=(142,11)),
 Buffalo=dict(shoe='cloven',grid=13,pic='buffalo_farmer', size='Bear', cx=403, back=1267, arm=((522, 232), (664, 420)), aw=46, hem=[402], legs=(60, 66, 90), thick=.80, chest=2.5, waist=-.08, join=.13, head=(398, 160, 184, 50), muzzle=(133, 36, 46, .13), eye=(34, 94), nose=(131, 24)),
 Fox=dict(shoe='paw',pic='fox_shopkeeper', size='Female', cx=408, back=1256, arm=((490, 214), (612, 400)), aw=32, hem=[384], legs=(48, 59, 85), thick=.70, head=(407, 142, 149, 28), muzzle=(127, 21, 24, .105), eye=(22, 91), nose=(123, 9)),
 Goat=dict(shoe='cloven',pic='goat_driver', size='Male', cx=404, back=1262, arm=((500, 210), (646, 404)), aw=38, hem=[490], legs=(56, 72, 100), thick=.68, head=(403, 153, 162, 32), muzzle=(127, 28, 40, .12), eye=(37, 77), nose=(122, 14)),
 Langur=dict(shoe='bare',pic='langur_chai', size='Male', cx=403, back=1266, arm=((502, 195), (650, 396)), aw=34, hem=[452, 764], legs=(46, 58, 84), thick=.68, head=(404, 126, 138, 38), muzzle=(93, 25, 24, .045), eye=(18, 62), nose=(84, 8), lungi=True),
 Lion=dict(shoe='paw',pic='lion_police', size='Male', cx=413, back=1256, arm=((512, 208), (646, 408)), aw=40, tucked=True, hem=[380], legs=(56, 74, 100), thick=.68, head=(416, 157, 164, 40), muzzle=(112, 29, 30, .075), eye=(23, 69), nose=(100, 14), badge=(474, 210)),
 Lioness=dict(shoe='paw',pic='lioness_police', size='Female', cx=414, back=1255, arm=((492, 204), (622, 396)), aw=32, tucked=True, hem=[354], legs=(50, 65, 95), thick=.70, head=(415, 121, 135, 26), muzzle=(107, 26, 27, .07), eye=(23, 66), nose=(98, 13), badge=(467, 207)),
 Wolf=dict(shoe='paw',pic='wolf_goon', size='Male', cx=404, back=1263, arm=((498, 204), (650, 404)), aw=38, hem=[480], legs=(56, 74, 106), thick=.68, head=(405, 140, 153, 36), muzzle=(127, 22, 26, .115), eye=(22, 87), nose=(130, 10)))
# New clothes for a hero: cloth from this picture, but the hero's own joints, head, hands, feet and tail. head: centre x, collar rows at the side and front, collar half width
OUTFITS = dict(
 TigerKurta=dict(hero='Tiger', pic='tiger_kurta', size='Male', cx=415, back=1257, arm=((556, 203), (656, 386)), aw=48, hem=[570], legs=(62, 85, 97), thick=.72, chest=1.75, neck=50, head=(415, 134, 146, 50), end=843),
 TigressJacket=dict(hero='Tigress', pic='tigress_jacket', size='Female', cx=420, back=1255, arm=((524, 210), (622, 394)), aw=36, hem=[354], legs=(47, 70, 82), thick=.74, chest=1.95, neck=40, under=12, head=(420, 146, 152, 34), end=846))
ANKLE = 58; A = 1024                       # rows above the sole where the foot mesh takes over; atlas size
ease = lambda a, b, x: (lambda t: t*t*(3-2*t))(max(0, min(1, (x-a)/(b-a))))
# Tail specs: (length_scale, radius, 10-ring profile, tuft_start, tip_mul, base_y_offset, fur_src_xy)
TAILS = dict(
    Lion=(1.05, 0.025, (1.10, 1.00, 0.90, 0.84, 0.80, 0.80, 0.98, 1.38, 1.15, 0.40), 0.72, 0.30, -0.045, (42, 235)),
    Lioness=(1.02, 0.022, (1.10, 1.00, 0.90, 0.84, 0.80, 0.80, 0.98, 1.35, 1.12, 0.38), 0.72, 0.30, -0.040, (42, 235)),
    Wolf=(0.95, 0.042, (0.95, 1.15, 1.30, 1.38, 1.35, 1.25, 1.10, 0.92, 0.65, 0.25), 0.70, 0.45, -0.040, (0.43, 0.42, 0.415)),
    SheWolf=(0.92, 0.038, (0.95, 1.15, 1.30, 1.38, 1.35, 1.25, 1.10, 0.92, 0.65, 0.25), 0.70, 0.45, -0.040, (42, 235)),
    Fox=(0.95, 0.045, (0.90, 1.15, 1.35, 1.45, 1.42, 1.30, 1.12, 0.90, 0.60, 0.25), 0.78, 'white', -0.040, (42, 235)),
    Langur=(1.28, 0.017, (1.10, 1.00, 0.95, 0.92, 0.90, 0.88, 0.86, 0.82, 0.72, 0.35), 0.82, 0.85, -0.040, (42, 235)),
    LangurNurse=(1.25, 0.016, (1.10, 1.00, 0.95, 0.92, 0.90, 0.88, 0.86, 0.82, 0.72, 0.35), 0.82, 0.85, -0.040, (42, 235)),
    Macaque=(0.45, 0.024, (1.25, 1.12, 1.00, 0.90, 0.82, 0.76, 0.70, 0.60, 0.45, 0.25), 0.80, 0.80, -0.040, (770, 720)),
    Buffalo=(3.80, 0.022, (1.05, 0.95, 0.88, 0.82, 0.78, 0.78, 0.96, 1.32, 1.10, 0.35), 0.74, 0.28, -0.045, (0.20, 0.185, 0.18)),
    BuffaloCow=(4.20, 0.020, (1.05, 0.95, 0.88, 0.82, 0.78, 0.78, 0.96, 1.30, 1.08, 0.35), 0.74, 0.28, -0.040, (770, 720)),
    Goat=(0.25, 0.032, (1.05, 1.25, 1.35, 1.30, 1.18, 1.02, 0.88, 0.72, 0.50, 0.25), 0.80, 0.90, -0.035, (770, 720)),
    SheGoat=(0.22, 0.030, (1.05, 1.25, 1.35, 1.30, 1.18, 1.02, 0.88, 0.72, 0.50, 0.25), 0.80, 0.92, -0.035, (770, 720)),
    Nilgai=(0.82, 0.020, (1.05, 0.95, 0.88, 0.82, 0.78, 0.78, 0.96, 1.30, 1.08, 0.35), 0.72, 0.32, -0.040, (0.40, 0.405, 0.42)),
    Rhino=(2.80, 0.020, (1.10, 0.98, 0.88, 0.82, 0.78, 0.78, 0.95, 1.28, 1.05, 0.35), 0.74, 0.30, -0.045, (770, 720)),
)

def tail_patch(name, atlas, ground, A):
    """Paint the animal's tail fur strip into a free atlas rectangle and return (tx, ty, pw, ph)."""
    length_k, r0, prof, tuft_t, tip_mul, base_y, fur_xy = TAILS[name]
    pw, ph = 56, 112
    tx, ty = 12, 410
    for cy in range(380, 560 - ph, 16):
        for cx in range(8, 500 - pw, 16):
            if ground[cy - 2:cy + ph + 2, cx - 2:cx + pw + 2].all():
                tx, ty = cx, cy
                break
        else:
            continue
        break
    # Sample bare fur from the specified atlas patch (avoiding black background)
    # or take a plain colour where that patch is cloth, as on the turban of the Buffalo, or pale skin.
    sx, sy = fur_xy[:2] if len(fur_xy) == 2 else (0, 0)
    patch = atlas[max(0, sy - 24):sy + 24, max(0, sx - 24):sx + 24]
    lit = patch[patch.sum(2) > 0.20]
    if len(lit) < 16:
        patch = atlas[620:860, 620:880]
        lit = patch[patch.sum(2) > 0.20]
    base_col = np.median(lit, axis=0) if len(lit) else np.array([0.55, 0.38, 0.22], np.float32)
    if len(fur_xy) == 3:
        base_col = np.array(fur_xy, np.float32)
    print(f'TAIL_COLOUR {name} src=({sx},{sy}) rgb=({base_col[0]:.3f},{base_col[1]:.3f},{base_col[2]:.3f})')
    rng = np.random.default_rng(sum(ord(c) for c in name))
    yy, xx = np.mgrid[:ph, :pw]
    v_norm = yy / float(ph - 1)
    # Lengthwise fur strands only (no horizontal grid / weave)
    col_var = rng.uniform(0.84, 1.14, (1, pw))
    strand = np.broadcast_to(col_var, (ph, pw)).copy()
    tuft = np.clip((v_norm - tuft_t) / max(0.05, 1.0 - tuft_t), 0.0, 1.0)
    if tip_mul == 'white':
        white = np.array([0.95, 0.93, 0.90], np.float32)
        base_v = base_col[None, None, :] * strand[:, :, None]
        tex = np.clip(base_v * (1.0 - tuft[:, :, None]) + white[None, None, :] * tuft[:, :, None], 0.0, 1.0).astype(np.float32)
    else:
        shade = (1.0 + tuft * (tip_mul - 1.0))[:, :, None]
        tex = np.clip(base_col[None, None, :] * strand[:, :, None] * shade, 0.0, 1.0).astype(np.float32)
    atlas[ty - 2:ty + ph + 2, tx - 2:tx + pw + 2] = np.pad(tex, ((2, 2), (2, 2), (0, 0)), mode='edge')
    ground[ty - 2:ty + ph + 2, tx - 2:tx + pw + 2] = False
    return tx, ty, pw, ph

def tail_tube(name, arm, rect, A, sides=8, rings_n=10):
    """Return (verts, wts, faces, uvs) for a closed tubular tail along Tail0..Tail7."""
    length_k, r0, prof, tuft_t, tip_mul, base_y, _ = TAILS[name]
    tx, ty, pw, ph = rect
    B = [arm.data.bones[f'Tail{i}'] for i in range(8)]
    root = B[0].head_local.copy()
    raw = [B[0].head_local + V((0, base_y, 0))] + [b.head_local.copy() for b in B[1:]] + [B[7].tail_local.copy(), B[7].tail_local + (B[7].tail_local - B[7].head_local) * 0.35]
    pts_all = [root + (p - root) * length_k if i else p for i, p in enumerate(raw)]
    if rings_n == len(pts_all):
        pts = pts_all
        rp = prof
    else:
        idxs = [round(k * (len(pts_all) - 1) / (rings_n - 1)) for k in range(rings_n)]
        pts = [pts_all[i] for i in idxs]
        rp = [prof[i] for i in idxs]
    verts, wts, faces, uvs, rings = [], [], [], [], []
    for k, p in enumerate(pts):
        d = (pts[min(k + 1, rings_n - 1)] - pts[max(k - 1, 0)]).normalized()
        a = d.cross(V((0, 0, 1)))
        if a.length < 1e-4:
            a = d.cross(V((1, 0, 0)))
        a.normalize()
        b = a.cross(d)
        r = r0 * rp[k]
        # A short tail hangs on the first bones only. Tied to all eight, the far bones stretch it in a run.
        bi = k * 7 / max(1, rings_n - 1) * min(1.0, length_k)
        b0 = int(bi)
        b1 = min(7, b0 + 1)
        w = mix(f'Tail{b0}', f'Tail{b1}', bi - b0) if k else {'Tail0': 1}
        rings.append([k * sides + i for i in range(sides)])
        for i in range(sides):
            ang = 2 * math.pi * i / sides
            verts.append(p + a * r * math.cos(ang) + b * r * math.sin(ang))
            wts.append(w)
    def tuv(k, i):
        u = 0.05 + 0.90 * (abs(1 - 2 * (i / sides)))
        v = k / float(rings_n - 1)
        return ((tx + u * (pw - 1)) / A, 1 - (ty + v * (ph - 1)) / A)
    for k in range(rings_n - 1):
        for i in range(sides):
            q = [(k, i), (k + 1, i), (k + 1, (i + 1) % sides), (k, (i + 1) % sides)]  # faces outwards
            faces.append([rings[a][b] for a, b in q])
            uvs.append([tuv(a, b) for a, b in q])
    faces.append(rings[-1][::-1])
    uvs.append([tuv(rings_n - 1, i) for i in reversed(range(sides))])
    return verts, wts, faces, uvs

def add_tail(name, arm, verts, wts, faces, uvs, atlas, ground, A):
    """Build a closed tubular tail along Tail0..Tail7 with fur sampled from the atlas."""
    if name not in TAILS:
        return None
    rect = tail_patch(name, atlas, ground, A)
    tv, tw, tf, tu = tail_tube(name, arm, rect, A, sides=8, rings_n=10)
    off = len(verts)
    verts.extend(tv); wts.extend(tw)
    faces.extend([[i + off for i in f] for f in tf]); uvs.extend(tu)
    return rect

def mix(a, b, t): t = max(0, min(1, t)); return {a: 1-t, b: t} if a != b else {a: 1}
def blend(p, q, t):
    o = {k: v*(1-t) for k, v in p.items()}
    for k, v in q.items(): o[k] = o.get(k, 0)+v*t
    return o

# ---------- picture tools
def shift(m, d, ax): return np.roll(m, d, ax)
def grow(p, m, n):
    """Carry paint n pixels past the outline."""
    p = p.copy(); m = m.copy()
    for _ in range(n):
        c = np.zeros_like(p); k = np.zeros(m.shape, np.float32)
        for a, b in ((np.s_[1:], np.s_[:-1]), (np.s_[:-1], np.s_[1:]), (np.s_[:, 1:], np.s_[:, :-1]), (np.s_[:, :-1], np.s_[:, 1:])): c[a] += p[b]; k[a] += m[b]
        t = ~m & (k > 0); p[t] = c[t]/k[t][:, None]; m |= t
    return p
def soft(m, r):
    q = m.astype(np.float32)
    for ax in (0, 1): q = sum(shift(q, d, ax) for d in range(-r, r+1))/(2*r+1)
    return q > .5
def bulge(m, up, down, end, cols):
    """Height of a soap film over the mask: round over limbs, flat ends at the open rows up and down."""
    if m.shape[1] > 1000:
        ys, xs = np.nonzero(m)
        y = max(0, ys.min()//4*4-4)
        x = max(0, xs.min()//4*4-4)
        region = np.s_[y:ys.max()+6, x:xs.max()+6]
        result = np.zeros(m.shape, np.float32)
        result[region] = bulge(m[region], up, down, end-y, [c-x for c in cols])
        return result
    k = 2; q = m[::k, ::k]; u = np.zeros(q.shape, np.float32); yy, xx = np.indices(q.shape); red = (yy+xx) % 2 == 0; r0 = np.flatnonzero(q.any(1))[0]; r1 = end//k-1; c = np.s_[cols[0]//k:cols[1]//k+1]
    for n in range(700):
        for half in (red, ~red):
            e = u.copy()
            if up: e[r0-1] = e[r0+1]
            if down: e[r1+1, c] = e[r1-1, c]
            v = (shift(e, 1, 0)+shift(e, -1, 0)+shift(e, 1, 1)+shift(e, -1, 1)+4)/4; t = q & half; u[t] += 1.85*(v[t]-u[t])
    v = np.sqrt(np.maximum(u, 0))*k; return v.repeat(k, 0).repeat(k, 1)[:m.shape[0], :m.shape[1]]
def depth_in(m, up, down, end, cols):
    """Distance to the outline, not counting the open rows."""
    rows = np.flatnonzero(m.any(1)); e = m.copy()
    if up: e[:rows[0]] = e[rows[0]]
    if down: c = np.s_[cols[0]:cols[1]+1]; e[end:, c] |= e[end-1, c]
    d = np.zeros(m.shape, np.float32); n = 0
    while e.any() and n < 90:
        d += e; o = e.copy(); o[1:] &= e[:-1]; o[:-1] &= e[1:]; o[:, 1:] &= e[:, :-1]; o[:, :-1] &= e[:, 1:]
        if n % 2: o[1:, 1:] &= e[:-1, :-1]; o[:-1, :-1] &= e[1:, 1:]; o[1:, :-1] &= e[:-1, 1:]; o[:-1, 1:] &= e[1:, :-1]
        e = o; n += 1
    return d*m
def trace(m):
    """Longest outline loop as pixel-corner points."""
    nxt = {}; ys, xs = np.nonzero(m)
    for y, x in zip(ys.tolist(), xs.tolist()):
        if not m[y-1, x]: nxt.setdefault((x, y), []).append((x+1, y))
        if not m[y, x+1]: nxt.setdefault((x+1, y), []).append((x+1, y+1))
        if not m[y+1, x]: nxt.setdefault((x+1, y+1), []).append((x, y+1))
        if not m[y, x-1]: nxt.setdefault((x, y+1), []).append((x, y))
    best = []
    while nxt:
        p = next(iter(nxt)); loop = []
        while p in nxt:
            loop.append(p); q = nxt[p].pop()
            if not nxt[p]: del nxt[p]
            p = q
        if len(loop) > len(best): best = loop
    return best
def simplify(loop, tol, longest):
    P = np.array(loop, float); P = sum(np.roll(P, d, 0) for d in (-2, -1, 0, 1, 2))/5; n = len(P)
    a = int(P[:, 1].argmin()); b = int(P[:, 1].argmax()); keep = {a, b}; todo = [(a, b), (b, a+n)]
    while todo:
        i, j = todo.pop()
        if j-i < 2: continue
        q = P[np.arange(i, j+1) % n]; d = q[-1]-q[0]; l = math.hypot(*d) or 1; e = np.abs((q[:, 0]-q[0, 0])*d[1]-(q[:, 1]-q[0, 1])*d[0])/l; k = int(e.argmax())
        if e[k] < tol and l <= longest: continue
        if e[k] < tol: k = (j-i)//2
        keep.add((i+k) % n); todo += [(i, i+k), (i+k, j)]
    return P[sorted(keep)]

def person(name):
    SPOTS.clear(); worn = name in OUTFITS; C = (OUTFITS if worn else PEOPLE)[name]; S0 = SPECS[SIZES[C['size']].lower()]
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    for im in list(bpy.data.images): bpy.data.images.remove(im)
    im = bpy.data.images.load(str(root/(f'concept/heroes/{C["pic"]}_body.webp' if worn else f'concept/people/npc_{C["pic"]}.webp'))); w, h = im.size
    pic = np.array(im.pixels[:], np.float32).reshape(h, w, 4)[::-1, :, :3].copy(); mask = figure(pic, .07 if worn else .03); bpy.data.images.remove(im)
    core = mask.copy(); STUDIO[name] = np.median(pic[:8].reshape(-1, 3), 0)
    for _ in range(3): core[1:-1, 1:-1] &= core[:-2, 1:-1] & core[2:, 1:-1] & core[1:-1, :-2] & core[1:-1, 2:]
    paint = grow(pic*core[..., None], core, 40); front = mask.copy(); front[:, w//2:] = False
    cf, cb, s = C['cx'], C['back'], S0['s']; sole = int(np.flatnonzero(front.sum(1) > 3)[-1])+1
    P, Q = map(V, C['arm'])
    hcx, hside, chin, neckw = C['head']
    ed, ey = C.get('eye', (1, 1))
    S = S0
    if worn: sole = S0['sole']
    else:
        # Register the sleeve landmarks in the shared size's coordinate system.
        def landmark(p):
            return (p.x-cf+S0['front_cx'],p.y-sole+S0['sole'])
        S = dict(S0,armF=(landmark(P),landmark(Q),0),rig=dict(S0['rig'],arm_len=1.0))
    arm = Rig.build(S); arm.data.pose_position = 'REST'; bone = lambda n: arm.data.bones[n].head_local.copy()
    verts, wts, faces, uvs = [], [], [], []
    # ---- atlas: both views of the body, then both views of the head, larger
    xs = np.flatnonzero(front.any(0)); bx0, bx1 = xs[0]-6, xs[-1]+7; by0, by1 = hside-34, sole+5; bk = min(505/(bx1-bx0), 570/(by1-by0)); hy1 = chin+8; hm = front[:hy1].copy(); hm[hside+3:] &= np.abs(np.arange(w)-hcx) < 60
    hx = np.flatnonzero(hm[:hside].any(0)); hw = max(hcx-hx[0], hx[-1]-hcx)+7; hk2 = min(505/(2*hw), (A-12-570-6)/hy1)
    REC = {('body', 1): (3, 3, bk, bx0, by0), ('body', 0): (515, 3, bk, cb+cf-bx1, by0), ('head', 1): (3, 582, hk2, hcx-hw, 0), ('head', 0): (515, 582, hk2, cb+cf-hcx-hw, 0)}
    size = dict(body=(bx1-bx0, by1-by0), head=(2*hw, hy1)); atlas = np.zeros((A, A, 3), np.float32); ground = np.ones((A, A), bool); near = mask.copy()
    for _ in range(3): near |= shift(near, 1, 0) | shift(near, -1, 0) | shift(near, 1, 1) | shift(near, -1, 1)
    for (kind, f), (ax, ay, k, x0, y0) in REC.items():
        W, H_ = (int(q*k) for q in size[kind]); X = x0+(np.arange(W+4)-2+.5)/k-.5; Y = y0+(np.arange(H_+4)-2+.5)/k-.5; X = np.clip(X, 0, w-1.01); Y = np.clip(Y, 0, h-1.01)
        a, b = X.astype(int), Y.astype(int); u, v = (X-a)[None, :, None], (Y-b)[:, None, None]; g = lambda i, j: paint[np.ix_(b+j, a+i)]
        out = np.s_[ay-2:ay+H_+2, ax-2:ax+W+2]; atlas[out] = (g(0, 0)*(1-u)+g(1, 0)*u)*(1-v)+(g(0, 1)*(1-u)+g(1, 1)*u)*v; ground[out] = ~near[np.ix_(Y.round().astype(int), X.round().astype(int))]
        if name == 'Peacock' and kind == 'body' and not f:
            # The folded train is a separate mesh. Restore the cloth under
            # it using paint from the matching front kurta and trousers.
            dx = X[None,:]-cb
            row = Y[:,None]
            edge = np.interp(Y,[423,446,545,626,717,800,814],[21,52,58,56,42,14,0])[:,None]
            covered = (row >= 428) & (row < 814) & (abs(dx)<edge)
            trouser = cf + np.where(dx>=0,1,-1)*(48+abs(dx)*.24)
            replacement = np.where(row < 602,cf-dx,trouser)
            sx = np.rint(replacement).astype(int)
            sy = np.rint(row).astype(int)
            patch = paint[sy,sx]
            blend_edge = np.clip((edge-abs(dx))/8,0,1)*covered
            atlas[out] = atlas[out]*(1-blend_edge[...,None])+patch*blend_edge[...,None]
            ground[out] &= ~(covered & near[sy,sx])
    def at(kind, f, x, y):
        """Atlas place of a front-picture point, seen from the front or from the back."""
        ax, ay, k, x0, y0 = REC[kind, f]; W, H_ = size[kind]; x = x if f else cb+cf-x
        X, Y = min(max(x, 1), w-2), min(max(y, 1), h-2)
        if not core[int(Y), int(X)]:   # the two views differ by a few pixels: step to the nearest painted point
            q = np.argwhere(core[max(0, int(Y)-14):int(Y)+15, max(0, int(X)-14):int(X)+15])
            if len(q): o = np.array((min(int(Y), 14), min(int(X), 14))); n = q[((q-o)**2).sum(1).argmin()]-o; X, Y = X+n[1], Y+n[0]
        return ((ax+min(max(X-x0, 0), W)*k)/A, 1-(ay+min(max(Y-y0, 0), H_)*k)/A)
    # ---- one blown-up piece
    def piece(m, kind, place, weight, grid, up=False, down=False, tol=1.3, longest=30, row_of=lambda y: y, spread=.42, end=None, map_point=None):
        m = soft(m, 1) & m; rows = np.flatnonzero(m.any(1)); lo, hi = rows[0], end or rows[-1]+1; row_ = np.flatnonzero(m[hi-2]); cols = (row_[0]-4, row_[-1]+4) if down else (0, 1)
        if down: mid_ = np.split(row_, np.flatnonzero(np.diff(row_) > 40)+1); mid_ = min(mid_, key=lambda q: abs(q.mean()-cf)) if end and len(mid_) > 2 else row_; cols = (mid_[0]-4, mid_[-1]+4)
        hgt = bulge(m, up, down, hi, cols); d = depth_in(m, up, down, hi, cols); low = lambda x, y: down and hi-3 < y < hi+3 and cols[0] <= x <= cols[1]
        ring = simplify(trace(m), tol, longest); ring[:, 1] = np.where(up & (ring[:, 1] < lo+3), lo, np.where(down & (abs(ring[:, 1]-hi) < 3) & (ring[:, 0] > cols[0]) & (ring[:, 0] < cols[1]), hi, ring[:, 1])); mh, mw = m.shape; look = lambda t, x, y: float(t[min(mh-1, max(0, int(y)))][min(mw-1, max(0, int(x)))])
        full = []
        for i, p in enumerate(ring):              # an open end needs points along its edge to keep its curve
            q = ring[(i+1) % len(ring)]; full.append(p); on = (up and max(p[1], q[1]) < lo+2) or (low(*p) and low(*q)); n = int(math.hypot(*(q-p))/(grid*.7)) if on else 0
            full += [p+(q-p)*k/(n+1) for k in range(1, n+1)]
        ring = np.array(full); gy, gx = np.gradient(sum(shift(shift(d, i, 0), j, 1) for i in (-1, 0, 1) for j in (-1, 0, 1))/9)
        def inward(x, y, n=60):
            """Walk uphill to the middle line. Returns the path."""
            path = [(x, y, look(d, x, y))]
            for _ in range(n):
                a, b = look(gx, x, y), look(gy, x, y); l = math.hypot(a, b)
                if l < .35: break
                x += a/l; y += b/l; path.append((x, y, look(d, x, y)))
            return path
        pts = [tuple(p) for p in ring]; N = len(pts); inner = []
        for i, p in enumerate(ring):
            t = ring[(i+1) % N]-ring[i-1]; l = math.hypot(*t) or 1; n = (-t[1]/l, t[0]/l); on = (up and p[1] < lo+2) or low(*p)
            if on: continue
            path = inward(p[0]+n[0]*1.5, p[1]+n[1]*1.5); r = max(q[2] for q in path); want = r if r < 9 else r*.36; q = next((q for q in path if q[2] >= want-.5), path[-1]); inner.append((q[0], q[1], max(2.6, min(r, 30)*.55)))
        for y in np.arange(lo+grid*.5, rows[-1], grid):
            for x in np.arange(xs[0]-3, xs[-1]+3, grid):
                if look(d, x, y) > 9 and look(d, x, y) > grid*.45: inner.append((x, y, grid*.62))
        kept = []
        for x, y, r in inner:
            if all((x-a)**2+(y-b)**2 > r*r for a, b in kept) and all((x-a)**2+(y-b)**2 > (r*.55)**2 for a, b in pts[:N]): kept.append((x, y))
        pts += kept; cv, _, cfs, src, _, _ = delaunay_2d_cdt([V(p) for p in pts], [(i, (i+1) % N) for i in range(N)], [], 1, 1e-4)
        ids = {1: [], 0: []}; uv = {1: [], 0: []}; edge = [min(o) < N if o else True for o in src]
        for i, p in enumerate(cv):
            x, y = p; yi = max(lo+2, y) if up else y; yi = min(yi, hi-3) if low(x, y) else yi; hh = look(hgt, x, yi); rim = edge[i] and not ((up and y < lo+2) or low(x, y)); path = inward(x, yi); r = max(q[2] for q in path); hh = 0 if rim else max(hh, .8)
            c = 0 if r < 3 or rim is None else max(0, 1-(0 if rim else look(d, x, yi))/r); k = 1-math.acos(min(1, c))/(math.pi/2); back = max(0, c-((1-spread)*c+spread*k))*r if not rim else min(2.5, r*.3); e = path[min(len(path)-1, int(back))]
            for f in (1, 0):
                if rim and not f: ids[0].append(ids[1][-1])
                else:
                    pos = place(x, y, hh, f); verts.append(pos); wts.append(weight(x, y, pos, f, rim)); ids[f].append(len(verts)-1)
                uv_x, uv_y = e[0], row_of(e[1])
                if map_point:
                    uv_x, uv_y = map_point(uv_x,uv_y)
                uv[f].append(at(kind, f, uv_x, uv_y))
        for t in cfs:
            for f in (1, 0):
                o = [ids[f][i] for i in t]
                if len(set(o)) < 3: continue
                a, b, c = (cv[i] for i in t[:3]); turn = (b-a).cross(c-a) > 0     # picture y runs down
                q = list(t) if turn != bool(f) else list(t)[::-1]
                faces.append([ids[f][i] for i in q]); uvs.append([uv[f][i] for i in q])
    # ---- head
    def head_weight(x, y, p, front, rim):
        base = mix('Head', 'Neck', (y-hside+12)/90)
        if name == 'Peacock':
            base = mix('Head','Neck',ease(119,hside-6,y))
        if not front or rim: return base
        side = 'L' if x > hcx else 'R'
        dx = abs(x-hcx)
        jaw = ease(mz+mb*.22, chin, y)*(1-ease(ma*.75, ma*1.5, dx))*(1-ease(chin+2, chin+12, y))
        if name == 'Peacock':
            jaw *= 1-ease(mz+18,mz+42,y)
        if jaw: return blend(base, {'Jaw':1}, jaw)
        eye = math.exp(-((dx-ed)/11)**2-((y-ey)/8)**2)
        return blend(base, mix('Eye'+side, 'Lid'+side, (ey+3-y)/6), .32*eye)
    def add_head():
        piece(hm, 'head', place_head, head_weight, C.get('grid',8), tol=1.35, longest=21)
    cut = lambda x: hside+(chin-hside)*max(0, 1-((x-hcx)/(neckw*1.25))**2); X = np.arange(w); line = np.array([cut(x) for x in X]); Y = np.arange(h)[:, None]
    hm = front & (Y < line); mz, ma, mb, ml = C.get('muzzle', (1, 1, 1, 1)); oy = bone('Head').y
    def place_head(x, y, d, f):
        dx = x-hcx; o = -d*s*(.95 if f else 1.12)*(1 if f else -1)
        if f: q = ((dx/ma)**2+((y-mz)/mb)**2)**.5; o -= ml*(1-ease(.25, 1.75, q)); o -= .010*math.exp(-((abs(dx)-ed)/13)**2-((y-ey+13)/8)**2)-.008*math.exp(-((abs(dx)-ed)/10)**2-((y-ey)/7)**2)
        return V(((x-cf)*s, oy+.004+o, (sole-y)*s))
    from heads import HEADS
    scan = not worn and name in HEADS
    if scan:
        import heads, silhouette
        side_ = silhouette.profile(C['pic'], sole, np.flatnonzero(front.sum(1) > 3)[0]); q = heads.HEADS[name]; k_, eye_row, mid_ = heads.match(name, front, (hcx, ed, ey), hside)
        def head_point(x, y, z): return (x+mid_-cf)*s, -(z+ahead_)*s, (sole-y)*s
        reach_ = heads.Head(name); ahead_ = float(np.median([-side_[int(y), 0]-np.interp(q['eye'][1]+(y-eye_row)*k_, np.arange(len(reach_.fore)), reach_.fore)/k_ for y in range(int(eye_row), chin-6)]))
        atlas[575:], ground[575:] = 0, True
        head_first = len(verts); _, _, eyes_at = heads.build(name, (mid_, eye_row, k_), s, head_point, lambda x, y, z: head_weight(x+mid_, y, None, z > 0, False), atlas, ground, verts, wts, faces, uvs, (460, 584, 558, 434) if name == 'Peacock' else (4, 584, 1014, 434), (min(chin, hside-16), hside, neckw*.9, *(-silhouette.collar(side_, hside)[hside+4]*(.93, .9)-ahead_)))
    elif not worn: add_head()
    head_last = len(verts)
    if name == 'Rhino' and not scan:
        # Nasal horn in profile. The foot enters the muzzle and the tip curves back.
        rings = []
        for y,depth,radius in [(132,.252,.038),(113,.292,.032),(84,.312,.017),(55,.301,.003)]:
            ring = []
            for i in range(8):
                a = math.tau*i/8
                ring.append(len(verts))
                verts.append(V((radius*math.cos(a),-depth+radius*math.sin(a),(sole-y)*s)))
                wts.append({'Head':1})
            rings.append(ring)
        for j,(a,b) in enumerate(zip(rings,rings[1:])):
            for i in range(8):
                faces.append([a[i-1],a[i],b[i],b[i-1]])
                y = 114-j*15
                uvs.append([at('head',1,hcx+dx,y+dy) for dx,dy in [(-5,0),(5,0),(4,-15),(-4,-15)]])
        for ring in (rings[0][::-1],rings[-1]):
            faces.append(ring)
            uvs.append([at('head',1,hcx+6*math.cos(i*math.pi/4),100+6*math.sin(i*math.pi/4)) for i in range(8)])
    # ---- body with both arms
    ax_ = (Q-P); al = ax_.length; ad = ax_/al; aw = C['aw']; hem = C['hem'][0]; far = (np.abs(X-cf)-(P.x-cf))*ad.x+(Y-P.y)*ad.y > al*.45; far = far & (np.abs((np.abs(X-cf)-(P.x-cf))*ad.y-(Y-P.y)*ad.x) < 95); bm = front & ((Y < hem) | far) & ((Y >= line) | ((np.abs(X-hcx) < neckw) & (Y > line-26)))
    if worn: bm = front & ((Y < hem) | far) & (Y >= hside) & ((Y >= hside+34) | (np.abs(X-hcx) < C['head'][3]+12+(Y-hside)*4))
    if not worn:        # hair of the head that hangs beside the neck is no cloth: above the thinnest row the body is as thin as there
        for sg in (1, -1):
            wide = [np.argmin(np.r_[front[y, hcx::sg], False]) for y in range(hside, hside+40)]; thin = C.get('collar', hside+int(np.argmin(wide)))-hside; bm[:hside+thin] &= (X-hcx)*sg <= min(wide[thin], neckw)
    reach = (bone('HandL')-bone('UpperArmL')).length/s/al if worn else 1      # the hero's arm is a little longer than the painted one
    bm &= ~(((np.abs(X-cf)-(P.x-cf))*ad.x+(Y-P.y)*ad.y > al*(1.10 if worn else 1.06)) & far)
    hipz = bone('Hips').z
    armx = lambda x, y: ((abs(x-cf)+cf-P.x)*ad.x+(y-P.y)*ad.y, (abs(x-cf)+cf-P.x)*ad.y-(y-P.y)*ad.x)     # along the arm, and across it towards the thumb
    def armness(x, y): t, u = armx(x, y); t /= al; return ease(-.20, .16, t)*(1-ease(*((1.05*aw, 1.6*aw) if t < .7 else (62, 80)), abs(u)))*beside(x, y)
    def beside(x, y):     # a loose vest stays on the chest right up to its painted edge, given as (row, column)
        if 'vest' not in C: return 1
        q = np.interp(y, *zip(*C['vest'])); return 1-ease(275, 315, y)*(1-ease(q+2, q+9, abs(x-cf)+cf))
    if C.get('wings'):
        # The loose feathers painted below the sleeve are left out: a bird shows its wings only when it opens them.
        dx = np.abs(X-cf)-(P.x-cf)
        across_arm = dx*ad.y-(Y-P.y)*ad.x
        flight = front & (np.abs(X-cf)>75) & (Y>235) & (Y<508) & (across_arm < -aw*.48) & (across_arm > -137)
        flight &= ~((dx*ad.x+(Y-P.y)*ad.y > al*.70) & (across_arm > -57*np.clip((dx*ad.x+(Y-P.y)*ad.y-al*.70)/(al*.2),0,1)-aw*.48))      # the painted fingers beside the feathers
        bm &= ~flight | (across_arm > -aw)
    chest = C.get('chest', 2.15); limit = lambda d, cap: d*cap/(d**4+cap**4)**.25 if d else 0      # a body is flatter than it is wide
    waist = lambda y, f, a: 1-math.exp(-(((sole-y)*s-hipz-.16)/.11)**2)*a*(C.get('waist', .10) if f else .20)
    def place_body(x, y, d, f):
        t, u = armx(x, y); a = armness(x, y); up_ = (1-ease(P.y-12, P.y+30, y))*(1-ease(neckw, neckw*1.6, abs(x-hcx))); k = C['thick']+(1-C['thick'])*max(a*.92, up_); k *= 1-.38*ease(1.0, 1.12, t/al)*a; k *= 1+.07*ease(hem-30, hem, y)*(1-a); cap = aw*(1.0*a+(1-a)*chest)
        if worn: cap += (C['neck']*(.9 if f else 1.06)-cap)*(1-ease(hside+4, hside+46, y))*up_       # the collar follows the hero's neck
        d = limit(d*k, cap)*waist(y, f, 1-a); o = d*s*(1 if f else -1); sg = 1 if x > cf else -1
        if a > 0 and reach != 1: e_ = max(0, t)*(reach-1)*a; x += sg*ad.x*e_; y += ad.y*e_
        base = V(((x-cf)*s*(1+.03*ease(hem-30, hem, y)*(1-a)), -o, (sole-y)*s))
        if not worn:
            side = 'L' if sg > 0 else 'R'
            shoulder, elbow, wrist = (bone(j+side) for j in ('UpperArm','LowerArm','Hand'))
            k = t/al
            center = shoulder.lerp(elbow,k/.535) if k < .535 else elbow.lerp(wrist,(k-.535)/.465)
            # The picture shows the palm. At rest the thumb points forward, as on the heroes, so the forearm turns by a quarter on its way to the wrist.
            turn = ease(.42,1,k)*math.pi/2*a
            across = V((sg*ad.y,0,ad.x))
            forward = V((0,-1,0))
            axis = V((sg*(P.x+ad.x*t-cf)*s, 0, (sole-P.y-ad.y*t)*s)).lerp(center, a*ease(.58,1.02,k))
            sleeve = axis + across*(u*s*math.cos(turn)-o*math.sin(turn)) + forward*(o*math.cos(turn)+u*s*math.sin(turn))
            return base.lerp(sleeve, ease(.36,.50,k)*a)
        if a > .5 and t/al > .5:     # turn the forearm so the palm faces the body, as the clips expect
            q = ease(.52, 1.0, t/al)*math.pi/2; c = V((sg*(P.x+ad.x*t*reach-cf)*s, 0, (sole-P.y-ad.y*t*reach)*s)); n = V((sg*ad.y, 0, ad.x)); fw = V((0, -1, 0)); base = c+(n*(u*s)+fw*o)*math.cos(q)+(fw*(u*s)-n*o)*math.sin(q)
        return base+V((0, bone('LowerArmL').y*.6*a, 0))
    zb, zc2, zn2, zh = (bone(n).z for n in ('Spine', 'Chest', 'Neck', 'Head'))
    def spine(z): return mix('Hips', 'Spine', (z-hipz)/(zb-hipz)) if z < zb else mix('Spine', 'Chest', (z-zb)/(zc2-zb)) if z < zc2 else {'Chest': 1} if z < zn2-.03 else mix('Chest', 'Neck', (z-zn2+.03)/.07) if z < zn2+.04 else mix('Neck', 'Head', (z-zn2-.04)/.09)
    coat = bone('CoatFL').z; fe = .535
    def weight_body(x, y, p, f, rim):
        z_ = (sole-y)*s; b = spine(z_); sg = 'L' if x > cf else 'R'
        if z_ < coat: q = .8*min(1, 1.5*(coat-z_)/.42); l = ease(-.05, .05, (x-cf)*s); fr = .5 if rim else 1 if f else 0; b = blend(b, {'CoatFL': fr*l, 'CoatFR': fr*(1-l), 'CoatBL': (1-fr)*l, 'CoatBR': (1-fr)*(1-l)}, q)
        if name == 'Peacock':
            collar = (1-ease(hside-2,hside+50,y))*(1-ease(neckw,neckw*1.7,abs(x-hcx)))
            b = blend(b, {'Neck':1}, collar)
        a = armness(x, y)
        if a == 0: return b
        t, u = armx(x, y); t /= al; sh, up, low, tw, hd = (n+sg for n in ('Shoulder', 'UpperArm', 'LowerArm', 'LowerArmTwist', 'Hand'))
        if t < .22: v = mix(sh, up, .35+(t-.02)/.18)
        elif t < .72: v = mix(up, low, (t-fe+.09)/.18)
        elif t < .97: v = mix(low, tw, (t-.70)/.2)
        else: v = mix(tw, hd, (t-.97)/.07)
        g = (t-1)*al
        if u > 21 and 8 < g < 62: v = mix('Thumb'+sg, 'Thumb2'+sg, (g-24)/16) if g > 16 else mix(hd, 'Thumb'+sg, (g-6)/10)
        elif g > 34: v = mix(hd, 'Middle'+sg, (g-34)/9) if g < 45 else mix('Middle'+sg, 'Middle2'+sg, (g-46)/10) if g < 58 else mix('Middle2'+sg, 'Middle3'+sg, (g-58)/10)
        return blend(b, v, a)
    if name == 'Peacock':
        original_body = place_body
        def place_body(x, y, d, f):
            p = original_body(x,y,d,f)
            if not f and abs(x-cf)<114:
                edge = ease(hem-56,hem,y)
                roundness = ease(22,112,abs(x-cf))
                p.y -= edge*(.018+.050*roundness)
                p.z += edge*.027*roundness
            return p
    coat_first = len(faces)
    piece(bm, 'body', place_body, weight_body, 27 if worn else 20, up=worn, down=True, tol=1.4, longest=34, end=hem)
    coat_last = len(faces); body_faces = {id(f) for f in faces[coat_first:coat_last]}
    # ---- legs, and a wrapped cloth over them when there is one
    kz, az = bone('LowerLegL').z, bone('FootL').z
    # The feet stand on their bones. The leg goes out to them step by step and is there above the row where the foot is joined on.
    leg_out = lambda row: 0 if worn else (bone('FootL').x/s-C['legs'][2])*(1-ease(max(az, 121*s), kz, (sole-row)*s))*(.32 if name == 'Peacock' else 1)
    def lower(top_row, end_row, wrap, slim):
        def place(x, y, d, f):
            t = 1-ease(top_row, top_row+26, y); q = 1-.09*t-(.0 if not slim else .02); z_ = (sole-y)*s; k = C['thick'] if wrap else C['thick']+(.96-C['thick'])*ease(0, .30, hipz-z_)
            mid = 0 if y < 560 or wrap else (1 if x > cf else -1)*C['legs'][1]*1.05; yc = bone('LowerLegL').y+(bone('FootL').y-bone('LowerLegL').y)*max(0, min(1, (kz-z_)/(kz-az)))
            if not worn and not wrap:
                # Align the trouser cuffs with the shared ankle, keeping the painted leg width.
                x += (1 if x > cf else -1)*leg_out(y)
            d = limit(d*k, aw*chest*(.90+.12*ease(top_row, top_row+60, y)))*q*waist(y, f, 1)
            if name == 'Peacock':
                # Seat the waistband inside the tunic while moving and let
                # the trouser volume return below the embroidered edge.
                tuck = 1-ease(top_row+6,top_row+41,y)
                x = cf+(x-cf)*(1-.11*tuck)
                d *= 1-.68*tuck
            return V(((mid+(x-cf-mid)*q)*s, yc-d*s*(1 if f else -1), z_))
        def weight(x, y, p, f, rim):
            z_ = (sole-y)*s; l = ease(-.11, .11, p.x) if wrap else ease(-C.get('join', .045), C.get('join', .045), p.x); o = {}
            for sd, v in (('L', l), ('R', 1-l)):
                if v > 0:
                    q = mix('Hips', 'UpperLeg'+sd, (hipz+.05-z_)/.13) if z_ > kz+.10 else mix('UpperLeg'+sd, 'LowerLeg'+sd, (kz+.075-z_)/.15*(.75 if wrap else 1)) if z_ > az+.05 else mix('LowerLeg'+sd, 'Foot'+sd, (az+.05-z_)/.06)
                    for n, e in q.items(): o[n] = o.get(n, 0)+e*v
            if name == 'Peacock':
                # Share the hem's deformation in the concealed overlap.
                # Otherwise the raised thigh can cut through the border.
                overlap = 1-ease(top_row+5,top_row+53,y)
                o = blend(o,weight_body(x,y,p,f,rim),overlap)
            return o
        start = top_row-(6 if C.get('tucked') else C.get('under', 34)); m = front & (Y >= start) & (Y < end_row) & (np.abs(X-cf) < 165)
        for y in range(start, top_row+3):       # above the hem the cloth is hidden: keep only what lies under it
            m[y] &= front[top_row+3] | front[min(h-1, top_row+12)]
        if wrap:      # grey checks look like the grey background, so close the bites they leave in the outline
            for y in range(start, end_row): q = np.flatnonzero(m[max(start, y-14):min(end_row, y+15)].any(0)); m[y, q[0]:q[-1]+1] = True
        on = np.flatnonzero(m[end_row-1]); split = slim and np.diff(on).max() > 5 and not m[start:start+40, int(cf)].any()
        def trouser_paint(x,y):
            # The front kurta covers the trousers in the drawing. Sample
            # actual green below it, away from the gap between the legs.
            if y < 650:
                dx = abs(x-cf)
                x = cf + math.copysign(dx+23*(1-ease(0,50,dx)),x-cf)
                y = 628 + (y-606)*.5
            return x,y
        for part in ([m & (X < cf), m & (X >= cf)] if split else [m]):
            piece(part, 'body', place, weight, C.get('leg_grid', 26), up=True, down=True,
                  tol=1.5, longest=36, row_of=lambda y: y if y > top_row+4 else 2*(top_row+4)-y,
                  map_point=trouser_paint if name=='Peacock' else None)
    trouser_first, trouser_face_first = len(verts), len(faces)
    ends = [*C['hem'][1:], C.get('end', sole-92 if C.get('shoe') else sole-ANKLE+20)]
    for i, (a, b) in enumerate(zip(C['hem'], ends)): lower(a, b, bool(C.get('lungi')) and i == 0, i > 0)
    trouser_last, trouser_face_last = len(verts), len(faces); leg_faces = {id(f) for f in faces[trouser_face_first:trouser_face_last]}
    if worn:
        cuffs(S0, bone, body_faces, verts, wts, faces, uvs, at, REC['body', 1], REC['body', 0], cf, cb, P, Q)
        return dress(name, C, arm, verts, wts, faces, uvs, atlas, ground)
    # The shared fingers and soles carry the exact weights used to solve each ride.
    # Project this person's palm and shoe paint onto the matching atlas islands.
    hero = SIZES[C['size']]
    with bpy.data.libraries.load(str(root/f'blender/heroes/{hero}.blend')) as (a,b): b.objects = [hero]
    source = b.objects[0]
    me = source.data
    names = [g.name for g in source.vertex_groups]
    uv = me.uv_layers[0].data
    ids = {}
    shoe = np.flatnonzero(front[sole-22] & (X > cf))
    original = source.find_armature()
    wrist = {sd:arm.data.bones['Hand'+sd].matrix_local @ original.data.bones['Hand'+sd].matrix_local.inverted() for sd in 'LR'}
    for face in me.polygons:
        corners = [uv[i].uv for i in face.loop_indices]
        x = sum(t.x for t in corners)*A/len(corners)
        y = (1-sum(t.y for t in corners)/len(corners))*A
        foot = 589 <= x <= 741 and 731 <= y <= 953 or 949 <= x <= 1011 and 911 <= y <= 953
        if not foot or C.get('shoe'): continue
        coords = []
        for i,t in zip(face.vertices,corners):
            v = me.vertices[i]
            if i not in ids:
                ids[i] = len(verts)
                verts.append(v.co.copy())
                wts.append({names[g.group]:g.weight for g in v.groups})
            sg = 1 if v.co.x > 0 else -1
            dx = (abs(v.co.x)-bone('FootL').x)/.10
            px = shoe.mean()+dx*(shoe[-1]-shoe[0])*.38
            py = sole-6-min(54, v.co.z/s+max(0,v.co.y+.16)*55)
            coords.append(at('body',1,cf+sg*(px-cf),py))
        faces.append([ids[i] for i in face.vertices])
        uvs.append(coords)
    own = {sd: tuple(original.data.bones[n+sd].head_local.copy() for n in ('LowerArm', 'Hand')) for sd in 'LR'}
    bpy.data.objects.remove(source)
    bpy.data.orphans_purge(do_recursive=True)
    from silhouette import profile, fit_depth
    side = profile(C['pic'],sole,np.flatnonzero(front.sum(1)>3)[0])
    if side is not None:
        from silhouette import collar
        side = collar(side, hside, bool(scan)); fit_depth(verts,wts,faces,side,sole,s,hside,front,cf,head_last,bool(scan),leg_out)
    if name != 'Peacock':       # the top of the trousers hides under the shirt: keep it clear of the cloth above
        for v in verts[trouser_first:trouser_last]:
            tuck = .014*(1-ease(hem-12, hem+4, sole-v.z/s))
            if tuck: q = V((v.x, v.y, 0)); v -= q.normalized()*min(tuck, q.length*.5)
    if name == 'Peacock':
        # Fold the cut edge of the cuff inward toward the bare ankle.
        # Blend over the adjacent ring so the side profile stays continuous.
        for vertex in verts[trouser_first:trouser_last]:
            height = vertex.z/s        # not h: that is the picture's height, which at() needs
            row = sole-height
            # The final profile fit measures the composite silhouette. Keep
            # the hidden front of the trousers back under the moving hem.
            if vertex.y < -.084:
                underlap = 1-ease(hem+16,hem+62,row)
                vertex.y += (-.084-vertex.y)*underlap
            cuff = 1-ease(100,330,height)       # his side picture has the train behind the legs: narrow to the ankle
            ankle = bone('FootL' if vertex.x>0 else 'FootR')
            if vertex.y>ankle.y:
                vertex.y -= cuff*(vertex.y-ankle.y)*.58
        # Give the side panel its own projection so it cannot stretch the
        # dark outline of the front/back paintings around the seam.
        patch_x, patch_y = 282, 590
        width, height = 162, 170
        v_rows = np.linspace(465,hem,height)
        u_cols = np.linspace(cf-42,cf+42,width)
        pixels = paint[np.ix_(np.rint(v_rows).astype(int),np.rint(u_cols).astype(int))]
        atlas[patch_y-4:patch_y+height+4,patch_x-4:patch_x+width+4] = np.pad(
            pixels,((4,4),(4,4),(0,0)),mode='edge')
        ground[patch_y-4:patch_y+height+4,patch_x-4:patch_x+width+4] = False
        for index in range(coat_first,coat_last):
            a,b,c = (verts[v] for v in faces[index])
            normal = (b-a).cross(c-a).normalized()
            points = [verts[v] for v in faces[index]]
            rows = [sole-v.z/s for v in points]
            if abs(normal.x)<.53 or min(rows)<465 or max(rows)>hem+8:
                continue
            side_sign = 1 if normal.x>0 else -1
            uvs[index] = [
                ((patch_x+(width-1)*min(1,max(0,.5+v.y*side_sign/.38)))/A,
                 1-(patch_y+(height-1)*min(1,max(0,(row-465)/(hem-465))))/A)
                for v,row in zip(points,rows)
            ]
        # Project the hidden upper trouser panels by their surface direction.
        # This avoids pinching a front UV row into the depth of the waistband.
        trouser_x, trouser_y = 290, 788
        swatch_x = np.rint(np.linspace(cf+39,cf+65,124)).astype(int)
        swatch_y = np.rint(np.linspace(623,sole-92,200)).astype(int)
        atlas[trouser_y-4:trouser_y+204,trouser_x-4:trouser_x+128] = np.pad(
            paint[np.ix_(swatch_y,swatch_x)],((4,4),(4,4),(0,0)),mode='edge')
        ground[trouser_y-4:trouser_y+204,trouser_x-4:trouser_x+128] = False
        for index in range(trouser_face_first,trouser_face_last):
            points = [verts[v] for v in faces[index]]
            a,b,c = points
            normal = (b-a).cross(c-a).normalized()
            axis = max(range(3),key=lambda k:abs(normal[k]))
            if axis==1 and max(sole-v.z/s for v in points)>662:
                continue
            uv_axes = ((1,2),(0,2),(0,1))[axis]
            def cloth_uv(v):
                u = .5+v[uv_axes[0]]/.46
                t = (sole-v.z/s-576)/(sole-92-576) if axis!=2 else .5+v.y/.46
                return ((trouser_x+123*min(1,max(0,u)))/A,
                        1-(trouser_y+199*min(1,max(0,t)))/A)
            uvs[index] = [cloth_uv(v) for v in points]
    if C.get('shoe'):
        from footwear import footwear, paint_profile
        profile_uv = paint_profile(C['pic'],atlas,ground,side,sole,np.flatnonzero(front.sum(1)>3)[0],grow)
        SPOTS['shoe'] = (903, 423, 116, 78); moved = foot_shift(name, C, bone, s); first = len(verts)
        tops = footwear(C['shoe'],verts,wts,faces,uvs,at,cf,sole,s,bone,profile_uv,front,side,peacock=name=="Peacock",shift=moved)
        middle = [v.x/s for v in verts[first:] if v.x > 0 and v.z/s < 30]; print('FOOT', name, 'middle', round((min(middle)+max(middle))/2), 'bone', round(bone('FootL').x/s), 'moved', round(moved))
    # ---- masks: R roughness, G metal, B occlusion
    rma = np.zeros((A, A, 3), np.float32); rma[...] = (.88, 0, 1); yy, xx = np.mgrid[:A, :A]
    def spot(kind, x, y, rx, ry, v): ax, ay, k, x0, y0 = REC[kind, 1]; t = ((xx-ax-(x-x0)*k)/(rx*k))**2+((yy-ay-(y-y0)*k)/(ry*k))**2 < 1; rma[t] = v
    if scan:
        for u, v in eyes_at.values(): rma[((xx-u*A)/15)**2+((yy-(1-v)*A)/12)**2 < 1] = (.12, 0, 1)
    else:
        for sg in (1, -1): spot('head', hcx+sg*ed, ey, 5, 4, (.12, 0, 1))
        spot('head', hcx, C['nose'][0], C['nose'][1], C['nose'][1]*.8, (.42, 0, 1))
    if 'badge' in C: spot('body', *C['badge'], 15, 17, (.36, .8, 1))
    tail_rect = add_tail(name, arm, verts, wts, faces, uvs, atlas, ground, A)
    add_hands(name, C, S0, bone, body_faces, leg_faces, tops, sole, own, wrist, verts, wts, faces, uvs, atlas, ground, at, REC, (paint, mask, cf, cb, P, Q))
    if tail_rect: SPOTS['tail'] = tail_rect
    if name == 'Peacock': SPOTS.update(otherA=(282, 590, 162, 170), otherB=(290, 788, 124, 200))
    if name != 'Peacock':       # his cloth patches lie between the parts
        import sheet
        atlas, rma, ground, moved = sheet.pack(verts, wts, faces, uvs, atlas, rma, ground, paint, REC, SPOTS, 576)
        if tail_rect: (x, y), (x2, y2) = (moved['tail'][0](np.array(q, float)) for q in (tail_rect[:2], (tail_rect[0]+tail_rect[2], tail_rect[1]+tail_rect[3]))); tail_rect = (x, y, x2-x, y2-y)
    if scan: atlas = wrap_head(C['pic'], heads.HEADS[name], (mid_, eye_row, k_, ahead_, cf, sole, s), head_first, head_last, verts, faces, uvs, atlas)
    save(name, C, arm, verts, wts, faces, uvs, atlas, rma, ground, profile=side, sole=sole, scale=s, front=front, tail_rect=tail_rect)

def wrap_head(pic, marks, fit, first, last, verts, faces, uvs, atlas):
    """Lay the paintings and depth maps from the other angles round the head. The picture of the rig is <pic>_head_views.json."""
    import json; sys.path.insert(0, str(root/'scripts/tools')); import rig360
    note = root/f'concept/people/{pic}_head_views.json'
    more = note.exists() and (root/f'concept/people/{pic}_head_a.webp').exists()        # without other angles the head only goes through the noise filter
    note = json.loads(note.read_text()) if more else dict(sheets={}); mid, row, k, ahead, cx, sole, s = fit; views = []; u = .002; g = u*k/s
    def load(p): im = bpy.data.images.load(str(p)); im.colorspace_settings.name = 'Non-Color'; w, h = im.size; q = np.array(im.pixels[:], np.float32).reshape(h, w, 4)[::-1, :, :3].copy(); bpy.data.images.remove(im); return q
    for tag, sides in note['sheets'].items():
        paint, grey = load(root/f'concept/people/{pic}_head_{tag}.webp'), load(root/f'concept/people/{pic}_head_{tag}_depth.webp').mean(2); w = paint.shape[1]//len(sides); ground = np.median(paint[:12, :12].reshape(-1, 3), 0)
        for n, (turn, high) in enumerate(sides):
            for sg in ((1, -1) if turn % 180 else (1,)):      # the head is the same on both sides
                p, d = (q[:, n*w:(n+1)*w][:, ::sg] for q in (paint, grey)); views.append(rig360.View(p, d, sg*turn, high, note['mid'], note['px'], ground))
    # the guide was made in pixels of the head picture: bring the head there and back
    P = np.array([v[:] for v in verts[first:last]]); G = np.stack([(P[:, 0]/s-(mid-cx))*g*s, (P[:, 1]/s+ahead)*g*s, (P[:, 2]/s-(sole-row))*g*s], 1); own = [i for i, f in enumerate(faces) if min(f) >= first and max(f) < last]; T, U, back = [], [], []
    for i in own:
        f, c = faces[i], uvs[i]
        for j in range(1, len(f)-1): T.append([f[0]-first, f[j]-first, f[j+1]-first]); U.append([c[0], c[j], c[j+1]])
    T, U = np.array(T), np.array(U)
    for v in views: v.look(G, T)
    low = G[:, 2].min(); hold = np.clip(1-(G[:, 2]-low-.10)/.12, 0, 1); before = rig360.unseen(G, T, views) if more else 0; new = rig360.shape(G, T, views, hold, reach=.008) if more else G
    N = rig360.normals(new, T); good = np.max([rig360.Side(*q, new, T).facing(new, N) for q in ((0, 0), (90, 0), (180, 0), (270, 0))], 0)
    for v in views: v.look(new, T); v.bend(new, T, U, atlas, good)
    ex, ey = marks['eye']; ez = marks['axis']-marks['eye_side'][0]; rows_ = [f for f, _ in marks.get('lines', [])]
    def keep(p):      # eyes, nose and mouth have one owner
        x, z, y = np.abs(p[:, 0])/u, -p[:, 1]/u, ey-p[:, 2]/u-ey; soft = lambda d, r: np.clip((r*1.7-d)/(r*.7), 0, 1); out = soft(np.sqrt((x-ex)**2+(y-ey)**2+((z-ez)*.7)**2), 48)
        if rows_: out = np.maximum(out, np.clip((y-rows_[0]+45)/25, 0, 1)*np.clip((rows_[-1]-y+4)/14, 0, 1)*np.clip((z-ez+70)/40, 0, 1))
        return out
    atlas, part, poor = rig360.cover(new, T, U, atlas, views, keep=keep); print('WRAP', pic, len(views), 'views, outlines agree', [round(v.same, 2) for v in views], 'depth', [round(v.same_depth, 2) for v in views], 'pulled', [round(v.pulled, 1) for v in views], 'moved', round(float(np.linalg.norm(new-G, axis=1).mean()/g*1000), 1), 'mm, repainted', round(part*100), '%, cleaned', round(poor*100, 1), '%, not seen by the new angles', round(before*100, 1), '%')
    if not more: return atlas
    for i, q in enumerate(new): verts[first+i] = V((q[0]/g+(mid-cx)*s, q[1]/g-ahead*s, q[2]/g+(sole-row)*s))
    return atlas

# Feathers hang beside these palms: middle of the palm, its radius and the tip of the smallest finger, from the wrist. In front, then behind.
BESIDE = dict(Eagle=((20, 30, 22, (7, 95)), (20, 30, 22, (7, 94))), Parrot=((18, 38, 18, (14, 83)), (18, 38, 18, (21, 84))))
SPOTS = {}
STUDIO = {}         # the grey behind each picture
OPEN = dict(Peacock='Peahen')       # his own picture shows closed hands from the side: take the open ones of the peahen in his colour

def add_hands(name, C, S0, bone, part, legs, tops, sole, own, wrist, verts, wts, faces, uvs, atlas, ground, at, REC, mine):
    """The shared hand, painted with this person's own palm and back, and joined to the forearm."""
    import hands
    def views(paint, mask, cf, cb):       # the back view is turned over so that both share one set of marks
        k = cb+cf-paint.shape[1]+1; return (paint, mask), (np.roll(paint[:, ::-1], k, 1), np.roll(mask[:, ::-1], k, 1))
    def read(paint, mask, cf, cb, P, Q, who):
        ad = (Q-P).normalized(); return [(p, *hands.fingers(m, Q, ad, BESIDE[who][k] if who in BESIDE else None)) for k, (p, m) in enumerate(views(paint, mask, cf, cb))], Q, ad
    paint, mask, cf, cb, P, Q = mine; ad = (Q-P).normalized(); side = V((ad.y, -ad.x)); tone = None; who = OPEN.get(name, name)
    if who == name: seen, q, a = read(*mine, name)
    else:
        O = PEOPLE[who]; im = bpy.data.images.load(str(root/f'concept/people/npc_{O["pic"]}.webp')); w, h = im.size; pic = np.array(im.pixels[:], np.float32).reshape(h, w, 4)[::-1, :, :3].copy(); bpy.data.images.remove(im)
        m = figure(pic, .03); STUDIO[who] = np.median(pic[:8].reshape(-1, 3), 0); 
        inner = m.copy()
        for _ in range(3): inner[1:-1, 1:-1] &= inner[:-2, 1:-1] & inner[2:, 1:-1] & inner[1:-1, :-2] & inner[1:-1, 2:]
        seen, q, a = read(grow(pic*inner[..., None], inner, 30), m, O['cx'], O['back'], *map(V, O['arm']), who)
        spot = lambda p, c, d: np.median(p[int(c.y+d.y*16)-4:int(c.y+d.y*16)+5, int(c.x+d.x*16)-4:int(c.x+d.x*16)+5], (0, 1)); tone = [spot(paint, Q, ad)/spot(seen[1][0], q, a)]*2
    look_ = []
    for i, (p, F, wide) in enumerate(seen):
        H = hands.Painted(S0, F, wide, q, a); points = [H.point('Palm', u, v) for u in (-1, 1) for v in (0, 1)]+[H.point(n, u, v) for n in hands.NAMES for u in (-1, 1) for v in (-.6, 0, 1, 1.12)]
        place, k, spot_ = hands.patch(p, points, atlas, ground, STUDIO[who], tone and tone[i], who == 'Eagle'); look_.append((H, place)); SPOTS[f'hand{i}'] = spot_; print('HAND', name, 'atlas scale', k)
    G = S0['hand']; rows = G['palm']; y = rows[0][1]+(rows[-1][1]-rows[0][1])*.10; hw, th = (float(np.interp(y, [r[1] for r in rows], [r[c] for r in rows])) for c in (2, 3)); cx = float(np.interp(y, [r[1] for r in rows], [r[0] for r in rows]))
    A_ = atlas.shape[0]; blunt = C['shoe'] not in ('paw', 'talon') or name == 'Peacock'
    def spot_of(uv): f = 1 if uv[0]*A_ < 512 else 0; ax, ay, z, x0, y0 = REC['body', f]; x = x0+(uv[0]*A_-ax)/z; return f, x if f else cb+cf-x, y0+((1-uv[1])*A_-ay)/z
    def armx_(sg, x, y): return (sg*(x-cf)+cf-P.x)*side.x+(y-P.y)*side.y
    for sd, sg in (('L', 1), ('R', -1)):
        E0, M0 = own[sd]; f0 = Rig.hand_frame(S0, M0, (M0-E0).normalized(), sg); frame = lambda x, y, o, f0=f0, sd=sd: wrist[sd] @ f0(x, y, o)
        def vert(p, w): verts.append(V(p)); wts.append({k: v for k, v in w.items() if v > 1e-4}); return len(verts)-1
        def face(ids, cs): faces.append(list(ids)); uvs.append(list(cs))
        def corner(part, x, y, across, along, back): H, place = look_[1 if back else 0]; return place(H.point(part, across, along))
        mid = frame(cx, y, 0); section = (mid, (frame(cx+hw, y, 0)-mid)*1.015, (frame(cx, y, th)-mid)*1.015)
        def where(uv, v, sg=sg):
            f, x, y = spot_of(uv); return f, armx_(sg, x, y)
        def along(uv, k, across, v, sg=sg):
            if not k: return uv
            f, x, y = spot_of(uv)
            H = look_[1-f][0]; end = Q+ad*8+side*(across*H.wide[0 if across > 0 else 1]*.9); return at('body', f, x+(cf+sg*(end.x-cf)-x)*k, y+(end.y-y)*k)
        n, whole, twist = hands.join(verts, wts, faces, uvs, part, ('LowerArm'+sd, 'LowerArmTwist'+sd, 'Hand'+sd), bone('LowerArm'+sd), bone('Hand'+sd), .72, section, where, along); print('WRIST', name, sd, 'ring', n, 'closed', whole, 'turn', twist)
        first = len(faces); hands.shape(S0, frame, sd, vert, face, corner, blunt); hands.outward(verts, faces, uvs, first)
    for sd, sg in (('L', 1), ('R', -1)):        # the trouser leg comes down to the ankle in one piece
        h, l, r, front_, back_ = tops[sd]; s = S0['s']; at_ = V((sg*((l+r)/2+foot_shift(name, C, bone, s))*s, (front_+back_)/2*s, h*s)); low = at_.copy(); high = V((at_.x, at_.y, (h+60)*s))
        def leg(uv, v):
            if uv[0]*A_ % 512 > 3 and 1-uv[1] < (REC['body', 1][2]*(sole+5-REC['body', 1][4])+3)/A_ and not (name == 'Peacock' and uv[0]*A_ > 250 and uv[0]*A_ < 512 and 1-uv[1] > .55): return spot_of(uv)
            return int(v.y < at_.y), cf+v.x/s, sole-v.z/s        # cloth from its own patch: go by the place on the body
        def where(uv, v): f, x, y = leg(uv, v); return f, x
        def along(uv, k, across, v):
            f, x, y = leg(uv, v)
            if not k and (f, x, y) == spot_of(uv): return uv
            return at('body', f, x+(cf+sg*(l+r)/2+across*(r-l)/2*.94-x)*k, y+(sole-h-y)*k)
        n, whole, twist = hands.join(verts, wts, faces, uvs, legs, ('LowerLeg'+sd, 'Foot'+sd), high, low, 1-max(27, 108-h)/60, (at_, V(((r-l)/2*s, 0, 0)), V((0, (back_-front_)/2*s, 0))), where, along,
            (0, .4, .75, 1), [None, {'LowerLeg'+sd: .75, 'Foot'+sd: .25}, {'LowerLeg'+sd: .35, 'Foot'+sd: .65}, {'Foot'+sd: 1}]); print('ANKLE', name, sd, 'ring', n, 'closed', whole, 'turn', twist)
    hands.tidy(verts, wts, faces, uvs)

def foot_shift(name, C, bone, s):
    """How far the drawn feet move out to stand on their bones, in drawing pixels. The trouser leg moves by the same amount."""
    if name == 'Peacock': return 0
    return bone('FootL').x/s-dict(sandal=111, slipper=82, boot=112, hoof=89).get(C['shoe'], C['legs'][2])      # shoes are built at a place of their own

def cuffs(S0, bone, part, verts, wts, faces, uvs, at, front, back, cf, cb, P, Q):
    """End both sleeves in a round cuff around the hero's own wrist."""
    import hands
    ad = (Q-P).normalized(); al = (Q-P).length; side = V((ad.y, -ad.x)); x_, y_, hw, th = S0['hand']['palm'][0]
    def spot(uv): f = 1 if uv[0]*A < 512 else 0; ax, ay, z, x0, y0 = front if f else back; x = x0+(uv[0]*A-ax)/z; return f, x if f else cb+cf-x, y0+((1-uv[1])*A-ay)/z
    for sd, sg in (('L', 1), ('R', -1)):
        E, M = bone('LowerArm'+sd), bone('Hand'+sd); f = Rig.hand_frame(S0, M, (M-E).normalized(), sg); c = f(x_, y_+12, 0)
        def where(uv, v, sg=sg): f, x, y = spot(uv); return f, (sg*(x-cf)+cf-P.x)*side.x+(y-P.y)*side.y
        def along(uv, k, across, v, sg=sg):
            if not k: return uv
            f, x, y = spot(uv); end = P+ad*al*.96+side*across*30; return at('body', f, x+(cf+sg*(end.x-cf)-x)*k, y+(end.y-y)*k)
        n, whole, twist = hands.join(verts, wts, faces, uvs, part, ('LowerArm'+sd, 'LowerArmTwist'+sd, 'Hand'+sd), E, M, .70, (c, (f(x_+hw, y_+12, 0)-c)*1.22, (f(x_, y_+12, th)-c)*1.26), where, along,
            (0, .35, .7, 1), [None, {'LowerArm'+sd: .2, 'LowerArmTwist'+sd: .8}, {'LowerArmTwist'+sd: 1}, {'LowerArmTwist'+sd: .75, 'Hand'+sd: .25}]); print('CUFF', sd, 'ring', n, 'closed', whole, 'turn', twist)
    hands.tidy(verts, wts, faces, uvs)

def dress(name, C, arm, verts, wts, faces, uvs, atlas, ground):
    """Put the hero's own head, hands, feet and tail on the new clothes. The hero's atlas is the left half, the cloth the right half."""
    hero = C['hero']; uvs = [[(.5+u/2, v) for u, v in f] for f in uvs]
    with bpy.data.libraries.load(str(root/f'blender/heroes/{hero}.blend')) as (a, b): b.objects = [hero]
    ob = b.objects[0]; me = ob.data; names = [g.name for g in ob.vertex_groups]; uv = me.uv_layers[0].data; keep = [(6, 6, 500, 506), (590, 470, 424, 252), (946, 470, 68, 330), (590, 732, 350, 220), (950, 812, 60, 40), (950, 912, 60, 40)]; new = {}
    for f in me.polygons:
        q = [uv[k].uv for k in f.loop_indices]; x, y = sum(t.x for t in q)/len(q)*A, (1-sum(t.y for t in q)/len(q))*A
        if not any(a-1 <= x <= a+w+1 and b-1 <= y <= b+h+1 for a, b, w, h in keep) or 750 <= x and 836 <= y <= 958 and x < 945: continue
        for i in f.vertices:
            if i not in new: new[i] = len(verts); verts.append(me.vertices[i].co.copy()); wts.append({names[g.group]: g.weight for g in me.vertices[i].groups})
        faces.append([new[i] for i in f.vertices]); uvs.append([(t.x/2, t.y) for t in q])
    bpy.data.objects.remove(ob)
    def read(n, size): im = bpy.data.images.load(str(root/f'assets/heroes/textures/{n}.webp')); im.colorspace_settings.name = 'Non-Color'; w, h = im.size; p = np.array(im.pixels[:], np.float32).reshape(h, w, 4)[::-1, :, :3]; bpy.data.images.remove(im); return p.repeat(size//h, 0).repeat(size//h, 1)
    rma = np.zeros((A, A, 3), np.float32); rma[...] = (.86, 0, 1)
    save(name, C, arm, verts, wts, faces, uvs, np.hstack([read(hero, A), atlas]), np.hstack([read(hero+'_RMA', A), rma]), np.hstack([np.zeros((A, A), bool), ground]), 'outfits')

def save(name, C, arm, verts, wts, faces, uvs, atlas, rma, ground, folder='people', profile=None, sole=None, scale=None, front=None, tail_rect=None):
    out = root/f'assets/{folder}'; out.mkdir(exist_ok=True); (root/f'blender/{folder}').mkdir(exist_ok=True)
    def image(n, a, path=None, data=False):
        im = bpy.data.images.new(n, a.shape[1], a.shape[0], alpha=False); im.colorspace_settings.name = 'Non-Color' if data or path else 'sRGB'
        im.pixels.foreach_set(np.dstack([a, np.ones(a.shape[:2], np.float32)])[::-1].astype(np.float32).ravel()); im.update()
        if path: im.filepath_raw = str(path); im.file_format = 'WEBP'; im.save(quality=92 if not data else 100); bpy.data.images.remove(im)
        else: im.pack(); return im
    image(name+'_w', atlas, out/f'{name}.webp'); half = rma.reshape(A//(q := 2 if folder == 'outfits' else 4), q, -1, q, 3).mean((1, 3)); image(name+'_r', half, out/f'{name}_RMA.webp', True)
    for t in (name, name+'_RMA'):
        if not (out/f'{t}.webp.import').exists(): (out/f'{t}.webp.import').write_text(IMPORT+f'process/size_limit={A if t == name else A//q}\n')
    (out/f'{name}.tres').write_text(TRES.format(folder, name))
    ia = image(name, atlas); mk = image(name+'_MASK', np.repeat(ground[..., None], 3, 2).astype(np.float32), data=True); mk.use_fake_user = True
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); uv = me.uv_layers.new(name='UVMap')
    for p, c in zip(me.polygons, uvs):
        p.use_smooth = True
        for l, q in zip(p.loop_indices, c): uv.data[l].uv = q
    if folder == 'people':
        # Remove coincident triangles where front and back share three outline points.
        me.validate()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); ob.parent = arm; ob.modifiers.new('Skin', 'ARMATURE').object = arm
    for b in arm.data.bones: ob.vertex_groups.new(name=b.name)
    for i, v in enumerate(wts):
        top4 = sorted(v.items(), key=lambda q: -q[1])[:4]; t = sum(q[1] for q in top4)
        for b, x in top4:
            if x > 1e-4: ob.vertex_groups[b].add([i], x/t, 'REPLACE')
    from shoulders import settle; settle(ob, arm.data.bones)
    if profile is not None:
        from silhouette import finish_profile
        finish_profile(ob, profile, sole, scale, C['head'][1])
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .88; t = nt.nodes.new('ShaderNodeTexImage'); t.image = ia; nt.links.new(t.outputs[0], b.inputs['Base Color']); me.materials.append(m)
    me.calc_loop_triangles(); print('BUILT', name, 'tris', len(me.loop_triangles), 'verts', len(verts))
    bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=str(root/f'blender/{folder}/{name}.blend'), compress=True)
    def export(label):
        nt.nodes.remove(t)
        bpy.ops.export_scene.gltf(filepath=str(out/f'{label}.glb'), use_selection=True, export_format='GLB', export_animations=False, export_yup=True, export_def_bones=False, export_image_format='NONE', export_morph_normal=False)
    if folder == 'outfits':   # people get theirs in fit_seat.py, after the wings
        from shoulders import raised; raised(ob, arm, C['size'], root)
    arm.data.pose_position = 'POSE'; bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); arm.select_set(True); bpy.context.view_layer.objects.active = ob
    export(name)
    if folder == 'people':
        # Use the same skin and atlas on the street. Collapse in rest pose.
        arm.data.pose_position = 'REST'
        if tail_rect is not None:
            import bmesh as _bm
            _g = {g.index for g in ob.vertex_groups if g.name.startswith('Tail')}
            _b = _bm.new(); _b.from_mesh(me)
            _b.verts.ensure_lookup_table()
            _drop = [v for v in _b.verts if me.vertices[v.index].groups and max(me.vertices[v.index].groups, key=lambda q: q.weight).group in _g]
            _bm.ops.delete(_b, geom=_drop, context='VERTS')
            _b.to_mesh(me); _b.free(); me.update()
        dec = ob.modifiers.new('Street', 'DECIMATE')
        dec.ratio = min(1, (2970 if C.get("wings") else 3045 if name == "Peacock" else 3160)/len(me.loop_triangles))
        if C.get('shoe'):
            # Keep the flat contact patch and the silhouette of the sole bevel.
            flexible = ob.vertex_groups.new(name='AboveSole')
            flexible.add([v.index for v in me.vertices if v.co.z>(.225 if C.get("wings") or name in ("Buffalo","Wolf","Peacock") else .018)],1,'REPLACE')
            dec.vertex_group = flexible.name
            dec.vertex_group_factor = 8
        bpy.ops.object.modifier_move_to_index(modifier=dec.name,index=0)
        bpy.ops.object.modifier_apply(modifier=dec.name)
        if C.get('shoe'): ob.vertex_groups.remove(ob.vertex_groups['AboveSole'])
        if profile is not None and (C.get('wings') or name in ('Buffalo','Wolf','Peacock')):
            finish_profile(ob, profile, sole, scale, C['head'][1])
        if tail_rect is not None:
            import bmesh as _bm
            tv, tw, tf, tu = tail_tube(name, arm, tail_rect, atlas.shape[0], sides=5, rings_n=6)
            _b = _bm.new(); _b.from_mesh(me)
            _uv = _b.loops.layers.uv.verify()
            _bv = [_b.verts.new(p) for p in tv]
            for f_ids, f_uvs in zip(tf, tu):
                _f = _b.faces.new([_bv[i] for i in f_ids])
                for _l, _t in zip(_f.loops, f_uvs):
                    _l[_uv].uv = _t
            _b.to_mesh(me); _b.free(); me.update()
            base_i = len(me.vertices) - len(tv)
            for i, w in enumerate(tw):
                top4 = sorted(w.items(), key=lambda q: -q[1])[:4]; tot = sum(q[1] for q in top4)
                for b_name, x in top4:
                    if x > 1e-4: ob.vertex_groups[b_name].add([base_i + i], x / tot, 'REPLACE')
            print('STREET_TAIL', name, len(tf), 'faces', sum(len(f) - 2 for f in tf), 'tris')
        label = name+'Street'
        me.calc_loop_triangles()
        print('STREET',name,len(me.loop_triangles))
        ob.name = label
        ia.name = label
        mk.name = label+'_MASK'
        t = nt.nodes.new('ShaderNodeTexImage')
        t.image = ia
        nt.links.new(t.outputs[0], b.inputs['Base Color'])
        bpy.ops.wm.save_as_mainfile(filepath=str(root/f'blender/{folder}/{label}.blend'), compress=True)
        arm.data.pose_position = 'POSE'
        export(label)
if __name__ == '__main__':
    for n in sys.argv[sys.argv.index('--')+1:]:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        person(n)
        if n in PEOPLE:
            from fit_seat import fit
            from wings import BIRDS, build
            if n in BIRDS:
                build(n)
                build(n,True)
            fit(n)
            if n == 'Peacock':
                fit(n,street=True)
