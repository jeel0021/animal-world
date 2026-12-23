"""tower_spire: tall dark-blue glass skyscraper with slanted glass roof, real
raised roof frame and divider bars, projecting corner posts and 24 floor bars,
and recessed front double entrance and back service door."""
import math
import numpy as np
from kit import *

def _load_rgb(rel_path):
    return picture(rel_path)

def _resize_rgb(img, out_h, out_w):
    """Box/linear resample of HxWx3 float array to (out_h, out_w, 3)."""
    def axis(a, n):
        m = a.shape[0]
        e = np.linspace(0, m, n + 1)
        c = np.concatenate([np.zeros((1,) + a.shape[1:], np.float64), np.cumsum(a, 0, dtype=np.float64)])
        i = np.minimum(e.astype(int), m - 1)
        f = (e - i).reshape((-1,) + (1,) * (a.ndim - 1))
        at = c[i] * (1 - f) + c[i + 1] * f
        return np.diff(at, axis=0) * n / m
    return np.clip(axis(axis(img, out_h).swapaxes(0, 1), out_w).swapaxes(0, 1), 0, 1).astype(np.float32)

def _fill_above_slope(img, v_bars, y_top, y_bot, y_left, y_right, bays, bay_w, out_h, bar_rgb):
    """Extract a sloped crown wall cleanly using the measured VB_* mullion positions:
    sample strictly below the angled dark coping line (lowest corner of each bay + margin),
    mask out any non-sky pixel, borrow sky texture from adjacent bay when the short corner
    is too narrow, and draw dead-straight mullions aligned with the office bays below."""
    out_w = bays * bay_w
    out = np.zeros((out_h, out_w, 3), np.float32)
    bays_raw = []
    for b in range(bays):
        sx0 = int(round(v_bars[b])) + (5 if b == 0 else 4)
        sx1 = max(sx0 + 4, int(round(v_bars[b + 1])) - (6 if b == bays - 1 else 4))
        t0, t1 = b / bays, (b + 1) / bays
        y_s0 = y_left + (y_right - y_left) * t0
        y_s1 = y_left + (y_right - y_left) * t1
        # Start strictly BELOW the lowest edge of the dark coping inside this bay
        y_safe = int(math.ceil(max(y_s0, y_s1))) + 10
        if y_bot - y_safe >= 18:
            col_patch = img[y_safe:y_bot, sx0:sx1].copy()
            # Keep only genuine sky-blue glass pixels (drop any black rim or grey mullion pixel)
            is_sky = ((col_patch[:, :, 2] - col_patch[:, :, 0]) > 0.14) & (col_patch.mean(2) > 0.18) & (col_patch.mean(2) < 0.72)
            if is_sky.mean() > 0.60:
                col_med = np.median(col_patch[is_sky], axis=0)
                col_patch[~is_sky] = col_med
                bays_raw.append(col_patch)
                continue
        bays_raw.append(None)

    # For very short corner bays, smoothly borrow from the nearest valid sky-blue bay
    valid_idxs = [i for i, p in enumerate(bays_raw) if p is not None]
    for b in range(bays):
        col_patch = bays_raw[b]
        if col_patch is None:
            near_i = min(valid_idxs, key=lambda i: abs(i - b))
            col_patch = bays_raw[near_i].copy()[:, ::-1]
        h_valid = col_patch.shape[0]
        full_h = max(h_valid, y_bot - y_top)
        if h_valid < full_h:
            need = full_h - h_valid
            # Mirror gently upward using clean interior rows only
            ext = np.flip(col_patch[:min(need, h_valid)], axis=0)
            while ext.shape[0] < need:
                ext = np.vstack([ext, np.flip(ext, axis=0)])
            col_patch = np.vstack([ext[:need], col_patch])
        out[:, b * bay_w:(b + 1) * bay_w] = _resize_rgb(col_patch, out_h, bay_w)

    for b in range(1, bays):
        cx = b * bay_w
        out[:, max(0, cx - 1):min(out_w, cx + 1)] = bar_rgb
        if cx - 2 >= 0:
            out[:, cx - 2] = out[:, cx - 2] * 0.72 + bar_rgb * 0.14
        if cx + 1 < out_w:
            out[:, cx + 1] = out[:, cx + 1] * 0.72 + bar_rgb * 0.14
    return out

