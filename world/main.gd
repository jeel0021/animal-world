extends Node3D
## Animal World: Jungle City — Phase 1 Main World (300 x 300 m).

const SaveMgrScript := preload("res://scripts/save_manager.gd")
const AudioMgrScript := preload("res://scripts/audio_manager.gd")
const WeatherMgrScript := preload("res://scripts/weather_manager.gd")
const CameraRigScript := preload("res://scripts/camera_rig.gd")
const PlayerScript := preload("res://scripts/player_controller.gd")
const VehicleScript := preload("res://scripts/vehicle_controller.gd")
const GameUIScript := preload("res://scripts/game_ui.gd")

const LAYOUT_PATH := "res://assets/nat_terrain/layout.json"

var save_mgr: Node
var audio_mgr: Node
var weather_mgr: Node
var cam_rig: Node3D
var player: CharacterBody3D
var ui: CanvasLayer
var external_hud := false
var pacing := preload("res://host/frame_pacing.gd").new()

var vehicles: Array[CharacterBody3D] = []
var active_vehicle: CharacterBody3D = null
var _world_props: Node3D
var _garage_pos := Vector3(-70.0, 0.0, 97.0)
var _spawn_pos := Vector3(-72.0, 0.1, 102.5)
var _stunt_pos := Vector3(110.0, 0.1, 78.0)

var _fps_accum := 0.0
var _fps_frames := 0
var _fps_display := 60.0
var _splash_timer := 0.65
var _splash_done := false
var _ui_tick := 0.0


func _ready() -> void:
	save_mgr = SaveMgrScript.new()
	save_mgr.name = "SaveManager"
	save_mgr.load_save()
	add_child(save_mgr)

	audio_mgr = AudioMgrScript.new()
	audio_mgr.name = "AudioManager"
	add_child(audio_mgr)

	var env_node := WorldEnvironment.new()
	env_node.name = "WorldEnvironment"
	add_child(env_node)

	var sun := DirectionalLight3D.new()
	sun.name = "SunLight"
	add_child(sun)

	cam_rig = CameraRigScript.new()
	cam_rig.name = "CameraRig"
	add_child(cam_rig)

	weather_mgr = WeatherMgrScript.new()
	weather_mgr.name = "WeatherManager"
	weather_mgr.current_mood = str(save_mgr.get_value("weather", "sunny"))
	var saved: Variant = save_mgr.get_value("quality", 0)
	weather_mgr.current_quality = int(saved) if saved in [0, 1, 2] else 0
	external_hud = Engine.has_singleton("JungleCityHost")
	add_child(pacing)
	pacing.set_quality(weather_mgr.current_quality)
	weather_mgr.quality_changed.connect(pacing.set_quality)
	add_child(weather_mgr)
	weather_mgr.setup(env_node, sun, cam_rig.camera)
	audio_mgr.set_weather(weather_mgr.current_mood)

	_world_props = Node3D.new()
	_world_props.name = "WorldGeometry"
	add_child(_world_props)

	_build_world()
	_build_player_and_vehicles()
	_build_ui()

	cam_rig.set_target(player, 4.8, 1.45, true)
	cam_rig.reset_behind_target()
	if external_hud:
		add_child(preload("res://host/bridge.gd").new())


func _load_env_mesh(kit: String, part: String) -> Mesh:
	var p := "res://assets/baked_env/%s/%s.res" % [kit, part]
	return load(p) as Mesh


func _place_mesh(parent: Node3D, kit: String, part: String, pos: Vector3, yaw_deg: float = 0.0, scale_v: Vector3 = Vector3.ONE, add_box_col: bool = false) -> MeshInstance3D:
	var m := _load_env_mesh(kit, part)
	if m == null:
		return null
	var mi := MeshInstance3D.new()
	mi.name = part
	mi.mesh = m
	mi.position = pos
	mi.rotation.y = deg_to_rad(yaw_deg)
	mi.scale = scale_v
	parent.add_child(mi)
	if add_box_col:
		_add_aabb_collider(mi, m.get_aabb())
	return mi


func _add_aabb_collider(parent: Node3D, aabb: AABB) -> void:
	if aabb.size.length_squared() < 0.0001:
		return
	var sb := StaticBody3D.new()
	sb.collision_layer = 1
	var cs := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = aabb.size
	cs.shape = box
	cs.position = aabb.position + aabb.size * 0.5
	sb.add_child(cs)
	parent.add_child(sb)


