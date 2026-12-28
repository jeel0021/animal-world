"""Candidate paint for a finished model, from one prompt.

The model stays as it is: same mesh, same UV, same collision. Its five sides are drawn flat at one scale, the image model
paints over that drawing, and the picture is laid back onto the sheet, dot by dot. This is only a candidate: detailed
or occluded models need extra angles and visual approval before replacing game paint.

  python -B scripts/tools/repaint.py guide assets/beach_cafe/BeachCafe tmp/sheet/x "what it is and how it should look"
  python -B scripts/tools/repaint.py bake  assets/beach_cafe/BeachCafe tmp/sheet/x picture.png out.webp

guide writes guide.png, height.png (white is near), prompt.txt and layout.json. Needs numpy (Blender's Python), ffmpeg, dwebp, cwebp.
"""
import json, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parents[1]/'models')]
from view_sheet import EYES, GAP, SIZE, VIEWS, layout, png, ppm, spans
from fill_sheets import read, spread
import struct


def load(path):
    b = Path(path).read_bytes(); n = struct.unpack_from('<I', b, 12)[0]; j = json.loads(b[20:20+n])
    def arr(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; c = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]
        return np.frombuffer(b, {5126: '<f4', 5123: '<u2', 5125: '<u4', 5121: 'u1'}[a['componentType']], a['count']*c, 28+n+v.get('byteOffset', 0)+a.get('byteOffset', 0)).reshape(-1, c)
    P, U = [], []
    for nd in j['nodes']:
        if 'mesh' in nd and '-col' not in nd.get('name', '').lower() and 'convcol' not in nd.get('name', '').lower():
            assert not {'matrix', 'rotation', 'scale'} & set(nd), 'a turned part'
            for p in j['meshes'][nd['mesh']]['primitives']:
                f = arr(p['indices']).astype(int).reshape(-1, 3); v = arr(p['attributes']['POSITION'])+np.array(nd.get('translation', (0, 0, 0)))
                P.append(v[f]); U.append(arr(p['attributes']['TEXCOORD_0'])[f])
    return np.concatenate(P).astype(float), np.concatenate(U).astype(float)


def sweep(px, py, w, h):
    """Every dot inside a triangle: rows, columns and the three weights."""
    x0, x1, y0, y1 = max(0, int(np.floor(px.min()))), min(w, int(np.ceil(px.max()))+1), max(0, int(np.floor(py.min()))), min(h, int(np.ceil(py.max()))+1)
    den = (py[1]-py[2])*(px[0]-px[2])+(px[2]-px[1])*(py[0]-py[2])
    if x1 <= x0 or y1 <= y0 or abs(den) < 1e-9: return None
    Y, X = np.mgrid[y0:y1, x0:x1]; X, Y = X+.5, Y+.5
    a = ((py[1]-py[2])*(X-px[2])+(px[2]-px[1])*(Y-py[2]))/den; b = ((py[2]-py[0])*(X-px[2])+(px[0]-px[2])*(Y-py[2]))/den; c = 1-a-b
    m = (a >= -1e-6) & (b >= -1e-6) & (c >= -1e-6)
    jj, ii = np.nonzero(m)
    return (jj+y0, ii+x0, np.stack([a[m], b[m], c[m]])) if len(jj) else None


def views(P, U, sheet=None):
    span = spans(P.reshape(-1, 3).min(0), P.reshape(-1, 3).max(0)); k, boxes = layout(span)
    a = np.full((SIZE[1], SIZE[0], 3), 255, np.uint8); deep = {}
    N = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]); N /= np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]
    for v, axes in EYES.items():
        r, u, e = (np.array(q, float) for q in axes); z = np.full((SIZE[1], SIZE[0]), -1e9)
        for t in np.flatnonzero(N@e > .02):
            s = sweep(boxes[v][0]+(P[t]@r-span[v][0])*k, boxes[v][3]-(P[t]@u-span[v][2])*k, SIZE[0], SIZE[1])
            if not s: continue
            j, i, w = s; far = (P[t]@e)@w; hit = far > z[j, i]+1e-5; j, i, w = j[hit], i[hit], w[:, hit]; z[j, i] = far[hit]
            if sheet is not None:
                q = U[t].T@w; a[j, i] = sheet[np.clip((q[1]*sheet.shape[0]).astype(int), 0, sheet.shape[0]-1), np.clip((q[0]*sheet.shape[1]).astype(int), 0, sheet.shape[1]-1)]
        deep[v] = z
    return span, k, boxes, a, deep, N


