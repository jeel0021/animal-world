"""Skin masks: which part of a painted body can be given another colour. Run after build_hero.py.
blender -b --factory-startup --python-exit-code 1 -P scripts/hero/skin_masks.py -- Tiger Bear   (no names: all six)
Writes assets/skins/<Name>_MASK.webp, lossless: red is the main cloth, green the second cloth, blue the trim, white the fur.
Eyes, nose, claws, shirt and scarf stay black and keep their own paint. masks.json holds the average colour of each part."""
import json, sys
from pathlib import Path
import bpy
import numpy as np
root = Path.cwd(); out = root/'assets/skins'; N = 1024
sys.path.insert(0, str(root/'scripts/models')); from kit import IMPORT
# Places on the hero atlas, the same as R in build_hero.py: x, y, w, h.
R = dict(head=(6, 6, 500, 506), front=(518, 6, 312, 452), back=(842, 6, 172, 452), legF=(6, 524, 160, 400), legB=(176, 524, 160, 400), armF=(346, 524, 112, 400),
         armB=(468, 524, 112, 400), handB=(590, 470, 168, 252), handP=(768, 470, 168, 252), tail=(946, 470, 68, 330), foot=(590, 732, 150, 220), earF=(750, 732, 90, 100), earB=(850, 732, 90, 100),
         collar=(750, 842, 190, 40), lining=(950, 862, 60, 40))
# Inner edge of the coat on the front painting, left then right: (row, column) at double size. Snapped to the painted border.
EDGE = dict(
 Tiger=([(0, 195), (100, 200), (200, 212), (300, 222), (440, 220), (600, 212), (700, 207), (800, 200), (904, 193)], [(0, 420), (100, 418), (200, 412), (300, 402), (400, 395), (500, 400), (600, 405), (700, 412), (800, 422), (904, 435)]),
 Tigress=([(0, 212), (100, 221), (200, 238), (300, 251), (410, 267), (470, 264), (560, 256), (650, 244), (760, 228), (904, 208)], [(0, 410), (100, 406), (200, 394), (300, 379), (380, 369), (440, 371), (560, 384), (680, 400), (800, 416), (904, 430)]),
 Bear=([(0, 200), (100, 214), (200, 232), (300, 242), (440, 245), (560, 235), (700, 220), (904, 202)], [(0, 430), (100, 417), (200, 404), (300, 394), (420, 392), (560, 402), (700, 417), (904, 435)]),
 SheBear=([(0, 222), (130, 228), (200, 240), (300, 256), (380, 268), (430, 270), (500, 266), (600, 253), (700, 240), (800, 226), (904, 213)], [(0, 425), (160, 416), (220, 400), (300, 381), (380, 372), (440, 372), (550, 384), (700, 407), (800, 419), (904, 434)]),
 Stag=([(0, 204), (150, 214), (250, 226), (350, 236), (440, 240), (560, 231), (700, 219), (904, 194)], [(0, 428), (150, 416), (250, 406), (350, 398), (440, 394), (560, 402), (700, 415), (800, 430), (904, 446)]),
 Doe=([(0, 225), (150, 230), (250, 242), (340, 252), (400, 262), (450, 263), (560, 253), (700, 238), (904, 212)], [(0, 410), (150, 402), (250, 392), (340, 382), (420, 375), (560, 386), (700, 402), (904, 434)]))
HEROES = ('Tiger', 'Tigress', 'Bear', 'SheBear', 'Stag', 'Doe')

def read(path):
    im = bpy.data.images.load(str(path)); im.colorspace_settings.name = 'Non-Color'; w, h = im.size
    p = np.array(im.pixels[:], np.float32).reshape(h, w, 4)[::-1, :, :3].copy(); bpy.data.images.remove(im); return p
def write(path, a):
    h, w = a.shape[:2]; im = bpy.data.images.new('m', w, h, alpha=False); im.colorspace_settings.name = 'Non-Color'
    im.pixels.foreach_set(np.dstack([a, np.ones((h, w), np.float32)])[::-1].astype(np.float32).ravel()); im.update()
    im.filepath_raw = str(path); im.file_format = 'WEBP'; im.save(quality=100); bpy.data.images.remove(im)   # quality 100 is lossless
    note = Path(f'{path}.import')   # high quality keeps red, green and blue apart at their edges
    if not note.exists(): note.write_text(IMPORT.replace('mode=2\n', 'mode=2\ncompress/high_quality=true\n'))
