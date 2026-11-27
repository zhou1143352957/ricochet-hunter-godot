extends SceneTree

const Rules = preload("res://scripts/combat_rules.gd")
const Progress = preload("res://scripts/combat_progress.gd")
const Tuning = preload("res://scripts/combat_tuning.gd")
const Interface = preload("res://scripts/game_ui.gd")
const Geometry = preload("res://scripts/game_geometry.gd")
const RUNTIME_BUDGET_SECONDS := 240.0
const EXPECTED_RECORDS := [1, 2, 10, 11, 100]

var _game: Node2D
var _checks := 0
var _failures := 0
var _capture := "--capture" in OS.get_cmdline_user_args()
var _captured: Dictionary = {}
var _metrics: Array = []
var _environment_nodes: Dictionary = {}
var _routes: Array = []
var _started_at := 0


func _initialize() -> void:
	call_deferred("_run")


func _check(condition: bool, message: String) -> bool:
	_checks += 1
	if not condition:
		_failures += 1
		push_error(message)
		quit(1)
	return condition


func _run() -> void:
	_started_at = Time.get_ticks_msec()
	create_timer(RUNTIME_BUDGET_SECONDS).timeout.connect(func() -> void:
		_check(false, "The real campaign runtime test exceeded its 240-second budget."))
	var oracle: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://art/previews/campaign-solutions.json"))
	_check(oracle.status == "verified" and oracle.input == "viewport-pointer" and oracle.levels.size() == 100, "The UI routes come from all 100 verified viewport-pointer encounters.")
	_routes = oracle.levels
	root.size = Vector2i(480, 800)
	var scene := load("res://scenes/main.tscn") as PackedScene
	_game = scene.instantiate()
	var qa_directory := "user://qa"
	DirAccess.make_dir_recursive_absolute(qa_directory)
	_game.progress_path = qa_directory + "/runtime-%d.json" % Time.get_ticks_usec()
	root.add_child(_game)
	await process_frame
	_environment_nodes = _environment_identity()
	if _capture:
		# Let native window activation finish while the home screen is still idle.
		await create_timer(0.5).timeout
	process_frame.connect(_sample_metrics)
	_check(_game._ui.current_mode == "home", "The complete project starts on its real home screen.")
	_check(not _game._aim.has_preview(), "The home screen has no synthetic aiming path.")
	await _screenshot("game-home")
	print("Runtime stage: home, audio and rules")
	await _test_home_audio()
	_click(_game._ui._home.get_node("Action_start"))
	_check(_game._ui.current_mode == "rules", "The first start button opens the rules before battle.")
	var rules_environment := _environment_frame()
	var initial_shots: int = _game._state.shots
	_pointer(_aim_point(-0.91), true)
	_pointer(_aim_point(-0.91), false)
	_key(KEY_LEFT)
	_check(_game._state.shots == initial_shots and not _game._aim.is_charging(), "The rules modal cannot pass field input into combat.")
	await create_timer(0.08).timeout
	_check(_environment_frame() == rules_environment, "The entry rules freeze the river and every leaf animation.")
	await _screenshot("game-rules")
	_click(_game._ui._modal.find_child("Action_rules_confirm", true, false))
	_check(_game._ui.current_mode == "playing", "Confirming the actual rules button opens battle.")
	_check(root.gui_get_focus_owner() == null, "Menu focus is released before aiming.")
	print("Runtime stage: charging and pause")
	await _test_charging_and_pause()
	print("Runtime stage: level one")
	if not (await _play_route(1)):
		return
	await _screenshot("game-complete")
	_click(_game._ui._modal.find_child("Action_next", true, false))
	await process_frame
	_check(_game._selected == 1 and _game._ui.current_mode == "playing", "The completion button starts the second level.")
	_check_environment_reused("The second-level start")
	print("Runtime stage: level two")
	if not (await _play_route(2)):
		return
	_click(_game._ui._modal.find_child("Action_levels", true, false))
	await process_frame
	await _select_and_start(10)
	_check(_game._state.enemies.any(func(enemy: Dictionary) -> bool: return enemy.kind == "boss"), "The actual tenth-stage selection starts its boss encounter.")
	await _screenshot("game-boss")
	print("Runtime stage: tenth-stage boss and chapter transition")
	if not (await _play_route(10)):
		return
	await _screenshot("game-boss-complete")
	var first_chapter := _theme_frame()
	_click(_game._ui._modal.find_child("Action_next", true, false))
	await create_timer(0.0).timeout
	_check(_game._selected == 10 and _game._level().chapter == 2, "The real next button crosses from stage ten into chapter two.")
	_check_theme("bamboo")
	var second_chapter := _theme_frame()
	_check(second_chapter.background != first_chapter.background, "The chapter transition replaces the real background texture path.")
	_check(second_chapter.water != first_chapter.water, "The chapter transition changes the shared flowing river's actual pigment.")
	_check_environment_reused("The chapter-two transition")
	await _screenshot("game-chapter-two")
	if not (await _play_route(11)):
		return
	_click(_game._ui._modal.find_child("Action_levels", true, false))
	await process_frame
	print("Runtime stage: campaign pagination and final boss")
	await _select_and_start(100)
	_check(_game._level().chapter == 10, "Paging through the real level selector reaches chapter ten.")
	_check_theme("sanctuary")
	await _screenshot("game-final-boss")
	if not (await _play_route(100)):
		return
	var restart: Button = _game._ui._modal.find_child("Action_next", true, false)
	_check(restart.text == "再玩第一关", "The last completion offers the real campaign restart action.")
	await _screenshot("game-final-complete")
	_check_saved_records()
	_click(restart)
	await create_timer(0.0).timeout
	_check(_game._selected == 0 and _game._state.status == "aiming", "The final-stage result returns to a fresh first-stage battle.")
	_check_theme("forest")
	_check_environment_reused("The campaign restart")
	_click(_game._ui._pause_button)
	_click(_game._ui._modal.find_child("Action_levels", true, false))
	await process_frame
	await _select_and_start(10)
	print("Runtime stage: failure and continuation")
	await _shoot_until_failed()
	var shots_before: int = _game._state.shots
	var boss_hp_before: int = _game._state.enemies[0].hp
	var records_before: Dictionary = _game._progress.records.duplicate(true)
	await _screenshot("game-failure")
	_click(_game._ui._modal.find_child("Action_continue", true, false))
	await process_frame
	_check(_game._state.status == "aiming" and _game._state.hp == 2 and _game._state.continues == 1, "The actual continuation button restores two life points exactly once.")
	_check(_game._state.shots == shots_before and _game._state.enemies[0].hp == boss_hp_before, "Continuation preserves the battle's shots and enemy damage.")
	_check_environment_reused("The actual continuation")
	await _shoot_until_failed()
	_check(_game._ui._modal.find_child("Action_continue", true, false) == null, "A second real failure exposes no second continuation action.")
	_check(_game._state.continues == 1 and _game._progress.records == records_before, "The failed continued battle preserves the original completed campaign scores.")
	_click(_game._ui._modal.find_child("Action_levels", true, false))
	await process_frame
	_check(_game._ui.current_mode == "levels", "The real failure menu opens the paginated level selector.")
	await _screenshot("game-levels")
	await _select_and_start(1)
	_key(KEY_ESCAPE)
	_click(_game._ui._modal.find_child("Action_home", true, false))
	await process_frame
	_check(_game._ui.current_mode == "home", "Pause-to-home completes the return route.")
	_check_environment_reused("Returning home")
	_check_saved_records()
	_write_metrics()
	process_frame.disconnect(_sample_metrics)
	_game.queue_free()
	await create_timer(0.15).timeout
	print("Runtime: %d checks, %d failures, %.2f seconds" % [_checks, _failures, (Time.get_ticks_msec() - _started_at) / 1000.0])
	quit(0 if _failures == 0 else 1)


