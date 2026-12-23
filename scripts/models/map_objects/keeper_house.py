"""keeper_house: small peeling white-plaster cottage with dark cobblestone plinth,
terracotta barrel-tile gable roof with real thickness, overhang, ridge cap,
12+12 rafter tails, 5+5 gable purlins, ochre stone-framed windows with projecting
sills and recessed louvered shutters, stone-framed recessed teal front door,
and recessed round louvered gable vents."""
import math
import numpy as np
from kit import *

def _swatch_paint(atlas, name, margin=0.06):
    """Uniform-scale swatch paint in the face's own plane (never stretched, no background)."""
    _, _, _, _, l, t, r, b = atlas.at[name]
    w, h = r - l, b - t
    ul, ur = l + w * margin, r - w * margin
    vt, vb = t + h * margin, b - h * margin
    sw, sh = max(ur - ul, 1.0), max(vb - vt, 1.0)
    def paint(pts, n=None):
        n = n or V((0, 0, 1))
        e = max((pts[i] - pts[i - 1] for i in range(len(pts))), key=lambda q: q.length).normalized()
        v = n.cross(e).normalized()
        xy = [(p.dot(e), p.dot(v)) for p in pts]
        (x0, y0), (x1, y1) = map(min, zip(*xy)), map(max, zip(*xy))
        dx, dy = max(x1 - x0, 1e-4), max(y1 - y0, 1e-4)
        k = min(sw / dx, sh / dy)
        cx_s, cy_s = (ul + ur) * 0.5, (vt + vb) * 0.5
        cx_p, cy_p = (x0 + x1) * 0.5, (y0 + y1) * 0.5
        return [atlas.uv(name, cx_s + (px - cx_p) * k, cy_s + (py - cy_p) * k) for px, py in xy]
    return paint

def _uniform_box_paint(atlas, name, margin=0.05):
    """Uniform-scale paint keeping u and v texel densities strictly 1:1 (never pulled long)."""
    _, _, _, _, l, t, r, b = atlas.at[name]
    w, h = r - l, b - t
    ul, ur = l + w * margin, r - w * margin
    vt, vb = t + h * margin, b - h * margin
    sw, sh = max(ur - ul, 1.0), max(vb - vt, 1.0)
    def paint(pts, n=None):
        n = n or V((0, 0, 1))
        e = V((1, 0, 0)) if abs(n.z) > 0.7 else V((-n.y, n.x, 0)).normalized()
        v = n.cross(e).normalized()
        if v.z < -0.5:
            v = -v
        xy = [(p.dot(e), p.dot(v)) for p in pts]
        (x0, y0), (x1, y1) = map(min, zip(*xy)), map(max, zip(*xy))
        dx, dy = max(x1 - x0, 1e-4), max(y1 - y0, 1e-4)
        # Rotate 90 deg inside swatch if face aspect opposes swatch aspect
        if (dx > dy) != (sw > sh) and abs(dx - dy) > 0.05:
            xy = [(y, x) for x, y in xy]
            x0, y0, x1, y1 = y0, x0, y1, x1
            dx, dy = dy, dx
        k = min(sw / dx, sh / dy)
        cx_s, cy_s = (ul + ur) * 0.5, (vt + vb) * 0.5
        cx_p, cy_p = (x0 + x1) * 0.5, (y0 + y1) * 0.5
        return [atlas.uv(name, cx_s + (px - cx_p) * k, cy_s + (py - cy_p) * k) for px, py in xy]
    return paint

def _interp_erase_x(img, x0, x1, y0, y1):
    """Safely fill [y0:y1, x0:x1] by interpolating horizontally from adjacent clean columns."""
    h, w = img.shape[:2]
    x0, x1 = max(0, int(x0)), min(w, int(x1))
    y0, y1 = max(0, int(y0)), min(h, int(y1))
    if x1 <= x0 or y1 <= y0:
        return
    has_l = x0 >= 2
    has_r = x1 <= w - 2
    if has_l and has_r:
        left = img[y0:y1, x0 - 2:x0].mean(1, keepdims=True)
        right = img[y0:y1, x1:x1 + 2].mean(1, keepdims=True)
        t = np.linspace(0.0, 1.0, x1 - x0, dtype=np.float32)[None, :, None]
        img[y0:y1, x0:x1] = left * (1.0 - t) + right * t
    elif has_r:
        img[y0:y1, x0:x1] = img[y0:y1, x1:x1 + 2].mean(1, keepdims=True)
    elif has_l:
        img[y0:y1, x0:x1] = img[y0:y1, x0 - 2:x0].mean(1, keepdims=True)

