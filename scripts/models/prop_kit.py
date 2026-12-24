"""Shared builder for small prop sets from 4x2 concept sheets (front above, side below).
A prop is a name, a target size (height in metres, or ('W', m) / ('D', m) to lock width or depth), and a list of shapes.
Places are parts of its picture: u left to right and v top to bottom in the front view, w front to back in the side view."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()/'scripts/models'))
from cutout import *
from prop_views import Drawing, views

ALL = (0, 1, 0, 1)
turn = lambda u0=0, u1=1, v0=0, v1=1, w=.5, segs=12: ('turn', (u0, u1, v0, v1), w, segs)
loft = lambda u0=0, u1=1, v0=0, v1=1, w0=0, w1=1: ('loft', (u0, u1, v0, v1), w0, w1)
cut = lambda u0=0, u1=1, v0=0, v1=1, w0=0, w1=1: ('cut', (u0, u1, v0, v1), w0, w1)
slab = lambda u0=0, u1=1: ('slab', u0, u1)
box = lambda u0, u1, v0, v1, w0=0, w1=1: ('box', u0, u1, v0, v1, w0, w1)
tube = lambda r, pick, *pts: ('tube', r, pick, pts)   # r: metres. pick: where in the front view its colour is
legs = lambda u, v, w, a=.09, b=.18: [box(x, x+a, v, 1, z, z+b) for x in (u, 1-u-a) for z in (w, 1-w-b)]
fcard = lambda u0=0, u1=1, v0=0, v1=1, w=.5: ('fcard', u0, u1, v0, v1, w)   # cut-out front card at depth w
scard = lambda w0=0, w1=1, v0=0, v1=1, u=.5: ('scard', w0, w1, v0, v1, u)   # cut-out side card at width u

def spans(mask, a0, a1, v0, v1):
    """Left and right edge of every picture row inside a window, 0..1."""
    h, w = mask.shape
    c = mask[int(v0*h):max(int(v0*h)+2, round(v1*h)), int(a0*w):max(int(a0*w)+2, round(a1*w))]
    out = []
    for i, r in enumerate(c):
        q = np.flatnonzero(r)
        out.append((q[0]/w+int(a0*w)/w, (q[-1]+1)/w+int(a0*w)/w) if len(q) else out[-1] if out else (a0, a1))
    return out

def _scale_dims(spec, fw, fh, sw, sh):
    if isinstance(spec, (tuple, list)):
        axis, val = spec
        if axis == 'W': H = val*fh/fw
        elif axis == 'D': H = val*sh/sw
        else: H = val
    else: H = spec
    k = H/fh; W, D = fw*k, sw*H/sh
    if isinstance(spec, (tuple, list)):
        if spec[0] == 'W': W = spec[1]
        elif spec[0] == 'D': D = spec[1]
    return W, D, H

def _alpha_px(A, n, u, v):
    x, y, sx, sy, l, t, r, b = A.at[n]
    return ((x+min(max(u, 0), 1)*r*sx)/A.size, 1-(y+min(max(v, 0), 1)*b*sy)/A.size)

def _apply_alpha(A, masks, alpha_items, size):
    A.alpha = True
    A.clear = np.ones((size, size), np.float32)
    for kname, m in masks.items():
        if kname[:-1] not in alpha_items: continue
        x, y, sx, sy, l, t, r, b = A.at[kname]
        a = shrink(m.astype(np.float64)[..., None], sx)[..., 0]
        h, w = a.shape
        A.clear[y-PAD:y+h+PAD, x-PAD:x+w+PAD] = 0
        A.clear[y:y+h, x:x+w] = np.clip((a-.5)*1.6+.5, 0, 1)

def build_set(name, folder, sheets, open_set=(), deep_set=(), tops=None, size=2048, metal=.4,
              alpha=False, alpha_set=(), fix_box=None, crop_detail=None, show=False, limit=.05,
              edge=.3, show_cols=12, angle=40, ground=False, drawings=None, repaint=None, supplements=None):
    """Build one prop set from a dict of sheet_name -> [(PropName, size, shapes), ...]."""
    start()
    tops = tops or {}
    items, crops, extra = {}, {}, {}
    drawings = drawings or {}
    repaint = repaint or {}
    for sname, row in sheets.items():
        s = Sheet(f'props/{sname}.webp', 2, limit, columns=len(row))
        assert [len(q) for q in s.boxes] == [len(row)]*2, (sname, s.boxes)
        for i, (n, height, shapes) in enumerate(row):
            if n in drawings:
                for key,(rgb,mask) in views(sname,i):
                    crops[n+key] = (rgb,0,0,mask.shape[1],mask.shape[0],1.75 if n=="Forklift" else 1)
                    extra[n+key] = mask
                continue
            f, d = s.boxes[0][i], s.boxes[1][i]
            if fix_box: f, d = fix_box(n, f, d)
            if n in repaint or callable(shapes):
                additional = supplements(n) if supplements else views(sname,i)
                for key,(rgb,mask) in additional:
                    if key in 'FR': continue
                    crops[n+key] = (rgb,0,0,mask.shape[1],mask.shape[0],1)
                    extra[n+key] = mask
            items[n] = (height, shapes, *(s.cut(q, n in open_set) for q in (f, d)))
            if n in deep_set:
                for rgb, m in items[n][2:]: rgb[~m] = (.13, .09, .06)
            for k, (rgb, m) in zip('FS', items[n][2:]):
                det = crop_detail(n, k) if crop_detail else (.75 if k == 'S' else 1)
                crops[n+k] = (rgb, 0, 0, m.shape[1], m.shape[0], det)
    masks = {n+k: v | (n in deep_set) for n, q in items.items() for k, v in (('F', q[2][1]), ('S', q[3][1]))}
    masks.update(extra)
    A = Atlas(crops, size, masks=masks)
    if alpha: _apply_alpha(A, masks, set(alpha_set), size)
    M = material(name, A, metal=metal)
    root = pivot(name, (0, 0, 0))
    total = 0
    for n, (spec, shapes, (fr, fm), (sr, sm)) in items.items():
        fh, fw = fm.shape; sh, sw = sm.shape
        W, D, H = _scale_dims(spec, fw, fh, sw, sh)
        at = lambda u, v, w: V(((u-.5)*W, (w-.5)*D, (1-v)*H))
        m = Mesh(None)
        if edge is not None: m.edge = edge
        front = lambda pts, n_=None: [A.uv(n+'F', (p.x/W+.5)*fw, (1-p.z/H)*fh) for p in pts]
        side = lambda pts, n_=None: [A.uv(n+'S', (p.y/D+.5)*sw, (1-p.z/H)*sh) for p in pts]
        def paint(pts, q):
            if abs(q.z) > .75:   # no picture from above, so a top wears the front paint just below it, at one even scale
                u0, u1, v0, v1 = tops.get(n) or (.3, .7, min((1-p.z/H) for p in pts)+.03, min((1-p.z/H) for p in pts)+.1)
                v1 = min(v1, .99); v0 = min(v0, v1-.02)
                kv = min(1, (v1-v0)*H/D); ku = min((u1-u0), 3*kv, 1)   # wood may run three times longer than wide, that reads as grain
                return [A.uv(n+'F', ((u0+u1)/2+p.x/W*ku)*fw, ((v0+v1)/2+p.y/H*kv)*fh) for p in pts]
            return side(pts) if abs(q.x) > .72 else front(pts)
        pick = lambda uv: lambda pts, n_=None: [A.uv(n+'F', uv[0]*fw, uv[1]*fh)]*len(pts)
        detailed = callable(shapes)
        if n in repaint or detailed:
            drawing = Drawing(m,A,n,fw,D*fh/H,fh,H/fh)
        if detailed:
            shapes(drawing)
            shapes = ()
        for shape in shapes:
            first = len(m.f)
            if callable(shape):
                shape(m, at, front, side, paint, pick, W, D, H, fm, sm, A, n)
            kind = 'custom' if callable(shape) else shape[0]
            if kind in ('turn', 'loft'):
                (u0, u1, v0, v1) = shape[1]; f = spans(fm, u0, u1, v0, v1); N = len(f); vs = [v0+(v1-v0)*(i+.5)/N for i in range(N)]
                if kind == 'turn': table = [(v*H, (b-a)/2*W) for v, (a, b) in zip(vs, f)]
                else: g = spans(sm, shape[2], shape[3], v0, v1); g = [g[min(len(g)-1, int(i/N*len(g)))] for i in range(N)]; table = [(v*H, a*W, b*W, c*D, d*D) for v, (a, b), (c, d) in zip(vs, f, g)]
                keep = thin(table, max(.006*H, .004)); c = (min(a for a, b in f)+max(b for a, b in f))/2; rings = []
                for i in keep[::-1]:   # from the ground up
                    v = v0 if i == 0 else v1 if i == N-1 else vs[i]
                    if kind == 'turn': r = table[i][1]; rings.append([at(c, v, shape[2])+V((r*math.cos(t), r*math.sin(t), 0)) for t in (2*math.pi*j/shape[3] for j in range(shape[3]))])
                    else:
                        (a, b), (y0, y1) = f[i], g[i]; e = min((b-a)*W, (y1-y0)*D)*.16; ex, ey = e/W, e/D
                        rings.append([at(x, v, y) for x, y in ((a+ex, y0), (b-ex, y0), (b, y0+ey), (b, y1-ey), (b-ex, y1), (a+ex, y1), (a, y1-ey), (a, y0+ey))])
                m.loft(rings, paint)
            elif kind == 'cut':
                (u0, u1, v0, v1), w0, w1 = shape[1:]; c = fm[int(v0*fh):round(v1*fh), int(u0*fw):round(u1*fw)]
                o = [(u0+x/fw, v0+y/fh) for x, y in outline(c, max(1.2, .006*fh))][::-1]
                m.face([at(u, v, w0) for u, v in o], front, True); m.face([at(u, v, w1) for u, v in o[::-1]], front, True)
                for a, b in zip(o, o[1:]+o[:1]):
                    m.face([at(*a, w0), at(*a, w1), at(*b, w1), at(*b, w0)], lambda pts, q: front([V((p.x*.985, p.y, p.z)) for p in pts]), False)
            elif kind == 'slab':
                u0, u1 = shape[1:]; o = [(x/sw, y/sh) for x, y in outline(sm, .008*sh)][::-1]
                l, r = [at(u0, v, w) for w, v in o], [at(u1, v, w) for w, v in o]
                m.face(l[::-1], side, True); m.face(r, side, True)
                for i in range(len(o)): m.face([l[i-1], l[i], r[i], r[i-1]], paint, True)
            elif kind == 'box': u0, u1, v0, v1, w0, w1 = shape[1:]; m.box(at(u0, v1, w0), at(u1, v0, w1), paint)
            elif kind == 'tube': m.tube([at(*p) for p in shape[3]], shape[1], 6, pick(shape[2]))
            elif kind == 'cone': m.lathe(at(shape[1], shape[3][0][0], shape[2]), (0, 0, -1), [((v-shape[3][0][0])*H, r) for v, r in shape[3]], 10, pick(shape[4]))
            elif kind == 'wheel': u0, u1, w, v, r = shape[1:]; m.lathe(at(u0, v, w), (1, 0, 0), [(0, .001), (0, r*H), ((u1-u0)*W, r*H), ((u1-u0)*W, .001)], 16, lambda pts, q: side(pts) if abs(q.x) > .7 else pick((.03, .5))(pts))
            elif kind == 'fcard':
                u0, u1, v0, v1, w = shape[1:]
                saved = m.edge; m.edge = 0
                m.face([at(u0, v1, w), at(u1, v1, w), at(u1, v0, w), at(u0, v0, w)],
                       lambda pts, _, u0=u0, u1=u1, v0=v0, v1=v1: [_alpha_px(A, n+'F', c, r) for c, r in ((u0, v1), (u1, v1), (u1, v0), (u0, v0))], True)
                m.edge = saved
            elif kind == 'scard':
                w0, w1, v0, v1, u = shape[1:]
                saved = m.edge; m.edge = 0
                m.face([at(u, v1, w0), at(u, v1, w1), at(u, v0, w1), at(u, v0, w0)],
                       lambda pts, _, w0=w0, w1=w1, v0=v0, v1=v1: [_alpha_px(A, n+'S', c, r) for c, r in ((w0, v1), (w1, v1), (w1, v0), (w0, v0))], True)
                m.edge = saved
            if n in repaint:
                # Keep the measured silhouette, pivot and original triangulation.
                for face in m.f[first:]:
                    pts = [m.v[i] for i in face]
                    normal = sum(((p-pts[0]).cross(pts[j+1]-pts[0])
                                  for j,p in enumerate(pts[1:-1],1)),V()).normalized()
                    uv = repaint[n](drawing,shape,pts,normal)
                    for i,t in zip(face,uv): m.uv[i] = t
        ob = m.build(n, M, root, (0, 0, 0), angle=angle); total += m.tris
        if n in repaint or detailed: drawing.unfold_edges(ob)
        if ground:
            # Translate after triangulation so rounding cannot change a diagonal.
            base = min(v.co.z for v in ob.data.vertices)
            if base:
                for v in ob.data.vertices: v.co.z -= base
                ob.data.update()
        print(f'PROP {n} {m.tris} triangles, {W:.2f} x {D:.2f} x {H:.2f} m')
    for n,(draw,w,d,h,k,budget) in drawings.items():
        mesh = Mesh(None)
        drawing = Drawing(mesh,A,n,w,d,h,k)
        draw(drawing)
        ob = mesh.build(n,M,root)
        drawing.unfold_edges(ob)
        bpy.context.view_layer.update()
        print('PROP',n,mesh.tris,tuple(round(x,4) for x in ob.dimensions))
        assert mesh.tris <= budget, n
        total += mesh.tris
    save(name, folder)
    if show:
        for i, ob in enumerate(root.children):
            s = 1/max(ob.dimensions); ob.scale = (s, s, s); ob.location = (i % show_cols*1.25, i//show_cols*-1.6, 0)
        bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/f'tmp/{name.lower()}.blend'))
    return root, total
