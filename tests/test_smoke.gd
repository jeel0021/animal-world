extends SceneTree
## Headless QA smoke test for Animal World: Jungle City (Phase 1).

var failures: Array[String] = []


func _check(cond: bool, msg: String) -> void:
	if not cond:
		failures.append(msg)
		printerr("FAIL: ", msg)
	else:
		print("PASS: ", msg)


func _init() -> void:
	call_deferred("_run")


func _run() -> void:
	var scene := load("res://world/main.tscn") as PackedScene
	_check(scene != null, "Load world/main.tscn")
	if scene == null:
		quit(1)
		return

	var main := scene.instantiate() as Node3D
	root.add_child(main)
	await process_frame
	await process_frame
	await physics_frame

	# 1. Check all 6 characters load, share 49-joint JungleRig & 12 shared clips.
	var player := main.get("player") as CharacterBody3D
	_check(player != null, "Player exists")
	for cname in ["Tiger", "Tigress", "Bear", "SheBear", "Stag", "Doe"]:
		player.call("set_character", cname, "default", "default", true)
		await process_frame
		var ap := player.get("anim_player") as AnimationPlayer
		var skel := _find_skel(player)
		var joints := skel.get_bone_count() if skel != null else 0
		var clip_count := ap.get_animation_list().size() if ap != null else 0
		_check(joints == 49, "%s has 49 bones (got %d)" % [cname, joints])
		_check(clip_count == 12, "%s has 12 shared clips (got %d)" % [cname, clip_count])
	player.call("set_character", "Tiger", "default", "default", true)

	# 2. Check both vehicles, sockets, rocket booster & monster tyres toggle cleanly.
	var vehs: Array = main.get("vehicles")
	_check(vehs.size() == 2, "Starter bike & auto spawned (%d)" % vehs.size())
	for v in vehs:
		var vn: String = str(v.get("vehicle_kind"))
		_check(v.get("seat_driver") != null, "%s has Socket_Seat_Driver" % vn)
		_check(v.get("socket_rear") != null, "%s has Socket_Rear" % vn)
		_check(v.get("steering_node") != null, "%s has Steering" % vn)
		v.call("set_rocket_booster", true)
		v.call("set_monster_tyres", true)
		await process_frame
		_check(v.get("booster_node") != null, "%s RocketBooster attached" % vn)
		var expected_tyres := 2 if vn == "motorcycle" else 3
		_check(v.get("monster_spin_nodes").size() == expected_tyres, "%s MonsterTyres attached (%d/%d)" % [vn, v.get("monster_spin_nodes").size(), expected_tyres])
		if vn == "auto_rickshaw":
			var mr := v.get("model_root") as Node3D
			_check(absf(mr.position.y - 0.311) < 0.001, "auto_rickshaw level lift y=%.3f (expected 0.311)" % mr.position.y)
			_check(absf(mr.rotation.x) < 0.001, "auto_rickshaw pitch=%.4f (expected 0.0)" % mr.rotation.x)
		v.call("set_monster_tyres", false)

	# 3. Raycast checks on garage, road datum, stunt runway, mega ramp, dirt jump, hills.
	var space := main.get_world_3d().direct_space_state
	var probes := [
		["Garage pad", Vector3(-72, 10, 100), -0.2, 0.25],
		["South highway", Vector3(0, 10, 110), -0.2, 0.25],
		["West highway", Vector3(-110, 10, 0), -0.2, 0.25],
		["North highway", Vector3(0, 10, -110), -0.2, 0.25],
		["East stunt start", Vector3(110, 10, 70), -0.2, 0.25],
		["MegaRamp mid slope", Vector3(110, 10, 44), 1.1, 1.9],
		["DirtJump mid slope", Vector3(110, 10, -17), 0.3, 0.9],
		["Runoff flat", Vector3(110, 10, -60), -0.2, 0.25],
		["NE hill border", Vector3(145, 20, -145), 0.5, 9.0],
	]
	for p in probes:
		var q := PhysicsRayQueryParameters3D.create(p[1], p[1] + Vector3(0, -30, 0))
		q.collision_mask = 1
		var hit := space.intersect_ray(q)
		var ok: bool = not hit.is_empty() and hit["position"].y >= p[2] and hit["position"].y <= p[3]
		var hy: float = hit["position"].y if not hit.is_empty() else -999.0
		_check(ok, "Ray %s y=%.3f (expected %.2f..%.2f)" % [p[0], hy, p[2], p[3]])

	# 4. Weather & quality preset swaps.
	var wmgr := main.get("weather_mgr") as Node
	for mood in ["sunny", "monsoon", "night", "sunny"]:
		wmgr.call("apply_weather", mood)
		await process_frame
		_check(wmgr.get("current_mood") == mood, "Weather switched to %s" % mood)
	for lvl in [0, 1, 2, 0]:
		wmgr.call("apply_quality", lvl)
		await process_frame
		_check(int(wmgr.get("current_quality")) == lvl, "Quality switched to %d" % lvl)

	# 5. Mount / dismount cycle.
	main.call("_on_enter_exit")
	await physics_frame
	_check(main.get("active_vehicle") != null, "Mounted nearby vehicle")
	main.call("_on_enter_exit")
	await physics_frame
	_check(main.get("active_vehicle") == null, "Dismounted cleanly")

	# Summary
	if failures.is_empty():
		print("=== SMOKE TEST: ALL PASS ===")
		quit(0)
	else:
		printerr("=== SMOKE TEST: %d FAILURES ===" % failures.size())
		quit(1)


func _find_skel(node: Node) -> Skeleton3D:
	if node is Skeleton3D:
		return node as Skeleton3D
	for c in node.get_children():
		var f := _find_skel(c)
		if f != null:
			return f
	return null
