"""Bright, same-camera paint fidelity checks. Blender copies the shared colour sums.
Run: blender -b --factory-startup -P scripts/tools/shared_preview.py -- CityGate|TileHouseA|Jeep|Houses
"""
import json
import math
import os
import subprocess
import sys
from pathlib import Path
import bpy
from mathutils import Vector

ROOT = Path.cwd()
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
NAME = sys.argv[sys.argv.index('--') + 1]
SOURCES = {
    'CityGate': 'city_gate', 'TileHouseA': 'tile_house_a', 'Jeep': 'jeep',
    'TileHouseB': 'tile_house_b', 'TileHouseC': 'tile_house_c', 'ShopHouse': 'shop_house',
}
NAMES = ['TileHouseA', 'TileHouseB', 'TileHouseC', 'ShopHouse'] if NAME == 'Houses' else [NAME]
if not all(n in SOURCES for n in NAMES):
    raise SystemExit('Unknown name')
DETAIL_MODE = os.environ.get('SHARED_DETAIL', 'array')
OUT = ROOT / 'tmp/shared_system' / (NAME if DETAIL_MODE == 'array' else NAME + '_grain')
OUT.mkdir(parents=True, exist_ok=True)
DETAIL = {'CityGate': 8, 'TileHouseA': 6, 'TileHouseB': 6, 'TileHouseC': 6, 'ShopHouse': 6, 'Jeep': 2}
WET_DARK = {'CityGate': 0.25, 'TileHouseA': 0.38, 'TileHouseB': 0.38,
            'TileHouseC': 0.38, 'ShopHouse': 0.38, 'Jeep': 0.24}
