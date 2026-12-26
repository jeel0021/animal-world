"""The flat pictures of far trees, drawn from the real light models (Name_Mid) into free places of the set's atlas.
blender -b --factory-startup --python-exit-code 1 -P scripts/models/far_trees.py -- nature wild [--check tmp/tree_far_check.png] [--dry]
nature.py and wild.py run it after a rebuild. Only the trees in TREES are pictures in the game; rocks and banana are always real there.
It reads the saved .glb and atlas, writes the atlas and Far.json, and prints how well picture and model agree at 60 m.
The picture is plain paint: the light in it has no sun direction, it only evens out what FarTree.gdshader does otherwise than Tree.gdshader."""
import json, math, sys
from pathlib import Path
import bpy
import numpy as np

ROOT = Path.cwd()
TREES = ('Banyan', 'Neem', 'Palm', 'Gulmohar', 'Coconut', 'JungleTree', 'Pine', 'Mangrove')
FOLDERS = {'nature': 'Nature', 'wild': 'Wild'}
TAU = 2*math.pi
GAME = 1024            # size the game imports the atlas at
DIST, HIGH, FOV, EYE = 60.0, 480, 60.0, 3.0
FOCAL = HIGH/2/math.tan(math.radians(FOV/2))
TINT = np.array([.72+.28*2/math.pi]*2+[(.72+.28*2/math.pi)*.92])   # mean shade island.gd gives each far tree
PAD = 8                # atlas pixels kept clear round a picture
DENSE = 30.0           # atlas pixels for one metre, less when there is no room


def lin(c): return np.where(c <= .04045, c/12.92, ((np.clip(c, 0, None)+.055)/1.055)**2.4)
def srgb(c): return np.where(c <= .0031308, c*12.92, 1.055*np.clip(c, 0, None)**(1/2.4)-.055)
def unit(v): return v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)

# ---------- files

def read(path):
    """Rows from the top, straight RGBA: the paint under clear pixels is kept."""
    im = bpy.data.images.load(str(path), check_existing=False); im.alpha_mode = 'CHANNEL_PACKED'; w, h = im.size
    a = np.empty(w*h*4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(h, w, 4)[::-1].copy()

def write(path, rgba, fmt='WEBP'):
    h, w = rgba.shape[:2]; im = bpy.data.images.new('out', w, h, alpha=True); im.alpha_mode = 'CHANNEL_PACKED'
    im.pixels.foreach_set(np.ascontiguousarray(rgba[::-1], np.float32).ravel()); im.filepath_raw = str(path); im.file_format = fmt
    im.save(quality=100); bpy.data.images.remove(im)

def meshes(path):
    """name -> corners of every triangle: place (z up), uv, normal."""
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=str(path)); out = {}
    for o in bpy.context.scene.objects:
        if o.type != 'MESH': continue
        me = o.data; me.calc_loop_triangles(); n = len(me.loop_triangles)
        loops = np.empty(n*3, np.int32); me.loop_triangles.foreach_get('loops', loops)
        vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', vi)
        co = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get('co', co)
        uv = np.empty(len(me.loops)*2, np.float32); me.uv_layers[0].data.foreach_get('uv', uv)
        no = np.empty(len(me.loops)*3, np.float32); me.corner_normals.foreach_get('vector', no)
        M = np.array(o.matrix_world); R = M[:3, :3]
        p = co.reshape(-1, 3)[vi[loops]] @ R.T + M[:3, 3]; nr = unit(no.reshape(-1, 3)[loops] @ np.linalg.inv(R))
        u = uv.reshape(-1, 2)[loops].copy(); u[:, 1] = 1-u[:, 1]
        out[o.name] = (p.reshape(n, 3, 3), u.reshape(n, 3, 2), nr.reshape(n, 3, 3))
    return out

# ---------- the atlas as the phone samples it

def half(a): return (a[0::2, 0::2]+a[1::2, 0::2]+a[0::2, 1::2]+a[1::2, 1::2])/4

def mips(a):
    while a.shape[0] > GAME: a = half(a)
    out = [a]
    while out[-1].shape[0] > 1: out.append(half(out[-1]))
    return out

