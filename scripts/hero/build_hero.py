"""Build one single-mesh, single-atlas hero from painted views on HeroRig.
blender -b --factory-startup -P scripts/hero/build_hero.py -- tiger
Every face corner stores an atlas position and weighted source-image positions.
The atlas is then rasterised from the paintings, so paint and mesh always agree."""
import bpy, bmesh, sys, math
import numpy as np
from pathlib import Path
from mathutils import Vector as V
root = Path.cwd(); sys.path.insert(0, str(root/'scripts/hero'))
from specs import SPECS
from rig import build, hand_frame, FINGERS
from outline import figure
key = sys.argv[-1]; S = SPECS[key]
pi, cos, sin = math.pi, math.cos, math.sin
A = 1024
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
rig = build(S); rig.data.pose_position = 'REST'
bone = lambda n: rig.data.bones[n].head_local.copy()

# ---------- sources: remove background and extend paint past the outline
def load(n):
    im = bpy.data.images.load(str(root/f'concept/heroes/{key}_{n}.webp')); w, h = im.size
    p = np.array(im.pixels[:], np.float32).reshape(h, w, 4)[::-1, :, :3].copy()
    m = figure(p)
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
for n in ('body', 'head', 'parts')+(('antlers',) if S.get('antlers') else ()): IMG[n], MASK[n] = load(n)
if S['head'].get('side'):   # paint fur over the ear in the side view, because the ear is its own mesh
    ex, ey, rx, ry = S['head']['ear_side']; p = IMG['head']; h, w = p.shape[:2]; Y, X = np.mgrid[:h, :w]; q = ((X-ex)/rx)**2+((Y-ey)/ry)**2; a = np.clip((1.12-q)/.3, 0, 1)[..., None]; a[:, 1470:] = 0
    dy = int(ry*1.75); IMG['head'] = p*(1-a)+np.roll(p, -dy, 0)*a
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
s = S['s']; yb = S['sole']; sd = S.get('side_k', 1.5195)*s
def Z(y): return (yb-y)*s
cf, cb = S['front_cx'], S['back_cx']
fbox = (cf-S['front_hw'], S['front_y'][0], cf+S['front_hw'], S['front_y'][1])
bbox = (cb, S.get('back_box', S['front_y'][0]-22), cb+S['front_hw'], S['front_y'][1])
def spread(c, k=.45):                       # share edge stretch between planar and arc spacing
    a = 1-math.acos(max(-1, min(1, abs(c))))/(pi/2)
    return math.copysign((1-k)*abs(c)+k*a, c)
PLAIN = {}
if 'wing' in S:          # the plainest patch of coat near each shoulder, as (distance from centre, row)
    P_ = IMG['body']; y_ = S['torso'][5][0]; x_ = cb+S['torso'][5][1]*.55; ref_ = np.median(P_[int(y_)-12:int(y_)+12, int(x_)-12:int(x_)+12], (0, 1))
    for front in (True, False):
        best = 9
        for dy in range(10, 28, 4) if front else range(14, 74, 4):   # in front, stay above the pocket square
            for q in np.arange(.60, 1.02, .04):
                dx = q*S['plain']; e = 0
                for sg in (1, -1): b = P_[int(S['wing']+dy)-7:int(S['wing']+dy)+7, int((cf if front else cb)+sg*dx)-7:int((cf if front else cb)+sg*dx)+7]; e += float(np.abs(b-ref_).max(2).mean())
                if e < best: best = e; PLAIN[front] = (float(dx), float(S['wing']+dy))
    print('PLAIN', S['name'], PLAIN)
def cloth(c, front, hw, y):
    x = spread(c, .12+.33*max(0, min(1, (y-S['wide'][0])/60)))*hw*.97     # chest keeps the painting's own spacing
    if 'wing' in S:   # the shoulder top faces up, so its outer end takes plain cloth instead of stretched embroidery
        px, py = PLAIN[front]; t = max(0, min(1, (abs(c)-(.86 if front else .70))/(.08 if front else .16)))*max(0, min(1, (S['wing']+26-y)/20))
        x += (math.copysign(px, c)+(x-math.copysign(hw, c))*.2-x)*t; y += (py+(y-S['wing'])*.2-y)*t
    # Beside the armhole the picture has the dark gap between arm and coat. Take the cloth from further in.
    gap = max(0, min(1, (y-S['torso'][S['armhole']][0]-12)/14))*max(0, min(1, (S['torso'][S['armhole']+2][0]+130-y)/50))
    x = math.copysign(min(abs(x), hw*(.97-.17*gap)), x)
    if front: return planar('front', 'body', fbox, cf+x, y)
    return planar('back', 'body', bbox, cb+abs(x), max(y, S['wide'][1]))
