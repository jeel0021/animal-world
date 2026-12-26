"""Measure a new hero from its pictures, using a finished hero as the template.
You give a few landmark rows and widths in body-picture pixels. Everything else is read from the painted outline.
marks: collar top, shoulder top, armhole bottom, waist, coat hem, knee, trouser end, sole."""
import bpy, numpy as np
from pathlib import Path
from outline import figure
MARKS = dict(tiger=[129, 153, 246, 330, 502, 690, 841, 915], tigress=[135, 162, 240, 311, 474, 690, 846, 916])
BODY = [None, None, None, None, None, 1.02, 1, 1, .95, .88, .84, .74, .37]          # torso narrows inside the coat
BACK = [6, 2, 0, 0, 0, 0, 0, 2, 7, 16, 23, 25, 38]; FRONT = [-9, -4, 0, 0, 0, 0, 0, -1, -5, -9, -13, -14, -28]
def mask(key, n, tol=.07):
    im = bpy.data.images.load(str(Path.cwd()/f'concept/heroes/{key}_{n}.webp')); w, h = im.size
    m = figure(np.array(im.pixels[:], np.float32).reshape(h, w, 4)[::-1, :, :3], tol); bpy.data.images.remove(im); return m
def run(m, y, x):
    """Outline to the left and right of x on row y."""
    r = m[int(round(y))]; a = b = int(round(x))
    if not r[a]:
        on = np.flatnonzero(r); a = b = int(on[np.argmin(abs(on-x))])
    while a > 0 and r[a-1]: a -= 1
    while b < len(r)-1 and r[b+1]: b += 1
    return a, b
def edge(m, ys, x0, x1, right):
    """Smoothed outline edge between two columns, for each row."""
    out = []
    for y in ys:
        q = [np.flatnonzero(m[int(k), x0:x1]) for k in np.clip([y-5, y-2, y, y+2, y+5], 0, m.shape[0]-1)]; q = [k[-1 if right else 0]+x0 for k in q if len(k)]
        out.append(float(np.median(q)) if q else None)
    return out
