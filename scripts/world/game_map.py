"""Draw the travel map of the app from what the game really loads: height, water, surfaces, roads, buildings and trees of assets/island.
P=$(ls /Applications/Blender.app/Contents/Resources/*/python/bin/python3* | grep -v config | head -1); "$P" scripts/world/game_map.py
Run it after every change of the island. Writes app/assets/island.jpg, the same frame as the places in app/src/places.json."""
import base64, json, math, subprocess, sys
import numpy as np
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from layout import METRES_PER_PIXEL, world
ROOT = Path.cwd(); IN = ROOT/'assets/island'; W, H = 1536, 2304; M = METRES_PER_PIXEL*1024/W   # metres in one drawn pixel
d = json.loads((IN/'island.json').read_text()); nx, nz = d['size']; ox, oz = d['origin']; step = d['step']
raw = (IN/'ground.bin').read_bytes(); n = nx*nz
height = np.frombuffer(raw, '<f4', n).reshape(nz, nx); surface = np.frombuffer(raw, np.uint8, n, n*4).reshape(nz, nx)
gx, gz = np.meshgrid(ox+step*np.arange(nx), oz+step*np.arange(nz)); height = height+3*((np.abs(gx) < 150) & (np.abs(gz) < 150))   # the hand-built block lies 3 m over the stored ground
lake, surface = surface > 127, surface & 127
things = np.frombuffer((IN/'things.bin').read_bytes(), '<f4'); plants = things[:d['things']*6].reshape(-1, 6); houses = things[d['things']*6:].reshape(-1, 5)
left, top = world((0, 0)); X = left+M*(np.arange(W)+.5); Z = top+M*(np.arange(H)+.5)

def spread(a):   # grid values to drawn pixels, with straight lines between them
    u, v = np.clip((X-ox)/step, 0, nx-1.001), np.clip((Z-oz)/step, 0, nz-1.001); i, j = u.astype(int), v.astype(int); u, v = (u-i)[None], (v-j)[:, None]
    a = a.astype(np.float32); return (a[j][:, i]*(1-u)+a[j][:, i+1]*u)*(1-v)+(a[j+1][:, i]*(1-u)+a[j+1][:, i+1]*u)*v
def soft(a, r=2):
    for axis in (0, 1): a = sum(np.roll(a, k, axis) for k in range(-r, r+1))/(2*r+1)
    return a
def lay(colour, share): global img; img += (np.array(colour, np.float32)-img)*share[..., None]

LAND = dict(grass=(150, 171, 104), sand=(233, 211, 160), jungle=(88, 126, 78), mud=(128, 134, 92), rock=(158, 150, 132), moss=(112, 141, 88), gravel=(188, 176, 150), soil=(191, 164, 112),
    asphalt=(196, 188, 170), concrete=(203, 198, 184), paving=(214, 200, 170), stone=(196, 182, 154), ripe=(214, 188, 98), green=(140, 178, 92), tea=(104, 156, 92), lily=(110, 148, 110))
img = np.zeros((H, W, 3), np.float32); total = np.zeros((H, W), np.float32)
for i, name in enumerate(d['surfaces']):
    if (surface == i).any():
        share = soft(spread(surface == i), 6)
        img += np.array(LAND[name], np.float32)*share[..., None]; total += share
img /= np.maximum(total, .01)[..., None]
h = soft(spread(height), 3); slope = np.gradient(h, M)
img *= np.clip(1+.55*(-slope[1]-slope[0])*.7, .62, 1.28)[..., None]   # light from the north-west
line = np.abs((h/20+.5) % 1-.5)*20/np.maximum(np.hypot(*slope), .02)/M; lay((92, 88, 62), np.clip(1.1-line, 0, 1)*.28*(h > 9))   # a height line every 20 m

yy, xx = np.mgrid[-4:5, -4:5]
for k, x, _, z, _, scale in plants[plants[:, 0] < 8]:   # trees
    i, j = int((x-left)/M), int((z-top)/M)
    if 5 < i < W-5 and 5 < j < H-5:
        a = np.clip(1.6*scale+1.2-np.hypot(xx, yy), 0, 1)*.5; q = img[j-4:j+5, i-4:i+5]; q += (np.array((58, 98, 58), np.float32)-q)*a[..., None]

