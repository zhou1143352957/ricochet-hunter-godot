extends SceneTree

const Arena = preload("res://scripts/arena_view.gd")
const Rules = preload("res://scripts/combat_rules.gd")
const Geometry = preload("res://scripts/game_geometry.gd")
const Tuning = preload("res://scripts/combat_tuning.gd")

var _checks := 0
var _failures := 0


func _initialize() -> void:
	call_deferred("_run")


func _check(condition: bool, message: String) -> void:
	_checks += 1
	if not condition:
		_failures += 1
		push_error(message)


func _snapshot(view: ArenaView) -> Array[Node2D]:
	var nodes: Array[Node2D] = []
	for actor: Dictionary in view._actors.values():
		nodes.append(actor.holder)
	return nodes


func _retired(nodes: Array[Node2D], action: String) -> void:
	for node: Node2D in nodes:
		_check(not is_instance_valid(node), action + " retires the previous actor subtree.")


func _environment_identity(view: ArenaView) -> Dictionary:
	var foliage: Array = []
	for plant: Dictionary in view._foliage:
		foliage.append([plant.node.get_instance_id(), plant.body.get_instance_id(), plant.material.get_instance_id()])
	return {"stage": view._stage.get_instance_id(), "background": view._environment.get_instance_id(),
		"foreground": view._foreground.get_instance_id(),
		"river": view._river.get_instance_id(), "water_material": view._river_material.get_instance_id(),
		"bridge": view._bridge.get_instance_id(), "stage_children": view._stage.get_child_count(), "foliage": foliage,
		"props": view._props.map(func(sprite: Sprite2D) -> int: return sprite.get_instance_id())}


func _environment_frame(view: ArenaView) -> Dictionary:
	var foliage: Array = []
	for plant: Dictionary in view._foliage:
		foliage.append({"pose": plant.node.transform, "time": plant.material.get_shader_parameter("motion_time")})
	return {"clock": view._clock, "river_time": view._river_material.get_shader_parameter("motion_time"),
		"bridge": view._bridge.transform, "foliage": foliage}


