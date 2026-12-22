"""Build one single-mesh, single-atlas hero from painted views on JungleRig.
blender -b blender/species_tiger/Tiger.blend -P blender/vice_tools/build_hero.py -- tiger
Every face corner stores an atlas position and weighted source-image positions.
The atlas is then rasterised from the paintings, so paint and mesh always agree."""
import bpy, bmesh, sys, math
import numpy as np
from pathlib import Path
from mathutils import Vector as V
root = Path.cwd(); sys.path.insert(0, str(root/'blender/vice_tools'))
from specs import SPECS
key = sys.argv[-1]; S = SPECS[key]
pi, cos, sin = math.pi, math.cos, math.sin
A = 1024
rig = bpy.data.objects['JungleRig']; rig.animation_data_clear(); rig.data.pose_position = 'REST'
for o in list(bpy.data.objects):
    if o != rig: bpy.data.objects.remove(o, do_unlink=True)
rig.hide_set(False); rig.hide_viewport = rig.hide_render = False
bone = lambda n: rig.data.bones[n].head_local.copy()

# ---------- sources: remove background and extend paint past the outline
def load(n):
    im = bpy.data.images.load(str(root/f'concept/images/vice_source/{key}_{n}.webp')); w, h = im.size
    p = np.array(im.pixels[:], np.float32).reshape(h, w, 4)[::-1, :, :3].copy()
    bg = np.median(p[:8].reshape(-1, 3), 0); m = np.abs(p-bg).max(2) > .07
    e = m.copy()
    for _ in range(3): e[1:-1, 1:-1] &= e[:-2, 1:-1] & e[2:, 1:-1] & e[1:-1, :-2] & e[1:-1, 2:]
    return grow(p*e[..., None], e, 60), m
def grow(p, m, n):
    p = p.copy(); m = m.copy()
    for _ in range(n):
        c = np.zeros_like(p); k = np.zeros(m.shape, np.float32)
        for a, b in ((np.s_[1:], np.s_[:-1]), (np.s_[:-1], np.s_[1:]), (np.s_[:, 1:], np.s_[:, :-1]), (np.s_[:, :-1], np.s_[:, 1:])):
            c[a] += p[b]*m[b][..., None]; k[a] += m[b]
        t = ~m & (k > 0); p[t] = c[t]/k[t][:, None]; m |= t
    return p
IMG, MASK = {}, {}
for n in ('body', 'head', 'parts'): IMG[n], MASK[n] = load(n)
def interp(t, x):
    a = sorted(t); return float(np.interp(x, [q[0] for q in a], [q[1] for q in a]))

verts, wts, faces, corners, smooth = [], [], [], [], []
def vert(p, w):
    s = sum(w.values()); verts.append(V(p)); wts.append({k: v/s for k, v in w.items() if v > 1e-4}); return len(verts)-1
def face(ids, cs):
    keep = [i for i in range(len(ids)) if (verts[ids[i]]-verts[ids[i-1]]).length > 1e-6]
    if len(keep) < 3: return
    faces.append([ids[i] for i in keep]); corners.append([cs[i] for i in keep])
def mix(a, b, t): t = max(0, min(1, t)); return {a: 1-t, b: t} if a != b else {a: 1}

# ---------- atlas rectangles x, y, w, h
R = dict(head=(6, 6, 500, 506), front=(518, 6, 312, 452), back=(842, 6, 172, 452),
         legF=(6, 524, 160, 400), legB=(176, 524, 160, 400), armF=(346, 524, 112, 400), armB=(468, 524, 112, 400),
         handB=(590, 470, 168, 252), handP=(768, 470, 168, 252), tail=(946, 470, 68, 330), foot=(590, 732, 150, 220),
         earF=(750, 732, 90, 100), earB=(850, 732, 90, 100), collar=(750, 842, 190, 40), scarf=(750, 892, 190, 60),
         dark=(950, 812, 60, 40), lining=(950, 862, 60, 40), sole=(950, 912, 60, 40))
PAINT = dict(dark=(.16, .035, .035), lining=S['lining'], sole=(.24, .16, .14))
def at(r, u, v):
    x, y, w, h = R[r]; return (x+min(1, max(0, u))*w, y+min(1, max(0, v))*h)
def flat(r, u=.5, v=.5): return (at(r, u, v), None)
def planar(r, img, box, x, y):
    return (at(r, (x-box[0])/(box[2]-box[0]), (y-box[1])/(box[3]-box[1])), [(img, x, y, 1)])

# ---------- shared scales
s = .0019; yb = S['sole']; yc = S['crotch']; zc = (yb-yc)*s
zt = S['shoulder_z']; ky = (zt-zc)/(yc-S['shoulder_y'])
def Z(y): return (yb-y)*s if y > yc else zc+(yc-y)*ky
cf, cb = S['front_cx'], S['back_cx']; sd = .00289
fbox = (cf-S['front_hw'], S['front_y'][0], cf+S['front_hw'], S['front_y'][1])
bbox = (cb, S['front_y'][0]-22, cb+S['front_hw'], S['front_y'][1])
def spread(c):                       # share edge stretch between planar and arc spacing
    a = 1-math.acos(max(-1, min(1, abs(c))))/(pi/2)
    return math.copysign(.55*abs(c)+.45*a, c)