func _place_lod_group(parent: Node3D, kit: String, prefix: String, pos: Vector3, yaw_deg: float, s: float, lod1_dist: float, lod2_dist: float, far_dist: float) -> void:
	var grp := Node3D.new()
	grp.position = pos
	grp.rotation.y = deg_to_rad(yaw_deg)
	grp.scale = Vector3.ONE * s
	parent.add_child(grp)

	var tiers := [
		["LOD0", 0.0, lod1_dist],
		["LOD1", lod1_dist, lod2_dist],
		["LOD2", lod2_dist, far_dist],
	]
	for t in tiers:
		var m := _load_env_mesh(kit, "%s_%s" % [prefix, t[0]])
		if m == null:
			continue
		var mi := MeshInstance3D.new()
		mi.mesh = m
		mi.visibility_range_begin = t[1]
		mi.visibility_range_end = t[2]
		mi.visibility_range_begin_margin = 2.0 if t[1] > 0.0 else 0.0
		mi.visibility_range_end_margin = 2.0
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if t[0] == "LOD0" else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		grp.add_child(mi)


func _place_multimesh_group(parent: Node3D, kit: String, part: String, transforms: Array[Transform3D], cast_shadow: bool = false, add_box_col: bool = false) -> MultiMeshInstance3D:
	if transforms.is_empty():
		return null
	var m := _load_env_mesh(kit, part)
	if m == null:
		return null
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = m
	mm.instance_count = transforms.size()
	for i in range(transforms.size()):
		mm.set_instance_transform(i, transforms[i])
	var mmi := MultiMeshInstance3D.new()
	mmi.name = part + "_MM"
	mmi.multimesh = mm
	mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if cast_shadow else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(mmi)
	if add_box_col:
		var aabb := m.get_aabb()
		for xf in transforms:
			var sb := StaticBody3D.new()
			sb.collision_layer = 1
			sb.transform = xf
			var cs := CollisionShape3D.new()
			var box := BoxShape3D.new()
			box.size = aabb.size
			cs.shape = box
			cs.position = aabb.position + aabb.size * 0.5
			sb.add_child(cs)
			parent.add_child(sb)
	return mmi