func _play_route(level_id: int) -> bool:
	var route: Dictionary = _routes[level_id - 1]
	if not _check(_game._level().id == route.id and _game._state.status == "aiming" and _game._state.shots == 0, "A verified input route starts the actual selected stage " + str(level_id)):
		return false
	for index in range(route.shots.size()):
		var shot: Dictionary = route.shots[index]
		var pointer := Vector2(shot.pointer.x, shot.pointer.y)
		var expected_angle: float = Geometry.aim_angle_for(pointer).angle
		await _shoot_at(shot.element, pointer)
		if level_id == 100:
			print("Runtime stage 100 shot %d: pointer angle %.12f, actual %.12f, remaining %d, HP %d" % [index + 1, expected_angle, _game._state.launchAngle, Rules.living_enemies(_game._state).size(), _game._state.hp])
		if not _check(_game._state.shots == index + 1 and _game._state.launchAngle == expected_angle, "Native mouse input transfers the exact saved stage %d shot %d pointer angle into Rules." % [level_id, index + 1]):
			return false
		if shot.element == "ice" and index + 1 < route.shots.size():
			if not _check(_game._state.enemies.any(func(enemy: Dictionary) -> bool: return enemy.hp > 0 and enemy.frozen > 0), "The real ice volley leaves a frozen enemy before the next element."):
				return false
			await _screenshot("game-ice")
		if index + 1 < route.shots.size():
			if not _check(_game._state.status == "aiming", "The verified route returns actual aiming control between volleys."):
				return false
	var remaining: Array = Rules.living_enemies(_game._state).map(func(enemy: Dictionary) -> Dictionary:
		return {"id": enemy.id, "hp": enemy.hp, "x": enemy.x, "y": enemy.y, "frozen": enemy.frozen})
	if not _check(_game._state.status == "complete" and remaining.is_empty(), "The actual viewport route clears stage %d: status=%s, HP=%d, remaining=%s" % [level_id, _game._state.status, _game._state.hp, str(remaining)]):
		return false
	await _wait_result()
	if not _check(_game._state.hp == route.hp and _game._state.shots == route.shots.size() and _game._state.continues == 0 and Rules.stars_for(_game._level(), _game._state) == route.stars, "The UI completion reproduces the verified campaign HP, shots and stars for stage " + str(level_id)):
		return false
	var stored: Dictionary = Progress.load_progress(_game.progress_path)
	return _check(stored.has("data") and stored.data.records[str(level_id)].stars == route.stars and stored.data.records[str(level_id)].shots == route.shots.size(), "The real completion writes stage %d to the isolated QA save." % level_id)