def cloth(c, front, hw, y):
    x = spread(c)*hw*.97
    if front: return planar('front', 'body', fbox, cf+x, y)
    return planar('back', 'body', bbox, cb+abs(x), y)
def spinew(z):
    return mix('Spine', 'Chest', (z-.97)/.17) if z >= .97 else mix('Hips', 'Spine', (z-.84)/.13)

# ---------- torso: closed loft. columns run from character right, across the front, round the back
def ring_loft(rows, n, corner, weight, caps=(0, 0)):
    ids = []
    for k, row in enumerate(rows):
        ids.append([vert(row['p'](2*pi*i/n), weight(k, 2*pi*i/n)) for i in range(n)])
    for k in range(len(rows)-1):
        for i in range(n):
            j = i+1; front = i < n//2
            q = [(k, i), (k+1, i), (k+1, j), (k, j)]
            face([ids[a][b % n] for a, b in q], [corner(a, 2*pi*b/n, front) for a, b in q])
    for e, c in zip((0, -1), caps):
        if c:
            r = ids[e]; mid = vert(sum((verts[i] for i in r), V())/n, wts[r[0]]); k = 0 if e == 0 else len(rows)-1
            for i in range(n):
                f = i < n//2; cs = [corner(k, 2*pi*i/n, f), corner(k, 2*pi*(i+1)/n, f), c if c != 1 else corner(k, pi/2 if f else 1.5*pi, f)]
                t = [r[i], r[(i+1) % n], mid]
                face(t if e == 0 else t[::-1], cs if e == 0 else cs[::-1])
    return ids
# angle a: 0 = character right edge, pi/2 = front centre, pi = left edge, 3pi/2 = back centre
def oval(cx, z, rx, fy, by, pw=.86):
    cy = (fy+by)/2; ry = (by-fy)/2
    def p(a):
        c, q = -cos(a), -sin(a)
        return V((cx+rx*math.copysign(abs(c)**pw, c), cy+ry*math.copysign(abs(q)**pw, q), z))
    return p
tors = [dict(y=y, hw=hw, p=oval(0, Z(y), hw*s, -(f-S['side_cx'])*sd, -(b-S['side_cx'])*sd)) for y, hw, b, f in S['torso']]
ring_loft(tors, 20, lambda k, a, f: cloth(-cos(a), f, tors[k]['hw'], tors[k]['y']), lambda k, a: spinew(Z(tors[k]['y'])), (0, 1))

# ---------- jacket skirt: two closed flaps, open in front, vented behind for the tail
def skirt():
    rows = S['skirt']; m = 9; L = len(rows)
    for sg in (1, -1):
        lay = []
        for off in (0, -.007):
            g = []
            for k, (y, hw, inner, b, f, gap) in enumerate(rows):
                rx = hw*s+off; fy = -(f-S['side_cx'])*sd-off; by = -(b-S['side_cx'])*sd+off; cy = (fy+by)/2; ry = (by-fy)/2; line = []
                t0 = -math.acos(min(1, inner*s/rx)**1.25); t1 = math.acos(min(1, gap/rx)**1.25)
                for i in range(m):
                    t = t0+(t1-t0)*i/(m-1); v = k/(L-1); d = (1-t/(pi/2))/2       # d 1 at front, 0 at back
                    leg = .95*v**.8*max(0, min(1, (d-.12)/.45)); w = {'Hips': 1-leg, 'UpperLeg'+('L' if sg > 0 else 'R'): leg}
                    if k == 0: w = spinew(Z(y))
                    line.append((vert((sg*rx*max(0, cos(t))**(.86 if k == 0 else .8), cy+ry*math.copysign(abs(sin(t))**(.86 if k == 0 else .72), t), Z(y)), w), t, y, hw))
                g.append(line)
            lay.append(g)
        def c(e, front):
            _, t, y, hw = e
            if front:   # keep the painted front edge exactly on the flap edge
                return planar('front', 'body', fbox, cf+sg*min(hw*.97, spread(cos(t))*hw*.97), y)
            return planar('back', 'body', bbox, cb+spread(cos(t))*hw*.97, y)
        mid = min(range(m), key=lambda i: abs(lay[0][1][i][1]))
        for k in range(L-1):
            for i in range(m-1):
                q = [(k, i), (k, i+1), (k+1, i+1), (k+1, i)]; f = i < mid
                o = [lay[0][a][b] for a, b in q]; n = [lay[1][a][b] for a, b in q]
                face([e[0] for e in o], [c(e, f) for e in o]); face([e[0] for e in n][::-1], [flat('lining', b/8, a/8) for a, b in q][::-1])
        def rim(p, q, f):
            es = [lay[0][p[0]][p[1]], lay[0][q[0]][q[1]], lay[1][q[0]][q[1]], lay[1][p[0]][p[1]]]
            cs = [c(es[0], f), c(es[1], f)]; face([e[0] for e in es], cs+cs[::-1])
        for i in range(m-1): rim((L-1, i), (L-1, i+1), i < mid)
        for k in range(L-1): rim((k, 0), (k+1, 0), True); rim((k, m-1), (k+1, m-1), False)
skirt()

