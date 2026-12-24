extends SkeletonModifier3D
## Plays one clip on the body from the spine upwards while the legs keep doing what they were doing.
## Lets a hero wave, roar or flinch without stopping.

const FADE := 0.12

var _clip: Animation
var _repeat := false
var _time := 0.0
var _bones := {}  # bone index -> true, everything from Spine upwards
var _tracks: Array[Vector2i] = []  # bone index, track index


func _ready() -> void:
	var skeleton := get_skeleton()
	for bone in skeleton.get_bone_count():
		if skeleton.get_bone_name(bone) == "Spine" or _bones.has(skeleton.get_bone_parent(bone)):
			_bones[bone] = true
	active = false


func play(clip: Animation, repeat := false) -> void:
	_repeat = repeat
	_clip = clip
	_time = 0.0
	_tracks.clear()
	for track in clip.get_track_count():
		var bone := get_skeleton().find_bone(clip.track_get_path(track).get_concatenated_subnames())
		if clip.track_get_type(track) == Animation.TYPE_ROTATION_3D and _bones.has(bone):
			_tracks.append(Vector2i(bone, track))
	active = true


func stop() -> void:
	active = false


func _process_modification_with_delta(delta: float) -> void:
	if _clip == null:
		return
	_time += delta
	if not _repeat and _time >= _clip.length:
		set_deferred("active", false)
		return
	var weight := minf(1.0, (_time if _repeat else minf(_time, _clip.length - _time)) / FADE)
	var at := fmod(_time, _clip.length) if _repeat else _time
	var skeleton := get_skeleton()
	for pair in _tracks:
		var turn := _clip.rotation_track_interpolate(pair.y, at)
		skeleton.set_bone_pose_rotation(pair.x, skeleton.get_bone_pose_rotation(pair.x).slerp(turn, weight))