def bilinear(a, uv):
    n = a.shape[0]; x = uv[:, 0]*n-.5; y = uv[:, 1]*n-.5; i = np.floor(x).astype(int); j = np.floor(y).astype(int); fx = (x-i)[:, None]; fy = (y-j)[:, None]
    g = lambda jj, ii: a[np.clip(jj, 0, n-1), np.clip(ii, 0, n-1)]
    return (g(j, i)*(1-fx)+g(j, i+1)*fx)*(1-fy)+(g(j+1, i)*(1-fx)+g(j+1, i+1)*fx)*fy

def sample(chain, uv, lod):
    lod = min(max(lod, 0), len(chain)-1); l = int(lod); f = lod-l
    c = bilinear(chain[l], uv)
    return c if f < 1e-3 else c*(1-f)+bilinear(chain[min(l+1, len(chain)-1)], uv)*f

# ---------- light, as Canopy.gdshaderinc and weather_manager.gd (day) give it

SUN = lin(np.array([1.0, .91, .76]))*1.32
AMB = lin(np.array([.76, .84, .94]))*.62*.65+lin(np.array([.66, .79, .90]))*.35*.62

def sun_dir(turn=0.0):
    p, y = math.radians(-46), math.radians(34)+turn
    return np.array([math.sin(y)*math.cos(p), math.cos(y)*math.cos(p)*-1, -math.sin(p)])   # Blender axes, towards the sun

def light(n, l, v):
    ndl = np.maximum(n @ l, 0)[:, None]; back = np.maximum(-(v @ l), 0)**3
    return AMB+(ndl+np.array([.08, .12, .18])*(1-ndl)+np.array([1.05, 1.15, .65])*np.atleast_1d(back)[:, None]*.42)*SUN

def shade_crown(c, height):
    f = np.clip((height-1.5)/2.5, 0, 1); forest = .38*f*f*(3-2*f)
    sun = c @ np.array([.22, .69, .09]); g = np.clip((c[:, 1]/np.maximum(c[:, 0], .001)-.53)/.36, 0, 1); g = g*g*(3-2*g)
    cool = np.array([.40, 1.21, .43])*sun[:, None]
    return c+(cool-c)*(forest*g)[:, None]

def far_normal(back): return unit(np.array([back[0]*.35, back[1]*.35, 1.0]))

# ---------- drawing

def raster(tri, inv_w, wide, high):
    """Triangles in pixels. Yields the covered pixel numbers and their weights for each."""
    for k in range(len(tri)):
        p = tri[k]; x0, y0 = np.maximum(np.floor(p.min(0)).astype(int), 0); x1 = min(int(math.ceil(p[:, 0].max())), wide); y1 = min(int(math.ceil(p[:, 1].max())), high)
        if x1 <= x0 or y1 <= y0: continue
        area = (p[1, 0]-p[0, 0])*(p[2, 1]-p[0, 1])-(p[1, 1]-p[0, 1])*(p[2, 0]-p[0, 0])
        if abs(area) < 1e-9: continue
        gx, gy = np.meshgrid(np.arange(x0, x1)+.5, np.arange(y0, y1)+.5)
        a = ((p[1, 0]-gx)*(p[2, 1]-gy)-(p[1, 1]-gy)*(p[2, 0]-gx))/area
        b = ((p[2, 0]-gx)*(p[0, 1]-gy)-(p[2, 1]-gy)*(p[0, 0]-gx))/area
        c = 1-a-b; m = (a >= -1e-6) & (b >= -1e-6) & (c >= -1e-6)
        if not m.any(): continue
        w = np.stack([a[m], b[m], c[m]], 1)*inv_w[k]; z = w.sum(1); w /= z[:, None]
        yield k, ((gy[m]-.5).astype(int)*wide+(gx[m]-.5).astype(int)), w, z

def camera(az):
    back = np.array([math.sin(az), -math.cos(az), 0.0]); right = np.array([math.cos(az), math.sin(az), 0.0]); return back, right

class Screen:
    """A window of the 480 px high screen, round a tree 60 m away, the camera level at eye height."""
    def __init__(self, W, H):
        self.w = int(FOCAL*W/(DIST-W/2))+12; top = FOCAL*(H-EYE)/(DIST-W/2)+6; low = FOCAL*(EYE)/(DIST-W/2)+6
        self.h = int(top+low); self.cx, self.cy = self.w/2, top