def _build_glass_wall(img, v_bars, h_bars, bays, bay_w, out_h, bar_rgb):
    """Extract all 25 office floors x bays into a razor-sharp pixel-exact straight grid.
    Each floor preserves its exact proportional height to match the real 3D floor bars."""
    n_floors = len(h_bars) - 1
    y0, y1 = h_bars[0], h_bars[-1]
    out_w = bays * bay_w
    out = np.zeros((out_h, out_w, 3), np.float32)
    row_edges = [int(round((y - y0) / (y1 - y0) * out_h)) for y in h_bars]
    for r in range(n_floors):
        sy0 = int(round(h_bars[r])) + 3
        sy1 = max(sy0 + 4, int(round(h_bars[r + 1])) - 2)
        dy0, dy1 = row_edges[r], max(row_edges[r] + 2, row_edges[r + 1])
        for c in range(bays):
            sx0 = int(round(v_bars[c])) + (7 if c == 0 else 3)
            sx1 = max(sx0 + 4, int(round(v_bars[c + 1])) - (7 if c == bays - 1 else 3))
            cell = img[sy0:sy1, sx0:sx1].copy()
            is_blue = ((cell[:, :, 2] - cell[:, :, 0]) > 0.10) & (cell.mean(2) < 0.55)
            if is_blue.any():
                med = np.median(cell[is_blue], axis=0)
                cell[~is_blue] = med
            pane = _resize_rgb(cell, dy1 - dy0, bay_w)
            out[dy0:dy1, c * bay_w:(c + 1) * bay_w] = pane
    # Crisp, dead-straight 2-px vertical mullions aligned strictly at bay boundaries
    for c in range(1, bays):
        cx = c * bay_w
        out[:, cx - 1:cx + 1] = bar_rgb
        out[:, cx - 2] *= 0.76
        out[:, cx + 1] *= 0.76
    return out

def _build_lobby(img, v_bars, y_top, y_bot, bays, bay_w, out_h, bar_rgb, clean_center=False):
    """Lobby glass curtain wall kept at high sharpness, aligned with the exact same bay columns.
    When clean_center=True, replace any flat painted door inside bays 3 & 4 with clean warm-lit
    lobby interior glass from bay 2 & bay 5 so nothing shows twice behind the recessed 3D door."""
    out_w = bays * bay_w
    out = np.zeros((out_h, out_w, 3), np.float32)
    for c in range(bays):
        sx0 = int(round(v_bars[c])) + (4 if c == 0 else 2)
        sx1 = max(sx0 + 4, int(round(v_bars[c + 1])) - (4 if c == bays - 1 else 2))
        patch = img[y_top:y_bot, sx0:sx1].copy()
        out[:, c * bay_w:(c + 1) * bay_w] = _resize_rgb(patch, out_h, bay_w)
    if clean_center and bays == 8:
        # Mirror adjacent clean glass bays cleanly into center bays (3 & 4) below door header
        left_clean = out[:, 2 * bay_w:3 * bay_w].copy()
        right_clean = out[:, 5 * bay_w:6 * bay_w].copy()
        out[:, 3 * bay_w:4 * bay_w] = left_clean[:, ::-1]
        out[:, 4 * bay_w:5 * bay_w] = right_clean[:, ::-1]
    for c in range(1, bays):
        cx = c * bay_w
        out[:, cx - 1:cx + 1] = bar_rgb
    return out

def _build_roof_top(top_img):
    """Rotate top view 90 deg CCW so bright sky high edge aligns with -X (high roof edge).
    Strip all 6 original white bars completely so only the 6 real 3D steel bars show (no double bars)."""
    inner = top_img[61:961, 265:1271].copy()
    rot = np.rot90(inner, k=1)  # (1006, 900, 3): left=bright(high), right=dark(low)
    # Measured bar centers in rot: [141, 268.5, 391.5, 515.5, 639.5, 766]
    bar_c = [0, 141, 268, 392, 516, 640, 766, 900]
    out_w, out_h = 266, 220
    out = np.zeros((out_h, out_w, 3), np.float32)
    edges = np.linspace(0, out_w, 8).round().astype(int)
    for i in range(7):
        bx0 = bar_c[i] + (10 if i > 0 else 4)
        bx1 = bar_c[i + 1] - (10 if i < 6 else 4)
        patch = rot[12:-12, bx0:bx1].copy()
        out[:, edges[i]:edges[i + 1]] = _resize_rgb(patch, out_h, edges[i + 1] - edges[i])
    return out

