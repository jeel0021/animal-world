@tool
extends SceneTree
## Bake deduplicated, compressed-ready Godot resources from Astra's GLB exports.
## Leaves original .glb and .webp files untouched.
## Run: godot --headless -s scripts/tools/bake_assets.gd

const CANONICAL_TEX := {
	"Town1024": "res://assets/env_garage_jugaad/textures/Town1024.webp",
	"Town512": "res://assets/env_street_props/textures/Town512.webp",
	"Grove1024": "res://assets/nat_trees_banyan/textures/Grove1024.webp",
	"Grove512": "res://assets/nat_trees_palm/textures/Grove512.webp",
	"Field": "res://assets/nat_terrain/textures/Field.webp",
	"Workshop": "res://assets/veh_motorcycle/textures/Workshop.webp",
	"Fauna": "res://assets/species_bear/textures/Fauna.webp",
	"Bengal_Workshop": "res://assets/species_tiger/textures/Bengal_Workshop.webp",
	"Bengal_Jade": "res://assets/species_tiger/textures/Bengal_Jade.webp",
	"Amber": "res://assets/char_eyes/textures/Amber.webp",
	"Jade": "res://assets/char_eyes/textures/Jade.webp",
}

const SHARED_MAT_DIR := "res://assets/baked_shared/"

const LOOP_CLIPS := ["idle", "walk", "run", "sprint", "drive_bike", "drive_auto"]

const CHARACTERS := {
	"Tiger": "res://assets/species_tiger/Tiger.glb",
	"Tigress": "res://assets/species_tiger/Tigress.glb",
	"Bear": "res://assets/species_bear/Bear.glb",
	"SheBear": "res://assets/species_bear/SheBear.glb",
	"Stag": "res://assets/species_deer/Stag.glb",
	"Doe": "res://assets/species_deer/Doe.glb",
}

const ENV_KITS := {
	"env_garage_jugaad": {"path": "res://assets/env_garage_jugaad/env_garage_jugaad.glb", "keep_assembly": true},
	"env_chai_tapri": {"path": "res://assets/env_chai_tapri/env_chai_tapri.glb", "keep_assembly": false},
	"env_village_kit": {"path": "res://assets/env_village_kit/env_village_kit.glb", "keep_assembly": false},
	"env_market_kit": {"path": "res://assets/env_market_kit/env_market_kit.glb", "keep_assembly": false},
	"env_road_kit": {"path": "res://assets/env_road_kit/env_road_kit.glb", "keep_assembly": false},
	"env_stunt_kit": {"path": "res://assets/env_stunt_kit/env_stunt_kit.glb", "keep_assembly": false},
	"env_street_props": {"path": "res://assets/env_street_props/env_street_props.glb", "keep_assembly": false},
	"nat_terrain": {"path": "res://assets/nat_terrain/nat_terrain.glb", "keep_assembly": true},
	"nat_trees_palm": {"path": "res://assets/nat_trees_palm/nat_trees_palm.glb", "keep_assembly": false},
	"nat_trees_banyan": {"path": "res://assets/nat_trees_banyan/nat_trees_banyan.glb", "keep_assembly": false},
	"nat_foliage_ground": {"path": "res://assets/nat_foliage_ground/nat_foliage_ground.glb", "keep_assembly": false},
	"nat_rocks": {"path": "res://assets/nat_rocks/nat_rocks.glb", "keep_assembly": false},
}

const VEHICLES := {
	"veh_motorcycle": "res://assets/veh_motorcycle/veh_motorcycle.glb",
	"veh_auto_rickshaw": "res://assets/veh_auto_rickshaw/veh_auto_rickshaw.glb",
	"jugaad_rocket_booster": "res://assets/jugaad_rocket_booster/jugaad_rocket_booster.glb",
	"jugaad_monster_tyres": "res://assets/jugaad_monster_tyres/jugaad_monster_tyres.glb",
}

var _tex_cache: Dictionary = {}
var _mat_cache: Dictionary = {}


func _init() -> void:
	print("=== Jungle City Asset Baker ===")
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(SHARED_MAT_DIR))
	_load_canonical_textures()
	_bake_shared_animations()
	_bake_characters()
	_bake_env_kits()
	_bake_vehicles()
	_save_shared_materials()
	print("=== Bake Complete ===")
	quit(0)


