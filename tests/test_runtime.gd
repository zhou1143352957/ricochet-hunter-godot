extends SceneTree

const Tuning = preload("res://scripts/combat_tuning.gd")
const OUTPUT := "res://art/previews/nightmarket-native"
const STRESS_SPEED := 6
const PERFORMANCE_WARMUP_MSEC := 1250
const PERFORMANCE_SAMPLE_MSEC := 1000

var _game: Node
var _capture := false
var _stress := false
var _trace_input := false
var _checks := 0
var _failures: Array[String] = []
var _captured: Array[String] = []
var _metrics: Array[Dictionary] = []
var _waves: Array[int] = []
var _enemy_kinds: Array[String] = []
var _ally_kinds: Array[String] = []
var _peak_enemies := 0
var _peak_allies := 0
var _deployment_index := 0
var _summon_points: Dictionary = {}
var _normal_physics_ticks := 60
var _rendered_kinds: Array[String] = []
var _recording_stress := false
var _min_camp_hp: float = Tuning.CAMP_MAX_HP
var _spell_uses: Dictionary = {}


func _initialize() -> void:
	_capture = OS.get_cmdline_user_args().has("--capture")
	_stress = OS.get_cmdline_user_args().has("--stress")
	_trace_input = OS.get_cmdline_user_args().has("--trace-input")
	_normal_physics_ticks = Engine.physics_ticks_per_second
	call_deferred("_run")


func _run() -> void:
	if _capture and DisplayServer.get_name() == "headless":
		_check(false, "--capture requires a real rendering display")
		await _finish()
		return
	root.size = Vector2i(Tuning.CANVAS_SIZE)
	root.content_scale_size = Vector2i(Tuning.CANVAS_SIZE)
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_CANVAS_ITEMS
	if _capture:
		var error := DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUTPUT))
		if not _check(error == OK, "native preview directory is writable"):
			await _finish()
			return
	var scene := load("res://scenes/main.tscn") as PackedScene
	if not _check(scene != null, "real main scene loads"):
		await _finish()
		return
	_game = scene.instantiate()
	root.add_child(_game)
	await _frames(3)
	if not _check(_state().status == "ready", "first launch presents the ready state"):
		await _finish()
		return
	_check(root.size == Vector2i(Tuning.CANVAS_SIZE), "native input uses the actual design-sized viewport")
	await _screenshot("ready")
	var input_ok: bool = await _test_input_routes()
	if not input_ok:
		await _finish()
		return
	var battle_ok: bool = await _test_live_battle()
	if not battle_ok:
		await _finish()
		return
	await _test_pause_and_restart()
	if _stress and _failures.is_empty():
		await _test_stress_run()
	await _finish()


func _state() -> Dictionary:
	return _game.get("_state")


func _selection() -> Dictionary:
	return _game.get("_selection")


func _check(condition: bool, message: String) -> bool:
	_checks += 1
	if not condition:
		_failures.append(message)
		push_error("FAIL runtime: " + message)
	return condition


func _frames(count: int) -> void:
	for _frame in range(count):
		await process_frame


func _control(node_name: String) -> Control:
	var ui: Node = _game.get("_ui")
	return ui.find_child(node_name, true, false) as Control


func _mouse_button(point: Vector2, pressed: bool, button: MouseButton = MOUSE_BUTTON_LEFT) -> void:
	if DisplayServer.get_name() != "headless":
		root.warp_mouse(point)
	var event := InputEventMouseButton.new()
	event.position = point
	event.global_position = point
	event.button_index = button
	event.pressed = pressed
	if pressed:
		event.button_mask = MOUSE_BUTTON_MASK_LEFT if button == MOUSE_BUTTON_LEFT else MOUSE_BUTTON_MASK_RIGHT
	Input.parse_input_event(event)
	Input.flush_buffered_events()


