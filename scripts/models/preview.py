"""Look at a finished model: blender -b blender/<folder>/<Name>.blend -P scripts/models/preview.py -- <views> <out.png prefix>
Views: side, front, back, quarter, rear, top, or any joined by commas. Writes tmp/<prefix>_<view>.png"""
import bpy, sys, math
from mathutils import Vector as V
views, out = sys.argv[-2:]; sc = bpy.context.scene; [bpy.data.objects.remove(q) for q in list(bpy.data.objects) if 'col' in q.name]; o = [q for q in bpy.data.objects if q.type == 'MESH']; bpy.context.view_layer.update()
p = [q.matrix_world @ V(c) for q in o for c in q.bound_box]; lo = V(map(min, zip(*p))); hi = V(map(max, zip(*p))); mid = (lo+hi)/2; size = (hi-lo).length
r = sc.render; r.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 16; r.resolution_x, r.resolution_y = 900, 640; sc.view_settings.view_transform = 'Standard'; r.image_settings.file_format = 'PNG'
sc.world = bpy.data.worlds.new('W'); sc.world.use_nodes = True; sc.world.node_tree.nodes['Background'].inputs[0].default_value = (.62, .66, .72, 1)
s = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); s.data.energy = 2.4; s.rotation_euler = (.75, .25, -.6); sc.collection.objects.link(s)
c = sc.camera = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); sc.collection.objects.link(c)
for q in bpy.data.materials:
    if q.name == 'Glass': q.use_nodes = True; q.surface_render_method = 'BLENDED'; i = q.node_tree.nodes['Principled BSDF'].inputs; i['Alpha'].default_value = .25; i['Base Color'].default_value = (.3, .35, .38, 1); i['Roughness'].default_value = .1
D = dict(side=(-1, 0, 0), left=(1, 0, 0), front=(0, -1, 0), back=(0, 1, 0), quarter=(-.75, -.75, .4), rear=(.75, .8, .45), top=(0, .001, 1))
for v in views.split(','):
    d = V(D[v]).normalized(); c.data.lens = 60; c.location = mid+d*size*1.55; c.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); r.filepath = f'{sys.argv[0] and bpy.path.abspath("//")}../../tmp/{out}_{v}.png'; bpy.ops.render.render(write_still=True)