def view_mesh(mesh, chain, az, screen, turn=0.0):
    P, U, N = mesh; back, right = camera(az); cam = back*DIST+np.array([0, 0, EYE])
    d = (cam-P) @ back; x = screen.cx+FOCAL*((P-cam) @ right)/d; y = screen.cy-FOCAL*(P[..., 2]-EYE)/d
    tri = np.stack([x, y], 2); depth = np.zeros(screen.w*screen.h); col = np.zeros((screen.w*screen.h, 3)); l = sun_dir(turn)
    geo = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0])
    for k, at, w, z in raster(tri, 1/d, screen.w, screen.h):
        uv = w @ U[k]; t = U[k]*GAME
        ta = abs((t[1, 0]-t[0, 0])*(t[2, 1]-t[0, 1])-(t[1, 1]-t[0, 1])*(t[2, 0]-t[0, 0])); sa = abs((tri[k, 1, 0]-tri[k, 0, 0])*(tri[k, 2, 1]-tri[k, 0, 1])-(tri[k, 1, 1]-tri[k, 0, 1])*(tri[k, 2, 0]-tri[k, 0, 0]))
        c = sample(chain, uv, .5*math.log2(max(ta, 1e-9)/max(sa, 1e-9)))
        keep = (c[:, 3] >= .45) & (z > depth[at])
        if not keep.any(): continue
        at, w, z, c = at[keep], w[keep], z[keep], c[keep, :3]
        pos = w @ P[k]; n = unit(w @ N[k])
        if geo[k] @ (cam-P[k, 0]) < 0: n = -n
        c = shade_crown(c, pos[:, 2]); v = unit(cam-pos)
        depth[at] = z; col[at] = np.clip(srgb(lin(c)*light(n, l, v)), 0, 1)
    return col.reshape(screen.h, screen.w, 3), (depth > 0).reshape(screen.h, screen.w)

def view_card(chain, rect, W, H, az, screen, turn=0.0):
    """rect: u0, v0, u1, v1 on the atlas."""
    back, right = camera(az); cam = back*DIST+np.array([0, 0, EYE])
    gx, gy = np.meshgrid(np.arange(screen.w)+.5, np.arange(screen.h)+.5)
    s = (gx-screen.cx)*DIST/FOCAL/W+.5; t = 1-(EYE-(gy-screen.cy)*DIST/FOCAL)/H
    inside = (s >= 0) & (s <= 1) & (t >= 0) & (t <= 1); col = np.zeros(inside.shape+(3,)); mask = np.zeros(inside.shape, bool)
    uv = np.stack([rect[0]+(rect[2]-rect[0])*s[inside], rect[1]+(rect[3]-rect[1])*t[inside]], 1)
    lod = math.log2(max((rect[3]-rect[1])*GAME/(H*FOCAL/DIST), 1e-9))
    c = sample(chain, uv, lod); keep = c[:, 3] >= .4
    rgb = shade_crown(c[:, :3], (1-t[inside])*H)*TINT
    pos = right*((s[inside]-.5)*W)[:, None]+np.array([0, 0, 1.0])*((1-t[inside])*H)[:, None]
    rgb = np.clip(srgb(lin(rgb)*light(np.tile(far_normal(back), (len(rgb), 1)), sun_dir(turn), unit(cam-pos))), 0, 1)
    col[inside] = rgb*keep[:, None]; mask[inside] = keep
    return col, mask

