extends SceneTree

const Arena = preload("res://scripts/arena_view.gd")
const Rules = preload("res://scripts/combat_rules.gd")
const Materials = preload("res://scripts/art_materials.gd")

var _checks := 0
var _failures := 0


func _initialize() -> void:
	call_deferred("_run")


func _check(condition: bool, message: String) -> void:
	_checks += 1
	if not condition:
		_failures += 1
		push_error(message)


func _snapshot(view: Arena) -> Dictionary:
	var nodes: Array = []
	var materials: Array = []
	var resource_ids: Dictionary = {}
	var visual_only := true
	var independent := true
	for id: String in view._actors:
		var holder: Node3D = view._actors[id].holder
		nodes.append(holder)
		var descendants: Array = holder.find_children("*", "Node", true, false)
		descendants.append(holder)
		for child: Node in descendants:
			visual_only = visual_only and not child is CollisionObject3D and child.get_script() == null
			visual_only = visual_only and child.get_signal_connection_list("tree_exiting").is_empty()
		for record: Dictionary in view._actors[id].materials:
			materials.append(weakref(record.material))
			var resource_id: int = record.material.get_instance_id()
			independent = independent and not resource_ids.has(resource_id)
			resource_ids[resource_id] = true
	_check(visual_only, "Actor retirement operates on unscripted presentation nodes without physics or scene callbacks.")
	_check(independent, "Every actor surface retains an independent runtime material.")
	return {"nodes": nodes, "materials": materials}


func _check_retired(snapshot: Dictionary, path: String) -> void:
	for index in range(snapshot.nodes.size()):
		_check(not is_instance_valid(snapshot.nodes[index]), path + ": render instances retire before material records are dropped.")
	for material: WeakRef in snapshot.materials:
		_check(material.get_ref() == null, path + ": retired runtime materials are released.")


func _snapshot_actor(view: Arena, id: String) -> Dictionary:
	var materials: Array = []
	for record: Dictionary in view._actors[id].materials:
		materials.append(weakref(record.material))
	return {"nodes": [view._actors[id].holder], "materials": materials}


func _check_status_isolation(view: Arena) -> void:
	var ids := view._actors.keys()
	var first: Array = view._actors[ids[0]].materials
	var second: Array = view._actors[ids[1]].materials
	_check(first.all(func(record: Dictionary) -> bool: return record.material.get_shader_parameter("albedo_map") is Texture2D), "Every authored surface keeps the frozen actor's UV atlas.")
	_check(second.all(func(record: Dictionary) -> bool: return record.material.get_shader_parameter("albedo_map") is Texture2D), "Every authored surface keeps the burning actor's UV atlas.")
	Materials.pose(first, true, false, 0.0, 0)
	Materials.pose(second, false, true, 0.1, 0)
	_check(first.all(func(record: Dictionary) -> bool: return record.material.get_shader_parameter("frozen_amount") > 0.0), "Ice tint reaches every surface of the frozen actor.")
	_check(first.all(func(record: Dictionary) -> bool: return record.material.get_shader_parameter("hit_flash") == 0.0), "Another actor's hit flash does not change the frozen actor.")
	_check(second.all(func(record: Dictionary) -> bool: return record.material.get_shader_parameter("frozen_amount") == 0.0), "Another actor's ice tint does not freeze the burning actor.")
	_check(second.all(func(record: Dictionary) -> bool: return record.material.get_shader_parameter("burning_amount") > 0.0 and record.material.get_shader_parameter("hit_flash") > 0.0), "Burning and hit feedback coexist on their own actor.")
	Materials.pose(first, false, false, 0.0, 0)
	Materials.pose(second, false, false, 0.0, 0)
	for records: Array in [first, second]:
		_check(records.all(func(record: Dictionary) -> bool: return record.material.get_shader_parameter("frozen_amount") == 0.0 and record.material.get_shader_parameter("burning_amount") == 0.0 and record.material.get_shader_parameter("hit_flash") == 0.0), "Returning to idle clears all temporary surface states.")


func _check_core_charge(view: Arena) -> void:
	var records: Array = view._actors.values()[0].materials
	_check(records.any(func(record: Dictionary) -> bool: return record.core), "The boss model exposes its authored emissive core.")
	Materials.pose(records, false, false, 0.0, 2)
	for record: Dictionary in records:
		var increase := 0.64 if record.core else 0.0
		var energy: float = record.material.get_shader_parameter("emission_energy")
		_check(is_equal_approx(energy, record.emission_energy + increase), "Boss charge changes its core and preserves the surrounding surfaces.")
	Materials.pose(records, false, false, 0.0, 0)


func _check_forest_art(view: Arena) -> void:
	var forest := view._environment.find_child("DistantForestPainting", true, false) as MeshInstance3D
	var source := forest.mesh.surface_get_material(0) as StandardMaterial3D
	var material := forest.material_override as StandardMaterial3D
	_check(source.emission_texture is Texture2D, "The imported forest retains its authored baked painting.")
	_check(material.albedo_texture == source.emission_texture, "The unlit forest displays the baked painting instead of an empty albedo slot.")
	_check(material.shading_mode == BaseMaterial3D.SHADING_MODE_UNSHADED, "The distant painting keeps its baked light without extra scene illumination.")


func _run() -> void:
	var levels: Array = JSON.parse_string(FileAccess.get_file_as_string("res://assets/levels.json"))
	var state: Dictionary = Rules.create_run(levels[0])
	var view := Arena.new()
	root.add_child(view)
	view.setup(levels[0], state)
	_check_forest_art(view)
	for frame in range(4):
		view.render_state(levels[0], state, -PI / 2.0, true, false, 1.0 / 60.0, 1.0)
		await process_frame
	_check_status_isolation(view)
	var snapshot := _snapshot(view)
	state = Rules.create_run(levels[1])
	view.render_state(levels[1], state, -PI / 2.0, true, false, 1.0 / 60.0, 1.0)
	_check_retired(snapshot, "Level switch")
	for frame in range(4):
		view.render_state(levels[1], state, -PI / 2.0, true, false, 1.0 / 60.0, 1.0)
		await process_frame
	snapshot = _snapshot(view)
	view.reset_presentation()
	_check_retired(snapshot, "Restart")
	state = Rules.create_run(levels[2])
	view.render_state(levels[2], state, -PI / 2.0, true, false, 1.0 / 60.0, 1.0)
	for frame in range(4):
		await process_frame
	_check_core_charge(view)
	snapshot = _snapshot(view)
	var id: String = state.enemies[0].id
	var dead_snapshot := _snapshot_actor(view, id)
	state.enemies[0].hp = 0
	view.play_events([{"kind": "kill", "id": id}])
	view.render_state(levels[2], state, -PI / 2.0, false, false, 0.13, 0.0)
	_check(is_instance_valid(dead_snapshot.nodes[0]), "Death feedback keeps the actor until its fade completes.")
	view.render_state(levels[2], state, -PI / 2.0, false, false, 0.13, 0.0)
	_check_retired(dead_snapshot, "Completed death")
	_check(not view._actors.has(id), "Completed death removes the retired actor from presentation state.")
	view.reset_presentation()
	_check_retired(snapshot, "Final reset")
	await process_frame
	view.free()
	await process_frame
	print("Arena materials: %d checks, %d failures" % [_checks, _failures])
	quit(0 if _failures == 0 else 1)