def _mirror_tile(patch, nx=1, ny=1):
    """Tile a small patch cleanly with mirrored edges so there are zero seams."""
    px = np.concatenate([patch, patch[:, ::-1]], 1) if nx > 1 else patch
    if nx > 2:
        px = np.tile(px, (1, (nx + 1) // 2, 1))[:, :patch.shape[1] * nx]
    py = np.concatenate([px, px[::-1, :]], 0) if ny > 1 else px
    if ny > 2:
        py = np.tile(py, ((ny + 1) // 2, 1, 1))[:patch.shape[0] * ny]
    return py

def keeper_house():
    """Build keeper_house. Origin: ground (z=0), middle of front wall (x=0, y=0)."""
    start()

    im_f = picture('buildings/keeper_house.webp')
    im_b = picture('buildings/keeper_house_back.webp')
    im_t = picture('buildings/keeper_house_top.webp')

    # Exact pixel scale: 899 px wide = 9.00 m -> 0.010011 m/px (height 499 px = 5.00 m!)
    ROOF_W_PX = 899.0
    s = 9.0 / ROOF_W_PX

    # Datum & wall dimensions (px)
    CX = 478.5
    G_Y = 762.0
    WALL_L = 57.0
    WALL_R = 900.0
    WALL_D = 428.0
    DC = WALL_D * 0.5  # 214.0

    # Roof & overhang (px) — matched closely to right gable & front eave clearances
    ROOF_L = 30.0
    ROOF_R = 929.0
    OVER_EAVE = 42.5
    EAVE_Y = 434.0
    RIDGE_TOP_Y = 262.0
    SLOPE_APEX_Y = 268.0
    SLOPE_DY_DD = 0.640  # at wall d=0: 405.0; at tip d=-42.5: 432.2 (tip bot ~443.7)
    ROOF_THICK = 11.5    # terracotta tile slab vertical thickness (~11.5 cm)
    FASCIA_H = 6.0       # dark brown wood fascia/bargeboard tucked cleanly beneath tiles

    def roof_top_y(d):
        return SLOPE_APEX_Y + abs(d - DC) * SLOPE_DY_DD

    # Plinth (dark cobblestone foot)
    PLINTH_TOP_Y = 713.0
    PLINTH_OUT = 4.5

    # Front/back windows (symmetrized at ±249.5 px -> within 0.5% of both drawings)
    WIN_W = 121.0
    WIN_OFF = 249.5
    F_WIN_Y0, F_WIN_Y1 = 493.0, 639.0
    F_JAMB_W = 16.0
    F_LINTEL_H = 18.0
    F_SILL_H = 22.0
    F_SILL_OUT_W = 11.0

    # Front door
    DOOR_W = 114.0
    DOOR_Y0, DOOR_Y1 = 487.0, 754.0
    DOOR_JAMB_W = 24.0
    DOOR_LINTEL_H = 25.0

    # Side gable windows (slightly lower than front per drawing)
    S_WIN_W = 122.0
    S_WIN_Y0, S_WIN_Y1 = 503.0, 643.0
    S_JAMB_W = 16.0
    S_LINTEL_H = 18.0
    S_SILL_H = 20.0
    S_SILL_OUT_W = 11.0

    # Round gable vents
    VENT_CY = 385.0
    VENT_R_IN = 21.0
    VENT_R_OUT = 31.0

    # Depths (px ≈ cm)
    FRAME_OUT = 4.0
    DOOR_FRAME_OUT = 4.5
    SILL_OUT = 9.0
    WIN_RECESS = 11.0
    DOOR_RECESS = 13.0

    # Rafters (12 front, 12 back) — nestled cleanly beneath sloped soffit (no sky gap!)
    RAFTER_XS = (62.0, 139.0, 216.5, 296.0, 373.5, 450.0, 529.0, 606.5, 684.5, 760.0, 830.0, 895.0)
    RAFTER_W = 16.0
    RAFTER_H = 18.0
    RAFTER_TOP_Y = 434.0
    RAFTER_EXT = 23.0

    # Gable purlins (5 right, 5 left)
    PURLIN_DS = (DC - 157.0, DC - 78.0, DC, DC + 78.0, DC + 157.0)
    PURLIN_W = 15.0
    PURLIN_H = 22.0
    PURLIN_EXT = 22.0

    def P(px, py, d):
        return V(((px - CX) * s, d * s, (G_Y - py) * s))

    # --- Build clean, flat-free wall and material crops for ONE 1024 atlas ---
    def _clean_stone_zone(img, x0, x1, y0, y1):
        """Replace painted frame/sill pixels strictly with clean adjacent plaster (no orange bleed)."""
        h, w = img.shape[:2]
        x0, x1 = max(2, int(x0)), min(w - 2, int(x1))
        y0, y1 = max(0, int(y0)), min(h, int(y1))
        if x1 <= x0 or y1 <= y0:
            return
        # Sample clean cream plaster strips well outside stone/shadow tips
        l_strip = img[y0:y1, max(0, x0 - 6):max(1, x0 - 1)]
        r_strip = img[y0:y1, min(w - 1, x1 + 1):min(w, x1 + 6)]
        left = np.median(l_strip, axis=1, keepdims=True)
        right = np.median(r_strip, axis=1, keepdims=True)
        t = np.linspace(0.0, 1.0, x1 - x0, dtype=np.float32)[None, :, None]
        img[y0:y1, x0:x1] = left * (1.0 - t) + right * t

    def _heal_sill_shadow(img, x0, x1, y0, y1):
        """Replace baked flat sill cast shadow with feathered vertically-mirrored real plaster from just below."""
        h, w = img.shape[:2]
        x0, x1 = max(0, int(x0)), min(w, int(x1))
        y0, y1 = max(0, int(y0)), min(h, int(y1))
        dy = y1 - y0
        if x1 <= x0 or dy <= 0 or y1 + dy >= h:
            return
        donor = img[y1:y1 + dy, x0:x1][::-1].copy()
        # Smooth feather along left, right, and bottom edges into surrounding real plaster
        fx = np.minimum(np.arange(x1 - x0), np.arange(x1 - x0)[::-1]) / 6.0
        fx = np.clip(fx, 0.0, 1.0)
        fy = np.clip(np.arange(dy)[::-1] / 5.0, 0.0, 1.0)
        alpha = (fx[None, :] * fy[:, None])[:, :, None]
        img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1.0 - alpha) + donor * alpha

    def clean_fb(src, x_start, has_door):
        w = src[434:714, x_start:900].copy()
        # Remove drawn rafter tails fully beneath eave (keep natural soft shadow)
        for rx in RAFTER_XS:
            _interp_erase_x(w, rx - x_start - 12, rx - x_start + 12, 0, 32)
        # Clean drawn stone frames/sills strictly beyond projecting stone tips (no orange streaks / tan slivers!)
        _clean_stone_zone(w, 140 - x_start, 328 - x_start, 470 - 434, 661 - 434)
        _clean_stone_zone(w, 642 - x_start, 828 - x_start, 470 - 434, 661 - 434)
        # Heal baked sill cast shadow with feathered real peeling plaster from directly below
        _heal_sill_shadow(w, 142 - x_start, 326 - x_start, 660 - 434, 675 - 434)
        _heal_sill_shadow(w, 644 - x_start, 826 - x_start, 660 - 434, 675 - 434)
        if has_door:
            _clean_stone_zone(w, 386 - x_start, 576 - x_start, 456 - 434, 714 - 434)
        return w

    fw = clean_fb(im_f, 57, True)
    bw = clean_fb(im_b, 58, False)

    def clean_gable(src):
        g = src[290:714, 1033:1461].copy()
        for pd in PURLIN_DS:
            y_roof = int(roof_top_y(pd) + ROOF_THICK - 290)
            _interp_erase_x(g, pd - 10, pd + 10, max(0, y_roof - 6), min(g.shape[0], y_roof + 32))
        # Clean behind round vent rim
        yy, xx = np.mgrid[0:g.shape[0], 0:g.shape[1]]
        ring = ((xx - 214) ** 2 + (yy - 95) ** 2) <= 32 ** 2
        if ring.any():
            g[ring] = g[85:105, 150:175].mean((0, 1))
        # Clean strictly beyond side window sill/frame tips + feathered plaster heal for cast shadow
        _clean_stone_zone(g, 1142 - 1033, 1348 - 1033, 480 - 290, 663 - 290)
        _heal_sill_shadow(g, 1144 - 1033, 1346 - 1033, 661 - 290, 675 - 290)
        return g

    rw = clean_gable(im_f)
    lw = clean_gable(im_b)

    roof_back = im_t[255:489, 318:1218].copy()
    roof_front = im_t[523:768, 318:1218].copy()
    ridge_strip = im_t[491:521, 318:1218].copy()
    tile_edge = _mirror_tile(im_f[396:414, 48:268].copy(), nx=2, ny=1)

    plinth_raw = im_f[717:757, 62:382].copy()
    # Non-mirrored multi-source stone swatches (eliminates butterfly symmetry on sills, lintels & jambs!)
    stone_tile = np.concatenate([
        im_f[645:656, 175:285],
        im_f[645:656, 674:784],
        im_b[645:656, 175:285],
        im_b[645:656, 674:784],
    ], axis=0).copy()  # 110x44 distinct ochre stone strips
    stone_sq = np.concatenate([
        im_f[500:680, 400:418],
        im_f[500:680, 545:563],
    ], axis=1).copy()  # 36x180 distinct left+right ashlar stone strips (zero mirror seam!)
    wood_tile = _mirror_tile(im_f[434:450, 134:145].copy(), nx=4, ny=3)  # ~44x48

    shutter_raw = im_f[497:635, 176:291].copy()
    door_raw = im_f[491:748, 427:537].copy()
    vent_raw = im_f[364:406, 1226:1268].copy()

    crops = {
        'roof_back':  (roof_back,    0, 0, roof_back.shape[1],   roof_back.shape[0],   0.85),
        'roof_front': (roof_front,   0, 0, roof_front.shape[1],  roof_front.shape[0],  0.85),
        'ridge':      (ridge_strip,  0, 0, ridge_strip.shape[1], ridge_strip.shape[0], 0.85),
        'front_wall': (fw,           0, 0, fw.shape[1],          fw.shape[0],          0.82),
        'back_wall':  (bw,           0, 0, bw.shape[1],          bw.shape[0],          0.82),
        'right_wall': (rw,           0, 0, rw.shape[1],          rw.shape[0],          0.85),
        'left_wall':  (lw,           0, 0, lw.shape[1],          lw.shape[0],          0.85),
        'plinth':     (plinth_raw,   0, 0, plinth_raw.shape[1],  plinth_raw.shape[0],  0.90),
        'stone':      (stone_tile,   0, 0, stone_tile.shape[1],  stone_tile.shape[0],  1.10),
        'stone_v':    (stone_sq,     0, 0, stone_sq.shape[1],    stone_sq.shape[0],    1.15),
        'wood':       (wood_tile,    0, 0, wood_tile.shape[1],   wood_tile.shape[0],   1.15),
        'tile_edge':  (tile_edge,    0, 0, tile_edge.shape[1],   tile_edge.shape[0],   0.95),
        'shutter':    (shutter_raw,  0, 0, shutter_raw.shape[1], shutter_raw.shape[0], 1.15),
        'door':       (door_raw,     0, 0, door_raw.shape[1],    door_raw.shape[0],    1.05),
        'vent':       (vent_raw,     0, 0, vent_raw.shape[1],    vent_raw.shape[0],    1.40),
    }
    for k, v in crops.items():
        assert np.isfinite(v[0]).all(), f'Non-finite pixel in crop {k}'
    masks = {k: np.ones(v[0].shape[:2], bool) for k, v in crops.items()}
    A = Atlas(crops, size=1024, keep=tuple(crops.keys()), masks=masks)
    M = material('KeeperHouse', A, metal=0.05)
    root = pivot('KeeperHouse', (0, 0, 0))
    m = Mesh(None)
    m.edge = 0.0

    # --- UV paint helpers ---
    p_stone = _uniform_box_paint(A, 'stone', 0.05)
    p_stone_v = _uniform_box_paint(A, 'stone_v', 0.06)
    p_wood = _swatch_paint(A, 'wood', 0.08)
    p_dark_wood = lambda pts, n=None: [A.uv('wood', 22, 24)] * len(pts)

    # Plinth paint: uniform texel density along full wall run (uses 320x40 strip proportionally)
    def p_plinth(pts, n=None):
        _, _, _, _, l, t, r, b = A.at['plinth']
        sw, sh = r - l, b - t
        if n and abs(n.z) > 0.7:
            return p_stone(pts, n)
        if n and abs(n.y) > 0.5:
            # Front/back plinth: repeat cleanly across 3.2 m chunks
            return [A.uv('plinth',
                l + ((p.x + 4.5) % 3.2) / 3.2 * (sw * 0.94) + sw * 0.03,
                t + min(max((PLINTH_TOP_Y - (G_Y - p.z / s)) * -1.0 / (G_Y - PLINTH_TOP_Y), 0.03), 0.97) * sh) for p in pts]
        return [A.uv('plinth',
            l + min(max(p.y / (WALL_D * s), 0.02), 0.98) * sw,
            t + min(max(((G_Y - p.z / s) - PLINTH_TOP_Y) / (G_Y - PLINTH_TOP_Y), 0.03), 0.97) * sh) for p in pts]

    # Safer plinth UV without wrapping across a single quad (avoids seam smear!)
    def p_plinth_seg(pts, n=None):
        _, _, _, _, l, t, r, b = A.at['plinth']
        sw, sh = r - l, b - t
        if n and abs(n.z) > 0.7:
            return p_stone(pts, n)
        axis_p = (lambda p: p.x) if (n and abs(n.y) > 0.5) else (lambda p: p.y)
        xs = [axis_p(p) for p in pts]
        x0, x1 = min(xs), max(xs)
        dx = max(x1 - x0, 1e-4)
        return [A.uv('plinth',
            l + (0.03 + 0.94 * (axis_p(p) - x0) / dx) * sw,
            t + min(max(((G_Y - p.z / s) - PLINTH_TOP_Y) / (G_Y - PLINTH_TOP_Y), 0.03), 0.97) * sh) for p in pts]

    # Tile edge paint aligned to the face's own slope tangent (zero leaning!)
    def p_tile_edge(pts, n=None):
        _, _, _, _, l, t, r, b = A.at['tile_edge']
        sw, sh = r - l, b - t
        n = n or V((0, -1, 0))
        # Use longest edge direction as u so sloped gable verge stays strictly square
        e = max((pts[i] - pts[i - 1] for i in range(len(pts))), key=lambda q: q.length).normalized()
        v = n.cross(e).normalized()
        xy = [(p.dot(e), p.dot(v)) for p in pts]
        (u0, v0), (u1, v1) = map(min, zip(*xy)), map(max, zip(*xy))
        du, dv = max(u1 - u0, 1e-4), max(v1 - v0, 1e-4)
        return [A.uv('tile_edge',
            l + (0.02 + 0.96 * (px - u0) / du) * sw,
            t + (0.12 + 0.76 * (py - v0) / dv) * sh) for px, py in xy]

    def p_front_wall(pts, n=None):
        return [A.uv('front_wall',
            min(max(CX + p.x / s - 57.0, 1.0), 842.0),
            min(max((G_Y - p.z / s) - 434.0, 1.0), 279.0)) for p in pts]

    def p_back_wall(pts, n=None):
        return [A.uv('back_wall',
            min(max(CX - p.x / s - 58.0, 1.0), 841.0),
            min(max((G_Y - p.z / s) - 434.0, 1.0), 279.0)) for p in pts]

    def p_right_wall(pts, n=None):
        return [A.uv('right_wall',
            min(max(p.y / s, 1.0), 427.0),
            min(max((G_Y - p.z / s) - 290.0, 1.0), 423.0)) for p in pts]

    def p_left_wall(pts, n=None):
        return [A.uv('left_wall',
            min(max(WALL_D - p.y / s, 1.0), 427.0),
            min(max((G_Y - p.z / s) - 290.0, 1.0), 423.0)) for p in pts]

    def p_shutter(x0, x1, y0, y1):
        _, _, _, _, l, t, r, b = A.at['shutter']
        sw, sh = r - l, b - t
        def paint(pts, n=None):
            if n and abs(n.x) > 0.7:
                return [A.uv('shutter',
                    l + min(max((p.y / s - x0) / max(x1 - x0, 1.0), 0.01), 0.99) * sw,
                    t + min(max(((G_Y - p.z / s) - y0) / max(y1 - y0, 1.0), 0.01), 0.99) * sh) for p in pts]
            flip = n and n.y > 0.5
            return [A.uv('shutter',
                l + min(max((((x1 - (CX + p.x / s)) if flip else ((CX + p.x / s) - x0))) / max(x1 - x0, 1.0), 0.01), 0.99) * sw,
                t + min(max(((G_Y - p.z / s) - y0) / max(y1 - y0, 1.0), 0.01), 0.99) * sh) for p in pts]
        return paint

    def p_door(px0, px1, py0, py1):
        _, _, _, _, l, t, r, b = A.at['door']
        sw, sh = r - l, b - t
        return lambda pts, n=None: [A.uv('door',
            l + min(max(((CX + p.x / s) - px0) / (px1 - px0), 0.01), 0.99) * sw,
            t + min(max(((G_Y - p.z / s) - py0) / (py1 - py0), 0.01), 0.99) * sh) for p in pts]

    def p_vent(d_center, y_center, rad):
        _, _, _, _, l, t, r, b = A.at['vent']
        vcx, vcy = (l + r) * 0.5, (t + b) * 0.5
        vr = min(r - l, b - t) * 0.47
        return lambda pts, n=None: [A.uv('vent',
            vcx + ((p.y / s - d_center) / rad) * vr,
            vcy + (((G_Y - p.z / s) - y_center) / rad) * vr) for p in pts]

    def p_roof_front(pts, n=None):
        _, _, _, _, l, t, r, b = A.at['roof_front']
        sw, sh = r - l, b - t
        return [A.uv('roof_front',
            l + min(max((CX + p.x / s - ROOF_L) / (ROOF_R - ROOF_L), 0.005), 0.995) * sw,
            t + min(max((DC - p.y / s) / (DC + OVER_EAVE), 0.005), 0.995) * sh) for p in pts]

    def p_roof_back(pts, n=None):
        _, _, _, _, l, t, r, b = A.at['roof_back']
        sw, sh = r - l, b - t
        return [A.uv('roof_back',
            l + min(max((CX + p.x / s - ROOF_L) / (ROOF_R - ROOF_L), 0.005), 0.995) * sw,
            t + min(max(((DC + OVER_EAVE) - (p.y / s - DC)) / (DC + OVER_EAVE), 0.005), 0.995) * sh) for p in pts]

    # Geometry helpers — strictly outward normals!
    def q_front(x0, x1, y0, y1, d, paint):
        m.face([P(x0, y1, d), P(x1, y1, d), P(x1, y0, d), P(x0, y0, d)], paint, True)

    def q_back(x0, x1, y0, y1, d, paint):
        m.face([P(x1, y1, d), P(x0, y1, d), P(x0, y0, d), P(x1, y0, d)], paint, True)

    def q_right(d0, d1, y0, y1, x, paint):
        m.face([P(x, y1, d0), P(x, y1, d1), P(x, y0, d1), P(x, y0, d0)], paint, True)

    def q_left(d0, d1, y0, y1, x, paint):
        m.face([P(x, y1, d1), P(x, y1, d0), P(x, y0, d0), P(x, y0, d1)], paint, True)

    def add_box(x0, x1, y0, y1, d0, d1, paint):
        m.box(P(x0, y1, d0), P(x1, y0, d1), paint)

    def wall_with_recesses_fb(is_front):
        """Watertight front/back wall with real grid-aligned cutouts (zero T-junctions!) and stone frames."""
        d_wall = 0.0 if is_front else WALL_D
        sgn = -1.0 if is_front else 1.0
        p_wall = p_front_wall if is_front else p_back_wall
        qf = q_front if is_front else q_back

        wl0 = CX - WIN_OFF - WIN_W * 0.5
        wl1 = CX - WIN_OFF + WIN_W * 0.5
        wr0 = CX + WIN_OFF - WIN_W * 0.5
        wr1 = CX + WIN_OFF + WIN_W * 0.5
        dr0 = CX - DOOR_W * 0.5
        dr1 = CX + DOOR_W * 0.5

        if is_front:
            xs = [WALL_L, wl0, wl1, dr0, dr1, wr0, wr1, WALL_R]
            ys = [EAVE_Y, DOOR_Y0, F_WIN_Y0, F_WIN_Y1, DOOR_Y1, G_Y]
            hole_cells = {(1, 2), (5, 2), (3, 1), (3, 2), (3, 3)}
            openings = [(wl0, wl1, F_WIN_Y0, F_WIN_Y1, False),
                        (wr0, wr1, F_WIN_Y0, F_WIN_Y1, False),
                        (dr0, dr1, DOOR_Y0, DOOR_Y1, True)]
        else:
            xs = [WALL_L, wl0, wl1, wr0, wr1, WALL_R]
            ys = [EAVE_Y, F_WIN_Y0, F_WIN_Y1, G_Y]
            hole_cells = {(1, 1), (3, 1)}
            openings = [(wl0, wl1, F_WIN_Y0, F_WIN_Y1, False),
                        (wr0, wr1, F_WIN_Y0, F_WIN_Y1, False)]

        # Dark wood upper frieze band from roof underside down to EAVE_Y (seals attic seamlessly!)
        y_eave_w = roof_top_y(0.0) + 6.0
        for ix in range(len(xs) - 1):
            qf(xs[ix], xs[ix + 1], y_eave_w, EAVE_Y, d_wall, p_dark_wood)

        for ix in range(len(xs) - 1):
            for iy in range(len(ys) - 1):
                if (ix, iy) not in hole_cells:
                    qf(xs[ix], xs[ix + 1], ys[iy], ys[iy + 1], d_wall, p_wall)

        # Recessed openings: outward normals pointing INTO cavity, split along ys (zero T-junctions!)
        for (ox0, ox1, oy0, oy1, is_door) in openings:
            rec = DOOR_RECESS if is_door else WIN_RECESS
            d_in = d_wall - sgn * rec
            d0, d1 = (d_wall, d_in) if is_front else (d_in, d_wall)

            ry_list = [oy0, F_WIN_Y0, F_WIN_Y1, oy1] if is_door else [oy0, oy1]
            for r0, r1 in zip(ry_list, ry_list[1:]):
                m.face([P(ox0, r1, d0), P(ox0, r1, d1), P(ox0, r0, d1), P(ox0, r0, d0)], p_stone_v, True)
                m.face([P(ox1, r1, d1), P(ox1, r1, d0), P(ox1, r0, d0), P(ox1, r0, d1)], p_stone_v, True)
            m.face([P(ox0, oy0, d1), P(ox1, oy0, d1), P(ox1, oy0, d0), P(ox0, oy0, d0)], p_stone, True)
            m.face([P(ox0, oy1, d0), P(ox1, oy1, d0), P(ox1, oy1, d1), P(ox0, oy1, d1)], p_stone, True)

            if is_door:
                qf(ox0, ox1, oy0, oy1, d_in, p_door(ox0, ox1, oy0, oy1))
                d_lo, d_hi = (d_wall + sgn * DOOR_FRAME_OUT, d_wall + 2.0) if is_front else (d_wall - 2.0, d_wall + sgn * DOOR_FRAME_OUT)
                # Clean non-overlapping masonry corners: jambs sit flush under lintel!
                add_box(ox0 - DOOR_JAMB_W, ox0 + 1.0, oy0, G_Y, d_lo, d_hi, p_stone_v)
                add_box(ox1 - 1.0, ox1 + DOOR_JAMB_W, oy0, G_Y, d_lo, d_hi, p_stone_v)
                add_box(ox0 - DOOR_JAMB_W, ox1 + DOOR_JAMB_W, oy0 - DOOR_LINTEL_H, oy0, d_lo, d_hi, p_stone)
                add_box(ox0, ox1, oy1, G_Y, d_wall - 1.5, d_in + 1.0, p_stone)
            else:
                qf(ox0, ox1, oy0, oy1, d_in, p_shutter(ox0, ox1, oy0, oy1))
                d_lo, d_hi = (d_wall + sgn * FRAME_OUT, d_wall + 2.0) if is_front else (d_wall - 2.0, d_wall + sgn * FRAME_OUT)
                s_lo, s_hi = (d_wall + sgn * SILL_OUT, d_wall + 2.0) if is_front else (d_wall - 2.0, d_wall + sgn * SILL_OUT)
                add_box(ox0 - F_JAMB_W, ox0 + 1.0, oy0, oy1, d_lo, d_hi, p_stone_v)
                add_box(ox1 - 1.0, ox1 + F_JAMB_W, oy0, oy1, d_lo, d_hi, p_stone_v)
                add_box(ox0 - F_JAMB_W, ox1 + F_JAMB_W, oy0 - F_LINTEL_H, oy0, d_lo, d_hi, p_stone)
                add_box(ox0 - F_JAMB_W - F_SILL_OUT_W, ox1 + F_JAMB_W + F_SILL_OUT_W, oy1, oy1 + F_SILL_H, s_lo, s_hi, p_stone)

        return xs

    def gable_wall_with_window_and_vent(is_right):
        """Watertight gable wall with grid-aligned window recess and proud round vent."""
        x_wall = WALL_R if is_right else WALL_L
        sgn = 1.0 if is_right else -1.0
        p_wall = p_right_wall if is_right else p_left_wall
        qs = q_right if is_right else q_left

        wd0, wd1 = DC - S_WIN_W * 0.5, DC + S_WIN_W * 0.5
        ds = [0.0, wd0, wd1, WALL_D]
        ys = [EAVE_Y, S_WIN_Y0, S_WIN_Y1, G_Y]
        for id_ in range(len(ds) - 1):
            for iy in range(len(ys) - 1):
                if not (id_ == 1 and iy == 1):
                    qs(ds[id_], ds[id_ + 1], ys[iy], ys[iy + 1], x_wall, p_wall)

        # Gable triangle cleanly meeting eave line (matching ds grid vertices!) & roof underside
        y_apex_wall = roof_top_y(DC) + 6.0
        y_eave_wall = roof_top_y(0.0) + 6.0
        tri = [P(x_wall, EAVE_Y, 0.0), P(x_wall, EAVE_Y, wd0), P(x_wall, EAVE_Y, wd1), P(x_wall, EAVE_Y, WALL_D),
               P(x_wall, y_eave_wall, WALL_D), P(x_wall, y_apex_wall, DC), P(x_wall, y_eave_wall, 0.0)]
        m.face(tri if is_right else tri[::-1], p_wall, True)

        # Window recess: outward normals pointing INTO cavity!
        x_in = x_wall - sgn * WIN_RECESS
        x0, x1 = (x_in, x_wall) if is_right else (x_wall, x_in)
        # Front reveal (+Y), Back reveal (-Y), Top reveal (-Z), Bottom reveal (+Z)
        m.face([P(x1, S_WIN_Y1, wd0), P(x0, S_WIN_Y1, wd0), P(x0, S_WIN_Y0, wd0), P(x1, S_WIN_Y0, wd0)], p_stone_v, True)
        m.face([P(x0, S_WIN_Y1, wd1), P(x1, S_WIN_Y1, wd1), P(x1, S_WIN_Y0, wd1), P(x0, S_WIN_Y0, wd1)], p_stone_v, True)
        m.face([P(x0, S_WIN_Y0, wd1), P(x1, S_WIN_Y0, wd1), P(x1, S_WIN_Y0, wd0), P(x0, S_WIN_Y0, wd0)], p_stone, True)
        m.face([P(x0, S_WIN_Y1, wd0), P(x1, S_WIN_Y1, wd0), P(x1, S_WIN_Y1, wd1), P(x0, S_WIN_Y1, wd1)], p_stone, True)
        qs(wd0, wd1, S_WIN_Y0, S_WIN_Y1, x_in, p_shutter(wd0, wd1, S_WIN_Y0, S_WIN_Y1))

        x_lo, x_hi = (x_wall - 2.0, x_wall + sgn * FRAME_OUT) if is_right else (x_wall + sgn * FRAME_OUT, x_wall + 2.0)
        sx_lo, sx_hi = (x_wall - 2.0, x_wall + sgn * SILL_OUT) if is_right else (x_wall + sgn * SILL_OUT, x_wall + 2.0)
        add_box(x_lo, x_hi, S_WIN_Y0, S_WIN_Y1, wd0 - S_JAMB_W, wd0 + 1.0, p_stone_v)
        add_box(x_lo, x_hi, S_WIN_Y0, S_WIN_Y1, wd1 - 1.0, wd1 + S_JAMB_W, p_stone_v)
        add_box(x_lo, x_hi, S_WIN_Y0 - S_LINTEL_H, S_WIN_Y0, wd0 - S_JAMB_W, wd1 + S_JAMB_W, p_stone)
        add_box(sx_lo, sx_hi, S_WIN_Y1, S_WIN_Y1 + S_SILL_H, wd0 - S_JAMB_W - S_SILL_OUT_W, wd1 + S_JAMB_W + S_SILL_OUT_W, p_stone)

        # Round gable vent: proud 12-sided stone rim + slightly proud recessed louvered disc (closed manifold)
        N_VENT = 12
        x_base = x_wall - sgn * 2.0
        x_rim = x_wall + sgn * 4.5
        x_disc = x_wall + sgn * 0.8
        ring_in_b, ring_out_b, ring_in_f, ring_out_f, disc_f, disc_b = [], [], [], [], [], []
        for i in range(N_VENT):
            ang = 2.0 * math.pi * i / N_VENT
            cd, cy = math.cos(ang), math.sin(ang)
            ring_in_b.append(P(x_base, VENT_CY + cy * VENT_R_IN, DC + cd * VENT_R_IN))
            ring_out_b.append(P(x_base, VENT_CY + cy * VENT_R_OUT, DC + cd * VENT_R_OUT))
            ring_in_f.append(P(x_rim, VENT_CY + cy * VENT_R_IN, DC + cd * VENT_R_IN))
            ring_out_f.append(P(x_rim, VENT_CY + cy * VENT_R_OUT, DC + cd * VENT_R_OUT))
            disc_f.append(P(x_disc, VENT_CY + cy * (VENT_R_IN + 1.0), DC + cd * (VENT_R_IN + 1.0)))
            disc_b.append(P(x_base, VENT_CY + cy * (VENT_R_IN + 1.0), DC + cd * (VENT_R_IN + 1.0)))
        for i in range(N_VENT):
            j = (i + 1) % N_VENT
            if is_right:
                m.face([ring_in_f[i], ring_in_f[j], ring_out_f[j], ring_out_f[i]], p_stone, True)
                m.face([ring_out_f[i], ring_out_f[j], ring_out_b[j], ring_out_b[i]], p_stone, False)
                m.face([ring_in_b[i], ring_in_b[j], ring_in_f[j], ring_in_f[i]], p_stone, False)
                m.face([ring_in_b[i], ring_out_b[i], ring_out_b[j], ring_in_b[j]], p_stone, True)
            else:
                m.face([ring_in_f[i], ring_out_f[i], ring_out_f[j], ring_in_f[j]], p_stone, True)
                m.face([ring_out_f[i], ring_out_b[i], ring_out_b[j], ring_out_f[j]], p_stone, False)
                m.face([ring_in_b[i], ring_in_f[i], ring_in_f[j], ring_in_b[j]], p_stone, False)
                m.face([ring_in_b[i], ring_in_b[j], ring_out_b[j], ring_out_b[i]], p_stone, True)
        m.face(disc_f[::-1] if is_right else disc_f, p_vent(DC, VENT_CY, VENT_R_IN + 1.0), True)
        m.face(disc_b if is_right else disc_b[::-1], p_dark_wood, True)
        return ds

    # 1. Build all four watertight walls sharing exact boundary vertices with floor & ceiling
    xs_f = wall_with_recesses_fb(True)
    xs_b = wall_with_recesses_fb(False)
    ds_r = gable_wall_with_window_and_vent(True)
    ds_l = gable_wall_with_window_and_vent(False)

    # Close bottom floor (-Z) and top eave ceiling (+Z) matching all wall boundary vertices (zero open edges!)
    floor_loop = ([P(x, G_Y, 0.0) for x in xs_f[:-1]]
                  + [P(WALL_R, G_Y, d) for d in ds_r[:-1]]
                  + [P(x, G_Y, WALL_D) for x in xs_b[::-1][:-1]]
                  + [P(WALL_L, G_Y, d) for d in ds_l[::-1][:-1]])
    m.face(floor_loop[::-1], p_dark_wood, True)

    # Close attic underside ceiling matching the gable triangles (outward normal up along roof underside)
    y_apex_w = roof_top_y(DC) + 6.0
    y_eave_w = roof_top_y(0.0) + 6.0
    # Front slope of inner roof closure
    m.face([P(x, y_eave_w, 0.0) for x in xs_f] + [P(WALL_R, y_apex_w, DC), P(WALL_L, y_apex_w, DC)], p_dark_wood, True)
    # Back slope of inner roof closure
    m.face([P(x, y_eave_w, WALL_D) for x in xs_b[::-1]] + [P(WALL_L, y_apex_w, DC), P(WALL_R, y_apex_w, DC)], p_dark_wood, True)

    # 2. Dark cobblestone plinth wrapping house (broken cleanly at front door stone jambs)
    dr_frame_l = CX - DOOR_W * 0.5 - DOOR_JAMB_W
    dr_frame_r = CX + DOOR_W * 0.5 + DOOR_JAMB_W
    # Split front/back plinths into ~2.8 m segments so cobblestone scale matches drawing!
    add_box(WALL_L - PLINTH_OUT, dr_frame_l + 1.5, PLINTH_TOP_Y, G_Y, -PLINTH_OUT, 2.0, p_plinth_seg)
    add_box(dr_frame_r - 1.5, WALL_R + PLINTH_OUT, PLINTH_TOP_Y, G_Y, -PLINTH_OUT, 2.0, p_plinth_seg)
    # Back plinth split in 3 clean equal chunks (~2.85 m each, zero seam stretching)
    bx_s = (WALL_L - PLINTH_OUT, WALL_L + 281.0, WALL_L + 562.0, WALL_R + PLINTH_OUT)
    for ba, bb in zip(bx_s, bx_s[1:]):
        add_box(ba, bb, PLINTH_TOP_Y, G_Y, WALL_D - 2.0, WALL_D + PLINTH_OUT, p_plinth_seg)
    add_box(WALL_L - PLINTH_OUT, WALL_L + 2.0, PLINTH_TOP_Y, G_Y, 0.0, WALL_D, p_plinth_seg)
    add_box(WALL_R - 2.0, WALL_R + PLINTH_OUT, PLINTH_TOP_Y, G_Y, 0.0, WALL_D, p_plinth_seg)

    # 3. Roof slabs (front & back pitched slabs with real thickness, overhang & tucked dark wood soffit)
    def add_roof_slope(is_front):
        d_apex = DC
        d_tip = -OVER_EAVE if is_front else WALL_D + OVER_EAVE
        y_apex_t = roof_top_y(d_apex)
        y_tip_t = roof_top_y(d_tip)
        y_apex_b = y_apex_t + ROOF_THICK
        y_tip_b = y_tip_t + ROOF_THICK

        d0, d1 = (d_tip, d_apex) if is_front else (d_apex, d_tip)
        y0t, y1t = (y_tip_t, y_apex_t) if is_front else (y_apex_t, y_tip_t)
        y0b, y1b = (y_tip_b, y_apex_b) if is_front else (y_apex_b, y_tip_b)
        p_top = p_roof_front if is_front else p_roof_back

        def rpaint(pts, n=None):
            if n and n.z > 0.35:
                return p_top(pts, n)
            if n and n.z < -0.35:
                return p_wood(pts, n)
            return p_tile_edge(pts, n)

        ring_l = [P(ROOF_L, y0t, d0), P(ROOF_L, y1t, d1), P(ROOF_L, y1b, d1), P(ROOF_L, y0b, d0)]
        ring_r = [P(ROOF_R, y0t, d0), P(ROOF_R, y1t, d1), P(ROOF_R, y1b, d1), P(ROOF_R, y0b, d0)]
        m.loft([ring_l, ring_r], rpaint, caps=True, closed=True, flat=True)

        # Dark brown wooden soffit/fascia board tucked cleanly inside tile edge
        fy0t, fy1t = y0b - 1.5, y1b - 1.5
        fy0b, fy1b = y0b + FASCIA_H, y1b + FASCIA_H
        fd0 = d0 + (4.5 if is_front else -4.5)
        fd1 = d1
        fr_l = [P(ROOF_L + 3.0, fy0t, fd0), P(ROOF_L + 3.0, fy1t, fd1), P(ROOF_L + 3.0, fy1b, fd1), P(ROOF_L + 3.0, fy0b, fd0)]
        fr_r = [P(ROOF_R - 3.0, fy0t, fd0), P(ROOF_R - 3.0, fy1t, fd1), P(ROOF_R - 3.0, fy1b, fd1), P(ROOF_R - 3.0, fy0b, fd0)]
        m.loft([fr_l, fr_r], p_wood, caps=True, closed=True, flat=True)

    add_roof_slope(True)
    add_roof_slope(False)

    # 4. Rounded terracotta ridge cap with ARC-LENGTH UV mapping (zero stretching on flanks!)
    ridge_prof = [
        (DC - 16.0, SLOPE_APEX_Y + 13.0),
        (DC - 13.0, RIDGE_TOP_Y + 5.0),
        (DC - 6.0,  RIDGE_TOP_Y + 0.5),
        (DC + 6.0,  RIDGE_TOP_Y + 0.5),
        (DC + 13.0, RIDGE_TOP_Y + 5.0),
        (DC + 16.0, SLOPE_APEX_Y + 13.0),
    ]
    arc = [0.0]
    for i in range(1, len(ridge_prof)):
        arc.append(arc[-1] + math.hypot(ridge_prof[i][0] - ridge_prof[i - 1][0], ridge_prof[i][1] - ridge_prof[i - 1][1]))
    arc_total = arc[-1]
    _, _, _, _, rl, rt, rr, rb = A.at['ridge']
    rsw, rsh = rr - rl, rb - rt

    # Build ridge loft explicitly so each segment gets exact arc-length v coordinate
    pts_l = [P(ROOF_L - 0.5, py, d) for d, py in ridge_prof]
    pts_r = [P(ROOF_R + 0.5, py, d) for d, py in ridge_prof]
    for i in range(len(ridge_prof) - 1):
        v0 = rt + (0.04 + 0.92 * arc[i] / arc_total) * rsh
        v1 = rt + (0.04 + 0.92 * arc[i + 1] / arc_total) * rsh
        m.face([pts_l[i], pts_r[i], pts_r[i + 1], pts_l[i + 1]],
               lambda pts, n=None, a=v0, b=v1: [A.uv('ridge', rl + 0.01 * rsw, a), A.uv('ridge', rr - 0.01 * rsw, a),
                                                A.uv('ridge', rr - 0.01 * rsw, b), A.uv('ridge', rl + 0.01 * rsw, b)], False)
    # Close underside + both ends of ridge cap (watertight manifold)
    m.face([pts_l[-1], pts_r[-1], pts_r[0], pts_l[0]], p_dark_wood, True)
    m.face(pts_l, p_tile_edge, True)
    m.face(pts_r[::-1], p_tile_edge, True)

    # 5. Front & Back rafter tails (12 sloped beam ends under each eave — tucked tightly into soffit, ZERO sky gap!)
    for rx in RAFTER_XS:
        xa, xb = rx - RAFTER_W * 0.5, rx + RAFTER_W * 0.5
        y_bot = RAFTER_TOP_Y + RAFTER_H
        # Front rafter: top tracks roof underside slope from wall face (d=2.5) to tip (d=-RAFTER_EXT)
        yf_in_top = roof_top_y(0.0) + ROOF_THICK - 1.0
        yf_out_top = roof_top_y(-RAFTER_EXT) + ROOF_THICK - 1.0
        rl_f = [P(xa, yf_out_top, -RAFTER_EXT), P(xa, yf_in_top, 2.5), P(xa, y_bot, 2.5), P(xa, y_bot, -RAFTER_EXT)]
        rr_f = [P(xb, yf_out_top, -RAFTER_EXT), P(xb, yf_in_top, 2.5), P(xb, y_bot, 2.5), P(xb, y_bot, -RAFTER_EXT)]
        m.loft([rl_f, rr_f], p_wood, caps=True, closed=True, flat=True)
        # Back rafter
        yb_in_top = roof_top_y(WALL_D) + ROOF_THICK - 1.0
        yb_out_top = roof_top_y(WALL_D + RAFTER_EXT) + ROOF_THICK - 1.0
        rl_b = [P(xa, yb_in_top, WALL_D - 2.5), P(xa, yb_out_top, WALL_D + RAFTER_EXT), P(xa, y_bot, WALL_D + RAFTER_EXT), P(xa, y_bot, WALL_D - 2.5)]
        rr_b = [P(xb, yb_in_top, WALL_D - 2.5), P(xb, yb_out_top, WALL_D + RAFTER_EXT), P(xb, y_bot, WALL_D + RAFTER_EXT), P(xb, y_bot, WALL_D - 2.5)]
        m.loft([rl_b, rr_b], p_wood, caps=True, closed=True, flat=True)

    # 6. Gable purlin beam ends (5 projecting timber ends on RIGHT and 5 on LEFT)
    for pd in PURLIN_DS:
        py_top = roof_top_y(pd) + ROOF_THICK + 3.0
        add_box(WALL_R - 2.5, WALL_R + PURLIN_EXT, py_top, py_top + PURLIN_H, pd - PURLIN_W * 0.5, pd + PURLIN_W * 0.5, p_wood)
        add_box(WALL_L - PURLIN_EXT, WALL_L + 2.5, py_top, py_top + PURLIN_H, pd - PURLIN_W * 0.5, pd + PURLIN_W * 0.5, p_wood)

    m.build('Body', M, root)

    c = Mesh(lambda pts, n: [(0, 0)] * len(pts))
    c.box(P(WALL_L - 5.0, G_Y, -5.0), P(WALL_R + 5.0, RIDGE_TOP_Y, WALL_D + 5.0))
    c.build('Solid1-convcolonly', M, root)

    class _Obj:
        pass
    h = _Obj()
    h.m = m
    h.s = s
    h.save = lambda: save('KeeperHouse', 'keeper_house')
    return h