def paint(mesh, chain, az, W, H, wide, high, over=4, sharp=-1.25):
    """Straight from the side: paint without light, and how much of each pixel is covered."""
    P, U, N = mesh; back, right = camera(az); w_, h_ = wide*over, high*over
    tri = np.stack([((P @ right)/W+.5)*w_, (1-P[..., 2]/H)*h_], 2); depth = np.full(w_*h_, -1e9); col = np.zeros((w_*h_, 3))
    far = far_normal(back); geo = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0])
    turns = [sun_dir(i*TAU/8) for i in range(8)]
    lum = np.array([.22, .69, .09])
    flat = sum(light(far[None], l, back) for l in turns)/8
    for k, at, w, _ in raster(tri, np.ones((len(P), 3)), w_, h_):
        uv = w @ U[k]; t = U[k]*GAME
        # the same level of the leaf pictures as the model shows at 60 m
        ta = abs((t[1, 0]-t[0, 0])*(t[2, 1]-t[0, 1])-(t[1, 1]-t[0, 1])*(t[2, 0]-t[0, 0])); sa = abs((tri[k, 1, 0]-tri[k, 0, 0])*(tri[k, 2, 1]-tri[k, 0, 1])-(tri[k, 1, 1]-tri[k, 0, 1])*(tri[k, 2, 0]-tri[k, 0, 0]))
        sa *= (FOCAL/DIST*W/w_)*(FOCAL/DIST*H/h_)
        c = sample(chain, uv, .5*math.log2(max(ta, 1e-9)/max(sa, 1e-9))+sharp)
        pos = w @ P[k]; d = pos @ back; keep = (c[:, 3] >= .45) & (d > depth[at])
        if not keep.any(): continue
        at, w, d, c = at[keep], w[keep], d[keep], c[keep, :3]
        n = unit(w @ N[k])
        if geo[k] @ back < 0: n = -n
        e = sum(light(n, l, back) for l in turns)/8
        ratio = ((e @ lum)/(flat @ lum))[:, None]
        depth[at] = d; col[at] = np.clip(srgb(lin(c)*ratio)/TINT, 0, 1)
    cov = (depth > -1e9).reshape(high, over, wide, over).astype(np.float64)
    col = col.reshape(high, over, wide, over, 3).sum((1, 3)); n = cov.sum((1, 3))
    return col/np.maximum(n, 1)[..., None], n/over**2

def blend(mesh, chain, az, W, H, wide, high, mix):
    """One side's picture. With mix, its outline leans towards what most sides show; paint it has none of comes from the others."""
    rgb, cov = paint(mesh, chain, az, W, H, wide, high)
    if not mix: return rgb, cov
    others = [paint(mesh, chain, az+i*TAU/4, W, H, wide, high) for i in (2, 1, 3)]
    votes = (cov+sum(c for _, c in others))/4
    have = cov > 0
    for c_rgb, c in others:
        empty = ~have & (c > 0); rgb[empty] = c_rgb[empty]; have |= empty
    out = cov*(1-mix)+votes*mix
    return rgb, np.where(have, out, 0)

def grow(rgb, have):
    """Carry the paint outwards until everything has some."""
    rgb, have = rgb*have[..., None], have.copy()
    while not have.all():
        w = have.astype(np.float64); n = np.zeros_like(w); c = np.zeros_like(rgb)
        pw = np.pad(w, 1); pc = np.pad(rgb, ((1, 1), (1, 1), (0, 0)))
        for dy, dx in ((0, 1), (2, 1), (1, 0), (1, 2)):
            n += pw[dy:dy+w.shape[0], dx:dx+w.shape[1]]; c += pc[dy:dy+w.shape[0], dx:dx+w.shape[1]]
        new = ~have & (n > 0)
        if not new.any(): break
        rgb[new] = c[new]/n[new][:, None]; have |= new
    return rgb

# ---------- places on the atlas

def covered(mesh_list, size):
    m = np.zeros(size*size, bool)
    for P, U, N in mesh_list:
        tri = U*size
        for k, at, w, _ in raster(tri, np.ones((len(tri), 3)), size, size): m[at] = True
        for i in range(3):   # edges, for slivers thinner than a pixel
            a, b = tri[:, i], tri[:, (i+1) % 3]
            for f in np.linspace(0, 1, 400):
                q = np.clip((a+(b-a)*f).astype(int), 0, size-1); m[q[:, 1]*size+q[:, 0]] = True
    return m.reshape(size, size)

def wider(m, r):
    for axis in (0, 1):
        out = m.copy()
        for d in range(1, r+1):
            for s in (d, -d):
                q = np.roll(m, s, axis); idx = [slice(None)]*2; idx[axis] = slice(0, s) if s > 0 else slice(s, None); q[tuple(idx)] = False; out |= q
        m = out
    return m

