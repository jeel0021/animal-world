extends SceneTree
const OUT="res://Kit/Scans/"
func load_map(path):
 var img=Image.load_from_file(ProjectSettings.globalize_path("res://Sources/"+path))
 assert(img!=null)
 # Use native resolution within the asset tier. Never invent detail by upscaling.
 var hero=path.begins_with("bark_willow/") or path.begins_with("rock/")
 var limit=2048 if hero else 1024
 var longest=maxi(img.get_width(),img.get_height())
 if longest>limit:
  var scale_factor=float(limit)/longest
  img.resize(maxi(1,roundi(img.get_width()*scale_factor)),maxi(1,roundi(img.get_height()*scale_factor)),Image.INTERPOLATE_LANCZOS)
 if longest<(1024 if hero else 512):
  push_warning("Below source detail budget: "+path)
 if path.ends_with("fern_02_diff_1k.jpg"):
  img.convert(Image.FORMAT_RGBA8)
  var alpha=Image.load_from_file(ProjectSettings.globalize_path("res://Sources/fern_02/alpha.jpg"))
  alpha.resize(img.get_width(),img.get_height(),Image.INTERPOLATE_LANCZOS)
  for y in img.get_height():
   for x in img.get_width():
    var c=img.get_pixel(x,y)
    c.a=alpha.get_pixel(x,y).r
    img.set_pixel(x,y,c)
 img.generate_mipmaps()
 var file=OUT+path.replace("/","_").get_basename()+".res"
 assert(ResourceSaver.save(ImageTexture.create_from_image(img),file,ResourceSaver.FLAG_COMPRESS)==OK)
 return load(file)
func bake_set(id):
 var doc=GLTFDocument.new()
 var state=GLTFState.new()
 var err=doc.append_from_file("res://Sources/"+id+"/source.gltf",state)
 if err!=OK:push_error(str(err));return
 var source=doc.generate_scene(state)
 var mat=StandardMaterial3D.new()
 var prefix=id+"/textures/"+("rock_moss_set_01" if id=="rock" else id)
 mat.albedo_texture=load_map(prefix+"_diff_1k.jpg")
 mat.normal_enabled=true
 mat.normal_texture=load_map(prefix+"_nor_gl_1k.jpg")
 mat.roughness_texture=load_map(prefix+("_rough_1k.jpg" if id=="rock" else "_arm_1k.jpg"))
 mat.roughness_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_GREEN
 if id=="rock":mat.albedo_color=Color(.62,.68,.71)
 if id=="fern_02":
  mat.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
  mat.alpha_scissor_threshold=.42
  mat.cull_mode=BaseMaterial3D.CULL_DISABLED
  mat.albedo_color=Color(.61,.71,.52)
 var mat_path=OUT+id+".tres"
 ResourceSaver.save(mat,mat_path)
 var index=0
 for node in source.find_children("*","MeshInstance3D",true,false):
  var mesh=node.mesh
  var ar=mesh.surface_get_arrays(0)
  var tris=ar[Mesh.ARRAY_INDEX].size()/3
  print(id,index," ",tris," ",mesh.get_aabb())
  if tris<=8000 and (id!="fern_02" or tris<=1500):
   var clean=ArrayMesh.new()
   clean.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,ar)
   clean.surface_set_material(0,load(mat_path))
   ResourceSaver.save(clean,OUT+id+str(index)+".res",ResourceSaver.FLAG_COMPRESS)
  index+=1
 source.free()
func _initialize():
 for id in ["rock","fern_02"]:bake_set(id)
 for id in ["bark_willow","rock_face_03","forest_floor"]:
  var mat=ShaderMaterial.new()
  mat.shader=load("res://Kit/scanned.gdshader")
  for channel in ["Diffuse","nor_gl","arm"]:mat.set_shader_parameter(channel,load_map(id+"/"+channel+".jpg"))
  mat.set_shader_parameter("kind",["bark_willow","rock_face_03","forest_floor"].find(id))
  ResourceSaver.save(mat,OUT+id+".tres")
 quit()
