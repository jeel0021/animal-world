extends SceneTree
## Headless resource conversion only. Keep every extremum that exceeds the error budget.
const FPS := 24.0
const FLIGHT_CHAIN := [
	"Hips", "Spine", "Chest", "ShoulderL", "ShoulderR", "UpperArmL", "UpperArmR",
	"LowerArmL", "LowerArmR", "HandL", "HandR",
]

func distance(a, b) -> float:
	if a is Vector3:
		return a.distance_to(b) * 1000.0
	var chord: float = minf((a-b).length(), (a+b).length())
	return rad_to_deg(4.0 * asin(minf(1.0, chord * 0.5)))

func reduce(v: Array, first: int, last: int, limit: float, keep: Array) -> void:
	var worst := limit
	var split := -1
	for i in range(first+1, last):
		var t := float(i-first) / (last-first)
		var error := distance(v[i], v[first].slerp(v[last], t) if v[i] is Quaternion else v[first].lerp(v[last], t))
		if error > worst:
			worst = error
			split = i
	if split >= 0:
		reduce(v, first, split, limit, keep)
		keep.append(split)
		reduce(v, split, last, limit, keep)

func value(a: Animation, i: int, t: float):
	if a.track_get_type(i) == Animation.TYPE_POSITION_3D:
		return a.position_track_interpolate(i, t)
	return a.rotation_track_interpolate(i, t).normalized()

func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() == 2:
		var saved: AnimationLibrary = ResourceLoader.load(args[0])
		var stream := FileAccess.open(args[1], FileAccess.WRITE)
		for clip in saved.get_animation_list():
			var a := saved.get_animation(clip)
			for i in a.get_track_count():
				var row := []
				for f in roundi(a.length*FPS)+1:
					var q = value(a,i,f/FPS)
					row.append([q.x,q.y,q.z] if q is Vector3 else [q.x,q.y,q.z,q.w])
				stream.store_line(JSON.stringify([clip,a.track_get_path(i).get_concatenated_subnames(),row]))
		quit()
		return
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	var err := doc.append_from_file(args[0], state)
	assert(err == OK)
	var node := doc.generate_scene(state, FPS)
	var rig: Skeleton3D = node.find_children("*","Skeleton3D",true,false)[0]
	var src: AnimationLibrary = node.find_children("*","AnimationPlayer",true,false)[0].get_animation_library("")
	var lib := AnimationLibrary.new()
	var refs := {}
	for clip in src.get_animation_list():
		var a := src.get_animation(clip)
		var out := Animation.new()
		out.length = a.length
		if clip in ["fly_flap", "fly_glide", "fly_climb", "fly_dive", "fly_hover", "fly_bank_l", "fly_bank_r"]:
			out.loop_mode = Animation.LOOP_LINEAR
		out.step = 1.0/FPS
		var n := roundi(a.length*FPS)
		refs[clip] = []
		for i in a.get_track_count():
			var kind := a.track_get_type(i)
			var path := a.track_get_path(i)
			var bone := String(path.get_concatenated_subnames())
			var rest := rig.get_bone_rest(rig.find_bone(bone))
			if kind == Animation.TYPE_SCALE_3D:
				for j in a.track_get_key_count(i):
					assert(a.track_get_key_value(i,j).distance_to(Vector3.ONE) < 0.0001)
				continue
			var pos := kind == Animation.TYPE_POSITION_3D
			var curved := clip.begins_with("fly_") and not pos and bone in FLIGHT_CHAIN
			if curved:
				# Keep the joint velocity continuous between the authored flight samples.
				a.loop_mode = out.loop_mode
				a.track_set_interpolation_type(i, Animation.INTERPOLATION_CUBIC)
				a.track_set_interpolation_loop_wrap(i, out.loop_mode != Animation.LOOP_NONE)
			var base = rest.origin if pos else rest.basis.get_rotation_quaternion()
			var fine := bone.begins_with("Tail") or bone.left(3) in ["Thu","Ind","Mid","Rin","Pin"]
			var limit := 0.38 if pos else (0.24 if fine else 0.075)
			var v := []
			var deviation := 0.0
			var variation := 0.0
			for f in n+1:
				v.append(value(a,i,f/FPS))
				deviation = maxf(deviation,distance(v[f],base))
				variation = maxf(variation,distance(v[f],v[0]))
			var k := -1
			if deviation > 0.0005:
				k = out.add_track(kind)
				out.track_set_path(k,path)
				out.track_set_interpolation_loop_wrap(k,false)
				if curved:
					out.track_set_interpolation_type(k, Animation.INTERPOLATION_CUBIC)
					out.track_set_interpolation_loop_wrap(k, out.loop_mode != Animation.LOOP_NONE)
					for j in a.track_get_key_count(i):
						out.track_insert_key(k,a.track_get_key_time(i,j),a.track_get_key_value(i,j))
				else:
					var keep := [0]
					if variation > 0.0005:
						reduce(v,0,n,limit,keep)
						keep.append(n)
					for j in keep:
						out.track_insert_key(k,j/FPS,v[j])
			refs[clip].append([i,k,base,fine])
		# A reused AnimationPlayer retains unkeyed bones from its previous clip.
		# Write rest rotations for the flight chain so a bank or gesture cannot bias the wings.
		# The townspeople rest with their palms turned, so a hand needs its key in every clip.
		var skeleton_path := a.track_get_path(0).get_concatenated_names()
		for bone: String in FLIGHT_CHAIN if clip.begins_with("fly_") or clip == "fan_show" else ["HandL", "HandR"]:
			var path := NodePath("%s:%s" % [skeleton_path,bone])
			if out.find_track(path,Animation.TYPE_ROTATION_3D) >= 0:
				continue
			var id := out.add_track(Animation.TYPE_ROTATION_3D)
			out.track_set_path(id,path)
			var rest := rig.get_bone_rest(rig.find_bone(bone))
			out.track_insert_key(id,0.0,rest.basis.get_rotation_quaternion())
		lib.add_animation(clip,out)
	err = ResourceSaver.save(lib,args[1],ResourceSaver.FLAG_COMPRESS)
	assert(err == OK)
	var packed: AnimationLibrary = ResourceLoader.load(args[1],"AnimationLibrary",ResourceLoader.CACHE_MODE_IGNORE)
	var report := FileAccess.open(args[2],FileAccess.WRITE)
	for clip in packed.get_animation_list():
		var a := src.get_animation(clip)
		var out := packed.get_animation(clip)
		for hand in ["HandL", "HandR"]:
			assert(out.find_track(NodePath("HeroRig/Skeleton3D:" + hand), Animation.TYPE_ROTATION_3D) >= 0, clip + " has no " + hand)
		var peak := [0.0,0.0,0.0]
		for ref in refs[clip]:
			var ch := 0 if ref[2] is Vector3 else (2 if ref[3] else 1)
			for f in roundi(a.length*FPS)*2+1:
				var t := f/(2.0*FPS)
				var q = value(out,ref[1],t) if ref[1]>=0 else ref[2]
				peak[ch] = maxf(peak[ch],distance(q,value(a,ref[0],t)))
		report.store_line("%s,%.6f,%.6f,%.6f" % [clip,peak[0],peak[1],peak[2]])
		assert(peak[0]<0.5 and peak[1]<0.1 and peak[2]<0.3, str([clip,peak]))
	print("PACKED ",packed.get_animation_list().size()," ",args[1])
	node.free()
	quit()