# ---------- raised collar and scarf
def band(rows, r, img, box, n=16, open_=0.0, wt=lambda k: mix('Chest', 'Neck', .4*k)):
    ids = []; st = -pi/2+open_; sp = 2*pi-2*open_
    for k, (z, rx, ry, cy) in enumerate(rows):
        ids.append([vert((rx*cos(st+sp*i/n), cy+ry*sin(st+sp*i/n), z), wt(k)) for i in range(n+(open_ > 0))])
    N = len(ids[0])
    for k in range(len(rows)-1):
        for i in range(n):
            q = [(k, i), (k, i+1), (k+1, i+1), (k+1, i)]
            face([ids[a][b % N] for a, b in q], [planar(r, img, box, box[0]+(box[2]-box[0])*abs(1-2*b/n), box[3]-(box[3]-box[1])*min(1, a/(len(rows)-1))) for a, b in q])
for b in S['bands']: band(**b)

# ---------- legs
def limb_corner(rF, rB, cen, hw, v, c, front, imgF, imgB):
    pass
SIDES = (('L', 1), ('R', -1))
def runs_at(img, y, x):
    m = MASK[img][int(y)]; a = b = int(x)
    while a > 0 and m[a-1]: a -= 1
    while b < len(m)-1 and m[b+1]: b += 1
    return a, b
legy = S['leg_y']; lg = []
for y in legy:
    a, b = runs_at('body', y, cf+interp(S['leg_c'], y)); a = max(a, cf+2); a2, b2 = runs_at('body', y, cb+interp(S['leg_c'], y)); a2 = max(a2, cb+2)
    lg.append((y, a, b, a2, b2))
for sd_, sg in SIDES:
    U, Lw, F = 'UpperLeg'+sd_, 'LowerLeg'+sd_, 'Foot'+sd_; hip, kn, an = bone(U), bone(Lw), bone(F)
    rows = []
    for y, a, b, a2, b2 in lg:
        z = Z(y); c = kn.lerp(hip, (z-kn.z)/(hip.z-kn.z)) if z > kn.z else kn.lerp(an, (kn.z-z)/(kn.z-an.z))
        q = 1-.20*max(0, min(1, (S['hem_y']+22-y)/45)); r = (b-a)/2*s*q; d = interp(S['leg_d'], y)*sd/2*q; cy = -(interp(S['leg_cy'], y)-S['side_cx'])*sd*.45+c.y*.55
        rows.append(dict(z=z, v=(y-legy[0])/(legy[-1]-legy[0]), s=(y, a, b, a2, b2), p=oval(c.x, z, r, cy-d, cy+d, .93)))
    def corner(k, a, f, sg=sg, rows=rows):
        c = spread(-cos(a))*sg; y, x0, x1, x2, x3 = rows[k]['s']; lo, hi = (x0, x1) if f else (x2, x3)
        return (at('legF' if f else 'legB', .5+.5*c, rows[k]['v']), [('body', (lo+hi)/2+c*(hi-lo)/2*.95, max(y, S['hem_y']+(S['hem_y']-y)*.6 if y < S['hem_y'] else y), 1)])
    def w(k, a, rows=rows):
        z = rows[k]['z']; return mix('Hips', U, (.90-z)/.13) if z > .74 else mix(U, Lw, (.545-z)/.15)
    ring_loft(rows, 12, corner, w, (1, 0))

# ---------- sleeves, scanned across the painted arm
def scan(img, P, Q, seam, ts):
    P, Q = V(P), V(Q); d = (Q-P).normalized(); n = V((d.y, -d.x)); out = []
    for t in ts:
        c = P+(Q-P)*max(0, min(.985, t)); e = []
        for sg in (1, -1):
            r = 0
            while r < S['arm_max'] and MASK[img][int(c.y+sg*n.y*r), int(c.x+sg*n.x*r)] and (sg > 0 or (c-n*r).x > seam): r += 1
            e.append(max(r, 12))
        out.append((c+n*e[0], c-n*e[1]))
    return out
ts = [-.09, -.02, .05, .13, .22, .33, .44, .52, .57, .63, .74, .85, .92, 1]
sF = scan('body', *S['armF'], ts); sB = scan('body', *S['armB'], ts)
for sd_, sg in SIDES:
    sh, a, e, m = ['Shoulder'+sd_, 'UpperArm'+sd_, 'LowerArm'+sd_, 'Hand'+sd_]; PA, PE, PM = bone(a), bone(e), bone(m)
    PA = PA+V((sg*S['arm_out'], 0, S['arm_up'])); l1, l2 = (PE-PA).length, (PM-PE).length; fe = l1/(l1+l2); rows = []
    for k, t in enumerate(ts):
        c = PA.lerp(PE, t/fe) if t < fe else PE.lerp(PM, (t-fe)/(1-fe)*1.03)
        d = ((PE-PA).normalized()*(1-min(1, max(0, (t-fe+.1)/.2)))+(PM-PE).normalized()*min(1, max(0, (t-fe+.1)/.2))).normalized()
        n = V((sg*-d.z, 0, sg*d.x)).normalized(); r = (sF[k][0]-sF[k][1]).length/2*s*S['arm_k']
        if t < 0: r *= .80 if t < -.05 else .95
        def p(q, c=c, n=n, r=r): return c+n*(-cos(q)*r)*1.0+V((0, -sin(q)*r*1.02, 0))
        rows.append(dict(t=t, p=p))
    def corner(k, q, f, rows=rows):
        c = spread(-cos(q)); s0 = (sF if f else sB)[k]; mid = (s0[0]+s0[1])/2; h = (s0[0]-s0[1])/2; x = mid+h*c*.94
        return (at('armF' if f else 'armB', .5+.5*c, (rows[k]['t']+.09)/1.09), [('body', x.x, x.y, 1)])
    def w(k, q, rows=rows):
        t = rows[k]['t']
        if t < .2: return mix('Chest', a, .25+(t+.09)/.24)
        return mix(a, e, (t-fe+.09)/.18)
    ring_loft(rows, 10, corner, w, (1, 0))