def spinew(z):
    a, b, c = (bone(n).z for n in ('Hips', 'Spine', 'Chest'))
    return mix('Spine', 'Chest', (z-b)/(c-b)) if z >= b else mix('Hips', 'Spine', (z-a)/(b-a))

# ---------- torso: closed loft. columns run from character right, across the front, round the back
def ring_loft(rows, n, corner, weight, caps=(0, 0), hole=lambda k, i: False, first=None, ang=None):
    ang = ang or (lambda i: 2*pi*i/n)
    ids = []
    for k, row in enumerate(rows):
        if k == 0 and first: ids.append(first); continue
        ids.append([vert(row['p'](ang(i)), weight(k, ang(i))) for i in range(n)])
    for k in range(len(rows)-1):
        for i in range(n):
            if hole(k, i): continue
            j = i+1; front = i < n//2
            q = [(k, i), (k+1, i), (k+1, j), (k, j)]
            face([ids[a][b % n] for a, b in q], [corner(a, ang(b), front) for a, b in q])
    for e, c in zip((0, -1), caps):
        if c:
            r = ids[e]; mid = vert(sum((verts[i] for i in r), V())/n, wts[r[0]]); k = 0 if e == 0 else len(rows)-1
            for i in range(n):
                f = i < n//2; cs = [corner(k, ang(i), f), corner(k, ang(i+1), f), c if c != 1 else corner(k, pi/2 if f else 1.5*pi, f)]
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
def dip(a, dy): return dy*max(0, sin(a))
def trow(y, hw, b, f, dy=0):
    q = oval(0, 0, hw*s, -(f-S['side_cx'])*sd, -(b-S['side_cx'])*sd)
    return dict(y=y, hw=hw, dy=dy, p=lambda a: q(a)+V((0, 0, Z(y+dip(a, dy)))))
