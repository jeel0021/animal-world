"""Look at a hero in the shared material beside the paint in the game, before building the app.
blender -b blender/heroes/HeroRig_Male.blend -P scripts/hero/preview_shared.py -- Tiger
Writes tmp/shared_<Name>.png: the paint now, then the shared material dry, wet and dusty. Rows: whole body, jacket, hand, face.
The nodes do the same sums as assets/shared/Shared.gdshader. Change them together."""
import runpy, sys
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector as V
a = sys.argv[sys.argv.index('--')+1:]; hero = a[0]; sys.argv = sys.argv[:sys.argv.index('--')+1]+['idle:front:0']; root = Path.cwd(); scene = runpy.run_path(str(root/'scripts/hero/preview.py')); sc = bpy.context.scene; cam = scene['cam']; body = scene['h']; look = scene['look']; W = 480
m = bpy.data.materials.new('Shared'); m.use_nodes = True; t = m.node_tree; N = t.nodes; bsdf = N['Principled BSDF']
def node(kind, **k):
    n = N.new(kind)
    for a_, v in k.items(): setattr(n, a_, v)
    return n
def sum_(op, *v, clamp=False):
    n = node('ShaderNodeMath', operation=op, use_clamp=clamp)
    for i, x in enumerate(v):
        if isinstance(x, (int, float)): n.inputs[i].default_value = x
        else: t.links.new(x, n.inputs[i])
    return n.outputs[0]
add = lambda *v: sum_('ADD', *v); mul = lambda *v: sum_('MULTIPLY', *v); sub = lambda *v: sum_('SUBTRACT', *v); mini = lambda *v: sum_('MINIMUM', *v); maxi = lambda *v: sum_('MAXIMUM', *v); mix1 = lambda p, q, k: add(p, mul(sub(q, p), k))
def picture(name, uv, data):
    im = bpy.data.images.load(str(root/f'assets/shared/{name}.webp'), check_existing=True); im.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; n = node('ShaderNodeTexImage', image=im); t.links.new(uv, n.inputs[0]); return n.outputs[0]
def join(x, y): n = node('ShaderNodeCombineXYZ'); t.links.new(x, n.inputs[0]); t.links.new(y, n.inputs[1]); return n.outputs[0]
def split(c): n = node('ShaderNodeSeparateColor'); t.links.new(c, n.inputs[0]); return n.outputs
def times(c, k): n = node('ShaderNodeVectorMath', operation='SCALE'); t.links.new(c, n.inputs[0]); t.links.new(k, n.inputs[3]); return n.outputs[0]
uv = node('ShaderNodeTexCoord'); s = node('ShaderNodeSeparateXYZ'); t.links.new(uv.outputs['UV'], s.inputs[0]); u, v = s.outputs[0], sub(1, s.outputs[1])
face = sum_('LESS_THAN', maxi(u, v), .5); full = sum_('LESS_THAN', v, add(.4531, mul(sum_('LESS_THAN', u, .502), .0523))); su, sv = u, mix1(add(.674479, mul(sub(v, .453125), .672043)), mul(v, 1.333333), full)
paint = picture(hero, join(su, sub(1, sv)), False); mr, mg, mb = split(picture(hero+'_MASK', uv.outputs['UV'], True))[:3]; gr, gg, gb = (sub(q, .5) for q in split(picture('Grain', join(mul(u, 8), mul(v, -8)), True))[:3])
fur = mini(mr, mini(mg, mb)); cloth = mini(add(sub(mr, fur), sub(mg, fur)), 1); gold = sub(mb, fur); hair = mul(maxi(fur, mul(.5, sub(sub(1, cloth), gold))), sub(1, mul(.85, face)))
light = add(add(add(1, mul(mul(gr, cloth), .45)), mul(mul(gg, hair), 1.1)), mul(gb, add(mul(cloth, .12), mul(gold, .25)))); colour = times(paint, light); rough = sub(add(.82, mul(mul(gr, cloth), .2)), mul(gold, .42))
wet = node('ShaderNodeValue').outputs[0]; dust = node('ShaderNodeValue').outputs[0]; place = node('ShaderNodeSeparateXYZ'); t.links.new(node('ShaderNodeNewGeometry').outputs['Position'], place.inputs[0]); low = sum_('DIVIDE', sub(1.15, sub(place.outputs[2], mul(gb, .7))), 1.15, clamp=True); low = mul(mul(low, low), sub(3, mul(2, low)))
dirt = mini(mul(mul(mul(dust, sub(1, wet)), low), sub(1, mul(.6, gold))), .8); mixer = node('ShaderNodeMix', data_type='RGBA'); t.links.new(dirt, mixer.inputs[0]); t.links.new(colour, mixer.inputs[6]); mixer.inputs[7].default_value = (.2623, .1329, .0545, 1)
colour = times(mixer.outputs[2], sub(1, mul(wet, add(add(mul(.52, cloth), mul(.24, gold)), add(mul(.42, hair), mul(.16, face)))))); t.links.new(colour, bsdf.inputs['Base Color']); t.links.new(add(mix1(rough, add(.46, mul(gb, .2)), mul(wet, .75)), mul(dirt, .3)), bsdf.inputs['Roughness']); t.links.new(mul(mul(gold, .55), sub(1, dirt)), bsdf.inputs['Metallic'])
now = [q.material for q in body.material_slots]
def wear(shared):
    for i, q in enumerate(body.material_slots): q.material = m if shared else now[i]
sc.render.resolution_x = sc.render.resolution_y = W; sc.render.film_transparent = False; sc.render.image_settings.file_format = 'PNG'; rig = scene['rig']; hand = rig.matrix_world @ rig.pose.bones['HandL'].head; eye = scene['eye']
SHOTS = [((1.6, -5, 1.3), (0, 0, .95), 2.1), ((.9, -4, 1.35), (.05, 0, 1.18), .55), ((hand.x+2, -3.2, hand.z+.3), (hand.x, hand.y, hand.z-.08), .32), ((.9, -4, eye+.1), (0, 0, eye-.03), .44)]
def read(p): im = bpy.data.images.load(p, check_existing=False); w, h = im.size; q = np.array(im.pixels[:], np.float32).reshape(h, w, 4)[::-1].copy(); bpy.data.images.remove(im); return q
def film(shift=0.):
    out = []
    for at, to, size in SHOTS: cam.location = at; look(cam, to); cam.data.ortho_scale = size; sc.render.filepath = str(root/'tmp/shot.png'); bpy.ops.render.render(write_still=True); out.append(read(sc.render.filepath))
    return np.vstack(out)
cols = []
wear(False); cols.append(film()); wear(True)
for w_, d in ((0, 0), (1, 0), (0, 1)): wet.node.outputs[0].default_value = w_; dust.node.outputs[0].default_value = d; cols.append(film())
sheet = np.hstack(cols); im = bpy.data.images.new('sheet', sheet.shape[1], sheet.shape[0]); im.pixels.foreach_set(sheet[::-1].ravel()); im.filepath_raw = str(root/f'tmp/shared_{hero}.png'); im.file_format = 'PNG'; im.save(); print('SHARED', hero, len(cols))
