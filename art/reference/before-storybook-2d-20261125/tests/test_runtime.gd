extends SceneTree

const Rules = preload("res://scripts/combat_rules.gd")
const Progress = preload("res://scripts/combat_progress.gd")
const Tuning = preload("res://scripts/combat_tuning.gd")

var _game: Node3D
var _checks := 0
var _failures := 0
var _capture := "--capture" in OS.get_cmdline_user_args()
var _captured: Dictionary = {}
var _metrics: Array = []


func _initialize() -> void:
	call_deferred("_run")


func _check(condition: bool, message: String) -> void:
	_checks += 1
	if not condition:
		_failures += 1
		push_error(message)
		quit(1)


func _run() -> void:
	root.size = Vector2i(480, 800)
	var scene := load("res://scenes/main.tscn") as PackedScene
	_game = scene.instantiate()
	var qa_directory := "user://qa"
	DirAccess.make_dir_recursive_absolute(qa_directory)
	_game.progress_path = qa_directory + "/runtime-%d.json" % Time.get_ticks_usec()
	root.add_child(_game)
	await process_frame
	if _capture:
		# Let native window activation finish while the home screen is still idle.
		await create_timer(0.5).timeout
	process_frame.connect(_sample_metrics)
	_check(_game._ui.current_mode == "home", "The complete project starts on its real home screen.")
	_check(not _game._aim.has_preview(), "The home screen has no synthetic aiming path.")
	await _screenshot("game-home")
	await _test_home_audio()
	_click(_game._ui._home.get_node("Action_start"))
	_check(_game._ui.current_mode == "rules", "The first start button opens the rules before battle.")
	var initial_shots: int = _game._state.shots
	_pointer(_aim_point(-0.91), true)
	_pointer(_aim_point(-0.91), false)
	_key(KEY_LEFT)
	_check(_game._state.shots == initial_shots and not _game._aim.is_charging(), "The rules modal cannot pass field input into combat.")
	await _screenshot("game-rules")
	_click(_game._ui._modal.find_child("Action_rules_confirm", true, false))
	_check(_game._ui.current_mode == "playing", "Confirming the actual rules button opens battle.")
	_check(root.gui_get_focus_owner() == null, "Menu focus is released before aiming.")
	await _test_charging_and_pause()
	await _shoot_at("fire", Vector2(83, 556))
	_check(_game._state.status == "aiming", "The first mouse volley returns control for a second aimed shot.")
	await _shoot_at("fire", Vector2(368, 274))
	await _wait_result()
	_check(_game._state.status == "complete" and _game._state.hp == 3, "The real first-level input route clears the field with full life.")
	_check(_game._state.shots == 2 and Rules.stars_for(_game._level(), _game._state) == 3, "The two-volley full-power mouse route reaches its three-star result.")
	await _screenshot("game-complete")
	_click(_game._ui._modal.find_child("Action_next", true, false))
	_check(_game._selected == 1 and _game._ui.current_mode == "playing", "The completion button starts the second level.")
	await _shoot_keys("ice", 4)
	_check(_game._state.status == "aiming", "The ice volley returns control for the next element.")
	_check(_game._state.enemies.any(func(enemy: Dictionary) -> bool: return enemy.hp > 0 and enemy.frozen > 0), "Ice reaches actual frozen enemy state.")
	await _screenshot("game-ice")
	await _shoot_keys("storm", -7)
	await _wait_result()
	_check(_game._state.status == "complete" and _game._state.shots == 2 and _game._state.hp == 3, "The ice-then-storm route clears level two through the actual UI.")
	_click(_game._ui._modal.find_child("Action_next", true, false))
	_check(_game._selected == 2, "The next-level flow reaches the boss arena.")
	await _screenshot("game-boss")
	await _shoot_keys("ice", 2)
	await _shoot_keys("ice", 16)
	await _shoot_keys("ice", -35)
	await _shoot_keys("fire", 0)
	await _wait_result()
	_check(_game._state.status == "complete" and _game._state.shots == 4 and _game._state.hp == 3, "The boss input route preserves the four-volley, full-life result.")
	_check(_game._progress.records.size() == 3, "All three completions are recorded in the same storage path.")
	var stored := Progress.load_progress(_game.progress_path)
	for key: String in ["1", "2", "3"]:
		_check(stored.data.records[key].stars == 3, "Best stars persist for level " + key)
	await _screenshot("game-boss-complete")
	_click(_game._ui._modal.find_child("Action_retry", true, false))
	for _turn in range(5):
		await _shoot("fire", 1.3)
	await _wait_result()
	_check(_game._state.status == "failed" and _game._state.hp == 0, "Five poor volleys reproduce the real boss failure path.")
	var shots_before: int = _game._state.shots
	var boss_hp_before: int = _game._state.enemies[0].hp
	await _screenshot("game-failure")
	_click(_game._ui._modal.find_child("Action_continue", true, false))
	_check(_game._state.status == "aiming" and _game._state.hp == 2 and _game._state.continues == 1, "The actual continuation button restores two life points exactly once.")
	_check(_game._state.shots == shots_before and _game._state.enemies[0].hp == boss_hp_before, "Continuation preserves the battle's shots and enemy damage.")
	_click(_game._ui._pause_button)
	_click(_game._ui._modal.find_child("Action_levels", true, false))
	_check(_game._ui.current_mode == "levels", "The pause menu opens level selection without a permanent chapter banner.")
	await _screenshot("game-levels")
	_click(_game._ui._modal.find_child("Level_1", true, false))
	_check(_game._selected == 0, "Selecting a row changes the chosen level.")
	_click(_game._ui._modal.find_child("Action_start", true, false))
	_check(_game._state.status == "aiming" and _game._state.shots == 0 and _game._state.continues == 0, "Starting from selection clears the previous battle presentation and rules state.")
	_key(KEY_ESCAPE)
	_click(_game._ui._modal.find_child("Action_home", true, false))
	_check(_game._ui.current_mode == "home", "Pause-to-home completes the return route.")
	_write_metrics()
	process_frame.disconnect(_sample_metrics)
	_game.queue_free()
	await create_timer(0.15).timeout
	print("Runtime: %d checks, %d failures" % [_checks, _failures])
	quit(0 if _failures == 0 else 1)