func _build_world() -> void:
	var layout: Dictionary = {}
	if FileAccess.file_exists(LAYOUT_PATH):
		var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(LAYOUT_PATH))
		if typeof(parsed) == TYPE_DICTIONARY:
			layout = parsed

	# 1. 300 x 300 m Terrain + exact HeightMapShape3D
	var terr_packed := load("res://assets/baked_env/nat_terrain/nat_terrain.tscn") as PackedScene
	if terr_packed != null:
		var terr := terr_packed.instantiate() as Node3D
		terr.position = Vector3(0.0, -0.04, 0.0)
		_world_props.add_child(terr)
	if layout.has("height_rows_south_to_north"):
		var rows: Array = layout["height_rows_south_to_north"]
		var dim := rows.size()
		var step := float(layout.get("sample_step", 5))
		var data := PackedFloat32Array()
		data.resize(dim * dim)
		for gz in range(dim):
			var src_row: Array = rows[dim - 1 - gz]
			for gx in range(dim):
				data[gz * dim + gx] = float(src_row[gx]) / step
		var hshape := HeightMapShape3D.new()
		hshape.map_width = dim
		hshape.map_depth = dim
		hshape.map_data = data
		var hbody := StaticBody3D.new()
		hbody.name = "TerrainCollider"
		hbody.collision_layer = 1
		hbody.position = Vector3(0.0, -0.04, 0.0)
		hbody.scale = Vector3(step, step, step)
		var hcs := CollisionShape3D.new()
		hcs.shape = hshape
		hbody.add_child(hcs)
		_world_props.add_child(hbody)

	# 2. Road Loop (40 ordered placements from layout.json)
	var roads_root := Node3D.new()
	roads_root.name = "Roads"
	_world_props.add_child(roads_root)
	var road_floor := StaticBody3D.new()
	road_floor.name = "RoadDatumCollider"
	road_floor.collision_layer = 1
	var rcs := CollisionShape3D.new()
	var rbox := BoxShape3D.new()
	rbox.size = Vector3(242.0, 0.2, 242.0)
	rcs.shape = rbox
	rcs.position = Vector3(0.0, -0.1, 0.0)
	road_floor.add_child(rcs)
	roads_root.add_child(road_floor)

	if layout.has("road_placements_xy_yaw_deg"):
		var road_batches: Dictionary = {}
		for entry in layout["road_placements_xy_yaw_deg"]:
			var part: String = str(entry[0])
			var bx := float(entry[1])
			var by := float(entry[2])
			var yaw_deg := float(entry[3])
			var xf := Transform3D(Basis.from_euler(Vector3(0.0, deg_to_rad(yaw_deg), 0.0)), Vector3(bx, 0.0, -by))
			if not road_batches.has(part):
				var arr: Array[Transform3D] = []
				road_batches[part] = arr
			road_batches[part].append(xf)
		for part in road_batches.keys():
			_place_multimesh_group(roads_root, "env_road_kit", str(part), road_batches[part], false, false)

	# 3. Jugaad Garage at anchor (-70, 0, 97) facing +Z (south) toward road loop
	var garage_packed := load("res://assets/baked_env/env_garage_jugaad/env_garage_jugaad.tscn") as PackedScene
	if garage_packed != null:
		var garage := garage_packed.instantiate() as Node3D
		garage.name = "JugaadGarage"
		garage.position = _garage_pos
		_world_props.add_child(garage)
		# Simple non-blocking perimeter colliders (bay open, lift gap >= 3.40 m clear).
		_add_static_box(garage, Vector3(-5.5, 1.8, -3.5), Vector3(0.5, 3.6, 8.0))
		_add_static_box(garage, Vector3(5.5, 2.0, -2.5), Vector3(6.0, 4.0, 7.0))
		_add_static_box(garage, Vector3(0.0, 1.8, -7.8), Vector3(18.0, 3.6, 0.4))

	# 4. Organic Village Zone (northwest quadrant: x -92..-42, z -96..-58)
	var village := Node3D.new()
	village.name = "Village"
	_world_props.add_child(village)
	var houses := [
		["House0", Vector3(-86, 0, -86), 8.0],
		["House1", Vector3(-70, 0, -90), -6.0],
		["House2", Vector3(-54, 0, -82), 14.0],
		["House1", Vector3(-82, 0, -64), 86.0],
		["House0", Vector3(-62, 0, -60), -172.0],
		["House2", Vector3(-42, 0, -66), 92.0],
	]
	for h in houses:
		_place_mesh(village, "env_village_kit", h[0], h[1], h[2], Vector3.ONE, true)
	_place_mesh(village, "env_road_kit", "DirtTrack", Vector3(-70, 0.01, -74), 90.0)
	_place_mesh(village, "env_road_kit", "DirtTrack", Vector3(-50, 0.01, -74), 90.0)
	_place_mesh(village, "env_village_kit", "WaterTank", Vector3(-76, 3.2, -91), 0.0)
	_place_mesh(village, "env_village_kit", "GardenWall", Vector3(-92, 0, -76), 90.0, Vector3.ONE, true)
	_place_mesh(village, "env_street_props", "Pump", Vector3(-68, 0, -72), 20.0, Vector3.ONE, true)

	# 5. Market Street & Chai Tapri social hub (northeast quadrant: x 38..92, z -96..-64)
	var market := Node3D.new()
	market.name = "MarketAndChai"
	_world_props.add_child(market)
	var shops := [
		["Shop0", Vector3(44, 0, -92), 0.0],
		["Shop1", Vector3(58, 0, -92), 0.0],
		["Shop2", Vector3(72, 0, -92), 0.0],
		["Shop1", Vector3(86, 0, -92), -10.0],
		["Shop2", Vector3(52, 0, -68), 180.0],
		["Shop0", Vector3(70, 0, -68), 176.0],
	]
	for s in shops:
		_place_mesh(market, "env_market_kit", s[0], s[1], s[2], Vector3.ONE, true)
	_place_mesh(market, "env_market_kit", "Awning0", Vector3(44, 2.7, -89.5), 0.0)
	_place_mesh(market, "env_market_kit", "Awning1", Vector3(58, 2.7, -89.5), 0.0)
	_place_mesh(market, "env_market_kit", "Awning2", Vector3(72, 2.7, -89.5), 0.0)
	_place_mesh(market, "env_market_kit", "Produce0", Vector3(48, 0, -87.0), 12.0)
	_place_mesh(market, "env_market_kit", "Produce1", Vector3(64, 0, -87.0), -8.0)
	_place_mesh(market, "env_market_kit", "Produce2", Vector3(78, 0, -87.0), 5.0)
	_place_mesh(market, "env_market_kit", "MarketBump", Vector3(62, 0.02, -80.0), 90.0)
	_place_mesh(market, "env_street_props", "Handcart", Vector3(79, 0, -76.0), -28.0, Vector3.ONE, true)

	# Iconic Chai Tapri kiosk hub (exact relative offsets preserved)
	var chai := Node3D.new()
	chai.name = "ChaiTapri"
	chai.position = Vector3(32.0, 0.0, -74.0)
	chai.rotation.y = deg_to_rad(-18.0)
	market.add_child(chai)
	_place_mesh(chai, "env_chai_tapri", "ChaiKiosk", Vector3.ZERO, 0.0, Vector3.ONE, true)
	_place_mesh(chai, "env_chai_tapri", "TeaStove", Vector3(0.0, 0.92, 0.45), 0.0)
	_place_mesh(chai, "env_chai_tapri", "Parasol", Vector3(-2.3, 0.0, 1.5), 0.0)
	_place_mesh(chai, "env_chai_tapri", "TeaBench", Vector3(-2.2, 0.0, 1.2), 12.0, Vector3.ONE, true)
	_place_mesh(chai, "env_chai_tapri", "Stool0", Vector3(-0.7, 0.0, 2.1), 0.0)
	_place_mesh(chai, "env_chai_tapri", "Stool1", Vector3(0.2, 0.0, 2.3), 15.0)
	_place_mesh(chai, "env_chai_tapri", "Stool2", Vector3(1.1, 0.0, 2.0), -10.0)

	# 6. Central Banyan Square / Park
	var park := Node3D.new()
	park.name = "CentralPark"
	_world_props.add_child(park)
	_place_lod_group(park, "nat_trees_banyan", "Banyan0", Vector3(0, 0, 0), 20.0, 1.15, 42.0, 95.0, 220.0)
	_place_lod_group(park, "nat_trees_banyan", "Banyan1", Vector3(-22, 0, 16), 115.0, 0.95, 40.0, 90.0, 220.0)
	_place_lod_group(park, "nat_trees_banyan", "Banyan0", Vector3(24, 0, -14), 240.0, 0.9, 40.0, 90.0, 220.0)
	_place_mesh(park, "env_street_props", "Shrine", Vector3(9.0, 0.0, 6.0), -45.0, Vector3.ONE, true)
	_place_mesh(park, "env_street_props", "BusStop", Vector3(-16.0, 0.0, 98.0), 0.0, Vector3.ONE, true)
	_place_mesh(park, "nat_foliage_ground", "Marigolds", Vector3(7.0, 0.0, 5.2), 10.0)
	_place_mesh(park, "nat_foliage_ground", "Tulsi", Vector3(11.0, 0.0, 6.8), 35.0)

	# 7. Stunt Road along x = 110 heading north (-Z)
	var stunt := Node3D.new()
	stunt.name = "StuntZone"
	_world_props.add_child(stunt)
	_place_mesh(stunt, "env_stunt_kit", "StartBanner", Vector3(110.0, 0.0, 70.0), 0.0)
	var mega := _place_mesh(stunt, "env_stunt_kit", "MegaRamp", Vector3(110.0, 0.0, 50.0), 0.0)
	if mega != null:
		_add_wedge_collider(mega, 6.0, 12.0, 3.0)
	var dj := _place_mesh(stunt, "env_stunt_kit", "DirtJump", Vector3(110.0, 0.0, -14.0), 0.0)
	if dj != null:
		_add_wedge_collider(dj, 4.0, 6.0, 1.1)
	var rail_xfs: Array[Transform3D] = []
	for gz in [64.0, 58.0, 30.0, 12.0, -6.0, -32.0, -52.0]:
		rail_xfs.append(Transform3D(Basis.IDENTITY, Vector3(105.0, 0.0, gz)))
		rail_xfs.append(Transform3D(Basis.IDENTITY, Vector3(115.0, 0.0, gz)))
	_place_multimesh_group(stunt, "env_stunt_kit", "Guardrail", rail_xfs, true, true)
	var tyre_xfs: Array[Transform3D] = [
		Transform3D(Basis.from_euler(Vector3(0.0, deg_to_rad(90.0), 0.0)), Vector3(105.2, 0.0, 44.0)),
		Transform3D(Basis.from_euler(Vector3(0.0, deg_to_rad(90.0), 0.0)), Vector3(114.8, 0.0, 44.0)),
	]
	_place_multimesh_group(stunt, "env_stunt_kit", "TyreBarrier", tyre_xfs, true, true)
	# Breakable loose crates & barrels downrange
	for cx in [108.4, 110.0, 111.6]:
		_spawn_breakable(stunt, "LooseCrate", Vector3(cx, 0.45, -36.0))
	for bx in [109.1, 110.9]:
		_spawn_breakable(stunt, "LooseBarrel", Vector3(bx, 0.55, -48.0))
	_spawn_breakable(stunt, "LooseCrate", Vector3(110.0, 0.45, 22.0))

	# 8. Streetlamps (capped night OmniLights) & Utility poles + ribbons
	var lamp_spots := [
		Vector3(-76, 0, 103), Vector3(-62, 0, 103), Vector3(-10, 0, 104),
		Vector3(38, 0, 104), Vector3(103, 0, 72), Vector3(103, 0, 36),
		Vector3(56, 0, -82), Vector3(74, 0, -82), Vector3(-68, 0, -76),
		Vector3(8, 0, -8), Vector3(-10, 0, 12), Vector3(-103, 0, 10),
	]
	var lamp_xfs: Array[Transform3D] = []
	for idx in range(lamp_spots.size()):
		var lp: Vector3 = lamp_spots[idx]
		lamp_xfs.append(Transform3D(Basis.IDENTITY, lp))
		var omni := OmniLight3D.new()
		omni.position = lp + Vector3(0.0, 5.2, 0.0)
		omni.light_color = Color(1.0, 0.80, 0.44)
		omni.light_energy = 1.6
		omni.omni_range = 16.0
		omni.shadow_enabled = false
		omni.visible = false
		_world_props.add_child(omni)
		weather_mgr.night_lights.append(omni)
	_place_multimesh_group(_world_props, "env_street_props", "StreetLamp", lamp_xfs, false, false)

	var pole_xfs: Array[Transform3D] = []
	var wire_xfs: Array[Transform3D] = []
	for pz in [-80.0, -40.0, 0.0, 40.0, 80.0]:
		pole_xfs.append(Transform3D(Basis.IDENTITY, Vector3(-104.2, 0, pz)))
		if pz < 80.0:
			wire_xfs.append(Transform3D(Basis.IDENTITY, Vector3(-104.2, 6.4, pz)))
	_place_multimesh_group(_world_props, "env_street_props", "UtilityPole", pole_xfs, false, false)
	_place_multimesh_group(_world_props, "env_street_props", "WireSpan", wire_xfs, false, false)
	_place_mesh(_world_props, "env_street_props", "Bin", Vector3(-60, 0, 96), 0.0)
	var bollard_xfs: Array[Transform3D] = [
		Transform3D(Basis.IDENTITY, Vector3(-76, 0, 104.8)),
		Transform3D(Basis.IDENTITY, Vector3(-68, 0, 104.8)),
	]
	_place_multimesh_group(_world_props, "env_street_props", "Bollard", bollard_xfs, false, false)

	# 9. Palms, Rocks (half-buried organically around outer hills) & MultiMesh Grass/Shrubs
	var rng := RandomNumberGenerator.new()
	rng.seed = 20261222
	var nature := Node3D.new()
	nature.name = "Nature"
	_world_props.add_child(nature)

	var palm_spots := [
		Vector3(-92, 0, 94), Vector3(-52, 0, 92), Vector3(-34, 0, 82),
		Vector3(16, 0, 88), Vector3(68, 0, 82), Vector3(92, 0, 62),
		Vector3(94, 0, -28), Vector3(26, 0, -88), Vector3(-28, 0, -84),
		Vector3(-92, 0, -28), Vector3(-92, 0, 32), Vector3(44, 0, 32),
		Vector3(-42, 0, -28), Vector3(72, 0, 18), Vector3(88, 0, 94),
		Vector3(-82, 0, 12), Vector3(-68, 0, 42), Vector3(-16, 0, 56),
		Vector3(24, 0, 48), Vector3(58, 0, 48), Vector3(66, 0, -18),
		Vector3(12, 0, -56), Vector3(-24, 0, -52), Vector3(-78, 0, -34),
		Vector3(94, 0, -54), Vector3(-48, 0, 18), Vector3(34, 0, -36),
	]
	for i in range(palm_spots.size()):
		var pf := "Palm%d" % (i % 3)
		_place_lod_group(nature, "nat_trees_palm", pf, palm_spots[i], rng.randf_range(0, 360), rng.randf_range(0.9, 1.25), 32.0, 75.0, 220.0)

	# Extra banyans to make town skyline lush
	for bp in [
		[Vector3(-48, 0, -48), "Banyan1", 40.0, 1.05],
		[Vector3(46, 0, 8), "Banyan0", 145.0, 1.0],
		[Vector3(18, 0, 62), "Banyan1", 210.0, 0.95],
		[Vector3(-64, 0, -18), "Banyan0", 75.0, 1.1],
	]:
		_place_lod_group(nature, "nat_trees_banyan", bp[1], bp[0], bp[2], bp[3], 40.0, 90.0, 220.0)

	for i in range(28):
		var side := i % 4
		var rx := 0.0
		var rz := 0.0
		if side == 0:
			rx = rng.randf_range(-140, 140); rz = rng.randf_range(-142, -128)
		elif side == 1:
			rx = rng.randf_range(-140, 140); rz = rng.randf_range(128, 142)
		elif side == 2:
			rx = rng.randf_range(-142, -128); rz = rng.randf_range(-126, 126)
		else:
			rx = rng.randf_range(128, 142); rz = rng.randf_range(-126, 126)
		var rf := "Rock%d" % (i % 3)
		_place_lod_group(nature, "nat_rocks", rf, Vector3(rx, -0.35, rz), rng.randf_range(0, 360), rng.randf_range(1.1, 2.3), 42.0, 95.0, 240.0)

	_build_foliage_multimesh(nature, rng, "Grass0", 160)
	_build_foliage_multimesh(nature, rng, "Shrub0", 65)


