"""New map buildings built from concept/buildings/<name>*.webp.
blender -b --factory-startup --python-exit-code 1 -P scripts/models/map_houses.py -- <name> [...]"""
import sys, math
from pathlib import Path
sys.path.insert(0, str(Path.cwd()/'scripts/models'))
from kit import *

def _uv_box(atlas, name, u0, v0, u1, v1, axis='auto', tile=1.0):
    """Map a face cleanly onto an interior swatch crop using real-world aspect so nothing stretches."""
    x, y, sx, sy, l, t, r, b = atlas.at[name]
    cw, ch = (r - l) * sx, (b - t) * sy
    def paint(pts, n=None):
        n = n or V((0, 0, 1))
        if axis == 'z' or (axis == 'auto' and abs(n.z) > .7):
            u = V((1, 0, 0)); v = V((0, 1, 0))
        elif axis == 'x' or (axis == 'auto' and abs(n.x) > .7):
            u = V((0, 1, 0)); v = V((0, 0, 1))
        elif axis == 'y':
            u = V((1, 0, 0)); v = V((0, 0, 1))
        else:
            u = V((1, 0, 0)); v = V((0, 0, 1))
        qs = [(p.dot(u), p.dot(v)) for p in pts]
        (a0, c0), (a1, c1) = map(min, zip(*qs)), map(max, zip(*qs))
        da, dc = max(a1 - a0, 1e-4), max(c1 - c0, 1e-4)
        # Fit uniformly inside crop box keeping aspect ratio <= 4:1
        if dc > da and (r - l) > (b - t) * 1.4:
            # swap so long side matches long side of swatch
            return [atlas.uv(name,
                l + (u0 + (c - c0) / dc * (u1 - u0)) * (r - l),
                t + (v0 + (a - a0) / da * (v1 - v0)) * (b - t)) for a, c in qs]
        return [atlas.uv(name,
            l + (u0 + (a - a0) / da * (u1 - u0)) * (r - l),
            t + (v0 + (c - c0) / dc * (v1 - v0)) * (b - t)) for a, c in qs]
    return paint

def _uv_swatch(atlas, name, margin=0.06, stretch_ok=False):
    """Uniform-scale swatch paint mapped into the face's own plane (long axis along swatch long axis)."""
    _, _, sx, sy, l, t, r, b = atlas.at[name]
    w, h = r - l, b - t
    ml, mt = w * margin, h * margin
    ul, ur, vt, vb = l + ml, r - ml, t + mt, b - mt
    sw, sh = ur - ul, vb - vt
    def paint(pts, n=None):
        n = n or V((0, 0, 1))
        if abs(n.z) > .7:
            e = V((1, 0, 0))
        else:
            e = max((pts[i] - pts[i-1] for i in range(len(pts))), key=lambda q: q.length).normalized()
        v = n.cross(e).normalized()
        if sh > sw and max(p.dot(e) for p in pts) - min(p.dot(e) for p in pts) > max(p.dot(v) for p in pts) - min(p.dot(v) for p in pts):
            e, v = v, e
        xy = [(p.dot(e), p.dot(v)) for p in pts]
        (x0, y0), (x1, y1) = map(min, zip(*xy)), map(max, zip(*xy))
        dx, dy = max(x1 - x0, 1e-4), max(y1 - y0, 1e-4)
        k = min(sw / dx, sh / dy)
        return [atlas.uv(name, ul + (px - x0) * k, vt + (py - y0) * k) for px, py in xy]
    return paint

def _solid_box(root, mat, name, lo, hi):
    c = Mesh(lambda pts, n: [(0, 0)] * len(pts))
    c.box(lo, hi)
    c.build(name + '-convcolonly', mat, root)

