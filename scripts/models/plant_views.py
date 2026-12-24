"""Pictures of every plant in a set: front, right, back, left, top, and as a hero sees it. One sheet per plant.
blender -b --factory-startup -P scripts/models/plant_views.py -- assets/nature/Nature.glb tmp/trees [Banyan Neem ...]"""
import math, sys
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector as V
glb, out, *only = sys.argv[sys.argv.index('--')+1:]
out = Path(out); out.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=str(Path(glb).resolve()))
s = bpy.context.scene; s.render.engine = 'BLENDER_EEVEE'; s.render.resolution_x = s.render.resolution_y = 420; s.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new('sky'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.45, .62, .80, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .75
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sun.data.energy = 3.2; sun.rotation_euler = (.75, .2, .6); s.collection.objects.link(sun)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(cam); s.camera = cam
paint = bpy.data.materials.new('paint'); paint.use_nodes = True; t = paint.node_tree; b = t.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .95; i = t.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(str(Path(glb).resolve().with_suffix('.webp'))); t.links.new(i.outputs[0], b.inputs['Base Color'])
cut = t.nodes.new('ShaderNodeMath'); cut.operation = 'GREATER_THAN'; cut.inputs[1].default_value = .45; t.links.new(i.outputs[1], cut.inputs[0]); t.links.new(cut.outputs[0], b.inputs['Alpha'])
things = [o for o in s.objects if o.type == 'MESH' and '-col' not in o.name]
for o in things: o.hide_render = True; o.data.materials.clear(); o.data.materials.append(paint)
for o in things:
    if only and o.name not in only: continue
    o.hide_render = False; o.location = (0, 0, 0); box = [V(c) for c in o.bound_box]; bpy.context.view_layer.update(); box = [o.matrix_world @ c for c in box]
    lo = V([min(c[i] for c in box) for i in range(3)]); hi = V([max(c[i] for c in box) for i in range(3)]); mid = (lo+hi)/2; big = max(hi-lo)*1.08; tiles = []
    for name, way in (('front', (0, -1, 0)), ('right', (1, 0, 0)), ('back', (0, 1, 0)), ('left', (-1, 0, 0)), ('top', (0, -.001, 1)), ('hero', None)):
        if way: cam.data.type = 'ORTHO'; cam.data.ortho_scale = big; cam.location = mid+V(way)*40; aim = mid
        else:
            cam.data.type = 'PERSP'; cam.data.angle = math.radians(62); far = max(1.8, min(7.5, big*.75)); cam.location = V((far*.5, -far, 1.6)); aim = V((0, 0, min(hi.z*.55, 3.6)))
        cam.rotation_euler = (aim-cam.location).to_track_quat('-Z', 'Y').to_euler(); s.render.filepath = str(out/'_.png'); bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(str(out/'_.png')); a = np.empty(420*420*4, np.float32); im.pixels.foreach_get(a); tiles.append(a.reshape(420, 420, 4)); bpy.data.images.remove(im)
    sheet = np.concatenate([np.concatenate(tiles[3:], 1), np.concatenate(tiles[:3], 1)], 0); im = bpy.data.images.new(o.name, sheet.shape[1], sheet.shape[0]); im.pixels.foreach_set(sheet.ravel()); im.filepath_raw = str(out/(o.name+'.png')); im.file_format = 'PNG'; im.save(); o.hide_render = True
    o.data.calc_loop_triangles(); c = o.data.color_attributes; r = 'NO COLOUR'
    if c: q = np.empty(len(c[0].data)*4, np.float32); c[0].data.foreach_get('color', q); q = q.reshape(-1, 4); r = 'colour %s to %s' % (q.min(0).round(2), q.max(0).round(2))
    print('PLANT', o.name, len(o.data.loop_triangles), 'triangles', [round(v, 2) for v in hi-lo], 'foot %.2f' % lo.z, r)
(out/'_.png').unlink(missing_ok=True)
