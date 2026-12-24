"""Render the occupied cabs with poses exported by check_cabs.gd.

Pass the absolute path to tmp/cab-fit/poses to the headless check, then run
Blender with an empty scene and this script from the repository root.
"""
import json
from pathlib import Path
import re
import sys

import bmesh
import bpy
from mathutils import Quaternion, Vector

root = Path.cwd()
work = root/'tmp/cab-fit'
out = work/'views'
out.mkdir(exist_ok=True)
scene = bpy.context.scene
for ob in list(scene.objects):
    bpy.data.objects.remove(ob,do_unlink=True)
scene.render.engine = 'BLENDER_EEVEE'
if hasattr(scene, 'eevee'):
    scene.eevee.taa_render_samples = 8
scene.render.resolution_x, scene.render.resolution_y = 384, 320
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'JPEG'
scene.render.image_settings.quality = 87
scene.view_settings.view_transform = 'Standard'
scene.world = bpy.data.worlds.new('Daylight')
scene.world.use_nodes = True
scene.world.node_tree.nodes['Background'].inputs[0].default_value = (.74,.78,.84,1)
camera = scene.camera = bpy.data.objects.new('Camera',bpy.data.cameras.new('Camera'))
camera.data.type = 'ORTHO'
camera.data.ortho_scale = 2.6
sun = bpy.data.objects.new('Daylight',bpy.data.lights.new('Daylight','SUN'))
sun.data.energy = 1.75
for ob in (camera,sun):
    scene.collection.objects.link(ob)

def paint(path):
    material = bpy.data.materials.new(path.stem)
    material.use_nodes = True
    nodes = material.node_tree.nodes
    texture = nodes.new('ShaderNodeTexImage')
    texture.image = bpy.data.images.load(str(path),check_existing=True)
    material.node_tree.links.new(texture.outputs[0],nodes.get('Principled BSDF').inputs['Base Color'])
    return material

glass = bpy.data.materials.new('Glazing')
glass.use_nodes = True
glass.surface_render_method = 'BLENDED'
shader = glass.node_tree.nodes.get('Principled BSDF')
shader.inputs['Base Color'].default_value = (.31,.40,.43,1)
shader.inputs['Roughness'].default_value = .22
shader.inputs['Specular IOR Level'].default_value = .015
shader.inputs['Alpha'].default_value = .17

def load(path):
    old = set(scene.objects)
    bpy.ops.import_scene.gltf(filepath=str(path),disable_bone_shape=True)
    return set(scene.objects)-old

vehicles = {}
sets = {}
for kind,path,part in re.findall(r'"(\w+)": \{"model": "([^"]+)", (?:"part": "([^"]+)", )?"clip": "',(root/'scripts/vehicles.gd').read_text()):
    if kind in ['motorcycle','scooter']:
        continue
    if path not in sets:
        sets[path] = load(root/f'assets/{path}.glb'), paint(root/f'assets/{path}.webp')
        for o in sets[path][0]:
            o.hide_render = True
    objects,material = sets[path]
    vehicle = next(o for o in objects if o.name==(part or path.split('/')[-1]))
    descendants = vehicle.children_recursive
    sockets = {o.name.split('.')[0]:o for o in descendants}
    for o in descendants:
        if o.type=='MESH':
            o.data.materials.clear()
            o.data.materials.append(glass if o.name.startswith('Glass') else material)
    if 'Window_Lower' in sockets:
        low,high = [sockets[k].location for k in ('Window_Lower','Window_Upper')]
        model = bpy.data.objects[part+'_Shell'].data
        model.materials.append(glass)
        bm = bmesh.new()
        bm.from_mesh(model)
        for origin,axis in [(low,(0,0,1)),(high,(0,0,1)),(high,(0,1,0))]:
            bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
                                   plane_co=origin,plane_no=axis,dist=.00001)
        for face in bm.faces:
            centre = face.calc_center_median()
            if low.z<centre.z<high.z and centre.y<high.y:
                face.material_index = 1
        bm.to_mesh(model)
        bm.free()
    vehicles[kind] = vehicle, sockets['Socket_Seat_Driver']

registry = (root/'scripts/heroes.gd').read_text()
bodies = {}
for group,folder in [('HEROES','heroes'),('OUTFITS','outfits'),('PEOPLE','people')]:
    block = registry.split('const '+group+' := {',1)[1].split('}',1)[0]
    bodies.update((name,(folder,size)) for name,size in re.findall(r'"(\w+)": "(\w+)"',block))

args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else list(bodies)
for name in args:
    folder,size = bodies[name]
    objects = load(root/f'assets/{folder}/{name}.glb')
    body = next(o for o in objects if o.type=='MESH' and o.find_armature())
    with bpy.data.libraries.load(str(root/f'blender/heroes/HeroRig_{size}.blend')) as (_, target):
        target.objects = ['HeroRig']
    rig = target.objects[0]
    scene.collection.objects.link(rig)
    rig.animation_data_clear()
    body_transform = body.matrix_world.copy()
    body.parent = rig
    body.matrix_world = body_transform
    for modifier in body.modifiers:
        if modifier.type=='ARMATURE':
            modifier.object = rig
    objects.add(rig)
    source_texture = root / f'assets/{folder}/{"textures/" if folder=="heroes" else ""}{name}.webp'
    body.data.materials.clear()
    body.data.materials.append(paint(source_texture))
    base = rig.location.copy()
    for kind,(vehicle,seat) in vehicles.items():
        if not (work/'poses'/f'{name}_{kind}_0.json').exists():
            continue
        offset,bones,shapes = json.loads((work/'poses'/f'{name}_{kind}_0.json').read_text())
        for bone in rig.pose.bones:
            if bone.name not in bones:
                continue
            value = bones[bone.name]
            rest = bone.parent.bone.matrix_local.inverted()@bone.bone.matrix_local if bone.parent else bone.bone.matrix_local
            inv = rest.to_quaternion().inverted() if bone.parent else Quaternion()
            bone.rotation_quaternion = inv@Quaternion((value[3],*value[:3]))
            if bone.parent:
                bone.location = inv@(Vector(value[4:])-rest.translation)
        if body.data.shape_keys:
            for key in body.data.shape_keys.key_blocks[1:]:
                key.value = shapes.get(key.name,0)
        hip = seat.matrix_world.translation
        rig.location = base + hip + Vector((offset[0],-offset[2],offset[1]))
        centre = hip+Vector((0,-.13,.24))
        for o in vehicle.children_recursive:
            o.hide_render = False
        bpy.context.view_layer.update()
        for view,direction in [('side',Vector((-1,0,0))),('front',Vector((0,-1,0)))]:
            camera.location = centre+direction*14
            camera.rotation_euler = (-direction).to_track_quat('-Z','Y').to_euler()
            sun.rotation_euler = (-direction+Vector((.09,.30,-.62))).to_track_quat('-Z','Y').to_euler()
            scene.render.filepath = str(out/f'{kind}_{name}_{view}.jpg')
            bpy.ops.render.render(write_still=True)
        print('VIEW',kind,name,flush=True)
        for o in vehicle.children_recursive:
            o.hide_render = True
    for o in objects:
        bpy.data.objects.remove(o,do_unlink=True)