def plant_tower():
    """Tall open blue-steel industrial tower with two stacked cylindrical vessels,
    three yellow-railed platforms, yellow front-left ladder, red front-right pipe,
    and grey back-right pipe. Origin: ground center of front side (z=0, y=0)."""
    start()
    H = 32.0
    TOP, BOT = 22.0, 1002.0
    s = H / (BOT - TOP)  # ~0.032653 m/px

    W = 216.0          # outer width/depth of frame beams (px)
    HW = W / 2.0       # 108 px
    LEG_C = 89.0       # leg center offset from frame center (±89 px)
    LEG_H = 12.5       # half-width of blue steel leg (25 px square)
    FOOT_H = 21.0      # half-width of square rusty foot plate (42 px)
    COL_H = 15.0       # half-width of base collar plate (30 px)
    BEAM_T = 22.0      # height of each horizontal frame beam (px)
    BEAM_W = 24.0      # depth/width of horizontal frame beam (px)
    DC = HW            # front-to-back center of tower (d = 108 px)
    LEVELS = (84.0, 436.0, 788.0)  # top row of top, middle, bottom blue frame beams

    def P(x, py, d):
        return V((x * s, d * s, (BOT - py) * s))

    # Build a crisp tiled grating image (5x5 patches of 4x4 mesh cells -> fine dark steel grid)
    top_img = picture('buildings/plant_tower_top.webp')
    g_patch = top_img[375:429, 145:199].copy()
    g_tile = np.tile(g_patch * 0.88, (5, 5, 1))
    g_mask = np.ones(g_tile.shape[:2], bool)

    # Pre-tone top dome, central hatch, and grey pipe slightly so overhead sun matches the concept drawing
    dome_patch = top_img[326:670, 222:566].copy() * 0.68
    dome_mask = np.ones(dome_patch.shape[:2], bool)
    cap_patch = top_img[466:530, 362:426].copy() * 0.80
    cap_mask = np.ones(cap_patch.shape[:2], bool)
    back_img = picture('buildings/plant_tower_back.webp')
    grey_patch = back_img[825:955, 360:370].copy() * 0.85
    grey_mask = np.ones(grey_patch.shape[:2], bool)

    # Tight, clean interior swatches (zero studio background or dark outline leakage!)
    crops = {
        'tank_cyl':   ('buildings/plant_tower.webp',      450, 178, 526, 276, 1.3),
        'tank_seam':  ('buildings/plant_tower.webp',      450, 280, 525, 288, 1.1),
        'tank_dome':  (dome_patch,                          0,   0, dome_patch.shape[1], dome_patch.shape[0], 0.9),
        'grey_cap':   (cap_patch,                           0,   0, cap_patch.shape[1], cap_patch.shape[0], 1.0),
        'blue_post':  ('buildings/plant_tower_back.webp', 559, 822, 577, 962, 1.3),
        'blue_beam':  ('buildings/plant_tower.webp',      440,  90, 536, 101, 1.3),
        'yellow':     ('buildings/plant_tower.webp',      438,  75, 530,  82, 1.5),
        # Pure painted red from right view center (x=949..961 avoids blue post & black edge)
        'red_pipe':   ('buildings/plant_tower.webp',      949, 235, 961, 365, 1.6),
        'grey_pipe':  (grey_patch,                          0,   0, grey_patch.shape[1], grey_patch.shape[0], 1.5),
        'foot_plate': ('buildings/plant_tower_top.webp',  838, 196, 892, 250, 1.1),
        'grating':    (g_tile,                              0,   0, g_tile.shape[1], g_tile.shape[0], 1.1),
        'dark_steel': ('buildings/plant_tower.webp',      444, 105, 520, 111, 1.0),
    }
    keep = tuple(crops.keys())
    A = Atlas(crops, size=1024, keep=keep, masks={
        'grating': g_mask, 'tank_dome': dome_mask, 'grey_cap': cap_mask, 'grey_pipe': grey_mask
    })
    M = material('PlantTower', A, metal=.32)
    root = pivot('PlantTower', (0, 0, 0))
    m = Mesh(None)
    m.edge = 0.0

    # Paint functions
    p_blue_post  = _uv_swatch(A, 'blue_post', 0.08)
    p_blue_beam  = _uv_swatch(A, 'blue_beam', 0.08)
    p_yellow     = _uv_swatch(A, 'yellow', 0.12)
    p_red        = _uv_swatch(A, 'red_pipe', 0.08)
    p_grey       = _uv_swatch(A, 'grey_pipe', 0.10)
    p_foot       = _uv_swatch(A, 'foot_plate', 0.08)
    p_cap        = _uv_swatch(A, 'grey_cap', 0.06)
    p_dark       = _uv_swatch(A, 'dark_steel', 0.12)
    p_seam       = _uv_swatch(A, 'tank_seam', 0.08)

    def p_grating(pts, n=None):
        _, _, _, _, l, t, r, b = A.at['grating']
        w, h = r - l, b - t
        return [A.uv('grating',
            l + min(max((p.x / s + HW) / W, 0.01), 0.99) * w,
            t + min(max(p.y / s / W, 0.01), 0.99) * h) for p in pts]

    # Tank cylinder paint wrapped smoothly around circumference (seam-free mirrored)
    def p_dome_top(pts, n=None):
        _, _, _, _, dl, dt, dr, db = A.at['tank_dome']
        dcx, dcy, dR = (dl + dr) / 2, (dt + db) / 2, min(dr - dl, db - dt) * 0.44
        return [A.uv('tank_dome', dcx + (p.x / s / 67.0) * dR, dcy - ((p.y / s - DC) / 67.0) * dR) for p in pts]

    def tank_paint(y_lo, y_hi):
        _, _, _, _, l, t, r, b = A.at['tank_cyl']
        w, h = r - l, b - t
        def paint(pts, n=None):
            if n and abs(n.z) > 0.72:
                return p_dome_top(pts, n)
            ang = [math.atan2(p.x / s, p.y / s - DC) for p in pts]
            mid = sum(ang) / len(ang)
            out = []
            for p, a in zip(pts, ang):
                da = (a - mid + math.pi) % (2 * math.pi) - math.pi
                u = min(max(abs((mid + da) / math.pi), 0.02), 0.98)
                v = min(max((BOT - p.z / s - y_lo) / max(y_hi - y_lo, 1.0), 0.02), 0.98)
                out.append(A.uv('tank_cyl', l + u * w, t + v * h))
            return out
        return paint

    def add_box(x0, x1, y0, y1, d0, d1, paint):
        m.box(P(x0, y1, d0), P(x1, y0, d1), paint)

    def add_bar(a, b, thick, paint, depth=None, caps=True, sides=4):
        a3, b3 = P(*a), P(*b)
        ax = (b3 - a3).normalized()
        ref = V((0, 0, 1)) if abs(ax.z) < 0.92 else V((0, 1, 0))
        u = ax.cross(ref).normalized() * (s * thick * 0.5)
        v = ax.cross(u).normalized() * (s * (depth or thick) * 0.5)
        if sides == 3:
            pts_r = [(-1.0, -0.58), (1.0, -0.58), (0.0, 1.15)]
            rings = [[p + u * cu + v * cv for cu, cv in pts_r] for p in (a3, b3)]
        else:
            rings = [[p - u - v, p + u - v, p + u + v, p - u + v] for p in (a3, b3)]
        m.loft(rings, paint, caps=caps, flat=True)

    def add_tube(pts, r_px, sides, paint, caps=True):
        radii = [r * s for r in r_px] if isinstance(r_px, (list, tuple)) else r_px * s
        m.tube([P(*q) for q in pts], radii, sides, paint, caps=caps)

    def add_lathe_z(x, d, profile, segs, paint, caps=True):
        m.lathe(P(x, BOT, d), (0, 0, 1), [((BOT - py) * s, max(rad * s, 0.004)) for py, rad in profile], segs, paint, caps=caps)

    def mark_tri(label, prev):
        cur = sum(max(0, len(f) - 2) for f in m.f)
        print(f'  PART {label:16s}: {cur - prev:4d} tris (total {cur:4d})')
        return cur

    tc = 0
    # 1. Four blue steel legs, base collars, and rusty foot plates
    for sx in (-1, 1):
        for sy in (-1, 1):
            lx = sx * LEG_C
            ld = DC + sy * LEG_C
            add_box(lx - FOOT_H, lx + FOOT_H, 984, BOT, ld - FOOT_H, ld + FOOT_H, p_foot)
            add_box(lx - COL_H, lx + COL_H, 968, 986, ld - COL_H, ld + COL_H, p_foot)
            add_box(lx - LEG_H, lx + LEG_H, LEVELS[0] + 2, 971, ld - LEG_H, ld + LEG_H, p_blue_post)
            add_box(lx - 18, lx + 18, LEVELS[0] - 5, LEVELS[0] + 4, ld - 18, ld + 18, p_foot)
            _solid_box(root, M, f'Leg_{sx}_{sy}', P(lx - LEG_H - 2, BOT, ld - LEG_H - 2), P(lx + LEG_H + 2, LEVELS[0], ld + LEG_H + 2))
    tc = mark_tri('legs_feet', tc)

    # 2. Three horizontal blue steel frame levels + knee braces + diamond under-braces
    for li, ly in enumerate(LEVELS):
        ly1 = ly + BEAM_T
        add_box(-HW, HW, ly, ly1, 0, BEAM_W, p_blue_beam)
        add_box(-HW, HW, ly, ly1, W - BEAM_W, W, p_blue_beam)
        add_box(-HW, -HW + BEAM_W, ly, ly1, BEAM_W - 2, W - BEAM_W + 2, p_blue_beam)
        add_box(HW - BEAM_W, HW, ly, ly1, BEAM_W - 2, W - BEAM_W + 2, p_blue_beam)

        b_drop = 38.0
        b_in = 40.0
        b_y0 = ly1 - 4.0
        b_y1 = ly1 + b_drop
        for sx in (-1, 1):
            for sy in (-1, 1):
                add_bar((sx * (LEG_C - LEG_H + 3), b_y1, DC + sy * LEG_C),
                        (sx * (LEG_C - LEG_H - b_in), b_y0, DC + sy * LEG_C), 11, p_blue_beam, depth=13)
                add_bar((sx * LEG_C, b_y1, DC + sy * (LEG_C - LEG_H + 3)),
                        (sx * LEG_C, b_y0, DC + sy * (LEG_C - LEG_H - b_in)), 11, p_blue_beam, depth=13)

        # Diagonal diamond corner braces & bottom radial stubs (visible from below)
        dc_off = 32.0
        bz = ly + BEAM_T * 0.52
        if li == 2:
            for sx in (-1, 1):
                for sy in (-1, 1):
                    add_bar((sx * (HW - 12), bz, DC + sy * dc_off),
                            (sx * dc_off, bz, DC + sy * (HW - 12)), 13, p_blue_beam, depth=14)
            for sx in (-1, 1):
                add_bar((sx * (HW - 12), bz, DC), (sx * 44, bz, DC), 13, p_blue_beam, depth=14)
            for sy in (-1, 1):
                add_bar((0, bz, DC + sy * (HW - 12)), (0, bz, DC + sy * 44), 13, p_blue_beam, depth=14)
    tc = mark_tri('frames_braces', tc)

    # 3. Top grating deck (14-sided opening matches 14-sided tank dome seamlessly, closed outer rim)
    top_y0, top_y1 = LEVELS[0] - 2, LEVELS[0] + 4
    n_deck = 14
    r_in = 62.5
    outer_pts = []
    inner_pts = []
    for i in range(n_deck):
        ang = 2 * math.pi * i / n_deck
        ca, sa = math.cos(ang), math.sin(ang)
        t_sq = (HW - 6) / max(abs(ca), abs(sa))
        outer_pts.append((ca * t_sq, DC + sa * t_sq))
        inner_pts.append((ca * r_in, DC + sa * r_in))
    for i in range(n_deck):
        j = (i + 1) % n_deck
        ox0, od0 = outer_pts[i]; ox1, od1 = outer_pts[j]
        ix0, id0 = inner_pts[i]; ix1, id1 = inner_pts[j]
        m.face([P(ix0, top_y0, id0), P(ox0, top_y0, od0), P(ox1, top_y0, od1), P(ix1, top_y0, id1)], p_grating, True)
        m.face([P(ix1, top_y1, id1), P(ox1, top_y1, od1), P(ox0, top_y1, od0), P(ix0, top_y1, id0)], p_dark, True)
        m.face([P(ix0, top_y1, id0), P(ix0, top_y0, id0), P(ix1, top_y0, id1), P(ix1, top_y1, id1)], p_dark, True)
        m.face([P(ox1, top_y1, od1), P(ox1, top_y0, od1), P(ox0, top_y0, od0), P(ox0, top_y1, od0)], p_dark, True)
    tc = mark_tri('grating', tc)

    # 4. Two stacked steel tanks (domed ends, bolted necks, closed seam rings, top hatch)
    upper_prof = [
        (444, 15), (432, 15), (420, 42), (402, 60), (380, 67),
        (178, 67), (156, 60), (138, 42), (126, 16), (100, 16),
    ]
    add_lathe_z(0, DC, upper_prof, 14, tank_paint(126, 426), caps=True)
    add_lathe_z(0, DC, [(288, 70), (280, 70)], 14, p_seam, caps=True)
    # Visible top dome & central bolted grey steel hatch flush with the 14-sided grating opening
    add_lathe_z(0, DC, [(top_y0 + 2, 63.0), (top_y0 - 2, 63.0), (top_y0 - 5, 21)], 14, p_dome_top, caps=True)
    add_lathe_z(0, DC, [(top_y0 - 4, 21), (top_y0 - 8, 21)], 12, p_cap, caps=True)

    lower_prof = [
        (834, 14), (826, 20), (810, 42), (786, 60), (748, 67),
        (530, 67), (508, 60), (490, 42), (478, 16), (452, 16),
    ]
    add_lathe_z(0, DC, lower_prof, 14, tank_paint(478, 814), caps=True)
    add_lathe_z(0, DC, [(639, 70), (631, 70)], 14, p_seam, caps=True)

    # Tank mounting brackets (2 heights per tank, 4 corners) — closed triangular bars
    for by in (202, 340, 554, 692):
        for sx in (-1, 1):
            for sy in (-1, 1):
                add_bar((sx * LEG_C, by, DC + sy * LEG_C), (sx * 43, by, DC + sy * 43), 9, p_dark, depth=10, sides=3)
    _solid_box(root, M, 'Tanks', P(-65, 818, DC - 65), P(65, LEVELS[0], DC + 65))
    tc = mark_tri('tanks_brackets', tc)

    # 5. Yellow safety railings on all three levels (top, mid, bottom) — all closed manifold
    R_OFF = 102.0
    for ly in LEVELS:
        y_kick = ly - 5.5
        y_mid  = ly - 31.5
        y_top  = ly - 57.5
        corners = [
            (-R_OFF, DC - R_OFF),
            ( R_OFF, DC - R_OFF),
            ( R_OFF, DC + R_OFF),
            (-R_OFF, DC + R_OFF),
        ]
        for i in range(4):
            (ax, ad), (bx, bd) = corners[i], corners[(i + 1) % 4]
            add_bar((ax, y_top, ad), (bx, y_top, bd), 5.5, p_yellow, sides=3)
            add_bar((ax, y_mid, ad), (bx, y_mid, bd), 4.5, p_yellow, sides=3)
            add_bar((ax, y_kick, ad), (bx, y_kick, bd), 8.5, p_yellow, depth=5.0, sides=4)
            for k in range(4):
                t = k / 4.0
                px = ax + (bx - ax) * t
                pd = ad + (bd - ad) * t
                add_bar((px, ly + 2, pd), (px, y_top - 2, pd), 5.5, p_yellow, sides=3)
    tc = mark_tri('yellow_rails', tc)

    # 6. Yellow ladder at front-left (ground to top rail, curving onto top deck)
    LAD_L, LAD_R = -88.0, -61.0
    LAD_D = -7.0
    for lx in (LAD_L, LAD_R):
        add_bar((lx, BOT, LAD_D), (lx, 26, LAD_D), 5.5, p_yellow, caps=True)
        add_tube([(lx, 28, LAD_D), (lx, 24, LAD_D + 14), (lx, 31, LAD_D + 27), (lx, LEVELS[0] + 2, LAD_D + 27)],
                 2.8, 4, p_yellow, caps=True)
    n_rungs = 30
    for i in range(1, n_rungs):
        ry = BOT + (28.0 - BOT) * i / n_rungs
        add_bar((LAD_L, ry, LAD_D), (LAD_R, ry, LAD_D), 4.0, p_yellow, sides=3)
    for ly in LEVELS:
        for lx in (LAD_L, LAD_R):
            add_bar((lx, ly + 11, LAD_D + 1), (lx, ly + 11, 6), 5.0, p_dark, sides=3)
    tc = mark_tri('ladder', tc)

    # 7. Red pipe at front-right (ground to top deck via straight +Y elbow, clamps & flanges)
    RX, RD = 88.0, 5.0
    add_tube([(RX, BOT, RD), (RX, 44, RD), (RX, 31, RD + 10), (RX, 31, RD + 24), (RX, 44, RD + 31), (RX, LEVELS[0] + 2, RD + 31)],
             10.2, 8, p_red, caps=True)
    add_lathe_z(RX, RD, [(BOT, 14.5), (992, 14.5)], 6, p_red, caps=True)
    add_lathe_z(RX, RD + 31, [(LEVELS[0] - 1, 16), (LEVELS[0] - 7, 16)], 8, p_red, caps=True)
    for fy in (82, 218, 445, 574, 797, 974):
        add_lathe_z(RX, RD, [(fy + 3, 14.0), (fy - 3, 14.0)], 6, p_red, caps=True)
        add_bar((RX, fy, RD + 4), (RX, fy, 18), 8, p_dark, depth=9, sides=3)
    tc = mark_tri('red_pipe', tc)

    # 8. Grey pipe at back-right (tucked snugly against corner, straight -Y elbow onto top deck)
    GX, GD = 99.0, W + 2.0
    add_tube([(GX, BOT, GD), (GX, 44, GD), (GX, 31, GD - 10), (GX, 31, GD - 24), (GX, 44, GD - 34), (GX, LEVELS[0] + 2, GD - 34)],
             9.5, 8, p_grey, caps=True)
    add_lathe_z(GX, GD, [(BOT, 13.5), (992, 13.5)], 6, p_grey, caps=True)
    add_lathe_z(GX, GD - 34, [(LEVELS[0] - 1, 15.5), (LEVELS[0] - 7, 15.5)], 8, p_grey, caps=True)
    for fy in (82, 218, 445, 574, 797, 974):
        add_lathe_z(GX, GD, [(fy + 3, 13.0), (fy - 3, 13.0)], 6, p_grey, caps=True)
        add_bar((GX, fy, GD - 4), (GX - 12, fy, W - 14), 8, p_dark, depth=9, sides=3)
    tc = mark_tri('grey_pipe', tc)

    m.build('Body', M, root)
    class _Obj:
        pass
    h = _Obj()
    h.m = m; h.s = s
    h.save = lambda: save('PlantTower', 'plant_tower')
    return h

def build(n):
    h = globals()[n]()
    h.save()
    o = bpy.data.objects['Body']
    print('HOUSE', n, h.m.tris, 'triangles', tuple(round(v, 2) for v in o.dimensions),
          'y from', round(min(v.co.y for v in o.data.vertices), 2), 'metres per pixel', round(h.s, 5))

if __name__ == '__main__':
    for n in sys.argv[sys.argv.index('--') + 1:]:
        build(n)