deep = np.array((38, 92, 122), np.float32); shallow = np.array((104, 172, 178), np.float32)
depth = np.clip((d['sea']-h)/9, 0, 1)[..., None]; sea = np.clip((d['sea']-h)/.5+.5, 0, 1)
lay((246, 232, 190), np.clip(1-np.abs(h-d['sea']-.4)/.7, 0, 1)*.8)
img += (shallow+(deep-shallow)*depth**.6-img)*sea[..., None]
lay((74, 142, 162), np.clip(soft(spread(lake & (height < d['lake'])))*3-1, 0, 1))

def distance(points, out=None, radius=40):   # metres to a line, only near it
    if out is None: out = np.full((H, W), 99., np.float32)
    for (ax, az), (bx, bz) in zip(points[:-1], points[1:]):
        r = radius; i0, i1 = int((min(ax, bx)-r-left)/M), int((max(ax, bx)+r-left)/M)+1; j0, j1 = int((min(az, bz)-r-top)/M), int((max(az, bz)+r-top)/M)+1
        i0, j0, i1, j1 = max(i0, 0), max(j0, 0), min(i1, W), min(j1, H)
        if i0 >= i1 or j0 >= j1: continue
        x, z = X[i0:i1][None], Z[j0:j1][:, None]; ux, uz = bx-ax, bz-az; t = np.clip(((x-ax)*ux+(z-az)*uz)/max(ux*ux+uz*uz, 1e-6), 0, 1)
        q = out[j0:j1, i0:i1]; np.minimum(q, np.hypot(x-ax-t*ux, z-az-t*uz), out=q)
    return out
for r in d['rivers']:
    q = np.array(r['line'], np.float32).reshape(-1, 3)[:, [0, 2]]
    far = distance(q)
    lay((74, 142, 162), np.clip((r['wide']/2-far)/M+.5, 0, 1))
    if r.get('spill'):
        lay((205, 224, 207), np.clip((min(r['wide']*.2, 3)-far)/M+.5, 0, 1)*.72)

size = d['sizes']; kinds = d['kinds']

def building_style(kind, w):
    # Returns (wall_rgb, roof_rgb) for rectangular buildings.
    if kind in ('tower_glass', 'tower_fins', 'tower_round', 'tower_slab', 'tower_slant', 'tower_spire', 'tower_flats'):
        return (78, 96, 114), (118, 146, 168)
    if kind in ('office', 'office_small', 'office_wing', 'mall', 'mart'):
        return (96, 108, 120), (144, 158, 170)
    if kind == 'blue_shed':
        return (84, 110, 142), (82, 126, 172)
    if kind in ('factory', 'plant_block', 'plant_tower', 'pipe_yard'):
        return (104, 108, 110), (138, 142, 146)
    if kind in ('warehouse', 'grey_hall', 'containers'):
        return (132, 134, 134), (176, 178, 176)
    if kind in ('hangar', 'terminal', 'air_cargo', 'air_service', 'jet_bridge'):
        return (162, 164, 160), (212, 212, 206)
    if kind == 'stadium':
        return (176, 166, 148), (228, 220, 200)
    if kind in ('red_temple', 'temple_tower', 'round_dome', 'dome_hall',
                'fort_gate', 'fort_ruin', 'fort_tower', 'fort_wall', 'fort_wall_broken'):
        return (166, 132, 98), (206, 174, 134)
    if kind in ('city_shops', 'city_wall', 'city_wall_tower', 'city_gate', 'haveli', 'mahal',
                'shop_house', 'apartment', 'tile_house_a', 'tile_house_low') or kind.startswith('terrace_'):
        return (152, 96, 70), (196, 132, 98)
    if kind in ('airliner', 'small_plane'):
        return (180, 184, 188), (232, 234, 232)
    if w < 16:
        return (150, 96, 70), (198, 138, 100)
    return (126, 114, 102), (176, 162, 148)