# ---------- hands: painted back and palm share one outline
H = S['hand']
def hand(sd_, sg):
    M = bone('Hand'+sd_); d = (bone('Middle'+sd_)-M); d = (rig.data.bones['Hand'+sd_].tail_local-M).normalized()
    wd = bone('Index'+sd_)-bone('Ring'+sd_); wd = (wd-d*wd.dot(d)).normalized(); nr = d.cross(wd)
    if nr.x*sg < 0: nr = -nr
    hs = H['scale']
    def P(x, y, o): return M+d*((y-H['wrist'])*hs-.012)+wd*((x-H['cx'])*hs)+nr*o
    def C(x, y, back):
        bx = H['back']; u, v = (x-bx[0])/(bx[2]-bx[0]), (y-bx[1])/(bx[3]-bx[1])
        if back: return (at('handB', u, v), [('parts', x, y, 1)])
        return (at('handP', u, v), [('parts', H['px']+(H['ix']-x)*H['pk'], H['py']+(y-H['wrist'])*1.01, 1)])
    def tube(rows, n, wf, tip=None):
        g = []
        for k, (x, y, hw, th, o) in enumerate(rows): g.append([vert(P(x-hw*cos(2*pi*i/n), y, o+th*sin(2*pi*i/n)), wf(k)) for i in range(n)])
        for k in range(len(rows)-1):
            for i in range(n):
                q = [(k, i), (k, i+1), (k+1, i+1), (k+1, i)]; bk = i < n//2
                face([g[a][b % n] for a, b in q], [C(rows[a][0]-rows[a][2]*.9*spread(cos(2*pi*b/n)), rows[a][1], bk) for a, b in q])
        x, y, o = tip; t = vert(P(x, y, o), wf(len(rows)-1)); k = len(rows)-1
        for i in range(n):
            bk = i < n//2
            face([g[k][i], g[k][(i+1) % n], t], [C(rows[k][0]-rows[k][2]*.8*cos(2*pi*b/n), rows[k][1], bk) for b in (i, i+1)]+[C(x, y-4, bk)])
    HN = 'Hand'+sd_
    tube([(x, y, hw, th, 0) for x, y, hw, th in H['palm']], 10, lambda k: {HN: 1}, (H['cx'], H['palm'][-1][1]+14, 0))
    for nm, x0, y0, x1, y1, hw, cl in H['fingers']:
        B = nm+sd_; L = y1-y0; th = hw*hs*.95; curl = lambda q: -.030*q*q
        rows = [(x0+(x1-x0)*q, y0+L*q, hw*k, th*k, curl(q)) for q, k in ((0, .95), (.38, 1.02), (.75, .95), (.97, .62))]
        tube(rows, 6, lambda k, B=B: mix(HN, B, [.35, 1, 1, 1][k]), (x1+cl[0], y1+cl[1], curl(1)-.010))
for sd_, sg in SIDES: hand(sd_, sg)

