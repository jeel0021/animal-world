"""Play every clip on its hero and measure contact, grip and clearance.
blender -b blender/heroes/HeroRig_Male.blend --python-exit-code 1 -P scripts/hero/check_motion.py"""
import bpy, math, sys, json, subprocess
from pathlib import Path
from mathutils import Vector as V, Quaternion as Q
from mathutils.bvhtree import BVHTree as T
root = Path.cwd(); sys.path.insert(0, str(root/'scripts/hero')); from specs import TRICKS, RIDES, SAME, BAR, SIZES, places, DRIVER, driver_targets
size = Path(bpy.data.filepath).stem.split('_')[1]; hero = SIZES[size]; sc = bpy.context.scene; rig = bpy.data.objects['HeroRig']; bad = []
borrowed = '--' in sys.argv and sys.argv[-1].endswith('.glb')
model = Path(sys.argv[-1]) if borrowed else root/f'assets/heroes/{hero}.glb'
old = set(sc.objects); bpy.ops.import_scene.gltf(filepath=str(model), disable_bone_shape=True); new = set(sc.objects)-old
h = next(o for o in new if o.type == 'MESH' and o.find_armature()); src = h.find_armature()
for b in rig.data.bones:
    o = src.data.bones[b.name]; assert (o.parent.name if o.parent else None) == (b.parent.name if b.parent else None) and (borrowed or (o.head_local-b.head_local).length < 1e-4), b.name
assert len(src.data.bones) == len(rig.data.bones) == 77
if borrowed:
    rig = src; rig.animation_data_create()
mw = h.matrix_world.copy(); h.parent = rig; h.matrix_world = mw
for m in h.modifiers:
    if m.type == 'ARMATURE': m.object = rig
gn = {g.index: g.name for g in h.vertex_groups}; own = [gn[max(v.groups, key=lambda g: g.weight).group] for v in h.data.vertices]; idx = lambda *k: [i for i, n in enumerate(own) if n.startswith(k)]
tail = [p.vertices[:] for p in h.data.polygons if all(own[v].startswith('Tail') for v in p.vertices)]; sole = {s: idx('Foot'+s, 'Toes'+s) for s in 'LR'}
part = {n+s: idx(n+s, n+'2'+s, n+'3'+s) for n in ('Index', 'Middle', 'Ring', 'Pinky') for s in 'LR'}
def pts():
    e = h.evaluated_get(bpy.context.evaluated_depsgraph_get()); return [e.matrix_world @ v.co for v in e.data.vertices]
def feather_ease(x):
    t = max(0,min(1,x))
    return t*t*(3-2*t)
travel = dict(fight_forward=(0, 1), fight_back=(0, -1), fight_left=(-1, 0), fight_right=(1, 0))
bird = Path(bpy.data.filepath).stem.startswith('BirdRig_')
assert len(bpy.data.actions) == (10 if bird else 107)
prefix = 'Bird' if bird else 'Hero'
feet = set(sole['L']+sole['R'])
hands = {s: [i for i, n in enumerate(own) if n.endswith(s) and n.startswith(('Hand', 'Index', 'Middle', 'Ring', 'Pinky'))] for s in 'LR'}
seat = idx('Hips', 'UpperLeg')
finishers = {'headbutt','claw_left','claw_right','wing_slap','back_kick','spin_kick','tail_sweep'}
# Exclude shared seams at the wrist and shoulder from the intersection test.
groups = {'body': ('Chest','Spine','Hips','Head','Jaw','Neck','UpperLeg','LowerLeg','Ear','Coat','Brow','Eye','Lid','Tail')}
for side in 'LR':
    groups[side] = tuple(n+j+side for n in ('Hand','Index','Middle','Ring','Pinky','Thumb') for j in ('','2','3'))
