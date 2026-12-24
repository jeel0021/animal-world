"""Play all actions on each exported skin and measure all five rides in millimetres.
blender -b --factory-startup --python-exit-code 1 -P scripts/hero/check_person.py -- Fox Goat
"""
import sys
from pathlib import Path
from time import perf_counter

import bpy
import numpy as np

root = Path.cwd()
sys.path.insert(0, str(root/'scripts/hero'))
from build_person import PEOPLE
from specs import TRICKS, BAR, RIDES, SAME, places


def check(name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    size = PEOPLE[name]['size']
    bpy.ops.wm.open_mainfile(filepath=str(root/f'blender/heroes/HeroRig_{size}.blend'))
    sc = bpy.context.scene
    rig = sc.objects['HeroRig']
    old = set(sc.objects)
    start = perf_counter()
    bpy.ops.import_scene.gltf(filepath=str(root/f'assets/people/{name}.glb'), disable_bone_shape=True)
    print('IMPORT',name,round(1000*(perf_counter()-start),1),'ms')
    body, = [o for o in set(sc.objects)-old if o.type == 'MESH']
    src = body.find_armature()
    assert len(src.data.bones) == len(rig.data.bones) == 77
    for b in rig.data.bones:
        other = src.data.bones[b.name]
        assert (b.parent.name if b.parent else None) == (other.parent.name if other.parent else None)
        if b.name.startswith(('Hips','Root','Spine','Chest','UpperLeg','LowerLeg','Foot','Toes')):
            assert (b.head_local-other.head_local).length < .0001, b.name
    # Express the articulated fingers in the size's wrist frame. This is the
    # target reached by Contact, which preserves the rotation of the hand.
    transform = {sd:rig.data.bones['Hand'+sd].matrix_local @ src.data.bones['Hand'+sd].matrix_local.inverted() for sd in 'LR'}
    for v in body.data.vertices:
        joint = body.vertex_groups[max(v.groups,key=lambda g:g.weight).group].name
        if joint.startswith(('Hand','Index','Middle','Ring','Pinky','Thumb')):
            v.co = transform[joint[-1]] @ v.co
            if body.data.shape_keys:
                for key in body.data.shape_keys.key_blocks: key.data[v.index].co = v.co
    reach = {}
    for sd in 'LR':
        a,b,c = (src.data.bones[j+sd].head_local for j in ('UpperArm','LowerArm','Hand'))
        reach[sd] = (a,.999*((b-a).length+(b-c).length))
    matrix = body.matrix_world.copy()
    body.parent = rig
    body.matrix_world = matrix
    for m in body.modifiers:
        if m.type == 'ARMATURE': m.object = rig
    groups = [g.name for g in body.vertex_groups]
    owner = [groups[max(v.groups,key=lambda g:g.weight).group] for v in body.data.vertices]
    def indices(*parts):
        return np.array([i for i,n in enumerate(owner) if n.startswith(parts)],int)
    seat = indices('Hips','UpperLeg')
    soles = {s:indices('Foot'+s,'Toes'+s) for s in 'LR'}
    fingers = {(s,n):indices(n+s,n+'2'+s,n+'3'+s) for s in 'LR' for n in ('Index','Middle','Ring','Pinky')}
    assert len(bpy.data.actions) == 103
    p = np.empty((len(owner),3),np.float32)
    errors = []
    for action in bpy.data.actions:
        rig.animation_data.action = action
        rig.animation_data.action_slot = action.slots[0]
        clip = action.name
        for key in (body.data.shape_keys.key_blocks[1:] if body.data.shape_keys else []):
            key.value = float(key.name == clip)
        rides = [RIDES[clip],*SAME.get(clip,())] if clip in RIDES and clip not in TRICKS else []
        sockets = {ride:places(ride) for ride in rides}
        gaps = {ride:[[],[],[]] for ride in rides}
        for f in range(1,int(action.frame_range[1])+1):
            sc.frame_set(f)
            body.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices.foreach_get('co',p.ravel())
            assert np.isfinite(p).all()
            if f == 1: first = p.copy()
            for ride,spot in sockets.items():
                hand,foot,hip = gaps[ride]
                q = p[seat]
                patch = q[(abs(q[:,0]) < .19)&(q[:,1] > -.09)&(q[:,1] < .11)]
                hip.append(patch[:,2].min()-.625)
                for s in 'LR':
                    grip,peg = spot['Socket_Grip_'+s],spot['Socket_Peg_'+s]
                    shoulder = rig.pose.bones['Shoulder'+s]
                    start = shoulder.matrix @ shoulder.bone.matrix_local.inverted() @ reach[s][0]
                    assert (rig.pose.bones['Hand'+s].head-start).length <= reach[s][1]+.01, (name,clip,'reach')
                    axis = np.array((rig.pose.bones['Index'+s].head-rig.pose.bones['Pinky'+s].head).normalized())
                    for n in ('Index','Middle','Ring','Pinky'):
                        delta = p[fingers[s,n]]-grip
                        hand.append(np.linalg.norm(delta-np.outer(delta@axis,axis),axis=1).min()-BAR[clip])
                    q = p[soles[s]]
                    foot.append(q[(abs(q[:,1]-peg.y)<.03)&(abs(q[:,0]-peg.x)<.04),2].min()-peg.z)
        if action.use_cyclic and np.linalg.norm(first-p,axis=1).max() > .002: errors.append(clip)
        for ride,measures in gaps.items():
            mm = [round(float(max(map(abs,v)))*1000,2) for v in measures]
            print('RIDE',name,ride,*mm)
            if max(mm) > 10: errors.append(ride)
    print('ACTIONS',name,len(bpy.data.actions),errors or 'OK',flush=True)
    return errors


if __name__ == '__main__':
    failures = [n for n in sys.argv[sys.argv.index('--')+1:] if check(n)]
    assert not failures, failures