class _PackedAtlas:
    """Manual 1024x1024 shelf-packed atlas with PAD=5 bleed and explicit material mask."""
    def __init__(self, patches, size=1024, pad=5):
        self.size = size
        self.pad = pad
        self.rgb = np.full((size, size, 3), 0.35, np.float32)
        self.ground = np.zeros((size, size), bool)
        self.alpha = False
        self.at = {}
        self.rough = np.full((size, size), 0.38, np.float32)
        self.metal = np.full((size, size), 0.35, np.float32)

        for name, (img, x, y, r_val, m_val) in patches.items():
            h, w = img.shape[:2]
            assert x >= pad and y >= pad and x + w + pad <= size and y + h + pad <= size, (
                f'Atlas overflow for {name}: ({x},{y}) size {w}x{h} in {size}')
            padded = np.pad(img, ((pad, pad), (pad, pad), (0, 0)), 'edge')
            self.rgb[y - pad:y + h + pad, x - pad:x + w + pad] = padded
            self.rough[y - pad:y + h + pad, x - pad:x + w + pad] = r_val
            self.metal[y - pad:y + h + pad, x - pad:x + w + pad] = m_val
            self.at[name] = (x, y, 1.0, 1.0, 0, 0, w, h)
        import kit
        kit.ATLAS = self
        print(f'ATLAS {len(patches)} crisp patches packed in {size}x{size}')

    def uv(self, name, u01, v01):
        """Map normalized (u01 in 0..1 left->right, v01 in 0..1 top->bottom) strictly inside patch."""
        x, y, _, _, _, _, w, h = self.at[name]
        px = x + 0.5 + min(max(u01, 0.0), 1.0) * (w - 1.0)
        py = y + 0.5 + min(max(v01, 0.0), 1.0) * (h - 1.0)
        return px / self.size, 1.0 - py / self.size

    def image(self, name, rgb, srgb):
        im = bpy.data.images.new(name, self.size, self.size, alpha=False)
        im.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'
        a = np.ones((self.size, self.size, 4), np.float32)
        a[..., :3] = np.clip(rgb, 0, 1)[::-1]
        im.pixels.foreach_set(a.ravel())
        im.pack()
        return im

    def mask(self, metal=0.55):
        return np.stack([self.rough, self.metal, np.ones_like(self.rough)], 2)

def _solid_box(root, mat, name, lo, hi):
    c = Mesh(lambda pts, n: [(0, 0)] * len(pts))
    c.box(lo, hi)
    c.build(name + '-convcolonly', mat, root)