func _mouse_motion(point: Vector2, relative: Vector2 = Vector2.ZERO, held: bool = false) -> void:
	if DisplayServer.get_name() != "headless":
		# Native drag/drop reads the operating system pointer through DisplayServer.
		root.warp_mouse(point)
	var event := InputEventMouseMotion.new()
	event.position = point
	event.global_position = point
	event.relative = relative
	event.button_mask = MOUSE_BUTTON_MASK_LEFT if held else 0
	Input.parse_input_event(event)
	Input.flush_buffered_events()


func _trace_drag(stage: String) -> void:
	if not _trace_input:
		return
	var hovered := root.gui_get_hovered_control()
	print("TRACE drag: stage=%s dragging=%s data=%s hover=%s mouse=%s input_pressed=%s selection=%s actors=%d" % [stage,
		root.gui_is_dragging(), root.gui_get_drag_data(), hovered.name if hovered != null else "none", root.get_mouse_position(),
		Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT), _selection(), _state().actors.size()])


func _click_point(point: Vector2, button: MouseButton = MOUSE_BUTTON_LEFT) -> void:
	_mouse_motion(point)
	_mouse_button(point, true, button)
	_mouse_button(point, false, button)


func _click(node_name: String, allow_disabled: bool = false, button: MouseButton = MOUSE_BUTTON_LEFT) -> bool:
	var control := _control(node_name)
	if not _check(control != null and control.is_visible_in_tree(), "visible input target " + node_name):
		return false
	if control is BaseButton and not allow_disabled:
		if not _check(not control.disabled, "enabled input target " + node_name):
			return false
	_click_point(control.get_global_rect().get_center(), button)
	return true


func _key(code: Key) -> void:
	for pressed: bool in [true, false]:
		var event := InputEventKey.new()
		event.keycode = code
		event.physical_keycode = code
		event.pressed = pressed
		Input.parse_input_event(event)
		Input.flush_buffered_events()


func _first_card(source: String, category: String = "") -> int:
	var cards: Array = _state().reels if source == "reel" else _state().hand
	for index in range(cards.size()):
		var card: Dictionary = cards[index]
		if not card.is_empty() and (category.is_empty() or card.category == category):
			return index
	return -1


func _card_ids() -> Array[int]:
	var identifiers: Array[int] = []
	for source: Array in [_state().reels, _state().hand]:
		for card: Dictionary in source:
			if not card.is_empty():
				identifiers.append(int(card.uid))
	identifiers.sort()
	return identifiers


func _wait_draw() -> bool:
	var deadline := Time.get_ticks_msec() + 6000
	while _state().drawing and _state().status == "playing" and Time.get_ticks_msec() < deadline:
		await process_frame
	await _frames(2)
	return _check(not _state().drawing and _state().status == "playing", "real draw finishes through the main loop")


func _wait_income() -> bool:
	var required_income: int = maxi(0, Tuning.PULL_COST - int(_state().chips))
	var intervals: int = ceili(float(required_income) / float(Tuning.INCOME_AMOUNT))
	var deadline: int = Time.get_ticks_msec() + ceili((intervals + 1) * Tuning.INCOME_INTERVAL * 1000.0)
	while _state().chips < Tuning.PULL_COST and _state().status == "playing" and Time.get_ticks_msec() < deadline:
		await process_frame
	return _check(_state().chips >= Tuning.PULL_COST and _state().status == "playing", "normal income funds the next physical pull")


