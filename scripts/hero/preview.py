"""Render clip frames of a hero into tmp/ so an agent can look before calling it done.
blender -b blender/heroes/HeroRig_Male.blend -P scripts/hero/preview.py -- "walk:side:0,6,12 drive_bike:back:0"
Views: front, side, quarter, back, chase (as the game camera), waist, portrait. Portrait writes a 256 px transparent WebP."""
import bpy, sys
from pathlib import Path
from mathutils import Vector as V
root = Path.cwd(); sys.path.insert(0, str(root/'scripts/hero')); from specs import RIDES, SIZES
size = Path(bpy.data.filepath).stem.split('_')[1]; hero = SIZES[size]; sc = bpy.context.scene; rig = bpy.data.objects['HeroRig']
rig.hide_render = bpy.data.objects['RigProxy'].hide_render = True
folder = 'heroes'
if '--person' in sys.argv:
    from build_person import PEOPLE
    hero = sys.argv[sys.argv.index('--person')+1]
    assert PEOPLE[hero]['size'] == size
    folder = 'people'
with bpy.data.libraries.load(str(root/f'blender/{folder}/{hero}.blend')) as (s, d): d.objects = [hero]
h = d.objects[0]; sc.collection.objects.link(h); h.parent = rig
for m in h.modifiers:
    if m.type == 'ARMATURE': m.object = rig
import re
_gd = (root/'scripts/heroes.gd').read_text()
_tm = re.search(r'const TAIL_LIFT := \{([^}]*)\}', _gd)
_lifts = {k: float(v) for k, v in re.findall(r'"([^"]+)":\s*([0-9.]+)', _tm.group(1))} if _tm else {}
if hero in _lifts:
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='EDIT')
    _t0 = rig.data.edit_bones['Tail0']
    _dz = V((0, 0, _lifts[hero]))
    for _b in [_t0, *_t0.children_recursive]:
        _b.head += _dz; _b.tail += _dz
    bpy.ops.object.mode_set(mode='OBJECT')
r = sc.render; r.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 16; r.resolution_percentage = 100
sc.world = bpy.data.worlds.new('Studio'); sc.world.use_nodes = True; sc.world.node_tree.nodes['Background'].inputs[0].default_value = (.55, .48, .43, 1)
def look(o, t): o.rotation_euler = (V(t)-o.location).to_track_quat('-Z', 'Y').to_euler()
bpy.ops.object.camera_add(); cam = sc.camera = bpy.context.object; cam.data.type = 'ORTHO'
for p, e in (((-2, -3, 4), 305), ((3, 1, 3), 280), ((2, -3, 2), 115)):
    bpy.ops.object.light_add(type='AREA', location=p); l = bpy.context.object; l.data.shape = 'DISK'; l.data.size = 3; l.data.energy = e; look(l, (0, 0, .8))
bpy.ops.mesh.primitive_plane_add(size=8); floor = bpy.context.object
eye = rig.data.bones['EyeL'].head_local.z; mid = (0, 0, .95)
VIEW = dict(chase=((0, 4.4, 2.5), (0, 0, 1.2), 2.6), front=((0, -5, 1.1), mid, 2.3), side=((5, 0, 1), mid, 2.3), quarter=((3.2, -4, 1.6), mid, 2.3), back=((-3.2, 4, 1.8), mid, 2.3), waist=((4, -1.2, 1.15), (0, -.05, 1.02), .6), portrait=((.9, -4, eye+.1), (0, 0, eye-.03), .44))
# The root advances past a narrow rail. Climbs end at local height zero.
def obstacle(clip, f):
    if clip == 'vault': return (0, (f-8)*.125, .5), (2, .19, 1)
    if clip in ('climb_up', 'climb_low'):
        h = 2.2 if clip == 'climb_up' else 1.2
        return (0, -.29, -h/2), (1.8, 1.5, h)
    if clip == 'balance': return (0, 0, -.1), (.28, 2, .2)
bpy.ops.mesh.primitive_cube_add(); box = bpy.context.object; box.hide_render = True
loaded = {}
for job in sys.argv[-1].split():
    clip, view, frames = job.split(':'); act = bpy.data.actions[clip]; rig.animation_data.action = act; rig.animation_data.action_slot = act.slots[0]; veh = RIDES.get(clip)
    if veh and veh not in loaded:
        old = set(sc.objects); bpy.ops.import_scene.gltf(filepath=str(root/f'assets/{veh}.glb'), disable_bone_shape=True); obs = loaded[veh] = list(set(sc.objects)-old)
        off = V((0, 0, .625))-next(o for o in obs if o.name.startswith('Socket_Seat_Driver')).matrix_world.translation
        for o in obs:
            if not o.parent: o.location += off
    for k, obs in loaded.items():
        for o in obs: o.hide_render = k != veh or o.type != 'MESH' or o.name == 'Glass'
    port = view == 'portrait'; floor.hide_render = port or bool(veh); r.film_transparent = port; r.resolution_x = r.resolution_y = 256 if port else 480
    r.image_settings.file_format = 'WEBP' if port else 'PNG'; r.image_settings.color_mode = 'RGBA'; r.image_settings.quality = 100
    p, t, s = VIEW[view]; cam.location = p; look(cam, t); cam.data.ortho_scale = s
    if port and hero == 'Stag': cam.location.z += .1; cam.data.ortho_scale = .68   # room for the antlers
    if port and folder == 'people':
        top = max(v.co.z for v in h.data.vertices)
        cam.data.ortho_scale = max(.44, (top-eye+.04)*2.05)
    for f in frames.split(','):
        fixture = obstacle(clip, int(f)); box.hide_render = not fixture
        if fixture:
            box.location, box.dimensions = fixture
            floor.location.z = box.location.z-box.dimensions.z/2
            cam.location = p
            if clip.startswith('climb'): cam.location.z -= 1.05; cam.data.ortho_scale = 4.6
            elif clip == 'vault': cam.location.z += .25; cam.data.ortho_scale = 2.75
        else: floor.location.z = rig.data.bones['Hips'].head_local.z+.34 if clip.startswith('swim') and view != 'side' else 0   # the water, see scripts/swim.gd
        sc.frame_set(int(f)+1); r.filepath = str(root/f'tmp/{hero}_{clip}_{view}_{int(f):02d}'); bpy.ops.render.render(write_still=True)