def draw_box(mx, mz, w, deep_, yaw, h_val, wall_col, roof_col):
    c, s = math.cos(yaw), math.sin(yaw)
    sh = min(8.5, 1.4 + h_val * 0.10)  # longer shadow for tall towers
    r = math.hypot(w, deep_) / 2 + sh + 4
    i0, i1 = max(0, int((mx - r - left) / M)), min(W, int((mx + r - left) / M) + 1)
    j0, j1 = max(0, int((mz - r - top) / M)), min(H, int((mz + r - top) / M) + 1)
    if i0 >= i1 or j0 >= j1:
        return
    sh_alpha = min(0.46, 0.24 + h_val * 0.003)
    for shift, colour, a, inset in ((sh, (52, 50, 48), sh_alpha, 0.0), (0.0, wall_col, 1.0, 0.0), (0.0, roof_col, 1.0, 1.1)):
        x_, z_ = X[i0:i1][None] - mx - shift, Z[j0:j1][:, None] - mz - shift
        u, v = np.abs(x_ * c - z_ * s), np.abs(x_ * s + z_ * c)
        mask = np.clip(np.minimum(w / 2 - u, deep_ / 2 - v) / M + 0.5 - inset, 0, 1) * a
        q = img[j0:j1, i0:i1]
        q += (np.array(colour, np.float32) - q) * mask[..., None]

def draw_disc(mx, mz, rad, rings, glow=None, sh=2.0):
    # rings: list of (radius_fraction, rgb) drawn outside-in.
    r = rad + sh + (rad * 2.4 if glow else 3.0)
    i0, i1 = max(0, int((mx - r - left) / M)), min(W, int((mx + r - left) / M) + 1)
    j0, j1 = max(0, int((mz - r - top) / M)), min(H, int((mz + r - top) / M) + 1)
    if i0 >= i1 or j0 >= j1:
        return
    q = img[j0:j1, i0:i1]
    if sh > 0:
        dsh = np.hypot(X[i0:i1][None] - mx - sh, Z[j0:j1][:, None] - mz - sh)
        m = np.clip((rad - dsh) / M + 0.5, 0, 1) * 0.36
        q += (np.array((52, 50, 48), np.float32) - q) * m[..., None]
    dist = np.hypot(X[i0:i1][None] - mx, Z[j0:j1][:, None] - mz)
    if glow is not None:
        gr, gcol, ga = glow
        gm = np.clip(1.0 - dist / gr, 0, 1) ** 1.6 * ga
        q += (np.array(gcol, np.float32) - q) * gm[..., None]
    for frac, col in rings:
        m = np.clip((rad * frac - dist) / M + 0.5, 0, 1)
        q += (np.array(col, np.float32) - q) * m[..., None]

def draw_landmark(kind, mx, mz, w, deep_, yaw, h_val):
    if kind == 'storage_tank':
        rad = max(w, deep_) * 0.48
        draw_disc(mx, mz, rad, [(1.0, (176, 178, 176)), (0.86, (232, 232, 228)), (0.35, (214, 214, 208))], sh=1.8)
    elif kind == 'lighthouse':
        rad = max(w, deep_) * 0.62
        draw_disc(mx, mz, rad, [(1.0, (236, 234, 226)), (0.72, (196, 68, 56)), (0.44, (242, 240, 232)), (0.20, (255, 232, 148))],
                  glow=(rad * 3.0, (255, 236, 160), 0.34), sh=3.8)
    elif kind == 'chimney':
        rad = max(w, deep_) * 0.58
        draw_disc(mx, mz, rad, [(1.0, (226, 222, 214)), (0.72, (196, 72, 56)), (0.46, (236, 232, 224)), (0.24, (86, 82, 78))], sh=5.8)
    elif kind == 'control_tower':
        rad = max(w, deep_) * 0.55
        draw_disc(mx, mz, rad, [(1.0, (148, 152, 154)), (0.78, (222, 224, 220)), (0.48, (142, 170, 186)), (0.22, (234, 236, 232))], sh=4.6)
    elif kind == 'port_crane':
        draw_box(mx, mz, w, deep_, yaw, h_val, (178, 142, 54), (226, 184, 62))
        draw_box(mx, mz, w * 0.28, deep_ * 1.35, yaw, h_val * 0.6, (164, 128, 44), (240, 200, 74))
    elif kind == 'cargo_ship':
        draw_box(mx, mz, w, deep_, yaw, h_val * 0.4, (72, 54, 52), (112, 66, 58))
        draw_box(mx, mz, w * 0.72, deep_ * 0.66, yaw, h_val * 0.25, (92, 108, 118), (156, 98, 72))
        c, s = math.cos(yaw), math.sin(yaw)
        bx, bz = mx + s * deep_ * 0.28, mz + c * deep_ * 0.28
        draw_box(bx, bz, w * 0.66, deep_ * 0.14, yaw, h_val * 0.5, (186, 188, 186), (232, 232, 228))
    elif kind == 'dam':
        draw_box(mx, mz, w * 1.15, deep_ * 1.05, yaw, h_val, (132, 134, 130), (196, 194, 186))
    elif kind == 'cricket_ground':
        return