func _check_environment_contract(view: ArenaView) -> void:
	var spec: Dictionary = view._manifest.environment
	_check(view._river.get_parent() == view._stage and view._bridge.get_parent() == view._stage, "The river and fixed bridge share the same illustrated stage.")
	_check(view._river.texture.resource_path == spec.river.path and view._river.texture.get_size() * view._river.scale == Vector2(480, 800), "The full authored river is a real separate layer at viewport scale.")
	_check(view._river.material == view._river_material and view._river_material.shader == Arena.RIVER_SHADER, "The river uses the live flowing-water material.")
	_check(view._river_material.get_shader_parameter("flow_coordinates").resource_path == spec.river.coordinates_path, "The flowing water reads its authored river-coordinate map.")
	_check(view._river_material.get_shader_parameter("reflection_paint").resource_path == spec.river.reflection_path, "The flowing water reads the separate reflection brushwork.")
	_check(is_equal_approx(float(view._river_material.get_shader_parameter("flow_length")), float(spec.river.flow_length)), "Water movement follows the actual authored river length.")
	_check(view._environment.z_index < view._river.z_index and view._river.z_index < view._bridge.z_index and view._bridge.z_index < view._ground_marks.z_index, "River, fixed bridge and character contact shadows retain their painted depth order.")
	_check(view._bridge.position == Vector2(spec.bridge.origin[0], spec.bridge.origin[1]), "Cropping the bridge texture preserves its authored scene position.")
	_check(view._bridge.material == view._bridge_material and view._bridge_material.shader == Arena.PAINT_SHADER, "The fixed bridge only receives the chapter palette and cannot deform.")
	_check(view._foreground.get_parent() == view._stage and view._foreground.material == null and view._foreground.z_index > view._actors_root.z_index, "The authored natural banks use one independent foreground without a shared color filter.")
	_check(view._foliage.size() == spec.foliage.size(), "Each authored foliage placement has one live wind layer.")
	for kind: String in ["bough_left", "bough_right"]:
		_check(view._foliage.any(func(plant: Dictionary) -> bool: return plant.kind == kind), "The major tree foliage remains an independent animated layer: " + kind)
	var material_ids: Array[int] = []
	for index in range(view._foliage.size()):
		var plant: Dictionary = view._foliage[index]
		var placement: Dictionary = spec.foliage[index]
		var asset: Dictionary = spec.foliage_assets[plant.kind]
		_check(plant.node.get_parent() == view._stage and plant.body.get_parent() == plant.node, "Each wind pivot and its painted leaves belong to the real stage.")
		_check(plant.body.texture.resource_path == asset.path and plant.body.material == plant.material and plant.material.shader == Arena.WIND_SHADER, "The authored foliage texture uses its own live wind material.")
		var source_size := Vector2(asset.canvas[0], asset.canvas[1])
		var root_uv := Vector2(asset.pivot[0], asset.pivot[1]) / source_size
		_check(plant.material.get_shader_parameter("source_size") == source_size and plant.material.get_shader_parameter("root_uv") == root_uv, "Leaf deformation uses the authored canvas and fixed root coordinates.")
		_check(is_equal_approx(float(plant.material.get_shader_parameter("wind_phase")), float(placement.phase)), "Each leaf group's material receives its authored asynchronous wind phase.")
		var pivot: Vector2 = plant.body.position + Vector2(asset.pivot[0], asset.pivot[1]) * float(view._manifest.raster_scale) * plant.body.scale
		_check(pivot.length() < 0.0001 and plant.node.position == Vector2(placement.position[0], placement.position[1]), "Foliage bends around its authored fixed branch or reed root.")
		_check(not material_ids.has(plant.material.get_instance_id()), "Each leaf group owns its independent wind phase.")
		material_ids.append(plant.material.get_instance_id())


func _check_environment_motion(view: ArenaView, level: Dictionary, state: Dictionary) -> void:
	var before := _environment_frame(view)
	view.render_state(level, state, -PI / 2.0, false, true, 0.0, 0.0)
	_check(_environment_frame(view) == before, "A zero-delta frame preserves water phase, every leaf transform and every wind phase.")
	view.render_state(level, state, -PI / 2.0, false, true, 0.45, 0.0)
	var resumed := _environment_frame(view)
	_check(resumed.river_time > before.river_time and is_equal_approx(float(resumed.river_time), view._clock), "Water flow resumes from the same environment clock.")
	_check(resumed.bridge == before.bridge, "The wooden bridge stays fixed as the river and trees move.")
	for index in range(view._foliage.size()):
		var previous: Dictionary = before.foliage[index]
		var current: Dictionary = resumed.foliage[index]
		_check(current.pose != previous.pose, "Resuming wind moves the actual leaf-group transform: " + view._foliage[index].kind)
		_check(current.time > previous.time and is_equal_approx(float(current.time), view._clock), "Resuming wind advances the leaf deformation on the shared environment clock.")
	view.render_state(level, state, -PI / 2.0, false, true, 0.0, 0.0)
	_check(_environment_frame(view) == resumed, "Pausing again holds the resumed water and foliage phase exactly.")