def ramp(a, lo, hi): t = np.clip((a-lo)/(hi-lo), 0, 1); return t*t*(3-2*t)
def soft(a, n=1):
    for _ in range(n): a = (a*2+np.roll(a, 1, 0)+np.roll(a, -1, 0)+np.roll(a, 1, 1)+np.roll(a, -1, 1))/6
    return a
def chroma(p): return p/np.maximum(p.sum(-1, keepdims=True), .02)
def linear(c): return np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4)
def box(r, grow=5): x, y, w, h = R[r]; return np.s_[max(0, y-grow):y+h+grow, max(0, x-grow):x+w+grow]

def hero(name):
    rgb = read(root/f'assets/heroes/textures/{name}.webp'); rma = read(root/f'assets/heroes/textures/{name}_RMA.webp').repeat(2, 0).repeat(2, 1)
    metal = soft(np.clip(rma[..., 1]/.80, 0, 1), 2); rough = rma[..., 0]; v = rgb.max(-1); sat = (v-rgb.min(-1))/np.maximum(v, .02); C = chroma(rgb)
    main, second, trim, fur = (np.zeros((N, N), np.float32) for _ in range(4))
    def like(k, ref, near=.035, far=.075): return 1-ramp(np.abs(C[k]-ref).max(-1), near, far)
    sleeve = np.median(C[R['armF'][1]+120:R['armF'][1]+240, R['armF'][0]+30:R['armF'][0]+80].reshape(-1, 3), 0); leg = np.median(C[R['legF'][1]+120:R['legF'][1]+300, R['legF'][0]+30:R['legF'][0]+130].reshape(-1, 3), 0)
    # gold grows a little over its dark outline, so no ring of the old cloth stays around it
    gold = np.clip(soft(metal, 3)*1.6, 0, 1)
    for r in ('front', 'back', 'armF', 'armB', 'collar'): k = box(r); trim[k] = np.maximum(trim[k], gold[k])
    border = metal.copy()
    if name == 'Tigress':   # her coat has a green border. It goes with the gold, but the green scarf stays
        green = ramp(rgb[..., 1]-rgb[..., 0], .01, .06)*ramp(sat, .25, .45); keep = np.ones_like(green); a, b, _, _ = R['front']; keep[b:b+108, a+108:a+200] = 0
        for r in ('front', 'back', 'armF', 'armB', 'collar'): k = box(r); border[k] = np.maximum(border[k], green[k]*keep[k]); trim[k] = np.maximum(trim[k], np.clip(soft(green, 1)[k]*1.3, 0, 1)*keep[k])
    k = box('lining'); main[k] = 1
    for r in ('back', 'armF', 'armB', 'collar'):
        k = box(r); main[k] = like(k, sleeve, .05, .11)*(1-trim[k])
        if r in ('armF', 'armB'): main[k][-60:] *= like(np.s_[k[0].stop-60:k[0].stop, k[1]], sleeve, .035, .06)   # the shirt cuff stays
    for r in ('legF', 'legB'): k = box(r); second[k] = like(k, leg, .05, .11)
    # The front: left and right inner edge of the coat. Vest and trousers lie between them.
    x, y, w, h = R['front']; k = np.s_[y-5:y+h+5, x-5:x+w+5]; rows = np.arange(-5, h+5); X = (np.arange(-5, w+5)+.5)[None]; edge = []
    for side, way in zip(EDGE[name], (1, -1)):
        guess = np.interp(rows, [q[0]/2 for q in side], [q[1]/2 for q in side]); found = guess.copy()
        for n, (j, g) in enumerate(zip(rows, guess)):   # the painted border next to the measured line is the true edge
            if 0 <= j < h:
                q = [i for i in range(int(g)-7, int(g)+8) if border[y+j, x+i] > .5]
                if q: found[n] = (max(q)+1.5 if way > 0 else min(q)-.5)
        edge.append(np.array([np.median(found[max(0, n-8):n+9]) for n in range(len(found))])[:, None])
    inside = ramp(X-edge[0], -1, 1.5)*ramp(edge[1]-X, -1, 1.5); mid = int(y+h*.40); c = x+w//2; vest = np.median(C[mid:mid+60, c+14:c+30].reshape(-1, 3), 0)
    trim[k] *= 1-inside*(rows[:, None] < 138)   # above the first button there is only shirt and scarf
    main[k] = like(k, sleeve, .05, .11)*(1-inside)*(1-trim[k])
    second[k] = np.maximum(like(k, vest), like(k, leg))*inside*(1-trim[k])
    # fur: the coloured part only. White cheeks, dark stripes, eyes, nose and claws keep their paint.
    for r in ('head', 'handB', 'handP', 'tail', 'foot', 'earF', 'earB'):
        k = box(r); p = rgb[k]; warm = ramp(p[..., 0]-p[..., 1], .02, .06)*ramp(p[..., 1]-p[..., 2], .01, .05); deep = np.percentile(v[k], 60)
        fur[k] = warm*ramp(sat[k], .30, .52)*ramp(v[k]/deep, .32, .62)*(rough[k] > .6)
    fur = soft(fur, 1); parts = dict(main=soft(main), second=soft(second), trim=trim, fur=fur); mask = np.stack([np.clip(parts[n]+fur, 0, 1) for n in ('main', 'second', 'trim')], -1)
    write(out/f'{name}_MASK.webp', mask)
    lin = linear(rgb); ref = {n: [round(float(q), 4) for q in (lin*a[..., None]).sum((0, 1))/a.sum()] if a.sum() > 50 else [1, 1, 1] for n, a in parts.items()}
    print('MASK', name, {n: round(float((a > .5).mean()), 3) for n, a in parts.items()}); return ref