for k, x, _, z, yaw in houses:
    kind = kinds[int(k)]
    w, deep_, h_val = size[kind]
    c, s = math.cos(yaw), math.sin(yaw)
    mx, mz = x - s * deep_ / 2, z - c * deep_ / 2
    if kind in ('cricket_ground', 'storage_tank', 'lighthouse', 'chimney', 'control_tower', 'port_crane', 'cargo_ship', 'dam'):
        draw_landmark(kind, mx, mz, w, deep_, yaw, h_val)
    else:
        wall_col, roof_col = building_style(kind, w)
        draw_box(mx, mz, w, deep_, yaw, h_val, wall_col, roof_col)

def walk(q):   # a walking lane as world/island.gd reads it, in tenths of a metre
    if not isinstance(q, str): return np.array(q, np.float32).reshape(-1, 2)/10
    raw = base64.b64decode(q.lstrip('~'))
    if q[0] != '~': return np.frombuffer(raw, '<i2').reshape(-1, 2).astype(np.float32)/10
    return np.vstack([np.frombuffer(raw[:4], '<i2')[None], np.frombuffer(raw[4:], np.int8).reshape(-1, 2)]).cumsum(0).astype(np.float32)/10
lanes = np.full((H, W), 99., np.float32)
for q in d.get('city_walks', [])+d.get('village_walks', []): distance(walk(q), lanes, 10)
for q in d.get('footpaths', []):
    points = np.asarray(q, np.float32).reshape(-1, 3)[:, [0, 2]]
    distance(points, lanes, 10)
lay((113, 98, 72), np.clip((4.2-lanes)/M+.5, 0, 1)*.65)
lay((240, 224, 188), np.clip((2.5-lanes)/M+.5, 0, 1))

lines = []
for r in d['roads']:
    q = np.array(r['line'], np.float32).reshape(-1, 5)[:, [0, 2]]; lines.append((r['name'], r['wide'], distance(q)))
rounds = [(np.hypot(X[None]-x, Z[:, None]-z), wide) for x, z, _, wide in d['rounds']]
for edge, pick in ((3.2, (104, 84, 56)), (0, None)):
    for name, wide, far in lines:
        air = name.startswith(('runway', 'taxi')); bridge = name.endswith('_bridge')
        w = wide/2 if air else max(wide/2, 4.5)+1
        col = pick or ((128, 128, 126) if air else (216, 210, 194) if bridge else (255, 206, 96) if name == 'ring' else (255, 244, 214))
        lay(col, np.clip((w+edge-far)/M+.5, 0, 1))
    for far, wide in rounds: lay(pick or (255, 244, 214), np.clip((wide+edge-far)/M+.5, 0, 1))
for far, wide in rounds: lay((126, 160, 92), np.clip((wide*.45-far)/M+.5, 0, 1))

edge = np.minimum(np.minimum(np.arange(W), W-1-np.arange(W))[None], np.minimum(np.arange(H), H-1-np.arange(H))[:, None]); lay(deep, np.clip(1-edge/70, 0, 1)**2*(sea > .99))   # open sea round the picture
out = ROOT/'app/assets/island.jpg'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-i', '-', '-q:v', '3', str(out)], input=np.clip(img, 0, 255).astype(np.uint8).tobytes(), check=True)
print('MAP', out.stat().st_size//1024, 'KB')
