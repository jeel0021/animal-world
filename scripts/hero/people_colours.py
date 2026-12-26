"""Two clothing palettes on each existing atlas. Run it again after every change of these four people: the colours share
their UV. Clothes are found by their place on the body, so a new layout of the atlas does not matter.
blender -b --factory-startup --python-exit-code 1 -P scripts/hero/people_colours.py
"""
import hashlib, json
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


def body_places(name):
    """For every pixel of the atlas its place on the standing body, in centimetres: x from the middle + 67, y down from 1.64 m, and if it is on the front."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(base/f'{name}.glb'))
    ob = max((o for o in bpy.data.objects if o.type == 'MESH'), key=lambda o: len(o.data.polygons))
    me = ob.data
    me.calc_loop_triangles()
    at = np.array([ob.matrix_world @ v.co for v in me.vertices])
    uv = np.array([q.uv[:] for q in me.uv_layers[0].data])*[1024,-1024]+[0,1024]
    place = np.full((1024,1024,3),np.nan)
    for tri in me.loop_triangles:
        a,b,c = uv[list(tri.loops)]
        area = (b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(area) < 1e-9:
            continue
        low = np.clip(np.floor(np.minimum(np.minimum(a,b),c)).astype(int),0,1023)
        high = np.clip(np.ceil(np.maximum(np.maximum(a,b),c)).astype(int),0,1023)
        y,x = np.mgrid[low[1]:high[1]+1,low[0]:high[0]+1]+.5
        v = ((x-a[0])*(c[1]-a[1])-(c[0]-a[0])*(y-a[1]))/area
        w = ((b[0]-a[0])*(y-a[1])-(x-a[0])*(b[1]-a[1]))/area
        inside = (v > -.02) & (w > -.02) & (v+w < 1.02)
        p = at[list(tri.vertices)][:,[0,2,1]]
        spot = p[0]+v[...,None]*(p[1]-p[0])+w[...,None]*(p[2]-p[0])
        place[low[1]:high[1]+1,low[0]:high[0]+1][inside] = spot[inside]
    for step in range(8):  # the colour goes a little past the seams
        for way in ((0,1),(0,-1),(1,0),(-1,0)):
            near = np.roll(place,way,(0,1))
            empty = np.isnan(place[...,0]) & ~np.isnan(near[...,0])
            place[empty] = near[empty]
    place[572:] = np.nan  # the head has no clothes to dye
    return 67+100*place[...,0],164-100*place[...,1],place[...,2] < -.01


def clothing(name, rgb):
    x,y,front = body_places(name)
    r,g,b = rgb.transpose(2,0,1)
    if name == 'Fox':
        cloth = (y<154) & (b>r*1.04) & (g>r*1.03)
        return cloth, y<107
    if name == 'Goat':
        cloth = (y<149) & (g>r*.76) & (b<g*.90) & (y>4)
        return cloth & ((abs(x-67)<34) | (y<49)), y<77
    if name == 'Langur':  # white fur and a cream vest look alike, so the vest is found by its cut. The red scarf stays.
        side = abs(x-67)
        armhole = np.interp(y,[4,18,27,33],[14.5,14,17,22])
        neck = np.where(front,np.interp(side,[0,5,8,10],[22,20,14,4]),np.interp(side,[0,6,10],[8,7,4]))
        vest = (y<71) & (y>neck) & (side<armhole) & (r<g*1.28)
        return vest | ((y>=69) & (y<131.5) & (side<30)), y<70
    cloth = (y<139) & ((abs(x-67)<46) | (y<49)) & (g>r*.77) & (r>.33)
    return cloth,y<93


base = Path.cwd()/'assets/people'
out = base/'colours'
out.mkdir(exist_ok=True)
def paint(name):
    im = bpy.data.images.load(str(base/f'{name}.webp'))
    im.colorspace_settings.name = 'Non-Color'
    return im,np.array(im.pixels[:],np.float32).reshape(1024,1024,4)[::-1].copy()


for name,variants in PALETTES.items():
    cloth,upper = clothing(name,paint(name)[1][:,:,:3])
    im,rgba = paint(name)  # loaded again, reading the model closed the first one
    rgb = rgba[:,:,:3]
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
# check_skins.py compares this before an app build, so an old colour can never lie on a new body.
stamp = {f'{name}{end}': hashlib.sha256((base/f'{name}{end}').read_bytes()).hexdigest() for name in PALETTES for end in ('.webp','.glb')}
(Path.cwd()/'scripts/hero/people_colours.json').write_text(json.dumps(stamp,indent=1)+'\n')
