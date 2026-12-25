extends Node
## Everything the app can ask the game to do. All buttons, menus and text are drawn by the app, never here.
## The hero turntable is 3D, so Godot renders it behind the app's hero picker.

const Heroes := preload("res://scripts/heroes.gd")

signal notice(message: String, duration: float)
signal spawn_vehicle_requested(kind: String)
signal toggle_booster_requested
signal toggle_monster_requested
signal weather_requested(mood: String)
signal teleport_garage_requested
signal teleport_stunt_requested
signal enter_exit_requested
signal camera_view_requested
signal emote_requested
signal attack_requested
signal dodge_requested
signal wave_requested
signal practice_requested
signal horn_requested
signal music_requested(on: bool)
signal sound_requested(on: bool)
signal quality_requested(level: int)
signal character_selected(hero: String)

var _holder: Node3D
var _shown: Node3D


## Sends a short message for the app to display.
func say(message: String, duration: float = 2.4) -> void:
	notice.emit(message, duration)


const SETTLE := 0.45  ## seconds from the entrance into the pose
## What a character does as it steps into the picker. The others go straight from standing into their pose.
const ENTRANCES := {
	"Tiger": "emote_roar", "Bear": "emote_roar", "Lion": "emote_roar", "Buffalo": "angry", "Rhino": "emote_roar", "Wolf": "look_around",
	"TigerKurta": "emote_wave", "Doe": "emote_wave", "Parrot": "emote_wave", "SheGoat": "emote_wave", "LangurNurse": "emote_wave",
	"SheWolf": "punch", "TigressJacket": "claw_left", "Langur": "stretch", "Macaque": "laugh", "Eagle": "look_around",
}


func build_turntable(parent: Node) -> void:
	var container := SubViewportContainer.new()
	container.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	container.anchor_right = 0.46
	container.stretch = true
	container.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF  # the app turns the hero, not physics
	parent.add_child(container)
	var view := SubViewport.new()
	view.own_world_3d = true
	container.add_child(view)

	var environment := Environment.new()
	environment.background_mode = Environment.BG_COLOR
	environment.background_color = Color(0.09, 0.1, 0.105)
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	environment.ambient_light_color = Color(0.82, 0.86, 0.90)
	environment.ambient_light_energy = 0.85
	var world_environment := WorldEnvironment.new()
	world_environment.environment = environment
	view.add_child(world_environment)

	var light := DirectionalLight3D.new()
	light.rotation_degrees = Vector3(-32.0, 38.0, 0.0)
	light.light_energy = 1.4
	view.add_child(light)

	var camera := Camera3D.new()
	camera.fov = 42.0
	view.add_child(camera)
	camera.look_at_from_position(Vector3(0.0, 1.13, 3.35), Vector3(0.0, 1.03, 0.0))

	_holder = Node3D.new()
	view.add_child(_holder)
	_shown = null


func close_turntable() -> void:
	_holder = null
	_shown = null


func preview_hero(look: String) -> void:
	if _shown != null:
		_shown.queue_free()
	_shown = Heroes.create(Heroes.Skins.model_of(look), false, Heroes.Skins.skin_of(look))
	_holder.add_child(_shown)
	# A short move of its own first, then it settles into its pose from HeroPoses.
	var who: String = Heroes.COLOURS.get(Heroes.Skins.model_of(look), Heroes.Skins.model_of(look))
	var motion := _shown.get_node("Motion") as AnimationPlayer
	motion.add_animation_library("pose", load("res://assets/heroes/HeroPoses.res"))
	var pose := "pose/" + who
	var entry: String = ENTRANCES.get(who, "idle")
	motion.play(entry, -1.0, 1.2)
	motion.advance(0.0)
	await get_tree().create_timer(minf(motion.get_animation(entry).length / 1.2 - SETTLE, 1.6) if entry != "idle" else 0.12).timeout
	if is_instance_valid(motion):
		motion.play(pose, SETTLE)


func rotate_preview(angle: float) -> void:
	_holder.rotation.y = angle