func _test_input_routes() -> bool:
	print("CASE runtime: real reel, drag, stash, keyboard and spell inputs")
	if not _click("Action_start"):
		return false
	await _frames(2)
	if not _check(_state().status == "playing", "start button enters the real battle"):
		return false
	var initial_chips: int = _state().chips
	if not _click("Action_pull"):
		return false
	_check(_state().drawing and _state().chips == initial_chips - Tuning.PULL_COST, "lever input starts one paid draw")
	var during_draw: Dictionary = _state().duplicate(true)
	_click("Action_pull", true)
	_check(_state() == during_draw, "disabled lever cannot charge a second draw")
	await create_timer(0.2).timeout
	await _screenshot("drawing")
	if not await _wait_draw():
		return false
	var fighter_index := _first_card("reel", "fighter")
	if not _check(fighter_index >= 0, "real reel offers a fighter for dragging"):
		return false
	var card_node := _control("Card_reel_%d" % fighter_index)
	if not _check(card_node != null, "drag source is the actual card control"):
		return false
	var origin := card_node.get_global_rect().get_center()
	var destination := Vector2(345, 375)
	var actors_before: int = _state().actors.size()
	_mouse_motion(origin)
	_mouse_button(origin, true)
	_trace_drag("press")
	_check(_selection() == {"source": "reel", "index": fighter_index}, "pointer press selects the actual reel card")
	_mouse_motion(origin + Vector2(14, -14), Vector2(14, -14), true)
	await _frames(1)
	_trace_drag("threshold")
	_mouse_motion(destination, destination - origin - Vector2(14, -14), true)
	await _frames(1)
	_trace_drag("field")
	await _screenshot("dragging")
	_mouse_button(destination, false)
	_trace_drag("release")
	await _frames(2)
	if not _check(_state().reels[fighter_index].is_empty() and _state().actors.size() == actors_before + 1, "drag release consumes one card and summons one actual fighter"):
		return false
	_check(_state().actors.back().p.distance_to(destination) < 0.01, "drag placement preserves the free-coordinate summon point")
	_summon_points[_state().actors.back().id] = destination
	_check(_selection().is_empty(), "successful drag clears its selection")
	await _screenshot("summon")
	var stash_index := _first_card("reel")
	var original_card: Dictionary = _state().reels[stash_index].duplicate(true)
	if not _click("Stash_reel_%d" % stash_index):
		return false
	await _frames(1)
	_check(_state().reels[stash_index].is_empty() and _state().hand[0] == original_card, "stash button moves the real reward into the first hand slot")
	_key(KEY_1)
	_check(_selection() == {"source": "hand", "index": 0}, "number key selects the actual stored card")
	_click_point(Vector2(495.5, 420.25))
	if original_card.category == "fighter" and _state().hand[0].is_empty():
		_summon_points[_state().actors.back().id] = Vector2(495.5, 420.25)
	await _frames(1)
	_check(_state().hand[0].is_empty() and _selection().is_empty(), "field click consumes the keyboard-selected hand card")
	var sale_index := _first_card("reel")
	var chips_before_sale: int = _state().chips
	if not _click("Card_reel_%d" % sale_index, false, MOUSE_BUTTON_RIGHT):
		return false
	_check(_state().reels[sale_index].is_empty() and _state().chips == chips_before_sale + Tuning.SALE_VALUE, "right pointer input sells exactly one actual reward")
	_key(KEY_SPACE)
	if not _check(_state().drawing, "space input starts the next real draw"):
		return false
	if not await _wait_draw():
		return false
	var unclaimed_value := 0
	for card: Dictionary in _state().reels:
		if not card.is_empty():
			unclaimed_value += Tuning.SALE_VALUE
	_check(_state().chips < Tuning.PULL_COST and _state().chips + unclaimed_value >= Tuning.PULL_COST,
		"second real draw exposes an affordable pull through unclaimed reward sales")
	_check(not (_control("Action_pull") as BaseButton).disabled,
		"lever stays enabled when unclaimed reward sales cover the draw cost")
	fighter_index = _first_card("reel", "fighter")
	var fighter_card: Dictionary = _state().reels[fighter_index].duplicate(true)
	actors_before = _state().actors.size()
	if not _click("Card_reel_%d" % fighter_index):
		return false
	_check(_selection() == {"source": "reel", "index": fighter_index}, "click-release on the source selects without spending the card")
	_click_point(Vector2(1300, 380))
	_check(_state().reels[fighter_index] == fighter_card and _state().actors.size() == actors_before, "invalid field click preserves the fighter reward")
	_click_point(Vector2(565.5, 290.25))
	if _state().reels[fighter_index].is_empty():
		_summon_points[_state().actors.back().id] = Vector2(565.5, 290.25)
	await _frames(1)
	_check(_state().reels[fighter_index].is_empty() and _state().actors.size() == actors_before + 1, "select then field-click summons through the second input route")
	return await _test_real_spell_input()