objects = []
for n in NAMES:
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(ROOT / 'assets' / SOURCES[n] / (n + '.glb')))
    imported = [o for o in set(bpy.data.objects) - before if o.type == 'MESH']
    # Only game-visible pieces. Solid*-convcolonly meshes are collision or shadow hulls.
    visible = [o for o in imported if not o.name.startswith(('Solid', 'Collision', 'Occluder'))]
    if n == 'Jeep':
        visible = [o for o in visible if o.name != 'Glass']
    else:
        visible = [o for o in visible if o.name.startswith('Body')]
    for o in imported:
        if o not in visible:
            o.hide_render = True
    for o in visible:
        o['shared_name'] = n
        if NAME == 'Houses':
            i = NAMES.index(n)
            o.location += Vector(((i % 2) * 14, (i // 2) * 15, 0))
        objects.append(o)

all_points = [o.matrix_world @ Vector(corner) for o in objects for corner in o.bound_box]
center = sum(all_points, Vector()) / len(all_points)
radius = max((p - center).length for p in all_points)
scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE'
scene.render.resolution_x = 384
scene.render.resolution_y = 384
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.render.film_transparent = False
scene.world.color = (0.8, 0.8, 0.8)
scene.view_settings.view_transform = 'Standard'
scene.view_settings.look = 'Medium High Contrast'
scene.view_settings.exposure = 0.25
scene.view_settings.gamma = 1
camera_data = bpy.data.cameras.new('check camera')
camera = bpy.data.objects.new('check camera', camera_data)
scene.collection.objects.link(camera)
scene.camera = camera
camera_data.type = 'ORTHO'
sun_data = bpy.data.lights.new('day sun', 'SUN')
sun = bpy.data.objects.new('day sun', sun_data)
scene.collection.objects.link(sun)
sun.rotation_euler = (math.radians(25), math.radians(-15), math.radians(-30))
sun_data.energy = 2.5
area_data = bpy.data.lights.new('sky fill', 'AREA')
area = bpy.data.objects.new('sky fill', area_data)
scene.collection.objects.link(area)
area.location = center + Vector((radius * 1.5, -radius * 1.5, radius * 2))
area_data.energy = 1300
area_data.size = radius * 3

material_cache = {}
def paint_material(n, variant, wet):
    key = (n, variant, wet)
    if key in material_cache:
        return material_cache[key]
    mat = bpy.data.materials.new('_'.join(map(str, key)))
    mat.use_nodes = True
    tree = mat.node_tree
    nodes, links = tree.nodes, tree.links
    bsdf = nodes.get('Principled BSDF')
    bsdf.inputs['Metallic'].default_value = 0.2 if n == 'Jeep' else 0
    bsdf.inputs['Roughness'].default_value = 0.46 if wet else (0.55 if n == 'Jeep' else 0.88)
    uv = nodes.new('ShaderNodeTexCoord')
    image = nodes.new('ShaderNodeTexImage')
    image.image = bpy.data.images.load(str(ROOT / ('assets/' + SOURCES[n] + '/' + n + '.webp') if variant == 'today' else ROOT / ('tmp/shared_system/trial_assets/' + n + '_' + variant + '.png')), check_existing=True)
    links.new(uv.outputs['UV'], image.inputs['Vector'])
    colour = image.outputs['Color']
    if variant != 'today':
        detail = nodes.new('ShaderNodeTexImage')
        detail_path = ROOT / 'tmp/shared_system/trial_assets' / (f'Detail_{DETAIL[n]:02d}.png' if DETAIL_MODE == 'array' else 'Grain.webp')
        detail.image = bpy.data.images.load(str(detail_path), check_existing=True)
        detail.image.colorspace_settings.name = 'Non-Color'
        detail.extension = 'REPEAT'
        geometry = nodes.new('ShaderNodeNewGeometry')
        vector = nodes.new('ShaderNodeVectorMath')
        vector.operation = 'SCALE'
        links.new(geometry.outputs['Position'], vector.inputs[0])
        vector.inputs[3].default_value = 1 / 0.18
        links.new(vector.outputs[0], detail.inputs['Vector'])
        separate = nodes.new('ShaderNodeSeparateColor')
        links.new(detail.outputs['Color'], separate.inputs[0])
        offset = nodes.new('ShaderNodeMath')
        offset.operation = 'SUBTRACT'
        links.new(separate.outputs['Red'], offset.inputs[0])
        offset.inputs[1].default_value = 0.5
        strength = nodes.new('ShaderNodeMath')
        strength.operation = 'MULTIPLY_ADD'
        links.new(offset.outputs[0], strength.inputs[0])
        strength.inputs[1].default_value = 0.05
        strength.inputs[2].default_value = 1
        tint = nodes.new('ShaderNodeVectorMath')
        tint.operation = 'SCALE'
        links.new(colour, tint.inputs[0])
        links.new(strength.outputs[0], tint.inputs[3])
        colour = tint.outputs[0]
        if wet:
            dark = nodes.new('ShaderNodeVectorMath')
            dark.operation = 'SCALE'
            links.new(colour, dark.inputs[0])
            dark.inputs[3].default_value = 1 - WET_DARK[n]
            colour = dark.outputs[0]
    links.new(colour, bsdf.inputs['Base Color'])
    material_cache[key] = mat
    return mat

def put_material(variant, wet):
    for obj in objects:
        material = paint_material(obj['shared_name'], variant, wet)
        for index in range(len(obj.material_slots)):
            obj.material_slots[index].material = material
        if not obj.material_slots:
            obj.data.materials.append(material)

def frame(view, distance):
    target = center.copy()
    if view == 'close':
        target.z = center.z
        camera.location = Vector((center.x + 1.6, center.y - distance, 3.0))
        camera_data.ortho_scale = 3.2
    else:
        camera.location = center + Vector((radius * 1.4, -radius * 2, radius * 1.1))
        camera_data.ortho_scale = radius * 2.4
    direction = target - camera.location
    camera.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()

def render(variant, view, wet, distance=None):
    put_material(variant, wet)
    frame(view, 3.0 if distance is None else distance)
    name = f'{view}_{"wet" if wet else "dry"}_{variant}' + (f'_{distance}m' if distance else '')
    path = OUT / (name + '.png')
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    return path

def rgb(path):
    return subprocess.check_output(['ffmpeg', '-v', 'error', '-i', str(path), '-f', 'rawvideo',
                                    '-pix_fmt', 'rgba', '-'])

def metrics(a, b):
    old, new = rgb(a), rgb(b)
    width = scene.render.resolution_x
    eligible = [i for i in range(width * width) if old[4 * i + 3] > 128 and new[4 * i + 3] > 128]
    difference = sum(abs(old[4 * i + c] - new[4 * i + c])
                     for i in eligible for c in range(3)) / max(3 * len(eligible), 1)
    def energy(data):
        total = 0
        count = 0
        for y in range(1, width):
            for x in range(1, width):
                i = y * width + x
                if min(data[4 * j + 3] for j in (i, i - 1, i - width)) <= 128:
                    continue
                p = 4 * i
                total += sum(abs(data[p + c] - data[p - 4 + c]) +
                             abs(data[p + c] - data[p - 4 * width + c]) for c in range(3))
                count += 1
        return total / max(count * 6, 1)
    return {'mean_difference_255': round(difference, 2), 'gradient_today': round(energy(old), 2),
            'gradient_shared': round(energy(new), 2), 'visible_pixels': len(eligible)}

results = {}
for view in ('whole', 'close'):
    for wet in (False, True):
        files = [render(variant, view, wet) for variant in ('today', 'half', 'quarter')]
        result = OUT / f'compare_{view}_{"wet" if wet else "dry"}.png'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(files[0]), '-i', str(files[1]),
                        '-i', str(files[2]), '-filter_complex', '[0:v][1:v][2:v]hstack=inputs=3',
                        str(result)], check=True)
        results[f'{view}_{"wet" if wet else "dry"}'] = {variant: metrics(files[0], file)
            for variant, file in zip(('half', 'quarter'), files[1:])}
# Distance checks use the same scene and a fixed front camera, with perspective footprint.
scene.render.film_transparent = True
camera_data.type = 'PERSP'
camera_data.lens = 28
for distance in (3, 15, 60):
    target = center.copy()
    camera.location = Vector((center.x, center.y - distance, 3.0))
    camera.rotation_euler = (target - camera.location).to_track_quat('-Z', 'Y').to_euler()
    # render() resets the camera, so render this view directly.
    paths = []
    for variant in ('today', 'half', 'quarter'):
        put_material(variant, False)
        path = OUT / f'distance_{distance}m_{variant}.png'
        scene.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)
        paths.append(path)
    results[f'{distance}m'] = {variant: metrics(paths[0], path)
        for variant, path in zip(('half', 'quarter'), paths[1:])}
(OUT / 'metrics.json').write_text(json.dumps(results, indent=2) + '\n')
print('CHECKED', NAME, 'triangles', sum(len(p.vertices)-2 for o in objects for p in o.data.polygons))
print('3M', results['3m'])