def pack(taken, sizes):
    """sizes: name -> (w, h). Returns name -> (x, y) or None when they do not all fit."""
    taken = taken.copy(); n = taken.shape[0]; out = {}
    for name, (w, h) in sorted(sizes.items(), key=lambda q: -q[1][0]*q[1][1]):
        bw, bh = w+2*PAD, h+2*PAD
        s = np.zeros((n+1, n+1), np.int64); s[1:, 1:] = taken.cumsum(0).cumsum(1)
        if bw > n or bh > n: return None
        free = (s[bh:, bw:]-s[:-bh, bw:]-s[bh:, :-bw]+s[:-bh, :-bw]) == 0
        ys, xs = np.nonzero(free[::2, ::2])
        if not len(ys): return None
        x, y = int(xs[0])*2, int(ys[0])*2; taken[y:y+bh, x:x+bw] = True; out[name] = (x+PAD, y+PAD)
    return out

# ---------- measuring

def measure(mesh, chain, rect, W, H, screen):
    rows = []
    for i in range(4):
        az = i*TAU/4; a, am = view_mesh(mesh, chain, az, screen); b, bm = view_card(chain, rect, W, H, az, screen)
        both = am & bm
        rows.append((100*both.sum()/max((am | bm).sum(), 1), np.abs(a[am].mean(0)-b[bm].mean(0)).mean()*255, np.abs(a[both]-b[both]).mean()*255, bm.sum()/max(am.sum(), 1), a[am].mean(0), b[bm].mean(0)))
    out = [float(np.mean([r[i] for r in rows])) for i in range(4)]
    return out, np.mean([r[4] for r in rows], 0), np.mean([r[5] for r in rows], 0)

# ---------- one set