func _select_and_start(level_id: int) -> void:
	_check(_game._ui.current_mode == "levels", "Stage selection starts in the actual paginated menu.")
	var target_page: int = (level_id - 1) / Interface.LEVELS_PER_PAGE
	while _game._level_page != target_page:
		var direction := 1 if _game._level_page < target_page else -1
		var previous_page: int = _game._level_page
		var selected_before: int = _game._selected
		_click(_game._ui._modal.find_child("Action_levels_next" if direction > 0 else "Action_levels_prev", true, false))
		await process_frame
		_check(_game._level_page == previous_page + direction and _game._selected == selected_before, "The real page arrow changes the page without silently selecting another battle.")
		_check_environment_reused("Turning a campaign page")
	_click(_game._ui._modal.find_child("Level_%d" % level_id, true, false))
	await process_frame
	_check(_game._selected == level_id - 1 and _game._level_page == target_page, "The actual numbered tile selects stage " + str(level_id))
	_click(_game._ui._modal.find_child("Action_start", true, false))
	await create_timer(0.0).timeout
	_check(_game._state.status == "aiming" and _game._state.shots == 0 and _game._state.continues == 0 and _game._ui.current_mode == "playing", "Starting a selected stage clears the previous battle and accepted-rule modal state.")
	_check_theme(_game._level().theme)
	_check_environment_reused("Starting selected stage " + str(level_id))