func _test_real_spell_input() -> bool:
	for attempt in range(12):
		var spell_index := _first_card("reel", "spell")
		if spell_index >= 0:
			var kind: String = _state().reels[spell_index].kind
			if not _click("Card_reel_%d" % spell_index):
				return false
			_click_point(_spell_point(kind))
			_check(_state().reels[spell_index].is_empty() and _selection().is_empty(), "real %s reward is cast through card and field input" % kind)
			await _frames(1)
			await _screenshot("spell")
			return true
		for index in range(3):
			if not _state().reels[index].is_empty():
				if not _use_reel(index):
					return false
		if not await _wait_income():
			return false
		_key(KEY_SPACE)
		if not _check(_state().drawing, "additional real pull %d starts" % (attempt + 1)):
			return false
		if not await _wait_draw():
			return false
	return _check(false, "twelve real draws must expose a spell for the input smoke test")


func _deployment_point() -> Vector2:
	_deployment_index += 1
	var deployment_y := Tuning.SUMMON_AREA.position.y + 25.75 + fmod(_deployment_index * 117.31, Tuning.SUMMON_AREA.size.y - 55.0)
	return Vector2(500.25 + fmod(_deployment_index * 91.17, 235.0), deployment_y)


func _spell_point(kind: String) -> Vector2:
	if kind == "heal" and _state().camp_hp < _state().camp_max_hp:
		return Vector2(Tuning.FIELD.position.x + 10.0, Tuning.CAMP_POSITION.y)
	var best_point := Tuning.SUMMON_AREA.get_center() if kind in ["heal", "barrier"] else Tuning.FIELD.get_center()
	var best_score := -1.0
	for actor: Dictionary in _state().actors:
		if actor.health <= 0.0:
			continue
		if kind in ["heal", "barrier"]:
			if actor.side == "ally":
				var score: float = 1.0 - float(actor.health) / float(actor.max_health)
				if score > best_score:
					best_score = score
					best_point = actor.p
		elif actor.side == "enemy":
			var count := 0
			for neighbor: Dictionary in _state().actors:
				if neighbor.side == "enemy" and neighbor.health > 0.0 and Vector2(actor.p).distance_to(neighbor.p) <= float(Tuning.CARDS[kind].radius):
					count += 1
			if float(count) > best_score:
				best_score = float(count)
				best_point = actor.p
	return Vector2(clampf(best_point.x, Tuning.FIELD.position.x + 1.0, Tuning.FIELD.end.x - 1.0),
		clampf(best_point.y, Tuning.FIELD.position.y + 1.0, Tuning.FIELD.end.y - 1.0))


func _use_reel(index: int) -> bool:
	var card: Dictionary = _state().reels[index]
	var point := _deployment_point() if card.category == "fighter" else _spell_point(card.kind)
	if not _click("Card_reel_%d" % index):
		return false
	_click_point(point)
	if card.category == "fighter" and _state().reels[index].is_empty():
		_summon_points[_state().actors.back().id] = point
	var used := _check(_state().reels[index].is_empty(), "autoplay consumes its actual %s reward through input" % card.kind)
	if used and _recording_stress and card.category == "spell":
		_spell_uses[card.kind] += 1
	return used


func _has_combat() -> bool:
	if _state().kills > 0 or not _state().projectiles.is_empty():
		return true
	for actor: Dictionary in _state().actors:
		if actor.health < actor.max_health:
			return true
	return false


func _test_live_battle() -> bool:
	print("CASE runtime: normal wave movement and fighting")
	var deadline := Time.get_ticks_msec() + 12000
	while _state().wave == 0 and _state().status == "playing" and Time.get_ticks_msec() < deadline:
		await process_frame
	if not _check(_state().wave >= 1 and _state().enemy_count > 0, "production timer introduces real enemies into the main scene"):
		return false
	deadline = Time.get_ticks_msec() + 12000
	while not _has_combat() and _state().status == "playing" and Time.get_ticks_msec() < deadline:
		await process_frame
	var moved := false
	for actor: Dictionary in _state().actors:
		if _summon_points.has(actor.id) and Vector2(_summon_points[actor.id]).distance_to(actor.p) > 5.0:
			moved = true
	_check(moved, "summoned fighters move from their original points toward live enemies")
	if not _check(_has_combat(), "real actors reach weapon range and fight without scripted damage"):
		return false
	_check(_state().status == "playing", "the battle remains active after first contact")
	await _frames(2)
	await _check_rendered_actors()
	await _screenshot("combat")
	return true