faces = {k:[q.vertices[:] for q in h.data.polygons if all(own[i].startswith(names) for i in q.vertices)] for k,names in groups.items()}
# Replay the serialized library on the real weighted mesh. GLTF joint keys
# are local transforms, Blender pose channels are relative to the bind pose.
samples = root/f'tmp/{prefix}_{size}.samples'
pack = root/'scripts/hero/pack.gd'
lib = root/f'assets/heroes/motion/{prefix}Motion_{size}.res'
project = root/'tmp/pack'
project.mkdir(exist_ok=True); (project/'project.godot').write_text('config_version=5\n')
subprocess.run(['godot','--headless','--path',str(project),'--script',str(pack),'--',str(lib),str(samples)], check=True, timeout=90)
tracks = {}
for line in samples.open():
    clip, name, row = json.loads(line)
    b = rig.pose.bones[name]
    rest = b.parent.bone.matrix_local.inverted() @ b.bone.matrix_local if b.parent else b.bone.matrix_local
    inv = rest.to_quaternion().inverted() if b.parent else Q()
    if len(row[0]) == 3:
        keys = [inv @ (V(q)-rest.translation) for q in row]; channel = 'location'
    else:
        keys = [inv @ Q((w,x,y,z)) for x,y,z,w in row]; channel = 'rotation_quaternion'
    tracks.setdefault(clip, []).append((b, channel, keys))
