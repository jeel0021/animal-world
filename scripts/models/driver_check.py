"""Render installed riding clips against real model sockets from a HeroRig blend."""
import bpy
import bmesh
import json
import re
import sys
import subprocess
from pathlib import Path
from mathutils import Vector as V, Quaternion as Q
from itertools import product

root = Path.cwd()
sys.path.insert(0,str(root/'scripts/hero'))
from specs import SIZES

out = root/'tmp/drivers'
out.mkdir(parents=True,exist_ok=True)
size = Path(bpy.data.filepath).stem.split('_')[1]
args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
moving = 'moving' in args
audit = 'audit' in args or moving
hero = 'Macaque' if moving else SIZES[size]
model_path = 'people/MacaqueStreet' if moving else f'heroes/{hero}'
texture_path = 'people/Macaque' if moving else f'heroes/textures/{hero}'
sc = bpy.context.scene
rig = bpy.data.objects['HeroRig']
rig.animation_data.action = None
for o in sc.objects:
    o.hide_render = True
old = set(sc.objects)
bpy.ops.import_scene.gltf(filepath=str(root/f'assets/{model_path}.glb'),disable_bone_shape=True)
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
im.image = bpy.data.images.load(str(root/f'assets/{texture_path}.webp'))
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
    if moving or not clip.startswith('cab_'):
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
feet = {s:[i for i,n in enumerate(owners) if n.startswith(('Foot'+s,'Toes'+s))] for s in 'LR'}
for clip in (() if moving else ('cab_up','cab_down')):
    errors = []
    count = len(tracks[clip][0][1])
    for frame in range(count):
        pose(clip,frame)
        obj = h.evaluated_get(bpy.context.evaluated_depsgraph_get())
        def point(i):
            return obj.matrix_world @ obj.data.vertices[i].co
        t = frame if clip=='cab_up' else count-1-frame
        for side,level in [('L',0 if t<=2 else .3 if 11<=t<=22 else .6 if t>=31 else None),
                               ('R',0 if t<=12 else .6 if t>=23 else None)]:
            if level is not None:
                errors.append(abs(min(point(i).z for i in feet[side])-level))
    assert max(errors)<.01,(hero,clip,max(errors))
    print('FIT',hero,clip,round(1000*max(errors),3),'mm',flush=True)

vehicles = []
fleets = {}
for kind,model,part,clip in re.findall(r'"(\w+)": \{"model": "([^"]+)", (?:"part": "([^"]+)", )?"clip": "([^"]+)"',(root/'scripts/vehicles.gd').read_text()):
    name = part or model.split('/')[-1]
    if model not in fleets:
        old = set(sc.objects)
        bpy.ops.import_scene.gltf(filepath=str(root/f'assets/{model}.glb'))
        fleets[model] = set(sc.objects)-old
        for o in fleets[model]:
            o.hide_render = True
    vehicle = next(o for o in fleets[model] if o.name==name)
    paint = m.copy()
    next(n for n in paint.node_tree.nodes if n.type=='TEX_IMAGE').image = bpy.data.images.load(str(root/f'assets/{model}.webp'),check_existing=True)
    vehicles.append((name,vehicle,kind,paint))


# Read the neutral frame after Godot solves the joints and the seat fit.
def solved(kind):
    offset,bones = json.loads((out/'poses'/f'{hero}_{kind}.json').read_text())
    for bone in rig.pose.bones:
        q = bones[bone.name]
        rest = bone.parent.bone.matrix_local.inverted()@bone.bone.matrix_local if bone.parent else bone.bone.matrix_local
        inv = rest.to_quaternion().inverted() if bone.parent else Q()
        bone.rotation_quaternion = inv@Q((q[3],*q[:3]))
        if bone.name=='Hips':
            bone.location = inv@(V(q[4:])-rest.translation)
    return offset


def tail_clearance(objects):
    from mathutils.bvhtree import BVHTree
    obj = h.evaluated_get(bpy.context.evaluated_depsgraph_get())
    coords = [obj.matrix_world @ v.co for v in obj.data.vertices]
    tail = [p.vertices[:] for p in obj.data.polygons if all(owners[i].startswith('Tail') for i in p.vertices)]
    coat = [p.vertices[:] for p in obj.data.polygons if all(owners[i].startswith('Coat') for i in p.vertices)]
    tree = BVHTree.FromPolygons(coords,tail)
    crossings = {}
    if coat:
        crossings['coat'] = len(tree.overlap(BVHTree.FromPolygons(coords,coat)))
    for o in objects:
        if o.type=='MESH':
            vehicle_tree = BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices],
                                                 [p.vertices[:] for p in o.data.polygons])
            hits = tree.overlap(vehicle_tree)
            if hits:
                crossings[o.name] = len(hits)
    print('TAIL',hero,name,crossings,flush=True)