func _check_rendered_actors() -> void:
	# Check actors that the real process loop has had a complete frame to present.
	var actual_actors: Array = _state().actors.duplicate()
	await process_frame
	if _recording_stress:
		_record_battle_counts()
	var arena: Node = _game.get("_arena")
	var views: Dictionary = arena.get("_actors")
	var art: Dictionary = arena.get("_art")
	for actor: Dictionary in actual_actors:
		if _rendered_kinds.has(String(actor.kind)):
			continue
		if not _check(views.has(actor.id), "actual actor %d owns a rendered view" % actor.id):
			continue
		var view: Dictionary = views[actor.id]
		var mesh: Polygon2D = view.mesh
		var skeleton: Skeleton2D = view.skeleton
		_check(skeleton.get_bone_count() > 1 and mesh.get_bone_count() == skeleton.get_bone_count(), "rendered %s uses the actual imported skeleton" % actor.kind)
		_check(mesh.texture != null and mesh.texture.resource_path == art.actors[actor.kind].path, "rendered %s uses its approved painted master" % actor.kind)
		_check(mesh.polygon.size() > 3 and mesh.uv.size() == mesh.polygon.size(), "rendered %s has a complete textured mesh" % actor.kind)
		var weights: Array[PackedFloat32Array] = []
		for bone_index in range(mesh.get_bone_count()):
			weights.append(mesh.get_bone_weights(bone_index))
		var valid_weights := true
		for vertex_index in range(mesh.polygon.size()):
			var total := 0.0
			for bone_weights: PackedFloat32Array in weights:
				if bone_weights.size() != mesh.polygon.size():
					valid_weights = false
					break
				total += bone_weights[vertex_index]
			if not is_equal_approx(total, 1.0):
				valid_weights = false
		_check(valid_weights, "rendered %s has normalized weights for every mesh vertex" % actor.kind)
		_rendered_kinds.append(String(actor.kind))


func _test_pause_and_restart() -> void:
	print("CASE runtime: pause, menu input isolation and restart")
	var index := _first_card("reel")
	if index >= 0:
		_click("Card_reel_%d" % index)
		_check(not _selection().is_empty(), "pause fixture has a genuinely selected reward")
	var cards_before := _card_ids()
	if not _click("Action_pause"):
		return
	await _frames(2)
	_check(_state().status == "paused" and _selection().is_empty(), "pause clears stale field selection")
	_check(_card_ids() == cards_before, "pause menu input does not spend the selected card")
	var paused: Dictionary = _state().duplicate(true)
	_mouse_motion(Vector2(20, 880))
	var before_image: PackedByteArray
	if _capture:
		await RenderingServer.frame_post_draw
		before_image = root.get_texture().get_image().get_region(Rect2i(210, 100, 1340, 500)).get_data()
	await create_timer(0.25, true, false, true).timeout
	_check(_state() == paused, "pause holds every authoritative state field")
	if _capture:
		await RenderingServer.frame_post_draw
		var after_image := root.get_texture().get_image().get_region(Rect2i(210, 100, 1340, 500)).get_data()
		_check(before_image == after_image, "actual paused battle pixels remain unchanged")
	await _screenshot("paused")
	_key(KEY_SPACE)
	_check(_state() == paused, "space cannot pull through the pause menu")
	if not _click("Action_resume"):
		return
	_check(_state().status == "playing" and _card_ids() == cards_before, "resume button restores battle without a stale field cast")
	var old_time: float = _state().time
	await _frames(3)
	_check(_state().time > old_time, "the real resumed main loop advances again")
	_key(KEY_ESCAPE)
	_check(_state().status == "paused", "Escape reaches the real pause action")
	if not _click("Action_restart"):
		return
	_check(_state().status == "playing" and _state().time == 0.0, "restart creates a fresh playing run")
	_check(_state().chips == 8 and _state().camp_hp == _state().camp_max_hp, "restart resets economy and camp health")
	_check(_card_ids().is_empty() and _state().actors.is_empty() and _state().projectiles.is_empty(), "restart clears previous cards, fighters and projectiles")
	_check(_state().wave == 0 and _selection().is_empty(), "restart clears wave progress and selection")
	_rendered_kinds.clear()
	_summon_points.clear()
	await _frames(2)
	await _screenshot("restart")