func _build_foliage_multimesh(parent: Node3D, rng: RandomNumberGenerator, part: String, count: int) -> void:
	var m := _load_env_mesh("nat_foliage_ground", part)
	if m == null:
		return
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = m
	mm.instance_count = count
	var placed := 0
	var attempts := 0
	while placed < count and attempts < count * 5:
		attempts += 1
		var x := rng.randf_range(-100.0, 100.0)
		var z := rng.randf_range(-100.0, 100.0)
		# Keep off garage lot and stunt road
		if x > -84.0 and x < -54.0 and z > 84.0 and z < 116.0:
			continue
		if absf(x - 110.0) < 10.0:
			continue
		var s := rng.randf_range(0.85, 1.45)
		var basis := Basis.from_euler(Vector3(0.0, rng.randf_range(0.0, TAU), 0.0)).scaled(Vector3.ONE * s)
		mm.set_instance_transform(placed, Transform3D(basis, Vector3(x, -0.02, z)))
		placed += 1
	mm.instance_count = placed
	var mmi := MultiMeshInstance3D.new()
	mmi.name = part + "_Batch"
	mmi.multimesh = mm
	mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mmi.visibility_range_end = 18.0 if weather_mgr.current_quality == 0 else 42.0
	parent.add_child(mmi)
	weather_mgr.grass_batches.append(mmi)