glass = bpy.data.materials.new('Cab glass')
glass.diffuse_color = (.31,.40,.43,.17)
shader = glass.node_tree.nodes.get('Principled BSDF')
shader.inputs['Base Color'].default_value = (.31,.40,.43,1)
shader.inputs['Roughness'].default_value = .15
shader.inputs['Alpha'].default_value = .17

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
for name,vehicle,kind,paint in vehicles:
    objects = vehicle.children_recursive
    sockets = {o.name.split('.')[0]:o for o in objects}
    seat = sockets['Socket_Seat_Driver'].matrix_world.translation.copy()
    if moving and not (out/'poses'/f'Macaque_{kind}.json').exists():
        continue
    if args and not audit and name not in args:
        continue
    offset = solved(kind)
    vehicle.location += V((0,0,-offset))-seat
    for o in objects:
        o.hide_render = False
        if o.type=='MESH':
            o.data.materials.clear()
            o.data.materials.append(glass if o.name.startswith("Glass") else paint)
    bpy.context.view_layer.update()
    if 'Window_Lower' in sockets:
        # Apply the exact same local clipping planes as driver_windows.gdshader.
        low,high = [sockets[k].location for k in ('Window_Lower','Window_Upper')]
        me = bpy.data.objects[name+'_Shell'].data
        me.materials.append(glass)
        bm = bmesh.new()
        bm.from_mesh(me)
        for origin,axis in [(low,(0,0,1)),(high,(0,0,1)),(high,(0,1,0))]:
            bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
                                   plane_co=origin,plane_no=axis,dist=.00001)
        for f in list(bm.faces):
            c = f.calc_center_median()
            if low.z<c.z<high.z and c.y<high.y:
                f.material_index = 1
        bm.to_mesh(me)
        bm.free()
    tail_clearance(objects)
    cam.data.ortho_scale = 2.55
    centre = V((0,-.16,.83))
    views = [('side',V((-1,0,0))),('front',V((0,-1,0)))]
    if hero=='Tiger' and kind in ('truck','bus','tanker','tractor','scooter'):
        views.extend([('full_side',V((-1,0,0))),('full_front',V((0,-1,0))),('back',V((0,1,0))),
                      ('top',V((0,0,1))),('corner',V((-1,-1,.52)).normalized())])
    if audit:
        views = [(f'{front}_{side}',V((dx,dy,.52)).normalized())
                 for (front,dy),(side,dx) in product((('front',-1),('rear',1)),(('left',-1),('right',1)))]
        views.append(('above',V((0,0,1))))
        points = [o.matrix_world@V(v) for o in [*objects,h] if o.type=='MESH' for v in o.bound_box]
    for tag,d in views:
        if audit:
            q = (-d).to_track_quat('-Z','Y')
            camera_points = [q.inverted()@p for p in points]
            lo = V(tuple(min(p[i] for p in camera_points) for i in range(3)))
            hi = V(tuple(max(p[i] for p in camera_points) for i in range(3)))
            centre = q@((lo+hi)/2)
            cam.data.ortho_scale = 1.10*max(hi.x-lo.x,(hi.y-lo.y)*r.resolution_x/r.resolution_y)
        elif tag not in ('front','side'):
            cam.data.ortho_scale = (11.7 if kind=='bus' else 8.6) if tag not in ('full_front','back') else 4.4
            centre = vehicle.location+V((0,0,1.56))
            if kind=='scooter':
                cam.data.ortho_scale = 2.65
                centre = vehicle.location+V((0,0,1.08))
        cam.location = centre+d*16
        cam.rotation_euler = sun.rotation_euler = (-d).to_track_quat('-Z','Y').to_euler()
        folder = out/'fleet' if audit else out
        folder.mkdir(exist_ok=True)
        r.filepath = str(folder/f'{name}_{hero}_{tag}.png')
        bpy.ops.render.render(write_still=True)
    print('DRIVER',name,hero,kind)
    for o in objects:
        o.hide_render = True
