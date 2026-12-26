"""Join four house copies with their original UV and one paint-array layer per house.
Run: blender -b --factory-startup -P scripts/tools/shared_merge.py
"""
from pathlib import Path
import json
import bpy
from mathutils import Vector

ROOT = Path.cwd()
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
OUT = ROOT / 'tmp/shared_system'
OUT.mkdir(parents=True, exist_ok=True)
SOURCES = [
    ROOT / 'assets/tile_house_a/TileHouseA.glb',
    ROOT / 'assets/tile_house_b/TileHouseB.glb',
    ROOT / 'assets/tile_house_c/TileHouseC.glb',
    ROOT / 'assets/shop_house/ShopHouse.glb',
]
parts = []
triangle_count = 0
for index, source in enumerate(SOURCES):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(source))
    imported = [obj for obj in set(bpy.data.objects) - before if obj.type == 'MESH']
    visible = [obj for obj in imported if obj.name.startswith('Body')]
    if len(visible) != 1:
        raise SystemExit(f'{source.name}: expected one visible Body, got {[o.name for o in visible]}')
    obj = visible[0]
    obj.location += Vector(((index % 2) * 14.0, (index // 2) * 15.0, 0.0))
    mesh = obj.data
    triangle_count += sum(len(face.vertices) - 2 for face in mesh.polygons)
    uv2 = mesh.uv_layers.get('UV2') or mesh.uv_layers.new(name='UV2')
    low = min(v.co.z for v in mesh.vertices)
    high = max(v.co.z for v in mesh.vertices)
    for loop in mesh.loops:
        height = (mesh.vertices[loop.vertex_index].co.z - low) / max(high - low, 0.001)
        uv2.data[loop.index].uv = ((index + 0.5) / 256.0, height)
    mesh.materials.clear()
    parts.append(obj)
for obj in bpy.data.objects:
    obj.select_set(False)
for obj in parts:
    obj.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
joined = bpy.context.object
joined.name = 'FourHouses_Shared'
output = ROOT / 'tmp/shared_system/trial_assets/FourHouses_Shared.glb'
bpy.ops.export_scene.gltf(filepath=str(output), export_format='GLB', use_selection=True,
                          export_materials='NONE', export_texcoords=True)
(OUT / 'four_houses.json').write_text(json.dumps({'sources': [str(s) for s in SOURCES],
    'triangles': triangle_count, 'joined_meshes': len(parts), 'output': str(output)}, indent=2) + '\n')
print('JOINED', len(parts), 'houses', triangle_count, 'triangles', output)