func _add_static_box(parent: Node3D, pos: Vector3, size: Vector3) -> void:
	var sb := StaticBody3D.new()
	sb.collision_layer = 1
	var cs := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = size
	cs.shape = box
	cs.position = pos
	sb.add_child(cs)
	parent.add_child(sb)


func _add_wedge_collider(parent: Node3D, w: float, d: float, h: float) -> void:
	# Approach at local z=0, peak at local z=-d (heading north -Z in Godot).
	var pts := PackedVector3Array([
		Vector3(-w * 0.5, 0.0, 0.0),
		Vector3(w * 0.5, 0.0, 0.0),
		Vector3(-w * 0.5, 0.0, -d),
		Vector3(w * 0.5, 0.0, -d),
		Vector3(-w * 0.5, h, -d),
		Vector3(w * 0.5, h, -d),
	])
	var poly := ConvexPolygonShape3D.new()
	poly.points = pts
	var sb := StaticBody3D.new()
	sb.collision_layer = 1
	var cs := CollisionShape3D.new()
	cs.shape = poly
	sb.add_child(cs)
	parent.add_child(sb)


func _spawn_breakable(parent: Node3D, part: String, pos: Vector3) -> void:
	var m := _load_env_mesh("env_stunt_kit", part)
	if m == null:
		return
	var rb := RigidBody3D.new()
	rb.name = part
	rb.collision_layer = 8
	rb.collision_mask = 1 | 4 | 8
	rb.mass = 8.0
	rb.position = pos
	var mi := MeshInstance3D.new()
	mi.mesh = m
	rb.add_child(mi)
	var aabb := m.get_aabb()
	var cs := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = aabb.size
	cs.shape = box
	cs.position = aabb.position + aabb.size * 0.5
	rb.add_child(cs)
	parent.add_child(rb)