func _check_art_contract(view: ArenaView, level: Dictionary, state: Dictionary) -> void:
	_check(view.get_stage() is Node2D and view._environment is Sprite2D, "The production battlefield uses the native 2D illustration layer.")
	_check(view._environment.texture.get_size() * view._environment.scale == Vector2(480, 800), "The whole background maps exactly to the input viewport.")
	_check(view._actors.size() == state.enemies.size(), "Every living gameplay enemy has one illustrated actor.")
	_check(view._actors_root.find_children("*", "Node3D", true, false).is_empty(), "Characters do not retain a second 3D presentation path.")
	_check(view._walls_root.get_child_count() == level.walls.size(), "Every real obstacle has one painted landmark.")
	for index in range(level.walls.size()):
		var wall: Dictionary = level.walls[index]
		var landmark := view._walls_root.get_child(index) as Node2D
		var bounds := Rect2(Vector2(wall.x, wall.y), Vector2(wall.width, wall.height))
		_check(landmark.get_meta("collision_bounds") == bounds and landmark.position == bounds.position, "The assembled stone column agrees with the actual reflection geometry.")
		_check(landmark.get_child_count() >= 3, "Every column has a real cap, staggered courses and base.")
		for piece: Sprite2D in landmark.get_children():
			var piece_end := piece.position + piece.texture.get_size() * piece.scale
			_check(piece.position.x >= -0.001 and piece.position.y >= -0.001 and piece_end.x <= wall.width + 0.001 and piece_end.y <= wall.height + 0.001, "Stone pieces stay within the exact collision rectangle.")
			_check(piece.material == view._stone_material and piece.texture.resource_path in [view._manifest.stones.parts.cap.path, view._manifest.stones.parts.course.path, view._manifest.stones.parts.base.path], "The wall uses the authored individual stone courses and shared chapter pigment.")
	for enemy: Dictionary in state.enemies:
		var actor: Dictionary = view._actors[enemy.id]
		_check(actor.holder.position == Vector2(enemy.x, enemy.y), "Enemy art shares the exact collision center: " + enemy.id)
		_check(actor.body.texture.get_size() == Vector2(384, 384), "Character art imports its intended 3x canvas: " + enemy.kind)
		var pivot: Array = view._manifest.characters[enemy.kind].pivot
		var transformed_pivot: Vector2 = actor.body.position + Vector2(pivot[0], pivot[1]) * float(view._manifest.raster_scale) * actor.body.scale
		_check(transformed_pivot.length() < 0.0001, "The authored sprite pivot remains at its holder origin: " + enemy.id)
		_check(actor.body.material == actor.material, "The live sprite owns its independent state material.")
		for other: Dictionary in view._actors.values():
			if other != actor:
				_check(other.material != actor.material, "Hit and elemental state are never shared across targets.")


func _check_theme(view: ArenaView, level: Dictionary) -> void:
	var theme: Dictionary = view._manifest.environment.themes[level.theme]
	_check(view._current_theme == level.theme and view._environment.texture.resource_path == theme.background, "The current chapter loads its real authored landscape: " + level.theme)
	_check(view._environment.texture.get_size() == Vector2(960, 1600) and view._environment.scale == Vector2.ONE * 0.5, "Each chapter background uses its declared 2x source without preloading all maps.")
	_check(view._foreground.texture.resource_path == theme.foreground and view._foreground.texture.get_size() * view._foreground.scale == Vector2(480, 800), "The same foreground sprite displays the selected chapter's natural banks at viewport scale.")
	_check(view._foreground.scale == Vector2.ONE / float(theme.foreground_raster_scale), "The foreground preserves its authored chapter raster scale.")
	_check(view._river_material.get_shader_parameter("water_color") == Color(theme.palette.water), "Chapter water pigment reaches the real flow shader.")
	_check(view._stone_material.get_shader_parameter("paint_color") == Color(theme.palette.stone), "Chapter stone pigment reaches the assembled walls.")
	for plant: Dictionary in view._foliage:
		_check(plant.node.visible == (plant.kind in theme.foliage_kinds), "The selected biome controls its visible wind layers: " + plant.kind)
	_check(view._show_drifting_leaves == ("bough_left" in theme.foliage_kinds or "bough_right" in theme.foliage_kinds), "Drifting tree leaves only appear in biomes with live tree branches.")
	var capacity := 0
	for chapter: Dictionary in view._manifest.environment.themes.values():
		capacity = maxi(capacity, chapter.props.size())
	_check(view._props.size() == capacity and view._props.filter(func(sprite: Sprite2D) -> bool: return sprite.visible).size() == theme.props.size(), "The fixed instance pool shows exactly this chapter's authored props.")
	for index in range(theme.props.size()):
		var sprite: Sprite2D = view._props[index]
		var placement: Dictionary = theme.props[index]
		var asset: Dictionary = view._manifest.environment.prop_assets[placement.kind]
		_check(sprite.texture.resource_path == asset.path and sprite.position == Vector2(placement.position[0], placement.position[1]), "The visible environmental instance uses the authored prop and position.")
		_check(is_equal_approx(sprite.rotation, float(placement.rotation)) and sprite.z_index == int(placement.z_index), "Each environmental instance preserves its placement and drawing order.")
		_check((sprite.offset + Vector2(asset.pivot[0], asset.pivot[1]) * asset.raster_scale).length() < 0.0001, "Each pooled prop preserves its author-defined contact anchor.")