func _shoot_until_failed() -> void:
	var initial_hp: int = _game._state.hp
	var initial_shots: int = _game._state.shots
	for _turn in range(initial_hp * 2 + 2):
		if _game._state.status != "aiming":
			break
		_click(_game._ui._element_buttons.fire)
		var point := _aim_point(Tuning.AIM_LIMIT)
		_pointer(point, true)
		_pointer(point, false)
		_check(_game._state.status == "shooting" and _game._state.launchPower == Tuning.MIN_LAUNCH_POWER, "A deliberately weak real pointer release launches the poor boss shot.")
		await _wait_volley()
	await _wait_result()
	_check(_game._state.status == "failed" and _game._state.hp == 0 and _game._state.shots > initial_shots, "Repeated real poor shots reach the boss failure state without changing player life in the test.")


func _check_saved_records() -> void:
	var stored: Dictionary = Progress.load_progress(_game.progress_path)
	_check(stored.has("data") and stored.data.records.size() == EXPECTED_RECORDS.size() and _game._progress.records.size() == EXPECTED_RECORDS.size(), "Every tested chapter completion shares the same isolated QA storage file.")
	for level_id: int in EXPECTED_RECORDS:
		var route: Dictionary = _routes[level_id - 1]
		var record: Dictionary = stored.data.records[str(level_id)]
		_check(record.stars == route.stars and record.shots == route.shots.size(), "The saved best campaign score matches the real route for stage " + str(level_id))
	_check(is_equal_approx(stored.data.musicVolume, _game._progress.musicVolume) and is_equal_approx(stored.data.soundVolume, _game._progress.soundVolume), "Audio preferences remain in the same campaign QA record.")


func _theme_frame() -> Dictionary:
	var arena: ArenaView = _game._arena
	return {"background": arena._environment.texture.resource_path,
		"foreground": arena._foreground.texture.resource_path,
		"water": arena._river_material.get_shader_parameter("water_color")}


func _check_theme(theme_id: String) -> void:
	var arena: ArenaView = _game._arena
	var theme: Dictionary = arena._manifest.environment.themes[theme_id]
	_check(arena._current_level == int(_game._level().id) and arena._current_theme == theme_id and arena._environment.texture.resource_path == theme.background, "The live arena applies the selected chapter background and theme " + theme_id)
	_check(arena._foreground.texture.resource_path == theme.foreground and arena._foreground.scale == Vector2.ONE / float(theme.foreground_raster_scale) and arena._foreground.material == null, "The live chapter uses its own authored foreground at the declared scale.")
	_check(arena._river_material.get_shader_parameter("water_color").is_equal_approx(Color(theme.palette.water)), "The shared flowing river uses the actual chapter water palette.")
	_check(arena._bridge_material.get_shader_parameter("paint_color").is_equal_approx(Color(theme.palette.bridge)) and arena._stone_material.get_shader_parameter("paint_color").is_equal_approx(Color(theme.palette.stone)), "The shared bridge and stone materials take the chapter paint colors.")
	for plant: Dictionary in arena._foliage:
		_check(plant.node.visible == (plant.kind in theme.foliage_kinds), "The live chapter shows only its authored vegetation kinds.")
	for index in range(arena._props.size()):
		var sprite: Sprite2D = arena._props[index]
		_check(sprite.visible == (index < theme.props.size()), "The reusable prop slot has the selected chapter visibility.")
		if not sprite.visible:
			continue
		var placement: Dictionary = theme.props[index]
		var asset: Dictionary = arena._manifest.environment.prop_assets[placement.kind]
		_check(sprite.get_meta("kind") == placement.kind and sprite.texture.resource_path == asset.path and sprite.position == Vector2(placement.position[0], placement.position[1]), "The reusable prop sprite displays the current chapter's authored asset and location.")
		_check(sprite.scale.is_equal_approx(Vector2.ONE * float(placement.scale) / float(asset.raster_scale)) and is_equal_approx(sprite.rotation, float(placement.rotation)) and sprite.z_index == int(placement.z_index) and sprite.modulate.is_equal_approx(Color(placement.tint)), "The reusable prop sprite takes its chapter scale, orientation, layer and pigment.")
	_check(arena._walls_root.get_child_count() == _game._level().walls.size(), "The live chapter contains exactly its authored stone obstacles.")
	for index in range(_game._level().walls.size()):
		var wall: Dictionary = _game._level().walls[index]
		var column: Node2D = arena._walls_root.get_child(index)
		_check(column.get_meta("collision_bounds") == Rect2(wall.x, wall.y, wall.width, wall.height), "The visible stone pile uses the actual collision bounds.")
		_check(column.get_child_count() > 2 and column.get_children().all(func(piece: Sprite2D) -> bool: return piece.material == arena._stone_material), "Each stone obstacle is built from reused-material rock pieces.")