# ---------- feet: top painting, real toes and claws
T = S['foot']
def foot(sd_, sg):
    F, TO = 'Foot'+sd_, 'Toes'+sd_; ax = bone(F).x; fs = T['scale']; bx = T['box']
    def C(x, y): return (at('foot', (x-bx[0])/(bx[2]-bx[0]), (y-bx[1])/(bx[3]-bx[1])), [('parts', x, y, 1)])
    def yy(iy): return T['heel']-(iy-T['y0'])*fs
    fw = lambda y: mix(F, TO, (-y-.10)/.06)
    n = 12; g = []
    # ankle rings then instep rings, all swept from vertical to forward
    rows = T['rows']
    for iy, z0, z1, hw in rows:
        y = yy(iy); g.append([])
        for i in range(n):
            a = 2*pi*i/n; c, q = cos(a), sin(a); g[-1].append(vert((ax+sg*c*hw*fs, y, max(0, z0+(z1-z0)*(.5+.62*q))), fw(y)))
    for k in range(len(rows)-1):
        for i in range(n):
            top = i < n//2; q = [(k, i), (k, i+1), (k+1, i+1), (k+1, i)]
            face([g[a][b % n] for a, b in q], [C(T['cx']+rows[a][3]*.93*spread(cos(2*pi*b/n)), rows[a][0]) for a, b in q] if sum(verts[g[a][b % n]].z for a, b in q) > .012 else [flat('sole', b/n, a/6) for a, b in q])
    for k in (0, len(rows)-1): face(g[k] if k else g[k][::-1], [C(T['cx']+rows[k][3]*.8*cos(2*pi*i/n), rows[k][0]) for i in (range(n) if k else range(n-1, -1, -1))])
    # ankle shaft disappears into the trouser hem
    sh = []
    for z, r, iy in ((.185, .052, T['box'][1]+6), (.13, .056, T['box'][1]+40), (.075, .064, T['box'][1]+85)):
        sh.append((iy, r, [vert((ax+sg*r*T['shaft']*cos(2*pi*i/10), .008+r*T['shaft']*1.12*sin(2*pi*i/10), z), mix(F, F, 1)) for i in range(10)]))
    for k in range(2):
        for i in range(10):
            q = [(k, i), (k, i+1), (k+1, i+1), (k+1, i)]
            face([sh[a][2][b % 10] for a, b in q], [C(T['cx']+T['ankle']*spread(cos(2*pi*b/10))*.95, sh[a][0]) for a, b in q])
    for x, tip, hw, claw in T['toes']:
        tx = ax+sg*(x-T['cx'])*fs; rr = hw*fs; base = tip-78; g = []; N = 6
        prof = [(base, .55, .040), (base+26, 1.0, .037), (tip-16, .96, .030), (tip, .5, .024)]
        for iy, k, zc_ in prof: g.append([vert((tx+sg*rr*k*cos(2*pi*i/N), yy(iy), max(.001, zc_*T['toe_h']+rr*k*1.12*sin(2*pi*i/N))), {TO: 1}) for i in range(N)])
        for k in range(3):
            for i in range(N):
                top = i < N//2; q = [(k, i), (k, i+1), (k+1, i+1), (k+1, i)]
                face([g[a][b % N] for a, b in q], [C(x+hw*.9*prof[a][1]*spread(cos(2*pi*b/N)), prof[a][0]) for a, b in q] if sum(verts[g[a][b % N]].z for a, b in q) > .03 else [flat('sole', b/N, a/4) for a, b in q])
        face(g[3], [C(x+hw*.4*cos(2*pi*i/N), tip-2) for i in range(N)])
        cr = .0085; cl = [vert((tx+sg*cr*q, yy(tip-22), zz), {TO: 1}) for q, zz in ((-1, .034), (1, .034), (0, .047), (0, .022))]
        pt = vert((tx, yy(tip+20), .010), {TO: 1}); dk = C(claw[0], claw[1])
        for i, j in ((0, 2), (2, 1), (1, 3), (3, 0)): face([cl[i], cl[j], pt], [dk, C(claw[0]+3, claw[1]), C(claw[0], claw[1]+12)])
for sd_, sg in SIDES: foot(sd_, sg)

# ---------- tail follows the eight tail bones
def tail():
    B = [rig.data.bones[f'Tail{i}'] for i in range(8)]; pts = [B[0].head_local+V((0, -.03, .006))]+[b.head_local for b in B[1:]]+[B[7].tail_local, B[7].tail_local+(B[7].tail_local-B[7].head_local)*.35]
    n = 8; g = []; tx = S['tail']; L = len(pts); R0 = S['tail_r']
    for k, p in enumerate(pts):
        d = (pts[min(k+1, L-1)]-pts[max(k-1, 0)]).normalized(); a = d.cross(V((0, 0, 1))).normalized(); b = a.cross(d)
        r = R0*[.95, 1, 1, .97, .94, .92, .95, 1.05, .98, .35][k]; w = mix(f'Tail{max(0, min(7, k-1))}', f'Tail{min(7, k)}', .5) if k else {'Tail0': 1}
        g.append([vert(p+a*r*cos(2*pi*i/n)+b*r*sin(2*pi*i/n), w) for i in range(n)])
    def C(k, i):
        c = abs(1-2*(i/n))*2-1; v = k/(L-1); return (at('tail', .5+.5*c, v), [('parts', tx[0]+c*tx[3]*.9, tx[1]+(tx[2]-tx[1])*v, 1)])
    for k in range(L-1):
        for i in range(n):
            q = [(k, i), (k, i+1), (k+1, i+1), (k+1, i)]; face([g[a][b % n] for a, b in q], [C(a, b) for a, b in q])
    face(g[-1], [C(L-1, i) for i in range(n)])
tail()

# ---------- head: half painted from three blended views, mirrored
D = S['head']; hs = D['scale']; hc = D['cx']; DC = D['axis']
def HZ(y): return D['eye_z']-(y-D['eye_y'])*hs
def surf(y):
    """Half cross-section as (dx, depth pixels) from nose line to nape."""
    w = interp(D['w'], y); pr = interp(D['prof'], y); fr = interp(D['skull'], y); mw = interp(D['mw'], y); bk = interp(D['nape'], y); bw = interp(D['bw'], y); out = []
    for f in D['cols']:
        dx = f*w; q = math.sqrt(max(0, 1-f*f)); dep = DC+(fr-DC)*q**.9; t = dx/mw
        dep += (pr-fr)*max(0, 1-(t/1.18)**2.6)**.8 if t < 1.18 else 0
        ex, ey = D['eye']; dep += 13*math.exp(-((dx-ex)/52)**2-((y-ey+44)/20)**2)-13*math.exp(-((dx-ex)/34)**2-((y-ey)/20)**2)
        out.append((dx, dep))
    crest = DC-12; out.append((w, crest))
    for a in (0, .36, .70, 1):
        t = a*pi/2; out.append((bw*cos(t), crest-55+(bk-crest+55)*sin(t)))
    return out
