"""Look at every costume of a hero without building the app.
blender -b blender/heroes/HeroRig_Male.blend -P scripts/hero/preview_skins.py -- Tiger
Writes tmp/skins_Tiger.png: front above, back below, the first colours at the left, then the order of skins.json, then the events.
The sums are the same as in assets/skins/Skin.gdshader and scripts/skins.gd. Change them together. The light is brighter than in the game."""
import json, math, runpy, sys
from pathlib import Path
import bpy
import numpy as np
hero = sys.argv[sys.argv.index('--')+1]; sys.argv = sys.argv[:sys.argv.index('--')+1]+['idle:front:0']
root = Path.cwd(); scene = runpy.run_path(str(root/'scripts/hero/preview.py')); sc = bpy.context.scene; cam = scene['cam']; W, H, N = 360, 660, 1024
PARTS = ('main', 'second', 'trim', 'fur'); LIGHT = np.array([.2126, .7152, .0722])
def read(path):
    im = bpy.data.images.load(str(path), check_existing=False); im.colorspace_settings.name = 'Non-Color'; w, h = im.size
    p = np.array(im.pixels[:], np.float32).reshape(h, w, 4)[::-1, :, :3].copy(); bpy.data.images.remove(im); return p
def image(name, p):
    h, w = p.shape[:2]; im = bpy.data.images.new(name, w, h); im.pixels.foreach_set(np.dstack([p, np.ones((h, w), np.float32)])[::-1].astype(np.float32).ravel()); im.update(); return im
def linear(c): return np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4)
def screen(c): return np.where(c <= .0031308, c*12.92, 1.055*np.maximum(c, 1e-9)**(1/2.4)-.055)
def colour(s): return linear(np.array([int(s[i:i+2], 16)/255 for i in (1, 3, 5)]))
paint = linear(read(root/f'assets/heroes/textures/{hero}.webp')); mask = read(root/f'assets/skins/{hero}_MASK.webp'); fur = mask.min(-1, keepdims=True); part = np.dstack([mask-fur, fur])
first = json.loads((root/'assets/skins/masks.json').read_text())[hero]; book = json.loads((root/'assets/skins/skins.json').read_text()); y, x = np.indices((N, N))

def dress(s):
    tint = [c*min(1, .6/max(c@LIGHT, .01)) for c in (colour(s.get(n, '#000000')) for n in PARTS)]; on = part*np.array([n in s for n in PARTS]); all_ = on.sum(-1); a = np.maximum(all_, .004)
    was = [np.array(first[n])@LIGHT for n in PARTS]; soft = [min(1, max(.45, 1-.16*math.log(max(t@LIGHT/w, 1)))) for t, w in zip(tint, was)]
    fresh = on@np.array(tint)/a[..., None]; fold = (np.maximum(paint@LIGHT, .0005)/np.maximum(on@np.array(was)/a, 1e-4))**(on@np.array(soft)/a)
    if 'print' in s:
        tile = read(root/f"assets/skins/patterns/{s['print']}.webp")[..., 0]; n = len(tile); k = s.get('print_size', 10); where = s.get('print_on', 'main')
        dots = tile[(y*k*n//N).astype(int) % n, (x*k*n//N).astype(int) % n]*(on[..., 0]*(where != 'second')+on[..., 1]*(where != 'main'))/a
        fresh = fresh+(colour(s['print_colour'])-fresh)*dots[..., None]
    w = np.minimum(all_, 1)[..., None]; return screen(np.clip(paint*(1-w)+fresh*np.minimum(fold, 2.6)[..., None]*w, 0, 1))

nodes = [n for m in scene['h'].data.materials for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and not n.image.name.split('.')[0].endswith('_RMA')]
sc.render.resolution_x, sc.render.resolution_y = W, H; sc.render.film_transparent = False; sc.render.image_settings.file_format = 'PNG'; cam.data.ortho_scale = 2.15
columns = []
for i, s in enumerate([{}]+book.get(hero, [])+book['*']):
    im = image(f'skin{i}', dress(s)); im.pack(); pair = []
    for n in nodes: n.image = im
    for place in ((1.6, -5, 1.3), (-2.6, 4.4, 1.6)):
        cam.location = place; scene['look'](cam, (0, 0, .98)); sc.render.filepath = str(root/f'tmp/skins_{hero}.png'); bpy.ops.render.render(write_still=True); pair.append(read(sc.render.filepath))
    columns.append(np.vstack(pair))
sheet = image('sheet', np.hstack(columns)); sheet.filepath_raw = str(root/f'tmp/skins_{hero}.png'); sheet.file_format = 'PNG'; sheet.save(); print('SKINS', hero, len(columns))
