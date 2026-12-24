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
    if (surface == i).any(): share = soft(spread(surface == i)); img += np.array(LAND[name], np.float32)*share[..., None]; total += share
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

def distance(points):   # metres to a line, only near it
    out = np.full((H, W), 99., np.float32)
    for (ax, az), (bx, bz) in zip(points[:-1], points[1:]):
        r = 40; i0, i1 = int((min(ax, bx)-r-left)/M), int((max(ax, bx)+r-left)/M)+1; j0, j1 = int((min(az, bz)-r-top)/M), int((max(az, bz)+r-top)/M)+1
        i0, j0, i1, j1 = max(i0, 0), max(j0, 0), min(i1, W), min(j1, H)
        if i0 >= i1 or j0 >= j1: continue
        x, z = X[i0:i1][None], Z[j0:j1][:, None]; ux, uz = bx-ax, bz-az; t = np.clip(((x-ax)*ux+(z-az)*uz)/max(ux*ux+uz*uz, 1e-6), 0, 1)
        q = out[j0:j1, i0:i1]; np.minimum(q, np.hypot(x-ax-t*ux, z-az-t*uz), out=q)
    return out
for r in d['rivers']:
    q = np.array(r['line'], np.float32).reshape(-1, 3)[:, [0, 2]]; lay((74, 142, 162), np.clip((r['wide']/2-distance(q))/M+.5, 0, 1))

size = d['sizes']; kinds = d['kinds']
for k, x, _, z, yaw in houses:   # footprints with a short shadow
    if kinds[int(k)] == 'cricket_ground': continue   # grass, already in the surfaces
    w, deep_, _ = size[kinds[int(k)]]; c, s = math.cos(yaw), math.sin(yaw); r = math.hypot(w, deep_)/2+4; mx, mz = x-s*deep_/2, z-c*deep_/2
    i0, i1, j0, j1 = [int(v) for v in ((mx-r-left)/M, (mx+r-left)/M+1, (mz-r-top)/M, (mz+r-top)/M+1)]
    if i0 < 0 or j0 < 0 or i1 > W or j1 > H: continue
    for shift, colour, a in ((1.6, (70, 62, 50), .4), (0, (150, 92, 66) if w < 16 else (122, 104, 92), 1), (0, (201, 138, 98) if w < 16 else (178, 160, 144), 2)):
        x_, z_ = X[i0:i1][None]-mx-shift, Z[j0:j1][:, None]-mz-shift; u, v = np.abs(x_*c-z_*s), np.abs(x_*s+z_*c)
        q = img[j0:j1, i0:i1]; q += (np.array(colour, np.float32)-q)*(np.clip(np.minimum(w/2-u, deep_/2-v)/M+.5-(1.1 if a == 2 else 0), 0, 1)*min(a, 1))[..., None]

def walk(q):   # a walking lane as world/island.gd reads it, in tenths of a metre
    if not isinstance(q, str): return np.array(q, np.float32).reshape(-1, 2)/10
    raw = base64.b64decode(q.lstrip('~'))
    if q[0] != '~': return np.frombuffer(raw, '<i2').reshape(-1, 2).astype(np.float32)/10
    return np.vstack([np.frombuffer(raw[:4], '<i2')[None], np.frombuffer(raw[4:], np.int8).reshape(-1, 2)]).cumsum(0).astype(np.float32)/10
lanes = np.full((H, W), 99., np.float32)
for q in d.get('city_walks', [])+d.get('village_walks', []): np.minimum(lanes, distance(walk(q)), out=lanes)
lay((120, 98, 68), np.clip((3.1-lanes)/M+.5, 0, 1)*.7); lay((250, 234, 198), np.clip((1.7-lanes)/M+.5, 0, 1))

lines = []
for r in d['roads']:
    q = np.array(r['line'], np.float32).reshape(-1, 5)[:, [0, 2]]; lines.append((r['name'], r['wide'], distance(q)))
rounds = [(np.hypot(X[None]-x, Z[:, None]-z), wide) for x, z, _, wide in d['rounds']]
for edge, pick in ((3.2, (104, 84, 56)), (0, None)):
    for name, wide, far in lines:
        air = name.startswith(('runway', 'taxi')); w = wide/2 if air else max(wide/2, 4.5)+1
        lay(pick or ((128, 128, 126) if air else (255, 206, 96) if name == 'ring' else (255, 244, 214)), np.clip((w+edge-far)/M+.5, 0, 1))
    for far, wide in rounds: lay(pick or (255, 244, 214), np.clip((wide+edge-far)/M+.5, 0, 1))
for far, wide in rounds: lay((126, 160, 92), np.clip((wide*.45-far)/M+.5, 0, 1))

edge = np.minimum(np.minimum(np.arange(W), W-1-np.arange(W))[None], np.minimum(np.arange(H), H-1-np.arange(H))[:, None]); lay(deep, np.clip(1-edge/70, 0, 1)**2*(sea > .99))   # open sea round the picture
out = ROOT/'app/assets/island.jpg'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-i', '-', '-q:v', '3', str(out)], input=np.clip(img, 0, 255).astype(np.uint8).tobytes(), check=True)
print('MAP', out.stat().st_size//1024, 'KB')
