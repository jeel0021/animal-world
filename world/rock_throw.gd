extends Node3D
## Four reused pebbles: one projectile and up to three short-lived fragments.

const Things := preload("res://scripts/things.gd")
const GRAVITY := 15.0
var game: Node3D
var pool: Array[Dictionary] = []
var cairns: Array[Vector3] = []
var last_throw := 0


func build(owner: Node3D) -> void:
	game = owner
	var plants: PackedFloat32Array = game.island._plants
	for i in int(game.island.data.things):
		if game.island.data.sorts[int(plants[i * 6])] == "StoneCairn":
			cairns.append(Vector3(plants[i * 6 + 1], plants[i * 6 + 2], plants[i * 6 + 3]))
	for i in 4:
		var mesh: MeshInstance3D = Things.node("Boulder")
		mesh.scale = Vector3.ONE * 0.11
		mesh.visible = false
		mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(mesh)
		pool.append({"mesh": mesh, "velocity": Vector3.ZERO, "life": 0.0, "target": {}, "fragment": false})


func throw() -> void:
	var hero: CharacterBody3D = game.player
	var now: int = Time.get_ticks_msec()
	if game.looking or game.active_vehicle != null or not hero.is_on_floor() or not hero.reactions.can_move() or now - last_throw < 950:
		return
	last_throw = now
	hero.reactions.emote("throw_fish")
	var forward: Vector3 = -hero.global_basis.z
	forward.y = 0.0
	forward = forward.normalized()
	var origin: Vector3 = hero.global_position + Vector3.UP * 1.25 + forward * 0.65
	var skeleton: Skeleton3D = hero.char_instance.find_children("*", "Skeleton3D", true, false)[0]
	var hand: int = skeleton.find_bone("Socket_HandR")
	if hand >= 0:
		origin = skeleton.to_global(skeleton.get_bone_global_pose(hand).origin)
	var target := _target(origin, forward)
	var rock: Dictionary = pool[0]
	rock.mesh.global_position = origin
	rock.mesh.visible = true
	rock.life = 2.0
	rock.fragment = false
	rock.target = target
	if target.is_empty():
		rock.velocity = forward * 12.0 + Vector3.UP * 5.4
	else:
		var goal: Vector3 = target.at
		var time: float = clampf(Vector2(goal.x-origin.x, goal.z-origin.z).length() / 12.0, 0.4, 1.25)
		rock.velocity = (goal-origin) / time + Vector3.UP * (GRAVITY * time * 0.5)


func _target(origin: Vector3, forward: Vector3) -> Dictionary:
	var best := 99.0
	var choice := {}
	for at: Vector3 in cairns:
		var offset: Vector3 = at - origin
		var ahead: float = offset.dot(forward)
		if ahead < 1.0 or ahead > 17.0 or offset.y > 2.0:
			continue
		var side: float = Vector2(offset.x-forward.x*ahead, offset.z-forward.z*ahead).length()
		if side > 3.0:
			continue
		var score: float = ahead + side * 3.0
		if score < best:
			best = score
			choice = {"at": at + Vector3.UP * 0.5, "cairn": at}
	for person: CharacterBody3D in game.people + game.bystanders + game.crowd.pool:
		if not person.visible or person.reactions.rank == person.Reactions.Rank.DOWN:
			continue
		var offset: Vector3 = person.global_position - origin
		var ahead: float = offset.dot(forward)
		if ahead < 1.0 or ahead > 17.0:
			continue
		var side: float = Vector2(offset.x-forward.x*ahead, offset.z-forward.z*ahead).length()
		if side > 2.0:
			continue
		var score: float = ahead + side * 3.0
		if score < best:
			best = score
			choice = {"at": person.global_position + Vector3.UP, "person": person}
	return choice


func _physics_process(delta: float) -> void:
	for rock: Dictionary in pool:
		if rock.life <= 0.0:
			continue
		rock.life -= delta
		var mesh: MeshInstance3D = rock.mesh
		var before: Vector3 = mesh.global_position
		rock.velocity += Vector3.DOWN * GRAVITY * delta
		mesh.global_position += rock.velocity * delta
		mesh.rotate_y(delta * 8.0)
		var at: Vector3 = mesh.global_position
		var target: Dictionary = rock.target
		if not target.is_empty() and Geometry3D.get_closest_point_to_segment(target.at, before, at).distance_to(target.at) < 0.8:
			if target.has("cairn") and game.island.topple_cairn(target.cairn):
				game.audio_mgr.play("step_hard")
			elif target.has("person") and is_instance_valid(target.person):
				target.person.reactions.hit(game.player.global_position, 0.3)
			rock.life = 0.0
		if rock.life <= 0.0 or at.y <= game.Island.height(at.x, at.z) + 0.05:
			rock.life = 0.0
			mesh.visible = false


func _scatter(at: Vector3) -> void:
	for i in range(1, 4):
		var rock: Dictionary = pool[i]
		rock.mesh.global_position = at
		rock.mesh.visible = true
		rock.life = 0.55
		rock.target = {}
		rock.fragment = true
		var angle: float = float(i) * TAU / 3.0
		rock.velocity = Vector3(cos(angle) * 2.6, 3.1 + float(i) * 0.3, sin(angle) * 2.6)
