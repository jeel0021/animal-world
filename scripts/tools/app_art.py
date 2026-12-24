"""Make the app's splash, title and icons from the approved pictures in concept/ui.
blender -b --factory-startup --python-exit-code 1 -P scripts/tools/app_art.py"""
import bpy, numpy as np
from pathlib import Path
U, A, T = Path.cwd()/'concept/ui', Path.cwd()/'app/assets', Path.cwd()/'assets/ui_branding/textures'
RES = Path.cwd()/'app/android/app/src/main/res/drawable-nodpi'   # Android shows the splash before the app's code runs
def load(n):
    im = bpy.data.images.load(str(U/f'{n}.webp')); im.alpha_mode = 'CHANNEL_PACKED'; w, h = im.size
    return np.array(im.pixels[:], np.float32).reshape(h, w, 4)
def save(px, path, size=None, quality=100):   # quality 100 is lossless
    h, w = px.shape[:2]; im = bpy.data.images.new(path.stem, w, h, alpha=True); im.alpha_mode = 'CHANNEL_PACKED'; im.pixels.foreach_set(px.ravel()); im.update()
    if size: im.scale(*size)
    im.filepath_raw = str(path); im.file_format = 'WEBP'; im.save(quality=quality); print('SAVED', path.name, im.size[:], path.stat().st_size)
def clean(px): px = px.copy(); px[px[..., 3] < .004] = 0; return px   # drop colour hidden behind full transparency
front, back = clean(load('app_icon_front')), load('app_icon_back')
save(load('splash'), RES/'splash.webp', quality=88); save(clean(load('title')), A/'title.webp')
save(front, T/'adaptive_foreground.webp', (432, 432)); save(back, T/'adaptive_background.webp', (432, 432))
a = front[..., 3:]; both = back*(1-a)+front*a; both[..., 3] = 1; save(both[152:872, 152:872].copy(), T/'app_icon.webp', (512, 512))
