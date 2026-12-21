# After Blender --export build/wheel.glb run godot --headless -s Sources/import_waterwheel.gd
extends SceneTree

func _initialize() -> void:
 var doc := GLTFDocument.new()
 var state := GLTFState.new()
 var err := doc.append_from_file("res://build/wheel.glb", state)
 if err != OK:
  push_error(error_string(err))
  quit(1)
  return
 var model := doc.generate_scene(state)
 var image := state.get_images()[0].get_image()
 assert(image.get_size() == Vector2i(1024,1024) and image.get_format() == Image.FORMAT_RGBA8)
 image.clear_mipmaps()
 print("RGBA8 SHA256 ", hash_image(image))
 image.generate_mipmaps()
 var mat := ShaderMaterial.new()
 mat.shader = preload("res://Assets/Waterwheel/teak.gdshader")
 mat.set_shader_parameter("atlas", ImageTexture.create_from_image(image))
 var library := MeshLibrary.new()
 for level in 3:
  for part in ["Wheel", "Axle", "Bearing_A", "Bearing_B"]:
   var key := "%s_LOD%d" % [part, level]
   var obj := model.find_child(key, true, false) as MeshInstance3D
   assert(obj != null and obj.transform.is_equal_approx(Transform3D.IDENTITY), key)
   var mesh := obj.mesh as ArrayMesh
   assert(mesh.get_surface_count() == 1)
   mesh.surface_set_material(0, mat)
   var id := library.get_last_unused_item_id()
   library.create_item(id)
   library.set_item_name(id, key)
   library.set_item_mesh(id, mesh)
 model.free()
 err = ResourceSaver.save(library, "res://Assets/Waterwheel/parts.res", ResourceSaver.FLAG_COMPRESS)
 print("Saved 12 meshes ",error_string(err))
 quit(err)

func hash_image(image: Image) -> String:
 var context := HashingContext.new()
 context.start(HashingContext.HASH_SHA256)
 context.update(image.get_data())
 return context.finish().hex_encode()
