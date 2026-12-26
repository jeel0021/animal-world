"""Blender: copy visible opaque GLB parts with original UV and array-layer UV2.
Run: blender -b --factory-startup -P scripts/tools/shared_mesh.py -- source.glb
"""
import sys
from pathlib import Path
import bpy

ROOT = Path.cwd()
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
source = Path(sys.argv[sys.argv.index('--') + 1]).resolve()
if not source.is_file() or ROOT not in source.parents:
    raise SystemExit('missing source inside project')
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=str(source))
meshes = [obj for obj in set(bpy.data.objects) - before if obj.type == 'MESH']
visible = [obj for obj in meshes if not obj.name.startswith(('Solid', 'Collision', 'Occluder', 'Glass'))]
if not visible:
    raise SystemExit('no visible opaque meshes')
for obj in meshes:
    if obj not in visible:
        obj.select_set(False)
        continue
    mesh = obj.data
    uv2 = mesh.uv_layers.get('UV2') or mesh.uv_layers.new(name='UV2')
    low = min(v.co.z for v in mesh.vertices)
    high = max(v.co.z for v in mesh.vertices)
    for loop in mesh.loops:
        height = (mesh.vertices[loop.vertex_index].co.z - low) / max(high - low, 0.001)
        uv2.data[loop.index].uv = (0.5 / 256.0, height)
    mesh.materials.clear()
    obj.select_set(True)
output = ROOT / 'tmp/shared_system/trial_assets' / (source.stem + '_Shared.glb')
bpy.ops.export_scene.gltf(filepath=str(output), export_format='GLB', use_selection=True,
                          export_materials='NONE', export_texcoords=True)
print('SHARED MESH', source.name, len(visible), 'opaque parts', output)