rows = []
for y in D['rows']: rows.append((y, surf(y), 'n'))
lip = D['lip']; J = []
for y, sf, _ in rows:
    J.append((y, sf, 'u'))
    if y == lip:
        J.append((y, [(dx, d-(95 if dx < D['mouth'] else 0)) if i < len(D['cols']) else (dx, d) for i, (dx, d) in enumerate(sf)], 'in')); J.append((y, sf, 'l'))
K = len(J[0][1]); chin = D['chin']
def hw_(y, tag, dx, dep):
    if y >= chin+6: return mix('Head', 'Neck', (y-chin)/70)
    if (tag == 'l' or y > lip): 
        f = max(0, min(1, (dep-DC-40)/70))*max(0, min(1, (D['mouth']-dx)/(D['mouth']*.4))); return mix('Head', 'Jaw', f)
    if tag == 'in': return mix('Head', 'Jaw', .5)
    return {'Head': 1}
# column spacing in the atlas favours the face
ref = surf(D['eye'][1]+60); arc = [0]
for i in range(1, K): arc.append(arc[-1]+math.hypot(ref[i][0]-ref[i-1][0], (ref[i][1]-ref[i-1][1]))*(1.25 if i < len(D['cols'])-1 else .62))
arc = [a/arc[-1] for a in arc]; y0, y1 = D['rows'][0], D['rows'][-1]
def views(k, i):
    y, sf, tag = J[k]; dx, dep = sf[i]
    a = sf[max(0, i-1)]; b = sf[min(K-1, i+1)]; tx, td = b[0]-a[0], b[1]-a[1]; l = math.hypot(tx, td) or 1; nx, nd = -td/l, tx/l
    if i == 0: nx, nd = 0, 1
    if i == K-1: nx, nd = 0, -1
    wf = max(0, nd)**1.5*1.6; wb = max(0, -nd)**1.5*1.3; ws = max(0, nx)**3
    if i <= len(D['cols'])-2: wf, wb, ws = 1, 0, 0     # face stays one painting
    elif i <= len(D['cols']): wf = 0; ws = max(ws, .3)
    ex = D['ear_side']; ys = y+interp(D['side_dy'], y)
    if ((dep-ex[0])/ex[2])**2+((ys-ex[1])/ex[3])**2 < 1: ws = 0
    if i >= len(D['cols'])+1: wf = 0
    if wf+wb+ws < 1e-3: wf = 1
    return [('head', hc+dx, y, wf), ('head', D['back_cx']+dx, y, wb), ('head', dep, ys, ws)]
hd = {1: [], -1: []}
for sg in (1, -1):
    for k, (y, sf, tag) in enumerate(J):
        hd[sg].append([hd[1][k][i] if sg < 0 and i in (0, K-1) else hd[sg][k-1][i] if tag in ('in', 'l') and (dx >= D['mouth'] or i >= len(D['cols'])) else vert((sg*dx*hs, -(dep-DC)*hs+D['off_y'], HZ(y)), hw_(y, tag, dx, dep)) for i, (dx, dep) in enumerate(sf)])
    for k in range(len(J)-1):
        for i in range(K-1):
            q = [(k, i), (k+1, i), (k+1, i+1), (k, i+1)]; inner = 'in' in (J[k][2], J[k+1][2])
            cs = [flat('dark', b/K, .5) if inner else (at('head', arc[b], (J[a][0]-y0)/(y1-y0)), views(a, b)) for a, b in q]; ids = [hd[sg][a][b] for a, b in q]
            face(ids if sg > 0 else ids[::-1], cs if sg > 0 else cs[::-1])
    # fur tufts break the round cheek outline
    c0 = len(D['cols'])
    for k in range(len(J)-1):
        y, sf, tag = J[k]; y2 = J[k+1][0]
        if not D['ruff'][0] <= y < D['ruff'][1] or 'in' in (tag, J[k+1][2]) or y2 == y: continue
        dx = (sf[c0][0]+J[k+1][1][c0][0])/2; o = D['ruff'][2]*(1 if k % 2 else .65)
        tip = vert((sg*(dx+o)*hs, -(sf[c0][1]-30-DC)*hs+D['off_y'], HZ(y2+o*.75)), {'Head': 1})
        for side in (c0-1,):   # single sided pairs are unnecessary: the material is double sided
            ids = [hd[sg][k][c0], hd[sg][k+1][c0], tip]; back = side > c0
            cs = [(at('head', arc[c0], (y-y0)/(y1-y0)), views(k, c0)), (at('head', arc[c0], (y2-y0)/(y1-y0)), views(k+1, c0)), (at('head', arc[c0-1]*.4+arc[c0]*.6, (y2-y0)/(y1-y0)), None)]
            face(ids[::-1] if back else ids, cs[::-1] if back else cs)