func _test_stress_run() -> void:
	print("CASE runtime: six-wave normal-input autoplay")
	_recording_stress = true
	_min_camp_hp = _state().camp_hp
	for kind: String in Tuning.SPELLS:
		_spell_uses[kind] = 0
	_fast_speed()
	var deadline := Time.get_ticks_msec() + 100000
	var simulation_deadline: float = Tuning.OPENING_DELAY + float(Tuning.WAVES.back().duration)
	for wave: Dictionary in Tuning.WAVES:
		simulation_deadline += float(wave.duration)
	while _state().status == "playing" and _state().time < simulation_deadline and Time.get_ticks_msec() < deadline:
		if not _state().drawing:
			for index in range(3):
				if not _state().reels[index].is_empty():
					if not _use_reel(index):
						_normal_speed()
						return
			if _state().chips >= Tuning.PULL_COST:
				_key(KEY_SPACE)
		await process_frame
		_record_battle_counts()
		if _state().wave > 0 and not _waves.has(int(_state().wave)):
			_waves.append(int(_state().wave))
			print("PROGRESS runtime: wave=%d time=%.2f enemies=%d allies=%d camp=%.1f" % [_state().wave, _state().time, _state().enemy_count, _state().ally_count, _state().camp_hp])
		for actor: Dictionary in _state().actors:
			if actor.side == "enemy" and not _enemy_kinds.has(String(actor.kind)):
				_enemy_kinds.append(String(actor.kind))
			elif actor.side == "ally" and not _ally_kinds.has(String(actor.kind)):
				_ally_kinds.append(String(actor.kind))
			if not _rendered_kinds.has(String(actor.kind)):
				await _check_rendered_actors()
		if _capture and _state().wave >= 4 and _state().enemy_count >= 14 and not _captured.has("dense-battle"):
			await _capture_density("dense-battle")
		if _capture and _state().wave == Tuning.MAX_WAVES and _enemy_kinds.has("boss") and not _captured.has("boss-battle"):
			await _capture_density("boss-battle")
	_normal_speed()
	_check(_waves.size() == Tuning.MAX_WAVES, "normal input play reaches all six authored waves")
	_check(_enemy_kinds.size() == 7 and _enemy_kinds.has("boss"), "actual gameplay presents the complete seven-kind enemy roster")
	_check(_ally_kinds.size() == Tuning.FIGHTERS.size(), "actual real rewards summon the complete five-kind fighter roster")
	_check(_rendered_kinds.size() == Tuning.ACTORS.size(), "all twelve actual actor kinds have verified textured skeletons")
	_check(_peak_enemies >= 12, "actual later waves create a substantial simultaneous monster group")
	_check(_state().status in ["won", "lost"], "the complete real run reaches a terminal outcome within its time budget")
	print("RESULT runtime: status=%s time=%.2f kills=%d camp=%.1f min_camp=%.1f peak_enemies=%d peak_allies=%d fallen_allies=%d spells=%s" %
		[_state().status, _state().time, _state().kills, _state().camp_hp, _min_camp_hp, _peak_enemies, _peak_allies, _fallen_allies(), _spell_uses])
	await _screenshot("result")


func _record_battle_counts() -> void:
	_peak_enemies = maxi(_peak_enemies, int(_state().enemy_count))
	_peak_allies = maxi(_peak_allies, int(_state().ally_count))
	_min_camp_hp = minf(_min_camp_hp, float(_state().camp_hp))