func _check_states(view: ArenaView, level: Dictionary, state: Dictionary) -> void:
	state.enemies[0].frozen = 2
	state.enemies[1].burning = 2
	view.play_events([{"kind": "hit", "id": state.enemies[2].id}])
	view.render_state(level, state, -PI / 2.0, true, false, 0.03, 0.4)
	_check(view._hunter.action == "draw_half", "A partial hold selects the real halfway-drawn pose.")
	_check(view._actors[state.enemies[0].id].material.get_shader_parameter("frozen") == 1.0, "Frozen gameplay state reaches its corresponding sprite.")
	_check(view._actors[state.enemies[1].id].material.get_shader_parameter("burning") == 1.0, "Burning gameplay state reaches its corresponding sprite.")
	_check(view._actors[state.enemies[2].id].material.get_shader_parameter("hit_flash") > 0.0, "An actual hit event lights its corresponding sprite.")
	_check(view._actors[state.enemies[3].id].material.get_shader_parameter("frozen") == 0.0 and view._actors[state.enemies[3].id].material.get_shader_parameter("burning") == 0.0, "An unaffected neighbor retains its own pigments.")
	view.render_state(level, state, -PI / 2.0, true, false, 0.03, 1.0)
	_check(view._hunter.action == "draw", "Full held power selects the full draw pose.")
	var feet_global: Vector2 = view._hunter.model.to_global(Vector2(0.0, 36.3))
	_check(feet_global.distance_to(Vector2(240.0, 720.3)) < 0.001, "Full-power anticipation keeps the painted feet planted on the entry path.")
	view.render_state(level, state, -PI / 2.0 + 1.0, true, false, 0.01, 1.0)
	_check(view._hunter.model.to_global(Vector2(0.0, 36.3)).distance_to(feet_global) < 0.001, "Aiming rotation preserves the planted contact point.")
	view.play_events([{"kind": "launch", "power": 1.0}])
	view.render_state(level, state, -PI / 2.0, false, false, 0.03, 0.0)
	_check(view._hunter.action == "release", "The actual launch event selects the release pose.")
	var clock: float = view._clock
	var shot_time: float = view._shoot_time
	var pose: Transform2D = view._hunter.model.transform
	var target_pose: Transform2D = view._actors[state.enemies[2].id].model.transform
	var flash: float = view._actors[state.enemies[2].id].flash
	view.render_state(level, state, -PI / 2.0, false, false, 0.0, 0.0)
	_check(view._clock == clock and view._shoot_time == shot_time, "A paused render cannot advance environment or release time.")
	_check(view._hunter.model.transform == pose and view._actors[state.enemies[2].id].model.transform == target_pose, "Pause preserves both the hunter pose and target hit motion.")
	_check(view._actors[state.enemies[2].id].flash == flash, "Pause preserves the target's hit flash lifetime.")
	view.render_state(level, state, -PI / 2.0, true, false, 0.4, 1.0)
	_check(view._aim_points.size() > 0 and view._aim_points.size() <= Arena.MAX_AIM_DOTS, "The drawn aim path remains bounded at full travel.")
	var trace: Dictionary = Geometry.trace_aim(level, state, -PI / 2.0, Tuning.projectile_distance(1.0))
	_check(view._aim_points[0].distance_to(trace.points[0]) >= 9.9, "Preview dots start ahead of the same physical launch origin.")
	view.render_state(level, state, -PI / 2.0, true, true, 0.03, 1.0)
	_check(view._aim_points.is_empty() and view._target.is_empty() and view._hunter.action == "idle", "The home state removes battle aiming and returns to the idle drawing.")
	state.enemies[0].frozen = 0
	state.enemies[1].burning = 0