def make(folder, dry, sheet):
    name = FOLDERS[folder]; base = ROOT/'assets'/folder
    A = read(base/f'{name}.webp'); size = A.shape[0]; far = json.loads((base/'Far.json').read_text()); M = meshes(base/f'{name}.glb')
    old_chain = mips(A); used = wider(covered(M.values(), size), PAD)
    kinds = [k for k in TREES if k in far]
    px = lambda r: [round(v*size) for v in r[:4]]
    keep = used.copy()
    for k, r in far.items():
        if k not in kinds: x0, y0, x1, y1 = px(r); keep[y0:y1, x0:x1] = True
    # a place may be taken over when nothing is painted there, or it is an old whole picture that no mesh and no other entry reads
    spare = (A[..., 3] < .02)
    for k in kinds: x0, y0, x1, y1 = px(far[k]); spare[y0:y1, x0:x1] = True
    spare |= side_pictures(A, keep)
    spare &= ~keep
    box = {}
    for k in kinds:
        P = M[k+'_Mid'][0]; H = float(P[..., 2].max()); box[k] = (P, H)
    screens, chosen, before = {}, {}, {}
    for k in kinds:
        P, H = box[k]; mesh = M[k+'_Mid']
        W0 = 2*float(np.hypot(P[..., 0], P[..., 1]).max()); screens[k] = Screen(W0, H)
        before[k] = measure(mesh, old_chain, far[k][:4], far[k][4], far[k][5], screens[k])
        real = [view_mesh(mesh, old_chain, i*TAU/4, screens[k])[1] for i in range(4)]
        # which side agrees best with all four
        best = None
        for j in range(16):
            az = j*TAU/16; W = 2*float(np.abs(P @ camera(az)[1]).max()); wide, high = round(W*15), round(H*15)
            rgb, cov = paint(mesh, old_chain, az, W, H, wide, high)
            score, gain = fit(cov, W, H, screens[k], real)
            if best is None or score > best[0]: best = (score, az, W, gain)
        score, az, W, gain = best; best = (score, az, W, gain, 0.0); wide, high = round(W*15), round(H*15)
        for mix in (.65,):   # all the way to the middle of four sides gives a smooth ball, nothing like the tree
            score, gain = fit(blend(mesh, old_chain, az, W, H, wide, high, mix)[1], W, H, screens[k], real)
            if score > best[0]+.015: best = (score, az, W, gain, mix)   # only for a clear gain: one real side reads best
        chosen[k] = best; print('SIDE', k, 'turn', round(math.degrees(az)), 'width', round(W, 2), 'alpha gain', best[3], 'mix', best[4])
    dense = DENSE
    while True:
        sizes = {k: (round(chosen[k][2]*dense), round(box[k][1]*dense)) for k in kinds}
        place = pack(~spare, sizes)
        if place: break
        dense *= .94
    print('DENSITY', name, round(dense, 1), 'atlas px per metre')
    B = A.copy()
    for k in kinds:   # the old drawings go, where nothing else reads them
        x0, y0, x1, y1 = px(far[k]); m = ~keep[y0:y1, x0:x1]; B[y0:y1, x0:x1][m] = (.3, .3, .3, 0)
    pics = {}
    for k in kinds:
        score, az, W, gain, mix = chosen[k]; H = box[k][1]; wide, high = sizes[k]; x, y = place[k]
        rgb, cov = blend(M[k+'_Mid'], old_chain, az, W, H, wide, high, mix)
        rgb = grow(np.pad(rgb, ((PAD, PAD), (PAD, PAD), (0, 0))), np.pad(cov > 0, PAD))
        soft = sum(np.roll(rgb, (dy, dx), (0, 1)) for dy in range(-2, 3) for dx in range(-2, 3))/25
        rgb = np.clip(rgb+(rgb-soft)*.6, 0, 1)   # the small mip levels soften the leaves
        alpha = np.pad(np.clip(cov*gain, 0, 1), PAD)
        pics[k] = (rgb, alpha, x, y)
        far[k] = [round(x/size, 5), round(y/size, 5), round((x+wide)/size, 5), round((y+high)/size, 5), round(W, 5), round(H, 5)]
    fix = {k: np.ones(3) for k in kinds}
    for _ in range(3):   # bring the mean colour as seen at 60 m onto the model's
        for k, (rgb, alpha, x, y) in pics.items():
            h, w = alpha.shape; B[y-PAD:y-PAD+h, x-PAD:x-PAD+w] = np.dstack([np.clip(rgb*fix[k], 0, 1), alpha])
        chain = mips(B)
        for k in kinds:
            (_, _, _, _), a, b = measure(M[k+'_Mid'], chain, far[k][:4], far[k][4], far[k][5], screens[k]); fix[k] *= np.clip(a/np.maximum(b, 1e-3), .8, 1.25)
    for k, (rgb, alpha, x, y) in pics.items():
        h, w = alpha.shape; B[y-PAD:y-PAD+h, x-PAD:x-PAD+w] = np.dstack([np.clip(rgb*fix[k], 0, 1), alpha])
    changed = np.abs(B-A).max(2) > .5/255
    print('TOUCHED', name, 'pixels', int(changed.sum()), 'of them read by a mesh or another entry', int((changed & keep).sum()))
    assert not (changed & keep).any()
    B[..., 3] = np.maximum(B[..., 3], 1/255)   # a fully clear pixel would lose its paint in the WebP, and the edge turns dark
    B = np.round(B*255)/255
    out = (ROOT/'tmp/fartree'/f'{name}.webp') if dry else base/f'{name}.webp'
    was = (base/f'{name}.webp').stat().st_size
    write(out, B)
    back = read(out); d = np.abs(back-B).max(2); bad = d > 2/255
    if bad.any(): j, i = np.argwhere(bad)[0]; print('BAD', int(bad.sum()), 'first', (int(i), int(j)), 'wanted', (B[j, i]*255).round(), 'got', (back[j, i]*255).round(), 'with alpha', int((bad & (B[..., 3] > 0)).sum()))
    print('SAVED', name, 'bytes', was, '->', out.stat().st_size, 'largest read-back error', round(float(np.abs(back-B).max())*255, 2), 'where read', round(float(np.abs(back-B)[used].max())*255, 2))
    chain = mips(back)
    for k in kinds:
        after, _, _ = measure(M[k+'_Mid'], chain, far[k][:4], far[k][4], far[k][5], screens[k]); b = before[k][0]
        print(f'RESULT {k:11s} overlap {b[0]:5.1f} -> {after[0]:5.1f} %   mean colour {b[1]:5.1f} -> {after[1]:5.1f}   pixel colour {b[2]:5.1f} -> {after[2]:5.1f}   area {b[3]:.2f} -> {after[3]:.2f}')
        if sheet is not None:
            s = screens[k]; row = []
            for az in (0, TAU/4):
                a, am = view_mesh(M[k+'_Mid'], old_chain, az, s)
                o = json_old[folder][k]; before_card = view_card(old_chain, o[:4], o[4], o[5], az, s); after_card = view_card(chain, far[k][:4], far[k][4], far[k][5], az, s)
                for c, m in (before_card, after_card, (a, am)):
                    t = np.tile(np.array([.66, .79, .90]), (s.h, s.w, 1)); t[m] = c[m]; row.append(t)
            sheet.append(row)
    if not dry:
        (base/'Far.json').write_text(json.dumps(far))