def patterns():
    """Small grey tiles that repeat without a seam. White is where the print colour goes."""
    n = 128; y, x = (np.indices((n*4, n*4))+.5)/(n*4); tile = {}
    def near(cx, cy): return np.hypot((x-cx+.5) % 1-.5, (y-cy+.5) % 1-.5)
    tile['bandhani'] = sum(((d < .085) & (d > .035)) | (d < .014) for d in (near(a, b) for a, b in ((.25, .25), (.75, .75)))) + sum(near(a, b) < .028 for a, b in ((.75, .25), (.25, .75), (.5, .5), (0, 0), (.5, 0), (0, .5)))
    wave = (y*3+.22*np.abs(((x*2) % 1)*2-1)*2) % 1; tile['leheriya'] = (wave < .30) | ((wave > .48) & (wave < .56))
    tile['checks'] = .55*(((x*2) % 1) < .30)+.55*(((y*2) % 1) < .30)+.45*(np.abs((x*2) % 1-.65) < .025)+.45*(np.abs((y*2) % 1-.65) < .025)
    def star(cx, cy, r):
        u, w = (x-cx+.5) % 1-.5, (y-cy+.5) % 1-.5; a = np.arctan2(u, w); return np.hypot(u, w) < r*(.42+.58*np.abs(np.cos(a*3))**5)
    tile['stars'] = star(.25, .28, .15) | star(.76, .74, .11) | (near(.74, .2) < .025) | (near(.25, .78) < .03) | (near(.5, .5) < .018)
    rng = np.random.default_rng(7); splash = np.zeros_like(x)
    for _ in range(26): cx, cy, r = rng.random(), rng.random(), .02+.10*rng.random()**3; splash += np.exp(-(near(cx, cy)/r)**2*1.4)
    tile['splash'] = splash > .5
    for name, t in tile.items():
        t = np.clip(np.asarray(t, np.float32), 0, 1).reshape(n, 4, n, 4).mean((1, 3)); write(out/f'patterns/{name}.webp', np.repeat(t[..., None], 3, 2))

if __name__ == '__main__':
    patterns()
    book = out/'masks.json'; refs = json.loads(book.read_text()) if book.exists() else {}
    for name in (sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else HEROES): refs[name] = hero(name)
    book.write_text(json.dumps(refs, indent=1)+'\n')
