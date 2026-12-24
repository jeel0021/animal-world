extends RefCounted
## Each reader keeps its own snapshot. Change the revision only when someone
## joins, leaves or sleeps. No global references to the current scene.
## Anything in one of these groups must change it too: a released build closes
## the game when a deleted node is read from an old snapshot.

const NO_VEHICLES := []
static var revision := 0
var _seen := -1
var _members: Array[Node] = []
var _cars := 0


static func changed() -> void:
	revision += 1


func members(tree: SceneTree, group: StringName, vehicles: Array = NO_VEHICLES) -> Array[Node]:
	if _seen != revision or _cars != vehicles.size() or not _members.all(is_instance_valid):
		_members = tree.get_nodes_in_group(group)
		_members.append_array(vehicles)
		_cars = vehicles.size()
		_seen = revision
	return _members