assert set(tracks) == set(bpy.data.actions.keys())
rig.animation_data.action = None
for act in sorted(bpy.data.actions, key=lambda a: a.name):
    for bone in rig.pose.bones: bone.rotation_quaternion = Q(); bone.location = V()
    obs = []; trees = []; grips = []; clip = act.name; lying = clip.startswith(('fall', 'get_up')); N = int(act.frame_range[1])
    veh = RIDES.get(clip)
    if veh:
        b = set(sc.objects); bpy.ops.import_scene.gltf(filepath=str(root/f'assets/{veh}.glb'), disable_bone_shape=True); obs = list(set(sc.objects)-b); off = V((0, 0, .625))-next(o for o in obs if o.name.startswith('Socket_Seat_Driver')).matrix_world.translation
        for o in obs:
            if not o.parent: o.location += off
        bpy.context.view_layer.update(); solid = [o for o in obs if o.type == 'MESH' and o.name != 'Glass']
        trees = [(o.name, T.FromPolygons([o.matrix_world @ q.co for q in o.data.vertices], [q.vertices[:] for q in o.data.polygons])) for o in solid]
    mirror_error = 0.0
    low = (9, 0); hit = {}; vel = []; prev = None; first = None; step = 0; touch = {}; spot = {}
    if clip in DRIVER:
        spot = driver_targets(clip)
    if veh:
        spot = places(veh)
        for other in SAME.get(clip, ()):
            q = places(other); far = max((q[k]-spot[k]).length for k in spot if k.startswith(('Socket_Grip', 'Socket_Peg')))
            if far > .002: bad.append((clip, other, 'is touched elsewhere', round(far, 3)))
    for f in range(1, N+1):
        for bone, channel, keys in tracks[clip]: setattr(bone, channel, keys[f-1])
        if bird and h.data.shape_keys:
            # Match the wing and fan timing in flight.gd.
            if clip=='fly_takeoff': amount = feather_ease((f-2)/3)
            elif clip=='fly_land': amount = feather_ease((22-f)/5)
            elif clip=='fan_show': amount = feather_ease((f-1)/18)*(1-feather_ease((f-54)/19))
            else: amount = 1
            for key in h.data.shape_keys.key_blocks[1:]:
                key.value = amount if key.name == ('Fan' if clip=='fan_show' else 'Wings') else 0
        bpy.context.view_layer.update()
        before = low; p = pts(); z = min((q.z, own[i]) for i, q in enumerate(p) if not (lying and own[i].startswith(('Coat', 'Tail0', 'Tail1', 'Tail2', 'Tail3')))); low = min(low, z)
        if bird:
            grounded = (clip=='fly_takeoff' and f<=7) or (clip=='fly_land' and f>=12) or clip=='fan_show'
            if not grounded and clip in ('fly_takeoff','fly_land'): low = before
            bones = rig.pose.bones
            if clip.startswith('fly_') and clip not in ('fly_bank_l', 'fly_bank_r'):
                left, right = (bones['Hand'+side].head for side in 'LR')
                error = (V((-left.x,left.y,left.z))-right).length
                mirror_error = max(mirror_error, error)
                if error > .01: bad.append((clip,f-1,'wing positions differ',round(error*1000,1)))
            core = T.FromPolygons(p,faces['body'])
            for s in 'LR':
                u,l,w = [bones[k+s] for k in ('UpperArm','LowerArm','Hand')]
                # Feather roots and sleeves overlap the shirt. Check the arm
                # itself from just outside the shoulder socket to the palm.
                for start,end in ((u.head.lerp(l.head,.4),l.head),(l.head,w.head),(w.head,w.tail)):
                    if core.ray_cast(start,end-start,(end-start).length)[0] is not None:
                        bad.append((clip,f-1,s,'arm crosses torso'))
                elbow = math.degrees(u.vector.angle(l.vector))
                wrist = math.degrees(l.vector.angle(w.vector))
                if elbow > 87 or wrist > 75: bad.append((clip,f,s,elbow,wrist))
            if grounded:
                touch.setdefault('ground',[]).append(1000*min(p[i].z for i in feet))
            if f == 1: heights = []
            heights.append(bones['Chest'].head.z)
        if clip in finishers:
            toe = rig.pose.bones['ToesL'].head.xy
            if f == 1: pivot = toe.copy()
            touch.setdefault('pivot', []).append((toe-pivot).length*1000)
            touch.setdefault('support', []).append(min(p[i].z for i in sole['L'])*1000)
            parts = {k:T.FromPolygons(p,faces[k]) for k in groups}
            for a,b in (('L','body'),('R','body'),('L','R')):
                if parts[a].overlap(parts[b]): bad.append((clip, f-1, 'intersection', a, b))
        if clip in ('cab_up','cab_down'):
            step_frame = f-1 if clip == 'cab_up' else N-f
            for s,level in [('L',0 if step_frame<=2 else .3 if 11<=step_frame<=22 else .6 if step_frame>=31 else None),
                            ('R',0 if step_frame<=12 else .6 if step_frame>=23 else None)]:
                if level is not None:
                    touch.setdefault('tread'+s,[]).append(1000*(min(p[i].z for i in sole[s])-level))
        if clip == 'repair_engine':
            touch.setdefault('bonnet',[]).append(1000*(min(p[i].z for i in hands['L']+idx('ThumbL','Thumb2L'))-.94))
        if clip in ('hand_over','take_item') and f in (17,18):
            for finger in ('Index','Middle','Ring','Pinky'):
                touch.setdefault('parcel',[]).append(1000*(min(math.hypot(p[i].y+.52,p[i].z-1.12) for i in part[finger+'R'])-.016))
        if clip in ('sit_down','stand_up','sit_salon','sit_bench'):
            for s in 'LR':
                touch.setdefault('floor'+s,[]).append(min(p[i].z for i in sole[s])*1000)
        if clip in DRIVER or clip in ('sit_bench','sit_salon') or (clip=='sit_down' and f==N) or (clip=='stand_up' and f==1):
            z = min(p[i].z for i in seat if abs(p[i].x) < .205 and -.065 < p[i].y < .11)
            touch.setdefault('seat', []).append(1000*(z-(.625 if clip in DRIVER else .45)))
        if clip in ('climb_up', 'climb_low'):
            floor = -2.2 if clip == 'climb_up' else -1.2
            low = min(before, min((q.z-(floor if q.y > .46 else 0),own[i]) for i,q in enumerate(p) if i in feet))
            if f-1 <= (18 if clip == 'climb_up' else 6):
                for s in 'LR':
                    touch.setdefault('palm'+s, []).append(1000*min(p[i].z for i in hands[s] if p[i].y <= .46))
        if clip == 'vault':
            y = (f-1-8)*.125
            low = min([low]+[(p[i].z-1, own[i]) for i in feet if abs(p[i].y-y) < .095])
            if 6 <= f-1 <= 9:
                touch.setdefault('palmL', []).append(1000*(min(p[i].z for i in hands['L'] if abs(p[i].y-y) < .095)-1))
        if clip in ('slam','pounce') and f == 17:
            for s in 'LR':
                touch.setdefault('strike'+s, []).append(1000*min(p[i].z for i in hands[s]+idx('Thumb'+s,'Thumb2'+s)))
        if first is None: first = p
        if prev:
            step = max(step, max((a-b).length for a, b in zip(p, prev)))
            for s in 'LR':
                c = [i for i in sole[s] if p[i].z < .012 and prev[i].z < .012]
                if c:
                    dx, dy = travel.get(clip, (0, 1))
                    vel += [((p[i].x-prev[i].x)*dx+(p[i].y-prev[i].y)*dy)*24 for i in c]
        for n, t in trees:
            if t.overlap(T.FromPolygons(p, tail)): hit[n] = hit.get(n, 0)+1
        if clip in DRIVER or (veh and (clip in TRICKS or f % 8 == 1)):   # every finger lies on the bar and the ball of the foot stands on its rest, in millimetres
            for s in 'LR':
                if clip == 'bike_cheer' and s == 'L': continue
                c, e = spot['Socket_Grip_'+s], spot['Socket_Peg_'+s]; a = [rig.pose.bones[n+s].head for n in ('Index', 'Pinky')]; axis = (a[0]-a[1]).normalized()
                for n in ('Index', 'Middle', 'Ring', 'Pinky'): touch.setdefault('finger', []).append((min(((p[i]-c)-axis*(p[i]-c).dot(axis)).length for i in part[n+s])-(DRIVER[clip][2] if clip in DRIVER else BAR[clip]))*1000)
                if clip in TRICKS and clip != 'bike_cheer': continue
                touch.setdefault('foot', []).append((min(p[i].z for i in sole[s] if abs(p[i].y-e.y) < .03)-e.z)*1000)
        prev = p
    loop = max((a-b).length for a, b in zip(first, prev)); msg = f'{clip:14} frames {N:3} lowest {low[0]*1000:6.1f} mm {low[1]:7} max step {step:.3f} end gap {loop:.4f}'
    if clip in travel or clip in ('charge', 'balance', 'walk', 'run', 'sprint', 'run_scared', 'wade'):
        vel.sort(); m = vel[len(vel)//2]; msg += f' ground speed {m:.2f} m/s, slide p10-p90 {vel[len(vel)//10]:.2f}..{vel[len(vel)*9//10]:.2f}'
    if bird and clip.startswith('fly_') and clip not in ('fly_bank_l', 'fly_bank_r'):
        msg += f' hand mirror error {mirror_error*1000:.2f} mm'
    if touch: msg += ' '+' '.join(f'{k} gap {min(v):.0f}..{max(v):.0f} mm' for k, v in touch.items())+f' tail hits {hit}'
    if clip in ('fly_flap','fly_climb','fly_hover') and max(heights[3:6]) < heights[0]+.015: bad.append((clip,'heave'))
    if act.use_cyclic and loop > .002: bad.append((clip, 'loop'))
    if low[0] < -.021 and not veh and (not bird or clip in ('fly_takeoff','fly_land','fan_show')): bad.append((clip, 'ground', low))
    for k, v in touch.items():
        if min(v) < -11 or max(v) > 6: bad.append((clip, k+' does not touch', round(min(v)), round(max(v))))
    if hit: bad.append((clip, 'tail', hit))
    print('MOTION', size, msg)
    for o in obs: bpy.data.objects.remove(o, do_unlink=True)
print('MOTION', size, 'ISSUES' if bad else 'PASSED', bad)
if not borrowed:
    sys.path.insert(0, str(root/'scripts/models')); import quality; quality.stamp(f'{prefix}Motion_{size}', not bad, str(bad)[:200] if bad else 'flight contacts and joint limits' if bird else 'touches every vehicle')

if bad: raise RuntimeError(bad)