func _environment_identity() -> Dictionary:
	var arena: ArenaView = _game._arena
	var foliage: Array = []
	for plant: Dictionary in arena._foliage:
		foliage.append([plant.node.get_instance_id(), plant.body.get_instance_id(), plant.material.get_instance_id()])
	var props: Array = []
	for sprite: Sprite2D in arena._props:
		props.append(sprite.get_instance_id())
	return {"stage": arena._stage.get_instance_id(), "background": arena._environment.get_instance_id(),
		"river": arena._river.get_instance_id(), "water_material": arena._river_material.get_instance_id(),
		"bridge": arena._bridge.get_instance_id(), "bridge_material": arena._bridge_material.get_instance_id(),
		"foreground": arena._foreground.get_instance_id(),
		"stone_material": arena._stone_material.get_instance_id(), "props_root": arena._props_root.get_instance_id(),
		"props": props, "stage_children": arena._stage.get_child_count(), "foliage": foliage}


func _check_environment_reused(action: String) -> void:
	_check(_environment_identity() == _environment_nodes, action + " reuses the original scenery nodes and materials without duplicating layers.")


func _environment_frame() -> Dictionary:
	var arena: ArenaView = _game._arena
	var leaf_poses: Array[Transform2D] = []
	var wind_times: Array[float] = []
	for plant: Dictionary in arena._foliage:
		leaf_poses.append(plant.node.transform)
		wind_times.append(float(plant.material.get_shader_parameter("motion_time")))
	return {"clock": arena._clock, "river_time": arena._river_material.get_shader_parameter("motion_time"),
		"bridge": arena._bridge.transform, "leaf_poses": leaf_poses, "wind_times": wind_times}


func _check_environment_resumed(before: Dictionary, action: String) -> void:
	var current := _environment_frame()
	_check(current.clock > before.clock and current.river_time > before.river_time, action + " resumes visible water flow from its held phase.")
	_check(current.leaf_poses != before.leaf_poses and current.wind_times.all(func(value: float) -> bool: return is_equal_approx(value, current.clock)), action + " resumes leaf sway and deformation on the same environment clock.")
	_check(current.bridge == before.bridge, action + " keeps the wooden bridge fixed.")


func _test_home_audio() -> void:
	var music_id: int = _game._audio._music.get_instance_id()
	_click(_game._ui._sound_button)
	_check(_game._ui.current_mode == "audio_settings", "The real sound button opens two volume controls.")
	var frozen_environment := _environment_frame()
	await create_timer(0.23).timeout
	_check(_environment_frame() == frozen_environment, "Home sound settings freeze water flow and every tree-leaf animation.")
	var sound_before: float = _game._progress.soundVolume
	_drag_slider(_game._ui._music_slider, 0.35)
	_check(absf(_game._progress.musicVolume - 0.35) <= 0.02, "Dragging the music slider sets its audible level.")
	_check(_game._progress.soundVolume == sound_before, "Music adjustment keeps game sound independent.")
	var music_before: float = _game._progress.musicVolume
	_drag_slider(_game._ui._sound_slider, 0.64)
	_check(absf(_game._progress.soundVolume - 0.64) <= 0.02, "Dragging the game-sound slider sets its own level.")
	_check(_game._progress.musicVolume == music_before, "Game-sound adjustment keeps music independent.")
	_check(_game._audio.music_volume == _game._progress.musicVolume and _game._audio.sound_volume == _game._progress.soundVolume, "Both volume controls update the live audio buses.")
	var stored := Progress.load_progress(_game.progress_path)
	_check(stored.has("data") and is_equal_approx(stored.data.musicVolume, _game._progress.musicVolume) and is_equal_approx(stored.data.soundVolume, _game._progress.soundVolume), "The two slider preferences reach the real save file.")
	await _screenshot("game-audio")
	_key(KEY_ESCAPE)
	_check(_game._ui.current_mode == "home", "Escape returns from audio to the same home screen.")
	_check(_game._audio._music.get_instance_id() == music_id and _game._audio._music.playing and not _game._audio._music.stream_paused, "Music continues through the settings modal without restarting its player.")
	await create_timer(0.08).timeout
	_check_environment_resumed(frozen_environment, "Closing home sound settings")