func _load_canonical_textures() -> void:
	for key in CANONICAL_TEX.keys():
		var p: String = CANONICAL_TEX[key]
		var tex: Texture2D = load(p) as Texture2D
		if tex == null:
			printerr("MISSING canonical texture: ", p)
		else:
			_tex_cache[key] = tex
			print("  tex ok: %s (%dx%d)" % [key, tex.get_width(), tex.get_height()])


func _match_canonical_key(mat_name: String, orig: BaseMaterial3D) -> String:
	# Explicit prefix matching first
	for prefix in ["Bengal_Workshop", "Bengal_Jade", "Town1024", "Town512", "Grove1024", "Grove512", "Fauna", "Amber", "Jade", "Field", "Workshop"]:
		if mat_name.begins_with(prefix):
			return prefix
	if mat_name == "RoadSurface":
		return "Town1024"
	if mat_name in ["Paint_Tank", "Paint_Fender", "Paint_Body", "Paint_Canopy", "Paint_Booster", "Paint_Bracket", "Pinstripe", "Alloy", "Saddle", "Rubber"]:
		return "Workshop"
	if orig != null and orig.albedo_texture != null:
		var rn: String = orig.albedo_texture.resource_name
		if CANONICAL_TEX.has(rn):
			return rn
	return ""


func _get_shared_material(mat_name: String, orig: Material) -> Material:
	if _mat_cache.has(mat_name):
		return _mat_cache[mat_name]

	if mat_name == "RoadSurface":
		var sm := ShaderMaterial.new()
		sm.shader = load("res://assets/nat_sky_weather/wet_road.gdshader") as Shader
		sm.set_shader_parameter("albedo_tex", _tex_cache["Town1024"])
		sm.resource_name = "RoadSurface"
		if orig is BaseMaterial3D:
			sm.set_shader_parameter("albedo_tint", (orig as BaseMaterial3D).albedo_color)
		_mat_cache[mat_name] = sm
		return sm

	if mat_name == "Field_Organic":
		var sm := ShaderMaterial.new()
		sm.shader = load("res://assets/nat_sky_weather/terrain_detail.gdshader") as Shader
		sm.set_shader_parameter("albedo_tex", _tex_cache["Field"])
		sm.resource_name = "Field_Organic"
		_mat_cache[mat_name] = sm
		return sm

	var std := StandardMaterial3D.new()
	std.resource_name = mat_name
	var b := orig as BaseMaterial3D
	if b != null:
		std.albedo_color = b.albedo_color
		std.roughness = b.roughness
		std.metallic = b.metallic
		# Back-face cull closed solid meshes for mobile GPU speed; keep thin cards/canopy/guards double-sided.
		if mat_name in ["Tint", "Grove1024_Organic", "Grove512_Organic", "Town1024_Enamel", "Town512_Enamel", "LampGlass", "Paint_Canopy", "Paint_Fender", "Paint_Bracket", "Gunmetal"]:
			std.cull_mode = BaseMaterial3D.CULL_DISABLED
		else:
			std.cull_mode = BaseMaterial3D.CULL_BACK
		std.transparency = b.transparency
		std.emission_enabled = b.emission_enabled
		std.emission = b.emission
		std.emission_energy_multiplier = b.emission_energy_multiplier
	else:
		std.roughness = 0.85

	var tex_key: String = _match_canonical_key(mat_name, b)
	if tex_key != "" and _tex_cache.has(tex_key):
		std.albedo_texture = _tex_cache[tex_key]
		# Preserve vehicle/glass material tint multipliers from source
		if mat_name == "LampGlass":
			std.albedo_texture = null
			std.albedo_color = Color(1.0, 0.88, 0.56, 1.0)
			std.roughness = 0.10
			std.emission_enabled = true
			std.emission = Color(1.0, 0.78, 0.36, 1.0)
			std.emission_energy_multiplier = 0.0
	else:
		# Solid materials (Gunmetal, Tint, LampGlass, Headlight, Brake, HornAmber)
		if mat_name == "Tint":
			std.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			std.albedo_color = Color(0.16, 0.25, 0.28, 0.26)
			std.roughness = 0.085
			std.metallic = 0.0
			std.cull_mode = BaseMaterial3D.CULL_DISABLED
		elif mat_name == "Headlight":
			std.emission_enabled = true
			std.emission = Color(1.0, 0.94, 0.76, 1.0)
			std.emission_energy_multiplier = 1.4
		elif mat_name == "Brake":
			std.emission_enabled = true
			std.emission = Color(0.95, 0.14, 0.08, 1.0)
			std.emission_energy_multiplier = 0.8
		elif mat_name == "HornAmber":
			std.emission_enabled = true
			std.emission = Color(1.0, 0.65, 0.10, 1.0)
			std.emission_energy_multiplier = 0.5
		elif mat_name == "LampGlass":
			std.albedo_color = Color(1.0, 0.88, 0.56, 1.0)
			std.roughness = 0.10
			std.emission_enabled = true
			std.emission = Color(1.0, 0.78, 0.36, 1.0)
			std.emission_energy_multiplier = 0.0

	_mat_cache[mat_name] = std
	return std