def side_pictures(A, keep):
    """Painted places nothing reads: side views of the trees, left over from the sheets."""
    solid = A[..., 3] > .02; free = solid & ~keep
    small = free[::4, ::4].copy(); seen = np.zeros_like(small); out = np.zeros_like(solid)
    n = small.shape[0]
    for y, x in zip(*np.nonzero(small)):
        if seen[y, x]: continue
        stack = [(y, x)]; seen[y, x] = True; blob = []
        while stack:
            j, i = stack.pop(); blob.append((j, i))
            for q, r in ((j+1, i), (j-1, i), (j, i+1), (j, i-1)):
                if 0 <= q < n and 0 <= r < n and small[q, r] and not seen[q, r]: seen[q, r] = True; stack.append((q, r))
        if len(blob) > 200:
            for j, i in blob: out[j*4:j*4+4, i*4:i*4+4] = True
    return wider(out, 6) & ~keep

def fit(cov, W, H, screen, real):
    """How well this outline would agree, and how strong the cover must be to stay as dense in the small mip levels."""
    pad = 8; h, w = cov.shape; n = 256
    while n < max(h, w)+2*pad: n *= 2
    best = None
    for gain in (.6, .8, 1.0, 1.25, 1.6, 2.0, 2.6, 3.4):
        a = np.zeros((n, n)); a[pad:pad+h, pad:pad+w] = np.clip(cov*gain, 0, 1)
        chain = [a[..., None]]
        while chain[-1].shape[0] > 1: chain.append(half(chain[-1]))
        gx, gy = np.meshgrid(np.arange(screen.w)+.5, np.arange(screen.h)+.5)
        s = (gx-screen.cx)*DIST/FOCAL/W+.5; t = 1-(EYE-(gy-screen.cy)*DIST/FOCAL)/H; inside = (s >= 0) & (s <= 1) & (t >= 0) & (t <= 1)
        uv = np.stack([(pad+s[inside]*w)/n, (pad+t[inside]*h)/n], 1)
        m = np.zeros(inside.shape, bool); m[inside] = sample(chain, uv, math.log2(max(h/2/(H*FOCAL/DIST), 1)))[:, 0] >= .4
        iou = np.mean([(m & r).sum()/max((m | r).sum(), 1) for r in real]); area = np.mean([m.sum()/max(r.sum(), 1) for r in real])
        score = iou-.25*abs(area-1)
        if best is None or score > best[0]: best = (score, gain)
    return best

def write_sheet(path, rows):
    wide = max(sum(c.shape[1]*3+6 for c in r)+18 for r in rows)
    out = []
    for r in rows:
        h = max(c.shape[0] for c in r)*3; line = np.ones((h+10, wide, 3)); x = 0
        for i, c in enumerate(r):
            c = c.repeat(3, 0).repeat(3, 1); line[:c.shape[0], x:x+c.shape[1]] = c; x += c.shape[1]+6+(18 if i == 2 else 0)
        out.append(line)
    img = np.vstack(out); write(path, np.dstack([img, np.ones(img.shape[:2])]).astype(np.float32), 'PNG')

args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else list(FOLDERS)
sheet_path = args[args.index('--check')+1] if '--check' in args else None
folders = [a for a in args if a in FOLDERS] or list(FOLDERS)
json_old = {f: json.loads((ROOT/'assets'/f/'Far.json').read_text()) for f in folders}
rows = [] if sheet_path else None
for f in folders: make(f, '--dry' in args, rows)
if sheet_path: write_sheet(ROOT/sheet_path, rows)