func _test_charging_and_pause() -> void:
	_key_event(KEY_SPACE, true)
	await create_timer(Tuning.CHARGE_DURATION * 0.3).timeout
	_check(_game._aim.is_charging() and _game._state.shots == 0, "Holding space charges without firing.")
	_check(_game._aim.power > Tuning.MIN_LAUNCH_POWER and _game._aim.power < 1.0 and _game._ui._power_meter.visible, "The live percentage rises while the slingshot is held.")
	await _screenshot("game-power")
	_click(_game._ui._sound_button)
	_check(_game._ui.current_mode == "audio_settings" and _game._state.status == "paused", "Opening sound settings pauses an aiming battle.")
	var aiming_environment := _environment_frame()
	_check(not _game._aim.is_charging() and _game._aim.power == 0.0 and not _game._ui._power_meter.visible, "A modal cancels the held charge and its visible meter.")
	_key_event(KEY_SPACE, false)
	await create_timer(0.12).timeout
	_check(_game._state.shots == 0 and _game._audio._music.playing, "A stale space release cannot fire through the audio modal.")
	_check(_environment_frame() == aiming_environment, "Sound settings hold the aiming battle's water and wind phase.")
	_click(_game._ui._modal.find_child("Action_audio_close", true, false))
	_check(_game._ui.current_mode == "playing" and _game._state.status == "aiming", "Closing settings restores the same aiming battle.")
	var point := _aim_point(1.3)
	_pointer(point, true)
	await create_timer(Tuning.CHARGE_DURATION * 0.2).timeout
	_check(_game._aim.has_preview() and _game._aim.is_charging(), "Native pointer input controls the charged ricochet preview.")
	_check_environment_resumed(aiming_environment, "Closing aiming sound settings")
	_pointer(point, false)
	_check(_game._state.status == "shooting" and _game._state.shots == 1 and _game._state.launchPower < 1.0, "Releasing a short hold launches one lower-power volley.")
	var first: Dictionary = _game._state.projectiles[0]
	_check(absf(sqrt(first.vx * first.vx + first.vy * first.vy) - Tuning.projectile_speed(_game._state.launchPower)) < 0.000001, "The actual volley speed follows the released percentage.")
	for _frame in range(12):
		await physics_frame
	_click(_game._ui._pause_button)
	_check(_game._state.status == "paused" and _game._ui.current_mode == "paused", "The real pause button freezes a moving volley.")
	var frozen: Dictionary = _game._state.duplicate(true)
	var effect_clock: float = _game._effects._clock
	var frozen_environment := _environment_frame()
	await create_timer(0.16).timeout
	_check(_game._state == frozen and _game._effects._clock == effect_clock, "Pause preserves projectile positions, lifetime, pending spawn and effects.")
	_check(_environment_frame() == frozen_environment, "The pause button holds river phase, tree deformation and every foliage transform.")
	await _screenshot("game-pause")
	_click(_game._ui._sound_button)
	_check(_game._ui.current_mode == "audio_settings", "The top-right sound button remains reachable while paused.")
	await create_timer(0.12).timeout
	_check(_game._state == frozen and _game._effects._clock == effect_clock, "The audio modal also preserves the paused volley.")
	_check(_environment_frame() == frozen_environment, "Opening audio from pause keeps the entire environment at its held phase.")
	_click(_game._ui._modal.find_child("Action_audio_close", true, false))
	_check(_game._ui.current_mode == "paused" and _game._state == frozen, "Closing audio returns to pause without resuming flight.")
	_check(_environment_frame() == frozen_environment, "Closing nested audio leaves water and foliage paused.")
	_key(KEY_ESCAPE)
	_check(_game._state.status == "shooting" and _game._ui.current_mode == "playing", "Escape resumes the same moving charged volley.")
	_click(_game._ui._sound_button)
	_check(_game._state.status == "paused" and _game._state.resumeStatus == "shooting", "Audio settings opened during flight pause the existing volley.")
	frozen = _game._state.duplicate(true)
	frozen_environment = _environment_frame()
	await create_timer(0.12).timeout
	_check(_game._state == frozen, "Settings cannot consume projectile lifetime while open.")
	_check(_environment_frame() == frozen_environment, "In-flight sound settings also hold water and all wind animation.")
	_click(_game._ui._modal.find_child("Action_audio_close", true, false))
	_check(_game._state.status == "shooting" and _game._state.shots == 1, "Closing in-flight settings resumes that same volley.")
	await _wait_volley()
	_check(_game._state.status == "aiming", "The short-power volley returns control normally.")
	_check_environment_resumed(frozen_environment, "Closing in-flight sound settings")
	_click(_game._ui._pause_button)
	_click(_game._ui._modal.find_child("Action_retry", true, false))
	_check(_game._state.shots == 0 and _game._ui.current_mode == "playing", "Retry resets combat and does not repeat the accepted rules modal.")
	_check_environment_reused("The paused-battle retry")
	_key(KEY_LEFT)
	_check(absf(_game._aim.angle + PI / 2.0 + Tuning.AIM_STEP) < 0.000001 and _game._aim.has_preview(), "The actual left key moves the keyboard aiming preview by its configured step.")
	_key(KEY_RIGHT)
	_check(absf(_game._aim.angle + PI / 2.0) < 0.000001, "The actual right key returns the keyboard aim to its original angle.")
	await _shoot_keys("ice", 0)
	_check(_game._state.status == "aiming" and _game._state.shots == 1, "The full keyboard volley settles through the real obstacle and combat loop.")
	_click(_game._ui._pause_button)
	_click(_game._ui._modal.find_child("Action_retry", true, false))
	_check(_game._state.shots == 0 and _game._state.continues == 0, "Retry clears the keyboard volley before the verified mouse route.")
	_check_environment_reused("The keyboard-battle retry")