def fit(key, base, marks, cf, cb, collar, seam, pit, inner, hand, foot, head, rig=None, **over):
    B = mask(key, 'body'); P = mask(key, 'parts'); old = MARKS['tigress' if base['name'] == 'Tigress' else 'tiger']; S = {**base}
    M = lambda y: float(np.interp(y, old, marks)) if y <= old[-1] else y-old[-1]+marks[-1]
    side = P[:640, :500]; rows = np.flatnonzero(side.sum(1) > 3); full = np.flatnonzero(B.sum(1) > 3); k = (full[-1]-full[0])/(rows[-1]-rows[0])
    sy = lambda y: rows[-1]-(full[-1]-y)/k; half = lambda y: (lambda a, b: (b-a)/2)(*run(B, y, cf)); cut = lambda y: edge(side, [sy(y)], 0, 500, False)+edge(side, [sy(y)], 0, 500, True)
    s = over['s']; cx = sum(cut(marks[2]))/2; ys = [M(t[0]) for t in base['torso']]; T = []
    for i, y in enumerate(ys):
        hw = [collar, collar+(seam*.925-collar)*.52, seam*.925, seam*.98, pit*1.04][i] if i < 5 else half(min(y, marks[4]-8))*BODY[i]
        b, f = cut(min(y, marks[4]-6)); T.append((y, hw, b+BACK[i], f+FRONT[i])+base['torso'][i][4:])
    for i in (2, 1, 0): y, hw, b, f, *r = T[i]; T[i] = (y, hw, max(b, T[i+1][2]+2), min(f, T[i+1][3]-6), *r)      # chin and scarf must not push the collar rows out
    K = []
    for i, (y, hw, _, b, f, gap) in enumerate(base['skirt']):
        y = M(y); b, f = cut(min(y, marks[4]-5)); t = i/(len(base['skirt'])-1); w = max((run(B, q, cf+pit*.62)[1]-run(B, q, cf-pit*.62)[0])/2 for q in (min(y, marks[4]-14), min(y+4, marks[4]-10)))   # from both coat halves, because the coat is open in the middle
        if i == 0:   # the first row meets the torso, so nothing shows at the waist
            I = lambda j: float(np.interp(y, [q[0] for q in T], [q[j] for q in T])); K.append((y, I(1)*1.004, inner[0], I(2), I(3), gap)); continue
        K.append((y, w*(1.012+.012*t), inner[0]+(inner[1]-inner[0])*t, b, f, gap))
    hem = marks[4]+10; leg = [M(y) for y in base['leg_y']]; leg = [y if abs(y-hem) > 6 or y < hem else hem+6 for y in leg]; C, D, Y = [], [], []
    for y in leg:
        q = max(y, hem+26); a, b = run(B, q, cf+pit*.62); a = max(a, cf+2); C.append((y, (a+b)/2-cf)); c, d = cut(max(y, hem+58)); D.append((y, (d-c)*(.90 if y < hem-3 else 1))); Y.append((y, (c+d)/2))   # measured below the coat, which hides the trouser top
    P0, P1, amax = over.pop('arm'); d = cb-cf; at = lambda y: float(np.interp(y, *zip(*C)))
    r = base['rig']; ry = lambda y: M(y); H = {**base['hand'], **hand}
    R = dict(spine=[(ry(y), b) for y, b in r['spine']], leg=[(at(ry(r['leg'][0][1]))*.98, ry(r['leg'][0][1]), -.002), (at(marks[5]), marks[5], -.004), (at(marks[6]), marks[6]+21, .022)], arm_y=.0, arm_len=1.12, back_y=r['back_y'], hip_w=max(r['hip_w'], T[9][1]*s+.01)); R.update(rig or {})
    out = dict(sole=marks[7], hem_y=hem, side_k=k, front_cx=cf, back_cx=cb, side_cx=cx, torso=T, skirt=K, leg_y=leg, leg_c=C, leg_d=D, leg_cy=Y, rig=R, front_hw=max(max(q[1] for q in T), max(q[1] for q in K))+1,
               front_y=(marks[0]-1, marks[4]+3), wide=(marks[2]-16, marks[0]+7), armF=(P0, P1, P0[0]-15), armB=((P0[0]+d, P0[1]), (P1[0]+d, P1[1]), P0[0]+d-15), arm_max=amax, hand=H, foot=foot, head=head, back_box=marks[0]-24, tuck=.20, wing=marks[1], plain=seam)
    S.update(out); S.update(over); return S
def head(key, cx, back_cx, axis, rows, eye, lip, chin, dy, skull, mw, w, bw, prof={}, nape={}, neck=(400, 400, -400), **q):
    """Head outlines. w, bw, prof and nape override the measured edge where an ear or fur hides it. neck limits half width, front and back below the chin."""
    m = mask(key, 'head'); I = lambda t, x: float(np.interp(x, *zip(*sorted(t)))); W, BW, PR, NA, SK = [], [], [], [], []
    for y in rows:
        ys = y+I(dy, y); a, b = run(m, y, cx); c, d = run(m, y, back_cx); low = y > chin; f = edge(m, [ys], 700, 1470, True)[0]; n = edge(m, [ys], 700, 1470, False)[0]
        W.append((y, min(w.get(y, (b-a)/2), neck[0] if low else 999))); BW.append((y, min(bw.get(y, (d-c)/2), neck[0] if low else 999)))
        f = prof.get(y, f); PR.append((y, min(f, axis+neck[1]) if low else f)); NA.append((y, max(nape.get(y, n), axis+neck[2]) if low else nape.get(y, n)))
        SK.append((y, PR[-1][1]-4 if low else min(I(skull, y), PR[-1][1])))
    return dict(cx=cx, back_cx=back_cx, axis=axis, rows=rows, eye=eye, eye_y=eye[1], lip=lip, chin=chin, side_dy=dy, skull=SK, mw=mw, w=W, bw=BW, prof=PR, nape=NA, side=True, **q)