func _remap_mesh_materials(mesh: Mesh) -> void:
	if mesh == null:
		return
	for s in range(mesh.get_surface_count()):
		var orig: Material = mesh.surface_get_material(s)
		if orig == null:
			continue
		var mname: String = orig.resource_name
		if mname == "":
			mname = "Mat_%d" % s
		var shared: Material = _get_shared_material(mname, orig)
		mesh.surface_set_material(s, shared)


func _save_shared_materials() -> void:
	var count := 0
	for mname in _mat_cache.keys():
		var mat: Material = _mat_cache[mname]
		var out_path: String = SHARED_MAT_DIR + str(mname) + ".tres"
		var err := ResourceSaver.save(mat, out_path, ResourceSaver.FLAG_CHANGE_PATH)
		if err != OK:
			printerr("Failed saving material ", out_path, " err=", err)
		else:
			count += 1
	print("  Saved %d shared deduplicated materials to %s" % [count, SHARED_MAT_DIR])


func _remap_and_repath(node: Node, mats_to_external: bool = true) -> void:
	if node is MeshInstance3D:
		var mi := node as MeshInstance3D
		if mi.mesh != null:
			var dup: Mesh = mi.mesh.duplicate(true)
			for s in range(dup.get_surface_count()):
				var orig: Material = dup.surface_get_material(s)
				if orig != null:
					var mname: String = orig.resource_name
					if mname == "":
						mname = "Mat_%d" % s
					var shared: Material = _get_shared_material(mname, orig)
					if mats_to_external:
						var ext_path: String = SHARED_MAT_DIR + mname + ".tres"
						if not FileAccess.file_exists(ext_path):
							ResourceSaver.save(shared, ext_path, ResourceSaver.FLAG_CHANGE_PATH)
						shared = load(ext_path) as Material
					dup.surface_set_material(s, shared)
			mi.mesh = dup
	for c in node.get_children():
		_remap_and_repath(c, mats_to_external)


func _set_owner_recursive(node: Node, root: Node) -> void:
	if node != root:
		node.owner = root
	for c in node.get_children():
		_set_owner_recursive(c, root)


func _bake_shared_animations() -> void:
	var packed: PackedScene = load("res://assets/char_anims/JungleMotion.glb") as PackedScene
	if packed == null:
		printerr("MISSING JungleMotion.glb")
		return
	var inst: Node = packed.instantiate()
	var ap: AnimationPlayer = _find_node_of_type(inst, "AnimationPlayer") as AnimationPlayer
	if ap == null:
		printerr("No AnimationPlayer in JungleMotion.glb")
		inst.free()
		return
	var src_lib: AnimationLibrary = ap.get_animation_library("")
	var out_lib := AnimationLibrary.new()
	for anim_name in src_lib.get_animation_list():
		var anim: Animation = src_lib.get_animation(anim_name).duplicate(true)
		if anim_name in LOOP_CLIPS:
			anim.loop_mode = Animation.LOOP_LINEAR
		else:
			anim.loop_mode = Animation.LOOP_NONE
		out_lib.add_animation(anim_name, anim)
	var out_path := "res://assets/char_anims/jungle_motion.res"
	var err := ResourceSaver.save(out_lib, out_path, ResourceSaver.FLAG_COMPRESS)
	if err != OK:
		printerr("Failed saving ", out_path, " err=", err)
	else:
		print("  Saved shared AnimationLibrary: %s (%d clips)" % [out_path, out_lib.get_animation_list().size()])
	inst.free()