func _drag_slider(slider: HSlider, value: float) -> void:
	var rect := slider.get_global_rect()
	var knob_width: float = slider.get_theme_icon("grabber").get_width()
	var origin := Vector2(rect.position.x + knob_width * 0.5 + (rect.size.x - knob_width) * slider.value, rect.get_center().y)
	var target := Vector2(rect.position.x + knob_width * 0.5 + (rect.size.x - knob_width) * value, rect.get_center().y)
	_pointer(origin, true)
	var motion := InputEventMouseMotion.new()
	motion.position = target
	motion.relative = target - origin
	motion.button_mask = MOUSE_BUTTON_MASK_LEFT
	root.push_input(motion, true)
	_pointer(target, false)


func _click(control: Control) -> void:
	assert(control != null and control.is_visible_in_tree(), "The expected UI action is visible.")
	var rect := control.get_global_rect()
	var point := rect.get_center()
	_pointer(point, true)
	_pointer(point, false)


func _pointer(point: Vector2, pressed: bool) -> void:
	var event := InputEventMouseButton.new()
	event.button_index = MOUSE_BUTTON_LEFT
	event.position = point
	event.pressed = pressed
	root.push_input(event, true)


func _key(code: Key) -> void:
	_key_event(code, true)
	_key_event(code, false)


func _key_event(code: Key, pressed: bool) -> void:
	var event := InputEventKey.new()
	event.keycode = code
	event.pressed = pressed
	root.push_input(event, true)


func _aim_point(offset: float) -> Vector2:
	var angle := -PI / 2.0 + offset
	return Vector2(Tuning.LAUNCH_X, Tuning.LAUNCH_Y) + Vector2(cos(angle), sin(angle)) * 200.0


