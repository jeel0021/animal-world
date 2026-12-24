"""Fold the cloth under the thighs onto the seat, using the inverse skin transform.
blender -b --factory-startup --python-exit-code 1 -P scripts/hero/fit_seat.py -- Fox Goat
"""
import sys
from pathlib import Path

import bpy
from mathutils import Vector

root = Path.cwd()
sys.path.insert(0, str(root/'scripts/hero'))
from build_person import PEOPLE, ease


def fit(name):
    size = PEOPLE[name]['size']
    bpy.ops.wm.open_mainfile(filepath=str(root/f'blender/people/{name}.blend'))
    body = bpy.data.objects[name]
    rig = body.find_armature()
    rig.data.pose_position = 'POSE'
    clips = ['drive_auto','drive_bike','drive_car']
    with bpy.data.libraries.load(str(root/f'blender/heroes/HeroRig_{size}.blend')) as (src,dst):
        dst.actions = clips
    rig.animation_data_create()
    groups = [g.name for g in body.vertex_groups]
    if not body.data.shape_keys:
        body.shape_key_add(name='Basis')
    for action in dst.actions:
        rig.animation_data.action = action
        rig.animation_data.action_slot = action.slots[0]
        bpy.context.scene.frame_set(1)
        transforms = [rig.pose.bones[n].matrix @ rig.data.bones[n].matrix_local.inverted() for n in groups]
        key = body.shape_key_add(name=action.name,from_mix=False)
        key.value = 0.0
        for vertex in body.data.vertices:
            owner = groups[max(vertex.groups,key=lambda g:g.weight).group]
            if not owner.startswith(('Hips','UpperLeg','Coat')): continue
            matrix = sum((transforms[g.group]*g.weight for g in vertex.groups), transforms[0]*0)
            p = matrix @ vertex.co
            # Keep the front and sides free where the legs hang over the edge.
            amount = (1-ease(.198,.254,abs(p.x)))*ease(-.16,-.104,p.y)*(1-ease(.12,.175,p.y))
            if p.z < .625 and amount:
                delta = Vector((0,0,(.625-p.z)*amount))
                key.data[vertex.index].co += matrix.to_3x3().inverted() @ delta
    rig.animation_data_clear()
    for bone in rig.pose.bones: bone.matrix_basis.identity()
    for action in dst.actions: bpy.data.actions.remove(action)
    bpy.context.view_layer.update()
    body.data.materials[0].node_tree.nodes.remove(next(n for n in body.data.materials[0].node_tree.nodes if n.type == 'TEX_IMAGE'))
    bpy.ops.object.select_all(action='DESELECT')
    body.select_set(True)
    rig.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(root/f'assets/people/{name}.glb'),use_selection=True,
        export_format='GLB',export_animations=False,export_yup=True,export_def_bones=False,
        export_image_format='NONE',export_morph_normal=False)


if __name__ == '__main__':
    for name in sys.argv[sys.argv.index('--')+1:]: fit(name)
