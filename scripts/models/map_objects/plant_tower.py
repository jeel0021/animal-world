"""plant_tower: tall open blue-steel industrial tower with two stacked vessels,
three yellow-railed platforms, yellow front-left ladder, red front-right pipe,
and grey back-right pipe."""
import math
from kit import *

def _uv_swatch(atlas, name, margin=0.06):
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

    W = 208.0          # outer width/depth of frame beams (px, 208x208 square)
    HW = W / 2.0       # 104 px
    LEG_C = 86.0       # leg center offset from frame center (±86 px)
    LEG_H = 11.0       # half-width of blue steel leg (22 px square)
    FOOT_H = 23.0      # half-width of square rusty foot plate (46 px -> 218 px outer = 7.12 m, -1.4% vs Front)
    COL_H = 15.0       # half-width of base collar plate (30 px)
    BEAM_T = 22.0      # height of each horizontal frame beam (px)
    BEAM_W = 19.0      # depth/width of horizontal frame beam (px)
    DC = HW            # front-to-back center of tower (d = 104 px)
    LEVELS = (84.0, 436.0, 788.0)  # top row of top, middle, bottom blue frame beams

    def P(x, py, d):
        return V((x * s, d * s, (BOT - py) * s))

    # Exact 52x52 periodic grating patch (err=0.081)
    top_img = picture('buildings/plant_tower_top.webp')
    g_patch = top_img[250:302, 311:363].copy()
    g_tile = np.tile(g_patch * 0.90, (12, 12, 1))
    g_mask = np.ones(g_tile.shape[:2], bool)

    # Full riveted top dome (center 394,498, rim r=196) with outer corners cleaned of yellow ladder tip
    dome_patch = top_img[294:702, 190:598].copy() * 0.80
    yy, xx = np.ogrid[:dome_patch.shape[0], :dome_patch.shape[1]]
    dist_t = np.sqrt((xx - 204.0) ** 2 + (yy - 204.0) ** 2)
    dome_patch[dist_t > 200.0] = np.array([0.28, 0.28, 0.28])
    dome_mask = np.ones(dome_patch.shape[:2], bool)

    # Full 8-seam bottom dome (center 1138,497, rim r=164), brightness-matched to cylinder steel
    bot_dome_patch = np.clip(top_img[327:667, 968:1308].copy() * 1.06 + 0.04, 0.0, 1.0)
    byy, bxx = np.ogrid[:bot_dome_patch.shape[0], :bot_dome_patch.shape[1]]
    dist_b = np.sqrt((bxx - 170.0) ** 2 + (byy - 170.0) ** 2)
    bot_dome_patch[dist_b > 168.0] = np.array([0.48, 0.46, 0.44])
    bot_dome_mask = np.ones(bot_dome_patch.shape[:2], bool)

    # Full bolted central hatch (center 394,498, rim r=50 -> 108x108 captures all 8 bolts)
    cap_patch = top_img[444:552, 340:448].copy() * 0.80
    cap_mask = np.ones(cap_patch.shape[:2], bool)

    back_img = picture('buildings/plant_tower_back.webp')
    grey_patch = back_img[825:955, 360:370].copy() * 0.86
    grey_mask = np.ones(grey_patch.shape[:2], bool)

    # Mirror-tiled square-ish swatches prevent UV stretching, leaning, and seam stripes
    f_img = picture('buildings/plant_tower.webp')
    y_strip = f_img[76:81, 434:470].copy()
    yellow_tile = np.tile(np.vstack([y_strip, y_strip[::-1]]), (4, 1, 1))
    yellow_mask = np.ones(yellow_tile.shape[:2], bool)
    b_strip = back_img[840:910, 560:576].copy()
    blue_beam_tile = np.hstack([b_strip, b_strip[:, ::-1], b_strip])
    blue_beam_mask = np.ones(blue_beam_tile.shape[:2], bool)
    fs_strip = f_img[990:999, 378:412].copy()
    foot_side_tile = np.tile(np.vstack([fs_strip, fs_strip[::-1]]), (2, 1, 1))
    foot_side_mask = np.ones(foot_side_tile.shape[:2], bool)

    # Four elevations in circumferential order. Remove the baked lighting
    # gradient, crossfade the joins and keep the welds on common scanlines.
    strips = []
    for src, cx in ((back_img, 480), (back_img, 1040), (f_img, 486), (f_img, 1042)):
        strip = src[128:375, cx-51:cx+51].copy()
        strip[:47] = strip[94:47:-1]
        light = strip[55:146].mean((0, 2))
        strip *= (.78 / light)[None, :, None]
        strips.append(strip)
    shell = np.empty((247, 384, 3), np.float32)
    for i, strip in enumerate(strips):
        block = shell[:, i*96:(i+1)*96]
        block[:] = strip[:, :96]
        w = np.linspace(0, 1, 6)[None, :, None]
        block[:, :6] = strips[i-1][:, 96:] * (1-w) + strip[:, :6] * w
    shell = np.roll(shell, -48, axis=1)
    shell = np.vstack((shell, shell[-1:-42:-1]))
    shell = np.pad(shell, ((0, 0), (2, 2), (0, 0)), mode='wrap')

    crops = {
        'tank_cyl':   (shell, 0, 0, 388, 288, 1.1),
        'tank_seam':  ('buildings/plant_tower.webp',      450, 280, 525, 288, 1.1),
        'tank_dome':  (dome_patch,                          0,   0, dome_patch.shape[1], dome_patch.shape[0], 0.62),
        'bot_dome':   (bot_dome_patch,                      0,   0, bot_dome_patch.shape[1], bot_dome_patch.shape[0], 0.62),
        'grey_cap':   (cap_patch,                           0,   0, cap_patch.shape[1], cap_patch.shape[0], 0.9),
        'blue_post':  ('buildings/plant_tower_back.webp', 559, 822, 577, 962, 1.3),
        'blue_beam':  (blue_beam_tile,                      0,   0, blue_beam_tile.shape[1], blue_beam_tile.shape[0], 1.2),
        'yellow':     (yellow_tile,                         0,   0, yellow_tile.shape[1], yellow_tile.shape[0], 1.4),
        'red_pipe':   ('buildings/plant_tower.webp',      950, 235, 961, 365, 1.6),
        'grey_pipe':  (grey_patch,                          0,   0, grey_patch.shape[1], grey_patch.shape[0], 1.5),
        'foot_top':   ('buildings/plant_tower_top.webp',  838, 196, 892, 250, 1.1),
        'foot_side':  (foot_side_tile,                      0,   0, foot_side_tile.shape[1], foot_side_tile.shape[0], 1.2),
        'grating':    (g_tile,                              0,   0, g_tile.shape[1], g_tile.shape[0], 0.82),
        'dark_steel': ('buildings/plant_tower.webp',      444, 105, 520, 111, 1.0),
    }
    keep = tuple(crops.keys())
    A = Atlas(crops, size=1024, keep=keep, masks={
        'tank_cyl': np.ones(shell.shape[:2], bool), 'grating': g_mask, 'tank_dome': dome_mask, 'bot_dome': bot_dome_mask,
        'grey_cap': cap_mask, 'grey_pipe': grey_mask,
        'yellow': yellow_mask, 'blue_beam': blue_beam_mask, 'foot_side': foot_side_mask,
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
    p_foot_top   = _uv_swatch(A, 'foot_top', 0.08)
    p_foot_side  = _uv_swatch(A, 'foot_side', 0.10)
    p_dark       = _uv_swatch(A, 'dark_steel', 0.12)
    p_seam       = _uv_swatch(A, 'tank_seam', 0.08)

    def p_foot(pts, n=None):
        if n and abs(n.z) > 0.7:
            return p_foot_top(pts, n)
        return p_foot_side(pts, n)

    def p_grating(pts, n=None):
        _, _, _, _, l, t, r, b = A.at['grating']
        w, h = r - l, b - t
        return [A.uv('grating',
            l + min(max((p.x / s + HW) / W, 0.01), 0.99) * w,
            t + min(max(p.y / s / W, 0.01), 0.99) * h) for p in pts]

    def p_dome_top(pts, n=None):
        _, _, _, _, dl, dt, dr, db = A.at['tank_dome']
        dcx, dcy, dR = (dl + dr) / 2, (dt + db) / 2, min(dr - dl, db - dt) * 0.48
        return [A.uv('tank_dome', dcx + (p.x / s / 67.0) * dR, dcy - ((p.y / s - DC) / 67.0) * dR) for p in pts]

    def p_dome_bot(pts, n=None):
        _, _, _, _, dl, dt, dr, db = A.at['bot_dome']
        dcx, dcy, dR = (dl + dr) / 2, (dt + db) / 2, min(dr - dl, db - dt) * 0.48
        return [A.uv('bot_dome', dcx + (p.x / s / 67.0) * dR, dcy + ((p.y / s - DC) / 67.0) * dR) for p in pts]

    def p_hatch_top(pts, n=None):
        if n and abs(n.z) > 0.6:
            _, _, _, _, hl, ht, hr, hb = A.at['grey_cap']
            hcx, hcy, hR = (hl + hr) / 2, (ht + hb) / 2, min(hr - hl, hb - ht) * 0.48
            return [A.uv('grey_cap', hcx + (p.x / s / 18.2) * hR, hcy - ((p.y / s - DC) / 18.2) * hR) for p in pts]
        return p_seam(pts, n)

    def tank_paint(offset):
        def paint(pts, n):
            y = [BOT - p.z / s - offset for p in pts]
            mid = sum(y) / len(y)
            if mid > 405:
                return p_dome_bot(pts, n)
            if abs(n.z) > .99 and 279 < mid < 289:
                return p_seam(pts, n)
            if mid < 127 or abs(n.z) > .99:
                return p_grey(pts, n)
            # Cut once at the rear. Unwrap angles relative to the face centre.
            center = sum(pts, V()) / len(pts)
            a = math.atan2(center.x, DC*s-center.y)
            def uv(p, row):
                q = math.atan2(p.x, DC*s-p.y)
                u = a + math.remainder(q-a, math.tau)
                # The raised weld covers the same rows on both barrels.
                return A.uv('tank_cyl', 194 + 384*u/math.tau, row-128)
            return [uv(p, row) for p, row in zip(pts, y)]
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

    def add_square_curve(pts, thick, paint, caps=True):
        """Square-aligned tube in the Y-Z plane (zero diamond 45° twist on ladder goosenecks)."""
        p3 = [P(*q) for q in pts]
        hw = s * thick * 0.5
        rings = []
        u = V((1, 0, 0))
        for i, p in enumerate(p3):
            t_in = (p - p3[i - 1]).normalized() if i > 0 else (p3[1] - p).normalized()
            t_out = (p3[i + 1] - p).normalized() if i < len(p3) - 1 else (p - p3[-2]).normalized()
            tang = (t_in + t_out).normalized()
            v = tang.cross(u).normalized()
            rings.append([p - u * hw - v * hw, p + u * hw - v * hw, p + u * hw + v * hw, p - u * hw + v * hw])
        m.loft(rings, paint, caps=caps, flat=True)

    def add_lathe_z(x, d, profile, segs, paint, caps=True):
        m.lathe(P(x, BOT, d), (0, 0, 1), [((BOT - py) * s, max(rad * s, 0.004)) for py, rad in profile], segs, paint, caps=caps)

    def mark_tri(label, prev):
        cur = sum(max(0, len(f) - 2) for f in m.f)
        print(f'  PART {label:16s}: {cur - prev:4d} tris (total {cur:4d})')
        return cur

    tc = 0
    # 1. Four blue steel legs, base collars, and rusty foot plates (no redundant hidden top caps)
    for sx in (-1, 1):
        for sy in (-1, 1):
            lx = sx * LEG_C
            ld = DC + sy * LEG_C
            add_box(lx - FOOT_H, lx + FOOT_H, 984, BOT, ld - FOOT_H, ld + FOOT_H, p_foot)
            add_box(lx - COL_H, lx + COL_H, 968, 986, ld - COL_H, ld + COL_H, p_foot)
            add_box(lx - LEG_H, lx + LEG_H, LEVELS[0] + 2, 971, ld - LEG_H, ld + LEG_H, p_blue_post)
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

        # Diagonal diamond corner braces & radial struts tying flush into the bottom dome rim
        dc_off = 30.0
        bz = ly + BEAM_T * 0.52
        if li == 2:
            for sx in (-1, 1):
                for sy in (-1, 1):
                    add_bar((sx * (HW - 6), bz, DC + sy * dc_off),
                            (sx * dc_off, bz, DC + sy * (HW - 6)), 13, p_blue_beam, depth=14)
            for sx in (-1, 1):
                add_bar((sx * (HW - 6), bz, DC), (sx * 54, bz, DC), 13, p_blue_beam, depth=14)
            for sy in (-1, 1):
                add_bar((0, bz, DC + sy * (HW - 6)), (0, bz, DC + sy * 54), 13, p_blue_beam, depth=14)
    tc = mark_tri('frames_braces', tc)

    # Twelve radial sections meet the square perimeter at all four corners.
    for ly, radius in zip(LEVELS, (66.5, 18, 59)):
        rings = []
        for i in range(13):
            a = math.tau*i/12 + math.pi/4
            c, d = math.cos(a), math.sin(a)
            outside = (HW-4)/max(abs(c), abs(d))
            rings.append([P(c*r, y, DC+d*r) for r, y in
                          ((radius, ly-2), (outside, ly-2), (outside, ly+4), (radius, ly+4))])
        for left, right in zip(rings, rings[1:]):
            for k in range(4):
                j = (k+1)%4
                m.face([left[k], left[j], right[j], right[k]], p_grating if k == 0 else p_dark)
    top_y0 = LEVELS[0]-2
    tc = mark_tri('grating', tc)

    # 4. Two stacked steel tanks (12-sided smooth round via angle=62, clean necks, riveted domes)
    upper_prof = [
        (463, 15), (437, 15), (429, 42), (419, 60), (397, 67),
        (178, 67), (156, 60), (138, 42), (126, 16), (83, 16),
    ]
    add_lathe_z(0, DC, upper_prof, 12, tank_paint(0), caps=True)
    add_lathe_z(0, DC, [(288, 70), (280, 70)], 12, tank_paint(0), caps=True)
    # Full riveted top dome (16 segs matches grating opening) & 8-bolt central steel hatch
    add_lathe_z(0, DC, [(top_y0 + 2, 67.0), (top_y0 - 2, 67.0), (top_y0 - 5, 19.0)], 16, p_dome_top, caps=True)
    add_lathe_z(0, DC, [(top_y0 - 4, 18.2), (top_y0 - 8, 18.2)], 10, p_hatch_top, caps=True)

    lower_prof = [
        (834, 14), (826, 20), (810, 42), (786, 60), (748, 67),
        (530, 67), (508, 60), (490, 42), (478, 16), (461, 16),
    ]
    add_lathe_z(0, DC, lower_prof, 12, tank_paint(352), caps=True)
    add_lathe_z(0, DC, [(640, 70), (632, 70)], 12, tank_paint(352), caps=True)

    # Tank mounting brackets (2 heights per tank, 4 corners) — blue steel rectangular beams
    for by in (202, 340, 554, 692):
        for sx in (-1, 1):
            for sy in (-1, 1):
                add_bar((sx * LEG_C, by, DC + sy * LEG_C), (sx * 41, by, DC + sy * 41), 9, p_blue_beam, depth=10, sides=3)
    _solid_box(root, M, 'Tanks', P(-65, 818, DC - 65), P(65, LEVELS[0], DC + 65))
    tc = mark_tri('tanks_brackets', tc)

    # Pipe positions: proud outside front (d=0) and back (d=208) beam faces, full depth within 1.5% of Right view
    RX, RD = 88.0, -1.8
    GX, GD = 90.0, 209.8
    R_PIPE = 6.4

    # 5. Yellow safety railings on ALL three levels — closed continuous 4-sided rectangular bars
    # Top level sits slightly lower (y_top=34) so both pipe elbows arch cleanly OVER the rail with zero clipping
    R_OFF = 100.0
    for li, ly in enumerate(LEVELS):
        if li == 0:
            y_kick = ly - 5.5
            y_mid  = ly - 27.5
            y_top  = ly - 50.0  # py = 34.0 (pipe elbows pass cleanly above at py = 22..33)
        else:
            y_kick = ly - 5.5
            y_mid  = ly - 31.5
            y_top  = ly - 57.5
        corners = [
            (-R_OFF, DC - R_OFF),
            ( R_OFF, DC - R_OFF),
            ( R_OFF, DC + R_OFF),
            (-R_OFF, DC + R_OFF),
        ]
        # Mitred continuous rails share corners and have no buried end caps.
        for y, half, depth in ((y_top, 2.5, 2.5), (y_mid, 2, 2), (y_kick, 3.8, 2.3)):
            rings = [[P(x*(1+u/R_OFF), y+v, DC+(d-DC)*(1+u/R_OFF))
                      for u,v in ((-depth,-half),(depth,-half),(depth,half),(-depth,half))]
                     for x,d in corners]
            m.loft(rings + rings[:1], p_yellow, caps=False)
        for i in range(4):
            (ax, ad), (bx, bd) = corners[i], corners[(i + 1) % 4]
            for k in range(4):
                t = k / 4.0
                px = ax + (bx - ax) * t
                pd = ad + (bd - ad) * t
                add_bar((px, ly + 2, pd), (px, y_top - 2, pd), 5.0, p_yellow, sides=4)
    tc = mark_tri('yellow_rails', tc)

    # 6. Yellow ladder at front-left — square-aligned goosenecks & 4-sided rungs
    LAD_L, LAD_R = -84.0, -57.0
    LAD_D = -5.0
    for lx in (LAD_L, LAD_R):
        add_bar((lx, BOT, LAD_D), (lx, 32, LAD_D), 5.0, p_yellow, caps=True, sides=4)
        add_square_curve([
            (lx, 34, LAD_D),
            (lx, 24.5, LAD_D + 6),
            (lx, 24.5, LAD_D + 21),
            (lx, 34, LAD_D + 26.5),
            (lx, LEVELS[0] + 2, LAD_D + 26.5),
        ], 4.8, p_yellow, caps=True)
    n_rungs = 24
    for i in range(1, n_rungs):
        ry = BOT + (32.0 - BOT) * i / n_rungs
        add_bar((LAD_L, ry, LAD_D), (LAD_R, ry, LAD_D), 3.6, p_yellow, sides=3)
    for ly in LEVELS:
        for lx in (LAD_L, LAD_R):
            add_bar((lx, ly + 11, LAD_D + 1), (lx, ly + 11, 5), 4.6, p_blue_beam, sides=3)
    tc = mark_tri('ladder', tc)

    # 7. Red pipe at front-right — proud outside front beam, arching cleanly OVER top rail onto grating flange
    add_tube([
        (RX, BOT, RD), (RX, 38, RD), (RX, 27.5, RD + 12),
        (RX, 27.5, RD + 28), (RX, LEVELS[0] + 2, RD + 32)
    ], R_PIPE, 6, p_red, caps=True)
    add_lathe_z(RX, RD, [(BOT, 8.0), (990, 8.0)], 6, p_red, caps=True)
    add_lathe_z(RX, RD + 32, [(LEVELS[0] - 1, 9.2), (LEVELS[0] - 6, 9.2)], 6, p_red, caps=True)
    for fy in (82, 218, 445, 574, 797):
        add_lathe_z(RX, RD, [(fy + 3, 8.2), (fy - 3, 8.2)], 6, p_red, caps=True)
        add_bar((RX, fy, RD + 2), (RX, fy, 8), 7.0, p_blue_beam, depth=7.5, sides=3)
    tc = mark_tri('red_pipe', tc)

    # 8. Grey pipe at back-right — proud outside back beam, arching cleanly OVER top rail onto grating flange
    add_tube([
        (GX, BOT, GD), (GX, 38, GD), (GX, 27.5, GD - 12),
        (GX, 27.5, GD - 28), (GX, LEVELS[0] + 2, GD - 32)
    ], R_PIPE, 6, p_grey, caps=True)
    add_lathe_z(GX, GD, [(BOT, 8.0), (990, 8.0)], 6, p_grey, caps=True)
    add_lathe_z(GX, GD - 32, [(LEVELS[0] - 1, 9.2), (LEVELS[0] - 6, 9.2)], 6, p_grey, caps=True)
    for fy in (82, 218, 445, 574, 797):
        add_lathe_z(GX, GD, [(fy + 3, 8.2), (fy - 3, 8.2)], 6, p_grey, caps=True)
        add_bar((GX, fy, GD - 2), (GX - 6, fy, W - 8), 7.0, p_blue_beam, depth=7.5, sides=3)
    tc = mark_tri('grey_pipe', tc)

    # angle=62 keeps all boxes/bars/rails/rungs (90 deg) razor sharp while smoothing 6-sided pipes/clamps (60 deg) & 12-sided tanks (36 deg)
    m.build('Body', M, root, angle=62)
    class _Obj:
        pass
    h = _Obj()
    h.m = m; h.s = s
    h.save = lambda: save('PlantTower', 'plant_tower')
    return h