func _build_player_and_vehicles() -> void:
	player = PlayerScript.new()
	player.name = "Player"
	player.current_char = str(save_mgr.get_value("character", "Tiger"))
	player.audio_mgr = audio_mgr
	player.weather_mgr = weather_mgr
	player.camera_ref = cam_rig.camera
	player.position = _spawn_pos
	player.rotation.y = PI  # face south (+Z) toward road
	add_child(player)
	player.set_character(
		str(save_mgr.get_value("character", "Tiger")),
		str(save_mgr.get_value("palette", "default")),
		str(save_mgr.get_value("eyes", "default")),
		bool(save_mgr.get_value("show_antlers", true))
	)

	var bike := _create_vehicle("motorcycle", Vector3(-72.0, 0.08, 108.6), PI * 0.5)
	var auto_v := _create_vehicle("auto_rickshaw", Vector3(-63.0, 0.08, 111.2), -PI * 0.5)
	bike.set_rocket_booster(bool(save_mgr.get_value("rocket_booster", false)))
	bike.set_monster_tyres(bool(save_mgr.get_value("monster_tyres", false)))
	auto_v.set_rocket_booster(true)


func _create_vehicle(kind: String, pos: Vector3, yaw: float) -> CharacterBody3D:
	var v: CharacterBody3D = VehicleScript.new()
	v.vehicle_kind = kind
	v.name = "Vehicle_" + kind
	v.audio_mgr = audio_mgr
	v.weather_mgr = weather_mgr
	v.camera_ref = cam_rig.camera
	v.position = pos
	v.rotation.y = yaw
	v.stunt_landed.connect(func(air_t: float, dist: float):
		ui.show_toast("STUNT! %.1f m  (%.1fs air)" % [dist, air_t], 2.8)
	)
	add_child(v)
	vehicles.append(v)
	return v


