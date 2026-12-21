extends Node3D
var mirror=Camera3D.new()
var reflection=SubViewport.new()
var rng=RandomNumberGenerator.new()
func _ready():
 rng.seed=818
 var pool=get_parent().get_node("River/Pool")
 pool.layers=2
 pool.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
 reflection.size=Vector2i(512,288)
 reflection.render_target_update_mode=SubViewport.UPDATE_ALWAYS
 reflection.world_3d=get_viewport().world_3d
 reflection.positional_shadow_atlas_size=0
 add_child(reflection)
 reflection.add_child(mirror)
 # Layer 3 is reserved for trees visible only in the reflection.
 mirror.cull_mask=1|4
 get_parent().get_node("Player/Explore").set_cull_mask_value(3,false)
 mirror.far=122
 pool.material_override=pool.material_override.duplicate()
 pool.material_override.set_shader_parameter("reflected",reflection.get_texture())
 var spray=ShaderMaterial.new()
 spray.shader=preload("res://Assets/spray.gdshader")
 spray.set_shader_parameter("grain",preload("res://Assets/Grain.res"))
 for x in [-3.4,4.2]:
  for i in 14:
   var mist=MeshInstance3D.new()
   mist.mesh=QuadMesh.new()
   mist.mesh.size=Vector2(rng.randf_range(1.3,3.4),rng.randf_range(.74,2.5))
   mist.position=Vector3(x+rng.randf_range(-1.7,1.7),rng.randf_range(.11,.61),rng.randf_range(-9.3,-7.82))
   mist.material_override=spray
   mist.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
   add_child(mist)
 for j in 2:
  var plants=MultiMeshInstance3D.new()
  var batch=MultiMesh.new()
  batch.transform_format=MultiMesh.TRANSFORM_3D
  batch.mesh=load("res://Kit/Scans/fern_02"+str(2+j)+".res")
  batch.instance_count=62
  for k in 62:
   var side=1 if k%2 else -1
   var p=Vector3(side*rng.randf_range(3.7,5.5),rng.randf_range(.25,.54),rng.randf_range(7.,11.6))
   if k>41:p=Vector3(rng.randf_range(-4.9,-3.6),rng.randf_range(.38,1.13),rng.randf_range(10.1,12.6))
   var scale_factor=rng.randf_range(.85,2.2)
   batch.set_instance_transform(k,Transform3D(Basis(Vector3.UP,rng.randf()*TAU).scaled(Vector3.ONE*scale_factor),p))
  plants.multimesh=batch
  plants.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
  add_child(plants)
 var layout=load("res://Tools/layout.gd").new()
 layout.noise.frequency=.045
 var grove=MultiMeshInstance3D.new()
 var trees=MultiMesh.new()
 trees.transform_format=MultiMesh.TRANSFORM_3D
 trees.mesh=load("res://Kit/env_ghats_Evergreen_01_LOD2.res")
 trees.instance_count=225
 for k in 225:
  var side=1 if k%2 else -1
  var x=side*rng.randf_range(6.1,28.)
  var z=rng.randf_range(-13.,-2.)
  var h=layout.h(x,z)
  var size=rng.randf_range(.24,.7)
  trees.set_instance_transform(k,Transform3D(Basis(Vector3.UP,rng.randf()*TAU).scaled(Vector3.ONE*size),Vector3(x,h-.21,z)))
 layout.scene.free()
 grove.multimesh=trees
 grove.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
 add_child(grove)
 _process(0)
func _process(_dt):
 var eye=get_viewport().get_camera_3d()
 if not eye:return
 var flip=Vector3(1,-1,1)
 mirror.fov=eye.fov
 var pos=eye.global_position*flip
 mirror.look_at_from_position(pos,pos-eye.global_basis.z*flip,-eye.global_basis.y*flip)
 mirror.near=clampf(absf(pos.y)*.85,.05,10.)