crown = vert((0, D['off_y']-(D['crown'][1]-DC)*hs, HZ(D['crown'][0])), {'Head': 1})
for sg in (1, -1):
    for i in range(K-1):
        cs = [(at('head', arc[i], 0), views(0, i)), (at('head', arc[i+1], 0), views(0, i+1)), (at('head', (arc[i]+arc[i+1])/2, 0), views(0, i))]
        ids = [hd[sg][0][i], hd[sg][0][i+1], crown]; face(ids if sg > 0 else ids[::-1], cs if sg > 0 else cs[::-1])

# ---------- ears
E_ = D['ear']
for sd_, sg in SIDES:
    N = 10; cx, cy, ra, rb, rot = E_['x'], E_['y'], E_['a'], E_['b'], E_['rot']; dep = E_['dep']; B = 'Ear'+sd_
    def pt(r, i): 
        a = 2*pi*i/N; u, v = ra*r*cos(a), rb*r*sin(a); return (cx+u*cos(rot)-v*sin(rot), cy+u*sin(rot)+v*cos(rot))
    def ev(p, o): return vert((sg*p[0]*hs, -(dep+o-DC+.22*(p[0]-cx))*hs+D['off_y'], HZ(p[1])), {B: 1})
    def C(p, f):
        bx = (cx-ra*1.12, cy-rb*1.12, cx+ra*1.12, cy+rb*1.12); u, v = (p[0]-bx[0])/(bx[2]-bx[0]), (p[1]-bx[1])/(bx[3]-bx[1])
        return (at('earF' if f else 'earB', u, v), [('head', hc+p[0] if f else D['back_cx']+p[0], p[1], 1)])
    rim = [ev(pt(1, i), 0) for i in range(N)]
    for f, mo, co in ((1, -4, -34), (0, -46, -58)):
        md = [ev(pt(.66, i), mo if f else mo+8) for i in range(N)]; ct = ev((cx, cy), co)
        for i in range(N):
            j = (i+1) % N; a = [rim[i], rim[j], md[j], md[i]]; c = [C(pt(.97, i), f), C(pt(.97, j), f), C(pt(.66, j), f), C(pt(.66, i), f)]
            face(a, c); face([md[i], md[j], ct], [c[3], c[2], C((cx, cy), f)])

# ---------- atlas raster
alb = np.zeros((A, A, 3), np.float32); hit = np.zeros((A, A), bool)
for r, c in PAINT.items():
    x, y, w, h = R[r]; alb[y:y+h, x:x+w] = c; hit[y:y+h, x:x+w] = True
def sample(img, x, y):
    p = IMG[img]; h, w = p.shape[:2]; x = np.clip(x-.5, 0, w-1.01); y = np.clip(y-.5, 0, h-1.01); a = x.astype(int); b = y.astype(int); f = (x-a)[:, None]; g = (y-b)[:, None]
    return (p[b, a]*(1-f)+p[b, a+1]*f)*(1-g)+(p[b+1, a]*(1-f)+p[b+1, a+1]*f)*g
for cs in corners:
    if any(c[1] is None for c in cs): continue
    for q in range(1, len(cs)-1):
        tr = [cs[0], cs[q], cs[q+1]]; P = np.array([c[0] for c in tr], float)
        lo = np.maximum(np.floor(P.min(0)-1.5), 0).astype(int); hi = np.minimum(np.ceil(P.max(0)+1.5), A-1).astype(int)
        X, Y = np.meshgrid(np.arange(lo[0], hi[0]+1), np.arange(lo[1], hi[1]+1)); X = X.ravel(); Y = Y.ravel()
        M = np.array([[P[0, 0], P[1, 0], P[2, 0]], [P[0, 1], P[1, 1], P[2, 1]], [1, 1, 1]])
        if abs(np.linalg.det(M)) < .05: continue
        L = np.linalg.solve(M, np.stack([X+.5, Y+.5, np.ones(len(X))])); ok = L.min(0) > -.002
        near = ~ok & (L.min(0) > -.12) & ~hit[Y, X]
        for sel, mark in ((ok, True), (near, False)):
            if not sel.any(): continue
            l = L[:, sel]; col = 0; tot = 0
            for z in range(len(tr[0][1])):
                sx, sy, sw = (np.array([c[1][z][j] for c in tr], float)@l for j in (1, 2, 3)); sw = np.clip(sw, 0, None)[:, None]
                if sw.max() > 0: col = col+sample(tr[0][1][z][0], sx, sy)*sw; tot = tot+sw
            alb[Y[sel], X[sel]] = col/np.maximum(tot, 1e-5)
            if mark: hit[Y[sel], X[sel]] = True
alb = grow(alb, hit, 12)
alb[alb.sum(2) == 0] = S['fill']
# chin shadow on the painted neck hides the join with the head mesh
x, y, w, h = R['front']; ny_ = S.get('neck_shade')
if ny_:
    px = np.arange(w)/w*2-1; py = np.arange(h)/h*(fbox[3]-fbox[1])+fbox[1]
    k = np.clip((ny_[1]-py)/(ny_[1]-ny_[0]), 0, 1)[:, None]*np.clip((ny_[2]/S['front_hw']-abs(px))*8, 0, 1)[None]
    alb[y:y+h, x:x+w] *= (1-.62*k**.8)[..., None]