func _fallen_allies() -> int:
	var living := 0
	for actor: Dictionary in _state().actors:
		if actor.side == "ally" and actor.health > 0.0:
			living += 1
	return _summon_points.size() - living


func _capture_density(name: String) -> void:
	_normal_speed()
	var warmup_end := Time.get_ticks_msec() + PERFORMANCE_WARMUP_MSEC
	while Time.get_ticks_msec() < warmup_end:
		await process_frame
		_record_battle_counts()
	var sample_end := Time.get_ticks_msec() + PERFORMANCE_SAMPLE_MSEC
	var previous_tick := Time.get_ticks_usec()
	while Time.get_ticks_msec() < sample_end:
		await process_frame
		_record_battle_counts()
		var tick := Time.get_ticks_usec()
		_metrics.append({"wave": _state().wave, "enemies": _state().enemy_count, "allies": _state().ally_count,
			"time_scale": Engine.time_scale, "physics_hz": Engine.physics_ticks_per_second,
			"fps": Engine.get_frames_per_second(), "wall_frame_ms": float(tick - previous_tick) / 1000.0,
			"process_ms": Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0,
			"nodes": get_node_count(), "draw_calls": Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),
			"primitives": Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)})
		previous_tick = tick
	await _screenshot(name)
	_fast_speed()


func _fast_speed() -> void:
	# Preserve the production simulation step while advancing more ticks per wall second.
	Engine.physics_ticks_per_second = _normal_physics_ticks * STRESS_SPEED
	Engine.time_scale = float(STRESS_SPEED)


func _normal_speed() -> void:
	Engine.time_scale = 1.0
	Engine.physics_ticks_per_second = _normal_physics_ticks


func _screenshot(name: String) -> void:
	if not _capture or _captured.has(name):
		return
	await RenderingServer.frame_post_draw
	var image := root.get_texture().get_image()
	if not _check(not image.is_empty() and image.get_size() == Vector2i(Tuning.CANVAS_SIZE), "actual native viewport frame is available for " + name):
		return
	var path := "%s/%s.png" % [OUTPUT, name]
	if _check(image.save_png(path) == OK, "actual viewport screenshot saves: " + name):
		_captured.append(name)


func _finish() -> void:
	_normal_speed()
	if _capture:
		var file := FileAccess.open(OUTPUT + "/runtime-report.json", FileAccess.WRITE)
		if _check(file != null, "native verification report is writable"):
			file.store_string(JSON.stringify({"display": DisplayServer.get_name(), "renderer": RenderingServer.get_video_adapter_name(),
				"rendering_method": RenderingServer.get_current_rendering_method(), "rendering_driver": RenderingServer.get_current_rendering_driver_name(),
				"screen_refresh_hz": DisplayServer.screen_get_refresh_rate(), "vsync_mode": DisplayServer.window_get_vsync_mode(),
				"max_fps": Engine.max_fps, "physics_hz": Engine.physics_ticks_per_second,
				"resolution": [root.size.x, root.size.y], "stress": _stress, "checks": _checks, "failures": _failures,
				"screenshots": _captured, "waves": _waves, "enemy_kinds": _enemy_kinds, "ally_kinds": _ally_kinds,
				"rendered_kinds": _rendered_kinds, "peak_enemies": _peak_enemies, "peak_allies": _peak_allies,
				"result": {"status": _state().status, "time": _state().time, "wave": _state().wave, "kills": _state().kills,
					"camp_hp": _state().camp_hp, "min_camp_hp": _min_camp_hp, "summoned_allies": _summon_points.size(),
					"fallen_allies": _fallen_allies(), "spell_uses": _spell_uses},
				"normal_speed_samples": _metrics}, "\t"))
			file.close()
	if is_instance_valid(_game):
		_game.queue_free()
		await _frames(2)
	if _failures.is_empty():
		print("PASS runtime: %d checks; native_capture=%s; stress=%s" % [_checks, _capture, _stress])
		quit(0)
	else:
		print("FAIL runtime: %d of %d checks failed" % [_failures.size(), _checks])
		quit(1)