func _bake_characters() -> void:
	# Ensure materials exist with external paths first so PackedScene references them instead of embedding!
	var out_dir := "res://assets/baked_chars/"
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(out_dir))
	for cname in CHARACTERS.keys():
		var glb_path: String = CHARACTERS[cname]
		var packed: PackedScene = load(glb_path) as PackedScene
		if packed == null:
			printerr("MISSING ", glb_path)
			continue
		var inst: Node = packed.instantiate()
		inst.name = cname
		# Strip embedded duplicate AnimationPlayer; runtime attaches shared jungle_motion.res.
		var ap: AnimationPlayer = _find_node_of_type(inst, "AnimationPlayer") as AnimationPlayer
		if ap != null:
			ap.get_parent().remove_child(ap)
			ap.free()
		_remap_and_repath(inst, true)
		_set_owner_recursive(inst, inst)
		var out_scene := PackedScene.new()
		out_scene.pack(inst)
		var out_path: String = out_dir + str(cname) + ".tscn"
		var err := ResourceSaver.save(out_scene, out_path)
		if err != OK:
			printerr("Failed saving ", out_path, " err=", err)
		else:
			print("  Baked character: ", out_path)
		inst.free()


func _bake_env_kits() -> void:
	var out_dir := "res://assets/baked_env/"
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(out_dir))
	for kname in ENV_KITS.keys():
		var info: Dictionary = ENV_KITS[kname]
		var packed: PackedScene = load(info["path"]) as PackedScene
		if packed == null:
			printerr("MISSING ", info["path"])
			continue
		var inst: Node = packed.instantiate()
		inst.name = kname
		_remap_and_repath(inst, true)
		var kit_dir: String = out_dir + str(kname) + "/"
		DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(kit_dir))
		var saved_parts := 0
		if info["keep_assembly"]:
			_set_owner_recursive(inst, inst)
			var ps := PackedScene.new()
			ps.pack(inst)
			var out_path: String = kit_dir + str(kname) + ".tscn"
			var err := ResourceSaver.save(ps, out_path)
			if err != OK:
				printerr("Failed saving ", out_path, " err=", err)
			else:
				saved_parts = 1
		else:
			for c in inst.get_children():
				if c is MeshInstance3D:
					var mi := c as MeshInstance3D
					var out_path: String = kit_dir + str(mi.name) + ".res"
					var err := ResourceSaver.save(mi.mesh, out_path, ResourceSaver.FLAG_COMPRESS)
					if err != OK:
						printerr("Failed saving ", out_path, " err=", err)
					else:
						saved_parts += 1
		print("  Baked env kit: %s (%d items)" % [kname, saved_parts])
		inst.free()


func _bake_vehicles() -> void:
	var out_dir := "res://assets/baked_vehicles/"
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(out_dir))
	for vname in VEHICLES.keys():
		var glb_path: String = VEHICLES[vname]
		var packed: PackedScene = load(glb_path) as PackedScene
		if packed == null:
			printerr("MISSING ", glb_path)
			continue
		var inst: Node = packed.instantiate()
		inst.name = vname
		_remap_and_repath(inst, true)
		_set_owner_recursive(inst, inst)
		var ps := PackedScene.new()
		ps.pack(inst)
		var out_path: String = out_dir + str(vname) + ".tscn"
		var err := ResourceSaver.save(ps, out_path)
		if err != OK:
			printerr("Failed saving ", out_path, " err=", err)
		else:
			print("  Baked vehicle/part: ", out_path)
		inst.free()


func _find_node_of_type(root: Node, type_name: String) -> Node:
	if root.get_class() == type_name:
		return root
	for c in root.get_children():
		var found := _find_node_of_type(c, type_name)
		if found != null:
			return found
	return null