# masks: R ambient occlusion, G roughness, B metallic
orm = np.zeros_like(alb); orm[..., 0] = 1; orm[..., 1] = .91
mx, mn = alb.max(2), alb.min(2); sat = (mx-mn)/np.maximum(mx, .01)
hue = (alb[..., 1]-alb[..., 2])/np.maximum(alb[..., 0]-alb[..., 2], .01)
def rect(r): x, y, w, h = R[r]; return np.s_[max(0, y-4):y+h+4, max(0, x-4):x+w+4]
for r in ('front', 'back', 'legF', 'legB', 'armF', 'armB', 'collar', 'scarf', 'lining'):
    k = rect(r); g = (sat[k] > .52) & (hue[k] > .42) & (alb[k][..., 0] > .35) & (alb[k][..., 0] > alb[k][..., 1])
    if r in ('legF', 'legB', 'scarf', 'lining'): g[:] = False
    orm[k][..., 1] = np.where(g, .34, .86); orm[k][..., 2] = np.where(g, .80, 0)
for r in ('handB', 'handP', 'foot'):
    k = rect(r); g = mx[k] < .27; orm[k][..., 1] = np.where(g, .55, .91)
def headpx(dx, y):
    sf = surf(y); xs = [q[0] for q in sf[:len(D['cols'])]]; return R['head'][0]+np.interp(dx, xs, arc[:len(xs)])*R['head'][2], R['head'][1]+(y-y0)/(y1-y0)*R['head'][3]
yy_, xx_ = np.mgrid[:A, :A]
ex, ey = headpx(*D['eye']); m = ((xx_-ex)/D['eye_px'][0])**2+((yy_-ey)/D['eye_px'][1])**2 < 1; orm[m] = (1, .10, 0)
nx, ny = headpx(0, D['nose_y']); m = ((xx_-nx)/34)**2+((yy_-ny)/22)**2 < 1; orm[m] = (1, .42, 0)
name = S['name']; tex = root/'assets/vice_hero_proto/textures'; tex.mkdir(parents=True, exist_ok=True)
def image(n, a, data):
    im = bpy.data.images.new(n, a.shape[1], a.shape[0], alpha=False); im.colorspace_settings.name = 'Non-Color' if data else 'sRGB'
    im.pixels.foreach_set(np.dstack([a, np.ones(a.shape[:2], np.float32)])[::-1].astype(np.float32).ravel()); im.update()
    p = root/'build'/f'{n}.png'; im.filepath_raw = str(p); im.file_format = 'PNG'; im.save(); im.pack(); return im
half = orm.reshape(512, 2, 512, 2, 3).mean((1, 3))
def master(n, a):   # quality 100 is lossless VP8L
    im = bpy.data.images.new(n+'_master', a.shape[1], a.shape[0], alpha=False); im.colorspace_settings.name = 'Non-Color'
    im.pixels.foreach_set(np.dstack([a, np.ones(a.shape[:2], np.float32)])[::-1].astype(np.float32).ravel()); im.update()
    im.filepath_raw = str(tex/f'{n}.webp'); im.file_format = 'WEBP'; im.save(quality=100); bpy.data.images.remove(im)
master(name, alb); master(name+'RMA', half[..., [1, 2, 0]])
ia, io = image(name, alb, False), image(name+'ORM', half, True)

# ---------- mesh, skin, material
me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); uv = me.uv_layers.new(name='SharedAtlas')
for p, cs in zip(me.polygons, corners):
    p.use_smooth = True
    for l, c in zip(p.loop_indices, cs): uv.data[l].uv = (c[0][0]/A, 1-c[0][1]/A)
ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); ob.parent = rig; ob.modifiers.new('Skin', 'ARMATURE').object = rig
for b in rig.data.bones: ob.vertex_groups.new(name=b.name)
for i, w in enumerate(wts):
    for b, x in w.items(): ob.vertex_groups[b].add([i], x, 'REPLACE')
bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces)); bm.to_mesh(me); bm.free()
m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes['Principled BSDF']; m.use_backface_culling = False
t = nt.nodes.new('ShaderNodeTexImage'); t.image = ia; nt.links.new(t.outputs[0], bs.inputs['Base Color'])
t = nt.nodes.new('ShaderNodeTexImage'); t.image = io; sp = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(t.outputs[0], sp.inputs[0]); nt.links.new(sp.outputs[1], bs.inputs['Roughness']); nt.links.new(sp.outputs[2], bs.inputs['Metallic'])
me.materials.append(m); me.calc_loop_triangles(); print('BUILT', name, 'tris', len(me.loop_triangles), 'verts', len(verts), 'atlas used', round(float(hit.mean()), 3))
rig.data.pose_position = 'POSE'
for pb in rig.pose.bones: pb.matrix_basis.identity()
bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active = ob
bpy.ops.export_scene.gltf(filepath=str(root/f'assets/vice_hero_proto/{name}.glb'), use_selection=True, export_format='GLB', export_animations=False, export_yup=True, export_def_bones=False, export_image_format='AUTO')
for a in list(bpy.data.actions): bpy.data.actions.remove(a)
bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(root/f'blender/vice_hero_proto/{name}.blend'), compress=True)
