"""Very light far copies of every building, packed into one 2048 atlas (FarHouses).
blender -b --factory-startup --python-exit-code 1 -P scripts/models/far_houses.py
One short line per building: (name, size, kind, detail, opts).
kind: flat, gable, hip, round, stepped, dome, open."""
import sys, math
from pathlib import Path
import numpy as np
from mathutils import Vector as V
sys.path.insert(0, str(Path.cwd()/'scripts/models'))
from kit import Atlas, Mesh, material, pivot, save, start, picture
from hull import two_views
import containers

# Old City buildings from scripts/models/houses.py: (s, front, side, cx, ground, wall, plain)
OLD = dict(
    shop_house=(.0088, (108, 44, 722, 980), (818, 44, 1422, 980), 415, 978, 928, (950, 540, 1190, 840)),
    sweet_shop=(.0092, (52, 292, 822, 760), (884, 292, 1484, 760), 436, 757, 1022, (1060, 360, 1300, 600)),
    garage=(.0105, (18, 262, 840, 802), (876, 262, 1516, 802), 430, 799, 942, (1180, 420, 1300, 500)),
    apartment=(.0145, (112, 14, 730, 1000), (872, 14, 1424, 1000), 419, 998, 950, (1150, 360, 1230, 510)),
    haveli=(.0125, (76, 30, 820, 990), (894, 30, 1460, 990), 447, 988, 985, (1010, 440, 1140, 620)),
    chai_tapri=(.0042, (146, 210, 800, 814), (984, 210, 1380, 814), 474, 810, 1023, (1090, 660, 1280, 700)),
)

# (name, height_or_len, kind, detail, opts)
SPECS = [
    # Old City (6) - height ignored when in OLD (uses houses.py scale)
    ('shop_house',    0,    'flat',    0.75, {}),
    ('sweet_shop',    0,    'flat',    0.65, {}),
    ('garage',        0,    'gable',   0.65, dict(eave=.25, shed=True)),
    ('apartment',     0,    'flat',    0.90, {}),
    ('haveli',        0,    'flat',    0.90, {}),
    ('chai_tapri',    0,    'open',    0.55, dict(sub='stall')),
    # Island towers & landmarks (13)
    ('tower_glass',   66,   'flat',    1.20, {}),
    ('tower_round',   54,   'round',   1.15, dict(sub='chamfer')),
    ('tower_flats',   39,   'flat',    1.10, {}),
    ('chimney',       44,   'round',   0.90, dict(segs=8)),
    ('control_tower', 30,   'stepped', 1.00, dict(sub='tower')),
    ('step_tower',    27,   'stepped', 1.00, dict(tiers=4)),
    ('lighthouse',    25,   'round',   1.00, dict(segs=6)),
    ('dome_hall',     20,   'dome',    1.10, dict(body=.49, wall=783)),
    ('red_temple',    32,   'stepped', 1.10, dict(tiers=6, wall=1191)),
    ('round_dome',    16,   'round',    .90, dict(sub='hemisphere', wall=1152)),
    ('mahal',         24,   'dome',    1.25, dict(body=.72)),
    ('fort_gate',     24,   'open',    1.10, dict(sub='gate', wall=984, arch=(.28, .72, .72))),
    ('city_gate',     24,   'open',    1.10, dict(sub='gate', arch=(.33, .67, .69))),
    ('dam',           22,   'stepped', 1.00, dict(sub='dam')),
    ('fort_tower',    17,   'round',   0.95, dict(segs=8)),
    ('stadium',       17,   'open',    1.05, dict(sub='stadium')),
    # Island medium buildings (8)
    ('office',        17,   'flat',    0.90, {}),
    ('terminal',      14.5, 'flat',    0.95, dict(wall=1080)),
    ('hangar',        13,   'open',    0.90, dict(sub='hangar')),
    ('mall',          13,   'flat',    0.90, {}),
    ('city_shops',    11,   'flat',    0.85, {}),
    ('factory',       11,   'gable',   0.85, dict(eave=.28)),
    ('storage_tank',  11,   'round',   0.80, dict(segs=10)),
    ('warehouse',     9,    'flat',    0.80, {}),
    # Island small houses & huts (10)
    ('beach_house',   8.6,  'hip',     0.75, dict(eave=.22)),
    ('watch_hut',     8.5,  'open',    0.65, dict(sub='stilt', roof='hip', leg=.47, eave=.20)),
    ('hill_lodge',    8.2,  'gable',   0.75, dict(eave=.24)),
    ('blue_shed',     7.5,  'open',    0.65, dict(sub='shed', roof=.16)),
    ('lake_house',    7.4,  'open',    0.70, dict(sub='stilt', wall=1170, roof='gable', leg=.30, eave=.26)),
    ('farm_barn',     6.4,  'gable',   0.70, dict(eave=.30)),
    ('hideout',       6,    'hip',     0.70, dict(eave=.42, top=.55)),
    ('beach_cafe',    5.6,  'hip',     0.65, dict(eave=.40)),
    ('village_house', 5.2,  'gable',   0.65, dict(eave=.36)),
    ('village_hut',   4.6,  'hip',     0.60, dict(eave=.46, top=.45)),
    # Five without near models yet (sizes given in metres)
    ('port_crane',    30,   'open',    1.00, dict(sub='crane')),
    ('cargo_ship',    80,   'open',    1.10, dict(sub='ship', by='len')),
    ('airliner',      36,   'open',    0.90, dict(sub='airliner', by='len')),
    ('small_plane',   9,    'open',    0.65, dict(sub='plane', by='len')),
    # Old City, white city, airport, fort
    ('tile_house_a',  8,    'gable',   0.65, dict(eave=.24)),
    ('tile_house_b',  9,    'gable',   0.70, dict(eave=.22)),
    ('tile_house_low', 5,   'gable',   0.55, dict(eave=.37)),
    ('keeper_house',  5,    'gable',   0.50, dict(eave=.34)),
    ('plant_tower',   32,   'flat',    0.60, {}),
    ('tower_spire',   95,   'flat',    1.20, {}),
    ('tower_slant',   68,   'flat',    1.10, {}),
    ('tower_fins',    55,   'flat',    1.10, {}),
    ('tower_slab',    48,   'flat',    1.00, {}),
    ('office_wing',   30,   'flat',    0.90, {}),
    ('office_small',  15,   'flat',    0.75, {}),
    ('civic_hall',    11,   'flat',    0.80, {}),
    ('air_service',   8,    'flat',    0.55, {}),
    ('air_cargo',     11,   'gable',   0.70, dict(eave=.36)),
    ('fort_ruin',     9,    'flat',    0.50, {}),
    ('temple_tower',  34,   'stepped', 1.00, dict(tiers=5)),
    ('tile_house_c',  12,   'gable',   0.70, dict(eave=.3)),
    ('city_wall',     8,    'flat',    0.40, {}),
    ('city_wall_tower', 11, 'flat',    0.45, {}),
    ('plant_block',   28,   'flat',    0.90, {}),
    ('grey_hall',     10,   'gable',   0.70, dict(eave=.25)),
    ('metro_station', 12,   'open',    0.90, dict(sub='metro')),
    ('containers',     5,   'flat',    0.45, {}),
]

