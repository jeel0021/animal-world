"""Bake the traffic fallback from the existing driveable hatchback and its UVs."""
from pathlib import Path
import bpy
import bmesh
import math

folder = Path.cwd()/'assets/hatchback'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(folder/'Hatchback.glb'))
body,glass,wheel = [bpy.data.objects[k] for k in ('Body','Glass','Wheel_FL')]
# Use the original sidewall and tread UVs. Keep the 24 angular samples
# around the axle, removing only the small ridges across the tyre.
mesh = wheel.data
rings = {}
for face in mesh.polygons:
    tread = any(abs(mesh.vertices[i].co.x)<.001 for i in face.vertices)
    for i in face.loop_indices:
        p = mesh.vertices[mesh.loops[i].vertex_index].co
        if abs(abs(p.x)-.085*.86)>.0001: continue
        angle = round(math.atan2(p.z,p.y)*24/math.tau)%24
        key = angle + (24 if p.x>0 else 0)
        rings[key,tread] = mesh.uv_layers.active.data[i].uv.copy()
verts = [(x,.325*math.cos(i*math.tau/24),.325*math.sin(i*math.tau/24))
         for x in (-.085,.085) for i in range(24)]
faces = [(i,(i+1)%24,(i+1)%24+24,i+24) for i in range(24)]
faces.extend([tuple(reversed(range(24))),tuple(range(24,48))])
wheel.data = bpy.data.meshes.new('Tyre')
wheel.data.from_pydata(verts,[],faces)
uv = wheel.data.uv_layers.new()
for face in wheel.data.polygons:
    for i in face.loop_indices:
        uv.data[i].uv = rings[wheel.data.loops[i].vertex_index,face.index<24]

# Join seams before reducing the shell to keep the panels watertight.
bpy.context.view_layer.objects.active=body
bm=bmesh.new()
bm.from_mesh(body.data)
bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.0001)
bm.to_mesh(body.data)
bm.free()
mod=body.modifiers.new('Traffic','DECIMATE')
mod.ratio=.55
bpy.ops.object.modifier_apply(modifier=mod.name)
for obj in (body,wheel):
    obj.parent=None
    obj.location=(0,0,0)
bpy.ops.object.select_all(action='DESELECT')
body.select_set(True)
glass.select_set(True)
bpy.context.view_layer.objects.active=body
bpy.ops.object.join()
wheel.select_set(True)
for obj in (body,wheel): obj.data.calc_loop_triangles()
assert len(body.data.loop_triangles)+4*len(wheel.data.loop_triangles)<=1500
bpy.ops.export_scene.gltf(filepath=str(folder/'TrafficHatchback.glb'),use_selection=True,
                          export_materials='NONE',export_format='GLB',export_animations=False)