tors = [trow(*t) for t in S['torso']]; AH = S['armhole']
def TORSO_ANG(i): return math.radians(([0, 14]+[28+20.667*q for q in range(7)]+[166, 180, 194]+[208+20.667*q for q in range(7)]+[346])[i % 20]+360*(i//20))
torso_ids = ring_loft(tors, 20, lambda k, a, f: cloth(-cos(a), f, tors[k]['hw'], tors[k]['y']+dip(a, tors[k]['dy'])), lambda k, a: spinew(Z(tors[k]['y'])), (0, 1),
    ang=TORSO_ANG,
    hole=lambda k, i: AH <= k < AH+2 and i in (0, 1, 8, 9, 10, 11, 18, 19))
# armhole loops: armpit, front, top, back. The sleeve grows from these same vertices
SEAM = [(AH+k, i) for k, i in ((2, 10), (2, 9), (2, 8), (1, 8), (0, 8), (0, 9), (0, 10), (0, 11), (0, 12), (1, 12), (2, 12), (2, 11))]
def armhole(sg):
    loop = [torso_ids[k][(i if sg > 0 else 10-i) % 20] for k, i in SEAM]
    for v, q in zip(loop, (.3, .3, .3, .5, .45, .5, .5, .5, .45, .5, .3, .3)): wts[v] = mix('Chest', 'ShoulderL' if sg > 0 else 'ShoulderR', q)
    return loop
skirt_top = []

# ---------- jacket skirt: two closed flaps, open in front, vented behind for the tail
def skirt():
    rows = S['skirt']; m = 9; L = len(rows)
    for sg in (1, -1):
        lay = []
        for lay_off in (0, -.007):
            g = []
            for k, (y, hw, inner, b, f, gap) in enumerate(rows):
                off = lay_off-.004*(k == 0)   # top edge tucks under the torso
                rx = hw*s+off; fy = -(f-S['side_cx'])*sd-off; by = -(b-S['side_cx'])*sd+off; cy = (fy+by)/2; ry = (by-fy)/2; line = []
                t0 = -math.acos(min(1, inner*s/rx)**1.25); t1 = math.acos(min(1, gap/rx)**1.25)
                for i in range(m):
                    t = t0+(t1-t0)*i/(m-1); v = k/(L-1); d = (1-t/(pi/2))/2       # d 1 at front, 0 at back
                    q = min(1, 1.5*v); fr = max(0, min(1, (d-.22)/.5)); fr = fr*fr*(3-2*fr); sf_ = 'L' if sg > 0 else 'R'; w = {'Hips': 1-q, 'CoatF'+sf_: q*fr, 'CoatB'+sf_: q*(1-fr)}
                    if k == 0: w = spinew(Z(y))
                    line.append((vert((sg*rx*max(0, cos(t))**(.86 if k == 0 else .8), cy+ry*math.copysign(abs(sin(t))**(.86 if k == 0 else .72), t), Z(y)), w), t, y, hw))
                g.append(line)
                if k == 0 and lay_off == 0: skirt_top.extend(e[0] for e in line)
            lay.append(g)
        def c(e, front):
            _, t, y, hw = e; k = .45+S.get('coat_k', 0)*max(0, (cos(t)-.55)/.45)   # a deep body needs more paint where it turns to the side
            if front:   # keep the painted front edge exactly on the flap edge
                return planar('front', 'body', fbox, cf+sg*min(hw*.97, spread(cos(t), k)*hw*.97), y)
            return planar('back', 'body', bbox, cb+spread(cos(t), k)*hw*.97, y)
        mid = min(range(m), key=lambda i: abs(lay[0][1][i][1]))
        for k in range(L-1):
            for i in range(m-1):
                q = [(k, i), (k, i+1), (k+1, i+1), (k+1, i)]; f = i < mid
                o = [lay[0][a][b] for a, b in q]; n = [lay[1][a][b] for a, b in q]
                face([e[0] for e in o], [c(e, f) for e in o]); # the lining starts one row down, where it can be seen, and splits on the same diagonal as the cloth so a twist cannot push it through
                if k: r = (2, 1, 0, 3); face([n[z][0] for z in r], [flat('lining', q[z][1]/8, q[z][0]/8) for z in r])
        def rim(p, q, f):
            es = [lay[0][p[0]][p[1]], lay[0][q[0]][q[1]], lay[1][q[0]][q[1]], lay[1][p[0]][p[1]]]
            cs = [c(es[0], f), c(es[1], f)]; face([e[0] for e in es], cs+cs[::-1])
        for i in range(m-1): rim((L-1, i), (L-1, i+1), i < mid)
        for k in range(L-1): rim((k, 0), (k+1, 0), True); rim((k, m-1), (k+1, m-1), False)
skirt()

# ---------- raised collar and scarf
def band(rows, r, img, box, n=16, open_=0.0, rep=1, wt=lambda k: mix('Chest', 'Neck', .4*k)):
    ids = []; st = -pi/2+open_; sp = 2*pi-2*open_
    for k, (z, rx, ry, cy) in enumerate(rows):
        ids.append([vert((rx*cos(st+sp*i/n), cy+ry*sin(st+sp*i/n), z), wt(k)) for i in range(n+(open_ > 0))])
    N = len(ids[0])
    for k in range(len(rows)-1):
        for i in range(n):
            q = [(k, i), (k, i+1), (k+1, i+1), (k+1, i)]
            face([ids[a][b % N] for a, b in q], [planar(r, img, box, box[0]+(box[2]-box[0])*(1-abs(1-(abs(1-2*b/n)*rep) % 2) if rep > 1 else abs(1-2*b/n))*.96, box[3]-(box[3]-box[1])*min(1, a/(len(rows)-1))) for a, b in q])
for b in S['bands']: band(**{**b, 'rows': [(Z(y), *q) for y, *q in b['rows']]})

# ---------- legs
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
        q = 1-S.get('tuck', .10)*max(0, min(1, (S['hem_y']+12-y)/(45 if 'tuck' not in S else 20))); r = (b-a)/2*s*q; d = interp(S['leg_d'], y)*sd/2*q; cx_ = sg*((a+b)/2-cf)*s; cy = -(interp(S['leg_cy'], y)-S['side_cx'])*sd*.3+c.y*.7
        rows.append(dict(z=z, v=(y-legy[0])/(legy[-1]-legy[0]), s=(y, a, b, a2, b2), p=oval(cx_, z, r, cy-d, cy+d, .93)))
    def corner(k, a, f, sg=sg, rows=rows):
        c = spread(-cos(a))*sg; y, x0, x1, x2, x3 = rows[k]['s']; lo, hi = (x0, x1) if f else (x2, x3)
        return (at('legF' if f else 'legB', .5+.5*c, rows[k]['v']), [('body', (lo+hi)/2+c*(hi-lo)/2*.95, max(y, S['hem_y']+(S['hem_y']-y)*.6 if y < S['hem_y'] else y), 1)])
    def w(k, a, rows=rows, hz=hip.z, kz=kn.z, U=U, Lw=Lw):
        z = rows[k]['z']; return mix('Hips', U, (hz+.05-z)/.12) if z > hz-.09 else mix(U, Lw, (kz+.075-z)/.15)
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
ts = [-.02, .045, .12, .22, .33, .44, .52, .57, .63, .74, .85, .92, 1]
sF = scan('body', *S['armF'], ts); sB = scan('body', *S['armB'], ts)
for sd_, sg in SIDES:
    sh, a, e, m = ['Shoulder'+sd_, 'UpperArm'+sd_, 'LowerArm'+sd_, 'Hand'+sd_]; PA, PE, PM = bone(a), bone(e), bone(m)
    l1, l2 = (PE-PA).length, (PM-PE).length; fe = l1/(l1+l2); rows = []
    for k, t in enumerate(ts):
        c = PA.lerp(PE, t/fe) if t < fe else PE.lerp(PM, (t-fe)/(1-fe)*1.03)
        d = ((PE-PA).normalized()*(1-min(1, max(0, (t-fe+.1)/.2)))+(PM-PE).normalized()*min(1, max(0, (t-fe+.1)/.2))).normalized()
        n = V((sg*-d.z, 0, sg*d.x)).normalized(); r = (sF[k][0]-sF[k][1]).length/2*s*S.get('arm_k', 1)
        P_, Q_ = V(S['armF'][0]), V(S['armF'][1]); ax = P_+(Q_-P_)*max(0, min(.985, t)); off = (sF[k][0]+sF[k][1])/2-ax; c = c+V((sg*off.x*s, 0, -off.y*s))*max(0, 1-max(0, t-.75)*4)
        def p(q, c=c, n=n, r=r): return c+n*(-cos(q)*r)*1.0+V((0, -sin(q)*r*1.02, 0))
        rows.append(dict(t=t, p=p))
    def corner(k, q, f, rows=rows):
        # At the seam the sleeve has the very colour of the coat and turns into its own cloth along the first panel.
        # Between arm and coat the picture has only a dark gap, so nothing is taken from there.
        i = round(q/(2*pi/12)) % 12; row, col = SEAM[i]; T = tors[row]; a = TORSO_ANG(col)
        coat = cloth(cos(a) if f else -cos(a), f, T['hw'], T['y']+dip(a, T['dy']))[1][0]   # in front from the side without a pocket square
        own = 1 if k else {0: 0, 1: .3, 2: .7}.get(i, 1) if f else 0   # the lapel and its gold stay on the chest
        s0 = (sF if f else sB)[max(k, 1)]; c = spread(-cos(q)); x = (s0[0]+s0[1])/2+(s0[0]-s0[1])/2*c*(.62 if k < 2 else .94)
        return (at('armF' if f else 'armB', .5+.5*c, (max(0, rows[k]['t']+.02))/1.02), [('body', x.x, x.y, own), (*coat[:3], 1-own)])
    def w(k, q, rows=rows, a=a, e=e, sh=sh, sd_=sd_, fe=fe):
        t = rows[k]['t']
        if t < .2: return mix(sh, a, .35+(t-.045)/.16)
        return mix(a, e, (t-fe+.09)/.18) if t < .7 else mix(e, 'LowerArmTwist'+sd_, (t-.66)/.24)
    ring_loft(rows, 12, corner, w, (0, 0), first=armhole(sg))

# ---------- hands: painted back and palm share one outline
H = S['hand']; hs_ = H['scale']
def hand(sd_, sg):
    M = bone('Hand'+sd_); P = hand_frame(S, M, (M-bone('LowerArm'+sd_)).normalized(), sg)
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
        B = nm+sd_; L = y1-y0; th = hw*hs_*.95; curl = lambda q: -.030*q*q
        rows = [(x0+(x1-x0)*q, y0+L*q, hw*k, th*k, curl(q)) for q, k in ((0, .95), (.38, 1.02), (.75, .95), (.97, .62))]
        J_ = [nm+q+sd_ for q in ('', '2', '3')[:dict(FINGERS)[nm]]]
        W_ = [mix(HN, J_[0], .45), mix(J_[0], J_[1], .5), mix(J_[1], J_[-1], .5), {J_[-1]: 1}]
        tube(rows, 6, lambda k, W_=W_: W_[k], (x1+cl[0], y1+cl[1], curl(1)-.008))
for sd_, sg in SIDES: hand(sd_, sg)

# ---------- feet: top painting, real toes and claws
T = S['foot']
def foot(sd_, sg):
    F, TO = 'Foot'+sd_, 'Toes'+sd_; ax = bone(F).x; fs = T['scale']; bx = T['box']
    def C(x, y): return (at('foot', (x-bx[0])/(bx[2]-bx[0]), (y-bx[1])/(bx[3]-bx[1])), [('parts', x, y, 1)])
    def yy(iy): return T['heel']-(iy-T['y0'])*fs
    fw = lambda y, ty=bone(TO).y: mix(F, TO, (ty+.025-y)/.05)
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
    for z, r, iy in ((bone(F).z+.075, .052, T['box'][1]+6), (bone(F).z+.018, .056, T['box'][1]+40), (.07, .064, T['box'][1]+85)):
        sh.append((iy, r, [vert((ax+sg*r*T['shaft']*cos(2*pi*i/10), bone(F).y-.006+r*T['shaft']*1.12*sin(2*pi*i/10), z), {F: 1}) for i in range(10)]))
    for k in range(2):
        for i in range(10):
            q = [(k, i), (k, i+1), (k+1, i+1), (k+1, i)]
            face([sh[a][2][b % 10] for a, b in q], [C(T['cx']+T['ankle']*spread(cos(2*pi*b/10))*.95, sh[a][0]) for a, b in q])
    if T.get('hoof'):   # two flat-soled halves with a real gap between them
        for x, tip, hw, top_ in T['toes']:
            tx = ax+sg*(x-T['cx'])*fs; lean = 1 if x < T['cx'] else -1; g = []; N = 8; prof = [(top_-55, .86, .062, 0), (top_, 1, .058, 0), (top_+(tip-top_)*.55, .84, .046, .12), (tip, .34, .022, .42)]
            for iy, k, zt, inn in prof: g.append([vert((tx+sg*hw*fs*(k*cos(2*pi*i/N)+lean*inn), yy(iy), max(0, zt*(.5+.6*sin(2*pi*i/N)))), {TO: 1}) for i in range(N)])
            col = lambda a, b: C(x+hw*(.9*prof[a][1]*spread(cos(2*pi*b/N))+lean*prof[a][3]), max(prof[a][0], top_+8) if a else prof[a][0])
            for k in range(3):
                for i in range(N):
                    q = [(k, i), (k, i+1), (k+1, i+1), (k+1, i)]
                    face([g[a][b % N] for a, b in q], [col(a, b) for a, b in q])
            face(g[3], [col(3, i) for i in range(N)])
        return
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
def hz_(y, dx, w):   # under a long jaw the throat starts higher than the chin
    return HZ(y-D.get('throat', 0)*max(0, 1-dx/w)*(chin < y < chin+20))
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
    if D.get('side') and i <= len(D['cols']):           # long muzzles are painted from the side view where they turn away
        wb = 0; ws = max(0, min(1, (nx-.50)/.30), min(1, (dx/interp(D['w'], y)-.70)/.12) if D.get('throat') else 0) if i and (y <= chin+4 or D.get('throat')) else 0; wf = 1-ws
    elif i <= len(D['cols'])-2: wf, wb, ws = 1, 0, 0     # face stays one painting
    elif i <= len(D['cols']): wf = 0; ws = max(ws, .3)
    ex = D['ear_side']; ys = y+interp(D['side_dy'], y)
    if not D.get('side') and ((dep-ex[0])/ex[2])**2+((ys-ex[1])/ex[3])**2 < 1: ws = 0
    if i >= len(D['cols'])+1: wf = 0
    if wf+wb+ws < 1e-3: wf, wb = (1, 0) if i <= len(D['cols']) else (0, 1)
    by = yb-HZ(y)/s; bk = max(0, min(1, (y-chin-6)/40)) if i < len(D['cols']) else 0
    if D.get('throat'): bk = 0 if len(S['bands']) > 1 else bk*(1-ws)      # a scarf hides the join, and the side view already shows the neck
    return [('head', hc+dx, y, wf*(1-bk)), ('head', D['back_cx']+dx, y, wb*(1-bk)), ('head', dep, ys, ws*(1-bk)), ('body', cf+min(dx*hs/s, S['neck_hw']), max(by, S['neck_y']), bk)]
hd = {1: [], -1: []}
for sg in (1, -1):
    for k, (y, sf, tag) in enumerate(J):
        hd[sg].append([hd[1][k][i] if sg < 0 and i in (0, K-1) else hd[sg][k-1][i] if tag in ('in', 'l') and (dx >= D['mouth'] or i >= len(D['cols'])) else vert((sg*dx*hs, -(dep-DC)*hs+D['off_y'], hz_(y, dx, sf[len(D['cols'])][0])), hw_(y, tag, dx, dep)) for i, (dx, dep) in enumerate(sf)])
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

# ---------- eyelids: patches hidden under the brow that roll down over the painted eye
def skin(x, y):          # depth of the faceted head mesh, not the smooth formula
    rs = D['rows']; k = max(0, min(len(rs)-2, sum(q <= y for q in rs)-1)); v = []
    for q in rs[k:k+2]: f = surf(q)[:len(D['cols'])]; v.append(float(np.interp(x, [e[0] for e in f], [e[1] for e in f])))
    return v[0]+(v[1]-v[0])*(y-rs[k])/(rs[k+1]-rs[k])
def lids():
    ex, ey = D['eye']; ed = S['rig']['eye_dep']; hw, up, lo = S['rig']['lid']; N = 7; c, q = cos(LID_OPEN*pi/180), sin(LID_OPEN*pi/180)
    for sd_, sg in SIDES:
        g = []
        for v in (0, .13, .55, 1):
            line = []
            for i in range(N):
                u = 2*i/(N-1)-1; a = 1-abs(u)**2.2; x = ex+hw*u; dy = lo*a+(-up-lo)*a*v+2*(1-a); d = skin(x, ey+dy)+7-ed
                y_, d_ = -dy*c+d*q, d*c+dy*q     # closed shape rolled up and back into the skull
                line.append(vert((sg*x*hs, -(ed+d_-DC)*hs+D['off_y'], HZ(ey)+y_*hs), {'Lid'+sd_: 1}))
            g.append(line)
        lx, ly = S.get('lid_skin', (22, 74)); sf = surf(ey+ly-14)[:len(D['cols'])]; xs = [e[0] for e in sf]
        def C(a, b):
            x, y = lx+40*b/(N-1), ey+ly-13*a; return (at('head', float(np.interp(x, xs, arc[:len(xs)])), (y-y0)/(y1-y0)), None)
        for a in range(3):
            for b in range(N-1):
                t = [(a, b), (a, b+1), (a+1, b+1), (a+1, b)]; face([g[i][j] for i, j in t], [flat('dark') if a == 0 else C(i, j) for i, j in t])
LID_OPEN = S.get('lid_open', 80)
lids()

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

# ---------- antlers: each beam follows its front and side picture, row by row
ANTLER = [([(900, 468, 942, 42), (870, 474, 942, 38), (780, 505, 935, 35), (690, 545, 908, 33), (610, 597, 895, 30), (550, 642, 891, 26), (460, 662, 896, 20), (370, 650, 935, 13), (287, 598, 1000, 2)], 6),
          ([(800, 500, 945, 24), (780, 575, 1040, 19), (752, 632, 1118, 13), (706, 664, 1168, 2)], 5), ([(612, 592, 895, 24), (580, 680, 958, 19), (540, 718, 1008, 13), (489, 735, 1037, 2)], 5)]
if S.get('antlers'):
    for sg in (1, -1):
        for t, (beam, N) in enumerate(ANTLER):
            pts = [V((sg*(fx-411)*hs, -(sx-942+1062-DC)*hs+D['off_y'], HZ(y-742))) for y, fx, sx, r in beam]; g = []; L = len(pts); v0 = (0, .56, .78)[t]; vh = (.54, .2, .2)[t]
            for k, p in enumerate(pts):
                d = (pts[min(k+1, L-1)]-pts[max(k-1, 0)]).normalized(); a = d.cross(V((0, 1, 0))).normalized(); b = a.cross(d); r = beam[k][3]*hs
                g.append([vert(p+a*r*cos(2*pi*i/N)+b*r*sin(2*pi*i/N), {'Head': 1}) for i in range(N)])
            C = lambda k, i: (at('scarf', k/(L-1), v0+vh*abs(1-2*i/N)), [('antlers', beam[k][1]+beam[k][3]*.8*(1-2*abs(1-2*i/N)), beam[k][0], 1)])
            for k in range(L-1):
                for i in range(N):
                    q = [(k, i), (k, i+1), (k+1, i+1), (k+1, i)]; face([g[a][b % N] for a, b in q], [C(a, b) for a, b in q])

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
# masks: R ambient occlusion, G roughness, B metallic
orm = np.zeros_like(alb); orm[..., 0] = 1; orm[..., 1] = .91
mx, mn = alb.max(2), alb.min(2); sat = (mx-mn)/np.maximum(mx, .01)
hue = (alb[..., 1]-alb[..., 2])/np.maximum(alb[..., 0]-alb[..., 2], .01)
def rect(r): x, y, w, h = R[r]; return np.s_[max(0, y-4):y+h+4, max(0, x-4):x+w+4]
for r in ('front', 'back', 'legF', 'legB', 'armF', 'armB', 'collar', 'scarf', 'lining'):
    k = rect(r); g = (sat[k] > .52) & (hue[k] > .42) & (alb[k][..., 0] > .35) & (alb[k][..., 0] > alb[k][..., 1])
    if S.get('metal') == 'silver': g = (sat[k] < .26) & (mx[k] > .30) & (mx[k] < .86)
    if S.get('metal') == 'copper': g = (sat[k] > .34) & (hue[k] > .20) & (alb[k][..., 0] > .50)
    if r in ('legF', 'legB', 'scarf', 'lining'): g[:] = False
    if r == 'front':      # throat fur is not gold
        h, w = g.shape; yy = np.arange(h)[:, None]/h*(fbox[3]-fbox[1])+fbox[1]; xx = abs(np.arange(w)[None]/w*2-1)*S['front_hw']; ny_ = S['torso'][0][0]; g &= ~((yy < ny_+(125 if S.get('metal') == 'silver' else 76)) & (xx < S['neck_hw']+8-(yy-ny_-21)*(.35 if S.get('metal') == 'silver' else .6)))
    orm[k][..., 1] = np.where(g, .34, .86); orm[k][..., 2] = np.where(g, .80, 0)
for r in ('handB', 'handP', 'foot'):
    k = rect(r); g = mx[k] < S.get('claw', .27); orm[k][..., 1] = np.where(g, .55, .91)
def headpx(dx, y):
    sf = surf(y); xs = [q[0] for q in sf[:len(D['cols'])]]; return R['head'][0]+np.interp(dx, xs, arc[:len(xs)])*R['head'][2], R['head'][1]+(y-y0)/(y1-y0)*R['head'][3]
yy_, xx_ = np.mgrid[:A, :A]
ex, ey = headpx(*D['eye']); m = ((xx_-ex)/D['eye_px'][0])**2+((yy_-ey)/D['eye_px'][1])**2 < 1; orm[m] = (1, .10, 0)
nx, ny = headpx(0, D['nose_y']); m = ((xx_-nx)/34)**2+((yy_-ny)/22)**2 < 1; orm[m] = (1, .42, 0)
name = S['name']; tex = root/'assets/heroes/textures'; tex.mkdir(parents=True, exist_ok=True)
def image(n, a, data):
    im = bpy.data.images.new(n, a.shape[1], a.shape[0], alpha=False); im.colorspace_settings.name = 'Non-Color' if data else 'sRGB'
    im.pixels.foreach_set(np.dstack([a, np.ones(a.shape[:2], np.float32)])[::-1].astype(np.float32).ravel()); im.update()
    p = root/'tmp'/f'{n}.png'; im.filepath_raw = str(p); im.file_format = 'PNG'; im.save(); im.pack(); return im
half = orm.reshape(512, 2, 512, 2, 3).mean((1, 3))
def master(n, a):   # quality 100 is lossless VP8L
    im = bpy.data.images.new(n+'_master', a.shape[1], a.shape[0], alpha=False); im.colorspace_settings.name = 'Non-Color'
    im.pixels.foreach_set(np.dstack([a, np.ones(a.shape[:2], np.float32)])[::-1].astype(np.float32).ravel()); im.update()
    im.filepath_raw = str(tex/f'{n}.webp'); im.file_format = 'WEBP'; im.save(quality=100); bpy.data.images.remove(im)
master(name, alb); master(name+'_RMA', half[..., [1, 2, 0]])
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
from shoulders import settle, raised; settle(ob, rig.data.bones)
bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces)); bm.to_mesh(me); bm.free()
# matching normals across hidden joins stop the light from drawing a line there
me.update(); nr = [v.normal.copy() for v in me.vertices]; out = [n.copy() for n in nr]
near = lambda v, pool: min(pool, key=lambda i: (verts[i]-verts[v]).length)
tp = [i for r_ in torso_ids for i in r_]; neck = [hd[g][k][i] for g in (1, -1) for k in range(len(J)-3, len(J)) for i in range(len(D['cols']))]
for v in skirt_top: out[v] = nr[near(v, tp)]
for i in range(1, 10): out[torso_ids[0][i]] = nr[near(torso_ids[0][i], neck)]
ku = next(k for k, q in enumerate(J) if q[2] == 'in')-1
for g in (1, -1):
    for i in range(K):
        n = (nr[hd[g][ku-1][i]]+nr[hd[g][ku+3][i]]).normalized(); out[hd[g][ku][i]] = out[hd[g][ku+2][i]] = n
