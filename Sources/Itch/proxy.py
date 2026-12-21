import bpy, pathlib
root=pathlib.Path.cwd()/'Kit/Canopy'
for f in root.glob('tree_*.glb'):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=str(f))
 o=next(obj for obj in bpy.context.scene.objects if obj.type=='MESH')
 bpy.context.view_layer.objects.active=o
 bpy.ops.object.select_all(action='DESELECT')
 o.select_set(True)
 bpy.ops.object.mode_set(mode='EDIT')
 bpy.ops.mesh.select_all(action='SELECT')
 bpy.ops.mesh.remove_doubles(threshold=0.00001)
 bpy.ops.object.mode_set(mode='OBJECT')
 m=o.modifiers.new('Simplify','DECIMATE')
 weight=o.vertex_groups.new(name="Crown")
 weight.add([v.index for v in o.data.vertices if v.co.z>-.21],1.0,"REPLACE")
 m.vertex_group=weight.name
 m.vertex_group_factor=120
 m.ratio=.09
 m.use_collapse_triangulate=True
 bpy.ops.object.modifier_apply(modifier=m.name)
 print(f.name,len(o.data.polygons),flush=True)
 bpy.ops.export_scene.gltf(filepath=str(root/('far_'+f.name)),use_selection=True,export_materials='NONE',export_texcoords=True,export_normals=True)