func _run() -> void:
	var levels: Array = JSON.parse_string(FileAccess.get_file_as_string("res://assets/levels.json"))
	var state: Dictionary = Rules.create_run(levels[0])
	var view := Arena.new()
	root.add_child(view)
	view.setup(levels[0], state)
	view.render_state(levels[0], state, -PI / 2.0, true, false, 1.0 / 60.0, 1.0)
	var environment := _environment_identity(view)
	_check_environment_contract(view)
	_check_theme(view, levels[0])
	_check_environment_motion(view, levels[0], state)
	_check_art_contract(view, levels[0], state)
	_check_states(view, levels[0], state)
	for index in [1, 2]:
		var old := _snapshot(view)
		state = Rules.create_run(levels[index])
		view.render_state(levels[index], state, -PI / 2.0, true, false, 1.0 / 60.0, 1.0)
		_retired(old, "Level switch")
		_check(_environment_identity(view) == environment, "A level switch reuses every environment node and material without adding another scenery layer.")
		_check_art_contract(view, levels[index], state)
	for index in [9, 10, 19, 20, 29, 30, 39, 40, 49, 50, 59, 60, 69, 70, 79, 80, 89, 90, 99]:
		state = Rules.create_run(levels[index])
		view.render_state(levels[index], state, -PI / 2.0, true, false, 1.0 / 60.0, 1.0)
		_check(_environment_identity(view) == environment, "A chapter transition reuses every environmental instance and material.")
		_check_theme(view, levels[index])
	state = Rules.create_run(levels[9])
	view.render_state(levels[9], state, -PI / 2.0, false, false, 0.01, 0.0)
	var boss: Dictionary = view._actors[state.enemies[0].id]
	state.enemies[0].charge = 2
	view.render_state(levels[9], state, -PI / 2.0, false, false, 0.01, 0.0)
	_check(boss.material.get_shader_parameter("core_charge") == 1.0, "The boss's real charge powers its illustrated core.")
	var dead_holder: Node2D = boss.holder
	state.enemies[0].hp = 0
	view.play_events([{"kind": "kill", "id": state.enemies[0].id}])
	view.render_state(levels[9], state, -PI / 2.0, false, false, 0.16, 0.0)
	_check(is_instance_valid(dead_holder), "Death feedback retains the actor during its fade.")
	view.render_state(levels[9], state, -PI / 2.0, false, false, 0.16, 0.0)
	_check(not is_instance_valid(dead_holder) and not view._actors.has(state.enemies[0].id), "Finished death retires the sprite and material together.")
	var old := _snapshot(view)
	view.reset_presentation()
	_retired(old, "Restart")
	_check(view._actors.is_empty() and view._aim_points.is_empty(), "Reset clears old targets and aiming ink.")
	_check(_environment_identity(view) == environment, "Restart reuses the river, fixed bridge and all foliage nodes and materials.")
	state = Rules.create_run(levels[0])
	view.render_state(levels[0], state, -PI / 2.0, false, true, 1.0 / 60.0, 0.0)
	_check(_environment_identity(view) == environment, "Rendering the restarted run retains exactly one copy of the environment.")
	_check_environment_motion(view, levels[0], state)
	await process_frame
	view.free()
	await process_frame
	print("Illustrated arena: %d checks, %d failures" % [_checks, _failures])
	quit(0 if _failures == 0 else 1)