def guide(model, out, look):
    P, U = load(model+'.glb'); out = Path(out); out.mkdir(parents=True, exist_ok=True)
    span, k, boxes, a, deep, _ = views(P, U, read(Path(model+'.webp')))
    png(out/'guide.png', a); (out/'layout.json').write_text(json.dumps(dict(scale=k, size=SIZE, boxes=boxes)))
    g = np.zeros((SIZE[1], SIZE[0]))
    lo, hi = P.reshape(-1, 3).min(0), P.reshape(-1, 3).max(0)
    for v, (_, _, e) in EYES.items():
        e = np.array(e, float); near, far = max(lo@e, hi@e), min(lo@e, hi@e); m = deep[v] > -1e8; g[m] = 40+215*(deep[v][m]-far)/(near-far)
    png(out/'height.png', np.repeat(g.astype(np.uint8)[..., None], 3, 2))
    lines = ['Edit the attached picture. It shows one finished game object flat from five sides at true size. Repaint it in much higher quality and keep every part exactly where it is.', '', f'Canvas: {SIZE[0]} x {SIZE[1]} dots, same as the picture. {k} dots = 1 metre in every view.', 'The views and their boxes (left, top, right, bottom in dots):']
    lines += [f'- {v.upper()}: {", ".join(map(str, boxes[v]))}' for v in VIEWS]
    lines += ['', 'Keep:', '- Every outline, edge, post, door, window, step and gap at the same dots. Flat orthographic drawing, no perspective. Nothing moved, resized, added or left out.', '- The same part has the same colour, wear and detail in every view where it is seen.',
              '- Surfaces that are blurred, smeared, striped or stretched in the picture get clean, crisp, true material instead.', '- Each thing is painted once, no doubled feature, no noise, no repeated pattern.', '',
              'Look: '+look, 'Even soft daylight without direction, soft contact shade only in real corners. No cast shadow, no ground, no people, no writing, no numbers, no frames. Pure white between the views.']
    (out/'prompt.txt').write_text('\n'.join(lines)+'\n'); print('\n'.join(lines))


def bake(model, out, picture, target):
    P, U = load(model+'.glb'); old = read(Path(model+'.webp')); H, W = old.shape[:2]
    if Path(target).resolve() == Path(model+'.webp').resolve():
        raise ValueError('Bake to a candidate file first; inspect it before replacing the game texture')
    Path(out).mkdir(parents=True, exist_ok=True)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', picture, '-pix_fmt', 'rgb24', str(Path(out)/'in.ppm')], check=True); pic = ppm(Path(out)/'in.ppm').astype(np.float32); fx, fy = pic.shape[1]/SIZE[0], pic.shape[0]/SIZE[1]
    span, k, boxes, _, deep, N = views(P, U)
    best = np.zeros((H, W), np.float32); new = np.zeros((H, W, 3), np.float32); used = np.zeros((H, W), bool)
    for v, axes in EYES.items():
        r, u, e = (np.array(q, float) for q in axes)
        # Paint of one side only: nothing white from beyond the edge
        solid = deep[v] > -1e8
        for t in range(len(P)):
            face = N[t]@e
            s = sweep(U[t][:, 0]*W, U[t][:, 1]*H, W, H)
            if s is None: continue
            j, i, w = s; used[j, i] = True
            if face < .25: continue
            p = P[t].T@w; x, y, d = boxes[v][0]+(r@p-span[v][0])*k, boxes[v][3]-(u@p-span[v][2])*k, e@p
            X, Y = np.clip(x.astype(int), 0, SIZE[0]-1), np.clip(y.astype(int), 0, SIZE[1]-1)
            # Seen when nothing nearer stands before it. One dot of room at every edge.
            seen = (d > deep[v][Y, X]-.05/max(face, .3)) & solid[Y, X]
            take = seen & (face > best[j, i]); j, i, x, y = j[take], i[take], x[take]*fx-.5, y[take]*fy-.5
            x0, y0 = np.clip(np.floor(x).astype(int), 0, pic.shape[1]-2), np.clip(np.floor(y).astype(int), 0, pic.shape[0]-2); a, b = np.clip(x-x0, 0, 1)[:, None], np.clip(y-y0, 0, 1)[:, None]
            new[j, i] = (pic[y0, x0]*(1-a)+pic[y0, x0+1]*a)*(1-b)+(pic[y0+1, x0]*(1-a)+pic[y0+1, x0+1]*a)*b; best[j, i] = face
    got = best > 0
    # White from outside the outline is not paint.
    got &= ~((new.min(2) > 236) & (np.abs(old.astype(int)-255).min(2) > 40))
    # What no side sees keeps its old paint, moved to the new colours by the parts that were painted near it.
    keep = used & ~got; a, b = old[got].astype(float), new[got]
    if not len(a): raise ValueError('No painted texels reached the model; check the view layout and UVs')
    q = np.concatenate([a, np.ones((len(a), 1))], 1)[::17]; fit = np.linalg.lstsq(q, b[::17], rcond=None)[0]
    result = new.copy(); result[keep] = np.clip(np.concatenate([old[keep], np.ones((keep.sum(), 1))], 1)@fit, 0, 255)
    result = spread(np.clip(result, 0, 255).astype(np.uint8), used)
    with tempfile.TemporaryDirectory(dir=Path(out)) as td:
        raw = Path(td)/'paint.ppm'
        raw.write_bytes(f'P6\n{W} {H}\n255\n'.encode()+result.tobytes())
        subprocess.run(['cwebp', '-quiet', '-lossless', '-z', '6', str(raw), '-o', str(target)], check=True)
    coverage = float(got.sum()/used.sum())
    print(f'{coverage:.0%} of the used sheet is new paint, {1-coverage:.0%} is seen from no side and keeps its old paint in the new colours')
    if coverage < .99:
        print('QUALITY GATE FAIL: unseen UV paint exceeds 1%; add measured angles or authored patches and inspect the rendered model before replacement')
        raise SystemExit(2)


def preview(model, candidate, out):
    P, U = load(model+'.glb')
    _, _, _, old, _, _ = views(P, U, read(Path(model+'.webp')))
    _, _, _, new, _, _ = views(P, U, read(Path(candidate)))
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    png(out/'old_views.png', old)
    png(out/'candidate_views.png', new)


if __name__ == '__main__': {'guide': guide, 'bake': bake, 'preview': preview}[sys.argv[1]](*sys.argv[2:])