def calm_patch(rgb, mask, box, size_frac=.16):
    """Find a solid, low-variation rectangular patch inside box."""
    l, t, r, b = box; lum = rgb.mean(2); q = max(18, int(min(r-l, b-t)*size_frac)); best = None
    for y in range(t+4, max(t+5, b-q-4), max(4, q//4)):
        for x in range(l+4, max(l+5, r-q-4), max(4, q//4)):
            if mask[y:y+q, x:x+q].all():
                v = lum[y:y+q, x:x+q]; c = v.std()+max(0, .38-v.mean())
                if best is None or c < best[0]: best = (c, x, y)
    if best: _, x, y = best; return (x, y, x+q, y+q)
    ys, xs = np.nonzero(mask[t:b, l:r])
    if len(ys): cy, cx = int(np.median(ys))+t, int(np.median(xs))+l; return (cx-4, cy-4, cx+4, cy+4)
    return ((l+r)//2-4, (t+b)//2-4, (l+r)//2+4, (t+b)//2+4)

def measure(name, H, opts):
    """Return picture info dict: s, f, s_, cx, g, w, x0, x1, d0, d1, plain, top, fx, sx, mask."""
    pic = f'buildings/{name}.webp'
    if name in OLD:
        s, f, s_, cx, g, w, plain = OLD[name]
        rgb = picture(pic); bg = np.median(np.concatenate([rgb[0], rgb[-1], rgb[:, 0], rgb[:, -1]]), 0)
        m = np.abs(rgb-bg).max(2) > .055
        ex = lambda b: np.array([(lambda r: (r[0]+b[0], r[-1]+b[0]+1) if len(r) else (np.nan, np.nan))(np.flatnonzero(m[y, b[0]:b[2]])) for y in range(m.shape[0])], float)
        fx, sx = ex(f), ex(s_); x0, x1 = np.nanmedian(fx, 0); d0, d1 = float(np.nanmedian(sx[:, 0]))-w, float(np.nanmedian(sx[:, 1]))-w
        return dict(pic=pic, s=s, f=f, s_=s_, cx=cx, g=g, w=w, x0=x0, x1=x1, d0=d0, d1=d1, plain=plain, top=min(f[1], s_[1]), fx=fx, sx=sx, mask=m, rgb=rgb)
    rgb, m, (f, s_) = two_views(pic)
    f = (int(f[0]), int(f[1]), int(f[2]), int(f[3]))
    s_ = (int(s_[0]), int(s_[1]), int(s_[2]), int(s_[3]))
    top, g = min(f[1], s_[1]), max(f[3], s_[3])
    s = H/(s_[2]-s_[0]) if opts.get('by') == 'len' else H/(g-top)
    ex = lambda b: np.array([(lambda r: (r[0]+b[0], r[-1]+b[0]+1) if len(r) else (np.nan, np.nan))(np.flatnonzero(m[y, b[0]:b[2]])) for y in range(m.shape[0])], float)
    fx, sx = ex(f), ex(s_)
    w = opts.get('wall', float(np.nanmedian(sx[:, 0])))
    x0, x1 = float(np.nanmedian(fx[:, 0])), float(np.nanmedian(fx[:, 1]))
    d0, d1 = float(np.nanmedian(sx[:, 0]))-w, float(np.nanmedian(sx[:, 1]))-w
    plain = calm_patch(rgb, m, s_)
    return dict(pic=pic, s=s, f=f, s_=s_, cx=(x0+x1)/2, g=g, w=w, x0=x0, x1=x1, d0=d0, d1=d1, plain=plain, top=top, fx=fx, sx=sx, mask=m, rgb=rgb)

def span_at(arr, y0, y1, fallback):
    s = arr[max(0, int(y0)):max(1, int(y1))]
    if not len(s) or np.isnan(s).all(): return fallback
    return float(np.nanmedian(s[:, 0])), float(np.nanmedian(s[:, 1]))

def roof_dot(info):
    m = info['mask']; f = info['f']; y = int(f[1]+(f[3]-f[1])*.10)
    for dy in range(0, max(10, (f[3]-f[1])//4), 3):
        yy = min(m.shape[0]-1, y+dy); row = np.flatnonzero(m[yy, f[0]:f[2]])
        if len(row): return (f[0]+int(np.median(row)), yy)
    l, t, r, b = info['plain']; return ((l+r)//2, (t+b)//2)

def dot_at(info, fx, fy, crop='f'):
    """Pick a guaranteed-solid pixel near fractional position (fx, fy) inside the front ('f') or side ('s') box."""
    b = info['f'] if crop == 'f' else info['s_']
    m = info['mask']; l, t, r, bo = b
    px = min(max(int(l+(r-l)*fx), l), r-1); py = min(max(int(t+(bo-t)*fy), t), bo-1)
    if m[py, px]: return (px, py)
    ys, xs = np.nonzero(m[t:bo, l:r])
    if len(ys):
        d = (ys+t-py)**2+(xs+l-px)**2; i = int(np.argmin(d))
        return (int(xs[i])+l, int(ys[i])+t)
    return (px, py)

def make_painter(A, name, info):
    fn, sn = f'{name}_f', f'{name}_s'
    s, cx, g, w = info['s'], info['cx'], info['g'], info['w']
    l, t, r, b = info['plain']
    rx0, rx1, dspan = info['x0'], info['x1'], max(info['d1']-info['d0'], 1)
    rdot = roof_dot(info)
    def front(pts, n=None):
        return [A.uv(fn, cx+p.x/s, g-p.z/s) for p in pts]
    def side(pts, n=None):
        return [A.uv(sn, w+p.y/s, g-p.z/s) for p in pts]
    def back(pts, n=None):
        return [A.uv(sn, w+info['d0']+2+(cx+p.x/s-rx0)/max(rx1-rx0, 1)*(dspan-4), g-p.z/s) for p in pts]
    def dot(px, py, crop=fn):
        return lambda pts, n=None: [A.uv(crop, px, py)]*len(pts)
    def fdot(fx, fy, crop='f'):
        px, py = dot_at(info, fx, fy, crop); return dot(px, py, fn if crop == 'f' else sn)
    def paint(top=None, under=None, sides=None, face=None):
        tp = top or dot(*rdot)
        un = under or dot((l+r)//2, (t+b)//2, sn)
        sd = sides or side
        fc = face or front
        return lambda pts, n: fc(pts) if n.y < -.25 else back(pts) if n.y > .7 else sd(pts) if abs(n.x) > .7 else un(pts) if n.z < -.3 else tp(pts)
    return dict(front=front, side=side, back=back, dot=dot, fdot=fdot, paint=paint, rdot=dot(*rdot), plain_dot=dot((l+r)//2, (t+b)//2, sn))

def at(info, px, py, d): return V(((px-info['cx'])*info['s'], d*info['s'], (info['g']-py)*info['s']))

def box(m, info, x0, x1, y0, y1, d0, d1, p, bot=True, top=True):
    a = [at(info, x0, y1, d0), at(info, x1, y1, d0), at(info, x1, y1, d1), at(info, x0, y1, d1)]
    b = [at(info, x0, y0, d0), at(info, x1, y0, d0), at(info, x1, y0, d1), at(info, x0, y0, d1)]
    for i in range(4): j = (i+1)%4; m.face([a[i], a[j], b[j], b[i]], p, True)
    if top: m.face(b, p, True)
    m.face(a[::-1], p, True)

def leg(m, info, px, pd, hw, y0, y1, p):
    """Lightweight 3-sided vertical post with caps (8 tris)."""
    r = hw*1.15
    a = [at(info, px+math.cos(q)*r, y1, pd+math.sin(q)*r) for q in (0, 2*math.pi/3, 4*math.pi/3)]
    b = [at(info, px+math.cos(q)*r, y0, pd+math.sin(q)*r) for q in (0, 2*math.pi/3, 4*math.pi/3)]
    for i in range(3): j = (i+1)%3; m.face([a[i], a[j], b[j], b[i]], p, True)
    m.face(a[::-1], p, True); m.face(b, p, True)

def roof_gable(m, info, x0, x1, y0, ye, d0, d1, p, rp):
    dm = (d0+d1)/2
    fl, fr, bl, br = at(info, x0, ye, d0), at(info, x1, ye, d0), at(info, x1, ye, d1), at(info, x0, ye, d1)
    rl, rr = at(info, x0, y0, dm), at(info, x1, y0, dm)
    m.face([fl, fr, rr, rl], rp, True)
    m.face([bl, br, rl, rr], rp, True)
    m.face([br, fl, rl], p, True)
    m.face([fr, bl, rr], p, True)
    m.face([br, bl, fr, fl], p, True)

def roof_hip(m, info, x0, x1, y0, ye, d0, d1, rp, under, top_frac=.5):
    dm = (d0+d1)/2; w = x1-x0; inset = w*(1-top_frac)/2
    a = [at(info, x0, ye, d0), at(info, x1, ye, d0), at(info, x1, ye, d1), at(info, x0, ye, d1)]
    t = [at(info, x0+inset, y0, dm-w*.02), at(info, x1-inset, y0, dm-w*.02), at(info, x1-inset, y0, dm+w*.02), at(info, x0+inset, y0, dm+w*.02)]
    for i in range(4): j = (i+1)%4; m.face([a[i], a[j], t[j], t[i]], rp, True)
    m.face(t, rp, True)
    m.face(a[::-1], under, True)

def frustum(m, info, cx, dm, rows, segs, P, bot=True, paint=None, top=None):
    """rows: list of (py, radius_px) from bottom to top."""
    rings = [[at(info, cx+math.cos(a)*r, y, dm+math.sin(a)*r) for a in (2*math.pi*(i+.5)/segs-math.pi/2 for i in range(segs))] for y, r in rows]
    for a, b in zip(rings, rings[1:]):
        for i in range(segs):
            j = (i+1)%segs
            fp = paint or (P['front'] if abs(a[i].y+a[j].y) >= abs(a[i].x+a[j].x) else P['side'])
            m.face([a[i], a[j], b[j], b[i]], fp, True)
    m.face(rings[-1], top or P['rdot'], True)
    if bot: m.face(rings[0][::-1], P['plain_dot'], True)

def build_one(name, H, kind, opts, info, A):
    if name == 'containers':
        m = Mesh(containers.project(A))
        m.box((-3, 0, 0), (3, 5, 5))
        return m
    P = make_painter(A, name, info); p = P['paint'](); rp = P['paint'](top=P['rdot']); m = Mesh(None); m.edge = 0
    x0, x1, d0, d1 = info['x0'], info['x1'], info['d0'], info['d1']
    y0, g, cx, dm = info['top'], info['g'], info['cx'], (d0+d1)/2
    h = g-y0; sub = opts.get('sub')

    if sub == 'hemisphere':
        radius = 11/info['s']
        profile = [(0, 1), (.16, 1), (.17, .88), (.48, .83), (.75, .66), (.94, .35), (1, .09)]
        rows = [(g-rise*h, radius*scale) for rise, scale in profile]
        frustum(m, info, cx, 0, rows, 10, P, bot=False, paint=P['fdot'](.52, .53, 'f'))
    elif kind == 'flat':
        box(m, info, x0, x1, y0, g, d0, d1, p, bot=True)

    elif kind == 'gable':
        ye = y0+h*opts.get('eave', .28)
        fx0, fx1 = span_at(info['fx'], ye, g, (x0, x1))
        sd0, sd1 = span_at(info['sx'], ye, g, (d0+info['w'], d1+info['w']))
        sd0 -= info['w']; sd1 -= info['w']
        box(m, info, fx0, fx1, ye, g, sd0, sd1, p, bot=True)
        rx0, rx1 = min(fx0, info['f'][0]+4), max(fx1, info['f'][2]-4)
        rd0, rd1 = min(sd0, info['s_'][0]-info['w']+4), max(sd1, info['s_'][2]-info['w']-4)
        rcol = P['fdot'](.5, .10, 'f') if name == 'garage' else P['rdot']
        if opts.get('shed'):
            a = [at(info, rx0, ye, rd0), at(info, rx1, ye, rd0), at(info, rx1, ye, rd1), at(info, rx0, ye, rd1)]
            b = [at(info, rx0, y0, rd0), at(info, rx1, y0, rd0), at(info, rx1, ye-h*.08, rd1), at(info, rx0, ye-h*.08, rd1)]
            for i in range(4): j = (i+1)%4; m.face([a[i], a[j], b[j], b[i]], rcol, True)
            m.face(b, rcol, True); m.face(a[::-1], P['plain_dot'], True)
        else:
            roof_gable(m, info, rx0, rx1, y0, ye, rd0, rd1, p, rcol)

    elif kind == 'hip':
        ye = y0+h*opts.get('eave', .32)
        fx0, fx1 = span_at(info['fx'], ye, g, (x0, x1))
        sd0, sd1 = span_at(info['sx'], ye, g, (d0+info['w'], d1+info['w']))
        sd0 -= info['w']; sd1 -= info['w']
        box(m, info, fx0, fx1, ye, g, sd0, sd1, p, bot=True)
        rx0, rx1 = info['f'][0]+4, info['f'][2]-4
        rd0, rd1 = info['s_'][0]-info['w']+4, info['s_'][2]-info['w']-4
        rcol = P['fdot'](.5, .28, 'f') if name == 'village_hut' else P['rdot']
        roof_hip(m, info, rx0, rx1, y0, ye, rd0, rd1, rcol, P['plain_dot'], opts.get('top', .55))

    elif kind == 'round':
        if sub == 'chamfer':
            q = (x1-x0)*.16
            o = [(x0+q, d0), (x1-q, d0), (x1, d0+q), (x1, d1-q), (x1-q, d1), (x0+q, d1), (x0, d1-q), (x0, d0+q)]
            a = [at(info, x, g, d) for x, d in o]; b = [at(info, x, y0, d) for x, d in o]
            for i in range(8): j = (i+1)%8; m.face([a[i], a[j], b[j], b[i]], p, True)
            m.face(b, P['rdot'], True); m.face(a[::-1], P['plain_dot'], True)
        elif name == 'lighthouse':
            yb = g-h*.07; yg = y0+h*.22; yl = y0+h*.10
            r0 = (span_at(info['fx'], yb-20, yb, (x0, x1))[1]-span_at(info['fx'], yb-20, yb, (x0, x1))[0])/2
            r1 = r0*.66
            frustum(m, info, cx, dm, [(g, r0*1.04), (yg, r1)], 6, P, bot=True, paint=P['front'], top=P['plain_dot'])
            frustum(m, info, cx, dm, [(yg, r1*1.04), (yl, r1*.74), (y0+h*.04, r1*.62), (y0, r1*.12)], 6, P, bot=True, paint=P['fdot'](.5, .08, 'f'), top=P['fdot'](.5, .08, 'f'))
        elif name == 'chimney':
            yb = g-h*.18
            bx0, bx1 = span_at(info['fx'], yb, g, (x0, x1))
            box(m, info, bx0, bx1, yb, g, dm-(bx1-bx0)/2, dm+(bx1-bx0)/2, p, bot=True)
            r0 = (span_at(info['fx'], yb-60, yb, (x0, x1))[1]-span_at(info['fx'], yb-60, yb, (x0, x1))[0])/2
            r1 = (span_at(info['fx'], y0+10, y0+70, (x0, x1))[1]-span_at(info['fx'], y0+10, y0+70, (x0, x1))[0])/2
            frustum(m, info, cx, dm, [(yb, r0), (y0, max(r1, r0*.72))], 8, P, bot=True, paint=P['front'], top=P['fdot'](.5, .05, 'f'))
        elif name == 'fort_tower':
            yd = y0+h*.24
            r = (span_at(info['fx'], yd+20, g-20, (x0, x1))[1]-span_at(info['fx'], yd+20, g-20, (x0, x1))[0])/2
            frustum(m, info, cx, dm, [(g, r), (yd, r)], 8, P, bot=True, paint=P['front'], top=P['plain_dot'])
            frustum(m, info, cx, dm, [(yd, r*.34), (y0+h*.12, r*.34), (y0+h*.04, r*.24), (y0, r*.06)], 6, P, bot=True, paint=P['fdot'](.5, .09, 'f'), top=P['fdot'](.5, .09, 'f'))
        else:
            r = (x1-x0)/2
            frustum(m, info, cx, dm, [(g, r), (y0, r)], opts.get('segs', 10), P, bot=True, paint=P['front'], top=P['plain_dot'])

    elif kind == 'stepped':
        if sub == 'tower':
            for ya, yb in ((g-h*.14, g), (g-h*.74, g-h*.14), (y0, g-h*.74)):
                fx = span_at(info['fx'], ya, yb, (x0, x1))
                sx = span_at(info['sx'], ya, yb, (d0+info['w'], d1+info['w']))
                box(m, info, fx[0], fx[1], ya, yb, sx[0]-info['w'], sx[1]-info['w'], p, bot=False)
        elif sub == 'dam':
            crest = y0+h*.26
            dp = P['paint'](top=P['plain_dot'], sides=P['plain_dot'], under=P['plain_dot'])
            box(m, info, x0, x1, crest, g, d0, d1, dp, bot=False)
            w_ = x1-x0
            box(m, info, x0, x0+w_*.22, y0, crest, d0, d1*.65, dp, bot=False)
            box(m, info, x1-w_*.22, x1, y0, crest, d0, d1*.65, dp, bot=False)
        else:
            tiers = opts.get('tiers', 4)
            for i in range(tiers):
                ya = g-h*(i+1)/tiers; yb = g-h*i/tiers
                fx = span_at(info['fx'], ya, yb, (x0, x1))
                sx = span_at(info['sx'], ya, yb, (d0+info['w'], d1+info['w']))
                box(m, info, fx[0], fx[1], ya, yb, sx[0]-info['w'], sx[1]-info['w'], p, bot=False)

    elif kind == 'dome':
        yb = g-h*opts.get('body', .72)
        fx = span_at(info['fx'], yb, g, (x0, x1))
        sx = span_at(info['sx'], yb, g, (d0+info['w'], d1+info['w']))
        sd0, sd1 = sx[0]-info['w'], sx[1]-info['w']; ddm = (sd0+sd1)/2
        dcol = P['fdot'](.5, .14, 'f')
        box(m, info, fx[0], fx[1], yb, g, sd0, sd1, P['paint'](top=P['plain_dot']), bot=False)
        dr = (fx[1]-fx[0])*.26; dh = yb-y0
        rows = [(yb, dr*.94), (yb-dh*.46, dr), (y0+dh*.12, dr*.52), (y0, dr*.10)]
        frustum(m, info, cx, ddm, rows, 6, P, bot=False, paint=dcol)
        cr = dr*.24; ch = dh*.52
        for sx_ in (fx[0]+cr*1.4, fx[1]-cr*1.4):
            for sd_ in (sd0+cr*1.4, sd1-cr*1.4):
                b = [at(info, sx_-cr, yb, sd_-cr), at(info, sx_+cr, yb, sd_-cr), at(info, sx_+cr, yb, sd_+cr), at(info, sx_-cr, yb, sd_+cr)]
                tp = at(info, sx_, yb-ch, sd_)
                for i in range(4): j = (i+1)%4; m.face([b[i], b[j], tp], dcol, True)

    elif kind == 'open':
        if sub == 'gate':
            a0, a1, ah = opts['arch']; w_ = x1-x0; ya = g-h*(1-ah)
            gp = P['paint'](top=P['plain_dot'], under=P['plain_dot'], sides=P['plain_dot'] if name == 'fort_gate' else P['side'])
            box(m, info, x0, x0+w_*a0, ya, g, d0, d1, gp, bot=True)
            box(m, info, x0+w_*a1, x1, ya, g, d0, d1, gp, bot=True)
            box(m, info, x0, x1, y0, ya, d0, d1, gp, bot=True)
        elif sub == 'shed':
            yr = y0+h*opts.get('roof', .16); pw = (x1-x0)*.035
            sp = P['paint'](top=P['fdot'](.5, .08, 'f'), sides=P['fdot'](.5, .08, 'f'), under=P['plain_dot'])
            box(m, info, x0, x1, y0, yr, d0, d1, sp, bot=True)
            lp = P['fdot'](.2, .6, 'f')
            for px in (x0+pw, x1-pw):
                for pd in (d0+pw, d1-pw):
                    leg(m, info, px, pd, pw, yr, g, lp)
        elif sub == 'stall':
            yc = g-h*.38; yr = y0+h*.22; pw = (x1-x0)*.035
            box(m, info, x0+pw, x1-pw, yc, g, d0+pw, d1-pw, p, bot=False)
            roof_hip(m, info, x0, x1, y0, yr, d0, d1, P['fdot'](.5, .12, 'f'), P['plain_dot'], .75)
            lp = P['fdot'](.1, .6, 'f')
            for px in (x0+pw, x1-pw):
                for pd in (d0+pw, d1-pw):
                    leg(m, info, px, pd, pw, yr, yc, lp)
        elif sub == 'stilt':
            yf = g-h*opts['leg']; ye = y0+h*opts['eave']; pw = (x1-x0)*.035
            fx = span_at(info['fx'], ye, yf, (x0, x1))
            sx = span_at(info['sx'], ye, yf, (d0+info['w'], d1+info['w']))
            sd0, sd1 = sx[0]-info['w'], sx[1]-info['w']
            bp = P['paint'](top=P['plain_dot'], under=P['plain_dot'])
            box(m, info, fx[0], fx[1], ye, yf, sd0, sd1, bp, bot=True)
            lp = P['fdot'](.25, .75, 's')
            for px in (fx[0]+pw, fx[1]-pw):
                for pd in (sd0+pw, sd1-pw):
                    leg(m, info, px, pd, pw, yf, g, lp)
            rx0, rx1 = info['f'][0]+4, info['f'][2]-4
            rd0, rd1 = info['s_'][0]-info['w']+4, info['s_'][2]-info['w']-4
            rcol = P['fdot'](.5, .12, 'f')
            if opts['roof'] == 'gable': roof_gable(m, info, rx0, rx1, y0, ye, rd0, rd1, bp, rcol)
            else: roof_hip(m, info, rx0, rx1, y0, ye, rd0, rd1, rcol, P['plain_dot'], .55)
        elif sub == 'hangar':
            w_ = x1-x0; ye = y0+h*.30; wt = w_*.12; bt = (d1-d0)*.08
            hp = P['paint'](top=P['plain_dot'], under=P['plain_dot'])
            box(m, info, x0, x0+wt, ye, g, d0, d1, hp, bot=False)
            box(m, info, x1-wt, x1, ye, g, d0, d1, hp, bot=False)
            box(m, info, x0+wt, x1-wt, ye, g, d1-bt, d1, hp, bot=False)
            roof_gable(m, info, x0, x1, y0, ye, d0, d1, hp, P['fdot'](.5, .08, 'f'))
        elif sub == 'stadium':
            yr = y0+h*.09; yb = y0+h*.25; d_back = d0+(d1-d0)*.14
            wp = lambda pts, n: P['front'](pts) if n.y < -.25 else P['plain_dot'](pts)
            seats = P['fdot'](.35, .58, 's')
            roofc = P['fdot'](.5, .04, 'f')
            box(m, info, x0, x1, yb, g, d0, d_back, wp, bot=True)
            a = [at(info, x0, g, d_back), at(info, x1, g, d_back), at(info, x1, g, d1), at(info, x0, g, d1)]
            b = [at(info, x0, yb+h*.08, d_back), at(info, x1, yb+h*.08, d_back), at(info, x1, g-h*.08, d1), at(info, x0, g-h*.08, d1)]
            for i in range(4): j = (i+1)%4; m.face([a[i], a[j], b[j], b[i]], P['plain_dot'], True)
            m.face(b, seats, True); m.face(a[::-1], P['plain_dot'], True)
            box(m, info, x0, x1, y0, yr, d0, d1, P['paint'](top=roofc, sides=roofc, under=roofc, face=roofc), bot=True)
            for px in (x0+(x1-x0)*.06, x1-(x1-x0)*.06):
                leg(m, info, px, d0+(d1-d0)*.07, (x1-x0)*.025, yr, yb, roofc)
        elif sub == 'metro':
            w_ = x1-x0; ym = y0+h*.42
            mp = P['paint'](top=P['plain_dot'], under=P['plain_dot'])
            box(m, info, x0, x1, y0, ym, d0, d1, mp, bot=True)
            box(m, info, x0+w_*.36, x1-w_*.36, ym, g, d0, d1, mp, bot=False)
            lp = P['fdot'](.18, .65, 'f')
            for px in (x0+w_*.10, x1-w_*.10):
                leg(m, info, px, dm, w_*.045, ym, g, lp)
        elif sub == 'crane':
            fx0, fx1 = info['f'][0], info['f'][2]; sd0, sd1 = info['s_'][0]-info['w'], info['s_'][2]-info['w']
            w_ = fx1-fx0; d_ = sd1-sd0; yp = g-h*.46; lw = w_*.16
            cp = P['fdot'](.5, .30, 's')
            for px in (fx0+lw*.7, fx1-lw*.7):
                box(m, info, px-lw*.5, px+lw*.5, yp, g, sd0+d_*.56, sd0+d_*.88, cp, bot=True)
            box(m, info, fx0, fx1, yp-h*.07, yp, sd0+d_*.52, sd0+d_*.92, cp, bot=True)
            box(m, info, fx0+w_*.12, fx1-w_*.12, y0+h*.14, yp-h*.07, sd0+d_*.56, sd0+d_*.94, cp, bot=True)
            box(m, info, cx-w_*.10, cx+w_*.10, y0+h*.14, y0+h*.24, sd0, sd1, cp, bot=True)
            box(m, info, cx-w_*.08, cx+w_*.08, y0, y0+h*.14, sd0+d_*.62, sd0+d_*.82, cp, bot=True)
        elif sub == 'ship':
            fx0, fx1 = info['f'][0], info['f'][2]; sd0, sd1 = info['s_'][0]-info['w'], info['s_'][2]-info['w']
            w_ = fx1-fx0; d_ = sd1-sd0; yh = g-h*.36; yc = yh-h*.20
            hullp = P['fdot'](.5, .72, 's'); contp = P['fdot'](.42, .52, 's'); brp = P['fdot'](.82, .35, 's')
            box(m, info, fx0, fx1, yh, g, sd0, sd1, hullp, bot=True)
            box(m, info, fx0+w_*.10, fx1-w_*.10, yc, yh, sd0+d_*.16, sd0+d_*.76, contp, bot=False)
            box(m, info, fx0+w_*.08, fx1-w_*.08, y0, yc, sd0+d_*.76, sd0+d_*.96, brp, bot=False)
        elif sub == 'airliner':
            fx0, fx1 = info['f'][0], info['f'][2]; sd0, sd1 = info['s_'][0]-info['w'], info['s_'][2]-info['w']
            w_ = fx1-fx0; d_ = sd1-sd0; yf = g-h*.46; fw = w_*.09
            bodyc = P['fdot'](.5, .52, 's'); tailc = P['fdot'](.92, .20, 's')
            box(m, info, cx-fw, cx+fw, yf-h*.18, yf+h*.18, sd0, sd1, bodyc, bot=True)
            box(m, info, fx0, fx1, yf, yf+h*.08, sd0+d_*.32, sd0+d_*.58, bodyc, bot=True)
            box(m, info, cx-fw*.25, cx+fw*.25, y0, yf-h*.18, sd0+d_*.82, sd1, tailc, bot=False)
            box(m, info, cx-w_*.30, cx+w_*.30, yf-h*.14, yf-h*.08, sd0+d_*.84, sd1, bodyc, bot=True)
        elif sub == 'plane':
            fx0, fx1 = info['f'][0], info['f'][2]; sd0, sd1 = info['s_'][0]-info['w'], info['s_'][2]-info['w']
            w_ = fx1-fx0; d_ = sd1-sd0; yf = g-h*.44; fw = w_*.09
            bodyc = P['fdot'](.5, .50, 's'); wingc = P['fdot'](.5, .36, 'f')
            box(m, info, cx-fw, cx+fw, yf-h*.18, yf+h*.16, sd0, sd1, bodyc, bot=True)
            box(m, info, fx0, fx1, yf-h*.24, yf-h*.16, sd0+d_*.26, sd0+d_*.52, wingc, bot=True)
            box(m, info, cx-fw*.22, cx+fw*.22, y0, yf-h*.18, sd0+d_*.82, sd1, bodyc, bot=False)
            box(m, info, cx-w_*.24, cx+w_*.24, yf-h*.10, yf-h*.04, sd0+d_*.84, sd1, wingc, bot=True)

    return m

def add_cells(atlas, groups):
    """Pack small crops in unused shelf ends, keeping all existing UVs.
    Append groups after the food stops. Each entry is a crops dict for one
    building, packed independently in at most 96 x 96 pixels including bleed.
    Assign each crop a unique key. A group may use fewer than six views.
    """
    import kit
    from kit import PAD
    space = []
    rows = {}
    for x,y,sx,sy,l,t,r,b in atlas.at.values():
        edge,high = rows.get(y-PAD,(0,0))
        rows[y-PAD] = max(edge,x+round((r-l)*sx)+PAD),max(high,round((b-t)*sy)+2*PAD)
    for y,(x,h) in rows.items():
        space.append((x,y,atlas.size-x,h))
    bottom = max(y+h for y,(_,h) in rows.items())
    space.append((0,bottom,atlas.size,atlas.size-bottom))
    def place(w,h):
        choices = [(min(W-w,H-h),W*H,i) for i,(_,_,W,H) in enumerate(space) if W>=w and H>=h]
        _,_,i = min(choices)
        x,y,W,H = space.pop(i)
        if W-w>H-h:
            space.extend([(x+w,y,W-w,H),(x,y+h,w,H-h)])
        else:
            space.extend([(x+w,y,W-w,h),(x,y+h,W,H-h)])
        return x,y
    for crops_ in groups:
        patch = Atlas(crops_,size=96)
        for key,(a,b,sx,sy,l,t,r,d) in patch.at.items():
            assert key not in atlas.at
            w,h = round((r-l)*sx)+2*PAD,round((d-t)*sy)+2*PAD
            x,y = place(w,h)
            for dst,src in ((atlas.rgb,patch.rgb),(atlas.ground,patch.ground)):
                dst[y:y+h,x:x+w] = src[b-PAD:b-PAD+h,a-PAD:a-PAD+w]
            atlas.at[key] = (x+PAD,y+PAD,sx,sy,l,t,r,d)
            atlas.solid[key] = patch.solid[key]
    kit.ATLAS = atlas
    print('FREE AREA',sum(w*h for _,_,w,h in space))
    return place


def main():
    start()
    infos = {name: measure(name, H, opts) for name, H, _, _, opts in SPECS}
    crops = {}
    for name, _, _, detail, _ in SPECS:
        if name == 'containers':
            crops.update(containers.views(detail))
            continue
        inf = infos[name]; f, s_ = inf['f'], inf['s_']
        pad = 2; ih, iw = inf['mask'].shape
        crops[f'{name}_f'] = (inf['pic'], max(0, f[0]-pad), max(0, f[1]-pad), min(iw, f[2]+pad), min(ih, f[3]+pad), detail)
        crops[f'{name}_s'] = (inf['pic'], max(0, s_[0]-pad), max(0, s_[1]-pad), min(iw, s_[2]+pad), min(ih, s_[3]+pad), detail)
    A = Atlas(crops, size=2048)
    import food, road_far
    stops = list(food.spec)
    roadside = list(road_far.VIEWS)
    add_cells(A, [food.crops([name]) for name in stops] + [road_far.views(name) for name in roadside])
    M = material('FarHouses', A, metal=.25)
    root = pivot('FarHouses', (0, 0, 0))
    total = 0
    for name, H, kind, _, opts in SPECS:
        m = build_one(name, H, kind, opts, infos[name], A)
        ob = m.build(name, M, root)
        total += m.tris
        print(f'FAR {name:15s} {kind:7s} {m.tris:3d} tris  {tuple(round(v, 1) for v in ob.dimensions)}')
    for name in stops:
        shop = food.Shop(name,A)
        getattr(shop,name)()
        ob = shop.m.build(name,M,root)
        print('FOOD',name,shop.m.tris)
        assert shop.m.tris <= 120
        total += shop.m.tris
    for name in roadside:
        m = road_far.build(name, A)
        m.build(name, M, root)
        print('ROADSIDE', name, m.tris)
        total += m.tris
    print(f'FAR TOTAL {len(SPECS)+len(stops)+len(roadside)} buildings, {total} triangles')
    save('FarHouses', 'far_houses')

main()