func _test_home_audio() -> void:
	var music_id: int = _game._audio._music.get_instance_id()
	_click(_game._ui._sound_button)
	_check(_game._ui.current_mode == "audio_settings", "The real sound button opens two volume controls.")
	await create_timer(0.23).timeout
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


func _test_charging_and_pause() -> void:
	_key_event(KEY_SPACE, true)
	await create_timer(Tuning.CHARGE_DURATION * 0.3).timeout
	_check(_game._aim.is_charging() and _game._state.shots == 0, "Holding space charges without firing.")
	_check(_game._aim.power > Tuning.MIN_LAUNCH_POWER and _game._aim.power < 1.0 and _game._ui._power_meter.visible, "The live percentage rises while the slingshot is held.")
	await _screenshot("game-power")
	_click(_game._ui._sound_button)
	_check(_game._ui.current_mode == "audio_settings" and _game._state.status == "paused", "Opening sound settings pauses an aiming battle.")
	_check(not _game._aim.is_charging() and _game._aim.power == 0.0 and not _game._ui._power_meter.visible, "A modal cancels the held charge and its visible meter.")
	_key_event(KEY_SPACE, false)
	await create_timer(0.12).timeout
	_check(_game._state.shots == 0 and _game._audio._music.playing, "A stale space release cannot fire through the audio modal.")
	_click(_game._ui._modal.find_child("Action_audio_close", true, false))
	_check(_game._ui.current_mode == "playing" and _game._state.status == "aiming", "Closing settings restores the same aiming battle.")
	var point := _aim_point(1.3)
	_pointer(point, true)
	await create_timer(Tuning.CHARGE_DURATION * 0.2).timeout
	_check(_game._aim.has_preview() and _game._aim.is_charging(), "Native pointer input controls the charged ricochet preview.")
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
	await create_timer(0.16).timeout
	_check(_game._state == frozen and _game._effects._clock == effect_clock, "Pause preserves projectile positions, lifetime, pending spawn and effects.")
	await _screenshot("game-pause")
	_click(_game._ui._sound_button)
	_check(_game._ui.current_mode == "audio_settings", "The top-right sound button remains reachable while paused.")
	await create_timer(0.12).timeout
	_check(_game._state == frozen and _game._effects._clock == effect_clock, "The audio modal also preserves the paused volley.")
	_click(_game._ui._modal.find_child("Action_audio_close", true, false))
	_check(_game._ui.current_mode == "paused" and _game._state == frozen, "Closing audio returns to pause without resuming flight.")
	_key(KEY_ESCAPE)
	_check(_game._state.status == "shooting" and _game._ui.current_mode == "playing", "Escape resumes the same moving charged volley.")
	_click(_game._ui._sound_button)
	_check(_game._state.status == "paused" and _game._state.resumeStatus == "shooting", "Audio settings opened during flight pause the existing volley.")
	frozen = _game._state.duplicate(true)
	await create_timer(0.12).timeout
	_check(_game._state == frozen, "Settings cannot consume projectile lifetime while open.")
	_click(_game._ui._modal.find_child("Action_audio_close", true, false))
	_check(_game._state.status == "shooting" and _game._state.shots == 1, "Closing in-flight settings resumes that same volley.")
	await _wait_volley()
	_check(_game._state.status == "aiming", "The short-power volley returns control normally.")
	_click(_game._ui._pause_button)
	_click(_game._ui._modal.find_child("Action_retry", true, false))
	_check(_game._state.shots == 0 and _game._ui.current_mode == "playing", "Retry resets combat and does not repeat the accepted rules modal.")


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


func _shoot(element: String, offset: float) -> void:
	await _shoot_at(element, _aim_point(offset))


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
	file.store_string(JSON.stringify({"renderer": RenderingServer.get_video_adapter_name(), "resolution": [root.size.x, root.size.y], "samples": _metrics}, "\t"))
	file.close()