def tower_spire():
    """Tall dark-blue glass skyscraper (~95 m tall, 28 m wide, 25.6 m deep).
    Origin: ground center of front wall (x=0, y=0, z=0), front facing -Y."""
    start()

    img_fr = _load_rgb('buildings/tower_spire.webp')
    img_bl = _load_rgb('buildings/tower_spire_back.webp')
    img_top = _load_rgb('buildings/tower_spire_top.webp')

    # Uniform scale across all views (H = 95 m per Batch 18)
    TOP_HIGH = 20.0   # left corner peak (front 20, back 16, sides 29)
    TOP_LOW  = 117.0  # right corner low edge (front 117, back 114)
    BOT      = 1007.0 # ground baseline in front, right, back, left
    H        = 95.0
    s        = H / (BOT - TOP_HIGH)  # 0.096251 m/px

    # Balanced footprint: within 1.75% of ALL FIVE drawings (front 290, back 287, right/left 270, top ratio 1.113)
    W_PX  = 291.0
    D_PX  = 266.0
    HW_PX = W_PX / 2.0  # 145.5 px

    # Measured vertical bar centres (8 bays front/back, 7 bays right/left)
    VB_FRONT = [295.5, 334.0, 368.5, 402.5, 437.0, 471.0, 505.5, 539.0, 576.5]
    VB_RIGHT = [975.5, 1016.5, 1053.5, 1090.5, 1127.5, 1163.5, 1199.5, 1237.0]
    VB_BACK  = [297.0, 333.5, 368.0, 401.5, 436.0, 470.0, 503.5, 538.0, 575.0]
    VB_LEFT  = [975.5, 1016.5, 1053.5, 1090.0, 1127.0, 1163.0, 1199.5, 1237.5]

    # Measured horizontal floor bar rows (25 office floors: crown-base 123 -> lobby-top 909.5)
    H_BARS = [
        123.0, 158.5, 190.5, 222.5, 255.0, 287.5, 320.0, 351.5, 382.5, 414.0,
        444.5, 476.0, 507.5, 538.5, 569.5, 601.0, 632.0, 663.0, 694.5, 725.5,
        756.5, 787.0, 818.0, 848.5, 879.0, 909.5,
    ]
    Y_CROWN = H_BARS[0]   # 123.0
    Y_LOBBY = H_BARS[-1]  # 909.5

    # Clean smooth architectural silver-grey steel (joint-free, zero horizontal banding)
    steel_base = np.median(img_fr[485:508, 295:299].reshape(-1, 3), axis=0).astype(np.float32) * 0.85
    rng = np.random.default_rng(7)
    grain = rng.normal(0.0, 0.006, (112, 112, 1)).astype(np.float32)
    steel_patch = np.clip(steel_base[None, None, :] + grain, 0, 1)
    bar_rgb = np.array([0.64, 0.66, 0.68], np.float32)
    jamb_patch = np.full((64, 64, 3), steel_base * 0.88, np.float32)
    yy = np.linspace(0.95, 1.03, 64, dtype=np.float32)[:, None, None]
    jamb_patch = np.clip(jamb_patch * yy, 0, 1)

    # Crisp pixel-exact office glass sheets (25 floors proportional inside 550 px; 30 px/bay exact!)
    BAY_W, GLASS_H = 30, 550
    g_front = _build_glass_wall(img_fr, VB_FRONT, H_BARS, 8, BAY_W, GLASS_H, bar_rgb)
    g_right = _build_glass_wall(img_fr, VB_RIGHT, H_BARS, 7, BAY_W, GLASS_H, bar_rgb)
    g_back  = _build_glass_wall(img_bl, VB_BACK,  H_BARS, 8, BAY_W, GLASS_H, bar_rgb)
    g_left  = _build_glass_wall(img_bl, VB_LEFT,  H_BARS, 7, BAY_W, GLASS_H, bar_rgb)

    # Crisp lobbies (full 1:1 original height). Front & back centre bays cleaned so NO painted door shows twice!
    l_front = _build_lobby(img_fr, VB_FRONT, 912, 1002, 8, BAY_W, 92, bar_rgb, clean_center=True)
    l_right = _build_lobby(img_fr, VB_RIGHT, 912, 1002, 7, BAY_W, 92, bar_rgb, clean_center=False)
    l_back  = _build_lobby(img_bl, VB_BACK,  912, 1002, 8, BAY_W, 92, bar_rgb, clean_center=True)
    l_left  = _build_lobby(img_bl, VB_LEFT,  912, 1002, 7, BAY_W, 92, bar_rgb, clean_center=False)

    # Crisp sky-blue crowns using exact measured VB_* bars (y_bot=114 avoids bottom frame bar entirely!)
    c_front = _fill_above_slope(img_fr, VB_FRONT, 20, 114, 20, 117, 8, BAY_W, 96, bar_rgb)
    c_back  = _fill_above_slope(img_bl, VB_BACK,  16, 114, 114, 16, 8, BAY_W, 96, bar_rgb)
    c_left  = _fill_above_slope(img_bl, VB_LEFT,  36, 114, 36, 36,  7, BAY_W, 96, bar_rgb)

    # Crisp roof glass (rotated 90 deg CCW, zero original white bar residue!)
    roof_img = _build_roof_top(img_top)

    # Crisp door crops (front double glass entrance door & back steel service door)
    door_front_img = _resize_rgb(img_fr[940:1006, 405:470], 162, 152)
    door_back_img  = _resize_rgb(img_bl[929:1006, 420:467], 178, 116)

    patches = {
        'g_front':    (g_front,        5,   5, 0.14, 0.12),
        'g_right':    (g_right,      257,   5, 0.14, 0.12),
        'g_back':     (g_back,       479,   5, 0.14, 0.12),
        'g_left':     (g_left,       731,   5, 0.14, 0.12),

        'l_front':    (l_front,        5, 568, 0.18, 0.08),
        'l_right':    (l_right,      257, 568, 0.18, 0.08),
        'l_back':     (l_back,       479, 568, 0.18, 0.08),
        'l_left':     (l_left,       731, 568, 0.18, 0.08),

        'c_front':    (c_front,        5, 673, 0.12, 0.12),
        'c_back':     (c_back,       257, 673, 0.12, 0.12),
        'c_left':     (c_left,       509, 673, 0.12, 0.12),

        'roof':       (roof_img,       5, 784, 0.12, 0.12),
        'door_front': (door_front_img, 285, 784, 0.18, 0.22),
        'door_back':  (door_back_img,  450, 784, 0.42, 0.58),
        'steel':      (steel_patch,    580, 784, 0.38, 0.50),
        'jamb':       (jamb_patch,     706, 784, 0.44, 0.45),
    }
    A = _PackedAtlas(patches, size=1024, pad=5)
    M = material('TowerSpire', A, metal=0.45)
    root = pivot('TowerSpire', (0, 0, 0))
    m = Mesh(None)
    m.edge = 0.0

    def P(x_px, y_px, d_px):
        return V((x_px * s, d_px * s, (BOT - y_px) * s))

    def y_roof(x_px):
        t = (x_px + HW_PX) / W_PX
        return TOP_HIGH + (TOP_LOW - TOP_HIGH) * t

    def uv_rect(patch, x0, x1, y0, y1, flip_u=False):
        def paint(pts, n=None):
            out = []
            for p in pts:
                xp = p.x / s if abs(n.y) > 0.5 else p.y / s
                yp = BOT - p.z / s
                u = (xp - x0) / max(x1 - x0, 1e-4)
                if flip_u:
                    u = 1.0 - u
                v = (yp - y0) / max(y1 - y0, 1e-4)
                out.append(A.uv(patch, u, v))
            return out
        return paint

    def uv_patch_plain(patch):
        def paint(pts, n=None):
            n = n or V((0, 0, 1))
            if abs(n.z) > 0.7:
                e = V((1, 0, 0))
            else:
                e = max((pts[i] - pts[i - 1] for i in range(len(pts))), key=lambda q: q.length).normalized()
            v = n.cross(e).normalized()
            xy = [(p.dot(e), p.dot(v)) for p in pts]
            (x0, y0), (x1, y1) = map(min, zip(*xy)), map(max, zip(*xy))
            span = max(x1 - x0, y1 - y0, 0.5)
            return [A.uv(patch, 0.08 + 0.84 * (px - x0) / span, 0.08 + 0.84 * (py - y0) / span) for px, py in xy]
        return paint

    p_steel = uv_patch_plain('steel')
    p_jamb  = uv_patch_plain('jamb')

    def mark_tri(label, prev):
        cur = sum(max(0, len(f) - 2) for f in m.f)
        print(f'  PART {label:16s}: {cur - prev:4d} tris (total {cur:4d})')
        return cur

    # Key structural dimensions (in px)
    HW = HW_PX           # 145.5
    DP = D_PX            # 266.0
    POST_W = 7.0         # corner post width (~0.67 m)
    POST_OUT = 2.0       # how far corner post stands out past glass wall (~0.19 m)
    WALL_X0, WALL_X1 = -HW + POST_OUT, HW - POST_OUT
    WALL_Y0, WALL_Y1 = POST_OUT, DP - POST_OUT
    FRAME_H = 8.0        # roof coping frame thickness vertically (px)
    FRAME_W = 8.5        # roof coping frame width horizontally (px)
    ROOF_DROP = 4.5      # glass roof sits recessed 4.5 px (~0.43 m) below coping top
    inner_x0, inner_x1 = -HW + FRAME_W, HW - FRAME_W
    inner_d0, inner_d1 = FRAME_W - 0.5, DP - FRAME_W + 0.5

    def qface(pts, paint):
        m.face(pts, paint, flat=True)

    tc = 0
    # 1. Main tower glass shell + recessed entrance & back doors (aligned to exact center lobby bay)
    DF_X0, DF_X1, DF_Y0, DF_REC = -34.25, 34.25, 941.0, 6.2   # front double door, exact center bay, recessed 0.60 m
    DB_X0, DB_X1, DB_Y0, DB_REC = -23.5, 23.5, 930.0, 6.2     # back service door, centered, recessed 0.60 m

    # Bottom cap (z=0, facing -Z)
    qface([P(WALL_X0, BOT, WALL_Y0), P(WALL_X0, BOT, WALL_Y1), P(WALL_X1, BOT, WALL_Y1), P(WALL_X1, BOT, WALL_Y0)], p_jamb)

    # Front wall (y = WALL_Y0, facing -Y)
    p_cf = uv_rect('c_front', WALL_X0, WALL_X1, TOP_HIGH, Y_CROWN, flip_u=False)
    p_gf = uv_rect('g_front', WALL_X0, WALL_X1, Y_CROWN, Y_LOBBY, flip_u=False)
    p_lf = uv_rect('l_front', WALL_X0, WALL_X1, Y_LOBBY, BOT, flip_u=False)
    qface([P(WALL_X0, Y_CROWN, WALL_Y0), P(WALL_X1, Y_CROWN, WALL_Y0), P(WALL_X1, y_roof(WALL_X1) + ROOF_DROP, WALL_Y0), P(WALL_X0, y_roof(WALL_X0) + ROOF_DROP, WALL_Y0)], p_cf)
    qface([P(WALL_X0, Y_LOBBY, WALL_Y0), P(WALL_X1, Y_LOBBY, WALL_Y0), P(WALL_X1, Y_CROWN, WALL_Y0), P(WALL_X0, Y_CROWN, WALL_Y0)], p_gf)
    qface([P(WALL_X0, DF_Y0, WALL_Y0), P(WALL_X1, DF_Y0, WALL_Y0), P(WALL_X1, Y_LOBBY, WALL_Y0), P(WALL_X0, Y_LOBBY, WALL_Y0)], p_lf)
    qface([P(WALL_X0, BOT, WALL_Y0), P(DF_X0, BOT, WALL_Y0), P(DF_X0, DF_Y0, WALL_Y0), P(WALL_X0, DF_Y0, WALL_Y0)], p_lf)
    qface([P(DF_X1, BOT, WALL_Y0), P(WALL_X1, BOT, WALL_Y0), P(WALL_X1, DF_Y0, WALL_Y0), P(DF_X1, DF_Y0, WALL_Y0)], p_lf)
    dfr = WALL_Y0 + DF_REC
    qface([P(DF_X0, BOT, WALL_Y0), P(DF_X0, BOT, dfr), P(DF_X0, DF_Y0, dfr), P(DF_X0, DF_Y0, WALL_Y0)], p_steel)
    qface([P(DF_X1, BOT, dfr), P(DF_X1, BOT, WALL_Y0), P(DF_X1, DF_Y0, WALL_Y0), P(DF_X1, DF_Y0, dfr)], p_steel)
    qface([P(DF_X0, DF_Y0, WALL_Y0), P(DF_X0, DF_Y0, dfr), P(DF_X1, DF_Y0, dfr), P(DF_X1, DF_Y0, WALL_Y0)], p_steel)
    qface([P(DF_X0, BOT, WALL_Y0), P(DF_X1, BOT, WALL_Y0), P(DF_X1, BOT, dfr), P(DF_X0, BOT, dfr)], p_steel)
    qface([P(DF_X0, BOT, dfr), P(DF_X1, BOT, dfr), P(DF_X1, DF_Y0, dfr), P(DF_X0, DF_Y0, dfr)],
          uv_rect('door_front', DF_X0, DF_X1, DF_Y0, BOT, flip_u=False))

    # Back wall (y = WALL_Y1, facing +Y)
    p_cb = uv_rect('c_back', WALL_X0, WALL_X1, TOP_HIGH, Y_CROWN, flip_u=True)
    p_gb = uv_rect('g_back', WALL_X0, WALL_X1, Y_CROWN, Y_LOBBY, flip_u=True)
    p_lb = uv_rect('l_back', WALL_X0, WALL_X1, Y_LOBBY, BOT, flip_u=True)
    qface([P(WALL_X1, Y_CROWN, WALL_Y1), P(WALL_X0, Y_CROWN, WALL_Y1), P(WALL_X0, y_roof(WALL_X0) + ROOF_DROP, WALL_Y1), P(WALL_X1, y_roof(WALL_X1) + ROOF_DROP, WALL_Y1)], p_cb)
    qface([P(WALL_X1, Y_LOBBY, WALL_Y1), P(WALL_X0, Y_LOBBY, WALL_Y1), P(WALL_X0, Y_CROWN, WALL_Y1), P(WALL_X1, Y_CROWN, WALL_Y1)], p_gb)
    qface([P(WALL_X1, DB_Y0, WALL_Y1), P(WALL_X0, DB_Y0, WALL_Y1), P(WALL_X0, Y_LOBBY, WALL_Y1), P(WALL_X1, Y_LOBBY, WALL_Y1)], p_lb)
    qface([P(WALL_X1, BOT, WALL_Y1), P(DB_X1, BOT, WALL_Y1), P(DB_X1, DB_Y0, WALL_Y1), P(WALL_X1, DB_Y0, WALL_Y1)], p_lb)
    qface([P(DB_X0, BOT, WALL_Y1), P(WALL_X0, BOT, WALL_Y1), P(WALL_X0, DB_Y0, WALL_Y1), P(DB_X0, DB_Y0, WALL_Y1)], p_lb)
    dbr = WALL_Y1 - DB_REC
    qface([P(DB_X1, BOT, WALL_Y1), P(DB_X1, BOT, dbr), P(DB_X1, DB_Y0, dbr), P(DB_X1, DB_Y0, WALL_Y1)], p_steel)
    qface([P(DB_X0, BOT, dbr), P(DB_X0, BOT, WALL_Y1), P(DB_X0, DB_Y0, WALL_Y1), P(DB_X0, DB_Y0, dbr)], p_steel)
    qface([P(DB_X1, DB_Y0, WALL_Y1), P(DB_X1, DB_Y0, dbr), P(DB_X0, DB_Y0, dbr), P(DB_X0, DB_Y0, WALL_Y1)], p_steel)
    qface([P(DB_X1, BOT, WALL_Y1), P(DB_X0, BOT, WALL_Y1), P(DB_X0, BOT, dbr), P(DB_X1, BOT, dbr)], p_steel)
    qface([P(DB_X1, BOT, dbr), P(DB_X0, BOT, dbr), P(DB_X0, DB_Y0, dbr), P(DB_X1, DB_Y0, dbr)],
          uv_rect('door_back', DB_X0, DB_X1, DB_Y0, BOT, flip_u=True))

    # Right wall (x = WALL_X1, facing +X, low edge of slanted roof)
    p_gr = uv_rect('g_right', WALL_Y0, WALL_Y1, Y_CROWN, Y_LOBBY, flip_u=False)
    p_lr = uv_rect('l_right', WALL_Y0, WALL_Y1, Y_LOBBY, BOT, flip_u=False)
    qface([P(WALL_X1, Y_LOBBY, WALL_Y0), P(WALL_X1, Y_LOBBY, WALL_Y1), P(WALL_X1, Y_CROWN, WALL_Y1), P(WALL_X1, Y_CROWN, WALL_Y0)], p_gr)
    qface([P(WALL_X1, BOT, WALL_Y0), P(WALL_X1, BOT, WALL_Y1), P(WALL_X1, Y_LOBBY, WALL_Y1), P(WALL_X1, Y_LOBBY, WALL_Y0)], p_lr)
    # Hidden 2-px strip behind right roof coping / crown beam uses steel (zero stretched paint!)
    qface([P(WALL_X1, Y_CROWN, WALL_Y0), P(WALL_X1, Y_CROWN, WALL_Y1), P(WALL_X1, y_roof(WALL_X1) + ROOF_DROP, WALL_Y1), P(WALL_X1, y_roof(WALL_X1) + ROOF_DROP, WALL_Y0)], p_steel)

    # Left wall (x = WALL_X0, facing -X, high sky-blue crown wall)
    p_cl = uv_rect('c_left', WALL_Y0, WALL_Y1, y_roof(WALL_X0) + ROOF_DROP, Y_CROWN, flip_u=True)
    p_gl = uv_rect('g_left', WALL_Y0, WALL_Y1, Y_CROWN, Y_LOBBY, flip_u=True)
    p_ll = uv_rect('l_left', WALL_Y0, WALL_Y1, Y_LOBBY, BOT, flip_u=True)
    qface([P(WALL_X0, Y_CROWN, WALL_Y1), P(WALL_X0, Y_CROWN, WALL_Y0), P(WALL_X0, y_roof(WALL_X0) + ROOF_DROP, WALL_Y0), P(WALL_X0, y_roof(WALL_X0) + ROOF_DROP, WALL_Y1)], p_cl)
    qface([P(WALL_X0, Y_LOBBY, WALL_Y1), P(WALL_X0, Y_LOBBY, WALL_Y0), P(WALL_X0, Y_CROWN, WALL_Y0), P(WALL_X0, Y_CROWN, WALL_Y1)], p_gl)
    qface([P(WALL_X0, BOT, WALL_Y1), P(WALL_X0, BOT, WALL_Y0), P(WALL_X0, Y_LOBBY, WALL_Y0), P(WALL_X0, Y_LOBBY, WALL_Y1)], p_ll)

    # Slanted glass roof cap mapped strictly to the inner frame opening so bands line up 100% with 3D bars
    def uv_roof(pts, n=None):
        return [A.uv('roof',
            (p.x / s - inner_x0) / (inner_x1 - inner_x0),
            1.0 - (p.y / s - inner_d0) / (inner_d1 - inner_d0)) for p in pts]
    qface([
        P(WALL_X0, y_roof(WALL_X0) + ROOF_DROP, WALL_Y0),
        P(WALL_X1, y_roof(WALL_X1) + ROOF_DROP, WALL_Y0),
        P(WALL_X1, y_roof(WALL_X1) + ROOF_DROP, WALL_Y1),
        P(WALL_X0, y_roof(WALL_X0) + ROOF_DROP, WALL_Y1),
    ], uv_roof)
    tc = mark_tri('core_doors_roof', tc)

    # 2. Four corner posts (standing slightly proud of glass, sloped seamlessly to roof rim)
    def add_post(x0, x1, d0, d1):
        r0 = [P(x0, BOT, d0), P(x1, BOT, d0), P(x1, BOT, d1), P(x0, BOT, d1)]
        r1 = [P(x0, y_roof(x0), d0), P(x1, y_roof(x1), d0), P(x1, y_roof(x1), d1), P(x0, y_roof(x0), d1)]
        m.loft([r0, r1], p_steel, caps=True, flat=True)

    add_post(-HW, -HW + POST_W, 0.0, POST_W)
    add_post(HW - POST_W, HW, 0.0, POST_W)
    add_post(-HW, -HW + POST_W, DP - POST_W, DP)
    add_post(HW - POST_W, HW, DP - POST_W, DP)
    tc = mark_tri('corner_posts', tc)

    # 3. Real 4-sided raised roof coping frame
    def add_sloped_beam(x0, x1, d0, d1, h_px):
        r0 = [P(x0, y_roof(x0) + h_px, d0), P(x1, y_roof(x1) + h_px, d0), P(x1, y_roof(x1) + h_px, d1), P(x0, y_roof(x0) + h_px, d1)]
        r1 = [P(x0, y_roof(x0), d0), P(x1, y_roof(x1), d0), P(x1, y_roof(x1), d1), P(x0, y_roof(x0), d1)]
        m.loft([r0, r1], p_steel, caps=True, flat=True)

    add_sloped_beam(-HW - 0.5, HW + 0.5, -0.5, FRAME_W, FRAME_H)
    add_sloped_beam(-HW - 0.5, HW + 0.5, DP - FRAME_W, DP + 0.5, FRAME_H)
    add_sloped_beam(-HW - 0.5, -HW + FRAME_W, inner_d0, inner_d1, FRAME_H)
    add_sloped_beam(HW - FRAME_W, HW + 0.5, inner_d0, inner_d1, FRAME_H)
    tc = mark_tri('roof_frame', tc)

    # 4. Six real roof divider bars running front-to-back along the slanted glass roof
    bar_w = 3.0
    bar_h = 2.6
    for i in range(1, 7):
        bx = inner_x0 + (inner_x1 - inner_x0) * (i / 7.0)
        bx0, bx1 = bx - bar_w * 0.5, bx + bar_w * 0.5
        y0_top, y1_top = y_roof(bx0) + ROOF_DROP - bar_h, y_roof(bx1) + ROOF_DROP - bar_h
        y0_bot, y1_bot = y_roof(bx0) + ROOF_DROP + 0.5, y_roof(bx1) + ROOF_DROP + 0.5
        r0 = [P(bx0, y0_bot, inner_d0), P(bx1, y1_bot, inner_d0), P(bx1, y1_bot, inner_d1), P(bx0, y0_bot, inner_d1)]
        r1 = [P(bx0, y0_top, inner_d0), P(bx1, y1_top, inner_d0), P(bx1, y1_top, inner_d1), P(bx0, y0_top, inner_d1)]
        m.loft([r0, r1], p_steel, caps=True, flat=True)
    tc = mark_tri('roof_bars', tc)

    # 5. Horizontal collar rings (crown-base, lobby-top, split ground curb clear of doorways, + 24 floor bars)
    def add_collar(y_center, thick_px, out_px):
        ox0, ox1 = -HW + POST_OUT - out_px, HW - POST_OUT + out_px
        oy0, oy1 = POST_OUT - out_px, DP - POST_OUT + out_px
        ix0, ix1 = WALL_X0 + 0.8, WALL_X1 - 0.8
        iy0, iy1 = WALL_Y0 + 0.8, WALL_Y1 - 0.8
        yt = y_center - thick_px * 0.5
        yb = y_center + thick_px * 0.5
        O = [(ox0, oy0), (ox1, oy0), (ox1, oy1), (ox0, oy1)]
        I = [(ix0, iy0), (ix1, iy0), (ix1, iy1), (ix0, iy1)]
        for k in range(4):
            j = (k + 1) % 4
            o0t, o1t = P(O[k][0], yt, O[k][1]), P(O[j][0], yt, O[j][1])
            o0b, o1b = P(O[k][0], yb, O[k][1]), P(O[j][0], yb, O[j][1])
            i0t, i1t = P(I[k][0], yt, I[k][1]), P(I[j][0], yt, I[j][1])
            i0b, i1b = P(I[k][0], yb, I[k][1]), P(I[j][0], yb, I[j][1])
            qface([o0b, o1b, o1t, o0t], p_steel)
            qface([o0t, o1t, i1t, i0t], p_steel)
            qface([i0b, i1b, o1b, o0b], p_steel)
            qface([i0t, i1t, i1b, i0b], p_jamb)

    def add_curb_box(x0, x1, d0, d1, y0, y1):
        m.box(P(x0, y1, d0), P(x1, y0, d1), p_steel)

    add_collar(Y_CROWN, 4.6, 1.8)
    add_collar(Y_LOBBY, 4.4, 1.8)
    # Split ground curb cleanly around front entrance & back service door (doors sit flush on ground!)
    ct, cb = BOT - 3.6, BOT
    add_curb_box(-HW + 0.5, DF_X0 + 0.2, 0.5, WALL_Y0 + 0.8, ct, cb)
    add_curb_box(DF_X1 - 0.2, HW - 0.5, 0.5, WALL_Y0 + 0.8, ct, cb)
    add_curb_box(-HW + 0.5, DB_X0 + 0.2, WALL_Y1 - 0.8, DP - 0.5, ct, cb)
    add_curb_box(DB_X1 - 0.2, HW - 0.5, WALL_Y1 - 0.8, DP - 0.5, ct, cb)
    add_curb_box(-HW + 0.5, WALL_X0 + 0.8, WALL_Y0 + 0.5, WALL_Y1 - 0.5, ct, cb)
    add_curb_box(WALL_X1 - 0.8, HW - 0.5, WALL_Y0 + 0.5, WALL_Y1 - 0.5, ct, cb)
    tc = mark_tri('main_beams', tc)

    # All 24 intermediate horizontal floor bars standing out slightly from the glass
    for y_row in H_BARS[1:-1]:
        add_collar(y_row, 2.8, 1.3)
    tc = mark_tri('floor_bars', tc)

    _solid_box(root, M, 'Tower', P(-HW, BOT, 0.0), P(HW, TOP_LOW, DP))

    m.build('Body', M, root)
    print(f'TOTAL tower_spire: {m.tris} tris, {W_PX*s:.2f} x {D_PX*s:.2f} x {H:.2f} m, s={s:.5f} m/px')

    class _Obj:
        pass
    h = _Obj()
    h.m = m
    h.s = s
    h.save = lambda: save('TowerSpire', 'tower_spire')
    return h