func _shoot_at(element: String, point: Vector2) -> void:
	_check(_game._state.status == "aiming", "A volley starts only when control has returned.")
	_click(_game._ui._element_buttons[element])
	_check(_game._state.element == element, "The actual skill button selects " + element)
	_pointer(point, true)
	await create_timer(Tuning.CHARGE_DURATION + 0.06).timeout
	_check(_game._aim.power == 1.0 and _game._state.status == "aiming", "A full pointer hold reaches maximum power without auto-firing.")
	await _screenshot("game-aim")
	_pointer(point, false)
	_check(_game._state.launchPower == 1.0 and _game._state.status == "shooting", "The pointer release transfers full power into its volley.")
	var particle_kind: String = {"fire": "ember", "ice": "crystal", "storm": "spark"}[element]
	_check(_game._effects._pools[particle_kind].particles.size() >= 15 and _game._effects._strokes.any(func(stroke: Dictionary) -> bool: return stroke.kind == "ring"), "The real " + element + " launch dispatches its visible particle burst and expanding pulse.")
	await _wait_volley()


func _shoot_keys(element: String, steps: int) -> void:
	_check(_game._state.status == "aiming", "A keyboard volley starts after control returns.")
	_click(_game._ui._element_buttons[element])
	for _step in range(absi(steps)):
		_key(KEY_LEFT if steps < 0 else KEY_RIGHT)
	_key_event(KEY_SPACE, true)
	await create_timer(Tuning.CHARGE_DURATION + 0.06).timeout
	_check(_game._state.status == "aiming" and _game._aim.power == 1.0, "Held space reaches full power without an early launch.")
	_key_event(KEY_SPACE, false)
	_check(_game._state.status == "shooting" and _game._state.element == element and _game._state.launchPower == 1.0, "Releasing space launches the charged selected element.")
	await _wait_volley()


func _wait_volley() -> void:
	var frames := 0
	var frame_budget := ceili((Tuning.MAX_PROJECTILE_LIFE + Tuning.VOLLEY_INTERVAL * (Tuning.VOLLEY_SIZE - 1)) / Tuning.FIXED_STEP) + 2
	while _game._state.status == "shooting" and frames < frame_budget:
		await physics_frame
		frames += 1
		if _capture and _game._state.element == "storm" and not _captured.has("game-storm") and _game._effects._strokes.any(func(stroke: Dictionary) -> bool: return stroke.kind == "line"):
			await _screenshot("game-storm")
		if _capture and _game._state.element == "fire" and not _captured.has("game-fire") and _game._effects._pools.ember.particles.size() > 30:
			await _screenshot("game-fire")
	_check(frames < frame_budget, "The charged volley settles within its real travel and stagger budget.")


func _wait_result() -> void:
	var frames := 0
	while _game._ui.current_mode == "playing" and frames < 100:
		await process_frame
		frames += 1
	_check(_game._ui.current_mode in ["complete", "failed"], "The result presentation reaches a visible terminal panel.")


func _screenshot(name: String) -> void:
	if not _capture or _captured.has(name):
		return
	var transition: Tween = _game._ui._modal_tween
	if transition != null and transition.is_running():
		await transition.finished
	await RenderingServer.frame_post_draw
	var image := root.get_texture().get_image()
	_check(image.save_png("res://art/previews/%s.png" % name) == OK, "A native rendered screenshot is saved: " + name)
	_captured[name] = true


func _sample_metrics() -> void:
	if not _capture or not is_instance_valid(_game) or _game._state.is_empty() or _game._state.status != "shooting":
		return
	var fps := Engine.get_frames_per_second()
	if fps <= 0:
		return
	_metrics.append({"fps": fps, "frame_ms": _game.get_process_delta_time() * 1000.0,
		"draw_calls": Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),
		"primitives": Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)})


func _write_metrics() -> void:
	if not _capture:
		return
	var file := FileAccess.open("res://art/previews/native-runtime.json", FileAccess.WRITE)
	file.store_string(JSON.stringify({"presentation": "illustrated-2d", "renderer": RenderingServer.get_video_adapter_name(), "resolution": [root.size.x, root.size.y], "samples": _metrics}, "\t"))
	file.close()
