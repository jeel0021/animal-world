"""Render installed riding clips against real model sockets from a HeroRig blend."""
import bpy
import bmesh
import json
import sys
import subprocess
from pathlib import Path
from mathutils import Vector as V, Quaternion as Q

root = Path.cwd()
sys.path.insert(0,str(root/'scripts/hero'))
from specs import SIZES, RIDES, places, driver_targets, DRIVER

out = root/'tmp/drivers'
out.mkdir(parents=True,exist_ok=True)
size = Path(bpy.data.filepath).stem.split('_')[1]
hero = SIZES[size]
sc = bpy.context.scene
rig = bpy.data.objects['HeroRig']
rig.animation_data.action = None
for o in sc.objects:
    o.hide_render = True
old = set(sc.objects)
bpy.ops.import_scene.gltf(filepath=str(root/f'assets/heroes/{hero}.glb'),disable_bone_shape=True)
h = next(o for o in set(sc.objects)-old if o.type=='MESH' and o.find_armature())
mw = h.matrix_world.copy()
h.parent = rig
h.matrix_world = mw
for mod in h.modifiers:
    if mod.type=='ARMATURE':
        mod.object = rig
m = bpy.data.materials.new('Driver')
m.use_nodes = True
tree = m.node_tree
im = tree.nodes.new('ShaderNodeTexImage')
im.image = bpy.data.images.load(str(root/f'assets/heroes/textures/{hero}.webp'))
tree.links.new(im.outputs[0],tree.nodes['Principled BSDF'].inputs['Base Color'])
h.data.materials.clear()
h.data.materials.append(m)
samples = out/f'{size}.samples'
(out/'project.godot').write_text('config_version=5\n')
subprocess.run(['godot','--headless','--path',str(out),'--script',str(root/'scripts/hero/pack.gd'),'--',
                str(root/f'assets/heroes/motion/HeroMotion_{size}.res'),str(samples)],check=True)
tracks = {}
for line in samples.open():
    clip,name,row = json.loads(line)
    if not clip.startswith(('drive_','cab_')):
        continue
    bone = rig.data.bones[name]
    rest = bone.parent.matrix_local.inverted()@bone.matrix_local if bone.parent else bone.matrix_local
    inv = rest.to_quaternion().inverted() if bone.parent else Q()
    value = [inv@(V(q)-rest.translation) if len(q)==3 else inv@Q((q[3],*q[:3])) for q in row]
    tracks.setdefault(clip,[]).append((name,value))
samples.unlink()
def pose(clip,frame):
    for key,values in tracks[clip]:
        bone = rig.pose.bones[key]
        value = values[frame]
        if len(value)==3:
            bone.location = value
        else:
            bone.rotation_quaternion = value
    bpy.context.view_layer.update()


# Measure the weighted surface, including clothing, at every saved key.
owners = [h.vertex_groups[max(v.groups,key=lambda g:g.weight).group].name for v in h.data.vertices]
hips = [i for i,n in enumerate(owners) if n.startswith(('Hips','UpperLeg'))]
feet = {s:[i for i,n in enumerate(owners) if n.startswith(('Foot'+s,'Toes'+s))] for s in 'LR'}
for clip in ('drive_scooter','drive_truck','cab_up','cab_down'):
    errors = []
    count = len(tracks[clip][0][1])
    for frame in range(count):
        pose(clip,frame)
        obj = h.evaluated_get(bpy.context.evaluated_depsgraph_get())
        def point(i):
            return obj.matrix_world @ obj.data.vertices[i].co
        if clip in DRIVER:
            z = min(p.z for p in map(point,hips) if abs(p.x)<.15 and -.065<p.y<.11)
            errors.append(abs(z-.625))
        else:
            t = frame if clip=='cab_up' else count-1-frame
            for side,level in [('L',0 if t<=2 else .3 if 11<=t<=22 else .6 if t>=31 else None),
                               ('R',0 if t<=12 else .6 if t>=23 else None)]:
                if level is not None:
                    errors.append(abs(min(point(i).z for i in feet[side])-level))
    assert max(errors)<.01,(hero,clip,max(errors))
    print('FIT',hero,clip,round(1000*max(errors),3),'mm',flush=True)

with bpy.data.libraries.load(str(root/'blender/traffic/Traffic.blend')) as (src,dst):
    dst.objects = src.objects
for o in dst.objects:
    sc.collection.objects.link(o)
    o.hide_render = True
r = sc.render
r.engine = 'BLENDER_EEVEE'
sc.eevee.taa_render_samples = 5
r.resolution_x,r.resolution_y,r.resolution_percentage = 1000,900,100
sc.view_settings.view_transform = 'Standard'
r.image_settings.file_format = 'PNG'
sc.world = bpy.data.worlds.new('Day')
sc.world.use_nodes = True
sc.world.node_tree.nodes['Background'].inputs[0].default_value = (.74,.78,.84,1)
sun = bpy.data.objects.new('Sun',bpy.data.lights.new('Sun','SUN'))
sun.data.energy = 1.7
sc.collection.objects.link(sun)
cam = sc.camera = bpy.data.objects.new('Cam',bpy.data.cameras.new('Cam'))
sc.collection.objects.link(cam)
cam.data.type = 'ORTHO'
for vehicle in bpy.data.objects['Traffic'].children:
    if vehicle.name.endswith('_Far'):
        continue
    name = vehicle.name
    if '--' in sys.argv and name not in sys.argv[sys.argv.index('--')+1:]:
        continue
    clip = {'TempoVan':'drive_auto','DeliveryScooter':'drive_scooter',
            'MiniVan':'drive_car','TaxiCar':'drive_car'}.get(name,'drive_truck')
    pose(clip,0)
    objects = vehicle.children_recursive
    sockets = {o.name.split('__')[-1]:o for o in objects}
    seat = sockets['Socket_Seat_Driver'].location
    vehicle.location = V((0,0,.625))-seat
    for o in objects:
        o.hide_render = False
    bpy.context.view_layer.update()
    ref = driver_targets(clip) if clip in DRIVER else places(RIDES[clip])
    for k in ('Socket_Grip_L','Socket_Grip_R','Socket_Peg_L','Socket_Peg_R'):
        assert (ref[k]-sockets[k].matrix_world.translation).length < .0001,(name,k)
    if 'Window_Lower' in sockets:
        # Apply the exact same local clipping planes as driver_windows.gdshader.
        low,high = [sockets[k].location for k in ('Window_Lower','Window_Upper')]
        me = bpy.data.objects[name+'_Shell'].data
        bm = bmesh.new()
        bm.from_mesh(me)
        for origin,axis in [(low,(0,0,1)),(high,(0,0,1)),(high,(0,1,0))]:
            bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
                                   plane_co=origin,plane_no=axis,dist=.00001)
        for f in list(bm.faces):
            c = f.calc_center_median()
            if low.z<c.z<high.z and c.y<high.y:
                bm.faces.remove(f)
        bm.to_mesh(me)
        bm.free()
    cam.data.ortho_scale = 2.55
    centre = V((0,-.16,.83))
    for tag,d in [('side',V((-1,0,0))),('front',V((0,-1,0)))]:
        cam.location = centre+d*12
        cam.rotation_euler = sun.rotation_euler = (-d).to_track_quat('-Z','Y').to_euler()
        r.filepath = str(out/f'{name}_{hero}_{tag}.png')
        bpy.ops.render.render(write_still=True)
    print('DRIVER',name,hero,clip)
    for o in objects:
        o.hide_render = True
