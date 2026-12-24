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
from specs import RIDES, places


def fit(name, street=False):
    label = name+('Street' if street else '')
    size = PEOPLE[name]['size']
    bpy.ops.wm.open_mainfile(filepath=str(root/f'blender/people/{label}.blend'))
    body = bpy.data.objects[label]
    rig = body.find_armature()
    rig.data.pose_position = 'POSE'
    clips = ['drive_auto','drive_bike','drive_car']
    if name == 'Peacock':
        clips += ['sit_passenger','drive_truck','drive_scooter']
    with bpy.data.libraries.load(str(root/f'blender/heroes/HeroRig_{size}.blend')) as (src,dst):
        dst.actions = clips
    rig.animation_data_create()
    groups = [g.name for g in body.vertex_groups]
    if not body.data.shape_keys:
        body.shape_key_add(name='Basis')
    tucked = body.data.shape_keys.key_blocks.get('TrainTuck')
    train_vertices = set()
    if tucked:
        rest_tail = rig.data.bones['Tail0'].head_local
        train_vertices = {v.index for v in body.data.vertices
                          if (tucked.data[v.index].co-v.co).length_squared > 1e-8}
        # The fast stride lifts its heels into the space behind the coat.
        # Raise the upper train above them and let the long ends drop back.
        for clip in ['walk','run','sprint']:
            key = body.shape_key_add(name=clip,from_mix=False)
            for i in train_vertices:
                point = body.data.vertices[i].co
                drop = rest_tail.z-point.z
                if clip == 'walk':
                    bend = ease(0,.54,drop)
                    delta = Vector((0,.14*bend,.12*bend))
                else:
                    bend = ease(0,.31,drop)
                    tip = ease(.28,rest_tail.z-.055,drop)
                    delta = Vector((-.40*point.x*bend,.49*bend,.42*bend-.20*tip))
                key.data[i].co += delta
    for action in dst.actions:
        rig.animation_data.action = action
        rig.animation_data.action_slot = action.slots[0]
        bpy.context.scene.frame_set(1)
        transforms = [rig.pose.bones[n].matrix @ rig.data.bones[n].matrix_local.inverted() for n in groups]
        key = body.shape_key_add(name=action.name,from_mix=False)
        key.value = 0.0
        pegs = places(RIDES[action.name]) if name == 'Peacock' and action.name in RIDES else {}
        for vertex in body.data.vertices:
            owner = groups[max(vertex.groups,key=lambda g:g.weight).group]
            train = vertex.index in train_vertices
            plume = name == 'Peacock' and owner.startswith('Tail')
            foot = bool(pegs) and owner.startswith(('Foot','Toes'))
            if not (foot or train or plume or owner.startswith(('Hips','UpperLeg','Coat'))): continue
            matrix = sum((transforms[g.group]*g.weight for g in vertex.groups), transforms[0]*0)
            p = matrix @ vertex.co
            if foot:
                peg = pegs['Socket_Peg_'+owner[-1]]
                if abs(p.x-peg.x) < .048 and abs(p.y-peg.y) < .041 and vertex.co.z < .055:
                    amount = (1-ease(.039,.048,abs(p.x-peg.x)))*(1-ease(.029,.041,abs(p.y-peg.y)))
                    delta = Vector((0,0,amount*(peg.z+.003-p.z)))
                    key.data[vertex.index].co += matrix.to_3x3().inverted() @ delta
                continue
            if train or plume:
                rest_tail = rig.data.bones['Tail0'].head_local
                length = ease(0,rest_tail.z-.055,rest_tail.z-vertex.co.z)
                tail = rig.pose.bones['Tail0'].head
                if action.name == 'sit_passenger':
                    target = tail+Vector((vertex.co.x*.34+.12*length,-.042+.075*length,.110+.040*length))
                else:
                    reach = .208 if action.name in ('drive_bike','drive_scooter') else .11
                    target = tail+Vector((
                        vertex.co.x*(.65 if train else .34)+.201*length,
                        -.026+reach*length,
                        .089+.043*length,
                    ))
                key.data[vertex.index].co += matrix.to_3x3().inverted() @ (target-p)
                continue
            # Keep the front and sides free where the legs hang over the edge.
            amount = (1-ease(.198,.254,abs(p.x)))*ease(-.16,-.104,p.y)*(1-ease(.12,.175,p.y))
            if name == "Peacock" and action.name in RIDES and owner.startswith(("Hips","UpperLeg")) and p.z < .78:
                delta = Vector((0,0,(.625-p.z)*amount))
                key.data[vertex.index].co += matrix.to_3x3().inverted() @ delta
                continue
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
    bpy.ops.export_scene.gltf(filepath=str(root/f'assets/people/{label}.glb'),use_selection=True,
        export_format='GLB',export_animations=False,export_yup=True,export_def_bones=False,
        export_image_format='NONE',export_morph_normal=False)


if __name__ == '__main__':
    for name in sys.argv[sys.argv.index('--')+1:]: fit(name)
