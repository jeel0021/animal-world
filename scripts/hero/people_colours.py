"""Two clothing palettes on each existing atlas.
blender -b --factory-startup --python-exit-code 1 -P scripts/hero/people_colours.py
"""
from pathlib import Path
import sys

import bpy
import numpy as np

sys.path.insert(0, str(Path.cwd()/'scripts/models'))
from kit import IMPORT

# Light and shadow come from the original cloth. The pair is top and bottom.
PALETTES = {
    'Fox': [((1.62,.66,.76),(1.32,.64,.76)), ((.67,.92,1.42),(.58,.72,1.16))],
    'Goat': [((.58,1.12,1.26),(.36,.55,.76)), ((1.24,.69,.48),(.61,.54,.47))],
    'Langur': [((.63,.82,.74),(.59,.77,1.13)), ((.91,.61,.37),(.75,.43,.48))],
    'Buffalo': [((.50,.68,.79),(.94,.85,.70)), ((.78,.59,.42),(.51,.67,.56))],
}


def clothing(name, rgb):
    y,x = np.indices(rgb.shape[:2])
    x,y = x%512/3.413,y/3.413
    r,g,b = rgb.transpose(2,0,1)
    if name == 'Fox':
        cloth = (y<154) & (b>r*1.04) & (g>r*1.03)
        return cloth, y<107
    if name == 'Goat':
        cloth = (y<153) & (g>r*.76) & (b<g*.90) & (y>9)
        return cloth & ((abs(x-67)<34) | (y<36)), y<78
    if name == 'Langur':
        cloth = (y<134) & (abs(x-67)<27) & (y>10)
        return cloth & ((r<g*1.28) | (y>71)), y<72
    cloth = (y<139) & (y>9) & ((abs(x-73)<40) | (y<49)) & (g>r*.77) & (r>.21)
    return cloth,y<96


base = Path.cwd()/'assets/people'
out = base/'colours'
out.mkdir(exist_ok=True)
for name,variants in PALETTES.items():
    im = bpy.data.images.load(str(base/f'{name}.webp'))
    im.colorspace_settings.name = 'Non-Color'
    rgba = np.array(im.pixels[:],np.float32).reshape(1024,1024,4)[::-1].copy()
    rgb = rgba[:,:,:3]
    cloth,upper = clothing(name,rgb)
    value = rgb @ [.30,.57,.13]
    for n,(top,bottom) in enumerate(variants,1):
        result = rgba.copy()
        dye = np.where(upper[:,:,None],top,bottom)*value[:,:,None]
        result[cloth,:3] = np.clip(dye[cloth]*.86+.14*rgb[cloth],0,1)
        path = out/f'{name}_{n}.webp'
        im.pixels.foreach_set(result[::-1].copy().ravel())
        im.update()
        im.filepath_raw = str(path)
        im.file_format = 'WEBP'
        im.save(quality=92)
        settings = path.with_suffix('.webp.import')
        if not settings.exists():
            settings.write_text(IMPORT)