func _build_ui() -> void:
	ui = GameUIScript.new()
	ui.name = "GameUI"
	ui.external_hud = external_hud
	add_child(ui)
	ui.set_audio(audio_mgr)
	if not external_hud:
		ui.phone_panel.visibility_changed.connect(_menu_pacing)
		ui.creator_panel.visibility_changed.connect(_menu_pacing)

	ui.spawn_vehicle_requested.connect(_on_spawn_vehicle)
	ui.toggle_booster_requested.connect(_on_toggle_booster)
	ui.toggle_monster_requested.connect(_on_toggle_monster)
	ui.weather_requested.connect(func(mood: String):
		weather_mgr.apply_weather(mood)
		audio_mgr.set_weather(mood)
		save_mgr.set_value("weather", mood)
	)
	ui.teleport_garage_requested.connect(func():
		_teleport_actor(_spawn_pos, PI)
		ui.show_toast("Jugaad Garage")
	)
	ui.teleport_stunt_requested.connect(func():
		_teleport_actor(_stunt_pos, 0.0)
		ui.show_toast("Stunt Road — Go North!")
	)
	ui.enter_exit_requested.connect(_on_enter_exit)
	ui.camera_reset_requested.connect(func(): cam_rig.reset_behind_target())
	ui.emote_requested.connect(func(): player.trigger_emote("emote_roar"))
	ui.horn_requested.connect(func():
		if active_vehicle != null:
			active_vehicle.honk()
	)
	ui.quality_requested.connect(func(lvl: int):
		weather_mgr.apply_quality(lvl)
		save_mgr.set_value("quality", lvl)
		ui.show_toast("Quality: %s" % ["Low", "Medium", "High"][lvl])
	)
	ui.character_selected.connect(func(cname: String, pal: String, eyes: String, ant: bool):
		player.set_character(cname, pal, eyes, ant)
		save_mgr.set_value("character", cname)
		save_mgr.set_value("palette", pal)
		save_mgr.set_value("eyes", eyes)
		save_mgr.set_value("show_antlers", ant)
		ui.show_toast("Hero: %s" % cname)
	)


func _menu_pacing() -> void:
	pacing.set_playing(_splash_done and not ui.phone_panel.visible and not ui.creator_panel.visible)


func _on_spawn_vehicle(kind: String) -> void:
	var target_veh: CharacterBody3D = null
	for v in vehicles:
		if v.vehicle_kind == kind:
			target_veh = v
			break
	var ref_node: Node3D = active_vehicle if active_vehicle != null else player
	var fwd := -ref_node.global_transform.basis.z
	var spawn_at := ref_node.global_position + fwd * 3.8
	spawn_at.y = 0.25
	if target_veh == null:
		target_veh = _create_vehicle(kind, spawn_at, ref_node.global_rotation.y)
	else:
		if active_vehicle == target_veh:
			_on_enter_exit()
		target_veh.global_position = spawn_at
		target_veh.global_rotation = Vector3(0.0, ref_node.global_rotation.y, 0.0)
	audio_mgr.play_sfx("wrench", -8.0)
	save_mgr.set_value("vehicle", kind)
	ui.show_toast("Spawned %s" % ("Motorcycle" if kind == "motorcycle" else "Auto-Rickshaw"))


func _on_toggle_booster() -> void:
	var v: CharacterBody3D = active_vehicle if active_vehicle != null else _nearest_vehicle(12.0)
	if v == null:
		ui.show_toast("Move near a vehicle first")
		return
	var next_on := not bool(v.rocket_enabled)
	v.set_rocket_booster(next_on)
	save_mgr.set_value("rocket_booster", next_on)
	audio_mgr.play_sfx("wrench", -7.0)
	ui.show_toast("Rocket Booster: %s" % ("ON" if next_on else "OFF"))


func _on_toggle_monster() -> void:
	var v: CharacterBody3D = active_vehicle if active_vehicle != null else _nearest_vehicle(12.0)
	if v == null:
		ui.show_toast("Move near a vehicle first")
		return
	var next_on := not bool(v.monster_enabled)
	v.set_monster_tyres(next_on)
	save_mgr.set_value("monster_tyres", next_on)
	audio_mgr.play_sfx("wrench", -7.0)
	ui.show_toast("Monster Tyres: %s" % ("ON" if next_on else "OFF"))