me.normals_split_custom_set_from_vertices(out)
m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes['Principled BSDF']; m.use_backface_culling = False
t = nt.nodes.new('ShaderNodeTexImage'); t.image = ia; nt.links.new(t.outputs[0], bs.inputs['Base Color'])
t = nt.nodes.new('ShaderNodeTexImage'); t.image = io; sp = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(t.outputs[0], sp.inputs[0]); nt.links.new(sp.outputs[1], bs.inputs['Roughness']); nt.links.new(sp.outputs[2], bs.inputs['Metallic'])
me.materials.append(m); me.calc_loop_triangles(); print('BUILT', name, 'tris', len(me.loop_triangles), 'verts', len(verts), 'atlas used', round(float(hit.mean()), 3))
raised(ob, rig, {'Tiger': 'Male', 'Tigress': 'Female'}.get(name, name), root)
rig.data.pose_position = 'POSE'
for pb in rig.pose.bones: pb.matrix_basis.identity()
bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active = ob
bpy.ops.export_scene.gltf(filepath=str(root/f'assets/heroes/{name}.glb'), use_selection=True, export_format='GLB', export_animations=False, export_yup=True, export_def_bones=False, export_image_format='AUTO', export_morph_normal=False)
for a in list(bpy.data.actions): bpy.data.actions.remove(a)
bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(root/f'blender/heroes/{name}.blend'), compress=True)