func _nearest_vehicle(max_dist: float) -> CharacterBody3D:
	var best: CharacterBody3D = null
	var best_d := max_dist
	for v in vehicles:
		var d := player.global_position.distance_to(v.global_position)
		if d < best_d:
			best_d = d
			best = v
	return best


func _on_enter_exit() -> void:
	if active_vehicle != null:
		var exit_pos := active_vehicle.global_position + active_vehicle.global_transform.basis.x * -1.7 + Vector3(0.0, 0.2, 0.0)
		var yaw := active_vehicle.global_rotation.y
		active_vehicle.set_driver_active(false)
		player.dismount_vehicle(self, exit_pos, yaw)
		active_vehicle = null
		cam_rig.set_target(player, 4.8, 1.45, true)
		return
	var near := _nearest_vehicle(6.8)
	if near == null:
		ui.show_toast("No vehicle nearby")
		return
	active_vehicle = near
	player.mount_vehicle(near, near.seat_driver, near.get_drive_anim())
	near.set_driver_active(true)
	var dist := 4.4 if near.vehicle_kind == "motorcycle" else 5.6
	cam_rig.set_target(near, dist, 1.55, true)
	cam_rig.reset_behind_target()


func _teleport_actor(pos: Vector3, yaw: float) -> void:
	if active_vehicle != null:
		active_vehicle.global_position = pos + Vector3(0.0, 0.15, 0.0)
		active_vehicle.global_rotation = Vector3(0.0, yaw, 0.0)
		active_vehicle.velocity = Vector3.ZERO
	else:
		player.global_position = pos
		player.global_rotation = Vector3(0.0, yaw, 0.0)
		player.velocity = Vector3.ZERO
	cam_rig.reset_behind_target()


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		var k := (event as InputEventKey).keycode
		if k == KEY_E:
			_on_enter_exit()
		elif k == KEY_SPACE and active_vehicle == null:
			player.trigger_jump()
		elif k == KEY_R:
			player.trigger_emote("emote_roar")
		elif k == KEY_H and active_vehicle != null:
			active_vehicle.honk()
		elif k == KEY_M:
			var next_m: String = weather_mgr.cycle_weather()
			audio_mgr.set_weather(next_m)
			save_mgr.set_value("weather", next_m)
		elif k == KEY_F1:
			weather_mgr.apply_quality(0)
		elif k == KEY_F2:
			weather_mgr.apply_quality(1)
		elif k == KEY_F3:
			weather_mgr.apply_quality(2)
		elif k == KEY_B:
			_on_toggle_booster()
		elif k == KEY_T:
			_on_toggle_monster()
		elif k == KEY_C and not external_hud:
			ui.creator_panel.visible = not ui.creator_panel.visible
			if ui.creator_panel.visible:
				ui._refresh_preview()


func _process(delta: float) -> void:
	if not _splash_done:
		_splash_timer -= delta
		if _splash_timer <= 0.0:
			_splash_done = true
			ui.hide_splash()
			pacing.set_playing(true)
			print("JC playable")

	if external_hud:
		return
	# Feed touch controls into player or active vehicle.
	if active_vehicle != null:
		active_vehicle.steer_input = float(ui.steer_left_down) - float(ui.steer_right_down)
		active_vehicle.throttle_input = float(ui.accel_down) - float(ui.brake_down)
		active_vehicle.brake_input = ui.brake_down and active_vehicle.throttle_input < 0.0
		active_vehicle.boost_held = ui.boost_down
	else:
		player.move_input = Vector2(
			float(ui.steer_right_down) - float(ui.steer_left_down),
			float(ui.brake_down) - float(ui.accel_down)
		)
		if Input.is_action_just_pressed("ui_accept") and not ui.creator_panel.visible:
			player.trigger_jump()

	_fps_accum += delta
	_fps_frames += 1
	_ui_tick += delta
	if _fps_accum >= 0.4:
		_fps_display = _fps_frames / _fps_accum
		_fps_accum = 0.0
		_fps_frames = 0
	if _ui_tick >= 0.12:
		_ui_tick = 0.0
		var dc := int(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME))
		var prim := int(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME))
		var spd: float = float(active_vehicle.get_speed_kmh()) if active_vehicle != null else 0.0
		var heat: float = float(active_vehicle.boost_heat) if active_vehicle != null else 0.0
		var rkt: bool = bool(active_vehicle.rocket_enabled) if active_vehicle != null else false
		var mst: bool = bool(active_vehicle.monster_enabled) if active_vehicle != null else false
		ui.update_state(active_vehicle != null, spd, heat, rkt, mst, weather_mgr.current_mood, _fps_display, dc, prim)
